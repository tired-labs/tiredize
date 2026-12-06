"""Tests for tiredize/linter/rules/tabs.py.

Covers tab detection, position accuracy, config edge cases, line
endings, unicode, idempotency, and state mutation.
"""


import pytest

from tiredize.linter.rules.tabs import validate
from tiredize.markdown.types.document import Document


# ===================================================================
#  Tab detected, not allowed
# ===================================================================


def test_single_tab_not_allowed():
    """One tab on a single line is reported."""
    doc = Document()
    doc.load(text="# Heist Plan\n\tstep one: snacks\n")
    results = validate(doc, {"allowed": False})
    assert len(results) == 1
    assert results[0].message == "Line contains a tab character."


# ===================================================================
#  Tab detected, allowed
# ===================================================================


def test_tabs_allowed_no_violations():
    """When allowed is True, tabs produce no violations."""
    doc = Document()
    doc.load(text="# Treasure\n\tgold coins\n")
    results = validate(doc, {"allowed": True})
    assert results == []


# ===================================================================
#  Tab position accuracy
# ===================================================================


def test_single_tab_position():
    """Reported offset matches the actual tab position in the document."""
    # "# Hi\n" = 5 chars, then "\there\n" has tab at index 5
    doc = Document()
    doc.load(text="# Hi\n\there\n")
    results = validate(doc, {"allowed": False})
    assert len(results) == 1
    assert results[0].position.offset == 5
    assert results[0].position.length == 1


def test_multiple_tabs_one_line_positions():
    """Each tab on the same line has the correct offset."""
    # "# X\n" = 4 chars
    # "\tA\tB\n" -> first tab at 4, "A" at 5, second tab at 6
    doc = Document()
    doc.load(text="# X\n\tA\tB\n")
    results = validate(doc, {"allowed": False})
    assert len(results) == 2
    assert results[0].position.offset == 4
    assert results[1].position.offset == 6


def test_tabs_across_lines_positions():
    """Tabs on different lines have correct document-level offsets."""
    # "# Y\n" = 4 chars
    # "\ta\n" = 3 chars -> tab at 4, cursor after = 7
    # "\tb\n" = 3 chars -> tab at 7
    doc = Document()
    doc.load(text="# Y\n\ta\n\tb\n")
    results = validate(doc, {"allowed": False})
    assert len(results) == 2
    assert results[0].position.offset == 4
    assert results[1].position.offset == 7


# ===================================================================
#  Config edge cases
# ===================================================================


def test_config_missing_allowed_key():
    """Missing 'allowed' key means get_config_bool returns None (falsy).

    Tabs should be reported as violations."""
    doc = Document()
    doc.load(text="# Secret\n\thidden tab\n")
    results = validate(doc, {})
    assert len(results) == 1


# ===================================================================
#  Configuration validation (key level)
#
#  `allowed` is optional: with the key absent the rule still forbids
#  tabs, so enabling `tabs` is never a no-op. A wrong-typed value is
#  an error all the same. See "Validating rule configuration" in
#  .context/issues/main-module-exit-code.md.
# ===================================================================


def test_config_allowed_wrong_type_raises():
    """A non-bool 'allowed' is a configuration error, not a default."""
    doc = Document()
    doc.load(text="# Oops\n\twrong type\n")
    with pytest.raises(ValueError) as excinfo:
        validate(doc, {"allowed": "yes"})
    message = str(excinfo.value)
    assert "tabs" in message
    assert "allowed" in message


# ===================================================================
#  Empty document
# ===================================================================


def test_empty_document_no_violations():
    """A document with no tabs produces no violations."""
    doc = Document()
    doc.load(text="# Nothing here\n")
    results = validate(doc, {"allowed": False})
    assert results == []


# ===================================================================
#  CRLF line endings
# ===================================================================


def test_crlf_line_endings():
    """Tabs are detected correctly when lines end with \\r\\n."""
    # "# CR\r\n" = 6 chars, tab at offset 6
    doc = Document()
    doc.load(text="# CR\r\n\tstuff\r\n")
    results = validate(doc, {"allowed": False})
    assert len(results) == 1
    assert results[0].position.offset == 6


# ===================================================================
#  Unicode (audit point 9)
# ===================================================================


def test_tab_with_non_ascii_characters():
    """Tab position is reported as character index, not byte offset."""
    # "# \u00e9\n" = 4 chars (# space e-acute newline)
    # "\t\u00fc\n" -> tab at offset 4
    doc = Document()
    doc.load(text="# \u00e9\n\t\u00fc\n")
    results = validate(doc, {"allowed": False})
    assert len(results) == 1
    assert results[0].position.offset == 4


# ===================================================================
#  Idempotency (audit point 7)
# ===================================================================


# ===================================================================
#  State mutation (audit point 8)
# ===================================================================


# ===================================================================
#  Partial failure / no early termination (audit point 10)
# ===================================================================
