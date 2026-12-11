"""ICC color profiles: header fields and descriptive text tags.

Used by JPEG (APP2 ICC_PROFILE) and later PNG (iCCP) and WebP (ICCP).
"""

from __future__ import annotations

from datetime import datetime

from metaex.core.errors import MalformedFileError
from metaex.core.reader import ByteReader
from metaex.core.result import Section

MAX_ICC_SIZE = 64 * 1024 * 1024
MAX_TAGS = 1000
MAX_TEXT = 4096

DEVICE_CLASSES = {
    "scnr": "Input device", "mntr": "Display device", "prtr": "Output device",
    "link": "Device link", "spac": "Color space", "abst": "Abstract", "nmcl": "Named color",
}
PLATFORMS = {"APPL": "Apple", "MSFT": "Microsoft", "SGI": "Silicon Graphics",
             "SUNW": "Sun Microsystems", "TGNT": "Taligent"}
INTENTS = {0: "Perceptual", 1: "Relative colorimetric", 2: "Saturation",
           3: "Absolute colorimetric"}
TEXT_TAGS = (("desc", "description", "Description"),
             ("cprt", "copyright", "Copyright"),
             ("dmnd", "device_manufacturer_description", "Device manufacturer description"),
             ("dmdd", "device_model_description", "Device model description"),
             ("vued", "viewing_conditions_description", "Viewing conditions description"),
             ("targ", "characterization_target", "Characterization target"),
             ("dscm", "display_name", "Display name"))
"""Every text tag a kept profile may have: show displays each in full."""


TEXT_TYPES = ("desc", "mluc", "text")
LUT_TYPES = ("mft1", "mft2", "mAB ", "mBA ")
TAG_TYPES: dict[str, tuple[str, ...]] = {
    **{t: ("XYZ ",) for t in ("wtpt", "bkpt", "rXYZ", "gXYZ", "bXYZ", "lumi")},
    **{t: ("curv", "para") for t in ("rTRC", "gTRC", "bTRC", "kTRC")},
    **{t: LUT_TYPES for t in ("A2B0", "A2B1", "A2B2", "B2A0", "B2A1", "B2A2", "gamt",
                              "pre0", "pre1", "pre2")},
    **{t: TEXT_TYPES for t in ("desc", "cprt", "dmnd", "dmdd", "vued", "targ")},
    "dscm": ("mluc",),
    "chad": ("sf32",), "chrm": ("chrm",), "cicp": ("cicp",), "tech": ("sig ",),
    "ciis": ("sig ",), "meas": ("meas",), "view": ("view",), "vcgt": ("vcgt",),
    "calt": ("dtim",),
}
"""The tags a kept profile may have, and the types each may use. metaex
knows how long each of these types is and what every byte of it means, so
a profile with only these tags holds nothing but its colors and the text
that show displays. Any other tag (the ICC "meta" dictionary, private tags,
profile sequences, named colors, calibration dates, device data written by
operating systems) means the profile is not kept (see profile_problem())."""

D50 = (0xF6D6, 0x10000, 0xD32D)
"""The connection-space illuminant every profile must give (D50, s15Fixed16)."""
D50_TOLERANCE = 0x40
"""Older profiles round D50 differently (Microsoft's RSWOP: 0xF6CA, 0xD309)."""


class _Bad(Exception):
    pass


def _u8(d: bytes, at: int) -> int:
    if at + 1 > len(d):
        raise _Bad("it is too short")
    return d[at]


def _u16(d: bytes, at: int) -> int:
    if at + 2 > len(d):
        raise _Bad("it is too short")
    return int.from_bytes(d[at:at + 2], "big")


def _u32(d: bytes, at: int) -> int:
    if at + 4 > len(d):
        raise _Bad("it is too short")
    return int.from_bytes(d[at:at + 4], "big")


def _zero(d: bytes, start: int, end: int, what: str) -> None:
    if any(d[start:end]):
        raise _Bad(f"its {what} are not zero")


def _fits(end: int, d: bytes) -> int:
    if end > len(d):
        raise _Bad("it is shorter than its contents")
    return end


PARA_PARAMETERS = {0: 1, 1: 3, 2: 4, 3: 5, 4: 7}


def _curve(d: bytes, at: int) -> int:
    """The end of the curv or para curve at ``at``."""
    kind = d[at:at + 4]
    _zero(d, at + 4, at + 8, "reserved bytes")
    if kind == b"curv":
        return _fits(at + 12 + 2 * _u32(d, at + 8), d)
    if kind == b"para":
        function = _u16(d, at + 8)
        _zero(d, at + 10, at + 12, "reserved bytes")
        if function not in PARA_PARAMETERS:
            raise _Bad(f"its curve type {function} is unknown")
        return _fits(at + 12 + 4 * PARA_PARAMETERS[function], d)
    raise _Bad(f"a curve has the type {fourcc(kind)!r}")


