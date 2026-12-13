#!/bin/sh
set -eu

exec "$(cd "$(dirname "$0")" && pwd)/../ast-grep-scan.sh" typescript "$@"
