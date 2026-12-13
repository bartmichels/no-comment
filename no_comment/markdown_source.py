from __future__ import annotations

import typing


class MarkdownViolation(typing.NamedTuple):
    line_number: int
    column_number: int


def find_markdown_comment_violations(source_text: str) -> typing.List[MarkdownViolation]:
    violations: typing.List[MarkdownViolation] = []
    lines = source_text.splitlines(keepends=False)

    inside_fenced_block = False
    fence_character: typing.Optional[str] = None

    for line_index, line_content in enumerate(lines):
        line_number = line_index + 1
        stripped_line = line_content.lstrip()
        leading_spaces = len(line_content) - len(stripped_line)

        fence_start_match_length = 0
        if stripped_line and stripped_line[0] in ("`", "~"):
            fence_char = stripped_line[0]
            for character in stripped_line:
                if character == fence_char:
                    fence_start_match_length += 1
                else:
                    break

        is_fence_line = fence_start_match_length >= 3

        if is_fence_line:
            fence_char = stripped_line[0]

            if inside_fenced_block and fence_char == fence_character:
                inside_fenced_block = False
                fence_character = None
            elif not inside_fenced_block:
                inside_fenced_block = True
                fence_character = fence_char

            continue

        if inside_fenced_block:
            continue

        is_indented_code_block = leading_spaces >= 4

        if is_indented_code_block:
            continue

        column_index = 0
        while column_index + 3 < len(line_content):
            if line_content[column_index:column_index+4] == "<!--":
                violations.append(MarkdownViolation(line_number=line_number, column_number=column_index + 1))
            column_index += 1

    return violations
