import os
import subprocess
import sys
import tempfile
import unittest

PACKAGE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_checker(working_directory, arguments):
    environment = dict(os.environ)
    environment["PYTHONPATH"] = PACKAGE_ROOT
    return subprocess.run(
        [sys.executable, "-m", "no_comments"] + arguments,
        cwd=working_directory,
        env=environment,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
    )


def write_file(directory, name, contents):
    full_path = os.path.join(directory, name)
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    with open(full_path, "w") as opened:
        opened.write(contents)
    return full_path


class CommentChecking(unittest.TestCase):
    def test_a_python_comment_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "module.py", "value = 1\n# explanation\n")
            result = run_checker(directory, ["module.py"])
            self.assertEqual(result.returncode, 1)
            self.assertIn("comments are banned", result.stdout)

    def test_a_clean_python_file_passes(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "module.py", "value = 1\n")
            result = run_checker(directory, ["module.py"])
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")

    def test_a_lean_comment_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "Thing.lean", "def answer := 42 -- why\n")
            result = run_checker(directory, ["Thing.lean"])
            self.assertEqual(result.returncode, 1)
            self.assertIn("line comments are banned", result.stdout)

    def test_a_justfile_comment_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "justfile", "check:\n# explanation\n")
            result = run_checker(directory, ["justfile"])
            self.assertEqual(result.returncode, 1)
            self.assertIn("comments are banned", result.stdout)


class MarkupChecking(unittest.TestCase):
    def test_a_markdown_file_is_allowed_to_exist(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "notes.md", "text\n")
            result = run_checker(directory, ["notes.md"])
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")

    def test_an_html_comment_in_markdown_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "notes.md", "text\n<!-- explanation -->\n")
            result = run_checker(directory, ["notes.md"])
            self.assertEqual(result.returncode, 1)
            self.assertIn("comments are banned", result.stdout)

    def test_an_html_comment_is_located_by_column(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "page.html", "<p>text</p> <!-- explanation -->\n")
            result = run_checker(directory, ["page.html"])
            self.assertEqual(result.returncode, 1)
            self.assertIn("page.html:1:13:", result.stdout)

    def test_an_allowed_path_skips_its_comment_check(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "vendored.md", "<!-- explanation -->\n")
            result = run_checker(directory, ["--allow", "vendored.md", "vendored.md"])
            self.assertEqual(result.returncode, 0)


class ExtensionCoverage(unittest.TestCase):
    def test_an_extension_without_a_strategy_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "archive.tar", "payload\n")
            result = run_checker(directory, ["archive.tar"])
            self.assertEqual(result.returncode, 1)
            self.assertIn("has no comment strategy", result.stdout)

    def test_an_extension_can_be_declared_unchecked(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "archive.tar", "payload\n")
            result = run_checker(directory, ["--unchecked-extension", "tar", "archive.tar"])
            self.assertEqual(result.returncode, 0)

    def test_an_extension_without_comment_syntax_passes(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "data.json", '{"a": 1}\n')
            result = run_checker(directory, ["data.json"])
            self.assertEqual(result.returncode, 0)

    def test_a_file_without_an_extension_is_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "LICENSE", "text\n")
            result = run_checker(directory, ["LICENSE"])
            self.assertEqual(result.returncode, 1)
            self.assertIn("no extension", result.stdout)

    def test_an_allowed_path_is_not_reported(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "LICENSE", "text\n")
            result = run_checker(directory, ["--allow", "LICENSE", "LICENSE"])
            self.assertEqual(result.returncode, 0)


class Reporting(unittest.TestCase):
    def test_the_summary_names_what_was_scanned(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "module.py", "value = 1\n")
            result = run_checker(directory, ["module.py"])
            self.assertIn("scanned", result.stderr)
            self.assertIn("1 python", result.stderr)

    def test_quiet_suppresses_the_summary(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "module.py", "value = 1\n")
            result = run_checker(directory, ["--quiet", "module.py"])
            self.assertEqual(result.stderr, "")

    def test_the_root_option_resolves_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            write_file(directory, "nested/module.py", "# explanation\n")
            result = run_checker(os.path.dirname(directory),
                                 ["--root", directory, "nested/module.py"])
            self.assertEqual(result.returncode, 1)
            self.assertIn("comments are banned", result.stdout)


if __name__ == "__main__":
    unittest.main()