def _curves(d: bytes, at: int, count: int, ranges: list[tuple[int, int]]) -> None:
    for _ in range(count):
        end = _curve(d, at)
        ranges.append((at, end))
        at = end + (-end % 4)


def _lut_ab(d: bytes, a_to_b: bool) -> list[tuple[int, int]]:
    inputs, outputs = _u8(d, 8), _u8(d, 9)
    _zero(d, 10, 12, "padding bytes")
    if not (1 <= inputs <= 15 and 1 <= outputs <= 15):
        raise _Bad(f"it has {inputs} inputs and {outputs} outputs")
    b_off, matrix_off, m_off, clut_off, a_off = (_u32(d, 12 + 4 * i) for i in range(5))
    ranges = [(0, 32)]
    # mAB: A curves (inputs) -> CLUT -> M curves -> matrix -> B curves (outputs);
    # mBA: B curves (inputs) -> matrix -> M curves -> CLUT -> A curves (outputs)
    b_count, m_count, a_count = (outputs, outputs, inputs) if a_to_b else (inputs, inputs, outputs)
    for offset, count in ((b_off, b_count), (m_off, m_count), (a_off, a_count)):
        if offset:
            _curves(d, offset, count, ranges)
    if matrix_off:
        ranges.append((matrix_off, _fits(matrix_off + 48, d)))
    if clut_off:
        grid = d[clut_off:_fits(clut_off + 16, d)]
        if any(grid[inputs:]):
            raise _Bad("its color table has grid points for unused inputs")
        precision = _u8(d, clut_off + 16)
        _zero(d, clut_off + 17, clut_off + 20, "padding bytes")
        if precision not in (1, 2):
            raise _Bad(f"its color table has a precision of {precision} bytes")
        points = 1
        for g in grid[:inputs]:
            points *= g
        ranges.append((clut_off, _fits(clut_off + 20 + points * outputs * precision, d)))
    return ranges


def _lut(d: bytes) -> list[tuple[int, int]]:
    kind = d[0:4]
    if kind in (b"mAB ", b"mBA "):
        return _lut_ab(d, kind == b"mAB ")
    inputs, outputs, grid = _u8(d, 8), _u8(d, 9), _u8(d, 10)
    _zero(d, 11, 12, "padding bytes")
    if not (1 <= inputs <= 15 and 1 <= outputs <= 15):
        raise _Bad(f"it has {inputs} inputs and {outputs} outputs")
    if kind == b"mft1":
        size = 48 + 256 * inputs + grid ** inputs * outputs + 256 * outputs
    else:
        in_entries, out_entries = _u16(d, 48), _u16(d, 50)
        size = 52 + 2 * (in_entries * inputs + grid ** inputs * outputs
                         + out_entries * outputs)
    return [(0, _fits(size, d))]


def _ascii_text(raw: bytes, what: str) -> str:
    """Text that ends with its first NUL; only NULs may follow it."""
    if not raw:
        return ""
    nul = raw.find(b"\x00")
    if nul < 0 or any(raw[nul:]):
        raise _Bad(f"its {what} has bytes after the end of the text")
    if nul > MAX_TEXT:
        raise _Bad(f"its {what} is longer than {MAX_TEXT} characters")
    return raw[:nul].decode("latin-1")


def _language(raw: bytes) -> None:
    """A language and country code: ASCII letters, or all zero."""
    if any(raw) and not all(0x41 <= b <= 0x5A or 0x61 <= b <= 0x7A for b in raw):
        raise _Bad("its language code is not a language code")


def _desc(d: bytes) -> list[tuple[int, int]]:
    count = _u32(d, 8)
    end = _fits(12 + count, d)
    text = _ascii_text(d[12:end], "text")
    if len(d) - end < 8:
        return [(0, end)]
    _language(d[end:end + 4])
    chars = _u32(d, end + 4)
    unicode_end = _fits(end + 8 + 2 * chars, d)
    try:
        other = d[end + 8:unicode_end].decode("utf-16-be")
    except UnicodeDecodeError:
        raise _Bad("its Unicode text can't be read") from None
    if other.rstrip("\x00") not in ("", text):
        raise _Bad("its Unicode text is not the same as its text")
    end = unicode_end
    if len(d) - end < 70:
        return [(0, end)]
    script_count = _u8(d, end + 2)
    script = d[end + 3:end + 70]
    if script_count > 67 or any(script[script_count:]):
        raise _Bad("its Macintosh text has bytes after the end of the text")
    shown = script[:script_count].rstrip(b"\x00").decode("latin-1")
    if shown not in ("", text):
        raise _Bad("its Macintosh text is not the same as its text")
    return [(0, end + 70)]


