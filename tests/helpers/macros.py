"""Documents with macros: what verify says about them.

metaex doesn't read macro code, which often holds user names and paths, so
macros are "not checked" items: a cleaned document with macros has no
leftovers, but its verdict is NOT CLEAN (verify exits with 3)."""

MACRO_ITEM = "macros (their code is not checked)"
"""The end of every "not checked" item for a macro project (VBA or OpenDocument)."""

NOT_CLEAN_EXIT = 3

MACRO_SAMPLES = ("docx/macro.docm", "odt/kitchen_sink.odt", "ods/kitchen_sink.ods",
                 "odp/kitchen_sink.odp")
"""Committed samples that contain macros."""


def only_macros(unchecked: list[str]) -> bool:
    """True if every "not checked" item is a macro project (and there is one)."""
    return bool(unchecked) and all(item.endswith(MACRO_ITEM) for item in unchecked)


def has_macros(name: str) -> bool:
    """Whether a sample (by its path under tests/samples, or a file name used
    in a test) contains macros."""
    return name.replace("\\", "/").endswith(MACRO_SAMPLES) or name.endswith(".docm")
