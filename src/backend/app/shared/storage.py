"""File storage behind an interface, so that local disk can be replaced later (architecture.md, 3).

Storage keys are internal paths such as "projects/<id>/<uuid>.pdf". They are never shown to users.
"""

from functools import lru_cache
from pathlib import Path
from typing import Protocol

from app.shared.config import get_settings
from app.shared.errors import AppError


class Storage(Protocol):
    def save(self, key: str, content: bytes) -> None: ...

    def read(self, key: str) -> bytes: ...

    def delete(self, key: str) -> None: ...

    def exists(self, key: str) -> bool: ...


class LocalDiskStorage:
    """Stores files under one root directory (`STORAGE_DIR`)."""

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()

    def _path(self, key: str) -> Path:
        path = (self.root / key).resolve()
        if not key or not path.is_relative_to(self.root) or path == self.root:
            raise ValueError(f"Invalid storage key: {key!r}")
        return path

    def save(self, key: str, content: bytes) -> None:
        path = self._path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)

    def read(self, key: str) -> bytes:
        path = self._path(key)
        if not path.is_file():
            raise AppError("NOT_FOUND")
        return path.read_bytes()

    def delete(self, key: str) -> None:
        self._path(key).unlink(missing_ok=True)

    def exists(self, key: str) -> bool:
        return self._path(key).is_file()


@lru_cache
def get_storage() -> Storage:
    return LocalDiskStorage(Path(get_settings().storage_dir))
