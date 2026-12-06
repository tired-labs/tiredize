# Standard library
from __future__ import annotations

# Local
from tiredize.markdown.types.list import List


# =========================================================================
#  List.extract() -- stub behavior
#  List is not yet implemented; extract() always returns an empty list.
# =========================================================================


def test_list_extract_returns_empty():
    """List.extract() is a stub. Returns empty list for any input."""
    text = "- item one\n- item two\n- item three\n"
    results = List.extract(text)
    assert results == []
