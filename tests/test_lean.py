import unittest

from no_comments.lean import find_lean_comment_violations


class LineCommentDetection(unittest.TestCase):
    def test_line_comment_is_reported_with_position(self):
        violations = find_lean_comment_violations("def answer := 42\ndef other := 1 -- why\n")
        self.assertEqual(len(violations), 1)
        self.assertEqual(violations[0].line_number, 2)
        self.assertEqual(violations[0].column_number, 16)
        self.assertEqual(violations[0].comment_kind, "line comment")

    def test_line_comment_at_start_of_file_is_reported(self):
        violations = find_lean_comment_violations("-- leading\ndef answer := 42\n")
        self.assertEqual([(v.line_number, v.column_number) for v in violations], [(1, 1)])

    def test_every_violation_is_reported(self):
        violations = find_lean_comment_violations("-- one\ndef a := 1 -- two\n/- three -/\n")
        self.assertEqual(len(violations), 3)

    def test_file_without_comments_has_no_violations(self):
        source_without_comments = "def compressedKeyLength (key : String) : Nat :=\n  key.length\n"
        self.assertEqual(find_lean_comment_violations(source_without_comments), [])


class BlockCommentDetection(unittest.TestCase):
    def test_block_comment_is_reported(self):
        violations = find_lean_comment_violations("/- explanation -/\ndef answer := 42\n")
        self.assertEqual([v.comment_kind for v in violations], ["block comment"])

    def test_doc_comment_is_reported(self):
        violations = find_lean_comment_violations("/-- explanation -/\ndef answer := 42\n")
        self.assertEqual([v.comment_kind for v in violations], ["doc comment"])

    def test_module_doc_comment_is_reported(self):
        violations = find_lean_comment_violations("/-! explanation -/\ndef answer := 42\n")
        self.assertEqual([v.comment_kind for v in violations], ["module doc comment"])

    def test_nested_block_comment_is_reported_once(self):
        violations = find_lean_comment_violations("/- outer /- inner -/ -- trailing\n-/\ndef answer := 42\n")
        self.assertEqual([v.comment_kind for v in violations], ["block comment"])

    def test_code_after_block_comment_is_still_scanned(self):
        violations = find_lean_comment_violations("/- first -/ def answer := 42 -- second\n")
        self.assertEqual([v.comment_kind for v in violations], ["block comment", "line comment"])

    def test_unterminated_block_comment_does_not_raise(self):
        violations = find_lean_comment_violations("/- never closed\ndef answer := 42\n")
        self.assertEqual(len(violations), 1)


class StringLiteralsAreNotComments(unittest.TestCase):
    def test_dashes_inside_string_are_not_a_comment(self):
        self.assertEqual(find_lean_comment_violations('def separator := "-- not a comment"\n'), [])

    def test_block_comment_opener_inside_string_is_not_a_comment(self):
        self.assertEqual(find_lean_comment_violations('def opener := "/- not a comment -/"\n'), [])

    def test_escaped_quote_inside_string_does_not_end_the_string(self):
        self.assertEqual(find_lean_comment_violations('def quoted := "a \\" -- still inside"\n'), [])

    def test_comment_after_a_string_is_reported(self):
        violations = find_lean_comment_violations('def separator := "--" -- trailing\n')
        self.assertEqual([(v.line_number, v.column_number) for v in violations], [(1, 23)])

    def test_unterminated_string_does_not_raise(self):
        self.assertEqual(find_lean_comment_violations('def broken := "unterminated\n'), [])


class RawStringLiteralsAreNotComments(unittest.TestCase):
    def test_dashes_inside_raw_string_are_not_a_comment(self):
        self.assertEqual(find_lean_comment_violations('def separator := r"-- not a comment"\n'), [])

    def test_dashes_inside_hashed_raw_string_are_not_a_comment(self):
        self.assertEqual(find_lean_comment_violations('def separator := r#"-- "not" a comment"#\n'), []) 

    def test_comment_after_raw_string_is_reported(self):
        violations = find_lean_comment_violations('def separator := r#"--"# -- trailing\n')
        self.assertEqual([v.comment_kind for v in violations], ["line comment"])

    def test_identifier_ending_in_r_does_not_start_a_raw_string(self):
        violations = find_lean_comment_violations('def separator := compressor"text" -- trailing\n')
        self.assertEqual([v.comment_kind for v in violations], ["line comment"])


class CharacterLiteralsAndPrimedIdentifiers(unittest.TestCase):
    def test_dash_character_literal_is_not_a_comment(self):
        self.assertEqual(find_lean_comment_violations("def dash := '-'\n"), [])

    def test_escaped_character_literal_is_not_a_comment(self):
        self.assertEqual(find_lean_comment_violations("def newline := '\\n'\n"), [])

    def test_comment_after_character_literal_is_reported(self):
        violations = find_lean_comment_violations("def dash := '-' -- trailing\n")
        self.assertEqual([v.comment_kind for v in violations], ["line comment"])

    def test_primed_identifier_does_not_hide_a_later_comment(self):
        violations = find_lean_comment_violations("def compressedKey' := 1 -- trailing\ndef other := 2\n")
        self.assertEqual([(v.line_number, v.comment_kind) for v in violations], [(1, "line comment")])


class GuillemetIdentifiers(unittest.TestCase):
    def test_dashes_inside_guillemet_identifier_are_not_a_comment(self):
        self.assertEqual(find_lean_comment_violations("def \u00abweird--name\u00bb := 1\n"), [])

    def test_comment_after_guillemet_identifier_is_reported(self):
        violations = find_lean_comment_violations("def \u00abweird--name\u00bb := 1 -- trailing\n")
        self.assertEqual([v.comment_kind for v in violations], ["line comment"])


if __name__ == "__main__":
    unittest.main()
