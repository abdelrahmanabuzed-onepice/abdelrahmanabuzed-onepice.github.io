"""Automated SEO, HTML semantics, asset, and JSON-LD mirroring verifier for GitHub Pages."""

from __future__ import annotations

import json
import pathlib
import re
import struct
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from typing import Any


ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE_URL = "https://abdelrahmanabuzed-onepice.github.io"

PAGES = (
    ("index.html", f"{BASE_URL}/"),
    ("work/index.html", f"{BASE_URL}/work/"),
    ("demos/stockroom/index.html", f"{BASE_URL}/demos/stockroom/"),
)

EXPECTED_ACTIVE_REPOS = {
    "PCMan": ("pcman", "167 xUnit"),
    "PCMan.Linux": ("pcman-linux", "52 xUnit"),
    "netsentinel-command": ("netsentinel-command", "84 Pytest"),
    "localai-bench-studio": ("localai-bench-studio", "48 Pytest"),
    "rproxy-sentinel": ("rproxy-sentinel", "52 Pytest"),
    "logpulse-forensics": ("logpulse-forensics", "69 Pytest"),
    "qa-playwright-api-starter": ("qa-playwright-api-starter", "36 Pytest"),
    "bughunter-ai": ("bughunter-ai", "133 Pytest"),
    "daily-automations": ("daily-automations", "226 Pytest"),
    "ai-roundtable-cf": ("ai-roundtable-cf", "80 Vitest + 13 Pytest"),
    "windows-forensics-toolkit": ("windows-forensics-toolkit", "43 Pytest"),
    "network-intel-suite": ("network-intel-suite", "43 Pytest"),
    "reverse-engineering-triage": ("reverse-engineering-triage", "45 Pytest"),
    "pdf-document-utilities": ("pdf-document-utilities", "42 Pytest"),
    "anime-tray-companion": ("anime-tray-companion", "16 Pytest"),
    "mcp-shield": ("mcp-shield", "41 Go tests"),
    "arabpos-bridge": ("arabpos-bridge", "38 Go tests"),
    "fatorasnap": ("fatorasnap", "44 Pytest"),
}

EXPECTED_ARCHIVED_REPOS = (
    "100-python-automation-arsenal",
    "everyday-dev-tools",
    "local-ai-prompt-toolkit",
    "network-protocol-auditor",
    "blue-team-defense-toolkit",
    "recon-osint-arsenal",
    "sysadmin-telemetry-toolkit",
    "developer-velocity-suite",
    "data-pipeline-automation",
    "web-scraping-lead-intel",
)

EXPECTED_SCREENSHOTS = (
    "assets/screenshots/pcman-dashboard.png",
    "assets/screenshots/netsentinel-hud.png",
    "assets/screenshots/localai-hud.png",
    "assets/screenshots/rproxy-hud.png",
    "assets/screenshots/logpulse-report.png",
    "assets/screenshots/bughunter-report.png",
    "assets/screenshots/qa-tracker.png",
    "assets/screenshots/daily-hub.png",
)

FORBIDDEN_PATTERNS = (
    r"PCMan[- ]v3",
    r"PCMan v3\.0",
    r"PE/ELF/APK",
    r"\belf-analysis\b",
    r"\bapk-analysis\b",
    r"YARA/LSASS",
    r"\bYARA\b",
    r"\b5 standalone\b",
    r"\$50\+",
    r"18 Indexed Repositories",
    r"عبد الرحمن محمد",
    r"عبد الرحمن أبوزيد",
)

GENERIC_ANCHOR_TEXTS = {"click here", "read more", "here", "link", "more", "learn more"}


