import json
import os
import unittest

REPOSITORY_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAP_PATH = os.path.join(REPOSITORY_ROOT, "languages.json")
LANGUAGE_SCRIPT_DIRECTORY = os.path.join(REPOSITORY_ROOT, "languages")
RULE_DIRECTORY = os.path.join(REPOSITORY_ROOT, "ast-grep-rules")

PSEUDO_LANGUAGES = frozenset({"exempt", "unknown"})


def load_map():
    with open(MAP_PATH, "r", encoding="utf-8") as opened:
        return json.load(opened)


def mapped_languages():
    language_map = load_map()
    named = set(language_map["fileNames"].values())
    extended = set(language_map["extensions"].values())
    return (named | extended) - PSEUDO_LANGUAGES


def script_languages():
    return {name[: -len(".sh")] for name in os.listdir(LANGUAGE_SCRIPT_DIRECTORY)
            if name.endswith(".sh")}


class TheMapIsWellFormed(unittest.TestCase):
    def test_the_map_parses(self):
        language_map = load_map()
        self.assertIn("fileNames", language_map)
        self.assertIn("extensions", language_map)

    def test_extensions_are_written_without_a_leading_dot(self):
        for extension in load_map()["extensions"]:
            self.assertFalse(extension.startswith("."), extension)

    def test_extensions_are_lowercase(self):
        for extension in load_map()["extensions"]:
            self.assertEqual(extension, extension.lower(), extension)


class TheMapAndTheScriptsAgree(unittest.TestCase):
    def test_every_mapped_language_has_a_checker(self):
        missing = sorted(mapped_languages() - script_languages())
        self.assertEqual(missing, [], f"mapped with no checker: {missing}")

    def test_every_checker_is_reachable_from_the_map(self):
        unreachable = sorted(script_languages() - mapped_languages())
        self.assertEqual(unreachable, [], f"checker with no mapping: {unreachable}")

    def test_every_checker_is_executable(self):
        for language in sorted(script_languages()):
            script_path = os.path.join(LANGUAGE_SCRIPT_DIRECTORY, language + ".sh")
            self.assertTrue(os.access(script_path, os.X_OK), script_path)

    def test_every_ast_grep_rule_declares_its_own_language(self):
        for rule_name in sorted(os.listdir(RULE_DIRECTORY)):
            if not rule_name.endswith(".yml"):
                continue
            rule_path = os.path.join(RULE_DIRECTORY, rule_name)
            with open(rule_path, "r", encoding="utf-8") as opened:
                declared = [line for line in opened if line.startswith("language:")]
            self.assertEqual(len(declared), 1, rule_path)


if __name__ == "__main__":
    unittest.main()
