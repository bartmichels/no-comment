#!/bin/sh
set -u

repository_root="."
quiet_mode=0
script_directory=$(cd "$(dirname "$0")" && pwd)
work_directory=$(mktemp -d)
trap 'rm -rf "$work_directory"' EXIT

: > "$work_directory/allowed"
: > "$work_directory/unchecked"
: > "$work_directory/explicit"

while [ "$#" -gt 0 ]; do
    case "$1" in
        --root) repository_root="$2"; shift 2 ;;
        --allow) echo "$2" >> "$work_directory/allowed"; shift 2 ;;
        --unchecked-extension) echo "${2#.}" >> "$work_directory/unchecked"; shift 2 ;;
        --quiet) quiet_mode=1; shift ;;
        *) echo "$1" >> "$work_directory/explicit"; shift ;;
    esac
done

if [ -s "$work_directory/explicit" ]; then
    cp "$work_directory/explicit" "$work_directory/candidates"
else
    git -C "$repository_root" ls-files --cached --others --exclude-standard \
        > "$work_directory/candidates"
fi

if [ -s "$work_directory/allowed" ]; then
    grep -vxF -f "$work_directory/allowed" "$work_directory/candidates" \
        > "$work_directory/remaining" || true
else
    cp "$work_directory/candidates" "$work_directory/remaining"
fi

PYTHONPATH="$script_directory" python3 -m no_comment.classify \
    "$script_directory/languages.json" "$work_directory/unchecked" \
    < "$work_directory/remaining" > "$work_directory/classified"

while IFS="$(printf '\t')" read -r language candidate_path; do
    [ -n "$candidate_path" ] || continue
    echo "$candidate_path" >> "$work_directory/count.$language"
    case "$language" in
        exempt|unknown) ;;
        *) echo "$repository_root/$candidate_path" >> "$work_directory/files.$language" ;;
    esac
done < "$work_directory/classified"

exit_status=0

for file_list in "$work_directory"/files.*; do
    [ -e "$file_list" ] || continue
    language=$(basename "$file_list" | sed 's|^files\.||')
    language_script="$script_directory/languages/$language.sh"
    if [ ! -x "$language_script" ]; then
        echo "no checker for language $language"
        exit_status=1
        continue
    fi
    if ! tr '\n' '\0' < "$file_list" | xargs -0 "$language_script"; then
        exit_status=1
    fi
done

if [ -f "$work_directory/count.unknown" ]; then
    while IFS= read -r unknown_path; do
        echo "$unknown_path: no entry in languages.json for this file type;" \
             "add one, or pass --unchecked-extension, or pass --allow"
    done < "$work_directory/count.unknown"
    exit_status=1
fi

if [ "$quiet_mode" -eq 0 ]; then
    summary=""
    for count_file in "$work_directory"/count.*; do
        [ -e "$count_file" ] || continue
        language=$(basename "$count_file" | sed 's|^count\.||')
        if [ "$language" = "unknown" ]; then continue; fi
        count=$(wc -l < "$count_file" | tr -d ' ')
        summary="$summary$count $language, "
    done
    if [ -f "$work_directory/count.unknown" ]; then
        unknown_count=$(wc -l < "$work_directory/count.unknown" | tr -d ' ')
    else
        unknown_count=0
    fi
    echo "scanned $summary$unknown_count unknown" >&2
fi

exit "$exit_status"
