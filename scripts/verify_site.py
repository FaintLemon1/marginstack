#!/usr/bin/env python3
"""Automated QA, Internal Link Checker, JSON-LD Validator & Asset Audit."""

from __future__ import annotations
import json
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


def main() -> None:
    assert DIST.exists(), "dist/ directory does not exist"
    html_files = sorted(DIST.rglob("*.html"))
    assert len(html_files) >= 200, f"Expected >=200 HTML pages, found {len(html_files)}"

    href_re = re.compile(r'href=["\'](/[^"\'#?]*)')
    ld_re = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.DOTALL)

    broken_links: list[tuple[str, str]] = []
    json_ld_count = 0

    for hf in html_files:
        text = hf.read_text(encoding="utf-8")
        assert "<title>" in text and "</title>" in text, f"Missing <title> in {hf}"
        assert 'name="description"' in text, f"Missing meta description in {hf}"
        assert 'rel="canonical"' in text, f"Missing canonical in {hf}"

        for raw_json in ld_re.findall(text):
            parsed = json.loads(raw_json)
            assert "@context" in parsed and "@type" in parsed, f"Invalid JSON-LD in {hf}"
            json_ld_count += 1

        for path in href_re.findall(text):
            if path == "/":
                target = DIST / "index.html"
            elif path.endswith("/"):
                target = DIST / path.lstrip("/") / "index.html"
            else:
                target = DIST / path.lstrip("/")
            if not target.exists():
                broken_links.append((str(hf.relative_to(DIST)), path))

    assert not broken_links, f"Broken internal links detected: {broken_links[:10]}"

    # Validate sitemap.xml
    sitemap_tree = ET.fromstring((DIST / "sitemap.xml").read_text(encoding="utf-8"))
    sitemap_urls = list(sitemap_tree)
    assert len(sitemap_urls) == len(html_files), (
        f"Sitemap URL count ({len(sitemap_urls)}) != HTML count ({len(html_files)})"
    )

    # Validate SVGs
    ET.fromstring((DIST / "favicon.svg").read_text(encoding="utf-8"))
    svg_cards = list((ROOT / "marketing_assets" / "infographic_cards_svg").glob("*.svg"))
    assert len(svg_cards) == 12, f"Expected 12 SVG cards, found {len(svg_cards)}"
    for svg in svg_cards:
        ET.fromstring(svg.read_text(encoding="utf-8"))

    # Validate Gumroad ZIP
    zip_path = ROOT / "products" / "Creator_Margin_OS_2027_Gumroad_Bundle.zip"
    assert zip_path.exists(), "Missing Gumroad ZIP bundle"
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
        assert len(names) == 4, f"Expected 4 files in Gumroad ZIP, found {names}"
        assert zf.testzip() is None, "Corrupted ZIP archive"

    print(
        f"VERIFICATION PASSED: {len(html_files)} SEO pages, "
        f"{json_ld_count} JSON-LD schemas, 0 broken internal links, "
        f"valid sitemap.xml, 12 valid SVG infographics, and 4-file Gumroad ZIP ready!"
    )


if __name__ == "__main__":
    main()
