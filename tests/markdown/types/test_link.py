# Standard library
from __future__ import annotations

# Third-party
import pytest

# Local
from tiredize.core_types import Position
from tiredize.markdown.types.link import Autolink
from tiredize.markdown.types.link import ExtendedAutolink
from tiredize.markdown.types.link import InlineLink


# ===================================================================
#  InlineLink -- basic extraction
# ===================================================================


def test_inline_link_basic():
    text = "[click here](https://example.com)"
    results = InlineLink.extract(text)
    assert len(results) == 1
    assert results[0].url == "https://example.com"
    assert results[0].title is None
    assert results[0].string == text


def test_inline_link_with_title():
    text = '[link](https://example.com "Fancy Title")'
    results = InlineLink.extract(text)
    assert len(results) == 1
    assert results[0].url == "https://example.com"
    assert results[0].title == "Fancy Title"


def test_inline_link_empty_text():
    text = "[](https://example.com)"
    results = InlineLink.extract(text)
    assert len(results) == 1
    assert results[0].url == "https://example.com"


def test_inline_link_not_image():
    """InlineLink must not match image syntax ![alt](url)."""
    text = "![kitten](https://cats.com/meow.png)"
    results = InlineLink.extract(text)
    assert len(results) == 0


def test_inline_link_adjacent_to_image():
    """InlineLink after an image should be captured separately."""
    text = "![img](a.png)[link](b.html)"
    results = InlineLink.extract(text)
    assert len(results) == 1
    assert results[0].url == "b.html"


# ===================================================================
#  InlineLink -- sanitize
# ===================================================================


# ===================================================================
#  Autolink -- basic extraction
# ===================================================================


def test_autolink_basic():
    text = "<https://example.com>"
    results = Autolink.extract(text)
    assert len(results) == 1
    assert results[0].url == "https://example.com"
    assert results[0].string == text


# ===================================================================
#  Autolink -- sanitize
# ===================================================================


# ===================================================================
#  Autolink -- GFM 6.8 boundaries (white-box)
#
#  The specification examples live in test_link_gfm_autolinks.py.
#  These pin the edges of the rules those examples illustrate: the
#  scheme length and character set, the characters a URI may not
#  contain, the HTML5 email label limits, and which branch wins when
#  both could apply.
# ===================================================================


def _autolinks(text: str) -> list[tuple[str, str]]:
    return [(link.string, link.url) for link in Autolink.extract(text)]


def test_autolink_scheme_two_characters_is_the_minimum():
    assert _autolinks("<ab:c>") == [("<ab:c>", "ab:c")]
    assert _autolinks("<a:c>") == []


def test_autolink_scheme_thirty_two_characters_is_the_maximum():
    scheme_32 = "s" + "c" * 31
    scheme_33 = scheme_32 + "c"
    assert _autolinks(f"<{scheme_32}:x>") == [
        (f"<{scheme_32}:x>", f"{scheme_32}:x"),
    ]
    assert _autolinks(f"<{scheme_33}:x>") == []


def test_autolink_scheme_must_start_with_a_letter():
    assert _autolinks("<1ab:c>") == []
    assert _autolinks("<+ab:c>") == []


def test_autolink_scheme_allows_plus_dot_and_hyphen_only():
    assert _autolinks("<a+b.c-d:e>") == [("<a+b.c-d:e>", "a+b.c-d:e")]
    assert _autolinks("<a_b:c>") == []
    assert _autolinks("<a/b:c>") == []


def test_autolink_uri_may_be_empty_after_the_colon():
    assert _autolinks("<ab:>") == [("<ab:>", "ab:")]


@pytest.mark.parametrize(
    "bad",
    ["\t", "\n", "\r", "\x00", "\x1f", "\x7f", "<"],
    ids=["tab", "newline", "cr", "nul", "unit-sep", "del", "lt"],
)
def test_autolink_uri_rejects_ascii_whitespace_control_and_brackets(bad):
    assert _autolinks(f"<https://a.b/x{bad}y>") == []


def test_autolink_uri_keeps_non_ascii_and_punctuation():
    text = "<https://a.b/日本語?q=1&r=[2]#frag'\"`>"
    assert _autolinks(text) == [
        (text, "https://a.b/日本語?q=1&r=[2]#frag'\"`"),
    ]


