"""Keep stylesheet tokens and valid SVG rendering attributes through strip."""

import pytest

from metaex.core.errors import CannotCleanError
from metaex.core.verify import verify
from metaex.formats import svg


def document(body):
    return (b'<svg xmlns="http://www.w3.org/2000/svg" '
            b'xmlns:xlink="http://www.w3.org/1999/xlink">' + body + b'</svg>')


def test_css_comments_and_xlink_roles_are_removed():
    original = document(
        b'<style>text { font-family: "/* literal */"; }<![CDATA[/* private */]]>'
        b'.a/**/.b { fill: red; }</style>'
        b'<a xlink:role="https://example.invalid/role" xlink:arcrole="urn:role" '
        b'style="color: /* private */ red"><text>x</text></a>'
    )
    assert not verify(original).clean
    cleaned = svg.strip(original)
    assert b"private" not in cleaned
    assert b"xlink:role" not in cleaned and b"xlink:arcrole" not in cleaned
    assert b'"/* literal */"' in cleaned
    assert b".a/**/.b" in cleaned
    assert verify(cleaned, original).clean
    assert svg.strip(cleaned) == cleaned


@pytest.mark.parametrize("body,attribute", [
    (b'<switch><g systemLanguage="Jane Doe"/></switch>', "systemLanguage"),
    (b'<switch><g systemLanguage="x-janedoe-example, x-janedoe-example"/></switch>',
     "systemLanguage"),
    (b'<switch><g systemLanguage="en-US-x-janedoe-example"/></switch>', "systemLanguage"),
    (b'<switch><g systemLanguage="en-US-u-ca-gregory"/></switch>', "systemLanguage"),
    (b'<switch><g systemLanguage="i-klingon"/></switch>', "systemLanguage"),
    (b'<filter><feFlood result="Jane Doe"/></filter>', "result"),
    (b'<filter><feBlend in="Jane Doe" in2="SourceAlpha"/></filter>', "in"),
    (b'<filter><feBlend in="SourceGraphic" in2="Jane Doe"/></filter>', "in2"),
])
def test_out_of_syntax_attribute_values_are_reported_and_refused(body, attribute):
    original = document(body)
    assert not verify(original).clean
    with pytest.raises(CannotCleanError, match=attribute + " on"):
        svg.strip(original)


def test_language_tags_and_filter_references_are_kept():
    original = document(
        b'<switch><g systemLanguage="en-US, fr-CA"/></switch>'
        b'<filter><feFlood result="jane_doe_at_example_com"/>'
        b'<feBlend in="jane_doe_at_example_com" in2="SourceAlpha"/></filter>'
    )
    rendering = next(section for section in svg.parse(original)["sections"]
                     if section.key == "svg_rendering_names")
    assert [field.value for field in rendering.fields] == [
        "en-US, fr-CA", "jane_doe_at_example_com", "jane_doe_at_example_com", "SourceAlpha",
    ]
    assert all(field.sensitive for field in rendering.fields)
    cleaned = svg.strip(original)
    assert b'systemLanguage="en-US, fr-CA"' in cleaned
    assert b'in="jane_doe_at_example_com" in2="SourceAlpha"' in cleaned
    assert verify(cleaned, original).clean


@pytest.mark.parametrize("url", [r"url(example.invalid/a/*b*/c)", r"\75rl(example.invalid/a/*b*/c)"])
def test_unquoted_css_url_is_preserved(url):
    css = "g { fill: " + url + "; /* comment */ }"
    assert svg.scrub_css(css) == css.replace("/* comment */", "/**/")


def test_kept_filter_names_are_listed_once_and_capped():
    from metaex.formats import svg as svg_format

    filters = "".join(f'<filter id="f{i}"><feGaussianBlur result="n{i}"/>'
                      f'<feOffset in="n{i}" result="shared"/></filter>' for i in range(250))
    data = ('<svg xmlns="http://www.w3.org/2000/svg">' + filters + "</svg>").encode()
    section = next(s for s in svg_format.parse(data)["sections"]
                   if s.key == "svg_rendering_names")
    pairs = [(f.label.split(" ")[0], f.value) for f in section.fields if f.key != "more"]
    assert len(pairs) == svg_format.MAX_LISTED and len(set(pairs)) == len(pairs)
    # 250 result names n0..n249, "shared" once: 251 distinct (name, value) pairs;
    # the in="nX" references repeat a value under another attribute name: 250 more
    assert section.get("more").value == f"{501 - svg_format.MAX_LISTED} more not listed"
