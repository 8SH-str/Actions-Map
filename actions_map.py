"""Read GitHub workflow dependencies without executing jobs or following remote refs."""
import argparse
import json
from pathlib import Path
import yaml


def inventory(root):
    root = Path(root).resolve(strict=True)
    folder = root / ".github" / "workflows"
    seen, uses, errors, versions = set(), [], [], {}

    def local(path):
        return path.resolve().relative_to(root).as_posix()

    def add(ref, at):
        if not isinstance(ref, str) or not ref or "${{" in ref:
            errors.append(f"{at}: unsupported uses expression")
            return
        row = {"at": at, "uses": ref}
        uses.append(row)
        if ref.startswith("./"):
            try:
                path = root / ref
                local(path)
                if path.is_dir():
                    path = next((path / name for name in ("action.yml", "action.yaml", "Dockerfile")
                                 if (path / name).is_file()), path)
                local(path)
                if not path.is_file():
                    raise ValueError()
                if path.suffix in {".yaml", ".yml"}:
                    visit(path)
            except (ValueError, OSError, RuntimeError):
                errors.append(f"{at}: missing or external local target")
        elif not ref.startswith("docker://"):
            name, sep, version = ref.rpartition("@")
            if not sep or not version or not name:
                errors.append(f"{at}: missing action name or ref")
            else:
                versions.setdefault(name, set()).add(version)

    def steps(items, at):
        if not isinstance(items, list):
            errors.append(f"{at}: expected a list of steps")
            return
        for i, item in enumerate(items, 1):
            if not isinstance(item, dict):
                errors.append(f"{at} step {i}: invalid step")
            elif "uses" in item:
                add(item["uses"], f"{at} step {i}")

    def visit(path):
        try:
            label = local(path)
            if label in seen:
                return
            seen.add(label)
            if path.stat().st_size > 1024 * 1024:
                raise ValueError()
            data = yaml.load(path.read_text(encoding="utf-8-sig"), Loader=yaml.BaseLoader)
            if not isinstance(data, dict):
                raise ValueError()
            if "runs" in data:
                runs = data["runs"]
                if not isinstance(runs, dict):
                    raise ValueError()
                if runs.get("using") == "composite":
                    steps(runs.get("steps"), label)
                return
            jobs = data.get("jobs")
            if not isinstance(jobs, dict) or not jobs:
                raise ValueError()
            for key, job in jobs.items():
                at = f"{label} / {key}"
                if not isinstance(job, dict):
                    errors.append(f"{at}: invalid job")
                elif "uses" in job:
                    add(job["uses"], at)
                else:
                    steps(job.get("steps"), at)
        except (OSError, ValueError, RuntimeError, yaml.YAMLError):
            errors.append(f"{path.name}: unreadable, external, oversized or invalid YAML")

    local(folder)
    for path in sorted(folder.glob("*")):
        if path.suffix in {".yaml", ".yml"} and path.is_file():
            visit(path)
    if not seen:
        errors.append("No workflows found in .github/workflows")
    return {"files": sorted(seen), "uses": uses, "errors": errors,
            "mixed_refs": {k: sorted(v) for k, v in sorted(versions.items()) if len(v) > 1}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    try:
        result = inventory(args.root)
    except (OSError, ValueError, RuntimeError):
        parser.error("Cannot read workflow directory inside the project")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(2 if result["errors"] else int(bool(result["mixed_refs"])))
