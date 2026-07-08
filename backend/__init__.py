from __future__ import annotations

from pathlib import Path
from pkgutil import extend_path

__path__ = extend_path(__path__, __name__)

src_backend = Path(__file__).resolve().parent.parent / "src" / "backend"
if src_backend.exists():
    __path__.append(str(src_backend))
