import tempfile
import unittest
from pathlib import Path
from actions_map import inventory


class Inventory(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.folder = self.root / ".github/workflows"
        self.folder.mkdir(parents=True)

    def write(self, content):
        (self.folder / "ci.yml").write_text(content, encoding="utf-8")
        return inventory(self.root)

    def test_mixed(self):
        data = self.write("jobs: {build: {steps: [{uses: a/b@v1}, {uses: a/b@v2}]}}")
        self.assertEqual(data["mixed_refs"], {"a/b": ["v1", "v2"]})
        self.assertIn("build step 2", data["uses"][1]["at"])

    def test_composite_cycle(self):
        d = self.root / "setup"
        d.mkdir()
        (d / "action.yaml").write_text("runs: {using: composite, steps: [{uses: ./setup}, {uses: a/b@main}]}")
        data = self.write("jobs: {check: {steps: [{uses: ./setup}]}}")
        self.assertEqual(len(data["uses"]), 3)
        self.assertEqual(data["errors"], [])

    def test_local_workflow(self):
        (self.folder / "build.yaml").write_text("jobs: {a: {steps: [{uses: a/b@v1}]}}")
        data = self.write("jobs: {call: {uses: ./.github/workflows/build.yaml}}")
        self.assertEqual(len(data["uses"]), 2)
        self.assertFalse(data["errors"])

    def test_invalid_and_missing(self):
        self.assertTrue(self.write("jobs: [")["errors"])
        self.assertTrue(self.write("jobs: {a: {uses: ./missing}}")["errors"])
        self.assertTrue(self.write("jobs: {a: {uses: ./../external}}")["errors"])

    def test_no_execution_or_false_refs(self):
        data = self.write("jobs: {a: {steps: [{run: 'echo uses: a/b@v1'}, {uses: docker://busybox}]}}")
        self.assertEqual(len(data["uses"]), 1)
        self.assertFalse(data["mixed_refs"])
        self.assertFalse(data["errors"])

    def test_empty(self):
        self.assertTrue(inventory(self.root)["errors"])
