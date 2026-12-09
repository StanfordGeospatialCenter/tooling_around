"""Offline tests for check_links.py. No network access is needed.

Run from the repository root:

    python3 -m unittest discover -s skills/stanford-library-apis/scripts
"""

import io
import tempfile
import unittest
import urllib.error
from email.message import Message
from pathlib import Path

import check_links


class FakeResponse:
    def __init__(self, status=200, content_type="application/json", body=b"{}"):
        self.status = status
        self.headers = Message()
        self.headers["Content-Type"] = content_type
        self._body = io.BytesIO(body)

    def read(self, n=-1):
        return self._body.read(n)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def opener_returning(response=None, error=None):
    calls = []

    def opener(request, timeout):
        calls.append(request)
        if error is not None:
            raise error
        return response

    opener.calls = calls
    return opener


def http_error(code):
    headers = Message()
    headers["Content-Type"] = "text/html"
    return urllib.error.HTTPError("https://x", code, "err", headers, None)


class ExtractUrlsTest(unittest.TestCase):
    def test_finds_urls_in_backticks_and_prose(self):
        text = (
            "Example: `https://purl.stanford.edu/wy323vc0101/iiif/manifest`\n"
            "Docs at https://api.library.stanford.edu/.\n"
        )
        self.assertEqual(
            check_links.extract_urls(text),
            [
                "https://purl.stanford.edu/wy323vc0101/iiif/manifest",
                "https://api.library.stanford.edu/",
            ],
        )

    def test_keeps_query_strings(self):
        text = "`https://library-hours.stanford.edu/libraries/green.json?from=2025-12-01&to=2025-12-07`"
        self.assertEqual(
            check_links.extract_urls(text),
            ["https://library-hours.stanford.edu/libraries/green.json?from=2025-12-01&to=2025-12-07"],
        )

    def test_skips_templates(self):
        text = (
            "`https://stacks.stanford.edu/file/{druid}/{filename}`\n"
            "Cite https://api.library.stanford.edu/docs/<api>/api/\n"
        )
        self.assertEqual(check_links.extract_urls(text), [])

    def test_deduplicates_in_order(self):
        text = "https://a.example/1 https://b.example/2 https://a.example/1"
        self.assertEqual(
            check_links.extract_urls(text), ["https://a.example/1", "https://b.example/2"]
        )

    def test_collect_records_sources(self):
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp, "a.md")
            b = Path(tmp, "b.md")
            a.write_text("https://x.example/1")
            b.write_text("https://x.example/1 https://y.example/2")
            urls = check_links.collect([a, b])
        self.assertEqual(urls["https://x.example/1"], [str(a), str(b)])
        self.assertEqual(urls["https://y.example/2"], [str(b)])


class CheckUrlTest(unittest.TestCase):
    def test_ok_response_and_range_header(self):
        opener = opener_returning(FakeResponse(206, "application/zip", b"P"))
        status, ctype, ok, note = check_links.check_url("https://x", opener=opener)
        self.assertEqual((status, ok, note), (206, True, ""))
        self.assertEqual(opener.calls[0].get_header("Range"), "bytes=0-0")

    def test_http_error_fails(self):
        opener = opener_returning(error=http_error(400))
        status, _, ok, note = check_links.check_url("https://x", opener=opener)
        self.assertEqual((status, ok, note), (400, False, "HTTP 400"))

    def test_416_counts_as_reachable(self):
        opener = opener_returning(error=http_error(416))
        _, _, ok, _ = check_links.check_url("https://x", opener=opener)
        self.assertTrue(ok)

    def test_dns_failure_fails(self):
        opener = opener_returning(error=urllib.error.URLError("nodename nor servname provided"))
        status, _, ok, note = check_links.check_url("https://x", opener=opener)
        self.assertIsNone(status)
        self.assertFalse(ok)
        self.assertIn("unreachable", note)

    def test_firewall_page_with_200_fails(self):
        body = b"<html><head><title>Request Rejected</title></head></html>"
        opener = opener_returning(FakeResponse(200, "text/html", body))
        status, _, ok, note = check_links.check_url("https://x", opener=opener)
        self.assertEqual((status, ok), (200, False))
        self.assertIn("firewall", note)


class RunTest(unittest.TestCase):
    def test_run_and_exit_code(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = Path(tmp, "s.md")
            md.write_text("https://good.example/ and https://bad.example/")

            def opener(request, timeout):
                if "bad" in request.full_url:
                    raise http_error(404)
                return FakeResponse()

            results = check_links.run([md], opener=opener)
        by_url = {r.url: r for r in results}
        self.assertTrue(by_url["https://good.example/"].ok)
        self.assertFalse(by_url["https://bad.example/"].ok)

    def test_default_files_include_skill_and_references(self):
        names = [p.name for p in check_links.default_files()]
        self.assertIn("SKILL.md", names)
        self.assertIn("api_overview.md", names)


if __name__ == "__main__":
    unittest.main()
