# no-comment

Command line tool to check that a directory contains no comments.

## Usage

```sh
./check.sh --root path/to/repository
```

Files are listed with `git ls-files --cached --others --exclude-standard`. Each file is
routed to a language by its extension or its name, and checked with a real grammar:
`ast-grep` where one exists, a hand written reader otherwise. A file whose type has no
reader is passed over and counted as unknown.

Findings print one line each, and a summary goes to standard error:

```
scanned 32 bash, 2 exempt, 13 python, 30 yaml, 0 unknown
```

Command options:

* `--root`: Directory to check, default the working directory.
* `--allow`: Path permitted to contain comments, repeatable.
* `--unchecked-extension`: Extension to accept without a comment strategy, repeatable.
* `--quiet`: Suppress the summary line.

Not treated as comments: a leading `#!` shebang, and a version comment after a
40 character commit hash on a YAML `uses:` line.

## Installation

### GitHub Actions

```yaml
- uses: bartmichels/no-comment@v0.0.3
```

Inputs: `root`, `allow`, `unchecked-extensions`. The latter two take space separated lists.

### Git

```
git clone https://github.com/bartmichels/no-comment.git && npm install --global @ast-grep/cli
```

Requires `python3` and `ast-grep`.

## Licence

MIT.
