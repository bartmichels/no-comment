import os
import subprocess
import tempfile
import unittest

REPOSITORY_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK_SCRIPT = os.path.join(REPOSITORY_ROOT, "check.sh")

LINE_COMMENT_SAMPLES = {
    "sample.c": "// explanation\nint main(void) { return 0; }\n",
    "sample.cpp": "// explanation\nint main() { return 0; }\n",
    "sample.cs": "// explanation\nclass Thing { }\n",
    "sample.java": "// explanation\nclass Thing { }\n",
    "sample.kt": "// explanation\nval value = 1\n",
    "sample.rs": "// explanation\nfn main() { }\n",
    "sample.go": "// explanation\npackage main\n",
    "sample.js": "// explanation\nconst value = 1;\n",
    "sample.ts": "// explanation\nconst value = 1;\n",
    "sample.tsx": "// explanation\nconst value = 1;\n",
    "sample.jsx": "// explanation\nconst value = 1;\n",
    "sample.scala": "// explanation\nobject Thing { }\n",
    "sample.swift": "// explanation\nlet value = 1\n",
    "sample.dart": "// explanation\nvoid main() { }\n",
    "sample.php": "<?php\n// explanation\n$value = 1;\n",
    "sample.sol": "// explanation\ncontract Thing { }\n",
    "sample.css": "/* explanation */\na { color: red; }\n",
    "sample.rb": "# explanation\nvalue = 1\n",
    "sample.lua": "-- explanation\nlocal value = 1\n",
    "sample.hs": "-- explanation\nmain = return ()\n",
    "sample.nix": "# explanation\n{ }\n",
    "sample.ex": "# explanation\nvalue = 1\n",
    "sample.py": "# explanation\nvalue = 1\n",
    "sample.sh": "# explanation\necho hi\n",
    "sample.yml": "# explanation\nname: value\n",
    "sample.html": "<!-- explanation -->\n<p>text</p>\n",
    "sample.md": "text\n<!-- explanation -->\n",
    "sample.lean": "def value := 1 -- explanation\n",
    "sample.toml": "key = 1 # explanation\n",
    ".gitignore": "# explanation\npattern\n",
}

BLOCK_COMMENT_SAMPLES = {
    "sample.java": "/* explanation */\nclass Thing { }\n",
    "sample.kt": "/* explanation */\nval value = 1\n",
    "sample.rs": "/* explanation */\nfn main() { }\n",
    "sample.scala": "/* explanation */\nobject Thing { }\n",
    "sample.swift": "/* explanation */\nlet value = 1\n",
    "sample.lean": "/- explanation -/\ndef value := 1\n",
}


def run_against(samples):
    with tempfile.TemporaryDirectory() as directory:
        for name, contents in samples.items():
            with open(os.path.join(directory, name), "w") as opened:
                opened.write(contents)
        subprocess.run(["git", "init", "--quiet"], cwd=directory, check=True)
        subprocess.run(["git", "add", "-A"], cwd=directory,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return subprocess.run(
            [CHECK_SCRIPT, "--root", directory],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
        )


class EveryLanguageIsChecked(unittest.TestCase):
    def test_a_line_comment_is_caught_in_every_language(self):
        result = run_against(LINE_COMMENT_SAMPLES)
        self.assertEqual(result.returncode, 1)
        missed = [name for name in LINE_COMMENT_SAMPLES if name not in result.stdout]
        self.assertEqual(missed, [], f"not reported: {missed}")

    def test_a_block_comment_is_caught_where_the_grammar_splits_the_kinds(self):
        result = run_against(BLOCK_COMMENT_SAMPLES)
        self.assertEqual(result.returncode, 1)
        missed = [name for name in BLOCK_COMMENT_SAMPLES if name not in result.stdout]
        self.assertEqual(missed, [], f"not reported: {missed}")

    def test_nothing_is_classified_as_unknown(self):
        result = run_against(LINE_COMMENT_SAMPLES)
        self.assertIn("0 unknown", result.stderr)


if __name__ == "__main__":
    unittest.main()
