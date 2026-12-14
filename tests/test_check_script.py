import os
import subprocess
import tempfile
import unittest

REPOSITORY_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK_SCRIPT = os.path.join(REPOSITORY_ROOT, "check.sh")


def write_file(directory, name, contents):
    full_path = os.path.join(directory, name)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w") as opened:
        opened.write(contents)


def run_check(directory, arguments=()):
    subprocess.run(["git", "init", "--quiet"], cwd=directory, check=True)
    subprocess.run(["git", "add", "-A"], cwd=directory,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return subprocess.run(
        [CHECK_SCRIPT, "--root", directory] + list(arguments),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
    )


class TrailingCommentsAreCaught(unittest.TestCase):
    def test_a_trailing_shell_comment_is_caught(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "script.sh", 'echo hi # explanation\n')
            self.assertEqual(run_check(directory).returncode, 1)

    def test_a_trailing_yaml_comment_is_caught(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "config.yml", 'name: value # explanation\n')
            self.assertEqual(run_check(directory).returncode, 1)

    def test_a_trailing_toml_comment_is_caught(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "config.toml", 'key = 1 # explanation\n')
            self.assertEqual(run_check(directory).returncode, 1)


class StringsAreNotComments(unittest.TestCase):
    def test_a_hash_in_a_shell_string_is_not_a_comment(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "script.sh", 'echo "# not a comment"\n')
            self.assertEqual(run_check(directory).returncode, 0)

    def test_a_hash_in_a_toml_string_is_not_a_comment(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "config.toml", 'name = "# not a comment"\n')
            self.assertEqual(run_check(directory).returncode, 0)

    def test_a_comment_inside_a_markdown_fence_is_not_a_comment(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "notes.md", "text\n```\n<!-- fenced -->\n```\n")
            self.assertEqual(run_check(directory).returncode, 0)


class PinnedActionVersionComments(unittest.TestCase):
    PINNED_SHA = "3d3c42e5aac5ba805825da76410c181273ba90b1"

    def workflow_with_step(self, step_line):
        return "jobs:\n  check:\n    steps:\n      - " + step_line + "\n"

    def test_a_version_comment_on_a_sha_pinned_action_is_allowed(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "flow.yml", self.workflow_with_step(
                "uses: actions/checkout@" + self.PINNED_SHA + " # v7.0.1"))
            self.assertEqual(run_check(directory).returncode, 0)

    def test_prose_after_a_sha_pinned_action_is_still_caught(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "flow.yml", self.workflow_with_step(
                "uses: actions/checkout@" + self.PINNED_SHA + " # prose instead"))
            self.assertEqual(run_check(directory).returncode, 1)

    def test_a_version_comment_without_a_sha_pin_is_still_caught(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "flow.yml", self.workflow_with_step(
                "uses: actions/checkout@v7 # v7.0.1"))
            self.assertEqual(run_check(directory).returncode, 1)

    def test_a_version_comment_on_an_unrelated_key_is_still_caught(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "flow.yml", self.workflow_with_step(
                "name: build # v7.0.1"))
            self.assertEqual(run_check(directory).returncode, 1)


class ExtensionCoverage(unittest.TestCase):
    def test_an_extension_without_a_strategy_is_ignored(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "archive.tar", "payload\n")
            result = run_check(directory)
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")

    def test_an_extension_without_a_strategy_is_still_counted_as_unknown(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "archive.tar", "payload\n")
            result = run_check(directory)
            self.assertIn("1 unknown", result.stderr)

    def test_an_ignored_extension_does_not_mask_a_comment_elsewhere(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "archive.tar", "payload\n")
            write_file(directory, "script.sh", "echo hi # explanation\n")
            self.assertEqual(run_check(directory).returncode, 1)

    def test_an_extension_can_be_declared_unchecked(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "archive.tar", "payload\n")
            result = run_check(directory, ["--unchecked-extension", "tar"])
            self.assertEqual(result.returncode, 0)

    def test_a_path_can_be_allowed(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "vendored.sh", "echo hi # explanation\n")
            result = run_check(directory, ["--allow", "vendored.sh"])
            self.assertEqual(result.returncode, 0)


class Reporting(unittest.TestCase):
    def test_the_summary_names_each_language(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "script.sh", "echo hi\n")
            result = run_check(directory)
            self.assertIn("scanned", result.stderr)
            self.assertIn("1 bash", result.stderr)

    def test_quiet_suppresses_the_summary(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "script.sh", "echo hi\n")
            result = run_check(directory, ["--quiet"])
            self.assertEqual(result.stderr, "")


if __name__ == "__main__":
    unittest.main()
