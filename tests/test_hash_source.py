import unittest

from no_comments.hash_source import find_hash_comment_violations


class WholeLineCommentDetection(unittest.TestCase):
    def test_whole_line_comment_is_reported(self):
        violations = find_hash_comment_violations("check:\n# explanation\n")
        self.assertEqual([v.line_number for v in violations], [2])

    def test_indented_comment_is_reported(self):
        violations = find_hash_comment_violations("check:\n    # explanation\n")
        self.assertEqual([v.line_number for v in violations], [2])

    def test_reported_line_text_is_the_offending_line(self):
        violations = find_hash_comment_violations("# explanation\n")
        self.assertEqual(violations[0].line_text.strip(), "# explanation")

    def test_every_violation_is_reported(self):
        violations = find_hash_comment_violations("# one\ncheck:\n# two\n    # three\n")
        self.assertEqual([v.line_number for v in violations], [1, 3, 4])

    def test_file_without_comments_has_no_violations(self):
        justfile_without_comments = "check: check-no-markdown test\n\ntest:\n    python3 -m unittest\n"
        self.assertEqual(find_hash_comment_violations(justfile_without_comments), [])

    def test_blank_lines_are_not_violations(self):
        self.assertEqual(find_hash_comment_violations("\n\n   \n"), [])


class ShebangHandling(unittest.TestCase):
    def test_shebang_on_first_line_is_allowed(self):
        self.assertEqual(find_hash_comment_violations("#!/bin/sh\nset -e\n"), [])

    def test_comment_after_a_shebang_is_reported(self):
        violations = find_hash_comment_violations("#!/bin/sh\n# explanation\nset -e\n")
        self.assertEqual([v.line_number for v in violations], [2])

    def test_shebang_shaped_line_below_the_first_line_is_reported(self):
        violations = find_hash_comment_violations("set -e\n#!/bin/sh\n")
        self.assertEqual([v.line_number for v in violations], [2])

    def test_comment_on_the_first_line_is_reported_when_not_a_shebang(self):
        violations = find_hash_comment_violations("# explanation\nset -e\n")
        self.assertEqual([v.line_number for v in violations], [1])


class HashAfterCodeIsNotReported(unittest.TestCase):
    def test_trailing_hash_is_not_reported(self):
        self.assertEqual(find_hash_comment_violations("check: test # trailing\n"), [])

    def test_hash_inside_a_command_is_not_reported(self):
        self.assertEqual(find_hash_comment_violations("    printf '#'\n"), [])


if __name__ == "__main__":
    unittest.main()
