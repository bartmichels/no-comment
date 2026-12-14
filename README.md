# no-comment

Checks that a repository contains no comments.

The premise is that a comment is a name that was never given. If a block of
code needs a sentence of prose to be understood, that sentence is the name of
a function waiting to be extracted, and extracting it puts the explanation
somewhere the compiler can check and the reader cannot skip. Comments drift
away from the code they describe; names do not.

## Use it as an action

```yaml
- uses: bartmichels/no-comment@v0.0.3
```

Inputs, all optional:

| Input | Meaning |
| --- | --- |
| `root` | Directory to check, relative to the workspace. Defaults to `.` |
| `allow` | Space separated paths permitted to contain comments |
| `unchecked-extensions` | Space separated extensions to accept without a comment strategy |

## Use it as a script

```sh
./check.sh --root path/to/repository
```

It exits non-zero when it finds a comment, printing one line per finding, and
writes a summary to standard error naming how many files it read of each
language:

```
scanned 32 bash, 2 exempt, 13 python, 30 yaml, 0 unknown
```

Files are listed with `git ls-files --cached --others --exclude-standard`, so
everything tracked or untracked-but-not-ignored is read, and nothing that
`.gitignore` excludes is.

## What counts as a comment

Each file is routed to a language by its extension or its name, and each
language is checked with a real grammar — `ast-grep` where a grammar exists,
a hand written reader for the formats it has none for. A grammar is what
separates a comment from a `#` inside a string, or an HTML comment inside a
fenced code block from one in the prose around it, which is why no part of this is a regular expression over
raw text.

Supported: bash, c, cpp, csharp, css, dart, elixir, go, haskell, html, java,
javascript, jsx, kotlin, lean, lua, markdown, nix, php, python, ruby, rust,
scala, solidity, swift, tsx, typescript, yaml, plus `#` formats such as
`toml`, `ini` and `Dockerfile`, and `.gitignore` style files.

Three exceptions are deliberate:

- a leading `#!` shebang is not a comment
- Python docstrings are banned, under their own rule, rather than tolerated
  as strings
- a YAML `uses:` line pinned to a 40 character commit hash may carry a
  trailing version comment, because a bare hash cannot say which release it
  is. Prose smuggled onto such a line is still caught.

Binary and data formats — images, archives, lockfiles, `json`, `txt` — are
exempt, and are reported as `exempt` in the summary.

A file whose type has no reader is passed over rather than failing the run,
and is counted in the `N unknown` tally so a repository that is mostly
unread can still be seen to be mostly unread.

## Licence

MIT.
