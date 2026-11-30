#!/usr/bin/env python3
"""Verify affiliate disclosures and click event tags in the built Hugo site."""

from __future__ import annotations

import json
import re
import sys
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit


PUBLIC_DIR = Path(__file__).resolve().parents[1] / "public"
PROGRAMS_PATH = PUBLIC_DIR.parent / "data" / "affiliate" / "programs.json"
PROGRAMS = json.loads(PROGRAMS_PATH.read_text(encoding="utf-8"))
PROGRAM_PATTERNS = {
    program: re.compile(details["pattern"])
    for program, details in PROGRAMS.items()
    if "pattern" in details
}
REQUIRED_DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."
AMAZON_HOST = r"(?:[a-z0-9-]+\.)*amazon\.com|amzn\.to|a\.co"
AMAZON_LINK_RE = re.compile(
    rf'<a\b[^>]*\bhref=(?:'
    rf'["\']https?://(?:{AMAZON_HOST})(?:[/:?][^"\']*)?["\']'
    rf'|https?://(?:{AMAZON_HOST})(?:[/:?][^\s>]*)?'
    rf')[^>]*>.*?</a>',
    re.IGNORECASE | re.DOTALL,
)
HREF_RE = re.compile(
    r'\bhref=(?:"([^"]*)"|\'([^\']*)\'|([^\s>]+))', re.IGNORECASE
)
LINK_DISCLOSURE_RE = re.compile(
    r'^\s*<span\b[^>]*\bclass=(?:["\'][^"\']*\bamazon-paid-link\b[^"\']*["\']|amazon-paid-link)[^>]*>'
    r"\s*\(paid link\)\s*</span>",
    re.IGNORECASE | re.DOTALL,
)


def is_affiliate_link(anchor_html: str) -> bool:
    match = HREF_RE.search(anchor_html)
    if not match:
        return False

    url = unescape(next(group for group in match.groups() if group is not None))
    return is_amazon_affiliate_url(url)


def is_amazon_affiliate_url(url: str) -> bool:
    if not url.lower().startswith(("https://", "http://")):
        return False
    try:
        parsed = urlsplit(url)
    except ValueError:
        return False
    hostname = (parsed.hostname or "").lower()

    if hostname in {"amzn.to", "a.co"}:
        return True

    return (hostname == "amazon.com" or hostname.endswith(".amazon.com")) and (
        "tag" in parse_qs(parsed.query)
    )


class ProgramDisclosureParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.links: list[dict[str, str | None]] = []
        self.disclosures: dict[str, list[str]] = {}
        self.disclosure: str | None = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "a" and attributes.get("href"):
            self.links.append(attributes)
        elif tag == "span":
            self.disclosure = attributes.get("data-affiliate-disclosure")

    def handle_data(self, data):
        if self.disclosure:
            self.disclosures.setdefault(self.disclosure, []).append(data)

    def handle_endtag(self, tag):
        if tag == "span":
            self.disclosure = None


def check_program_links(html: str) -> list[str]:
    parser = ProgramDisclosureParser()
    parser.feed(html)
    parser.close()
    failures = []
    linked_programs = set()
    for link in parser.links:
        url = link["href"]
        declared = link.get("data-affiliate-program")
        detected = "amazon" if is_amazon_affiliate_url(url) else next(
            (name for name, pattern in PROGRAM_PATTERNS.items() if pattern.search(url)),
            None,
        )
        sponsored = "sponsored" in (link.get("rel") or "").lower().split()
        if declared and declared not in PROGRAMS:
            failures.append(f"unknown affiliate program {declared!r} on {url}")
            continue
        elif declared and detected and declared != detected:
            failures.append(f"affiliate program {declared!r} conflicts with {detected!r} on {url}")
            continue

        program = detected or declared
        event = link.get("data-tinylytics-event") or ""
        if program:
            if event != f"affiliate.{program}":
                failures.append(f"{program} affiliate link requires the affiliate.{program} click event on {url}")
        elif event.startswith("affiliate."):
            failures.append(f"affiliate click event on a link without a recognized affiliate program: {url}")

        if program and program != "amazon":
            linked_programs.add(program)
            if not sponsored:
                failures.append(f"{program} affiliate link is missing rel=sponsored on {url}")
        elif sponsored and not program:
            failures.append(f"sponsored link has no recognized affiliate program on {url}")

    for program in sorted(linked_programs):
        disclosure = " ".join("".join(parser.disclosures.get(program, [])).split())
        if PROGRAMS[program]["statement"] not in disclosure:
            failures.append(f"missing required {program} affiliate disclosure")

    return failures


def main() -> int:
    if not PUBLIC_DIR.is_dir():
        print("Build output not found. Run `npm run build` first.", file=sys.stderr)
        return 2

    pages_with_links = 0
    amazon_links = 0
    failures: list[str] = []

    for path in sorted(PUBLIC_DIR.rglob("*.html")):
        html = path.read_text(encoding="utf-8")
        relative_path = path.relative_to(PUBLIC_DIR)
        failures.extend(f"{relative_path}: {failure}" for failure in check_program_links(html))
        links = [
            match
            for match in AMAZON_LINK_RE.finditer(html)
            if is_affiliate_link(match.group(0))
        ]
        if not links:
            continue

        pages_with_links += 1
        amazon_links += len(links)

        if REQUIRED_DISCLOSURE not in html:
            failures.append(f"{relative_path}: missing required Associate statement")

        for index, link in enumerate(links, start=1):
            following_html = html[link.end() :]
            if not LINK_DISCLOSURE_RE.match(following_html):
                failures.append(
                    f"{relative_path}: Amazon affiliate link {index} is missing an adjacent (paid link) disclosure"
                )

    if failures:
        print(
            f"FAIL: {len(failures)} affiliate link issue(s) across "
            f"{pages_with_links} page(s) and {amazon_links} Amazon affiliate link(s):"
        )
        for failure in failures:
            print(f"- {failure}")
        return 1

    print(
        f"PASS: {pages_with_links} page(s) with {amazon_links} Amazon affiliate link(s) "
        "have page-level and adjacent disclosures. Program disclosures and click event tags passed."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
