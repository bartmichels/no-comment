#!/bin/sh
set -eu

language_directory=$(dirname "$0")
rule_directory="$language_directory/../ast-grep-rules"
found_any=0

for file_path in "$@"; do
    if ! ast-grep scan --rule "$rule_directory/html.yml" --stdin < "$file_path" 2>/dev/null \
        | sed "s|STDIN|$file_path|" | grep . ; then
        continue
    fi
    found_any=1
done

exit "$found_any"
