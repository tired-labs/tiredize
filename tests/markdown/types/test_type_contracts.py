# Standard library
from __future__ import annotations

# Third-party
import pytest

# Local
from tiredize.core_types import Position
from tiredize.markdown.types.code import CodeBlock
from tiredize.markdown.types.code import CodeInline
from tiredize.markdown.types.frontmatter import FrontMatter
from tiredize.markdown.types.header import Header
from tiredize.markdown.types.image import InlineImage
from tiredize.markdown.types.link import Autolink
from tiredize.markdown.types.link import ExtendedAutolink
from tiredize.markdown.types.link import InlineLink
from tiredize.markdown.types.quoteblock import QuoteBlock
from tiredize.markdown.types.reference import ImageReference
from tiredize.markdown.types.reference import LinkReference
from tiredize.markdown.types.reference import ReferenceDefinition
from tiredize.markdown.types.table import Table


# ===================================================================
#  Contracts shared by every element type, written once as tables.
#  Each row names its type; the per-type copies these tables replace
#  asserted exactly what the rows assert.
# ===================================================================


# --- extract("") yields nothing -------------------------------------


@pytest.mark.parametrize(
    ("extract", "nothing"),
    [
        (InlineLink.extract, []),
        (Autolink.extract, []),
        (ExtendedAutolink.extract, []),
        (ReferenceDefinition.extract, []),
        (LinkReference.extract, []),
        (ImageReference.extract, []),
        (Header.extract, []),
        (CodeBlock.extract, []),
        (CodeInline.extract, []),
        (Table.extract, []),
        (QuoteBlock.extract, []),
        (InlineImage.extract, []),
        (FrontMatter.extract, None),
    ],
    ids=["inline-link", "autolink", "extended-autolink", "refdef",
         "link-reference", "image-reference", "header", "code-block",
         "code-inline", "table", "quoteblock", "image", "frontmatter"],
)
def test_extract_empty_string_yields_nothing(extract, nothing):
    assert extract("") == nothing


# --- plain prose yields nothing -------------------------------------


@pytest.mark.parametrize(
    "extract",
    [InlineLink.extract, Autolink.extract, ExtendedAutolink.extract,
     ReferenceDefinition.extract, LinkReference.extract,
     ImageReference.extract],
    ids=["inline-link", "autolink", "extended-autolink", "refdef",
         "link-reference", "image-reference"],
)
def test_extract_plain_prose_yields_nothing(extract):
    assert extract("Just plain text without any links at all.") == []


# --- position covers the whole match --------------------------------


@pytest.mark.parametrize(
    ("extract", "text", "offset", "match"),
    [
        (InlineLink.extract, "Hello [link](https://example.com) world",
         6, "[link](https://example.com)"),
        (Autolink.extract, "Check <https://example.com> now.",
         6, "<https://example.com>"),
        (ExtendedAutolink.extract, "Go to https://example.com now.",
         6, "https://example.com"),
        (ReferenceDefinition.extract, "[ref]: https://example.com",
         0, "[ref]: https://example.com"),
    ],
    ids=["inline-link", "autolink", "extended-autolink", "refdef"],
)
def test_position_covers_the_match(extract, text, offset, match):
    results = extract(text)
    assert len(results) == 1
    assert results[0].position == Position(offset=offset, length=len(match))


@pytest.mark.parametrize(
    ("extract", "text", "offset"),
    [
        (LinkReference.extract, "See [link][ref] for details.", 4),
        (ImageReference.extract, "See ![alt][ref] in the text.", 4),
    ],
    ids=["link-reference", "image-reference"],
)
def test_position_offset_of_reference_forms(extract, text, offset):
    results = extract(text)
    assert len(results) == 1
    assert results[0].position.offset == offset


# --- base_offset shifts every position ------------------------------