def test_autolink_uri_branch_wins_over_email_branch():
    """`mailto:x@y.z` is a URI with scheme `mailto`, so the target is
    the text as written -- no second `mailto:` is prepended."""
    assert _autolinks("<mailto:x@y.z>") == [("<mailto:x@y.z>", "mailto:x@y.z")]


def test_autolink_email_domain_without_a_dot_is_allowed():
    """The HTML5 regex makes the dotted labels optional."""
    assert _autolinks("<x@y>") == [("<x@y>", "mailto:x@y")]


def test_autolink_email_local_part_allows_html5_specials():
    local = "a.!#$%&'*+/=?^_`{|}~-"
    text = f"<{local}@b.c>"
    assert _autolinks(text) == [(text, f"mailto:{local}@b.c")]


def test_autolink_email_local_part_rejects_other_characters():
    assert _autolinks("<a b@c.d>") == []
    assert _autolinks('<a"b@c.d>') == []
    assert _autolinks("<a\\b@c.d>") == []


def test_autolink_email_label_may_not_start_or_end_with_a_hyphen():
    assert _autolinks("<a@-b.c>") == []
    assert _autolinks("<a@b-.c>") == []
    assert _autolinks("<a@b.-c>") == []
    assert _autolinks("<a@b-c.d>") == [("<a@b-c.d>", "mailto:a@b-c.d")]


def test_autolink_email_label_sixty_three_characters_is_the_maximum():
    label_63 = "x" * 63
    label_64 = "x" * 64
    assert _autolinks(f"<a@{label_63}.c>") == [
        (f"<a@{label_63}.c>", f"mailto:a@{label_63}.c"),
    ]
    assert _autolinks(f"<a@{label_64}.c>") == []


def test_autolink_email_rejects_empty_label():
    assert _autolinks("<a@b..c>") == []
    assert _autolinks("<a@.b>") == []


def test_autolink_stops_at_the_first_closing_bracket():
    text = "<https://a.b/x>y>"
    assert _autolinks(text) == [("<https://a.b/x>", "https://a.b/x")]


def test_autolink_position_after_non_ascii_prefix():
    text = "日本 <https://a.b>"
    results = Autolink.extract(text)
    assert len(results) == 1
    assert results[0].position == Position(
        offset=3, length=len("<https://a.b>")
    )


def test_autolink_sanitize_blanks_uri_and_email_forms_across_lines():
    text = "one <irc://a.b>\ntwo <x@y.z>"
    expected = (
        "one " + " " * len("<irc://a.b>")
        + "\ntwo " + " " * len("<x@y.z>")
    )
    assert Autolink.sanitize(text) == expected


# ===================================================================
#  ExtendedAutolink -- basic extraction
# ===================================================================


def test_extended_autolink_relative_dot_slash_is_not_a_link():
    """GitHub renders `./path` in prose as text; relative paths are
    links only inside `[text](./path)` and `[ref]: ./path`."""
    text = "See ./docs/readme.md for details."
    results = ExtendedAutolink.extract(text)
    assert results == []


def test_extended_autolink_backslash_path_is_not_a_link():
    """A backslash is an escape character in GFM, never the start of
    a Windows path, so `\\docs\\readme.md` is plain text."""
    text = r"See \docs\readme.md for details."
    results = ExtendedAutolink.extract(text)
    assert results == []


# ===================================================================
#  ExtendedAutolink -- sanitize
# ===================================================================


# ===================================================================
#  ExtendedAutolink -- sanitization chain
#  ExtendedAutolink sanitizes: CodeBlock, CodeInline, InlineImage,
#  Autolink, InlineLink, ReferenceDefinition before matching.
# ===================================================================


def test_extended_autolink_not_inside_inline_link():
    """A URL inside [text](url) should not also appear as an
    ExtendedAutolink."""
    text = "[click](https://example.com)"
    results = ExtendedAutolink.extract(text)
    assert len(results) == 0


def test_extended_autolink_not_inside_autolink():
    """A URL inside <url> should not also appear as an ExtendedAutolink."""
    text = "<https://example.com>"
    results = ExtendedAutolink.extract(text)
    assert len(results) == 0


