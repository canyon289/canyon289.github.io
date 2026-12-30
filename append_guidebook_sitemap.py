#!/usr/bin/env python3
"""
Append GenAiGuidebook URLs to the Pelican-generated sitemap.xml.

Reads the GenAI Guidebook TOC (legacy _toc.yml or MyST myst.yml),
converts every file: entry to its ravinkumar.com/GenAiGuidebook/... URL,
and appends them to ../docs/sitemap.xml (relative to dev/).

Run as part of the publish flow:
    uv run pelican -s publishconf.py && uv run python append_guidebook_sitemap.py
"""
from pathlib import Path
import xml.etree.ElementTree as ET
import yaml  # PyYAML, installed transitively via pelican

GUIDEBOOK_DIR = Path.home() / "repos/GenAiGuidebook/genaiguidebook"
TOC_CANDIDATES = [GUIDEBOOK_DIR / "_toc.yml", GUIDEBOOK_DIR / "myst.yml"]
SITEMAP_PATH = Path("docs/sitemap.xml")
BASE_URL = "https://ravinkumar.com/GenAiGuidebook"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"


def toc_file_to_url(file_str: str) -> str:
    """Convert a _toc.yml file: value to its published HTML URL."""
    p = Path(file_str)
    # Drop .ipynb / .md suffix and replace with .html
    if p.suffix in (".ipynb", ".md"):
        p = p.with_suffix(".html")
    else:
        p = Path(str(p) + ".html")
    return f"{BASE_URL}/{p.as_posix()}"


def extract_urls_from_toc(toc: dict) -> list[str]:
    """Walk either a jb-book TOC or MyST toc and collect all file: entries."""
    urls = []

    def add(file_str: str) -> None:
        url = toc_file_to_url(file_str)
        if url not in urls:
            urls.append(url)

    def walk(node) -> None:
        if isinstance(node, dict):
            if "file" in node:
                add(node["file"])
            for key in ("parts", "chapters", "sections", "children", "toc"):
                if key in node:
                    walk(node[key])
        elif isinstance(node, list):
            for item in node:
                walk(item)

    # legacy jupyter-book root page
    if "root" in toc:
        add(toc["root"])

    # MyST stores its TOC under project.toc; legacy uses top-level parts
    project = toc.get("project")
    if isinstance(project, dict) and "toc" in project:
        walk(project["toc"])
    else:
        walk(toc)

    return urls


def main():
    toc_path = next((p for p in TOC_CANDIDATES if p.exists()), None)
    if toc_path is None:
        raise FileNotFoundError(
            "TOC not found. Looked for: "
            + ", ".join(str(p) for p in TOC_CANDIDATES)
        )
    if not SITEMAP_PATH.exists():
        raise FileNotFoundError(
            f"sitemap.xml not found at {SITEMAP_PATH}. "
            "Run 'uv run pelican -s publishconf.py' first."
        )

    toc = yaml.safe_load(toc_path.read_text())
    new_urls = extract_urls_from_toc(toc)

    ET.register_namespace("", NS)
    tree = ET.parse(SITEMAP_PATH)
    root = tree.getroot()

    existing = {
        el.text
        for url in root.findall(f"{{{NS}}}url")
        if (el := url.find(f"{{{NS}}}loc")) is not None
    }

    added = 0
    for url in new_urls:
        if url in existing:
            continue
        url_el = ET.SubElement(root, f"{{{NS}}}url")
        ET.SubElement(url_el, f"{{{NS}}}loc").text = url
        ET.SubElement(url_el, f"{{{NS}}}changefreq").text = "monthly"
        ET.SubElement(url_el, f"{{{NS}}}priority").text = "0.7"
        added += 1

    ET.indent(tree, space="  ")
    tree.write(SITEMAP_PATH, xml_declaration=True, encoding="utf-8")
    print(f"✅ Appended {added} GenAiGuidebook URLs to {SITEMAP_PATH}")
    print(f"   ({len(new_urls) - added} already present)")


if __name__ == "__main__":
    main()
