# Write a markdown schema

This guide shows you how to declare the section structure your
markdown documents must follow, and how to check documents against it.

## 1. Declare the sections

A markdown schema is a YAML file. Each entry under `sections` names a
section the document must have, at the given heading level, in the
given order. The following schema fits a small report:

```yaml
enforce_order: true
allow_extra_sections: false

sections:
  - name: "Introduction"
    level: 1
    sections:
      - name: "Background"
        level: 2
      - name: "Scope"
        level: 2
        required: false
  - name: "Methods"
    level: 1
    sections:
      - pattern: ".+"
        level: 2
        repeat:
          min: 1
  - name: "Results"
    level: 1
  - name: "References"
    level: 1
```

The example shows every tool the schema gives you:

- `name` matches a heading exactly. `pattern` matches it by regular
  expression, so `".+"` under Methods accepts any level 2 heading
  there.
- `level` is the heading depth: `1` for `#`, `2` for `##`.
- `required: false` makes a section optional, like Scope above.
- `repeat` lets a section appear several times. `min: 1` demands at
  least one. Add `max` to cap it.
- Nested `sections` describe subsections, like Background inside
  Introduction.
- `enforce_order: true` demands the sections appear in the order
  listed. With `false`, they may appear in any order.
- `allow_extra_sections: false` rejects sections the schema does not
  name.

## 2. Check a document

Run the following:

```
tiredize --markdown-schema schema.yaml document.md
```

A document that matches prints `document.md: no issues found.` and
exits `0`. A document that does not match prints one finding per
mismatch, such as a missing, unexpected, misordered, or wrongly
leveled section, and exits `1`. That makes the check suitable for a
pre-commit hook or a CI job.

## 3. Check many documents at once

Pass several paths, or a shell glob:

```
tiredize --markdown-schema schema.yaml docs/*.md
```

Findings print per file, in the order the paths were given.

## Related

- [Write a frontmatter schema](write-a-frontmatter-schema.md)
- [Configure the lint rules](configure-lint-rules.md)
- [About tiredize](../explanation/about-tiredize.md)