def test_extended_autolink_not_inside_code_inline():
    """A URL inside backticks should not appear as an ExtendedAutolink."""
    text = "Run `https://example.com` as a test."
    results = ExtendedAutolink.extract(text)
    assert len(results) == 0


def test_extended_autolink_not_inside_inline_image():
    text = "![map](https://example.com/map.png)"
    assert ExtendedAutolink.extract(text) == []


def test_extended_autolink_not_inside_reference_definition():
    text = "[map]: https://example.com/map.html"
    assert ExtendedAutolink.extract(text) == []


def test_extended_autolink_not_after_an_unmatched_angle_bracket():
    """`<www.a.b>` is not an autolink (no scheme), but the `<` is not
    a valid preceding character either, so nothing is extracted."""
    assert ExtendedAutolink.extract("<www.example.com>") == []


# ===================================================================
#  ExtendedAutolink -- GFM 6.9 boundaries (white-box)
#
#  The specification examples live in test_link_gfm_autolinks.py.
#  These pin the edges of the rules those examples illustrate: the
#  valid-domain rule, each step of extended autolink path validation
#  in isolation and in combination, the email and protocol forms,
#  and how scanning resumes around a rejected candidate.
# ===================================================================


def _extended(text: str) -> list[tuple[str, str]]:
    return [
        (link.string, link.url)
        for link in ExtendedAutolink.extract(text)
    ]


# -- valid domain -----------------------------------------------------


def test_extended_autolink_domain_needs_at_least_one_period():
    assert _extended("www.") == []
    assert _extended("www.a") == [("www.a", "http://www.a")]
    assert _extended("http://localhost") == []
    assert _extended("http://localhost/x") == []
    assert _extended("http://a.b") == [("http://a.b", "http://a.b")]


def test_extended_autolink_url_needs_something_domain_shaped():
    """The text after `://` must start with a domain character."""
    assert _extended("http://") == []
    assert _extended("http://.a.b") == []
    assert _extended("https:///x.y") == []


def test_extended_autolink_domain_underscore_in_last_two_segments():
    assert _extended("www.a_b.example.com") == [
        ("www.a_b.example.com", "http://www.a_b.example.com"),
    ]
    assert _extended("www.a_b.com") == []
    assert _extended("www.example.c_m") == []
    assert _extended("https://a_b.c.d") == [
        ("https://a_b.c.d", "https://a_b.c.d"),
    ]
    assert _extended("https://a.b_c.d") == []


def test_extended_autolink_domain_check_stops_where_the_path_starts():
    """An underscore in the path is fine; only the domain segments
    are inspected."""
    assert _extended("www.example.com/x_y") == [
        ("www.example.com/x_y", "http://www.example.com/x_y"),
    ]
    assert _extended("www.a_b.example.com/x") == [
        ("www.a_b.example.com/x", "http://www.a_b.example.com/x"),
    ]


def test_extended_autolink_domain_hyphen_and_digits_allowed():
    assert _extended("www.a-1.b2") == [("www.a-1.b2", "http://www.a-1.b2")]


def test_extended_autolink_domain_may_be_non_ascii():
    """The specification never defines "alphanumeric"; cmark-gfm's
    host check is Unicode-aware for `www.` and `http(s)` domains, so
    an internationalised domain name links. (Email addresses are
    ASCII-only; see the email form below.)"""
    assert _extended("www.bücher.example") == [
        ("www.bücher.example", "http://www.bücher.example"),
    ]
    assert _extended("www.münchen.de") == [
        ("www.münchen.de", "http://www.münchen.de"),
    ]
    assert _extended("https://münchen.de/x") == [
        ("https://münchen.de/x", "https://münchen.de/x"),
    ]


def test_extended_autolink_url_scheme_is_case_insensitive():
    """`HTTP://` and `Https://` link on GitHub; the scheme is kept
    as written in both `string` and `url`."""
    assert _extended("HTTP://a.b") == [("HTTP://a.b", "HTTP://a.b")]
    assert _extended("Https://a.b/x") == [("Https://a.b/x", "Https://a.b/x")]


def test_extended_autolink_ftp_is_not_an_extended_autolink():
    assert _extended("ftp://files.example.com") == []


