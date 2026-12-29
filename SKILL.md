---
name: actions-map
description: Inventory GitHub Actions dependencies, find inconsistent refs and broken local references across workflows and composite actions, and plan CI maintenance. Use before workflow migrations or when multiple jobs drift.
---

# Actions Map

1. Resolve the repository root. Run `python actions_map.py /path/to/repo` from this directory with PyYAML installed. This only parses YAML and prints JSON. Do not run a target workflow.
2. Group the references by dependency. For each mixed version, cite the workflow, job and step. A tag and a commit ID can resolve to the same version, so report textual differences without assuming incompatibility.
3. Inspect missing paths, unsupported dynamic references and errors before proposing edits. Check whether jobs deliberately test multiple versions. If a dependency is remote, verify its official migration notes before recommending a version.
4. Return an ordered repair plan and the smallest relevant CI checks. Only edit when requested. Preserve pinned commits, permissions and secrets unless the user specifically authorizes a change. Re-run the inventory after any edits.
