#!/bin/sh
set -eu

language_directory=$(cd "$(dirname "$0")" && pwd)
rule_directory="$language_directory/../ast-grep-rules"
found_any=0

for rule_name in python python-docstrings; do
    for file_path in "$@"; do
        if ast-grep scan --rule "$rule_directory/$rule_name.yml" --stdin < "$file_path" 2>/dev/null \
            | sed "s|STDIN|$file_path|" | grep . ; then
            found_any=1
        fi
    done
done

exit "$found_any"
