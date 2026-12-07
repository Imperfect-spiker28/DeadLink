"""HTML and Markdown link extraction and verification."""

from __future__ import annotations

import re
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from typing import List, Optional

_MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)")


@dataclass
class BrokenLink:
    file: str
    line: int
    target: str
    reason: str


@dataclass
class LinkReport:
    files_scanned: int
    links_checked: int
    broken: List[BrokenLink] = field(default_factory=list)


class _HtmlLinkParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: List[tuple[int, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        line = self.getpos()[0]
        if tag.lower() == "a" and attr_map.get("href"):
            self.links.append((line, attr_map["href"]))
        elif tag.lower() in ("img", "script") and attr_map.get("src"):
            self.links.append((line, attr_map["src"]))


def _extract_markdown_links(text: str) -> List[tuple[int, str]]:
    links: List[tuple[int, str]] = []
    in_fence = False
    for idx, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for m in _MD_LINK_RE.finditer(line):
            links.append((idx, m.group(1).strip()))
    return links


def _probe_http(url: str, timeout_s: float = 5.0) -> Optional[str]:
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method, headers={"User-Agent": "DeadLink/0.1"})
        try:
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:
                if resp.getcode() < 400:
                    return None
                return f"HTTP {resp.getcode()}"
        except urllib.error.HTTPError as exc:
            if exc.code == 405 and method == "HEAD":
                continue
            return f"HTTP {exc.code}"
        except Exception as exc:
            return str(exc)
    return "Request failed"


def check_links(target: str | Path, check_external: bool = False) -> LinkReport:
    root = Path(target).resolve()
    if not root.exists():
        raise FileNotFoundError(f"Path not found: {root}")

    files = [root] if root.is_file() else sorted(root.rglob("*"))
    broken: List[BrokenLink] = []
    external_queue: List[tuple[str, int, str]] = []
    scanned = 0
    total_links = 0

    for f in files:
        if not f.is_file() or f.suffix.lower() not in (".md", ".html", ".htm"):
            continue
        if "node_modules" in f.parts or ".git" in f.parts:
            continue
        scanned += 1
        text = f.read_text(encoding="utf-8", errors="replace")
        if f.suffix.lower() == ".md":
            extracted = _extract_markdown_links(text)
        else:
            parser = _HtmlLinkParser()
            parser.feed(text)
            extracted = parser.links

        for line_no, href in extracted:
            if href.startswith(("mailto:", "tel:", "javascript:", "#", "data:")):
                continue
            total_links += 1
            if href.startswith(("http://", "https://")):
                if check_external:
                    external_queue.append((str(f), line_no, href))
                continue

            rel_path = href.split("#", 1)[0].split("?", 1)[0]
            if not rel_path:
                continue
            resolved = (f.parent / rel_path).resolve()
            if not resolved.exists():
                broken.append(BrokenLink(str(f), line_no, href, "Target file does not exist."))

    if external_queue:
        with ThreadPoolExecutor(max_workers=min(8, len(external_queue))) as pool:
            results = list(pool.map(lambda item: (item, _probe_http(item[2])), external_queue))
        for (file_str, line_no, href), err in results:
            if err:
                broken.append(BrokenLink(file_str, line_no, href, err))

    return LinkReport(files_scanned=scanned, links_checked=total_links, broken=broken)
