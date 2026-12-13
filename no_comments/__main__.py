from __future__ import annotations

import os
import sys
from typing import Dict, FrozenSet, List, Tuple

from . import discovery
from . import hash_source
from . import html_source
from . import lean
from . import python_source

FILE_KINDS_COUNTED = ("python", "lean", "hash", "html", "exempt", "unknown")


def check_paths(
    root_directory: str,
    paths: List[str],
    allowed_paths: FrozenSet[str] = frozenset(),
    unchecked_extensions: FrozenSet[str] = frozenset(),
) -> Tuple[List[str], Dict[str, int], List[str]]:
    messages: List[str] = []
    counts: Dict[str, int] = {kind: 0 for kind in FILE_KINDS_COUNTED}
    unreadable_paths: List[str] = []

    for file_path in paths:
        if file_path in allowed_paths:
            continue

        file_kind = discovery.classify_file(file_path, unchecked_extensions)
        counts[file_kind] += 1

        if file_kind == "exempt":
            continue

        if file_kind == "unknown":
            extension = discovery.extension_of(file_path)
            described = extension if extension else "no extension"
            messages.append(
                f"{file_path}: {described} has no comment strategy;"
                " add one, or pass --unchecked-extension, or pass --allow"
            )
            continue

        try:
            with open(os.path.join(root_directory, file_path), "r", encoding="utf-8") as opened:
                source_text = opened.read()
        except (UnicodeDecodeError, FileNotFoundError, IsADirectoryError):
            unreadable_paths.append(file_path)
            counts[file_kind] -= 1
            continue

        if file_kind == "python":
            for violation in python_source.find_all_python_violations(source_text):
                messages.append(
                    f"{file_path}:{violation.line_number}:{violation.column_number}:"
                    f" {violation.violation_kind}s are banned"
                )

        elif file_kind == "lean":
            for violation in lean.find_lean_comment_violations(source_text):
                messages.append(
                    f"{file_path}:{violation.line_number}:{violation.column_number}:"
                    f" {violation.comment_kind}s are banned"
                )

        elif file_kind == "hash":
            for violation in hash_source.find_hash_comment_violations(source_text):
                messages.append(f"{file_path}:{violation.line_number}: comments are banned")

        elif file_kind == "html":
            for violation in html_source.find_html_comment_violations(source_text):
                messages.append(
                    f"{file_path}:{violation.line_number}:{violation.column_number}:"
                    " comments are banned")

    return messages, counts, unreadable_paths


def summarise(counts: Dict[str, int], unreadable_paths: List[str]) -> str:
    described = ", ".join(f"{counts[kind]} {kind}" for kind in FILE_KINDS_COUNTED)
    if unreadable_paths:
        return f"scanned {described}; {len(unreadable_paths)} unreadable"
    return f"scanned {described}"


def main(argv: List[str]) -> int:
    root_directory = "."
    quiet_mode = False
    allowed_paths: List[str] = []
    unchecked_extensions: List[str] = []
    explicit_paths: List[str] = []

    argument_index = 0
    while argument_index < len(argv):
        argument = argv[argument_index]
        has_value = argument_index + 1 < len(argv)

        if argument == "--root" and has_value:
            root_directory = argv[argument_index + 1]
            argument_index += 2
        elif argument == "--allow" and has_value:
            allowed_paths.append(argv[argument_index + 1])
            argument_index += 2
        elif argument == "--unchecked-extension" and has_value:
            unchecked_extensions.append(
                discovery.normalise_extension(argv[argument_index + 1]))
            argument_index += 2
        elif argument == "--quiet":
            quiet_mode = True
            argument_index += 1
        else:
            explicit_paths.append(argument)
            argument_index += 1

    if explicit_paths:
        paths_to_check = explicit_paths
    else:
        paths_to_check = discovery.list_repository_files(root_directory)

    messages, counts, unreadable_paths = check_paths(
        root_directory,
        paths_to_check,
        frozenset(allowed_paths),
        frozenset(unchecked_extensions))

    for message in messages:
        print(message)

    if not quiet_mode:
        print(summarise(counts, unreadable_paths), file=sys.stderr)

    return 1 if messages else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