def _text(d: bytes) -> list[tuple[int, int]]:
    raw = d[8:]
    nul = raw.find(b"\x00")
    if nul < 0:
        raise _Bad("its text does not end")
    _ascii_text(raw[:nul + 1], "text")
    return [(0, 8 + nul + 1)]


def mluc_records(d: bytes) -> list[str]:
    """Every different text of an mluc tag. Raises _Bad if any byte is unexplained
    (the caller checks the bytes between and after the texts)."""
    count, record_size = _u32(d, 8), _u32(d, 12)
    if record_size != 12:
        raise _Bad(f"its records are {record_size} bytes long, not 12")
    _fits(16 + 12 * count, d)
    texts = []
    left = len(d)  # records may share a text, which is read once
    seen: set[tuple[int, int]] = set()
    for i in range(count):
        at = 16 + 12 * i
        _language(d[at:at + 4])
        length, offset = _u32(d, at + 4), _u32(d, at + 8)
        if length % 2 or length > 2 * MAX_TEXT:
            raise _Bad("one of its texts has an odd length or is too long")
        if (offset, length) in seen:
            continue
        seen.add((offset, length))
        left -= length
        if left < 0:
            raise _Bad("its texts overlap")
        raw = d[offset:_fits(offset + length, d)]
        try:
            texts.append(raw.decode("utf-16-be"))
        except UnicodeDecodeError:
            raise _Bad("one of its texts can't be read") from None
    return texts


def _mluc(d: bytes) -> list[tuple[int, int]]:
    mluc_records(d)
    count = _u32(d, 8)
    ranges = [(0, 16 + 12 * count)]
    for i in range(count):
        at = 16 + 12 * i
        offset, length = _u32(d, at + 8), _u32(d, at + 4)
        ranges.append((offset, offset + length))
    return ranges


def _vcgt(d: bytes) -> list[tuple[int, int]]:
    kind = _u32(d, 8)
    if kind == 0:
        channels, entries, size = _u16(d, 12), _u16(d, 14), _u16(d, 16)
        if size not in (1, 2):
            raise _Bad(f"its table entries are {size} bytes long")
        return [(0, _fits(18 + channels * entries * size, d))]
    if kind == 1:
        return [(0, _fits(48, d))]
    raise _Bad(f"its type {kind} is unknown")


def _fixed(size: int):
    return lambda d: [(0, _fits(size, d))]


TYPE_CHECKS = {
    "XYZ ": _fixed(20), "sf32": _fixed(44), "cicp": _fixed(12), "sig ": _fixed(12),
    "meas": _fixed(36), "view": _fixed(36), "dtim": _fixed(20),
    "curv": lambda d: [(0, _curve(d, 0))], "para": lambda d: [(0, _curve(d, 0))],
    "chrm": lambda d: [(0, _fits(12 + 8 * _u16(d, 8), d))],
    "mft1": _lut, "mft2": _lut, "mAB ": _lut, "mBA ": _lut,
    "desc": _desc, "text": _text, "mluc": _mluc, "vcgt": _vcgt,
}


def tag_problem(sig: str, data: bytes) -> str | None:
    """Why the data of a tag may hold more than its value, or None."""
    kind = data[0:4].decode("latin-1")
    if kind not in TAG_TYPES[sig]:
        return f"the {sig!r} tag has the type {fourcc(data[0:4])!r}"
    try:
        _zero(data, 4, 8, "reserved bytes")
        ranges = TYPE_CHECKS[kind](data)
    except _Bad as exc:
        return f"the {sig!r} tag: {exc}"
    position = 0
    for start, end in sorted(ranges):
        if start > position and any(data[position:start]):
            return f"the {sig!r} tag has {start - position} bytes that belong to no value"
        position = max(position, end)
    if any(data[position:]):
        return f"the {sig!r} tag has {len(data) - position} bytes after its value"
    return None


