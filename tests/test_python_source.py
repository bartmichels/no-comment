import unittest

from no_comments.python_source import (
    find_all_python_violations,
    find_python_comment_violations,
    find_python_docstring_violations,
)


class CommentDetection(unittest.TestCase):
    def test_comment_is_reported(self):
        violations = find_python_comment_violations("value = 1\n# explanation\n")
        self.assertEqual([v.line_number for v in violations], [2])

    def test_trailing_comment_is_reported(self):
        violations = find_python_comment_violations("value = 1  # explanation\n")
        self.assertEqual([v.line_number for v in violations], [1])

    def test_shebang_on_the_first_line_is_allowed(self):
        self.assertEqual(find_python_comment_violations("#!/usr/bin/env python3\nvalue = 1\n"), [])

    def test_shebang_shaped_line_below_the_first_is_reported(self):
        violations = find_python_comment_violations("value = 1\n#!/usr/bin/env python3\n")
        self.assertEqual([v.line_number for v in violations], [2])

    def test_hash_inside_a_string_is_not_a_comment(self):
        self.assertEqual(find_python_comment_violations('value = "# not a comment"\n'), [])

    def test_hash_inside_a_triple_quoted_string_is_not_a_comment(self):
        source = 'value = """\n# not a comment\n"""\n'
        self.assertEqual(find_python_comment_violations(source), [])

    def test_unparseable_source_reports_nothing_rather_than_raising(self):
        self.assertEqual(find_python_comment_violations("def broken(\n"), [])


class DocstringDetection(unittest.TestCase):
    def test_module_docstring_is_reported(self):
        violations = find_python_docstring_violations('"""module"""\nvalue = 1\n')
        self.assertEqual([v.line_number for v in violations], [1])

    def test_function_docstring_is_reported(self):
        source = 'def compute():\n    """explanation"""\n    return 1\n'
        violations = find_python_docstring_violations(source)
        self.assertEqual([v.line_number for v in violations], [2])

    def test_class_docstring_is_reported(self):
        source = 'class Thing:\n    """explanation"""\n    value = 1\n'
        violations = find_python_docstring_violations(source)
        self.assertEqual([v.line_number for v in violations], [2])

    def test_async_function_docstring_is_reported(self):
        source = 'async def compute():\n    """explanation"""\n    return 1\n'
        violations = find_python_docstring_violations(source)
        self.assertEqual([v.line_number for v in violations], [2])

    def test_assigned_string_is_not_a_docstring(self):
        self.assertEqual(find_python_docstring_violations('value = """text"""\n'), [])

    def test_source_without_docstrings_is_clean(self):
        source = 'def compute():\n    return 1\n'
        self.assertEqual(find_python_docstring_violations(source), [])

    def test_syntax_error_reports_nothing_rather_than_raising(self):
        self.assertEqual(find_python_docstring_violations("def broken(\n"), [])


class CombinedViolations(unittest.TestCase):
    def test_comments_and_docstrings_are_reported_together_in_order(self):
        source = '"""module"""\n# explanation\nvalue = 1\n'
        violations = find_all_python_violations(source)
        self.assertEqual([(v.line_number, v.violation_kind) for v in violations],
                         [(1, "docstring"), (2, "comment")])

    def test_clean_source_has_no_violations(self):
        self.assertEqual(find_all_python_violations("value = 1\n"), [])


if __name__ == "__main__":
    unittest.main()
