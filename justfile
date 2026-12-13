check: self-check test

self-check:
    ./check.sh

test:
    python3 -m unittest discover --start-directory tests --top-level-directory .
