import unittest

from no_comment.markdown_source import find_markdown_comment_violations


class MarkdownCommentDetection(unittest.TestCase):
    def test_a_comment_is_reported(self):
        violations = find_markdown_comment_violations("text\n<!-- explanation -->\n")
        self.assertEqual([(v.line_number, v.column_number) for v in violations], [(2, 1)])

    def test_several_comments_on_one_line_are_all_reported(self):
        violations = find_markdown_comment_violations("<!-- one --> text <!-- two -->\n")
        self.assertEqual([v.column_number for v in violations], [1, 19])

    def test_a_comment_inside_a_backtick_fence_is_not_reported(self):
        source = "text\n```\n<!-- inside a fence -->\n```\n"
        self.assertEqual(find_markdown_comment_violations(source), [])

    def test_a_comment_inside_a_tilde_fence_is_not_reported(self):
        source = "text\n~~~\n<!-- inside a fence -->\n~~~\n"
        self.assertEqual(find_markdown_comment_violations(source), [])

    def test_a_comment_after_a_closed_fence_is_reported(self):
        source = "```\ncode\n```\n<!-- explanation -->\n"
        violations = find_markdown_comment_violations(source)
        self.assertEqual([v.line_number for v in violations], [4])

    def test_a_comment_inside_an_indented_code_block_is_not_reported(self):
        self.assertEqual(find_markdown_comment_violations("text\n\n    <!-- indented -->\n"), [])

    def test_markdown_without_comments_is_clean(self):
        self.assertEqual(find_markdown_comment_violations("# Heading\n\ntext\n"), [])


if __name__ == "__main__":
    unittest.main()