def test_extended_autolink_www_prefix_must_be_exact():
    assert _extended("ww.example.com") == []
    assert _extended("wwww.example.com") == []
    assert _extended("WWW.example.com") == []


# -- path validation: trailing punctuation ----------------------------


@pytest.mark.parametrize("punct", ["?", "!", ".", ",", ":", "*", "_", "~"])
def test_extended_autolink_each_trailing_punctuation_is_excluded(punct):
    assert _extended(f"www.a.b/x{punct}") == [
        ("www.a.b/x", "http://www.a.b/x"),
    ]


def test_extended_autolink_trailing_punctuation_stripped_repeatedly():
    assert _extended("www.a.b/x?!.,") == [("www.a.b/x", "http://www.a.b/x")]


def test_extended_autolink_interior_punctuation_kept():
    assert _extended("www.a.b/x?y=1,2:3") == [
        ("www.a.b/x?y=1,2:3", "http://www.a.b/x?y=1,2:3"),
    ]


def test_extended_autolink_other_trailing_characters_kept():
    """Only the eight characters the specification lists are trailing
    punctuation. cmark-gfm also strips `'`, `"` and a lone `;`; the
    contract follows the specification text."""
    assert _extended("www.a.b/x-") == [("www.a.b/x-", "http://www.a.b/x-")]
    assert _extended("www.a.b/x;") == [("www.a.b/x;", "http://www.a.b/x;")]
    assert _extended("www.a.b/x'") == [("www.a.b/x'", "http://www.a.b/x'")]


# -- path validation: parentheses -------------------------------------


def test_extended_autolink_balanced_trailing_paren_kept():
    assert _extended("www.a.b/(x)") == [("www.a.b/(x)", "http://www.a.b/(x)")]
    assert _extended("www.a.b/((x))") == [
        ("www.a.b/((x))", "http://www.a.b/((x))"),
    ]


def test_extended_autolink_only_unmatched_trailing_parens_excluded():
    assert _extended("www.a.b/(x))") == [("www.a.b/(x)", "http://www.a.b/(x)")]
    assert _extended("www.a.b/x)))") == [("www.a.b/x", "http://www.a.b/x")]
    assert _extended("www.a.b/((x)))") == [
        ("www.a.b/((x))", "http://www.a.b/((x))"),
    ]


def test_extended_autolink_more_opening_than_closing_parens_kept():
    assert _extended("www.a.b/((x)") == [
        ("www.a.b/((x)", "http://www.a.b/((x)"),
    ]


def test_extended_autolink_trailing_open_paren_is_not_punctuation():
    assert _extended("www.a.b/x(") == [("www.a.b/x(", "http://www.a.b/x(")]


def test_extended_autolink_paren_and_punctuation_trimmed_together():
    assert _extended("(see www.a.b/x.)") == [("www.a.b/x", "http://www.a.b/x")]
    assert _extended("(see www.a.b/x).") == [("www.a.b/x", "http://www.a.b/x")]


# -- path validation: entity-like tail --------------------------------


def test_extended_autolink_entity_like_tail_with_digits_excluded():
    assert _extended("www.a.b/x&hl2;") == [("www.a.b/x", "http://www.a.b/x")]


def test_extended_autolink_semicolon_without_entity_kept():
    assert _extended("www.a.b/x&;") == [("www.a.b/x&;", "http://www.a.b/x&;")]
    assert _extended("www.a.b/x&h-l;") == [
        ("www.a.b/x&h-l;", "http://www.a.b/x&h-l;"),
    ]


def test_extended_autolink_entity_then_punctuation_both_excluded():
    assert _extended("www.a.b/x&amp;.") == [("www.a.b/x", "http://www.a.b/x")]


def test_extended_autolink_entity_only_checked_at_the_end():
    assert _extended("www.a.b/x&amp;y") == [
        ("www.a.b/x&amp;y", "http://www.a.b/x&amp;y"),
    ]


# -- path validation: < ends the link ---------------------------------


def test_extended_autolink_less_than_ends_url_and_www_forms():
    assert _extended("https://a.b/x<y") == [("https://a.b/x", "https://a.b/x")]
    assert _extended("www.a.b<") == [("www.a.b", "http://www.a.b")]


