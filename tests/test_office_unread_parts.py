"""Office parts that metaex doesn't read are "not checked".

Regression test: a part counted as used, and was copied as it was, as soon
as any relationship led to it (even one of a made-up type) or the
OpenDocument manifest listed it. Nothing read, listed or reported such a
part, so an e-mail address or a user folder path in it survived strip and
verify said CLEAN. Such parts (XML in a namespace Office doesn't write,
binary parts that are not images, media, objects or macros, embedded
fonts) are now listed by show and risk, and verify says NOT CLEAN."""

import pytest

from helpers import odf, ooxml
from metaex.core import ooxml as core_ooxml
from metaex.core.verify import verify
from metaex.formats import docx, odt, pptx, xlsx

SECRET = b"jane.doe@example.com C:/Users/janedoe/Documents/offer.docx"
MADE_UP = "http://example.com/relationships/jane"


def linked(builder, main: str, part: str, data: bytes, ctype: str, rel: str = MADE_UP) -> bytes:
    pkg = builder()
    pkg.add_linked(main, rel, part, data, ctype)
    return pkg.build()


def hello():
    return ooxml.docx(ooxml.paragraph("Hello"))


CASES = {
    "docx binary": (docx, lambda: linked(hello, "word/document.xml", "word/jane.bin", SECRET,
                                         "application/octet-stream"), "word/jane.bin"),
    "docx unknown XML": (docx, lambda: linked(
        hello, "word/document.xml", "word/jane.xml",
        b'<?xml version="1.0"?><jane xmlns="urn:x-jane"><who>' + SECRET + b"</who></jane>",
        "application/xml"), "word/jane.xml"),
    "docx XML without namespace": (docx, lambda: linked(
        hello, "word/document.xml", "word/jane.xml", b"<jane>" + SECRET + b"</jane>",
        "application/xml"), "word/jane.xml"),
    "xlsx binary": (xlsx, lambda: linked(ooxml.xlsx, "xl/workbook.xml", "xl/jane.bin", SECRET,
                                         "application/octet-stream"), "xl/jane.bin"),
    "pptx binary": (pptx, lambda: linked(ooxml.pptx, "ppt/presentation.xml", "ppt/jane.bin",
                                         SECRET, "application/octet-stream"), "ppt/jane.bin"),
    "docx embedded font": (docx, lambda: linked(
        hello, "word/document.xml", "word/fonts/font1.odttf", bytes(32) + SECRET,
        "application/vnd.openxmlformats-officedocument.obfuscatedFont", rel=ooxml.REL + "font"),
        "word/fonts/font1.odttf"),
}


def odt_with_listed_file() -> bytes:
    doc = odf.Document("odt", "<text:p>Hello</text:p>")
    doc.add("jane.bin", SECRET, "application/octet-stream")
    return doc.build()


CASES["odt listed file"] = (odt, odt_with_listed_file, "jane.bin")


@pytest.mark.parametrize("module, make, part", CASES.values(), ids=CASES.keys())
def test_unread_parts_are_not_checked(module, make, part):
    data = make()
    parsed = module.parse(data)
    section = next(s for s in parsed["sections"] if s.key == "office_unread_parts")
    assert section.get(part) is not None
    assert any(item.startswith(part + ":") for item in parsed["unchecked"])

    cleaned = module.strip(data)
    result = verify(cleaned, data)
    assert result.checked_clean  # nothing metaex reads is left over...
    assert not result.clean      # ...but the part it can't read makes it NOT CLEAN
    assert any(item.startswith(part + ":") for item in result.unchecked)


@pytest.mark.parametrize("module, make", [
    (docx, hello),
    (xlsx, ooxml.xlsx), (pptx, ooxml.pptx),
    (odt, lambda: odf.Document("odt", "<text:p>Hello</text:p>").build()),
])
def test_ordinary_documents_have_no_unread_parts(module, make):
    data = make()
    data = data.build() if hasattr(data, "build") else data
    parsed = module.parse(data)
    assert parsed["unchecked"] == []
    assert verify(module.strip(data), data).clean


def test_empty_parts_hold_nothing():
    data = linked(hello, "word/document.xml", "word/empty.bin", b"", "application/octet-stream")
    assert docx.parse(data)["unchecked"] == []


@pytest.mark.parametrize("data, expected", [
    (b'<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"/>',
     ("http://schemas.openxmlformats.org/wordprocessingml/2006/main", "document")),
    (b"<root/>", ("", "root")),
    (b"not xml", None),
    (b'<?xml version="1.0" encoding="UTF-A"?><a/>', None),
    (b'<!DOCTYPE a [<!ENTITY e "x">]><a>&e;</a>', None),
])
def test_root_name(data, expected):
    assert core_ooxml.root_name(data) == expected
