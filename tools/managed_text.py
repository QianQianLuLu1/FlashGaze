"""Write only named, generated blocks in hand-maintained documents."""

from __future__ import annotations

from pathlib import Path


def replace_block(text: str, name: str, body: str, *, prefix: str = "<!-- ") -> str:
    suffix = " -->" if prefix.endswith("<!-- ") else ""
    start, end = (f"{prefix}{side} {name}{suffix}" for side in ("BEGIN", "END"))
    if text.count(start) != 1 or text.count(end) != 1:
        raise ValueError(f"missing or duplicate markers for {name}")
    before, after = text.split(start)
    if end not in after:
        raise ValueError(f"out of order markers for {name}")
    return f"{before}{start}\n{body.rstrip()}\n{end}{after.split(end)[1]}"


def sync_text(path: Path, expected: str, *, write: bool) -> bool:
    """Return whether the file differed. Check mode never writes."""
    if path.exists() and path.read_text(encoding="utf-8") == expected:
        return False
    if write:
        newline = "\r\n" if path.exists() and b"\r\n" in path.read_bytes() else "\n"
        path.write_text(expected, encoding="utf-8", newline=newline)
    return True
