import unittest

from no_comment.hash_source import (
    find_leading_hash_comment_violations,
    find_unquoted_hash_comment_violations,
)


class LeadingHashRule(unittest.TestCase):
    def test_a_leading_comment_is_reported(self):
        violations = find_leading_hash_comment_violations("# explanation\npattern\n")
        self.assertEqual([(v.line_number, v.column_number) for v in violations], [(1, 1)])

    def test_an_indented_comment_is_reported(self):
        violations = find_leading_hash_comment_violations("pattern\n    # explanation\n")
        self.assertEqual([(v.line_number, v.column_number) for v in violations], [(2, 5)])

    def test_a_hash_after_text_is_content_rather_than_a_comment(self):
        self.assertEqual(find_leading_hash_comment_violations("pattern # literal\n"), [])

    def test_a_shebang_on_line_one_is_allowed(self):
        self.assertEqual(find_leading_hash_comment_violations("#!/bin/sh\npattern\n"), [])

    def test_a_shebang_below_line_one_is_reported(self):
        violations = find_leading_hash_comment_violations("pattern\n#!/bin/sh\n")
        self.assertEqual([v.line_number for v in violations], [2])

    def test_blank_lines_are_not_reported(self):
        self.assertEqual(find_leading_hash_comment_violations("\n\n   \n"), [])


class UnquotedHashRule(unittest.TestCase):
    def test_a_trailing_comment_is_reported(self):
        violations = find_unquoted_hash_comment_violations("key = 1 # explanation\n")
        self.assertEqual([(v.line_number, v.column_number) for v in violations], [(1, 9)])

    def test_a_leading_comment_is_reported(self):
        violations = find_unquoted_hash_comment_violations("# explanation\nkey = 1\n")
        self.assertEqual([v.line_number for v in violations], [1])

    def test_a_hash_inside_a_basic_string_is_not_a_comment(self):
        self.assertEqual(find_unquoted_hash_comment_violations('name = "# not a comment"\n'), [])

    def test_a_hash_inside_a_literal_string_is_not_a_comment(self):
        self.assertEqual(find_unquoted_hash_comment_violations("name = '# not a comment'\n"), [])

    def test_a_hash_inside_a_triple_quoted_string_is_not_a_comment(self):
        source = 'name = """\n# not a comment\n"""\n'
        self.assertEqual(find_unquoted_hash_comment_violations(source), [])

    def test_a_hash_inside_a_triple_quoted_literal_string_is_not_a_comment(self):
        source = "name = '''\n# not a comment\n'''\n"
        self.assertEqual(find_unquoted_hash_comment_violations(source), [])

    def test_an_escaped_quote_does_not_end_a_basic_string(self):
        self.assertEqual(find_unquoted_hash_comment_violations('name = "a \\" # inside"\n'), [])

    def test_a_comment_after_a_string_is_reported(self):
        violations = find_unquoted_hash_comment_violations('name = "value" # explanation\n')
        self.assertEqual([v.line_number for v in violations], [1])

    def test_a_shebang_on_line_one_is_allowed(self):
        self.assertEqual(find_unquoted_hash_comment_violations("#!/bin/sh\nkey = 1\n"), [])

    def test_source_without_comments_is_clean(self):
        self.assertEqual(find_unquoted_hash_comment_violations('name = "value"\nkey = 1\n'), [])


if __name__ == "__main__":
    unittest.main()