@pytest.mark.parametrize(
    ("extract", "text"),
    [
        (InlineLink.extract, "[link](https://example.com)"),
        (Autolink.extract, "<https://example.com>"),
        (ExtendedAutolink.extract, "https://example.com"),
        (ReferenceDefinition.extract, "[ref]: https://example.com"),
        (LinkReference.extract, "[link][ref]"),
        (ImageReference.extract, "![alt][ref]"),
        (CodeBlock.extract, "```\ncode\n```"),
        (CodeInline.extract, "`code`"),
        (Table.extract, "| A | B |\n|---|---|\n| 1 | 2 |\n"),
        (QuoteBlock.extract, "> Some quote"),
        (InlineImage.extract, "![alt](https://img.com/pic.png)"),
    ],
    ids=["inline-link", "autolink", "extended-autolink", "refdef",
         "link-reference", "image-reference", "code-block",
         "code-inline", "table", "quoteblock", "image"],
)
def test_base_offset_is_applied(extract, text):
    results = extract(text, base_offset=100)
    assert len(results) == 1
    assert results[0].position.offset == 100


# --- several matches on one text are all returned -------------------


@pytest.mark.parametrize(
    ("extract", "text", "count"),
    [
        (InlineLink.extract,
         "Visit [a](https://a.com) or [b](https://b.com) today.", 2),
        (Autolink.extract,
         "See <https://a.com> and <https://b.com> for details.", 2),
        (ReferenceDefinition.extract,
         "[a]: https://a.com\n[b]: https://b.com", 2),
        (LinkReference.extract, "[a][ref-a] and [b][ref-b]", 2),
        (ImageReference.extract, "![a][ref-a] and ![b][ref-b]", 2),
        (CodeInline.extract, "Use `foo` or `bar` or `baz` commands.", 3),
    ],
    ids=["inline-link", "autolink", "refdef", "link-reference",
         "image-reference", "code-inline"],
)
def test_every_match_on_one_text_is_returned(extract, text, count):
    assert len(extract(text)) == count


# --- sanitize blanks the match and keeps the length -----------------


@pytest.mark.parametrize(
    ("sanitize", "text", "blanked"),
    [
        (InlineLink.sanitize, "[click](https://example.com)",
         "https://example.com"),
        (Header.sanitize, "# Big Title\n\nParagraph below.", "Big Title"),
        (CodeBlock.sanitize, "Before\n```python\nprint('hello')\n```\nAfter",
         "print"),
        (CodeInline.sanitize, "Run `tiredize --help` to see options.",
         "tiredize"),
        (Table.sanitize, "Before\n| A | B |\n|---|---|\n| 1 | 2 |\nAfter",
         "| A | B |"),
        (QuoteBlock.sanitize, "Before\n> Quote text\nAfter", "Quote text"),
        (InlineImage.sanitize,
         'See ![alt](https://img.com/pic.png "title") here.', "img.com"),
        (FrontMatter.sanitize, "---\ntitle: Hello\n---\n# Content", "title"),
        (ReferenceDefinition.sanitize, "[ref]: https://example.com\nMore",
         "https://example.com"),
        (LinkReference.sanitize, "See [text][ref] for more.", "[text][ref]"),
        (ImageReference.sanitize, "See ![alt][ref] here.", "![alt][ref]"),
    ],
    ids=["inline-link", "header", "code-block", "code-inline", "table",
         "quoteblock", "image", "frontmatter", "refdef", "link-reference",
         "image-reference"],
)
def test_sanitize_blanks_the_match_and_keeps_the_length(
    sanitize, text, blanked,
):
    sanitized = sanitize(text)
    assert len(sanitized) == len(text)
    assert blanked not in sanitized


# --- sanitize leaves text without a match untouched ------------------


@pytest.mark.parametrize(
    "sanitize",
    [Header.sanitize, CodeBlock.sanitize, CodeInline.sanitize,
     Table.sanitize, QuoteBlock.sanitize, InlineImage.sanitize,
     FrontMatter.sanitize],
    ids=["header", "code-block", "code-inline", "table", "quoteblock",
         "image", "frontmatter"],
)
def test_sanitize_leaves_plain_text_untouched(sanitize):
    text = "Just a paragraph with nothing to blank."
    assert sanitize(text) == text


# --- sanitize is idempotent ------------------------------------------


