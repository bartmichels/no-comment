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

classify_path() {
    base_name="${1##*/}"
    case "$base_name" in
        *.*) extension="${base_name##*.}" ;;
        *) extension="" ;;
    esac

    if [ -n "$extension" ] && grep -qxF "$extension" "$work_directory/unchecked"; then
        echo exempt
        return
    fi

    case "$base_name" in
        .gitignore|.dockerignore|.editorconfig) echo gitignore; return ;;
        justfile|Justfile|.gitattributes|Dockerfile) echo hash; return ;;
        lean-toolchain|LICENSE) echo exempt; return ;;
    esac

    case "$extension" in
        py) echo python ;;
        sh|bash|zsh) echo bash ;;
        yml|yaml) echo yaml ;;
        html|htm|xml|svg) echo html ;;
        md|markdown) echo markdown ;;
        lean) echo lean ;;
        toml|ini|cfg|conf) echo hash ;;
        json|txt|lock|csv|tsv|png|jpg|jpeg|gif|ico|webp|pdf|zip|gz|woff|woff2|ttf|otf|olean|wasm)
            echo exempt ;;
        *) echo unknown ;;
    esac
}

if [ -s "$work_directory/explicit" ]; then
    cp "$work_directory/explicit" "$work_directory/candidates"
else
    git -C "$repository_root" ls-files --cached --others --exclude-standard \
        > "$work_directory/candidates"
fi

while IFS= read -r candidate_path; do
    [ -n "$candidate_path" ] || continue
    if grep -qxF "$candidate_path" "$work_directory/allowed"; then continue; fi
    language=$(classify_path "$candidate_path")
    echo "$candidate_path" >> "$work_directory/count.$language"
    case "$language" in
        exempt) ;;
        unknown) ;;
        *) echo "$repository_root/$candidate_path" >> "$work_directory/files.$language" ;;
    esac
done < "$work_directory/candidates"

exit_status=0

for language in python bash yaml html markdown lean hash gitignore; do
    file_list="$work_directory/files.$language"
    [ -f "$file_list" ] || continue
    if ! tr '\n' '\0' < "$file_list" \
        | xargs -0 "$script_directory/languages/$language.sh"; then
        exit_status=1
    fi
done

if [ -f "$work_directory/count.unknown" ]; then
    while IFS= read -r unknown_path; do
        echo "$unknown_path: no comment strategy for this extension;" \
             "add one, or pass --unchecked-extension, or pass --allow"
    done < "$work_directory/count.unknown"
    exit_status=1
fi

if [ "$quiet_mode" -eq 0 ]; then
    summary=""
    for language in python bash yaml html markdown lean hash gitignore exempt unknown; do
        count_file="$work_directory/count.$language"
        if [ -f "$count_file" ]; then
            count=$(wc -l < "$count_file" | tr -d ' ')
        else
            count=0
        fi
        summary="$summary$count $language, "
    done
    echo "scanned ${summary%, }" >&2
fi

exit "$exit_status"
