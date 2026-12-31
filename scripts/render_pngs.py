#!/usr/bin/env python3
"""Converts MarginStack SVG covers, brand avatar, and social cards into high-res PNG files."""

from __future__ import annotations
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def find_converter():
    for bin_name in ("rsvg-convert", "resvg", "inkscape", "magick", "convert", "chromium", "google-chrome-stable", "google-chrome", "brave", "firefox", "ffmpeg"):
        path = shutil.which(bin_name)
        if path:
            print(f"Detected converter: {bin_name} ({path})")
            return bin_name, path
    return None, None


def render_svg_to_png(bin_name: str, bin_path: str, svg_path: Path, png_path: Path, width: int, height: int) -> None:
    png_path.parent.mkdir(parents=True, exist_ok=True)
    if bin_name == "rsvg-convert":
        cmd = [bin_path, "-w", str(width), "-h", str(height), str(svg_path), "-o", str(png_path)]
    elif bin_name == "resvg":
        cmd = [bin_path, "-w", str(width), "-h", str(height), str(svg_path), str(png_path)]
    elif bin_name == "inkscape":
        cmd = [bin_path, str(svg_path), "-w", str(width), "-h", str(height), "-o", str(png_path)]
    elif bin_name in ("magick", "convert"):
        cmd = [bin_path, "-background", "none", "-resize", f"{width}x{height}!", str(svg_path), str(png_path)]
    elif bin_name in ("chromium", "google-chrome-stable", "google-chrome", "brave"):
        cmd = [
            bin_path,
            "--headless",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--window-size={width},{height}",
            f"--screenshot={png_path}",
            f"file://{svg_path}",
        ]
    elif bin_name == "firefox":
        cmd = [bin_path, "--headless", f"--window-size={width},{height}", f"--screenshot={png_path}", f"file://{svg_path}"]
    elif bin_name == "ffmpeg":
        cmd = [bin_path, "-y", "-width", str(width), "-height", str(height), "-i", str(svg_path), str(png_path)]
    else:
        raise RuntimeError(f"Unsupported converter {bin_name}")

    subprocess.run(cmd, check=True)


def main() -> None:
    # Check all available tools first
    available = [
        b for b in ("rsvg-convert", "resvg", "inkscape", "magick", "convert", "chromium", "google-chrome-stable", "google-chrome", "brave", "firefox", "ffmpeg")
        if shutil.which(b)
    ]
    print("Available renderers:", available)
    if not available:
        raise SystemExit("NO_SYSTEM_RENDERER")

    bin_name = available[0]
    bin_path = shutil.which(bin_name)
    assert bin_path is not None

    mkt = ROOT / "products" / "creator-margin-os-2027" / "marketing"
    jobs = [
        (mkt / "product_cover_1280x720.svg", mkt / "product_cover_1280x720.png", 1280, 720),
        (mkt / "product_thumbnail_600x600.svg", mkt / "product_thumbnail_600x600.png", 600, 600),
        (ROOT / "dist" / "favicon.svg", mkt / "brand_avatar_512x512.png", 512, 512),
    ]

    svg_cards_dir = ROOT / "marketing_assets" / "infographic_cards_svg"
    png_cards_dir = ROOT / "marketing_assets" / "infographic_cards_png"
    for svg_card in sorted(svg_cards_dir.glob("*.svg")):
        jobs.append((svg_card, png_cards_dir / f"{svg_card.stem}.png", 1080, 1350))

    for src, dst, w, h in jobs:
        render_svg_to_png(bin_name, bin_path, src, dst, w, h)
        assert dst.exists() and dst.stat().st_size > 500, f"Failed to create {dst}"

    print(f"Successfully rendered {len(jobs)} PNG images using {bin_name}!")


if __name__ == "__main__":
    main()
