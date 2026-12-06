# tiredize

[![Run tests and upload coverage][ci-badge]][ci-runs]
[![Coverage Status][cov-badge]][cov-status]

## What is this?

tiredize checks markdown documents against rules you write in YAML:
the sections a document must have, the frontmatter fields it must
carry, and the style its text must keep. Define what your documents
should look like, and tiredize tells you where they don't. It works
the same in a terminal, a pre-commit hook, or CI.

## How to install

tiredize needs Python 3.10 or later. Open a terminal and run the
following:

```
pip install tiredize
tiredize --version
```

Pinning a version, the module invocation form, and installing from
source: see the [install guide](docs/how-to/install.md).

## Usage

Check a document's structure against a schema:

```
tiredize --markdown-schema schema.yaml document.md
```

Lint every document in a folder with your rules:

```
tiredize --rules rules.yaml docs/*.md
```

Check structure, frontmatter, and style in one run:

```
tiredize --markdown-schema schema.yaml --frontmatter-schema frontmatter.yaml --rules rules.yaml document.md
```

Findings print as `file:line:col: [rule_id] message`, and the exit
status is `0` only when every file is clean. Run `tiredize --help` for
every option.

## Links

- [Documentation](docs/): how-to guides and explanations
- [Write a markdown schema](docs/how-to/write-a-markdown-schema.md)
- [Configure the lint rules](docs/how-to/configure-lint-rules.md)
- [Source](https://github.com/tired-labs/tiredize)
- [Report a problem](https://github.com/tired-labs/tiredize/issues)

[ci-badge]: https://github.com/tired-labs/tiredize/actions/workflows/ci.yaml/badge.svg
[ci-runs]: https://github.com/tired-labs/tiredize/actions/workflows/ci.yaml
[cov-badge]: https://coveralls.io/repos/github/tired-labs/tiredize/badge.svg?branch=main
[cov-status]: https://coveralls.io/github/tired-labs/tiredize?branch=main
