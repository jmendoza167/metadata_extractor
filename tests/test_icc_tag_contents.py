"""ICC profiles with data hidden inside known tags.

Regression test: a profile was kept once every tag had a known signature,
but what a tag held was never checked. A white point (XYZ, 20 bytes)
declared longer than 20 bytes, a description with text after its NUL, or
extra records in a multi-language text kept a name or an e-mail address in
the cleaned file, and show, risk and verify displayed none of it. Every
kept tag now has a type metaex knows, and every byte of it is part of its
value (or zero padding); text tags are shown in full."""

import struct
import time

import pytest

from helpers import gif as gif_helpers
from helpers import webp as webp_helpers
from helpers.jpeg import icc_segments, make_jpeg
from helpers.png import iccp, make_png
from metaex.core import icc
from metaex.core.verify import verify
from metaex.formats import gif, jpeg, png, webp

SECRET = b"Jane Doe jane.doe@example.com"
D50 = struct.pack(">3i", 0xF6D6, 0x10000, 0xD32D)


def profile(*tags: tuple[bytes, bytes], illuminant: bytes = D50) -> bytes:
    """A v4 display profile with these (signature, data) tags."""
    header = bytearray(128)
    header[4:8] = b"lcms"
    header[8], header[9] = 4, 0x30
    header[12:16], header[16:20], header[20:24] = b"mntr", b"RGB ", b"XYZ "
    struct.pack_into(">6H", header, 24, 2024, 5, 1, 12, 30, 0)
    header[36:40], header[40:44] = b"acsp", b"APPL"
    header[68:80] = illuminant
    start = 128 + 4 + 12 * len(tags)
    table, body = [], bytearray()
    for sig, data in tags:
        table.append(sig + struct.pack(">II", start + len(body), len(data)))
        body += data + bytes(-len(data) % 4)
    out = bytearray(header + struct.pack(">I", len(tags)) + b"".join(table) + body)
    struct.pack_into(">I", out, 0, len(out))
    return bytes(out)


def xyz(*values: int) -> bytes:
    return b"XYZ " + bytes(4) + struct.pack(f">{len(values)}i", *values)


