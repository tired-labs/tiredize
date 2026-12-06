"""Tests for tiredize/linter/rules/line_length.py.

The engine tests already cover the basic happy path. This file adds
the CRLF and unicode coverage gaps identified in the audit.
"""


import pytest

from tiredize.linter.rules.line_length import validate
from tiredize.markdown.types.document import Document


# ===================================================================
#  CRLF line endings
# ===================================================================


def test_crlf_excluded_from_length():
    r"""Line length is measured on content only, excluding \r\n."""
    # "# CRLF\r\n" content is "# CRLF" = 6 chars
    # With max 10, this should not violate
    doc = Document()
    doc.load(text="# CRLF\r\nshort\r\n")
    results = validate(doc, {"maximum_length": 10})
    assert results == []


def test_crlf_long_line_measured_without_endings():
    r"""A line that exceeds the limit even without \r\n is caught."""
    # "# Overly long header\r\n" content is 20 chars
    doc = Document()
    doc.load(text="# Overly long header\r\n")
    results = validate(doc, {"maximum_length": 10})
    assert len(results) == 1
    assert results[0].position.length == 10  # 20 - 10 overflow


def test_crlf_not_counted_as_length():
    r"""A line exactly at the limit with \r\n should not violate."""
    # "1234567890\r\n" content is 10 chars, limit is 10 -> no violation
    doc = Document()
    doc.load(text="# H\n1234567890\r\n")
    results = validate(doc, {"maximum_length": 10})
    assert results == []


# ===================================================================
#  Unicode / multi-byte characters (audit point 9)
# ===================================================================


def test_multibyte_characters_measured_in_chars():
    """Line length counts characters, not bytes."""
    # "\u00e9" is 1 char but 2 bytes in UTF-8
    # "# caf" + 5x e-acute + "\n" = 10 chars
    doc = Document()
    doc.load(text="# caf\u00e9\u00e9\u00e9\u00e9\u00e9\n")
    results = validate(doc, {"maximum_length": 10})
    assert results == []


def test_multibyte_line_exceeds_limit():
    """A line with multi-byte chars that exceeds the limit is reported."""
    # "# caf\u00e9\u00e9\u00e9\u00e9\u00e9\u00e9\n" = 11 chars, limit 10
    doc = Document()
    doc.load(text="# caf\u00e9\u00e9\u00e9\u00e9\u00e9\u00e9\n")
    results = validate(doc, {"maximum_length": 10})
    assert len(results) == 1
    assert results[0].position.length == 1


# ===================================================================
#  Idempotency (audit point 7)
# ===================================================================


# ===================================================================
#  State mutation (audit point 8)
# ===================================================================


# ===================================================================
#  exclude option
# ===================================================================


def test_exclude_table_still_checks_non_table_lines():
    """Non-table lines are still checked even when 'table' is excluded."""
    doc = Document()
    doc.load(text=(
        "# H\n"
        "This line is definitely way too long for the twenty char limit.\n"
        "| a | b |\n"
        "| --- | --- |\n"
    ))
    results = validate(doc, {"maximum_length": 20, "exclude": ["table"]})
    assert len(results) == 1


def test_exclude_empty_list_applies_no_exclusions():
    """An empty exclude list leaves all lines subject to the limit."""
    doc = Document()
    doc.load(text=(
        "# H\nThis line is definitely too long for a limit of ten.\n"
    ))
    results = validate(doc, {"maximum_length": 10, "exclude": []})
    assert len(results) == 1


def test_exclude_unknown_element_raises():
    """An unrecognised element name in exclude raises ValueError."""
    doc = Document()
    doc.load(text="# H\n")
    with pytest.raises(ValueError, match="unknown_element"):
        validate(doc, {"maximum_length": 80, "exclude": ["unknown_element"]})


