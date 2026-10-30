from pathlib import Path

import pytest

from app.shared.errors import AppError
from app.shared.storage import LocalDiskStorage


def test_save_read_and_delete(tmp_path: Path) -> None:
    storage = LocalDiskStorage(tmp_path)

    storage.save("projects/p1/doc.txt", b"hello")

    assert storage.exists("projects/p1/doc.txt")
    assert storage.read("projects/p1/doc.txt") == b"hello"
    storage.delete("projects/p1/doc.txt")
    assert not storage.exists("projects/p1/doc.txt")


def test_reading_a_missing_file_raises_not_found(tmp_path: Path) -> None:
    with pytest.raises(AppError) as error:
        LocalDiskStorage(tmp_path).read("missing.txt")
    assert error.value.code == "NOT_FOUND"


@pytest.mark.parametrize("key", ["../outside.txt", "/etc/passwd", "", "projects/../.."])
def test_keys_outside_the_root_are_rejected(tmp_path: Path, key: str) -> None:
    with pytest.raises(ValueError):
        LocalDiskStorage(tmp_path / "root").save(key, b"x")
