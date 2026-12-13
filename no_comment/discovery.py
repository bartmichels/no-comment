from __future__ import annotations

import subprocess
import os
from typing import List


def list_repository_files(root_directory: str) -> List[str]:
    result = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"],
        capture_output=True,
        cwd=root_directory,
        text=False,
    )

    file_paths_as_bytes = result.stdout.split(b"\0")
    file_paths = [
        file_path.decode("utf-8")
        for file_path in file_paths_as_bytes
        if file_path
    ]

    return sorted(file_paths)


HASH_COMMENT_FILE_NAMES = frozenset({
    "justfile",
    ".gitignore",
    ".gitattributes",
    "lean-toolchain",
    "Dockerfile",
    ".dockerignore",
    ".editorconfig",
})

HASH_COMMENT_EXTENSIONS = frozenset({
    ".sh",
    ".bash",
    ".zsh",
    ".yml",
    ".yaml",
    ".toml",
    ".cfg",
    ".ini",
    ".conf",
})

PYTHON_EXTENSIONS = frozenset({".py"})

LEAN_EXTENSIONS = frozenset({".lean"})

HTML_COMMENT_EXTENSIONS = frozenset({".md", ".markdown", ".html", ".htm", ".xml", ".svg"})

EXTENSIONS_WITHOUT_COMMENT_SYNTAX = frozenset({
    ".json",
    ".txt",
    ".lock",
    ".csv",
    ".tsv",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".ico",
    ".webp",
    ".pdf",
    ".zip",
    ".gz",
    ".woff",
    ".woff2",
    ".ttf",
    ".otf",
    ".olean",
    ".wasm",
})


def extension_of(path: str) -> str:
    _, extension = os.path.splitext(path)
    return extension.lower()


def normalise_extension(extension: str) -> str:
    lowercased = extension.lower()
    if lowercased and not lowercased.startswith("."):
        return "." + lowercased
    return lowercased


def classify_file(path: str, unchecked_extensions: frozenset = frozenset()) -> str:
    base_name = os.path.basename(path)

    if base_name in HASH_COMMENT_FILE_NAMES:
        return "hash"

    lowercased_extension = extension_of(path)

    if lowercased_extension in PYTHON_EXTENSIONS:
        return "python"

    if lowercased_extension in LEAN_EXTENSIONS:
        return "lean"

    if lowercased_extension in HASH_COMMENT_EXTENSIONS:
        return "hash"

    if lowercased_extension in HTML_COMMENT_EXTENSIONS:
        return "html"

    if lowercased_extension in EXTENSIONS_WITHOUT_COMMENT_SYNTAX:
        return "exempt"

    if lowercased_extension in unchecked_extensions:
        return "exempt"

    return "unknown"