def profile_problem(profile: bytes) -> str | None:
    """Why a profile may hold data that is not part of the color profile,
    or None. A cleaned file keeps an ICC profile byte for byte, so it is
    only kept if every tag is a known color tag, every byte belongs to the
    header, the tag table or a tag (bytes between tags must be zero) and the
    reserved header bytes are zero; every tag is one of TAG_TYPES, with a
    type allowed for it, and every byte of its data is part of its value
    (or zero padding)."""
    n = len(profile)
    if n < 132:
        return f"the profile is too short ({n} bytes)"
    declared = int.from_bytes(profile[0:4], "big")
    if declared != n:
        return f"the header says {declared} bytes, but the profile has {n}"
    if profile[36:40] != b"acsp":
        return "no 'acsp' signature"
    if any(profile[100:128]) or any(profile[10:12]):
        return "the reserved bytes of the header are not zero"
    if int.from_bytes(profile[44:48], "big") & ~0x3:
        return "the header flags have bits the ICC doesn't define"
    if int.from_bytes(profile[56:64], "big") & ~0xF:
        return "the header's device attributes have bits the ICC doesn't define"
    illuminant = [int.from_bytes(profile[68 + 4 * i:72 + 4 * i], "big", signed=True)
                  for i in range(3)]
    if any(illuminant) and any(abs(v - d) > D50_TOLERANCE for v, d in zip(illuminant, D50)):
        return "the header's illuminant is not D50"
    count = int.from_bytes(profile[128:132], "big")
    table_end = 132 + 12 * count
    if count > MAX_TAGS or table_end > n:
        return f"the tag table ({count} tags) does not fit in the profile"
    ranges = [(0, table_end)]
    seen: set[str] = set()
    checked: dict[tuple[int, int], str | None] = {}
    for i in range(count):
        entry = profile[132 + 12 * i : 144 + 12 * i]
        sig = entry[0:4].decode("latin-1")
        offset, size = int.from_bytes(entry[4:8], "big"), int.from_bytes(entry[8:12], "big")
        if sig not in TAG_TYPES:
            return f"it has a tag metaex can't check ({fourcc(entry[0:4])!r})"
        if sig in seen:
            return f"it has two {sig!r} tags"
        seen.add(sig)
        if offset < table_end or offset > n or size > n - offset:
            return f"the {sig!r} tag is outside the profile"
        # tags often share their data (rTRC, gTRC and bTRC): check it once
        if (offset, size) not in checked:
            checked[(offset, size)] = tag_problem(sig, profile[offset:offset + size])
        problem = checked[(offset, size)]
        if problem is not None:
            return problem
        ranges.append((offset, offset + size))
    position = 0
    for start, end in sorted(ranges):
        if start > position and any(profile[position:start]):
            return f"{start - position} bytes at offset {position} belong to no tag"
        position = max(position, end)
    if position < n and any(profile[position:]):
        return f"{n - position} bytes at the end belong to no tag"
    return None


def fourcc(raw: bytes) -> str:
    """A 4-byte signature as text; "(none)" if zero, hex if not printable."""
    if raw == b"\x00\x00\x00\x00":
        return "(none)"
    if all(0x20 <= b < 0x7F for b in raw):
        return raw.decode("ascii").strip() or "(none)"
    return "0x" + raw.hex()