def png_dimensions(path: pathlib.Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a valid PNG: {path}")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def norm_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


class PageAuditParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title_parts: list[str] = []
        self.in_title = False
        self.headings: list[tuple[int, str]] = []
        self.current_heading_level: int | None = None
        self.current_heading_parts: list[str] = []
        self.metas: list[dict[str, str]] = []
        self.links: list[dict[str, str]] = []
        self.imgs: list[dict[str, str]] = []
        self.anchors: list[tuple[str, str]] = []
        self.current_anchor_href: str | None = None
        self.current_anchor_parts: list[str] = []
        self.ids: set[str] = set()
        self.jsonld_blocks: list[str] = []
        self.in_jsonld = False
        self.jsonld_parts: list[str] = []
        self.visible_parts: list[str] = []
        self.ignore_depth = 0
        self.article_stack: list[tuple[str | None, list[str]]] = []
        self.articles_by_id: dict[str, str] = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        if attr_map.get("id"):
            self.ids.add(attr_map["id"])

        if tag in ("script", "style"):
            self.ignore_depth += 1

        if tag == "title":
            self.in_title = True
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.current_heading_level = int(tag[1])
            self.current_heading_parts = []
        elif tag == "meta":
            self.metas.append(attr_map)
        elif tag == "link":
            self.links.append(attr_map)
        elif tag == "img":
            self.imgs.append(attr_map)
        elif tag == "a":
            self.current_anchor_href = attr_map.get("href", "")
            self.current_anchor_parts = []
        elif tag == "article":
            self.article_stack.append((attr_map.get("id") or None, []))
        elif tag == "script" and attr_map.get("type", "").lower() == "application/ld+json":
            self.in_jsonld = True
            self.jsonld_parts = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self.in_title = False
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6") and self.current_heading_level is not None:
            self.headings.append((self.current_heading_level, norm_ws("".join(self.current_heading_parts))))
            self.current_heading_level = None
        elif tag == "a" and self.current_anchor_href is not None:
            self.anchors.append((self.current_anchor_href, norm_ws("".join(self.current_anchor_parts))))
            self.current_anchor_href = None
        elif tag == "article" and self.article_stack:
            art_id, parts = self.article_stack.pop()
            text = norm_ws(" ".join(parts))
            if art_id:
                self.articles_by_id[art_id] = text
        elif tag == "script" and self.in_jsonld:
            self.jsonld_blocks.append("".join(self.jsonld_parts))
            self.in_jsonld = False

        if tag in ("script", "style") and self.ignore_depth > 0:
            self.ignore_depth -= 1

    def handle_data(self, data: str) -> None:
        if self.in_title:
            self.title_parts.append(data)
        if self.current_heading_level is not None:
            self.current_heading_parts.append(data)
        if self.current_anchor_href is not None:
            self.current_anchor_parts.append(data)
        if self.in_jsonld:
            self.jsonld_parts.append(data)
        if self.ignore_depth == 0:
            self.visible_parts.append(data)
            for _, parts in self.article_stack:
                parts.append(data)


def resolve_local_url(page_rel: str, href: str) -> pathlib.Path | None:
    if href.startswith(("mailto:", "tel:", "javascript:", "data:")):
        return None
    if href.startswith(("http://", "https://")):
        if not href.startswith(BASE_URL):
            return None
        rel = href[len(BASE_URL):].lstrip("/")
    else:
        rel = href
    rel = rel.split("#", 1)[0].split("?", 1)[0]
    if not rel:
        return ROOT / "index.html"
    if href.startswith("/") or href.startswith(BASE_URL):
        candidate = ROOT / rel
    else:
        candidate = (ROOT / page_rel).parent / rel
    if candidate.is_dir():
        return candidate / "index.html"
    return candidate


def collect_jsonld_urls(obj: Any) -> list[str]:
    urls: list[str] = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            if key in ("url", "codeRepository", "license", "screenshot", "item") and isinstance(value, str):
                urls.append(value)
            elif key == "sameAs" and isinstance(value, list):
                urls.extend(v for v in value if isinstance(v, str))
            else:
                urls.extend(collect_jsonld_urls(value))
    elif isinstance(obj, list):
        for item in obj:
            urls.extend(collect_jsonld_urls(item))
    return urls


def check_required_files(errors: list[str]) -> None:
    license_path = ROOT / "LICENSE"
    if not license_path.exists():
        errors.append("Missing LICENSE file")
    else:
        lines = license_path.read_text(encoding="utf-8").splitlines()
        if len(lines) != 21 or "MIT License" not in lines[0]:
            errors.append(f"LICENSE expected 21-line MIT License, found {len(lines)} lines")

    for req in ("README.md", "CHANGELOG.md", "robots.txt", "sitemap.xml", "llms.txt", "og-cover.png"):
        if not (ROOT / req).exists():
            errors.append(f"Missing required root file: {req}")

    og_png = ROOT / "og-cover.png"
    if og_png.exists():
        w, h = png_dimensions(og_png)
        if (w, h) != (1200, 630):
            errors.append(f"og-cover.png dimensions {w}x{h} != 1200x630")

    for shot in EXPECTED_SCREENSHOTS:
        p = ROOT / shot
        if not p.exists() or p.stat().st_size < 1000:
            errors.append(f"Missing or empty flagship screenshot: {shot}")
        else:
            w, h = png_dimensions(p)
            if w < 600 or h < 400:
                errors.append(f"Screenshot {shot} dimensions unexpectedly small: {w}x{h}")


def check_forbidden_patterns(errors: list[str]) -> None:
    targets = [
        "index.html",
        "work/index.html",
        "demos/stockroom/index.html",
        "llms.txt",
        "sitemap.xml",
        "README.md",
        "og-cover.svg",
    ]
    for rel in targets:
        p = ROOT / rel
        if not p.exists():
            continue
        text = p.read_text(encoding="utf-8")
        for pat in FORBIDDEN_PATTERNS:
            if re.search(pat, text):
                errors.append(f"{rel}: matched forbidden stale pattern {pat!r}")


def check_html_pages(errors: list[str]) -> dict[str, PageAuditParser]:
    parsed: dict[str, PageAuditParser] = {}
    titles: dict[str, str] = {}
    descriptions: dict[str, str] = {}

    for rel, canonical_url in PAGES:
        html_path = ROOT / rel
        raw_html = html_path.read_text(encoding="utf-8")
        parser = PageAuditParser()
        parser.feed(raw_html)
        parsed[rel] = parser

        title = norm_ws("".join(parser.title_parts))
        if not title:
            errors.append(f"{rel}: empty <title>")
        elif title in titles.values():
            errors.append(f"{rel}: duplicate <title> {title!r}")
        titles[rel] = title

        desc = ""
        og_map: dict[str, str] = {}
        twitter_map: dict[str, str] = {}
        for m in parser.metas:
            name = m.get("name", "").lower()
            prop = m.get("property", "").lower()
            content = m.get("content", "")
            if name == "description":
                desc = norm_ws(content)
            elif name.startswith("twitter:"):
                twitter_map[name] = content
            elif prop.startswith("og:"):
                og_map[prop] = content

        if not desc:
            errors.append(f"{rel}: missing meta description")
        elif desc in descriptions.values():
            errors.append(f"{rel}: duplicate meta description")
        descriptions[rel] = desc

        canonicals = [l.get("href", "") for l in parser.links if "canonical" in l.get("rel", "").lower().split()]
        if canonicals != [canonical_url]:
            errors.append(f"{rel}: canonical links {canonicals!r} != [{canonical_url!r}]")

        for l in parser.links:
            if l.get("hreflang") and "#" in l.get("href", ""):
                errors.append(f"{rel}: invalid fragment hreflang target {l.get('href')!r}")

        expected_og = f"{BASE_URL}/og-cover.png"
        if og_map.get("og:image") != expected_og or twitter_map.get("twitter:image") != expected_og:
            errors.append(f"{rel}: social preview image must be {expected_og}")
        if og_map.get("og:image:type") != "image/png":
            errors.append(f"{rel}: og:image:type must be image/png")
        if og_map.get("og:image:width") != "1200" or og_map.get("og:image:height") != "630":
            errors.append(f"{rel}: og:image:width/height must be 1200x630")

        h1_count = sum(1 for lvl, _ in parser.headings if lvl == 1)
        if h1_count != 1:
            errors.append(f"{rel}: expected exactly 1 <h1>, found {h1_count}")

        prev_lvl = 0
        for lvl, htext in parser.headings:
            if prev_lvl == 0 and lvl != 1:
                errors.append(f"{rel}: first heading is <h{lvl}> ({htext!r}), expected <h1>")
            elif prev_lvl > 0 and lvl > prev_lvl + 1:
                errors.append(f"{rel}: skipped heading level <h{prev_lvl}> -> <h{lvl}> ({htext!r})")
            prev_lvl = lvl

        for img in parser.imgs:
            src = img.get("src", "")
            alt = norm_ws(img.get("alt", ""))
            if not alt:
                errors.append(f"{rel}: image {src!r} missing alt text")
            elif src and pathlib.Path(src).name.lower() == alt.lower():
                errors.append(f"{rel}: image {src!r} alt text duplicates filename")
            resolved = resolve_local_url(rel, src)
            if resolved is not None and not resolved.exists():
                errors.append(f"{rel}: broken local image src {src!r} -> {resolved}")

        for href, atext in parser.anchors:
            if atext.lower() in GENERIC_ANCHOR_TEXTS:
                errors.append(f"{rel}: non-descriptive anchor text {atext!r} -> {href!r}")
            if href.startswith("#"):
                frag = href[1:]
                if frag and frag not in parser.ids:
                    errors.append(f"{rel}: unresolved in-page fragment {href!r}")
            else:
                resolved = resolve_local_url(rel, href)
                if resolved is not None and not resolved.exists():
                    errors.append(f"{rel}: broken internal link {href!r} -> {resolved}")

        if not parser.jsonld_blocks:
            errors.append(f"{rel}: missing JSON-LD script block")
        else:
            for block in parser.jsonld_blocks:
                try:
                    data = json.loads(block)
                except json.JSONDecodeError as exc:
                    errors.append(f"{rel}: invalid JSON-LD: {exc}")
                    continue
                for u in collect_jsonld_urls(data):
                    if not u.startswith("https://"):
                        errors.append(f"{rel}: non-HTTPS/relative URL inside JSON-LD: {u!r}")

    return parsed


def check_jsonld_mirroring(parsed: dict[str, PageAuditParser], errors: list[str]) -> None:
    root_parser = parsed["index.html"]
    root_visible = norm_ws(" ".join(root_parser.visible_parts))
    graph = json.loads(root_parser.jsonld_blocks[0])["@graph"]

    by_type: dict[str, list[dict[str, Any]]] = {}
    for node in graph:
        t = node.get("@type")
        if isinstance(t, str):
            by_type.setdefault(t, []).append(node)

    for required_type in ("Person", "WebSite", "BreadcrumbList", "FAQPage", "ItemList"):
        if not by_type.get(required_type):
            errors.append(f"index.html JSON-LD missing {required_type}")

    person = by_type["Person"][0]
    for field in ("name", "alternateName", "jobTitle", "description"):
        val = person.get(field, "")
        if val not in root_visible:
            errors.append(f"index.html Person.{field} not mirrored in visible text: {val!r}")
    for topic in person.get("knowsAbout", []):
        if topic not in root_visible:
            errors.append(f"index.html Person.knowsAbout item missing visibly: {topic!r}")

    faq = by_type["FAQPage"][0]
    for qa in faq.get("mainEntity", []):
        q_text = qa.get("name", "")
        a_text = qa.get("acceptedAnswer", {}).get("text", "")
        if q_text not in root_visible:
            errors.append(f"index.html FAQ Question not visible: {q_text!r}")
        if a_text not in root_visible:
            errors.append(f"index.html FAQ Answer not visible: {a_text!r}")

    repolist = by_type["ItemList"][0]
    if repolist.get("numberOfItems") != 18 or len(repolist.get("itemListElement", [])) != 18:
        errors.append("index.html JSON-LD ItemList must contain exactly 18 active repositories")

    software_nodes = by_type.get("SoftwareSourceCode", [])
    if len(software_nodes) != 18:
        errors.append(f"index.html expected 18 SoftwareSourceCode nodes, found {len(software_nodes)}")

    seen_names: set[str] = set()
    for node in software_nodes:
        name = node.get("name", "")
        seen_names.add(name)
        card_id, count_marker = EXPECTED_ACTIVE_REPOS.get(name, ("", ""))
        if not card_id:
            errors.append(f"Unexpected SoftwareSourceCode entry: {name!r}")
            continue
        card_text = root_parser.articles_by_id.get(card_id, "")
        if not card_text:
            errors.append(f"index.html missing <article id='{card_id}'> for {name}")
            continue
        if count_marker not in card_text:
            errors.append(f"index.html card #{card_id} missing verified count {count_marker!r}")
        for field in ("name", "description", "programmingLanguage", "operatingSystem"):
            val = node.get(field, "")
            if val not in card_text:
                errors.append(f"index.html card #{card_id} missing mirrored {field}: {val!r}")
        if node.get("version") and node["version"] not in card_text:
            errors.append(f"index.html card #{card_id} missing mirrored version: {node['version']!r}")
        for kw in [k.strip() for k in node.get("keywords", "").split(",") if k.strip()]:
            if kw not in card_text:
                errors.append(f"index.html card #{card_id} missing keyword tag {kw!r}")
        if node.get("screenshot"):
            shot_rel = node["screenshot"].replace(BASE_URL + "/", "")
            if not (ROOT / shot_rel).exists():
                errors.append(f"index.html SoftwareSourceCode screenshot missing on disk: {shot_rel}")

        if name == "PCMan":
            if node.get("operatingSystem") != "Windows" or re.search(r"avalonia|linux", card_text, re.I):
                errors.append("PCMan card or JSON-LD leaks Linux/Avalonia metadata")
        elif name == "PCMan.Linux":
            if node.get("operatingSystem") != "Linux" or re.search(r"wpf-ui|windows", card_text, re.I):
                errors.append("PCMan.Linux card or JSON-LD leaks Windows/WPF-UI metadata")
        elif name == "reverse-engineering-triage":
            if re.search(r"\b(elf|apk)\b", card_text, re.I):
                errors.append("reverse-engineering-triage leaks ELF/APK claim")

    for expected_name in EXPECTED_ACTIVE_REPOS:
        if expected_name not in seen_names:
            errors.append(f"index.html JSON-LD missing SoftwareSourceCode for {expected_name}")

    for archived in EXPECTED_ARCHIVED_REPOS:
        if archived not in root_parser.articles_by_id:
            errors.append(f"index.html missing archived repo section id=#{archived}")

    # Verify /work/ and /demos/stockroom/ JSON-LD mirrors visible text.
    for sub_rel in ("work/index.html", "demos/stockroom/index.html"):
        sub_parser = parsed[sub_rel]
        sub_visible = norm_ws(" ".join(sub_parser.visible_parts))
        sub_graph = json.loads(sub_parser.jsonld_blocks[0])["@graph"]
        primary = sub_graph[0]
        if primary.get("author", {}).get("name") not in sub_visible:
            errors.append(f"{sub_rel}: JSON-LD author.name not visible on page")
        for fld in ("name", "description"):
            if primary.get(fld, "") not in sub_visible:
                errors.append(f"{sub_rel}: JSON-LD {fld} not visible on page")


def check_sitemap_and_llms(errors: list[str]) -> None:
    tree = ET.parse(ROOT / "sitemap.xml")
    root_el = tree.getroot()
    ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    locs = [el.text.strip() for el in root_el.findall("sm:url/sm:loc", ns) if el.text]
    for expected in (
        f"{BASE_URL}/",
        f"{BASE_URL}/work/",
        f"{BASE_URL}/demos/stockroom/",
        f"{BASE_URL}/llms.txt",
    ):
        if expected not in locs:
            errors.append(f"sitemap.xml missing <loc>{expected}</loc>")
    for loc in locs:
        resolved = resolve_local_url("index.html", loc)
        if resolved is None or not resolved.exists():
            errors.append(f"sitemap.xml <loc> does not exist locally: {loc}")

    llms_text = (ROOT / "llms.txt").read_text(encoding="utf-8")
    for required in (
        f"{BASE_URL}/work/",
        f"{BASE_URL}/demos/stockroom/",
        "FastAPI + SQLite WAL & Playwright QA ($35+)",
        "10 standalone Python 3.9+ CLI scripts",
        *EXPECTED_ACTIVE_REPOS.keys(),
        *EXPECTED_ARCHIVED_REPOS,
    ):
        if required not in llms_text:
            errors.append(f"llms.txt missing expected reference: {required!r}")


def main() -> int:
    errors: list[str] = []
    check_required_files(errors)
    check_forbidden_patterns(errors)
    parsed = check_html_pages(errors)
    check_jsonld_mirroring(parsed, errors)
    check_sitemap_and_llms(errors)

    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1

    print(
        "PASS: abdelrahmanabuzed-onepice.github.io verified "
        "(3 pages monotonic headings & unique meta, 18 active + 10 archived mirrored in JSON-LD, "
        "8 flagship PNGs + 1200x630 og-cover.png, valid sitemap.xml & llms.txt)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
