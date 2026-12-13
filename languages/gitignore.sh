#!/bin/sh
set -eu

language_directory=$(cd "$(dirname "$0")" && pwd)
PYTHONPATH="$language_directory/.." exec python3 -m no_comment.check_one_kind gitignore "$@"
