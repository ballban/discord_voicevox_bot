from __future__ import annotations

import os
import tempfile
from pathlib import Path

DEFAULT_FILE_MODE = 0o644


def write_atomically(
    path: str | os.PathLike[str],
    content: bytes | str,
    *,
    mode: int = DEFAULT_FILE_MODE,
) -> None:
    """Write bytes or UTF-8 text atomically with readable permissions."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary_path: str | None = None
    is_bytes = isinstance(content, (bytes, bytearray, memoryview))
    open_kwargs = (
        {"mode": "wb"}
        if is_bytes
        else {"mode": "w", "encoding": "utf-8", "newline": "\n"}
    )
    try:
        with tempfile.NamedTemporaryFile(
            dir=target.parent,
            prefix=f".{target.name}.",
            suffix=".tmp",
            delete=False,
            **open_kwargs,
        ) as temporary:
            temporary_path = temporary.name
            temporary.write(content)
            temporary.flush()
            os.fsync(temporary.fileno())
        os.chmod(temporary_path, mode)
        os.replace(temporary_path, target)
        temporary_path = None
    finally:
        if temporary_path is not None:
            try:
                os.unlink(temporary_path)
            except FileNotFoundError:
                pass
