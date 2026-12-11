"""Parts that hold names are found whatever content type the file declares.

Regression test: comments, people and properties were looked up by their
exact content type, and only the first properties part was used. A file that
declared "application/xml" (programs open the part by its relationship), or
had a second properties part, kept its names in the cleaned copy, which
verify called CLEAN; show did not list the comments at all."""

import io
import zipfile

import pytest

from helpers import ooxml as o
from metaex.core.verify import verify
from metaex.formats import docx, pptx, xlsx


def names_in(data: bytes) -> list[str]:
    archive = zipfile.ZipFile(io.BytesIO(data))
    return [n for n in archive.namelist() if b"jane" in archive.read(n).lower()]


def shown(module, data: bytes) -> str:
    return str([f.value for s in module.parse(data)["sections"] for f in s.fields])


@pytest.mark.parametrize("declared", [lambda t: "application/xml", str.upper])
@pytest.mark.parametrize("module, pkg", [
    (docx, lambda: o.add_word_comments(o.docx(o.COMMENTED_BODY, extra_ns=o.WORD_NAMESPACES))),
    (xlsx, lambda: o.add_excel_comments(o.xlsx())),
    (pptx, lambda: o.add_ppt_comments(o.pptx())),
])
def test_comments_and_people_with_another_content_type(module, pkg, declared):
    pkg = pkg()
    expected = shown(module, pkg.build())
    assert "Jane Doe" in expected
    for name, ctype in pkg.overrides.items():
        if any(word in name.lower() for word in ("comment", "people", "person", "authors")):
            pkg.overrides[name] = declared(ctype)
    data = pkg.build()
    assert shown(module, data) == expected
    cleaned = module.strip(data)
    result = verify(cleaned, data)
    assert result.clean and result.image_data_match is True, result.problems
    assert "Jane" not in shown(module, cleaned)
    if module is not xlsx:  # the note's own text starts with the author's name
        assert names_in(cleaned) == []


@pytest.mark.parametrize("rel, xml, ctype", [
    (o.PKG_REL + "metadata/core-properties", o.core_xml(), o.CORE_TYPE),
    ("extended-properties", o.app_xml({"Manager": "Jane Doe"}), o.APP_TYPE),
    ("custom-properties", o.custom_xml({"Owner": "Jane Doe"}), "application/xml"),
])
def test_a_second_properties_part_is_shown_and_cleaned(rel, xml, ctype):
    pkg = o.docx(o.paragraph("Hello"))
    pkg.add_linked("", rel, "docProps/one.xml", xml.replace("Jane", "June"), ctype)
    pkg.add_linked("word/document.xml", rel, "docProps/two.xml", xml, ctype)
    data = pkg.build()
    assert "Jane Doe" in shown(docx, data) and "June Doe" in shown(docx, data)
    cleaned = docx.strip(data)
    assert names_in(cleaned) == []
    assert verify(cleaned, data).clean
