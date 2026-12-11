import os

import pytest

from metaex.core.errors import FileAccessError
from metaex.core.writer import write_new_file, write_verified


def test_writes_new_file(tmp_path):
    p = tmp_path / "out.bin"
    write_new_file(p, b"data")
    assert p.read_bytes() == b"data"


def test_refuses_existing_file(tmp_path):
    p = tmp_path / "out.bin"
    p.write_bytes(b"keep me")
    with pytest.raises(FileAccessError, match="refusing to overwrite"):
        write_new_file(p, b"new")
    assert p.read_bytes() == b"keep me"


def test_refuses_directory(tmp_path):
    with pytest.raises(FileAccessError):
        write_new_file(tmp_path, b"x")


def test_missing_parent_directory(tmp_path):
    with pytest.raises(FileAccessError, match="cannot write"):
        write_new_file(tmp_path / "no" / "such" / "dir.bin", b"x")


def test_replacing_a_read_only_file_leaves_no_temp_file(tmp_path):
    """Regression: on Windows the replace fails, and the read-only temp file (the
    cleaned copy) stayed in the folder. Elsewhere the replace just works."""
    p = tmp_path / "photo.jpg"
    p.write_bytes(b"original")
    p.chmod(0o444)
    try:
        write_verified(p, b"cleaned", lambda data: None, overwrite=True, mode=0o444)
    except FileAccessError as exc:
        assert "nothing written" in str(exc)
        assert p.read_bytes() == b"original"
    else:
        assert p.read_bytes() == b"cleaned"
    assert [f.name for f in tmp_path.iterdir()] == ["photo.jpg"]
    p.chmod(0o644)


def test_a_temp_file_that_stays_is_not_called_nothing_written(tmp_path, monkeypatch):
    """Regression: the copy was in place, but the message said "nothing written"."""
    real_unlink = os.unlink

    def locked(path, *args, **kwargs):
        if str(path).endswith(".tmp"):
            raise PermissionError(13, "Access is denied")
        real_unlink(path, *args, **kwargs)

    monkeypatch.setattr(os, "unlink", locked)
    p = tmp_path / "photo_clean.jpg"
    with pytest.raises(FileAccessError, match="written and verified, but its temporary copy"):
        write_verified(p, b"cleaned", lambda data: None)
    assert p.read_bytes() == b"cleaned"
