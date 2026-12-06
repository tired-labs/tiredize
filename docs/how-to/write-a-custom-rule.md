# Write a custom lint rule

This guide shows you how to add your own lint rule to tiredize. Rules
are discovered from the built-in rules package, so you need an
editable install (`pip install -e .`) or a fork of the repository. See
[Install tiredize](install.md) for the editable install.

## 1. Create the rule module

Create a Python module, for example `my_rule.py`, that declares the
configuration keys it accepts and exposes a `validate` function:

```python
from tiredize.core_types import Position, RuleResult
from tiredize.linter.utils import validate_config
from tiredize.markdown.types.document import Document

# The name this rule reports configuration errors under, every
# key it accepts mapped to its type, and the subset it requires.
_RULE_ID = "my_rule"
_ALLOWED_KEYS = {"maximum_count": "int"}
_REQUIRED_KEYS = ("maximum_count",)


def validate(
    document: Document,
    config: dict,
) -> list[RuleResult]:
    validate_config(config, _ALLOWED_KEYS, _REQUIRED_KEYS, _RULE_ID)

    results = []
    # Your validation logic here.
    # Return RuleResult instances with rule_id=None
    # (the engine fills it in from the module name).
    return results
```

Call `validate_config()` at the top of `validate()`, before any key is
read. It raises `ValueError` for three faults: a key the rule does not
accept, an accepted key holding a wrong-typed value, and an omitted
required key. A rule that skips the call reads a mistyped key as an
absent one and then silently checks nothing, which is the failure the
call exists to prevent.

Keep `_RULE_ID` equal to the module filename without `.py`. The engine
never reads it. It derives the ID it stamps on findings from the
filename, while `_RULE_ID` names the rule in configuration error
messages. If the two differ, errors and findings point at different
names.

Declare a key as required when the rule does nothing without it, and
optional when the rule can fall back to a default. Name each key's
type with one of `bool`, `dict`, `int`, `list`, or `str`. A rule that
accepts no keys still calls `validate_config()` with an empty
`_ALLOWED_KEYS`, so that configuring it by mistake is an error rather
than a no-op.

## 2. Place the module in the rules package

Put the module in `tiredize/linter/rules/`. The module must be
non-private (no leading underscore) and expose a `validate` function.
Discovery checks nothing beyond that, so nothing stops a rule that
omits `validate_config()` from loading. The convention is yours to
keep.

## 3. Configure and run it

The rule's ID is the module filename without `.py`, so `my_rule.py`
produces rule ID `my_rule`. Enable it in your rules file like any
built-in rule:

```yaml
my_rule:
  maximum_count: 3
```

Then run tiredize:

```
tiredize --rules rules.yaml document.md
```

Findings from your rule appear as `file:line:col: [my_rule] message`.

## Related

- [Install tiredize](install.md)
- [About tiredize](../explanation/about-tiredize.md)
