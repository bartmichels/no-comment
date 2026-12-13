import unittest

from no_comments.html_source import find_html_comment_violations


class HtmlCommentDetection(unittest.TestCase):
    def test_a_comment_is_reported_with_its_position(self):
        violations = find_html_comment_violations("<p>text</p>\n<!-- explanation -->\n")
        self.assertEqual([(v.line_number, v.column_number) for v in violations], [(2, 1)])

    def test_a_trailing_comment_is_reported(self):
        violations = find_html_comment_violations("<p>text</p> <!-- explanation -->\n")
        self.assertEqual([(v.line_number, v.column_number) for v in violations], [(1, 13)])

    def test_several_comments_on_one_line_are_all_reported(self):
        violations = find_html_comment_violations("<!-- one --> text <!-- two -->\n")
        self.assertEqual([v.column_number for v in violations], [1, 19])

    def test_markup_without_comments_is_clean(self):
        self.assertEqual(find_html_comment_violations("# Heading\n\ntext\n"), [])

    def test_an_unclosed_comment_opener_is_still_reported(self):
        violations = find_html_comment_violations("<!-- never closed\n")
        self.assertEqual([v.line_number for v in violations], [1])


if __name__ == "__main__":
    unittest.main()
