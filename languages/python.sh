#!/bin/sh
set -eu

script_directory=$(cd "$(dirname "$0")" && pwd)
status=0
"$script_directory/../ast-grep-scan.sh" python "$@" || status=1
"$script_directory/../ast-grep-scan.sh" python-docstrings "$@" || status=1
exit "$status"
