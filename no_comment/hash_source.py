from __future__ import annotations

from typing import NamedTuple, List


class HashViolation(NamedTuple):
    line_number: int
    line_text: str


def find_hash_comment_violations(source_text: str) -> List[HashViolation]:
    violations: List[HashViolation] = []
    lines = source_text.splitlines(keepends=True)

    for line_index, line_content in enumerate(lines):
        line_number = line_index + 1
        stripped_line = line_content.lstrip()

        if not stripped_line:
            continue

        if stripped_line[0] != "#":
            continue

        is_shebang_on_first_line = (
            line_number == 1 and stripped_line.startswith("#!")
        )

        if is_shebang_on_first_line:
            continue

        violations.append(HashViolation(line_number=line_number, line_text=line_content))

    return violations
