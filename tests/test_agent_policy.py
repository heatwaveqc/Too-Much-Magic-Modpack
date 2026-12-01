import importlib.util
import pathlib
import unittest

SPEC = importlib.util.spec_from_file_location(
    "agent_policy", pathlib.Path(__file__).resolve().parents[1] / "scripts/check_agent_policy.py"
)
policy = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(policy)
EXPECTED = "a" * 40


def entry(path, sha=EXPECTED, mode="100644", kind="blob"):
    return {"path": path, "sha": sha, "mode": mode, "type": kind}


class PolicyTests(unittest.TestCase):
    def tree(self, *entries, truncated=False):
        return {"tree": list(entries), "truncated": truncated}

    def test_valid_root_and_nested(self):
        self.assertEqual([], policy.validate_tree("dev/art", self.tree(
            entry("AGENTS.md"), entry("art/AGENTS.md"), entry("art/other.txt", "b" * 40)), EXPECTED))

    def test_divergent_nested(self):
        self.assertTrue(policy.validate_tree("dev/progression", self.tree(
            entry("AGENTS.md"), entry("compat/AGENTS.md", "b" * 40)), EXPECTED))

    def test_missing_root_and_nested(self):
        self.assertEqual(2, len(policy.validate_tree("dev/art", self.tree(), EXPECTED)))

    def test_symlink_or_directory_rejected(self):
        self.assertTrue(policy.validate_tree("test/full-integration", self.tree(
            entry("AGENTS.md", mode="120000")), EXPECTED))
        self.assertTrue(policy.validate_tree("test/full-integration", self.tree(
            entry("AGENTS.md"), entry("some/AGENTS.md", mode="040000", kind="tree")), EXPECTED))

    def test_case_variant_rejected_if_divergent(self):
        self.assertTrue(policy.validate_tree("dev/progression", self.tree(
            entry("AGENTS.md"), entry("sub/agents.md", "b" * 40)), EXPECTED))

    def test_truncated_fails_closed(self):
        with self.assertRaises(ValueError):
            policy.validate_tree("dev/progression", self.tree(entry("AGENTS.md"), truncated=True), EXPECTED)

    def test_unknown_branch(self):
        with self.assertRaises(ValueError):
            policy.validate_tree("main", self.tree(entry("AGENTS.md")), EXPECTED)

    def test_blob_hash_git_format(self):
        self.assertEqual("ce013625030ba8dba906f756967f9e9ca394464a", policy.pointer_blob(b"hello\n"))


if __name__ == "__main__":
    unittest.main()
