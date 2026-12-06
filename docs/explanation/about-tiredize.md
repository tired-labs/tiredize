# About tiredize

This page helps you understand what tiredize checks, how its parts fit
together, and why it is built around schemas you write yourself. For
every command line option, run `tiredize --help`.

## GitHub Flavored Markdown in five minutes

Markdown is a plain text format that turns into formatted documents.
GitHub Flavored Markdown (GFM) is GitHub's dialect of it, defined in
the [GFM specification](https://github.github.com/gfm/). It adds
tables, autolinks, and a few other elements to the original format. An
autolink is a URL or email address in angle brackets, such as
`<https://example.com>`. An extended autolink is a bare URL, a `www.`
address, or an email address written in plain prose. tiredize reads
documents the way GFM does, so what GitHub renders and what tiredize
checks stay in agreement.

## How it fits together

tiredize parses a markdown document into typed elements, then runs up
to three independent checks over them. The following diagram shows the
flow:

    document.md
        |
        v
    parser (headers, sections, code, links, images,
            tables, quotes, frontmatter)
        |
        v
    +---------------------+----------------------+
    | markdown schema     | frontmatter schema   | lint rules
    | section structure   | field names, types,  | style and
    | and ordering        | allowed values       | formatting
    +---------------------+----------------------+
        |
        v
    findings, one per line: file:line:col: [rule_id] message

Each check is driven by a YAML file you write. The markdown schema
declares which sections a document must have, their heading levels,
their order, and whether they repeat. The frontmatter schema declares
the fields, their types, and their allowed values. The rules file
turns on lint rules such as line length, tab use, trailing whitespace,
unicode restrictions, element restrictions, and link validation.

A finding is what a check reports about a document, such as a missing
section or a line that is too long. Findings never stop a run. Every
file is processed and every finding is printed. A runtime error, such
as a missing file or an unparseable configuration, stops the run at
once. The distinction keeps CI output trustworthy: a run that failed
on findings is a complete report, and a run that hit an error says so
on stderr.

## Why it is this way

tiredize was built to enforce quality control on [Technique Research
Reports](https://github.com/tired-labs/techniques) published by
[TIRED Labs](https://www.tired-labs.org/). Those reports are markdown
documents with a fixed structure, written by many hands, and reviewed
by machine before a person reads them. Checking structure by hand did
not scale, and generic markdown linters check style but not structure.

Document structure lives in external YAML files instead of code so any
project with structured markdown can use the tool without writing
Python. I recommend keeping the schema files in the repository next to
the documents they check, so the two change together.

The parser follows the GFM specification deliberately. A checker that
disagrees with the renderer flags text that looks fine on GitHub, and
that erodes trust fast. One exception is quoted text: tiredize treats
the content of a block quote as opaque and extracts no links from it,
so quoted material is not held to the rules of the surrounding prose.

## Limits

- List extraction is planned but not yet implemented.
- Only `http` and `https` link targets are checked for reachability.
  Other schemes, such as `mailto:`, are recognized but never checked.
- Custom lint rules require an editable install or a fork, because
  rules are discovered from the built-in rules package.

## Related

- [About version numbers](versioning.md)
- [Install tiredize](../how-to/install.md)
- [Write a markdown schema](../how-to/write-a-markdown-schema.md)
- [Write a frontmatter schema](../how-to/write-a-frontmatter-schema.md)
- [Configure the lint rules](../how-to/configure-lint-rules.md)