@pytest.mark.parametrize(
    ("sanitize", "text"),
    [
        (InlineLink.sanitize, "Before [link](https://example.com) after"),
        (Autolink.sanitize, "Before <https://example.com> after"),
        (ExtendedAutolink.sanitize, "Before https://example.com after"),
        (Header.sanitize, "# Title\n\n## Subtitle\n"),
        (CodeBlock.sanitize, "Before\n```python\nprint('hello')\n```\nAfter"),
        (CodeInline.sanitize, "Use `cmd` and `flag` options."),
        (Table.sanitize, "| Col |\n|-----|\n| val |\n"),
        (QuoteBlock.sanitize, "Before\n> Quote text\nAfter"),
        (InlineImage.sanitize, "![alt](https://img.com/pic.png)"),
        (FrontMatter.sanitize, "---\ntitle: Hello\n---\n# Content"),
        (ReferenceDefinition.sanitize, "[ref]: https://example.com\nMore"),
        (LinkReference.sanitize, "See [text][ref] for more."),
        (ImageReference.sanitize, "See ![alt][ref] here."),
    ],
    ids=["inline-link", "autolink", "extended-autolink", "header",
         "code-block", "code-inline", "table", "quoteblock", "image",
         "frontmatter", "refdef", "link-reference", "image-reference"],
)
def test_sanitize_is_idempotent(sanitize, text):
    first = sanitize(text)
    second = sanitize(first)
    assert first == second
    assert len(second) == len(text)


# --- nothing is extracted from inside a code fence -------------------


@pytest.mark.parametrize(
    ("extract", "inner"),
    [
        (InlineLink.extract, "[link](https://example.com)"),
        (Autolink.extract, "<https://example.com>"),
        (ExtendedAutolink.extract, "https://example.com"),
        (ReferenceDefinition.extract, "[ref]: https://example.com"),
        (LinkReference.extract, "[text][ref]"),
        (ImageReference.extract, "![alt][ref]"),
        (InlineImage.extract, "![alt](https://img.com/pic.png)"),
    ],
    ids=["inline-link", "autolink", "extended-autolink", "refdef",
         "link-reference", "image-reference", "image"],
)
def test_nothing_extracted_from_inside_a_code_fence(extract, inner):
    assert extract(f"```\n{inner}\n```") == []


# --- nothing is extracted from inside inline code --------------------


@pytest.mark.parametrize(
    ("extract", "inner"),
    [
        (InlineLink.extract, "[link](https://example.com)"),
        (Autolink.extract, "<https://example.com>"),
        (ReferenceDefinition.extract, "[ref]: https://example.com"),
        (LinkReference.extract, "[text][ref]"),
        (ImageReference.extract, "![alt][ref]"),
        (InlineImage.extract, "![alt](https://img.com/pic.png)"),
    ],
    ids=["inline-link", "autolink", "refdef", "link-reference",
         "image-reference", "image"],
)
def test_nothing_extracted_from_inside_inline_code(extract, inner):
    assert extract(f"Use `{inner}` as example.") == []


# --- quoted content still carries inline elements --------------------
#  Per GFM, links and images inside blockquotes are real elements.


@pytest.mark.parametrize(
    ("extract", "text"),
    [
        (InlineLink.extract, "> [link](https://example.com)"),
        (Autolink.extract, "> <https://example.com>"),
        (ExtendedAutolink.extract, "> https://example.com"),
        (LinkReference.extract, "> [text][ref]"),
        (ImageReference.extract, "> ![alt][ref]"),
        (InlineImage.extract, "> ![alt](https://img.com/pic.png)"),
    ],
    ids=["inline-link", "autolink", "extended-autolink",
         "link-reference", "image-reference", "image"],
)
def test_elements_inside_a_quote_block_are_extracted(extract, text):
    assert len(extract(text)) >= 1


# --- table cells still carry links -----------------------------------


@pytest.mark.parametrize(
    ("extract", "cell"),
    [
        (InlineLink.extract, "[link](https://example.com)"),
        (Autolink.extract, "<https://example.com>"),
        (ExtendedAutolink.extract, "https://example.com"),
    ],
    ids=["inline-link", "autolink", "extended-autolink"],
)
def test_links_inside_a_table_cell_are_extracted(extract, cell):
    text = f"| {cell} |\n|---|\n| data |\n"
    results = extract(text)
    assert len(results) == 1
    assert results[0].url == "https://example.com"
