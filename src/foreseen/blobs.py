"""Immutable UTF-8 payloads under an operator-controlled local directory."""
import os
import tempfile
from hashlib import sha256
from pathlib import Path

from .domain import MAX_BYTES, require


def location(root: Path, digest: str) -> Path:
    require(len(digest) == 64 and all(c in "0123456789abcdef" for c in digest), "unavailable")
    path = root / "blobs" / "sha256" / digest[:2] / digest
    require(path.resolve() == path and not path.is_symlink(), "unavailable")
    return path


def verify(path: Path, digest: str, size: int) -> bytes:
    require(0 <= size <= MAX_BYTES and path.is_file(), "unavailable")
    with path.open("rb") as f:
        data = f.read(size + 1)
    require(len(data) == size and sha256(data).hexdigest() == digest, "unavailable")
    return data


def install(root: Path, data: bytes) -> str:
    digest = sha256(data).hexdigest()
    path = location(root, digest)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        staged = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
        temp = Path(staged.name)
        try:
            with staged:
                staged.write(data)
                staged.flush()
                os.fsync(staged.fileno())
            verify(temp, digest, len(data))
            try:
                # Windows rename and POSIX link both fail if another writer won.
                if os.name == "nt":
                    temp.rename(path)
                else:
                    os.link(temp, path)
            except FileExistsError:
                pass
        finally:
            temp.unlink(missing_ok=True)
    verify(path, digest, len(data))
    return digest
