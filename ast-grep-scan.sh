#!/bin/sh
set -eu

language_name="$1"
shift

script_directory=$(cd "$(dirname "$0")" && pwd)
rule_file="$script_directory/ast-grep-rules/$language_name.yml"
found_any=0

for file_path in "$@"; do
    if ast-grep scan --rule "$rule_file" --stdin < "$file_path" 2>/dev/null \
        | sed "s|STDIN|$file_path|" | grep . ; then
        found_any=1
    fi
done

exit "$found_any"
