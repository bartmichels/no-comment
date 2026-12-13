from __future__ import annotations

import sys
import subprocess
import re
from typing import NamedTuple, List


class LeanCommentViolation(NamedTuple):
    line_number: int
    column_number: int
    comment_kind: str


def character_literal_match(source_text: str, start_index: int) -> int:
    if start_index >= len(source_text) or source_text[start_index] != '\'':
        return 0

    pattern = r"'(?:\\(?:x[0-9A-Fa-f]{2}|u[0-9A-Fa-f]{4}|.)|[^'\\])'"
    match = re.match(pattern, source_text[start_index:])

    if match:
        return len(match.group(0))

    return 0


def find_lean_comment_violations(source_text: str) -> List[LeanCommentViolation]:
    violations: List[LeanCommentViolation] = []
    position = 0
    line_number = 1
    column_number = 1

    while position < len(source_text):
        current_character = source_text[position]

        if current_character == '\n':
            line_number += 1
            column_number = 1
            position += 1
            continue

        if current_character == '"':
            position += 1
            column_number += 1

            while position < len(source_text):
                current_character = source_text[position]
                if current_character == '\\' and position + 1 < len(source_text):
                    position += 2
                    column_number += 2
                elif current_character == '"':
                    position += 1
                    column_number += 1
                    break
                elif current_character == '\n':
                    line_number += 1
                    column_number = 1
                    position += 1
                else:
                    position += 1
                    column_number += 1
            continue

        if current_character == 'r':
            is_preceded_by_identifier_character = (
                position > 0 and
                source_text[position - 1] in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_\'!?'
            )

            if not is_preceded_by_identifier_character:
                hash_count = 0
                lookahead_position = position + 1
                while lookahead_position < len(source_text) and source_text[lookahead_position] == '#':
                    hash_count += 1
                    lookahead_position += 1

                if lookahead_position < len(source_text) and source_text[lookahead_position] == '"':
                    position = lookahead_position + 1
                    column_number += (hash_count + 2)

                    while position < len(source_text):
                        if source_text[position] == '"':
                            closing_hash_count = 0
                            closing_lookahead = position + 1
                            while closing_lookahead < len(source_text) and source_text[closing_lookahead] == '#':
                                closing_hash_count += 1
                                closing_lookahead += 1

                            if closing_hash_count == hash_count:
                                position = closing_lookahead
                                column_number += (1 + closing_hash_count)
                                break
                            else:
                                position += 1
                                column_number += 1
                        elif source_text[position] == '\n':
                            line_number += 1
                            column_number = 1
                            position += 1
                        else:
                            position += 1
                            column_number += 1
                    continue

        if current_character == '\'':
            is_preceded_by_identifier_character = (
                position > 0 and
                source_text[position - 1] in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_\'!?'
            )

            if not is_preceded_by_identifier_character:
                character_literal_length = character_literal_match(source_text, position)
                if character_literal_length > 0:
                    position += character_literal_length
                    column_number += character_literal_length
                    continue

        if current_character == '«':
            position += 1
            column_number += 1
            while position < len(source_text):
                if source_text[position] == '»':
                    position += 1
                    column_number += 1
                    break
                elif source_text[position] == '\n':
                    line_number += 1
                    column_number = 1
                    position += 1
                else:
                    position += 1
                    column_number += 1
            continue

        if position + 1 < len(source_text) and source_text[position:position+2] == '--':
            violations.append(LeanCommentViolation(
                line_number=line_number,
                column_number=column_number,
                comment_kind='line comment'
            ))

            while position < len(source_text) and source_text[position] != '\n':
                position += 1

            if position < len(source_text) and source_text[position] == '\n':
                position += 1
                line_number += 1
                column_number = 1
            continue

        if position + 2 < len(source_text) and source_text[position:position+3] == '/--':
            violations.append(LeanCommentViolation(
                line_number=line_number,
                column_number=column_number,
                comment_kind='doc comment'
            ))

            position += 3
            column_number += 3
            block_depth = 1

            while position < len(source_text) and block_depth > 0:
                if position + 1 < len(source_text) and source_text[position:position+2] == '/-':
                    block_depth += 1
                    position += 2
                    column_number += 2
                elif position + 1 < len(source_text) and source_text[position:position+2] == '-/':
                    block_depth -= 1
                    position += 2
                    column_number += 2
                elif source_text[position] == '\n':
                    line_number += 1
                    column_number = 1
                    position += 1
                else:
                    position += 1
                    column_number += 1
            continue

        if position + 2 < len(source_text) and source_text[position:position+3] == '/-!':
            violations.append(LeanCommentViolation(
                line_number=line_number,
                column_number=column_number,
                comment_kind='module doc comment'
            ))

            position += 3
            column_number += 3
            block_depth = 1

            while position < len(source_text) and block_depth > 0:
                if position + 1 < len(source_text) and source_text[position:position+2] == '/-':
                    block_depth += 1
                    position += 2
                    column_number += 2
                elif position + 1 < len(source_text) and source_text[position:position+2] == '-/':
                    block_depth -= 1
                    position += 2
                    column_number += 2
                elif source_text[position] == '\n':
                    line_number += 1
                    column_number = 1
                    position += 1
                else:
                    position += 1
                    column_number += 1
            continue

        if position + 1 < len(source_text) and source_text[position:position+2] == '/-':
            violations.append(LeanCommentViolation(
                line_number=line_number,
                column_number=column_number,
                comment_kind='block comment'
            ))

            position += 2
            column_number += 2
            block_depth = 1

            while position < len(source_text) and block_depth > 0:
                if position + 1 < len(source_text) and source_text[position:position+2] == '/-':
                    block_depth += 1
                    position += 2
                    column_number += 2
                elif position + 1 < len(source_text) and source_text[position:position+2] == '-/':
                    block_depth -= 1
                    position += 2
                    column_number += 2
                elif source_text[position] == '\n':
                    line_number += 1
                    column_number = 1
                    position += 1
                else:
                    position += 1
                    column_number += 1
            continue

        position += 1
        column_number += 1

    return violations


def main(argv: List[str]) -> int:
    if not argv:
        try:
            result = subprocess.run(
                ['git', 'ls-files', '--cached', '--others', '--exclude-standard', '-z'],
                capture_output=True,
                text=False,
                cwd='.'
            )
            files_to_check = [
                file_path.decode('utf-8') for file_path in result.stdout.split(b'\0')
                if file_path and file_path.decode('utf-8').endswith('.lean')
            ]
        except Exception:
            files_to_check = []
    else:
        files_to_check = argv

    any_violation_found = False

    for file_path in files_to_check:
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                source_text = file.read()
        except FileNotFoundError:
            print(f'{file_path}: no such file', file=sys.stderr)
            any_violation_found = True
            continue

        violations = find_lean_comment_violations(source_text)

        for violation in violations:
            print(f'{file_path}:{violation.line_number}:{violation.column_number}: Lean comments are banned: found {violation.comment_kind}')
            any_violation_found = True

    return 1 if any_violation_found else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