# -- email form -------------------------------------------------------


def test_extended_autolink_email_domain_needs_a_period():
    assert _extended("a@b") == []
    assert _extended("a@b.c") == [("a@b.c", "mailto:a@b.c")]


def test_extended_autolink_email_needs_a_local_part():
    assert _extended("@b.c") == []
    assert _extended("a@@b.c") == []


def test_extended_autolink_email_local_part_characters():
    assert _extended("a.b-c_d+e@f.g") == [
        ("a.b-c_d+e@f.g", "mailto:a.b-c_d+e@f.g"),
    ]
    assert _extended("a!b@f.g") == []
    assert _extended("a!b@f.g and b@f.g") == [("b@f.g", "mailto:b@f.g")]


def test_extended_autolink_email_domain_characters():
    assert _extended("a@b-c_d.e") == [("a@b-c_d.e", "mailto:a@b-c_d.e")]
    assert _extended("a@b.c/d") == [("a@b.c", "mailto:a@b.c")]
    assert _extended("a@b.c?d") == [("a@b.c", "mailto:a@b.c")]


def test_extended_autolink_email_several_trailing_periods_excluded():
    assert _extended("a@b.c..") == [("a@b.c", "mailto:a@b.c")]


def test_extended_autolink_email_empty_domain_segment_ends_the_domain():
    assert _extended("a@b..c") == []
    assert _extended("a@b.c..d") == [("a@b.c", "mailto:a@b.c")]


def test_extended_autolink_email_must_be_ascii():
    """cmark-gfm checks email local parts and domains with ASCII
    `isalnum`, unlike its Unicode-aware host check for `www.` and
    `http(s)` domains. A non-ASCII letter is not an address
    character: before the `@` it breaks the local part, so there is
    no candidate at all; in the domain it ends the domain where it
    stands, like `/` does, and the link is what came before -- or
    nothing, if that leaves the domain without a period."""
    assert _extended("josé@example.com") == []
    assert _extended("jose@exämple.com") == []
    assert _extended("jose@example.cöm") == [
        ("jose@example.c", "mailto:jose@example.c"),
    ]
    assert _extended("jose@example.com") == [
        ("jose@example.com", "mailto:jose@example.com"),
    ]


def test_extended_autolink_email_trailing_period_and_paren():
    assert _extended("(mail a@b.c.)") == [("a@b.c", "mailto:a@b.c")]


# -- protocol form ----------------------------------------------------


def test_extended_autolink_protocol_is_case_sensitive():
    """The specification names `mailto:` and `xmpp:` in lower case
    and cmark-gfm compares them byte for byte."""
    assert _extended("MAILTO:a@b.c") == []
    assert _extended("Xmpp:a@b.c") == []


def test_extended_autolink_xmpp_resource_characters():
    assert _extended("xmpp:a@b.c/r1@d.e") == [
        ("xmpp:a@b.c/r1@d.e", "xmpp:a@b.c/r1@d.e"),
    ]
    assert _extended("xmpp:a@b.c/r_s") == [("xmpp:a@b.c/r", "xmpp:a@b.c/r")]
    assert _extended("xmpp:a@b.c/r-s") == [("xmpp:a@b.c/r", "xmpp:a@b.c/r")]


def test_extended_autolink_protocol_address_must_be_ascii():
    """`mailto:` and `xmpp:` addresses follow the email rule, so they
    are ASCII-only too: a non-ASCII letter in the local part or
    before the domain's period leaves no link, and one after the
    period ends the address there."""
    assert _extended("mailto:josé@b.c") == []
    assert _extended("mailto:jose@bé.c") == []
    assert _extended("xmpp:josé@b.c") == []
    assert _extended("xmpp:jose@b.cé") == [("xmpp:jose@b.c", "xmpp:jose@b.c")]


def test_extended_autolink_xmpp_resource_must_be_ascii():
    """The resource follows the email rule as well: a non-ASCII
    letter ends it, like `_` and `-` do."""
    assert _extended("xmpp:a@b.c/ré") == [("xmpp:a@b.c/r", "xmpp:a@b.c/r")]
    assert _extended("xmpp:a@b.c/é") == [("xmpp:a@b.c", "xmpp:a@b.c")]


