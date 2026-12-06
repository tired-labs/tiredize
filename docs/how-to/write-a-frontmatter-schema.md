# Write a frontmatter schema

This guide shows you how to declare which YAML frontmatter fields your
markdown documents must carry, and how to check documents against the
declaration.

## 1. Declare the fields

A frontmatter schema is a YAML file with one entry per field under
`fields`. The following schema fits a document tracked through a
workflow:

```yaml
fields:
  status:
    type: string
    allowed:
      - draft
      - ready
      - active
      - done

  priority:
    type: string
    allowed:
      - critical
      - high
      - medium
      - low

  created:
    type: date

  tags:
    type: list
    required: false
```

The example shows every tool the schema gives you:

- `type` declares what the field must hold: `string`, `int`, `float`,
  `bool`, `date`, or `list`.
- `allowed` constrains the value to a set of entries, like the four
  statuses above.
- `required: false` makes a field optional, like `tags` above. Fields
  are required unless you say otherwise.

The check also catches frontmatter faults the schema does not have to
name: duplicate YAML keys, map values, and list items that are not
strings or that repeat.

## 2. Check a document

Run the following:

```
tiredize --frontmatter-schema frontmatter.yaml document.md
```

A document whose frontmatter matches prints
`document.md: no issues found.` and exits `0`. One that does not
prints one finding per violation and exits `1`.

## 3. Combine with other checks

All three checks run in one invocation when you pass their flags
together:

```
tiredize --markdown-schema schema.yaml --frontmatter-schema frontmatter.yaml --rules rules.yaml document.md
```

## Related

- [Write a markdown schema](write-a-markdown-schema.md)
- [Configure the lint rules](configure-lint-rules.md)
- [About tiredize](../explanation/about-tiredize.md)
