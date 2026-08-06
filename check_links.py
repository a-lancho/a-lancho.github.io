#!/usr/bin/env python3
"""
check_links.py - verify every external link in the website source.

Usage:
    python3 check_links.py /path/to/web_git
    python3 check_links.py /path/to/web_git --csv report.csv

Scans .md, .html, .yml files for http(s) URLs, requests each one, and
reports the result grouped by severity.

Standard library only. No pip install needed.

IMPORTANT - how to read the output:
    Publisher sites (IEEE Xplore especially) actively block scripted
    requests. A 403 from ieeexplore.ieee.org almost always means "we
    detected a bot", NOT "this page is gone". Those land in the MANUAL
    section, not the BROKEN section. Only the BROKEN section means a
    link is genuinely dead.
"""

import argparse
import csv
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.request
from collections import OrderedDict

# ----------------------------------------------------------------------
# Config
# ----------------------------------------------------------------------

SCAN_EXTENSIONS = {".md", ".html", ".htm", ".yml", ".yaml", ".scss", ".css", ".js"}

SKIP_DIRS = {
    ".git", "_site", "vendor", "node_modules", ".sass-cache",
    ".bundle", ".jekyll-cache", "frontend-design",
}

# Domains known to block automated requests. A failure here is
# inconclusive, not proof the link is dead.
BOT_HOSTILE = (
    "ieeexplore.ieee.org",
    "dl.acm.org",
    "scholar.google.com",
    "linkedin.com",
    "researchgate.net",
    "twitter.com",
    "x.com",
    "sciencedirect.com",
    "springer.com",
    "wiley.com",
)

# Be polite: these hosts get a pause between requests.
RATE_LIMITED = ("arxiv.org", "ieeexplore.ieee.org", "e-archivo.uc3m.es")

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0 Safari/537.36"
)

URL_RE = re.compile(r'https?://[^\s"\'<>)\]}|\\]+')

# Trailing junk that regularly gets swept up from markup.
TRAILING_JUNK = '.,;:!?'


# ----------------------------------------------------------------------
# Collection
# ----------------------------------------------------------------------

def find_urls(root):
    """Walk the tree and return {url: [locations]} preserving first-seen order."""
    found = OrderedDict()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if os.path.splitext(fn)[1].lower() not in SCAN_EXTENSIONS:
                continue
            path = os.path.join(dirpath, fn)
            try:
                with open(path, encoding="utf-8", errors="replace") as fh:
                    lines = fh.readlines()
            except OSError:
                continue
            rel = os.path.relpath(path, root)
            for lineno, line in enumerate(lines, 1):
                for raw in URL_RE.findall(line):
                    url = raw.rstrip(TRAILING_JUNK)
                    if not url or url.endswith("//"):
                        continue
                    found.setdefault(url, []).append("%s:%d" % (rel, lineno))
    return found


# ----------------------------------------------------------------------
# Checking
# ----------------------------------------------------------------------

def build_context():
    ctx = ssl.create_default_context()
    return ctx


def check(url, ctx, timeout=25):
    """Return (status, note). status is an int, or 0 when no response."""
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": UA,
            "Accept": "text/html,application/xhtml+xml,application/pdf;q=0.9,*/*;q=0.8",
            "Accept-Language": "en-US,en;q=0.9",
            # Ask for only the first bytes so we don't pull down 36 MB PDFs.
            "Range": "bytes=0-2047",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            final = resp.geturl()
            note = "" if final.rstrip("/") == url.rstrip("/") else "redirects to %s" % final
            return resp.status, note
    except urllib.error.HTTPError as e:
        # Some servers reject Range with 416 but the page is fine.
        if e.code == 416:
            return 200, "server rejected Range header; page exists"
        return e.code, e.reason or ""
    except urllib.error.URLError as e:
        return 0, "no response: %s" % e.reason
    except Exception as e:  # noqa: BLE001 - report anything unexpected
        return 0, "error: %s" % e


def classify(url, status):
    """Return one of: ok, manual, broken."""
    host_hostile = any(h in url for h in BOT_HOSTILE)

    if 200 <= status < 300:
        return "ok"
    if status in (401, 403, 429) or status == 999:
        # Blocked or rate-limited. Inconclusive everywhere, but
        # especially on publisher sites.
        return "manual"
    if status == 0:
        # No response at all. On a bot-hostile host this is usually the
        # host hanging up on us; elsewhere it is a real problem.
        return "manual" if host_hostile else "broken"
    if status in (404, 410):
        return "broken"
    if 500 <= status < 600:
        return "manual"  # server-side hiccup; retry later before panicking
    return "manual"


# ----------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("root", help="path to the website repo")
    ap.add_argument("--csv", metavar="FILE", help="also write full results to a CSV")
    ap.add_argument("--delay", type=float, default=1.0,
                    help="seconds to pause on rate-limited hosts (default 1.0)")
    args = ap.parse_args()

    root = os.path.abspath(os.path.expanduser(args.root))
    if not os.path.isdir(root):
        sys.exit("Not a directory: %s" % root)

    urls = find_urls(root)
    if not urls:
        sys.exit("No URLs found. Is that the right folder?")

    print("Found %d unique URLs. Checking...\n" % len(urls))
    ctx = build_context()
    results = []

    for i, (url, locations) in enumerate(urls.items(), 1):
        status, note = check(url, ctx)
        verdict = classify(url, status)
        results.append((verdict, status, url, note, locations))

        symbol = {"ok": ".", "manual": "?", "broken": "X"}[verdict]
        sys.stdout.write(symbol)
        sys.stdout.flush()
        if i % 50 == 0:
            sys.stdout.write(" %d\n" % i)
            sys.stdout.flush()

        if any(h in url for h in RATE_LIMITED):
            time.sleep(args.delay)

    print("\n")

    broken = [r for r in results if r[0] == "broken"]
    manual = [r for r in results if r[0] == "manual"]
    ok = [r for r in results if r[0] == "ok"]

    if broken:
        print("=" * 70)
        print("BROKEN - these are genuinely dead. Fix or remove.")
        print("=" * 70)
        for _, status, url, note, locs in broken:
            print("\n  [%s] %s" % (status or "no response", url))
            if note:
                print("        %s" % note)
            for loc in locs[:4]:
                print("        found in %s" % loc)
            if len(locs) > 4:
                print("        ...and %d more" % (len(locs) - 4))
        print()

    if manual:
        print("=" * 70)
        print("NEEDS A HUMAN - blocked, rate-limited, or redirecting.")
        print("Open these in a browser. Most will be fine.")
        print("=" * 70)
        for _, status, url, note, locs in manual:
            print("\n  [%s] %s" % (status or "no response", url))
            if note:
                print("        %s" % note)
            print("        found in %s" % locs[0])
        print()

    print("=" * 70)
    print("SUMMARY   ok: %d    needs a human: %d    broken: %d"
          % (len(ok), len(manual), len(broken)))
    print("=" * 70)

    if args.csv:
        with open(args.csv, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["verdict", "status", "url", "note", "locations"])
            for verdict, status, url, note, locs in results:
                w.writerow([verdict, status, url, note, " | ".join(locs)])
        print("\nFull results written to %s" % args.csv)

    # Exit non-zero only for genuine breakage, so this can gate a build.
    sys.exit(1 if broken else 0)


if __name__ == "__main__":
    main()