def test_extended_autolink_xmpp_empty_resource_is_not_part_of_link():
    assert _extended("xmpp:a@b.c/") == [("xmpp:a@b.c", "xmpp:a@b.c")]


def test_extended_autolink_xmpp_resource_trailing_period_excluded():
    assert _extended("xmpp:a@b.c/r.") == [("xmpp:a@b.c/r", "xmpp:a@b.c/r")]
    assert _extended("xmpp:a@b.c/r..s") == [("xmpp:a@b.c/r", "xmpp:a@b.c/r")]


def test_extended_autolink_mailto_takes_no_resource():
    assert _extended("mailto:a@b.c/r") == [("mailto:a@b.c", "mailto:a@b.c")]


def test_extended_autolink_protocol_address_rejected_as_a_whole():
    """A bad address after a protocol does not fall back to a shorter
    link: the `:` before the address is not a valid preceding
    character."""
    assert _extended("mailto:a@b") == []
    assert _extended("xmpp:a@b.c_") == []


# -- preceding character and scanning ---------------------------------


@pytest.mark.parametrize("before", ["", "\n", "\t", " ", "*", "_", "~", "("])
def test_extended_autolink_valid_preceding_characters(before):
    assert _extended(f"{before}www.a.b") == [("www.a.b", "http://www.a.b")]
    assert _extended(f"{before}mailto:a@b.c") == [
        ("mailto:a@b.c", "mailto:a@b.c"),
    ]
    if before != "_":
        # `_` before a bare address is absorbed into the local part;
        # see test_extended_autolink_email_local_part_absorbs_...
        assert _extended(f"{before}a@b.c") == [("a@b.c", "mailto:a@b.c")]


@pytest.mark.parametrize("before", ["x", "9", '"', "/", ":", "<", "[", "-"])
def test_extended_autolink_invalid_preceding_characters(before):
    assert _extended(f"{before}www.a.b") == []
    assert _extended(f"{before}https://a.b") == []
    assert _extended(f"{before}mailto:a@b.c") == []


def test_extended_autolink_email_local_part_absorbs_leading_delimiters():
    """`_` and `.` are local-part characters, so a leading one is part
    of the address rather than a delimiter before it -- the leftmost
    candidate wins, as in cmark-gfm."""
    assert _extended("_a@b.c") == [("_a@b.c", "mailto:_a@b.c")]


# `_` is both a local-part character and a preceding delimiter, so a
# bare address containing one holds a shorter candidate that starts
# right after it. The preceding-character rule is judged where the
# local part begins, not where the candidate does, so a rejected
# address does not leave a fragment behind.


@pytest.mark.parametrize("text", [
    '"first_last@example.com"',
    "user:first_last@example.com",
    ":mailto:first_last@x.y",
    '"-_a@b.c"',
    '"a_b_c@d.e"',
])
def test_extended_autolink_email_with_underscore_after_invalid_char(text):
    assert _extended(text) == []


def test_extended_autolink_email_with_underscore_glued_to_construct():
    assert _extended("[x](u)ab_c@d.e") == []
    assert _extended("<x@y.z>a_b@c.d") == []


def test_extended_autolink_email_with_underscore_after_valid_char():
    """Positive control: the same addresses link whole when the
    character before the local part is allowed."""
    assert _extended("see a_b@c.d.") == [("a_b@c.d", "mailto:a_b@c.d")]
    assert _extended("(first_last@example.com)") == [
        ("first_last@example.com", "mailto:first_last@example.com"),
    ]
    assert _extended("[x](u) ab_c@d.e") == [("ab_c@d.e", "mailto:ab_c@d.e")]


def test_extended_autolink_email_with_underscore_position():
    """`position` and `string` cover the whole address, from the
    start of the local part."""
    results = ExtendedAutolink.extract("see a_b@c.d.")
    assert len(results) == 1
    assert results[0].position.offset == 4
    assert results[0].position.length == len("a_b@c.d")
    assert results[0].string == "a_b@c.d"


def test_extended_autolink_sanitize_email_with_underscore():
    """sanitize() follows extract(): nothing blanked for a rejected
    address, the whole address blanked for an accepted one."""
    rejected = '"first_last@example.com"'
    assert ExtendedAutolink.sanitize(rejected) == rejected
    accepted = "see a_b@c.d."
    assert ExtendedAutolink.sanitize(accepted) == "see " + " " * 7 + "."


