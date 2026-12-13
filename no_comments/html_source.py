from __future__ import annotations

from typing import List, NamedTuple


class HtmlViolation(NamedTuple):
    line_number: int
    column_number: int


def find_html_comment_violations(source_text: str) -> List[HtmlViolation]:
    violations: List[HtmlViolation] = []

    for line_offset, line_text in enumerate(source_text.split("\n")):
        search_position = 0
        while True:
            found_at = line_text.find("<!--", search_position)
            if found_at == -1:
                break
            violations.append(HtmlViolation(line_offset + 1, found_at + 1))
            search_position = found_at + 4

    return violations
