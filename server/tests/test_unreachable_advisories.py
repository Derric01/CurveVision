"""Advisories the security workflow is told to ignore, held to the reason it was told so.

`.github/workflows/security.yml` exempts one: CVE-2026-137940, an integer overflow in
Pillow's `ImageMath`, with no fixed release. The exemption is only honest while nothing
reaches that module, so this is where it stops being true.
"""

from __future__ import annotations

import re
from pathlib import Path

import PIL

ROOT = Path(__file__).resolve().parents[2]
MODULE = re.compile(r"ImageMath|_imagingmath")


def test_nothing_of_ours_uses_image_math() -> None:
    sources = [
        *(ROOT / "server" / "curvevision").rglob("*.py"),
        *(ROOT / "sdk" / "python").rglob("*.py"),
    ]
    assert len(sources) > 100, "looked in the wrong place"
    assert [str(path) for path in sources if MODULE.search(path.read_text("utf-8"))] == []


def test_pillow_does_not_reach_it_on_our_behalf() -> None:
    """Decoding an upload stays clear of it too, whatever Pillow version is installed."""
    package = Path(PIL.__file__).parent
    users = {path.name for path in package.glob("*.py") if MODULE.search(path.read_text("utf-8"))}
    assert users == {"ImageMath.py"}