# ===================================================================
#  Configuration validation (key level)
#
#  `maximum_length` is required: without it the rule measures
#  nothing, so enabling `line_length` would be a no-op. `exclude` is
#  optional but still type-checked. See "Validating rule
#  configuration" in .context/issues/main-module-exit-code.md.
# ===================================================================


def test_missing_maximum_length_raises():
    """Enabling the rule without `maximum_length` measures nothing."""
    doc = Document()
    doc.load(text="# H\nA line.\n")
    with pytest.raises(ValueError) as excinfo:
        validate(doc, {"exclude": ["code_block"]})
    message = str(excinfo.value)
    assert "line_length" in message
    assert "maximum_length" in message


def test_maximum_length_wrong_type_raises():
    """`maximum_length` wants an integer, not a string."""
    doc = Document()
    doc.load(text="# H\n")
    with pytest.raises(ValueError, match="maximum_length"):
        validate(doc, {"maximum_length": "forty winks"})


def test_maximum_length_bool_raises():
    """YAML `true` is not an integer, mirroring get_config_int."""
    doc = Document()
    doc.load(text="# H\n")
    with pytest.raises(ValueError, match="maximum_length"):
        validate(doc, {"maximum_length": True})


def test_unknown_key_reported_before_bad_element_name():
    """Key-level validation runs before the value-level check."""
    doc = Document()
    doc.load(text="# H\n")
    with pytest.raises(ValueError) as excinfo:
        validate(doc, {
            "maximum_length": 80,
            "exclude": ["unknown_element"],
            "snooze_button": True,
        })
    assert "snooze_button" in str(excinfo.value)


def test_maximum_length_zero_is_accepted():
    """Zero is a legal, if severe, limit -- required means present."""
    doc = Document()
    doc.load(text="# H\n")
    results = validate(doc, {"maximum_length": 0})
    assert len(results) == 1


def test_non_string_exclude_entry_still_raises_value_level_error():
    """Key-level validation does not swallow the value-level check.

    `exclude` is a list, so the key-level check passes; the entry
    inside it is then rejected by the rule's own message.
    """
    doc = Document()
    doc.load(text="# H\n")
    with pytest.raises(ValueError, match="entries must be strings"):
        validate(doc, {"maximum_length": 80, "exclude": [42]})


# ===================================================================
#  Acceptance tests: autolink-gfm-parity (step 2, before implementation)
#
#  `exclude` shares the element vocabulary with `elements.disallow`:
#  `autolink` and `autolink_extended` are accepted and the old
#  `link_bracket` / `link_bare` names are rejected.
# ===================================================================


@pytest.mark.parametrize("old_name", ["link_bare", "link_bracket"])
def test_exclude_rejects_old_link_names(old_name):
    doc = Document()
    doc.load(text="# H\n")
    with pytest.raises(ValueError) as excinfo:
        validate(doc, {"maximum_length": 80, "exclude": [old_name]})
    assert str(excinfo.value) == (
        f"Unknown element name in exclude: '{old_name}'"
    )


# ===================================================================
#  exclude: each element kind skips its line, one table
# ===================================================================


@pytest.mark.parametrize(
    ("markdown", "exclude"),
    [
        ("| Column One | Column Two | Column Three |\n| --- | --- | --- |\n"
         "| data | data | data |", "table"),
        ("See [this very long link text](https://example.com/long/path).",
         "link_inline"),
        ("# This Header Is Definitely Way Too Long For Twenty Chars",
         "header"),
        ("Docs at <https://moonbase.example/a/very/long/path/indeed>",
         "autolink"),
        ("Docs at www.moonbase.example/a/very/long/path/indeed today",
         "autolink_extended"),
    ],
    ids=["table", "link-inline", "header", "autolink",
         "autolink-extended"],
)
def test_excluded_element_lines_are_not_measured(markdown, exclude):
    doc = Document()
    doc.load(text=f"{markdown}\n")
    results = validate(doc, {"maximum_length": 20, "exclude": [exclude]})
    assert results == []