def icc_section(profile: bytes, warnings: list[str]) -> Section:
    """Header fields and text tags of an ICC profile.

    Raises MalformedFileError if the 128-byte header is missing.
    """
    if len(profile) > MAX_ICC_SIZE:
        raise MalformedFileError(f"ICC profile is larger than {MAX_ICC_SIZE} bytes")
    r = ByteReader(profile, "big")
    if len(profile) < 128:
        raise MalformedFileError(f"ICC profile is too short ({len(profile)} bytes)")
    section = Section("icc", "ICC profile")
    declared = r.u32("profile size")
    section.add("size", "Size", f"{len(profile)} bytes")
    if declared != len(profile):
        warnings.append(f"ICC profile header says {declared} bytes, but {len(profile)} "
                        "were found")
    section.add("cmm", "Preferred CMM", fourcc(r.read(4)))
    major, minor_bugfix = r.u8(), r.u8()
    r.skip(2)
    section.add("version", "Version", f"{major}.{minor_bugfix >> 4}.{minor_bugfix & 0xF}")
    device_class = fourcc(r.read(4))
    section.add("device_class", "Device class", DEVICE_CLASSES.get(device_class, device_class))
    section.add("color_space", "Color space", fourcc(r.read(4)))
    section.add("pcs", "Connection space", fourcc(r.read(4)))
    stamp = [r.u16() for _ in range(6)]
    try:
        created = datetime(*stamp).isoformat()
    except ValueError:
        created = "invalid date " + "-".join(str(v) for v in stamp)
    section.add("created", "Profile created", created)
    if r.read(4) != b"acsp":
        warnings.append("ICC profile has no 'acsp' signature; it may not be a valid profile")
    platform = fourcc(r.read(4))
    section.add("platform", "Primary platform", PLATFORMS.get(platform, platform))
    r.skip(4)  # flags
    manufacturer = fourcc(r.read(4))
    model = fourcc(r.read(4))
    section.add("device_manufacturer", "Device manufacturer", manufacturer,
                sensitive=manufacturer != "(none)")
    section.add("device_model", "Device model", model, sensitive=model != "(none)")
    r.skip(8)  # attributes
    intent = r.u32()
    section.add("rendering_intent", "Rendering intent", INTENTS.get(intent, str(intent)))
    r.skip(12)  # illuminant
    section.add("creator", "Profile creator", fourcc(r.read(4)))
    profile_id = r.read(16)
    section.add("profile_id", "Profile ID",
                profile_id.hex() if any(profile_id) else "(not set)")

    problem = profile_problem(profile)
    if problem is not None:
        section.add("unchecked_data", "Data metaex can't check", problem, sensitive=True)
        warnings.append(f"the ICC profile may hold data that is not part of it ({problem}); "
                        "strip removes the profile")
    tags = _tag_table(r, warnings)
    calibrated = _date_tag(profile, *tags["calt"]) if "calt" in tags else None
    if calibrated is not None:
        section.add("calibration_date", "Calibrated", calibrated)
    for sig, key, label in TEXT_TAGS:
        if sig in tags:
            offset, size = tags[sig]
            text = _text_tag(profile, offset, size)
            if text is not None:
                section.add(key, label, text)
    return section


def _tag_table(r: ByteReader, warnings: list[str]) -> dict[str, tuple[int, int]]:
    tags: dict[str, tuple[int, int]] = {}
    try:
        r.seek(128)
        count = r.u32("ICC tag count")
        if count > MAX_TAGS:
            warnings.append(f"ICC profile claims {count} tags; only {MAX_TAGS} were read")
            count = MAX_TAGS
        for _ in range(count):
            sig = r.read(4, "ICC tag signature").decode("latin-1")
            offset, size = r.u32("ICC tag offset"), r.u32("ICC tag size")
            tags.setdefault(sig, (offset, size))
    except MalformedFileError as exc:
        warnings.append(f"ICC tag table is truncated: {exc}")
    return tags


def _date_tag(profile: bytes, offset: int, size: int) -> str | None:
    """A dtim tag (calibration date) as text; None if it is not one."""
    tag = profile[offset : offset + size]
    if offset > len(profile) or len(tag) < 20 or tag[0:4] != b"dtim":
        return None
    stamp = [int.from_bytes(tag[8 + 2 * i : 10 + 2 * i], "big") for i in range(6)]
    try:
        return datetime(*stamp).isoformat()
    except ValueError:
        return "invalid date " + "-".join(str(v) for v in stamp)


def _text_tag(profile: bytes, offset: int, size: int) -> str | None:
    """Decode a desc / mluc / text tag; None if it is out of bounds or unknown."""
    if offset > len(profile) or size > len(profile) - offset or size < 12:
        return None
    tag = ByteReader(profile[offset : offset + size], "big")
    try:
        kind = tag.read(4)
        tag.skip(4)
        if kind == b"desc":
            n = tag.u32()
            raw = tag.read(min(n, tag.remaining, MAX_TEXT))
            return raw.split(b"\x00", 1)[0].decode("latin-1").strip()
        if kind == b"text":
            raw = tag.read(min(tag.remaining, MAX_TEXT))
            return raw.split(b"\x00", 1)[0].decode("latin-1").strip()
        if kind == b"mluc":
            try:
                texts = mluc_records(profile[offset : offset + size])
            except _Bad:
                return None
            shown = dict.fromkeys(value.strip() for value in texts)
            return " | ".join(shown) if shown else None
    except MalformedFileError:
        return None
    return None


# Header device fields that name a color standard rather than a device.
GENERIC_DEVICES = {("IEC", "sRGB")}


def named_device(section: Section) -> str | None:
    """"<manufacturer> <model>" if an ICC profile section names a device, else None.

    Standard profiles that only name a color standard (IEC sRGB) don't count.
    """
    values = []
    for key in ("device_manufacturer", "device_model"):
        f = section.get(key)
        if f is not None and isinstance(f.value, str) and f.value != "(none)":
            values.append(f.value)
        else:
            values.append(None)
    if tuple(values) in GENERIC_DEVICES:
        return None
    named = [v for v in values if v]
    return " ".join(named) if named else None
