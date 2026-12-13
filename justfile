check: self-check test

self-check:
    python3 -m no_comments

test:
    python3 -m unittest discover --start-directory tests --top-level-directory .
