from __future__ import annotations

import sys
from typing import List

from . import hash_source
from . import lean
from . import markdown_source


def report_lean(file_path: str, source_text: str) -> List[str]:
    return [
        f"{file_path}:{violation.line_number}:{violation.column_number}:"
        f" {violation.comment_kind}s are banned"
        for violation in lean.find_lean_comment_violations(source_text)
    ]


def report_markdown(file_path: str, source_text: str) -> List[str]:
    return [
        f"{file_path}:{violation.line_number}:{violation.column_number}: comments are banned"
        for violation in markdown_source.find_markdown_comment_violations(source_text)
    ]


def report_hash(file_path: str, source_text: str) -> List[str]:
    return [
        f"{file_path}:{violation.line_number}:{violation.column_number}: comments are banned"
        for violation in hash_source.find_unquoted_hash_comment_violations(source_text)
    ]


def report_gitignore(file_path: str, source_text: str) -> List[str]:
    return [
        f"{file_path}:{violation.line_number}:{violation.column_number}: comments are banned"
        for violation in hash_source.find_leading_hash_comment_violations(source_text)
    ]


REPORTERS = {
    "lean": report_lean,
    "markdown": report_markdown,
    "hash": report_hash,
    "gitignore": report_gitignore,
}


def main(argv: List[str]) -> int:
    if not argv:
        print("usage: check_one_kind KIND PATH...", file=sys.stderr)
        return 2

    kind = argv[0]
    reporter = REPORTERS.get(kind)
    if reporter is None:
        print(f"unknown kind {kind}", file=sys.stderr)
        return 2

    messages: List[str] = []
    for file_path in argv[1:]:
        try:
            with open(file_path, "r", encoding="utf-8") as opened:
                source_text = opened.read()
        except (UnicodeDecodeError, FileNotFoundError, IsADirectoryError):
            continue
        messages.extend(reporter(file_path, source_text))

    for message in messages:
        print(message)

    return 1 if messages else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
