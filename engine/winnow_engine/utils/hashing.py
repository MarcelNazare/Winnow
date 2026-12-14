from __future__ import annotations

import hashlib
from pathlib import Path


def short_file_hash(path: Path | str, chunk_size: int = 1024 * 1024) -> str:
    """Fast partial hash of file size + first/last chunk for stable IDs."""
    p = Path(path)
    h = hashlib.sha256()
    size = p.stat().st_size
    h.update(str(size).encode())
    with p.open("rb") as f:
        h.update(f.read(chunk_size))
        if size > chunk_size:
            f.seek(max(0, size - chunk_size))
            h.update(f.read(chunk_size))
    return h.hexdigest()[:16]
