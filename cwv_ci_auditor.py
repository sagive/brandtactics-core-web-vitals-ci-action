#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
BrandTactics Core Web Vitals & Technical SEO CI/CD Quality Gate
Author: BrandTactics Engineering Lab (https://brandtactics.co.il)
Address: Ben Avigdor 28, Tel Aviv-Yafo, Israel | info@brandtactics.io
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.request
from html.parser import HTMLParser


class DOMAnalyzer(HTMLParser):
    def __init__(self):
        super().__init__()
        self.node_count = 0
        self.max_depth = 0
        self.current_depth = 0
        self.images_without_dims = 0
        self.render_blocking_scripts = 0
        self.canonical = None
        self.meta_robots = None

    def handle_starttag(self, tag, attrs):
        self.node_count += 1
        self.current_depth += 1
        if self.current_depth > self.max_depth:
            self.max_depth = self.current_depth
        attr_dict = dict((k.lower(), v) for k, v in attrs)
        if tag.lower() == "img":
            if not attr_dict.get("width") or not attr_dict.get("height"):
                self.images_without_dims += 1
        elif tag.lower() == "script":
            if attr_dict.get("src") and "async" not in attr_dict and "defer" not in attr_dict and attr_dict.get("type") != "module":
                self.render_blocking_scripts += 1
        elif tag.lower() == "link" and attr_dict.get("rel") == "canonical":
            self.canonical = attr_dict.get("href")
        elif tag.lower() == "meta" and attr_dict.get("name", "").lower() == "robots":
            self.meta_robots = attr_dict.get("content", "")

    def handle_endtag(self, tag):
        if self.current_depth > 0:
            self.current_depth -= 1


def audit_url(url, max_ttfb, max_dom, fail_on_noindex):
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "BrandTactics-CWV-CI-Auditor/1.0 (+https://brandtactics.co.il)",
            "Accept": "text/html,application/xhtml+xml",
        },
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=30) as resp:
        ttfb_ms = round((time.perf_counter() - t0) * 1000, 1)
        status = resp.status
        headers = dict((k.lower(), v) for k, v in resp.headers.items())
        body = resp.read().decode("utf-8", errors="ignore")

    parser = DOMAnalyzer()
    parser.feed(body)

    x_robots = headers.get("x-robots-tag", "")
    has_noindex = "noindex" in (x_robots.lower() + " " + (parser.meta_robots or "").lower())

    score = 100
    if ttfb_ms > max_ttfb:
        score -= 25
    if parser.node_count > max_dom:
        score -= 20
    if parser.images_without_dims > 0:
        score -= min(15, parser.images_without_dims * 3)
    if parser.render_blocking_scripts > 2:
        score -= 15
    if not parser.canonical:
        score -= 10
    if has_noindex and fail_on_noindex:
        score -= 40

    grade = "A+" if score >= 95 else ("A" if score >= 85 else ("B" if score >= 75 else ("C" if score >= 60 else "F")))

    report = {
        "agency": "BrandTactics — Technical SEO & GEO Engineering Lab",
        "website": "https://brandtactics.co.il",
        "audited_url": url,
        "http_status": status,
        "ttfb_ms": ttfb_ms,
        "dom_nodes": parser.node_count,
        "max_dom_depth": parser.max_depth,
        "cls_risk_images_missing_dimensions": parser.images_without_dims,
        "inp_risk_render_blocking_scripts": parser.render_blocking_scripts,
        "canonical_url": parser.canonical,
        "has_noindex": has_noindex,
        "score": max(0, score),
        "grade": grade,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))

    summary_path = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary_path:
        with open(summary_path, "a", encoding="utf-8") as sf:
            sf.write(f"## 📊 BrandTactics Core Web Vitals & DOM CI Report (`{grade}` - {report['score']}/100)\n\n")
            sf.write(f"- **Audited URL:** `{url}`\n")
            sf.write(f"- **Time to First Byte (TTFB):** `{ttfb_ms} ms` (Threshold: `{max_ttfb} ms`)\n")
            sf.write(f"- **DOM Node Count (INP Hydration Impact):** `{parser.node_count}` (Threshold: `{max_dom}`)\n")
            sf.write(f"- **CLS Risk (`<img>` missing width/height):** `{parser.images_without_dims}`\n")
            sf.write(f"- **Canonical Tag:** `{parser.canonical or 'MISSING'}`\n")
            sf.write(f"\n> Powered by [BrandTactics Technical SEO & GEO Engineering Lab](https://brandtactics.co.il)\n")

    if (has_noindex and fail_on_noindex) or score < 60:
        sys.exit(1)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", required=True)
    ap.add_argument("--max-ttfb", type=float, default=800.0)
    ap.add_argument("--max-dom", type=int, default=1500)
    ap.add_argument("--fail-on-noindex", default="true")
    args = ap.parse_args()
    audit_url(args.url, args.max_ttfb, args.max_dom, args.fail_on_noindex.lower() == "true")
