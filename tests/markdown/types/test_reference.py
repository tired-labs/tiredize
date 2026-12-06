# Standard library
from __future__ import annotations

# Third-party
import pytest

# Local
from tiredize.markdown.types.reference import ImageReference
from tiredize.markdown.types.reference import LinkReference
from tiredize.markdown.types.reference import ReferenceDefinition


# ===================================================================
#  ReferenceDefinition -- basic extraction
# ===================================================================


def test_reference_definition_basic():
    text = "[homepage]: https://example.com"
    results = ReferenceDefinition.extract(text)
    assert len(results) == 1
    assert results[0].text == "homepage"
    assert results[0].url == "https://example.com"
    assert results[0].title is None


def test_reference_definition_with_title():
    text = '[homepage]: https://example.com "My Homepage"'
    results = ReferenceDefinition.extract(text)
    assert len(results) == 1
    assert results[0].title == "My Homepage"


# ===================================================================
#  ReferenceDefinition -- sanitize
# ===================================================================


# ===================================================================
#  ReferenceDefinition -- syntax variant tests (GFM spec compliance)
# ===================================================================


# ===================================================================
#  LinkReference -- basic extraction
# ===================================================================


def test_link_reference_full():
    text = "[click here][homepage]"
    results = LinkReference.extract(text)
    assert len(results) == 1
    assert results[0].text == "click here"
    assert results[0].reference == "homepage"


def test_link_reference_shortcut():
    """Shortcut reference: [ref] with no second bracket pair."""
    text = "[homepage]"
    results = LinkReference.extract(text)
    assert len(results) == 1
    assert results[0].reference == "homepage"
    assert results[0].text is None


def test_link_reference_not_confused_with_inline_link():
    """[text](url) should not match as a LinkReference (negative lookahead)."""
    text = "[link](https://example.com)"
    results = LinkReference.extract(text)
    assert len(results) == 0


def test_link_reference_not_confused_with_definition():
    """[ref]: url should not match as a LinkReference (negative lookahead)."""
    text = "[ref]: https://example.com"
    results = LinkReference.extract(text)
    assert len(results) == 0


def test_link_reference_not_image():
    """![alt][ref] should not match as LinkReference (negative lookbehind)."""
    text = "![alt][ref]"
    results = LinkReference.extract(text)
    assert len(results) == 0


# ===================================================================
#  LinkReference -- sanitize
# ===================================================================


# ===================================================================
#  LinkReference -- syntax variant tests (GFM spec compliance)
# ===================================================================


def test_link_reference_after_image_captures():
    """[ref] after ![img](a.png) is a valid link reference.
    The [ is preceded by ), not ] or !, so lookbehind correctly allows it."""
    text = "![img](a.png)[ref]"
    results = LinkReference.extract(text)
    assert len(results) == 1
    assert results[0].reference == "ref"


# ===================================================================
#  ImageReference -- basic extraction
# ===================================================================


def test_image_reference_full():
    text = "![kitten photo][cat-pic]"
    results = ImageReference.extract(text)
    assert len(results) == 1
    assert results[0].text == "kitten photo"
    assert results[0].reference == "cat-pic"


def test_image_reference_shortcut():
    """Shortcut: ![ref] with no second bracket pair."""
    text = "![cat-pic]"
    results = ImageReference.extract(text)
    assert len(results) == 1
    assert results[0].reference == "cat-pic"
    assert results[0].text is None


# ===================================================================
#  ImageReference -- sanitize
# ===================================================================


# ===================================================================
#  ImageReference -- syntax variant tests (GFM spec compliance)
# ===================================================================


def test_image_reference_preceded_by_bracket():
    """![alt][ref] preceded by ] is still a valid image reference.
    The lookbehind (?<!(\\])) checks the char before !, which is ],
    but this lookbehind is effectively a no-op since it tests !
    (the literal) not the preceding context character."""
    text = "]![alt][ref]"
    results = ImageReference.extract(text)
    assert len(results) == 1


# ===================================================================
#  Cross-type: references not extracted from code blocks
# ===================================================================


# ===================================================================
#  Cross-type: references inside inline code
#  LinkReference and ImageReference sanitize CodeInline.
#  ReferenceDefinition does not, but its start-of-line anchor
#  prevents matching inside inline code naturally.
# ===================================================================


# ===================================================================
#  Boundary and degenerate inputs
# ===================================================================


# ===================================================================
#  State mutation
# ===================================================================


# ===================================================================
#  Unicode and non-ASCII
# ===================================================================


# ===================================================================
#  Cross-type: references inside quote blocks
# ===================================================================


def test_reference_definition_inside_quote_block():
    """ReferenceDefinition does not sanitize QuoteBlock.
    The start-of-line anchor prevents matching because > precedes [."""
    text = "> [ref]: https://example.com"
    results = ReferenceDefinition.extract(text)
    assert len(results) == 0


# ===================================================================
#  ReferenceDefinition -- additional syntax variants
# ===================================================================


# ===================================================================
#  LinkReference -- additional syntax variants
# ===================================================================


# ===================================================================
#  ImageReference -- additional syntax variants
# ===================================================================


def test_reference_definition_after_pipe_char():
    """Reference definition after | should not match. Per GFM,
    | indicates a table cell, not a valid start-of-line."""
    text = "|[ref]: https://example.com"
    results = ReferenceDefinition.extract(text)
    assert len(results) == 0


def test_image_reference_after_closing_brackets():
    """Image reference preceded by ]] should still be extracted.
    The ![ prefix is sufficient to identify image references."""
    text = "]]![alt][ref]"
    results = ImageReference.extract(text)
    assert len(results) == 1


# ===================================================================
#  Reference definition URL shapes
# ===================================================================


@pytest.mark.parametrize(
    ("text", "url"),
    [("[anchor]: #some-section", "#some-section"),
     ("[readme]: ./docs/README.md", "./docs/README.md")],
    ids=["anchor", "relative-path"],
)
def test_reference_definition_url_shapes(text, url):
    results = ReferenceDefinition.extract(text)
    assert len(results) == 1
    assert results[0].url == url


# --- Escaped brackets in reference definition labels (issue #49) ---


def test_reference_definition_label_with_escaped_brackets():
    """GFM allows backslash-escaped brackets in a link label."""
    text = (
        "[\\[MS-SFU\\] Service for User and Constrained Delegation]: "
        "https://learn.microsoft.com/en-us/openspecs/ms-sfu/3bff5864\n"
    )
    results = ReferenceDefinition.extract(text)
    assert len(results) == 1
    assert results[0].text == (
        "\\[MS-SFU\\] Service for User and Constrained Delegation"
    )
    assert results[0].url.startswith("https://learn.microsoft.com/")
