from __future__ import annotations

import typing

TRIPLE_QUOTE_DELIMITERS = ('"""', "'''")


class HashViolation(typing.NamedTuple):
    line_number: int
    column_number: int


def find_leading_hash_comment_violations(source_text: str) -> typing.List[HashViolation]:
    violations: typing.List[HashViolation] = []

    for line_index, line_content in enumerate(source_text.splitlines()):
        line_number = line_index + 1
        stripped_line = line_content.lstrip()

        if not stripped_line or stripped_line[0] != "#":
            continue

        if line_number == 1 and stripped_line.startswith("#!"):
            continue

        leading_whitespace_count = len(line_content) - len(stripped_line)
        violations.append(
            HashViolation(
                line_number=line_number,
                column_number=leading_whitespace_count + 1))

    return violations


def find_unquoted_hash_comment_violations(source_text: str) -> typing.List[HashViolation]:
    violations: typing.List[HashViolation] = []
    total_length = len(source_text)
    position = 0
    line_number = 1
    line_start_position = 0

    while position < total_length:
        character = source_text[position]

        if character == "\n":
            line_number += 1
            position += 1
            line_start_position = position
            continue

        opened_delimiter = None
        for delimiter in TRIPLE_QUOTE_DELIMITERS:
            if source_text.startswith(delimiter, position):
                opened_delimiter = delimiter
                break

        if opened_delimiter is not None:
            position += 3
            while position < total_length and not source_text.startswith(
                    opened_delimiter, position):
                if source_text[position] == "\n":
                    line_number += 1
                    line_start_position = position + 1
                position += 1
            position = min(position + 3, total_length)
            continue

        if character == "'":
            position += 1
            while position < total_length and source_text[position] not in ("'", "\n"):
                position += 1
            if position < total_length and source_text[position] == "'":
                position += 1
            continue

        if character == '"':
            position += 1
            while position < total_length and source_text[position] not in ('"', "\n"):
                if source_text[position] == "\\":
                    position += 1
                position += 1
            if position < total_length and source_text[position] == '"':
                position += 1
            continue

        if character == "#":
            text_before_on_line = source_text[line_start_position:position]
            is_shebang = (
                line_number == 1
                and text_before_on_line.strip() == ""
                and source_text.startswith("#!", position))

            if not is_shebang:
                violations.append(
                    HashViolation(
                        line_number=line_number,
                        column_number=position - line_start_position + 1))

            while position < total_length and source_text[position] != "\n":
                position += 1
            continue

        position += 1

    return violations