# The constructs blanked before scanning (inline link, inline code,
# autolink, image) become spaces in the sanitized copy. The preceding
# character rule is about the source text, so `)`, `` ` `` and `>`
# still count as the character before the candidate, not the space
# that replaced them.

BLANKED_CONSTRUCTS = [
    "[x](https://a.b)",
    "`code`",
    "<https://a.b>",
    "![i](p.png)",
]


@pytest.mark.parametrize("before", BLANKED_CONSTRUCTS)
def test_extended_autolink_not_directly_after_blanked_construct(before):
    assert _extended(f"{before}www.c.d") == []
    assert _extended(f"{before}https://c.d/e") == []
    assert _extended(f"{before}mailto:a@b.c") == []


@pytest.mark.parametrize("before", BLANKED_CONSTRUCTS)
def test_extended_autolink_after_blanked_construct_and_space(before):
    assert _extended(f"{before} www.c.d") == [("www.c.d", "http://www.c.d")]
    assert _extended(f"{before} https://c.d/e") == [
        ("https://c.d/e", "https://c.d/e"),
    ]
    assert _extended(f"{before} mailto:a@b.c") == [
        ("mailto:a@b.c", "mailto:a@b.c"),
    ]


def test_extended_autolink_rejected_after_blanked_construct_is_rescanned():
    """The preceding-character check happens inside the scan, so a
    candidate rejected for what precedes it does not hide a valid
    link that starts inside it after a delimiter."""
    assert _extended("[x](u)www.a.b(www.c.d)") == [
        ("www.c.d", "http://www.c.d"),
    ]


def test_extended_autolink_sanitize_after_blanked_construct():
    """sanitize() follows extract(): nothing blanked when the link is
    glued to the construct, exactly the link blanked when spaced."""
    glued = "[x](https://a.b)www.c.d"
    assert ExtendedAutolink.sanitize(glued) == glued
    spaced = "[x](https://a.b) www.c.d"
    assert ExtendedAutolink.sanitize(spaced) == "[x](https://a.b) " + " " * 7


def test_extended_autolink_scanning_resumes_after_rejected_candidate():
    """A rejected candidate does not hide a valid link that starts
    inside it after a delimiter."""
    assert _extended("http://nodot(www.a.b)") == [
        ("www.a.b", "http://www.a.b"),
    ]
    assert _extended("a@b-(c@d.e)") == [("c@d.e", "mailto:c@d.e")]


def test_extended_autolink_several_forms_on_one_line():
    text = "www.a.b, https://c.d/e, f@g.h, mailto:i@j.k, and xmpp:l@m.n/o."
    assert _extended(text) == [
        ("www.a.b", "http://www.a.b"),
        ("https://c.d/e", "https://c.d/e"),
        ("f@g.h", "mailto:f@g.h"),
        ("mailto:i@j.k", "mailto:i@j.k"),
        ("xmpp:l@m.n/o", "xmpp:l@m.n/o"),
    ]


def test_extended_autolink_email_inside_url_path_is_part_of_the_url():
    assert _extended("https://a.b/?to=c@d.e") == [
        ("https://a.b/?to=c@d.e", "https://a.b/?to=c@d.e"),
    ]


def test_extended_autolink_www_inside_email_domain_is_the_email():
    assert _extended("a@www.b.c") == [("a@www.b.c", "mailto:a@www.b.c")]


# -- position and sanitize --------------------------------------------


def test_extended_autolink_position_after_non_ascii_prefix():
    text = "café www.a.b."
    results = ExtendedAutolink.extract(text)
    assert len(results) == 1
    assert results[0].position == Position(offset=5, length=len("www.a.b"))
    assert results[0].string == "www.a.b"


def test_extended_autolink_position_length_matches_trimmed_string():
    text = "see www.a.b/(x))) now"
    results = ExtendedAutolink.extract(text)
    assert len(results) == 1
    assert results[0].position.length == len(results[0].string)
    assert text[4:4 + results[0].position.length] == results[0].string


