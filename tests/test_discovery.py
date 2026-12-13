import unittest

from no_comments.discovery import classify_file, extension_of, normalise_extension


class Classification(unittest.TestCase):
    def test_python_is_classified(self):
        self.assertEqual(classify_file("lint/tools/check.py"), "python")

    def test_lean_is_classified(self):
        self.assertEqual(classify_file("Project/Value.lean"), "lean")

    def test_shell_and_configuration_are_hash_commented(self):
        for path in ["run.sh", "config.yml", "config.yaml", "pyproject.toml", "setup.cfg"]:
            self.assertEqual(classify_file(path), "hash", path)

    def test_extensionless_configuration_names_are_hash_commented(self):
        for path in ["justfile", ".gitignore", "lean-toolchain", "Dockerfile"]:
            self.assertEqual(classify_file(path), "hash", path)

    def test_nested_extensionless_name_is_still_recognised(self):
        self.assertEqual(classify_file("deep/nested/justfile"), "hash")

    def test_markup_is_checked_for_html_comments(self):
        for path in ["spec.md", "spec.markdown", "page.html", "data.xml", "diagram.svg"]:
            self.assertEqual(classify_file(path), "html", path)

    def test_extensions_without_comment_syntax_are_exempt(self):
        for path in ["data.json", "notes.txt", "logo.png", "build.olean"]:
            self.assertEqual(classify_file(path), "exempt", path)

    def test_unrecognised_extension_is_unknown(self):
        self.assertEqual(classify_file("archive.tar"), "unknown")
        self.assertEqual(classify_file("LICENSE"), "unknown")

    def test_unrecognised_extension_can_be_declared_unchecked(self):
        self.assertEqual(classify_file("archive.tar", frozenset({".tar"})), "exempt")

    def test_classification_ignores_extension_case(self):
        self.assertEqual(classify_file("README.MD"), "html")
        self.assertEqual(classify_file("Script.PY"), "python")


class ExtensionHelpers(unittest.TestCase):
    def test_extension_is_lowercased(self):
        self.assertEqual(extension_of("Thing.LEAN"), ".lean")

    def test_missing_extension_is_empty(self):
        self.assertEqual(extension_of("LICENSE"), "")

    def test_normalisation_adds_the_leading_dot(self):
        self.assertEqual(normalise_extension("svg"), ".svg")

    def test_normalisation_keeps_an_existing_dot(self):
        self.assertEqual(normalise_extension(".SVG"), ".svg")

    def test_normalisation_leaves_the_empty_string_alone(self):
        self.assertEqual(normalise_extension(""), "")


if __name__ == "__main__":
    unittest.main()
