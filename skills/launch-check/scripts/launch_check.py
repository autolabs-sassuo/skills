#!/usr/bin/env python3
"""Check a website for problems a visitor would notice.

Usage: python launch_check.py https://example.com [--pages 15] [--links 100]
Sends ordinary GET requests only. Exits with 1 when something needs fixing.
"""
import argparse
import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from urllib.parse import quote, urldefrag, urljoin, urlsplit

AGENT = "Mozilla/5.0 (compatible; launch-check/1.0)"
BLOCKED = {401, 403, 405, 429, 999}
TEMPLATE = ["lorem ipsum", "your company name", "your tagline here", "just another wordpress site",
            "sample page", "example@example.com", "[needed:"]
SKIP = re.compile(r"\.(pdf|zip|png|jpe?g|webp|avif|gif|svg|mp4|mp3|css|js|xml|ico|woff2?)$", re.I)


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title, self.meta, self.links, self.text = "", {}, [], []
        self.lang, self.h1, self.no_alt, self.inside = "", 0, 0, []

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if tag == "html":
            self.lang = a.get("lang", "")
        elif tag == "meta":
            self.meta[(a.get("name") or a.get("property") or "").lower()] = a.get("content", "")
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag == "h1":
            self.h1 += 1
        elif tag == "img" and "alt" not in a:
            self.no_alt += 1
        if tag in ("title", "script", "style", "svg"):
            self.inside.append(tag)

    def handle_endtag(self, tag):
        if tag in self.inside:
            while self.inside.pop() != tag:
                pass

    def handle_data(self, data):
        if not self.inside:
            self.text.append(data)
        elif self.inside == ["title"]:
            self.title += data


def get(url, body=True):
    """Return (status, final address, headers, html). Status 0 means no answer."""
    try:
        request = urllib.request.Request(quote(url, safe=":/?#[]@!$&'()*+,;=%~"), headers={"User-Agent": AGENT})
        with urllib.request.urlopen(request, timeout=12) as r:
            is_html = "html" in r.headers.get("Content-Type", "")
            data = r.read(3_000_000) if body and is_html else b""
            return r.status, r.url, r.headers, data.decode(r.headers.get_content_charset() or "utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, url, e.headers, ""
    except Exception as e:  # DNS, certificate, timeout, malformed address
        return 0, url, {"error": str(getattr(e, "reason", e))}, ""


def explain(status, headers):
    if status == 0:
        return f"no answer ({headers.get('error', 'unknown error')})"
    return f"error {status}" + (" (hosting paused or unpaid?)" if status == 402 else "")


def host(url):
    return (urlsplit(url).hostname or "").removeprefix("www.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("url")
    parser.add_argument("--pages", type=int, default=15)
    parser.add_argument("--links", type=int, default=100)
    args = parser.parse_args()
    start = args.url if "://" in args.url else "https://" + args.url
    if urlsplit(start).scheme not in ("http", "https"):
        sys.exit("Only http and https addresses can be checked.")

    fix, check = [], []
    status, home, headers, html = get(start)
    if status != 200:
        blocked = status in BLOCKED
        print("CHECK " if blocked else "FIX   ", f"{start}: {explain(status, headers)}")
        print("The first page did not open, so nothing else was checked.")
        sys.exit(1)
    if urlsplit(home).scheme != "https":
        fix.append(f"{home}: not using https")

    queue, seen, found, titles = [home], {home.rstrip("/")}, {}, {}
    done = {}
    with ThreadPoolExecutor(8) as pool:
        while queue and len(done) < args.pages:
            batch, queue = queue[:args.pages - len(done)], queue[args.pages - len(done):]
            results = [(status, home, headers, html)] if not done else list(pool.map(get, batch))
            for url, (code, final, head, source) in zip(batch, results):
                done[url.rstrip("/")] = code
                if code != 200:
                    where = found.get(url)
                    line = f"{url}: {explain(code, head)}" + (f", linked from {where}" if where else "")
                    (check if code in BLOCKED else fix).append(line)
                    continue
                if not source or host(final) != host(home):
                    continue
                page = Page()
                page.feed(source)
                text = " ".join(page.text).lower()
                title = " ".join(page.title.split())
                if title.lower().startswith("index of /"):
                    fix.append(f"{url}: shows an open file listing")
                    continue
                if not title:
                    fix.append(f"{url}: no page title")
                titles.setdefault(title, []).append(url)
                for phrase in TEMPLATE:
                    if phrase in text or phrase in title.lower():
                        fix.append(f"{url}: leftover template text, \"{phrase}\"")
                robots = page.meta.get("robots", "") + " " + (head.get("X-Robots-Tag") or "")
                if "noindex" in robots.lower():
                    check.append(f"{url}: hidden from search engines")
                if "viewport" not in page.meta:
                    fix.append(f"{url}: not set up for phones (no viewport tag)")
                if not page.meta.get("description"):
                    check.append(f"{url}: no description for search results")
                if not page.meta.get("og:image"):
                    check.append(f"{url}: no preview image when shared")
                if not page.lang:
                    check.append(f"{url}: page language not set")
                if page.h1 != 1:
                    check.append(f"{url}: {page.h1} main headings (one is usual)")
                if page.no_alt:
                    check.append(f"{url}: {page.no_alt} images without a text description")
                for link in page.links:
                    try:
                        target = urldefrag(urljoin(final, link.strip()))[0]
                        parts = urlsplit(target)
                        same = host(target) == host(home)
                    except ValueError:
                        fix.append(f"{url}: malformed link, {link}")
                        continue
                    if parts.scheme not in ("http", "https"):
                        continue
                    found.setdefault(target, url)
                    if same and target.rstrip("/") not in seen and not SKIP.search(parts.path):
                        seen.add(target.rstrip("/"))
                        queue.append(target)

        rest = [u for u in found if u.rstrip("/") not in done]
        tested = rest[:args.links]
        for url, (code, _, head, _) in zip(tested, pool.map(lambda u: get(u, body=False), tested)):
            if code != 200:
                line = f"{url}: {explain(code, head)}, linked from {found[url]}"
                (check if code in BLOCKED else fix).append(line)

    for title, urls in titles.items():
        if title and len(urls) > 1:
            check.append(f"{len(urls)} pages share the title \"{title}\"")
    for line in fix:
        print("FIX   ", line)
    for line in check:
        print("CHECK ", line)
    print(f"\n{len(done)} pages opened, {len(tested)} more links tested, {len(fix)} to fix, {len(check)} to check.")
    if queue or len(rest) > len(tested):
        print(f"Not everything was covered: {len(queue)} more pages and {len(rest) - len(tested)} more links were left out.")
    sys.exit(1 if fix else 0)


if __name__ == "__main__":
    main()
