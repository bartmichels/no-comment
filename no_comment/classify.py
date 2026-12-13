from __future__ import annotations

import json
import os
import sys
from typing import Dict, List


def load_language_map(map_path: str) -> Dict[str, Dict[str, str]]:
    with open(map_path, "r", encoding="utf-8") as opened:
        return json.load(opened)


def language_for_path(language_map: Dict[str, Dict[str, str]], path: str,
                      unchecked_extensions: List[str]) -> str:
    base_name = os.path.basename(path)

    by_file_name = language_map.get("fileNames", {})
    if base_name in by_file_name:
        return by_file_name[base_name]

    _, dotted_extension = os.path.splitext(base_name)
    extension = dotted_extension[1:].lower()

    if extension and extension in unchecked_extensions:
        return "exempt"

    return language_map.get("extensions", {}).get(extension, "unknown")


def main(argv: List[str]) -> int:
    if len(argv) < 1:
        print("usage: classify MAP_FILE [UNCHECKED_FILE]", file=sys.stderr)
        return 2

    language_map = load_language_map(argv[0])

    unchecked_extensions: List[str] = []
    if len(argv) > 1 and os.path.exists(argv[1]):
        with open(argv[1], "r", encoding="utf-8") as opened:
            unchecked_extensions = [line.strip().lstrip(".").lower()
                                    for line in opened if line.strip()]

    for line in sys.stdin:
        candidate_path = line.rstrip("\n")
        if not candidate_path:
            continue
        print(language_for_path(language_map, candidate_path, unchecked_extensions)
              + "\t" + candidate_path)

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
