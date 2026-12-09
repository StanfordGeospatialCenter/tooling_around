#!/usr/bin/env python3
"""Check that every example URL in this skill still works.

Usage (from the repository root):

    python3 skills/stanford-library-apis/scripts/check_links.py
    python3 skills/stanford-library-apis/scripts/check_links.py --json
    python3 skills/stanford-library-apis/scripts/check_links.py path/to/file.md

With no file arguments it checks SKILL.md and every Markdown file under
references/. URL templates such as `/file/{id}/{file_name}` are skipped;
only concrete URLs are requested. Each URL is fetched with a GET that asks
for the first byte only (Range: bytes=0-0), so large downloads such as
Stacks zip archives are not pulled down.

Exit status is 0 when every URL works and 1 when any URL fails.
Only the Python standard library is used.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
USER_AGENT = (
    "stanford-library-apis-skill-link-check "
    "(+https://github.com/StanfordGeospatialCenter/tooling_around)"
)

# A URL ends at whitespace, a backtick, a quote, a closing bracket or "<".
URL_RE = re.compile(r"https?://[^\s`'\"<>)\]]+")
# Characters that end a sentence rather than a URL.
TRAILING = ".,;:"
# Placeholders that mark a URL as a template, not a runnable example.
TEMPLATE_RE = re.compile(r"[{}]|<[^>]*>|\.\.\.")
# Some Stanford sites sit behind a firewall that answers scripted clients
# with an HTML "Request Rejected" page and HTTP 200. Treat that as blocked.
BLOCKED_MARKERS = (b"Request Rejected", b"The requested URL was rejected")


@dataclass
class Result:
    url: str
    status: int | None
    content_type: str
    ok: bool
    note: str
    sources: list


def default_files(skill_dir: Path = SKILL_DIR) -> list:
    files = [skill_dir / "SKILL.md"]
    files += sorted((skill_dir / "references").glob("*.md"))
    return [f for f in files if f.exists()]


def extract_urls(text: str) -> list:
    """Return concrete URLs in the order they first appear."""
    seen = []
    for line in text.splitlines():
        for match in URL_RE.finditer(line):
            url = match.group(0).rstrip(TRAILING)
            # A URL cut off by "<api>" is a template, not a shorter URL.
            if line[match.end() : match.end() + 1] == "<":
                continue
            if TEMPLATE_RE.search(url):
                continue
            if url not in seen:
                seen.append(url)
    return seen


def collect(files: list) -> dict:
    """Map each URL to the files that mention it."""
    urls: dict = {}
    for path in files:
        text = Path(path).read_text(encoding="utf-8")
        for url in extract_urls(text):
            urls.setdefault(url, []).append(str(path))
    return urls


def check_url(url: str, timeout: float = 30.0, opener=urllib.request.urlopen):
    """Fetch one URL and return (status, content_type, ok, note)."""
    request = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, "Range": "bytes=0-0"}
    )
    try:
        with opener(request, timeout=timeout) as response:
            status = response.status
            content_type = response.headers.get("Content-Type", "")
            body = response.read(2048)
    except urllib.error.HTTPError as err:
        content_type = err.headers.get("Content-Type", "") if err.headers else ""
        if err.code == 416:
            # The server refused the byte range; the URL itself resolved.
            return err.code, content_type, True, "range not satisfiable"
        return err.code, content_type, False, f"HTTP {err.code}"
    except (urllib.error.URLError, TimeoutError, OSError) as err:
        reason = getattr(err, "reason", err)
        return None, "", False, f"unreachable: {reason}"
    if "html" in content_type and any(m in body for m in BLOCKED_MARKERS):
        return status, content_type, False, "blocked by a web firewall"
    return status, content_type, True, ""


def run(files: list, timeout: float = 30.0, workers: int = 4, opener=None) -> list:
    urls = collect(files)
    kwargs = {"timeout": timeout}
    if opener is not None:
        kwargs["opener"] = opener

    def one(item):
        url, sources = item
        status, content_type, ok, note = check_url(url, **kwargs)
        return Result(url, status, content_type, ok, note, sources)

    with ThreadPoolExecutor(max_workers=workers) as pool:
        return list(pool.map(one, urls.items()))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("files", nargs="*", type=Path, help="Markdown files to check")
    parser.add_argument("--timeout", type=float, default=30.0, help="seconds per URL")
    parser.add_argument("--json", action="store_true", help="print results as JSON")
    args = parser.parse_args(argv)

    files = args.files or default_files()
    results = run(files, timeout=args.timeout)

    if args.json:
        print(json.dumps([asdict(r) for r in results], indent=2))
    else:
        for r in results:
            mark = "ok  " if r.ok else "FAIL"
            status = r.status if r.status is not None else "---"
            detail = f"  ({r.note})" if r.note else ""
            print(f"{mark} {status} {r.url}{detail}")
        failed = sum(not r.ok for r in results)
        print(f"\n{len(results) - failed} of {len(results)} URLs ok, {failed} failed")
    return 0 if all(r.ok for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
