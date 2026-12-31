#!/usr/bin/env python3
"""
TITLE: Steward Wedding Gallery Builder
AUTHOR: Christopher Steward P.h D.
VERSION: 1.3.0 | 2026-12-31 13:20 CST
DESCRIPTION: Generate the wedding gallery from WebP files and stage a static
             website for GitHub Pages without changing the source HTML.
"""
from pathlib import Path
from html import escape
from urllib.parse import quote
import re
import shutil

ROOT = Path(__file__).resolve().parent
GALLERY = ROOT / "images" / "gallery"
HERO = ROOT / "images" / "hero"
SITE = ROOT / "_site"
START, END = "<!-- GALLERY_START -->", "<!-- GALLERY_END -->"

# Preserve the descriptions and order of the original engagement photos.
ORIGINAL = {
    "IMG_8832.webp": "Elizabeth embracing Christopher with her engagement ring visible",
    "IMG_8834.webp": "Christopher kissing Elizabeth’s hand",
    "IMG_8838.webp": "Christopher and Elizabeth sitting together beneath grapevines",
    "IMG_8842.webp": "Christopher and Elizabeth walking hand in hand beneath a stone pergola",
    "IMG_8844.webp": "Christopher and Elizabeth sharing a kiss on a garden path",
    "IMG_5175.webp": "Close-up of their hands and Elizabeth’s engagement ring",
}


def webp_size(path):
    """Read standard WebP dimensions without installing external packages."""
    with path.open("rb") as f:
        if f.read(4) != b"RIFF":
            raise ValueError("not a RIFF image")
        f.read(4)
        if f.read(4) != b"WEBP":
            raise ValueError("not a WebP image")
        while True:
            header = f.read(8)
            if len(header) != 8:
                raise ValueError("no WebP dimensions found")
            kind, length = header[:4], int.from_bytes(header[4:], "little")
            if kind in (b"VP8X", b"VP8 ", b"VP8L"):
                data = f.read(min(length, 10))
                if kind == b"VP8X" and len(data) >= 10:
                    return (1 + int.from_bytes(data[4:7], "little"),
                            1 + int.from_bytes(data[7:10], "little"))
                if kind == b"VP8 " and len(data) >= 10 and data[3:6] == b"\x9d\x01\x2a":
                    return (int.from_bytes(data[6:8], "little") & 0x3fff,
                            int.from_bytes(data[8:10], "little") & 0x3fff)
                if kind == b"VP8L" and len(data) >= 5 and data[0] == 0x2f:
                    bits = int.from_bytes(data[1:5], "little")
                    return ((bits & 0x3fff) + 1, ((bits >> 14) & 0x3fff) + 1)
                raise ValueError("invalid WebP header")
            f.seek(length + (length % 2), 1)


def gallery_files():
    """Keep original photos first, followed by new files alphabetically."""
    order = {name: i for i, name in enumerate(ORIGINAL)}
    if not GALLERY.is_dir():
        return []
    return sorted(
        (p for p in GALLERY.iterdir()
         if p.is_file() and not p.is_symlink() and p.suffix.lower() == ".webp"),
        key=lambda p: (order.get(p.name, len(order)), p.name.casefold(), p.name),
    )


def photo_card(path):
    """Create an accessible gallery button with safe, encoded file paths."""
    width, height = webp_size(path)
    if min(width, height) < 1:
        raise ValueError("invalid dimensions")
    fallback = re.sub(r"[_-]+", " ", path.stem)
    alt = escape(ORIGINAL.get(path.name, "Wedding photo: " + fallback), quote=True)
    url = "images/gallery/" + quote(path.name, safe="")
    return (f'    <button class="photo-card" type="button" aria-label="Enlarge photo: {alt}">'
            f'<img src="{url}" alt="{alt}" width="{width}" height="{height}" '
            'loading="lazy" decoding="async"></button>')


def build():
    """Stage the HTML and only the public-facing image folders."""
    template = (ROOT / "index.html").read_text(encoding="utf-8")
    if template.count(START) != 1 or template.count(END) != 1:
        raise ValueError("Gallery markers are missing or duplicated")
    before, rest = template.split(START, 1)
    _, after = rest.split(END, 1)
    if SITE.exists():
        shutil.rmtree(SITE)
    (SITE / "images" / "gallery").mkdir(parents=True)
    if not HERO.is_dir():
        raise FileNotFoundError("Missing images/hero folder")
    shutil.copytree(HERO, SITE / "images" / "hero")
    cards = []
    for photo in gallery_files():
        try:
            card = photo_card(photo)
        except (ValueError, OSError) as exc:
            print(f"Skipping {photo.name!r}: {exc}")
            continue
        shutil.copy2(photo, SITE / "images" / "gallery" / photo.name)
        cards.append(card)
    body = "\n".join(cards) or '    <p class="muted">More photos coming soon.</p>'
    output = before + START + "\n" + body + "\n    " + END + after
    (SITE / "index.html").write_text(output, encoding="utf-8")
    print(f"Built wedding website with {len(cards)} gallery photos in {SITE.name}")


if __name__ == "__main__":
    build()
