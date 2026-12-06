# Configure the lint rules

This guide shows you how to turn on tiredize's lint rules and tune
them. A rules file is YAML: each top-level key is a rule ID and its
value is that rule's configuration. Only rules with an entry in the
file run.

## 1. Start with a small rules file

The following file enables three common rules:

```yaml
line_length:
  maximum_length: 80

tabs:
  allowed: false

trailing_whitespace:
  allowed: false
```

Run it over your documents:

```
tiredize --rules rules.yaml docs/*.md
```

Findings print as `file:line:col: [rule_id] message`, and the exit
status is `0` only when every file is clean, so the same command works
in a pre-commit hook or a CI job.

## 2. Tune each rule by example

**`line_length`** flags lines over `maximum_length` characters,
measured in Unicode characters without the line ending. `exclude`
skips lines that overlap the named element types, so long table rows
or links stop triggering it:

```yaml
line_length:
  maximum_length: 80
  exclude:
    - table
    - link_inline
```

**`tabs`** and **`trailing_whitespace`** each take an optional
`allowed`. Omitting the key forbids the character, so the empty forms
`tabs: {}` and the explicit `allowed: false` mean the same.

**`unicode`** demands `allowed`, which picks the rule's mode, and
`exclude` flips the mode for the named element types. The following
forbids non-ASCII characters everywhere except inside code:

```yaml
unicode:
  allowed: false
  exclude:
    - code_block
    - code_inline
```

**`elements`** forbids element types outright. Each occurrence of a
listed type is a finding:

```yaml
elements:
  disallow:
    - link_inline
    - autolink_extended
```

The names valid in `exclude` and `disallow` lists are `autolink`,
`autolink_extended`, `code_block`, `code_inline`, `header`,
`image_inline`, `image_reference`, `link_inline`, `link_reference`,
`quoteblock`, `reference_definition`, and `table`.

**`links`** checks that URLs are reachable. It demands `validate`,
and `links: {validate: false}` is the legitimate way to turn link
checking off. Only `http` and `https` targets are checked. Anchors
(`#slug`) resolve against the document's headings, and relative paths
are checked on disk:

```yaml
links:
  validate: true
  timeout: 5
  exclude:
    - "*.mycompany.com"
    - mycompany.atlassian.net
```

`timeout` bounds each HTTP request in seconds. `exclude` skips domain
patterns, with `*` as a wildcard. `headers` adds HTTP headers, such as
an `Authorization` header, to every request. `valid_status_codes`
widens which responses count as reachable, with exact codes (`200`) or
class wildcards (`2xx`).

## 3. Read configuration errors

Every rule declares the keys it accepts and which it requires, and the
configuration is checked before the rule runs. A key the rule does not
accept, a wrong-typed value, or an omitted required key each abort the
run with a message naming the rule and the offending key:

```
error: Rule 'line_length': unknown configuration key 'max_length'. Accepted keys: exclude, maximum_length.
```

Omitting an optional key is fine. The rule falls back to its own
default.

## Related

- [Write a markdown schema](write-a-markdown-schema.md)
- [Write a frontmatter schema](write-a-frontmatter-schema.md)
- [Write a custom lint rule](write-a-custom-rule.md)
- [About tiredize](../explanation/about-tiredize.md)
