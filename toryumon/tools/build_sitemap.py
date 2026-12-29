#!/usr/bin/env python3
"""sitemap.xml と robots.txt を作る。

使い方:  python3 tools/build_sitemap.py <リポジトリのルート>
  - ルート直下の公開ページ + 登竜門ポータル + LP + コラム記事（draft: true は除く）を載せる
  - 出力: <ルート>/sitemap.xml, <ルート>/robots.txt
"""
import datetime
import hashlib
import json
import re
import sys
from pathlib import Path

SITE = "https://markey-consulting.com/"
ROOT_PAGES = ["", "cases.html", "training.html", "training-results.html", "training-competitor.html", "training-closing.html", "training-land.html", "events.html",
              "event_01.html", "event_02.html", "reports.html", "privacy.html",
              "service.html", "about.html", "profile.html", "legal.html",
              "toryumon-lp/", "sales-academy/", "toryumon/", "toryumon/corporate.html", "toryumon/shindan/", "toryumon/loan/", "toryumon/juchu/"]


def front(md):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", md, re.S)
    d = {}
    for line in (m.group(1).splitlines() if m else []):
        if ":" in line:
            k, v = line.split(":", 1)
            d[k.strip()] = v.strip()
    return d


DATES = "toryumon/tools/sitemap_dates.json"  # 固定ページの「中身が最後に変わった日」の控え


def page_file(root, p):
    f = root / p
    return f / "index.html" if (p == "" or p.endswith("/")) else f


def fixed_dates(root, today):
    """固定ページの lastmod。中身（ファイルの内容）が変わったときだけ今日の日付にする。
    作り直すたびに全ページ「今日更新」と申告しないため（2026-12-11）。"""
    path = root / DATES
    try:
        store = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        store = {}
    out = []
    for p in ROOT_PAGES:
        f = page_file(root, p)
        if not f.exists():
            continue
        h = hashlib.sha1(f.read_bytes().replace(b"\r\n", b"\n")).hexdigest()  # 改行コードの違い（Windows／GitHub）で日付が変わらないように
        rec = store.get(p)
        if not rec or rec.get("hash") != h:
            rec = {"hash": h, "date": today}
            store[p] = rec
        out.append((SITE + p, rec["date"]))
    path.write_text(json.dumps(store, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    return out


def main(root):
    root = Path(root)
    today = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=9))).date().isoformat()
    urls = fixed_dates(root, today)
    arts = []
    for f in sorted((root / "toryumon" / "column" / "_src").glob("*.md")):
        d = front(f.read_text(encoding="utf-8"))
        if d.get("draft", "").lower() == "true":
            continue
        arts.append((SITE + "toryumon/column/" + f.stem + ".html", d.get("updated") or d.get("published") or today))
    if arts:
        urls.append((SITE + "toryumon/column/", max(u[1] for u in arts)))
        urls += arts
    # Sales Academy コラム（sales-academy/column/_src）
    sas = []
    for f in sorted((root / "sales-academy" / "column" / "_src").glob("*.md")):
        if f.name.startswith("_"):
            continue
        d = front(f.read_text(encoding="utf-8"))
        if d.get("draft", "").lower() == "true":
            continue
        sas.append((SITE + "sales-academy/column/" + f.stem + ".html", d.get("updated") or d.get("published") or today))
    if sas:
        urls.append((SITE + "sales-academy/column/", max(u[1] for u in sas)))
        urls += sas
    reps = []
    for f in sorted((root / "toryumon" / "reports" / "_src").glob("*.md")):
        d = front(f.read_text(encoding="utf-8"))
        if d.get("draft", "").lower() == "true":
            continue
        reps.append((SITE + "toryumon/reports/" + f.stem + ".html", d.get("updated") or d.get("published") or today))
    if reps:
        urls.append((SITE + "toryumon/reports/", max(u[1] for u in reps)))
        urls += reps
    body = "".join("  <url><loc>%s</loc><lastmod>%s</lastmod></url>\n" % u for u in urls)
    (root / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "</urlset>\n",
        encoding="utf-8")
    (root / "robots.txt").write_text("User-agent: *\nAllow: /\nDisallow: /toryumon/gift/\n\nSitemap: " + SITE + "sitemap.xml\n", encoding="utf-8")
    print("sitemap.xml:", len(urls), "URL（うちコラム記事", len(arts), "本、レポート", len(reps), "号）")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