def test_extended_autolink_sanitize_blanks_every_form_across_lines():
    text = "www.a.b\nf@g.h. and xmpp:l@m.n/o/p"
    expected = (
        " " * len("www.a.b") + "\n"
        + " " * len("f@g.h") + ". and "
        + " " * len("xmpp:l@m.n/o") + "/p"
    )
    assert ExtendedAutolink.sanitize(text) == expected


def test_extended_autolink_sanitize_blanks_only_what_extract_reports():
    """sanitize() blanks exactly the spans extract() reports, so a URL
    that extract() ignores because it sits inside an inline link or
    inline code is left alone too."""
    text = "[x](https://a.b) and `www.c.d` here"
    assert ExtendedAutolink.extract(text) == []
    assert ExtendedAutolink.sanitize(text) == text


def test_autolink_sanitize_blanks_only_what_extract_reports():
    text = "`<https://a.b>` here"
    assert Autolink.extract(text) == []
    assert Autolink.sanitize(text) == text


# ===================================================================
#  Cross-type: links not extracted from code blocks
# ===================================================================


# ===================================================================
#  Cross-type: links not extracted from inline code
# ===================================================================


# ===================================================================
#  Cross-type: links inside quote blocks
#  Link extractors do not sanitize QuoteBlock. The > prefix does not
#  interfere with link regex patterns, so links inside blockquotes
#  are correctly extracted.
# ===================================================================


# ===================================================================
#  Syntax variant tests (GFM spec compliance)
# ===================================================================


def test_autolink_ftp():
    """GFM autolinks support ftp:// scheme."""
    text = "<ftp://files.example.com>"
    results = Autolink.extract(text)
    assert len(results) == 1
    assert results[0].url == "ftp://files.example.com"


def test_extended_autolink_parent_dir_not_partial_match():
    """`../sibling/` in prose is not a link, and neither is the
    `./sibling/` that starts one character in."""
    text = "See ../sibling/readme.md for details."
    results = ExtendedAutolink.extract(text)
    assert results == []


# ===================================================================
#  Boundary and degenerate inputs
# ===================================================================


# ===================================================================
#  Idempotency
# ===================================================================


# ===================================================================
#  State mutation
# ===================================================================


# ===================================================================
#  Unicode and non-ASCII
# ===================================================================


def test_inline_link_unicode_text_and_url():
    text = "[café guide](https://example.com/café)"
    results = InlineLink.extract(text)
    assert len(results) == 1
    assert results[0].url == "https://example.com/café"


# ===================================================================
#  Cross-type: links inside tables
# ===================================================================


# ===================================================================
#  Cross-type: links inside quote blocks
# ===================================================================


# ===================================================================
#  InlineLink -- additional syntax variants
# ===================================================================


# ===================================================================
#  ExtendedAutolink scheme forms
# ===================================================================


@pytest.mark.parametrize("scheme", ["https", "http"])
def test_extended_autolink_each_scheme(scheme):
    url = f"{scheme}://example.com"
    results = ExtendedAutolink.extract(f"Visit {url} for more.")
    assert len(results) == 1
    assert results[0].url == url


# --- Reference definitions are not autolink prose (issue #49) ---


def test_extended_autolink_not_matched_inside_reference_definition():
    """GitHub never renders a reference definition as prose, so its
    URL must not be extracted as an extended autolink."""
    from tiredize.markdown.types.document import Document
    text = (
        "# H\n\n"
        "[\\[MS-ADTS\\] - Microsoft Learn]: "
        "https://learn.microsoft.com/en-us/openspecs/ms-adts/8ebf2419\n"
    )
    document = Document()
    document.load(text=text)
    section = document.sections[0]
    assert len(section.autolinks_extended) == 0
    assert len(section.reference_definitions) == 1


def test_extended_autolink_still_matched_in_prose_near_refdef():
    """Prose autolinks keep working when a definition is nearby."""
    from tiredize.markdown.types.document import Document
    text = (
        "# H\n\n"
        "see https://example.com today\n\n"
        "[label]: https://example.org/ref\n"
    )
    document = Document()
    document.load(text=text)
    section = document.sections[0]
    assert len(section.autolinks_extended) == 1
    assert section.autolinks_extended[0].url == "https://example.com"
