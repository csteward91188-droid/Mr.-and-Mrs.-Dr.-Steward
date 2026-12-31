#!/usr/bin/env python3
"""
TITLE: Steward Wedding Gallery Builder
AUTHOR: Christopher Steward P.h D.
VERSION: 1.5.0 | 2026-12-31 13:38 CST
DESCRIPTION: Build a responsive gallery from JPG, JPEG, PNG and WebP photos.
             Convert new photos to optimized WebP and optionally replace originals.
"""
import argparse
from html import escape
from pathlib import Path
import re
import shutil
from urllib.parse import quote

from PIL import Image, ImageOps

ROOT = Path(__file__).resolve().parent
GALLERY = ROOT / "images" / "gallery"
HERO = ROOT / "images" / "hero"
SITE = ROOT / "_site"
START, END = "<!-- GALLERY_START -->", "<!-- GALLERY_END -->"
SOURCE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
MAX_SIDE = 1600
WEBP_QUALITY = 85

# Preserve the original photo order and descriptions.
ORIGINAL = {
    "IMG_8832.webp": "Elizabeth embracing Christopher with her engagement ring visible",
    "IMG_8834.webp": "Christopher kissing Elizabeth’s hand",
    "IMG_8838.webp": "Christopher and Elizabeth sitting together beneath grapevines",
    "IMG_8842.webp": "Christopher and Elizabeth walking hand in hand beneath a stone pergola",
    "IMG_8844.webp": "Christopher and Elizabeth sharing a kiss on a garden path",
    "IMG_5175.webp": "Close-up of their hands and Elizabeth’s engagement ring",
}


def gallery_files():
    """Find supported photos without following symbolic links."""
    if not GALLERY.is_dir():
        return []
    return sorted(
        (p for p in GALLERY.iterdir() if p.is_file() and not p.is_symlink()
         and p.suffix.lower() in SOURCE_EXTENSIONS | {".webp"}),
        key=lambda p: (p.name.casefold(), p.name),
    )


def available_name(source, reserved):
    """Choose a unique WebP filename without overwriting existing photos."""
    candidate = source.stem + ".webp"
    if candidate.casefold() in reserved:
        stem = source.stem + "-" + source.suffix[1:].lower()
        candidate = stem + ".webp"
        n = 2
        while candidate.casefold() in reserved:
            candidate = f"{stem}-{n}.webp"
            n += 1
    reserved.add(candidate.casefold())
    return candidate


def validate_webp(path):
    """Decode a WebP to verify that the completed file is readable."""
    with Image.open(path) as image:
        if image.format != "WEBP":
            raise ValueError(f"{path.name}: expected WebP")
        image.load()
        return image.size


def convert_photo(source, destination):
    """Correct orientation, resize and convert without copying EXIF/GPS."""
    with Image.open(source) as image:
        if image.format not in {"JPEG", "PNG"}:
            raise ValueError(f"{source.name}: expected a JPEG or PNG image")
        if getattr(image, "n_frames", 1) != 1:
            raise ValueError(f"{source.name}: animated images are not supported")
        photo = ImageOps.exif_transpose(image)
        photo.thumbnail((MAX_SIDE, MAX_SIDE), Image.Resampling.LANCZOS)
        alpha = "A" in photo.getbands() or "transparency" in photo.info
        photo = photo.convert("RGBA" if alpha else "RGB")
        # Keep color profile only. Do not include EXIF or XMP metadata.
        options = {"quality": WEBP_QUALITY, "method": 6}
        if photo.info.get("icc_profile"):
            options["icc_profile"] = photo.info["icc_profile"]
        photo.save(destination, format="WEBP", **options)
    validate_webp(destination)
    print(f"Converted {source.name} -> {destination.name} "
          f"({source.stat().st_size:,} -> {destination.stat().st_size:,} bytes)")


def photo_card(path):
    """Create an accessible gallery button with encoded paths."""
    width, height = validate_webp(path)
    fallback = re.sub(r"[_-]+", " ", path.stem)
    alt = escape(ORIGINAL.get(path.name, "Wedding photo: " + fallback), quote=True)
    url = "images/gallery/" + quote(path.name, safe="")
    return (f'    <button class="photo-card" type="button" aria-label="Enlarge photo: {alt}">'
            f'<img src="{url}" alt="{alt}" width="{width}" height="{height}" '
            'loading="lazy" decoding="async"></button>')


def build(replace_originals=False):
    """Build and validate all images before replacing any source files."""
    template = (ROOT / "index.html").read_text(encoding="utf-8")
    if template.count(START) != 1 or template.count(END) != 1:
        raise ValueError("Gallery markers are missing or duplicated")
    before, rest = template.split(START, 1)
    _, after = rest.split(END, 1)
    if not HERO.is_dir():
        raise FileNotFoundError("Missing images/hero folder")

    if SITE.exists():
        shutil.rmtree(SITE)
    output_gallery = SITE / "images" / "gallery"
    output_gallery.mkdir(parents=True)
    shutil.copytree(HERO, SITE / "images" / "hero")

    photos = gallery_files()
    existing = [p for p in photos if p.suffix.lower() == ".webp"]
    reserved = {p.name.casefold() for p in GALLERY.iterdir()} if GALLERY.is_dir() else set()
    if len({p.name.casefold() for p in existing}) != len(existing):
        raise ValueError("Two existing WebP files have the same name ignoring case")

    for source in existing:
        validate_webp(source)
        shutil.copy2(source, output_gallery / source.name)

    conversions = []
    for source in photos:
        if source.suffix.lower() in SOURCE_EXTENSIONS:
            destination = output_gallery / available_name(source, reserved)
            convert_photo(source, destination)
            conversions.append((source, destination))

    order = {name: i for i, name in enumerate(ORIGINAL)}
    staged = sorted(output_gallery.iterdir(),
                    key=lambda p: (order.get(p.name, len(order)), p.name.casefold(), p.name))
    cards = [photo_card(photo) for photo in staged]
    body = "\n".join(cards) or '    <p class="muted">More photos coming soon.</p>'
    output = before + START + "\n" + body + "\n    " + END + after
    (SITE / "index.html").write_text(output, encoding="utf-8")

    # Only replace source photos after the whole site has built successfully.
    if replace_originals:
        for source, converted in conversions:
            target = GALLERY / converted.name
            # Exclusive creation prevents accidental overwrites.
            with converted.open("rb") as src, target.open("xb") as dst:
                shutil.copyfileobj(src, dst)
            if target.read_bytes() != converted.read_bytes():
                raise OSError(f"Copy verification failed: {target.name}")
            validate_webp(target)
        for source, converted in conversions:
            source.unlink()
            print(f"Removed original after verification: {source.name}")

    print(f"Built wedding website with {len(cards)} gallery photos in {SITE.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replace-originals", action="store_true",
                        help="Keep converted WebP files and remove original JPG/JPEG/PNG files after validation")
    args = parser.parse_args()
    build(args.replace_originals)