def desc(text: bytes, unicode: str = "", script: bytes = b"") -> bytes:
    out = b"desc" + bytes(4) + struct.pack(">I", len(text)) + text
    utf16 = unicode.encode("utf-16-be")
    out += b"enUS" + struct.pack(">I", len(utf16) // 2) + utf16
    return out + bytes(2) + bytes([len(script)]) + script.ljust(67, b"\x00")


def text(value: bytes) -> bytes:
    return b"text" + bytes(4) + value


def mluc(*records: tuple[bytes, str]) -> bytes:
    head = b"mluc" + bytes(4) + struct.pack(">II", len(records), 12)
    strings, table = b"", b""
    base = 16 + 12 * len(records)
    for lang, value in records:
        raw = value.encode("utf-16-be")
        table += lang + struct.pack(">II", len(raw), base + len(strings))
        strings += raw
    return head + table + strings


def curv(*values: int) -> bytes:
    return b"curv" + bytes(4) + struct.pack(f">I{len(values)}H", len(values), *values)


def para(function: int, *params: int) -> bytes:
    return b"para" + bytes(4) + struct.pack(f">HH{len(params)}i", function, 0, *params)


WHITE = xyz(0xF6D6, 0x10000, 0xD32D)
GOOD = {
    "matrix profile": profile((b"desc", desc(b"sRGB\x00", "sRGB")),
                              (b"cprt", text(b"No copyright\x00")),
                              (b"wtpt", WHITE), (b"rXYZ", xyz(1, 2, 3)),
                              (b"gXYZ", xyz(4, 5, 6)), (b"bXYZ", xyz(7, 8, 9)),
                              (b"rTRC", curv(0x233)), (b"gTRC", para(3, 1, 2, 3, 4, 5)),
                              (b"bTRC", curv()),
                              (b"chad", b"sf32" + bytes(4) + bytes(36))),
    "multi-language text": profile((b"desc", mluc((b"enUS", "Display"), (b"frFR", "Ecran")))),
    "no illuminant": profile((b"wtpt", WHITE), illuminant=bytes(12)),
    # Microsoft's RSWOP.icm: D50 rounded differently, NULs after the text,
    # a calibration date
    "older D50 rounding": profile((b"wtpt", WHITE),
                                  illuminant=struct.pack(">3i", 0xF6CA, 0x10000, 0xD309)),
    "description padded with NULs": profile((b"desc", desc(b"Swop\x00\x00\x00"))),
    "calibration date": profile((b"calt", b"dtim" + bytes(4)
                                 + struct.pack(">6H", 2000, 10, 20, 0, 51, 7))),
    "v2 description without the Unicode part": profile(
        (b"desc", b"desc" + bytes(4) + struct.pack(">I", 5) + b"sRGB\x00")),
    "LUT profile": profile((b"A2B0", b"mft1" + bytes(4) + bytes([1, 1, 2, 0]) + bytes(36)
                            + bytes(256) + bytes(2) + bytes(256))),
}
BAD = {
    "white point longer than an XYZ": profile((b"wtpt", WHITE + SECRET)),
    "white point with several XYZ values": profile((b"wtpt", xyz(*range(6)))),
    "text after the description's NUL": profile((b"desc", desc(b"sRGB\x00" + SECRET))),
    "Unicode description differs": profile((b"desc", desc(b"sRGB\x00", SECRET.decode()))),
    "Macintosh description differs": profile((b"desc", desc(b"sRGB\x00", "", SECRET[:60]))),
    "bytes after a text": profile((b"cprt", text(b"(c)\x00" + SECRET))),
    "mluc bytes between texts": profile((b"desc", mluc((b"enUS", "sRGB")) + SECRET)),
    "mluc language code": profile((b"desc", mluc((b"\x01\x02\x03\x04", "sRGB")))),
    "curve with data after it": profile((b"rTRC", curv(0x233) + SECRET)),
    "unknown para function": profile((b"rTRC", para(9, 1))),
    "wrong type for the tag": profile((b"wtpt", text(SECRET + b"\x00"))),
    "reserved tag bytes": profile((b"wtpt", b"XYZ " + SECRET[:4] + WHITE[8:])),
    "a tag metaex can't check": profile((b"pseq", b"pseq" + bytes(4) + SECRET)),
    "two tags with the same signature": profile((b"desc", desc(b"sRGB\x00")),
                                                (b"desc", desc(SECRET + b"\x00"))),
    "illuminant": profile((b"wtpt", WHITE), illuminant=SECRET[:12]),
    "header flags": profile((b"wtpt", WHITE)),  # flags set below
    "LUT longer than its tables": profile((b"A2B0", b"mft1" + bytes(4) + bytes([1, 1, 2, 0]) + bytes(36)
                                           + bytes(256) + bytes(2) + bytes(256) + SECRET)),
}
flagged = bytearray(BAD["header flags"])
flagged[44:48] = b"Jane"
BAD["header flags"] = bytes(flagged)


@pytest.mark.parametrize("data", GOOD.values(), ids=GOOD.keys())
def test_color_profiles_are_kept(data):
    assert icc.profile_problem(data) is None
    image = make_jpeg(*icc_segments(data))
    cleaned = jpeg.strip(image)
    assert b"ICC_PROFILE" in cleaned and verify(cleaned, image).clean


@pytest.mark.parametrize("data", BAD.values(), ids=BAD.keys())
def test_hidden_data_is_found(data):
    assert icc.profile_problem(data) is not None


@pytest.mark.parametrize("data", BAD.values(), ids=BAD.keys())
def test_every_container_removes_the_profile(data):
    images = {
        jpeg: make_jpeg(*icc_segments(data)),
        png: make_png(before_idat=(iccp(data),)),
        webp: webp_helpers.extended(webp_helpers.iccp(data),
                                    webp_helpers.chunk("VP8L", webp_helpers.vp8l(4, 4))),
        gif: gif_helpers.make_gif(gif_helpers.icc_extension(data), gif_helpers.image()),
    }
    for module, image in images.items():
        cleaned = module.strip(image)
        assert SECRET[:4] not in cleaned, module.__name__
        assert verify(cleaned, image).clean
        assert not verify(image).clean


def test_every_text_is_shown():
    data = profile((b"desc", mluc((b"enUS", "Display"), (b"frFR", "Jane's screen"))),
                   (b"targ", text(b"FOGRA39 Jane Doe\x00")),
                   (b"vued", desc(b"IEC 61966-2.1\x00")))
    section = icc.icc_section(data, [])
    assert "Jane's screen" in section.get("description").value
    assert section.get("characterization_target").value == "FOGRA39 Jane Doe"
    assert section.get("viewing_conditions_description").value == "IEC 61966-2.1"


def test_the_calibration_date_is_shown():
    data = profile((b"calt", b"dtim" + bytes(4) + struct.pack(">6H", 2000, 10, 20, 0, 51, 7)))
    assert icc.icc_section(data, []).get("calibration_date").value == "2000-10-20T00:51:07"


def raw_mluc(records: list[tuple[int, int]], texts: bytes) -> bytes:
    """An mluc tag; each record is (offset in ``texts``, length)."""
    start = 16 + 12 * len(records)
    return (b"mluc" + bytes(4) + struct.pack(">II", len(records), 12)
            + b"".join(b"enUS" + struct.pack(">II", length, start + at) for at, length in records)
            + texts)


def test_records_sharing_a_text_are_read_once():
    """Regression: each record kept its own copy (8 KB for 12 bytes of file)."""
    tag = raw_mluc([(0, 8192)] * 50_000, "x".encode("utf-16-be") * 4096)
    assert icc.mluc_records(tag) == ["x" * 4096]


def test_overlapping_texts_are_refused():
    tag = raw_mluc([(2 * n, 4096) for n in range(1000)], bytes(8192))
    with pytest.raises(icc._Bad, match="overlap"):
        icc.mluc_records(tag)


def test_many_different_texts_are_shown_quickly():
    """Regression: 20,000 different texts took 2 seconds, 200,000 took minutes."""
    count = 200_000
    texts = b"".join(struct.pack(">HH", 0x4E00 + n // 4096, 0x4E00 + n % 4096)
                     for n in range(count))
    tag = raw_mluc([(4 * n, 4) for n in range(count)], texts)
    start = time.perf_counter()
    assert icc._text_tag(tag, 0, len(tag)).count(" | ") == count - 1
    assert time.perf_counter() - start < 10
