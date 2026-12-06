# -*- coding: utf-8 -*-
"""
Sales Academy コラム ビルドスクリプト

  sales-academy/column/_src/*.md  →  sales-academy/column/<slug>.html と column/index.html

ヘッダー・ナビ・フッター・CSS は sales-academy/index.html から抜き出して使い回す。
トップページを直せば記事ページにも自動で反映されるので、二重管理にならない。
（住宅営業登竜門の toryumon/tools/build_column.py と同じ考え方）

  python3 sales-academy/tools/build_column.py
"""
import io, os, re, sys, math, html

try:
    import markdown
except ImportError:
    print("NG: markdown が必要です →  pip install markdown")
    sys.exit(1)

HERE = os.path.dirname(os.path.abspath(__file__))
SA = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, ".."))
TOP = os.path.join(SA, "index.html")
COL = os.path.join(SA, "column")
SRC = os.path.join(COL, "_src")
SITE = "https://markey-consulting.com/sales-academy/"
SITE_NAME = "Sales Academy"

# ---------- カテゴリ（営業の流れの順）----------
# 原稿の category: にこの名前を書く。名前を変えるときは、ここと原稿の両方を直す。
CATS = [
    # 名前,                       英字ラベル,      一覧での説明
    ("ターゲットと行動量",         "TARGET",       "誰に会い、何件動くか。商談の前に勝負を決める"),
    ("信頼とアプローチ",           "APPROACH",     "初回の印象、信用の積み方、アポの取り方"),
    ("ヒアリングと課題発見",       "HEARING",      "質問の組み立て方と、課題を一緒に見つける進め方"),
    ("提案とプレゼン",             "PROPOSAL",     "「解決できそう」を、筋道と根拠で届ける"),
    ("クロージングとアフター",     "CLOSING",      "決めやすく支え、成果が出るまで付き合う"),
    ("営業マネジメントと育成",     "MANAGEMENT",   "チームで成果を出すための仕組みと育て方"),
]
CAT_INTRO = "はじめに"   # 総論の記事。カテゴリの箱には入れず「START HERE」として出す
CAT_NAMES = [c[0] for c in CATS] + [CAT_INTRO]
CAT_KEY = {c[0]: "c%d" % (i + 1) for i, c in enumerate(CATS)}
CAT_EN = {c[0]: c[1] for c in CATS}
CAT_EN[CAT_INTRO] = "START HERE"

# 記事の頭の写真（原稿に hero: が無いときに使う。sales-academy/img の写真）
CAT_HERO = {
    "はじめに": "study.jpg",
    "ターゲットと行動量": "group-4.jpg",
    "信頼とアプローチ": "chat.jpg",
    "ヒアリングと課題発見": "spin.jpg",
    "提案とプレゼン": "guest.jpg",
    "クロージングとアフター": "closing.jpg",
    "営業マネジメントと育成": "team-3.jpg",
}

# 記事の終わりの案内（月次定例勉強会）
CTA_URL = "../study-group.html?utm_source=column&utm_medium=article&utm_campaign=%s"


def die(msg):
    print("NG:", msg)
    sys.exit(1)


def read(p):
    return io.open(p, encoding="utf-8").read()


def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    io.open(p, "w", encoding="utf-8").write(s)


def E(s):
    return html.escape(s)


def jstr(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ") + '"'


# ---------- 1. トップページから共通パーツを抜き出す ----------
def chrome():
    if not os.path.exists(TOP):
        die("トップページが見つかりません: " + TOP)
    s = read(TOP)

    m = re.search(r"<style>\s*(.*?)\s*</style>", s, re.S)
    if not m:
        die("トップページに <style> がありません")
    css = m.group(1)

    def grab(pat, name):
        mo = re.search(pat, s, re.S)
        if not mo:
            die(name + " が見つかりません（index.html の目印のコメントを確認してください）")
        return mo.group(1)

    sprite = grab(r"(<!-- ICON SPRITE -->\s*<svg.*?</svg>)", "アイコン")
    header = grab(r"(<!-- ══════════ HEADER ══════════ -->.*?</nav>)\s*\n\s*<!-- ══════════ HERO", "ヘッダー")
    footer = grab(r"(<!-- ══════════ FOOTER ══════════ -->.*?</footer>)", "フッター")
    mbar = grab(r"(<!-- ══════════ MOBILE BAR ══════════ -->.*?</nav>)", "スマホ下部メニュー")
    script = grab(r"(<script>\s*\(function\(\)\{\s*// sticky header.*?</script>)", "共通スクリプト")

    def deepen(t):
        # トップページ内のアンカー（#next など）はトップページへ戻す。アイコンの #i-xxx はそのまま
        t = re.sub(r'href="#(?!i-)([^"]*)"', r'href="../#\1"', t)
        t = t.replace('href="../#top"', 'href="../"')
        # 同じ階層のページ・画像は1つ上へ
        t = re.sub(r'(href|src)="(?!https?:|\.\./|#|mailto:|/)([^"]+)"', r'\1="../\2"', t)
        return t

    header, footer, mbar = deepen(header), deepen(footer), deepen(mbar)

    # ナビ・ドロワー・フッターに「コラム」を足す（トップ側に既にあれば足さない）
    if 'column/' not in header:
        header = header.replace('</nav>\n    <a href="../study-group.html" class="hdr-cta">',
                                '  <a href="./">コラム</a>\n    </nav>\n    <a href="../study-group.html" class="hdr-cta">', 1)
        header = re.sub(r'(\n\s*<a href="\.\./study-group\.html" class="drawer-cta">)',
                        r'\n  <a href="./">コラム<svg class="ico"><use href="#i-arrow"></use></svg></a>\1', header, count=1)
    if 'column/' not in footer:
        footer = footer.replace('<a href="../privacy.html">', '<a href="./">コラム</a>\n      <a href="../privacy.html">', 1)
    # トップ側のコラムへのリンクは、この階層では ./ にする
    for t in ("../column/", "../column/index.html"):
        header = header.replace('href="%s"' % t, 'href="./"')
        footer = footer.replace('href="%s"' % t, 'href="./"')

    # .rv（ふわっと出す演出）の要素が無いページでもスクリプトが止まらないので、そのまま使う
    return css, sprite, header, footer, mbar, script


# ---------- 2. 原稿を読む ----------
def parse(path):
    raw = read(path)
    m = re.match(r"\ufeff?---\s*\n(.*?)\n---\s*\n(.*)$", raw, re.S)
    if not m:
        die("先頭の --- で囲んだ設定が見つかりません: " + os.path.basename(path))
    meta, body = {}, m.group(2).strip()
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            die("設定の書き方が違います（key: value）: " + line)
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip()

    for k in ("title", "description", "category", "audience", "published"):
        if not meta.get(k):
            die("%s に %s がありません" % (os.path.basename(path), k))
    if meta["category"] not in CAT_NAMES:
        die("category が一覧にありません: %s（使えるもの：%s）" % (meta["category"], "、".join(CAT_NAMES)))

    meta["slug"] = os.path.splitext(os.path.basename(path))[0]
    meta["updated"] = meta.get("updated", meta["published"])
    meta["tags"] = [t.strip() for t in meta.get("tags", "").split(",") if t.strip()]
    meta["draft"] = meta.get("draft", "").lower() in ("true", "yes", "1")
    meta["body"] = body
    meta["series"] = meta.get("series", "")
    meta["no"] = int(meta.get("no", "0") or 0)          # シリーズ内の番号（まとめ記事は 0）
    meta["process"] = meta.get("process", "")          # 例：1 狙いを定める
    meta["short"] = meta.get("short", meta["title"])   # シリーズの地図に出す短い名前
    return meta


def minutes(md_text):
    plain = re.sub(r"[#>*\-`\[\]()!|=%]", "", md_text)
    plain = re.sub(r"\s+", "", plain)
    return max(3, math.ceil(len(plain) / 550))


# ---------- 3. 本文 ----------
def render_body(md_text):
    """markdown → (本文HTML, 目次, FAQ)"""
    conv = markdown.Markdown(extensions=["extra", "sane_lists"])

    # 強調:  **太字**   ==マーカー==   %%マゼンタ太字%%
    md_text = re.sub(r"==(.+?)==", r'<mark class="mk">\1</mark>', md_text)
    md_text = re.sub(r"%%(.+?)%%", r'<span class="ac">\1</span>', md_text)

    # ::: point 見出し … ::: で囲むと「ポイント」の箱になる
    def box(mo):
        kind, label, inner = mo.group(1), mo.group(2).strip(), mo.group(3).strip()
        return ('<div class="cbox cbox--%s"><p class="cbox-h">%s</p>\n%s\n</div>'
                % (kind, E(label or {"point": "POINT", "ask": "ASK"}.get(kind, "")),
                   conv.reset().convert(inner)))
    # 図の部品（原稿の書き方は sales-academy/tools/COLUMN_WRITING.md）
    def inline(t):
        return conv.reset().convert(t.strip())[3:-4]  # <p>…</p> を外す

    def flow(mo):
        """::: flow 図の題名
        - 見出し | 説明
        :::  → 番号つきの横並び（スマホでは縦）の流れ図"""
        label, inner = mo.group(1).strip(), mo.group(2)
        steps = [l[1:].strip() for l in inner.strip().splitlines() if l.strip().startswith("-")]
        out = []
        for i, st in enumerate(steps, 1):
            h, _, d = st.partition("|")
            out.append('<li><span class="fl-n">%d</span><b>%s</b>%s</li>'
                       % (i, inline(h), ('<small>%s</small>' % inline(d)) if d.strip() else ""))
        cap = '<figcaption>%s</figcaption>' % E(label) if label else ""
        return '\n<figure class="fig fig-flow">%s<ol class="fl fl-%d">%s</ol></figure>\n' % (
            cap, min(len(steps), 5), "".join(out))

    def vs(mo):
        """::: vs 図の題名
        NG: 例文 | 補足
        OK: 例文 | 補足
        :::  → NG と OK の比較図"""
        label, inner = mo.group(1).strip(), mo.group(2)
        cells = []
        for l in inner.strip().splitlines():
            mm = re.match(r"\s*(NG|OK|BEFORE|AFTER)\s*[:：]\s*(.*)$", l)
            if not mm:
                continue
            k, rest = mm.group(1), mm.group(2)
            t, _, d = rest.partition("|")
            good = k in ("OK", "AFTER")
            cells.append('<div class="vs-c vs-%s"><span class="vs-k">%s</span><p class="vs-t">%s</p>%s</div>'
                         % ("ok" if good else "ng", k, inline(t), ('<p class="vs-d">%s</p>' % inline(d)) if d.strip() else ""))
        cap = '<figcaption>%s</figcaption>' % E(label) if label else ""
        return '\n<figure class="fig fig-vs">%s<div class="vs">%s</div></figure>\n' % (cap, '<span class="vs-arrow" aria-hidden="true">→</span>'.join(cells))

    def parts(mo):
        """::: map 図の題名
        ## PART 1 名前 | 一言
        - 01 項目
        :::  → パートごとに項目を並べた全体マップ"""
        label, inner = mo.group(1).strip(), mo.group(2)
        blocks, cur = [], None
        for l in inner.strip().splitlines():
            l = l.strip()
            if l.startswith("##"):
                h, _, d = l.lstrip("#").strip().partition("|")
                cur = [h.strip(), d.strip(), []]
                blocks.append(cur)
            elif l.startswith("-") and cur:
                cur[2].append(l[1:].strip())
        rows = []
        for h, d, items in blocks:
            lis = "".join('<li>%s</li>' % inline(re.sub(r"^(\d+)\s+", r'<span class="mp-n">\1</span> ', x)) for x in items)
            rows.append('<div class="mp-r"><div class="mp-h"><b>%s</b>%s</div><ul class="mp-l">%s</ul></div>'
                        % (inline(h), ('<small>%s</small>' % inline(d)) if d else "", lis))
        cap = '<figcaption>%s</figcaption>' % E(label) if label else ""
        return '\n<figure class="fig fig-map">%s%s</figure>\n' % (cap, "".join(rows))

    md_text = re.sub(r"^:::\s*flow[ \t]*(.*?)\n(.*?)\n:::\s*$", flow, md_text, flags=re.S | re.M)
    md_text = re.sub(r"^:::\s*vs[ \t]*(.*?)\n(.*?)\n:::\s*$", vs, md_text, flags=re.S | re.M)
    md_text = re.sub(r"^:::\s*map[ \t]*(.*?)\n(.*?)\n:::\s*$", parts, md_text, flags=re.S | re.M)
    md_text = re.sub(r"^:::\s*(point|ask|note)[ \t]*(.*?)\n(.*?)\n:::\s*$", box, md_text, flags=re.S | re.M)

    faq = []
    m = re.search(r"\n##\s*よくある質問\s*\n(.*)$", md_text, re.S)
    if m:
        md_text = md_text[:m.start()]
        for q, a in re.findall(r"###\s*(.+?)\n(.*?)(?=\n###\s|\Z)", m.group(1), re.S):
            faq.append((q.strip(), conv.reset().convert(a.strip())))

    body = conv.reset().convert(md_text)

    toc = []

    def tag(mo):
        n = len(toc) + 1
        t = re.sub(r"<[^>]+>", "", mo.group(1))
        toc.append(("s%d" % n, t))
        return '<h2 id="s%d">%s</h2>' % (n, mo.group(1))

    body = re.sub(r"<h2>(.*?)</h2>", tag, body, flags=re.S)
    return body, toc, faq


# ---------- 4. 部品 ----------
def chip(cat):
    return '<span class="c-chip">%s</span>' % E(cat)


def thumb(a, big=False):
    """記事のサムネイル。hero 画像があれば画像、なければグラデーションに題名"""
    if a.get("hero"):
        return '<span class="c-thumb"><img src="%s" alt="%s" loading="lazy"></span>' % (
            E(a["hero"]), E(a.get("heroAlt", a["title"])))
    return ('<span class="c-thumb c-thumb--g"><span class="c-thumb-en">%s</span>'
            '<span class="c-thumb-t">%s</span></span>' % (E(CAT_EN[a["category"]]), E(a["title"])))


def draft_badge(a):
    return '<span class="c-draft">下書き</span>' if a["draft"] else ""


def card(a):
    return """      <li class="c-card">
        <a href="%s.html">
          %s
          <span class="c-card-b">
            <span class="c-meta">%s<span class="c-date">%s</span></span>
            <span class="c-card-t">%s%s</span>
          </span>
        </a>
      </li>
""" % (a["slug"], thumb(a), chip(a["category"]), a["published"].replace("-", "."),
       draft_badge(a), E(a["title"]))


def row(a, desc=True):
    """一覧の1行：日付・カテゴリ・題名（＋説明）"""
    return """      <li class="c-row">
        <a href="%s.html">
          <span class="c-row-m"><span class="c-date">%s</span>%s</span>
          <span class="c-row-t">%s%s</span>%s
        </a>
      </li>
""" % (a["slug"], a["published"].replace("-", "."), chip(a["category"]), draft_badge(a), E(a["title"]),
       ('\n          <span class="c-row-d">%s</span>' % E(a["description"])) if desc else "")


COL_CSS = """
/* ===== コラム（column/ 専用）===== */
.c-wrap{max-width:var(--maxw);margin:0 auto;padding:24px var(--gutter) 90px}
.c-crumb{font-size:12px;color:var(--ink-2)}
.c-crumb a{color:var(--ink-2);text-decoration:underline;text-underline-offset:3px}
.c-crumb a:hover{color:var(--accent)}
.c-grid{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:48px;align-items:start;margin-top:22px}
@media (max-width:960px){.c-grid{grid-template-columns:1fr;gap:56px}}

.c-chip{display:inline-flex;align-items:center;gap:7px;font-size:12px;font-weight:700;color:var(--accent);
  background:var(--accent-tint);border-radius:var(--r-pill);padding:3px 12px;line-height:1.7}
.c-chip::before{content:"";width:7px;height:7px;border-radius:50%;background:var(--grad)}
.c-draft{display:inline-block;font-size:11px;font-weight:700;color:#fff;background:#666;border-radius:4px;padding:1px 8px;margin-right:8px;vertical-align:2px}

/* 記事の頭 */
.c-h1{margin-top:16px;font-size:clamp(23px,3.2vw,32px);font-weight:700;line-height:1.5;letter-spacing:.02em;color:var(--ink)}
.c-lead{margin-top:16px;font-size:15px;line-height:1.95;color:var(--ink)}
.c-info{margin-top:14px;display:flex;flex-wrap:wrap;gap:4px 18px;font-size:13px;color:var(--ink-2)}
.c-info b{font-weight:700;color:var(--ink)}
.c-sup{margin-top:22px;display:flex;align-items:center;gap:14px;padding:14px 18px;border:1px solid var(--line);border-radius:var(--r-md);background:var(--white)}
.c-sup img{width:52px;height:52px;border-radius:50%;object-fit:cover;flex-shrink:0}
.c-sup p{font-size:13px;line-height:1.7;color:var(--ink)}
.c-sup small{display:block;font-size:12px;color:var(--ink-2)}
.c-hero-img{display:block;width:100%;aspect-ratio:21/9;object-fit:cover;border-radius:var(--r-lg);margin-top:22px}
.c-bar{height:4px;border-radius:2px;background:var(--grad);margin-top:26px}

/* 目次 */
.c-toc{margin-top:30px;background:var(--accent-tint-2);border-radius:var(--r-md);padding:22px 26px}
.c-toc-h{font-family:var(--en);font-size:12px;font-weight:600;letter-spacing:.18em;color:var(--accent)}
.c-toc ol{margin-top:8px;padding-left:1.5em;list-style:decimal}
.c-toc li{font-size:14.5px;line-height:1.7;padding:5px 0;font-weight:700}
.c-toc li::marker{color:var(--accent);font-family:var(--en)}
.c-toc a:hover{color:var(--accent);text-decoration:underline}

/* 本文 */
.art{margin-top:34px}
.art p{font-size:16px;line-height:2;margin:0 0 22px;color:var(--ink)}
.art h2{position:relative;font-size:clamp(20px,2.5vw,24px);font-weight:700;line-height:1.55;margin:56px 0 22px;padding:4px 0 12px 20px;border-bottom:1px solid var(--line);scroll-margin-top:90px}
.art h2::before{content:"";position:absolute;left:0;top:6px;bottom:14px;width:6px;border-radius:3px;background:var(--grad)}
.art h3{font-size:18.5px;font-weight:700;line-height:1.6;margin:36px 0 14px;color:var(--accent)}
.art ul,.art ol{margin:0 0 24px;padding-left:1.5em}
.art ul{list-style:disc}.art ol{list-style:decimal}
.art li{font-size:16px;line-height:1.9;margin-bottom:6px}
.art li::marker{color:var(--accent)}
.art strong{font-weight:700}
.art mark.mk{background:linear-gradient(transparent 55%,#FFE94A 55%);color:inherit;padding:0 2px;font-weight:700}
.art .ac{color:var(--accent);font-weight:700}
.art a{color:var(--accent);text-decoration:underline;text-underline-offset:3px}
.art blockquote{margin:0 0 24px;padding:16px 22px;border-left:4px solid var(--accent);background:var(--gray-1);border-radius:0 var(--r-sm) var(--r-sm) 0}
.art blockquote p{margin:0;font-size:15px}
.art table{width:100%;border-collapse:collapse;margin:0 0 26px;font-size:14.5px}
.art th{background:var(--accent);color:#fff;text-align:left;padding:10px 14px;font-weight:700}
.art td{border-bottom:1px solid var(--line);padding:10px 14px;line-height:1.7;vertical-align:top}
.art tr:nth-child(even) td{background:var(--accent-tint-2)}
.art img{border-radius:var(--r-md);margin:26px auto}
.cbox{margin:0 0 26px;border-radius:var(--r-md);padding:20px 24px 4px;border:1px solid var(--line)}
.cbox-h{font-family:var(--en);font-size:12px!important;font-weight:700;letter-spacing:.16em;margin:0 0 8px!important;color:var(--accent)!important}
.cbox--point{background:var(--accent-tint-2);border-color:#EBCFDF}
.cbox--ask{background:var(--white);border:2px solid var(--accent)}
.cbox--note{background:var(--gray-1)}
.cbox p,.cbox li{font-size:15px!important}
/* 図 */
.fig{margin:8px 0 30px;border:1px solid var(--line);border-radius:var(--r-md);padding:20px 20px 22px;background:var(--white)}
.fig figcaption{font-size:13px;font-weight:700;color:var(--ink-2);margin-bottom:14px;padding-left:10px;border-left:3px solid var(--accent);line-height:1.5}
.art .fl{list-style:none;padding:0;margin:0;display:grid;gap:12px}
.fl-2{grid-template-columns:repeat(2,1fr)}.fl-3{grid-template-columns:repeat(3,1fr)}.fl-4{grid-template-columns:repeat(4,1fr)}.fl-5{grid-template-columns:repeat(5,1fr)}
.art .fl li{position:relative;margin:0;background:var(--accent-tint-2);border-radius:var(--r-sm);padding:16px 14px 14px;font-size:14px;line-height:1.6}
.art .fl li::marker{content:none}
.art .fl li:not(:last-child)::after{content:"";position:absolute;right:-11px;top:50%;width:10px;height:10px;border-top:2px solid var(--accent);border-right:2px solid var(--accent);transform:translateY(-50%) rotate(45deg);z-index:1}
.fl-n{display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:50%;background:var(--grad);color:#fff;font-family:var(--en);font-size:13px;font-weight:700;margin-bottom:6px}
.art .fl b{display:block;font-size:15px;color:var(--ink)}
.art .fl small{display:block;margin-top:4px;font-size:13px;color:var(--ink);line-height:1.65}
@media (max-width:700px){.fl{grid-template-columns:1fr!important}.art .fl li:not(:last-child)::after{right:auto;left:50%;top:auto;bottom:-9px;transform:translateX(-50%) rotate(135deg)}}
.vs{display:grid;grid-template-columns:1fr auto 1fr;gap:12px;align-items:stretch}
.vs-arrow{align-self:center;font-size:22px;font-weight:700;color:var(--accent)}
.vs-c{border-radius:var(--r-sm);padding:16px 18px;border:2px solid}
.vs-ng{border-color:#C9C9C9;background:var(--gray-1)}
.vs-ok{border-color:var(--accent);background:var(--accent-tint-2)}
.vs-k{display:inline-block;font-family:var(--en);font-size:12px;font-weight:700;letter-spacing:.1em;color:#fff;border-radius:4px;padding:1px 10px}
.vs-ng .vs-k{background:#777}.vs-ok .vs-k{background:var(--accent)}
.art .vs-t{margin:10px 0 0;font-size:15.5px;font-weight:700;line-height:1.7}
.art .vs-d{margin:6px 0 0;font-size:13.5px;line-height:1.7;color:var(--ink-2)}
@media (max-width:700px){.vs{grid-template-columns:1fr}.vs-arrow{justify-self:center;transform:rotate(90deg)}}
.mp-r{display:grid;grid-template-columns:200px 1fr;gap:0;border-radius:var(--r-sm);overflow:hidden;border:1px solid var(--line)}
.mp-r+.mp-r{margin-top:10px}
.mp-h{background:var(--grad);color:#fff;padding:14px 16px;line-height:1.5}
.mp-h b{display:block;font-size:14.5px}.mp-h small{display:block;margin-top:4px;font-size:12px;opacity:.95}
.art .mp-l{list-style:none;margin:0;padding:10px 16px;display:flex;flex-direction:column;justify-content:center}
.art .mp-l li{margin:0;padding:4px 0;font-size:14.5px;line-height:1.6;font-weight:700}
.art .mp-l li::marker{content:none}
.art .mp-l a{color:var(--ink);text-decoration:none}
.art .mp-l a:hover{color:var(--accent);text-decoration:underline}
.art .mp-l li.now{background:var(--accent-tint);border-radius:6px;margin:0 -8px;padding:4px 8px}
.art .mp-l li.now a{color:var(--accent)}
.c-series{margin-top:56px}
.c-series-all{text-align:right;font-size:14px;font-weight:700}
.c-series-all a{color:var(--accent);text-decoration:underline}
.c-series .c-sh a{color:inherit}
.mp-n{display:inline-block;min-width:26px;font-family:var(--en);color:var(--accent);font-weight:700}
@media (max-width:640px){.mp-r{grid-template-columns:1fr}}
@media (max-width:600px){.art p,.art li{font-size:15px;line-height:1.95}.art th,.art td{padding:8px;font-size:13px}}

/* よくある質問 */
.c-faq{margin-top:56px}
.c-faq-i{border-bottom:1px solid var(--line);padding:18px 2px}
.c-faq-q{display:flex;gap:12px;font-size:16px;font-weight:700;line-height:1.7}
.c-faq-q span,.c-faq-a>span{font-family:var(--en);font-weight:700;color:var(--accent);flex-shrink:0}
.c-faq-a{display:flex;gap:12px;margin-top:8px}
.c-faq-a>span{color:var(--ink-3)}
.c-faq-a div p{font-size:15px;line-height:1.9;margin:0 0 8px}

/* 記事の終わりの案内 */
.c-cta{margin-top:56px;border-radius:var(--r-lg);background:var(--grad);padding:3px}
.c-cta-in{display:block;border-radius:calc(var(--r-lg) - 3px);background:var(--white);padding:28px 30px}
.c-cta-en{font-family:var(--en);font-size:12px;font-weight:600;letter-spacing:.18em;color:var(--accent)}
.c-cta-t{margin-top:6px;font-size:clamp(18px,2.3vw,22px);font-weight:700;line-height:1.55}
.c-cta-p{margin-top:8px;font-size:14px;line-height:1.85}
.c-cta-btn{display:inline-flex;align-items:center;gap:10px;margin-top:16px;background:var(--grad);color:#fff;font-weight:700;font-size:15px;padding:13px 26px;border-radius:var(--r-pill);box-shadow:0 8px 22px rgba(140,82,255,.25)}
.c-cta-btn:hover{transform:translateY(-2px)}
.c-cta-btns{display:flex;flex-wrap:wrap;gap:12px}
.c-cta-btn--sub{background:var(--white);color:var(--accent);border:2px solid var(--accent);box-shadow:none}
.c-cta-sub{display:block;margin-top:10px;font-size:13px;color:var(--ink-2)}
.c-cta-sub a{color:var(--accent);text-decoration:underline}

/* 著者 */
.c-author{margin-top:48px;display:flex;gap:20px;align-items:flex-start;padding:24px;border-radius:var(--r-md);background:var(--accent-tint-2)}
.c-author img{width:84px;height:84px;border-radius:50%;object-fit:cover;flex-shrink:0}
.c-author-en{font-family:var(--en);font-size:11px;font-weight:600;letter-spacing:.18em;color:var(--accent)}
.c-author-n{margin-top:2px;font-size:18px;font-weight:700}
.c-author-n small{font-size:12px;font-weight:400;color:var(--ink-2);margin-left:10px}
.c-author-p{margin-top:8px;font-size:13.5px;line-height:1.85}
@media (max-width:520px){.c-author{flex-direction:column}}

/* 前後の記事 */
.c-pn{margin-top:36px;display:grid;grid-template-columns:1fr 1fr;gap:14px}
.c-pn a{display:block;border:1px solid var(--line);border-radius:var(--r-md);padding:14px 18px;font-size:14px;font-weight:700;line-height:1.6}
.c-pn a:hover{border-color:var(--accent);color:var(--accent)}
.c-pn small{display:block;font-family:var(--en);font-size:11px;font-weight:600;letter-spacing:.12em;color:var(--ink-2);margin-bottom:4px}
.c-pn .nx{text-align:right;grid-column:2}
@media (max-width:600px){.c-pn{grid-template-columns:1fr}.c-pn .nx{grid-column:1}}

/* セクション見出し・カード */
.c-sh{margin-top:64px;display:flex;align-items:baseline;gap:14px;padding-bottom:12px;border-bottom:1px solid var(--line)}
.c-sh-en{font-family:var(--en);font-size:12px;font-weight:600;letter-spacing:.18em;color:var(--accent)}
.c-sh h2{font-size:20px;font-weight:700;line-height:1.5}
.c-cards{margin-top:22px;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:26px 20px}
@media (max-width:900px){.c-cards{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:520px){.c-cards{grid-template-columns:1fr}}
.c-card a{display:block;height:100%}
.c-thumb{display:block;aspect-ratio:16/9;border-radius:var(--r-md);overflow:hidden;background:var(--gray-2)}
.c-thumb img{width:100%;height:100%;object-fit:cover;margin:0}
.c-thumb--g{background:var(--grad);display:flex;flex-direction:column;justify-content:center;padding:16px 20px;color:#fff}
.c-thumb-en{font-family:var(--en);font-size:10.5px;font-weight:600;letter-spacing:.2em;opacity:.9}
.c-thumb-t{margin-top:6px;font-size:15.5px;font-weight:700;line-height:1.5;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.c-card-b{display:block;margin-top:12px}
.c-meta{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.c-date{font-family:var(--en);font-size:12px;color:var(--ink-2)}
.c-card-t{display:block;margin-top:7px;font-size:15px;font-weight:700;line-height:1.65}
.c-card a:hover .c-card-t{color:var(--accent)}
.c-card a:hover .c-thumb{box-shadow:var(--sh-2)}

/* 右カラム */
.c-side{position:sticky;top:96px;display:flex;flex-direction:column;gap:22px}
@media (max-width:960px){.c-side{position:static}}
.c-side-box{border:1px solid var(--line);border-radius:var(--r-md);padding:20px 20px 14px;background:var(--white)}
.c-side-h{font-size:14px;font-weight:700;padding-bottom:10px;border-bottom:2px solid var(--accent)}
.c-side ul li{border-bottom:1px solid var(--line)}
.c-side ul li:last-child{border-bottom:0}
.c-side ul a{display:block;padding:11px 2px;font-size:13.5px;font-weight:700;line-height:1.6}
.c-side ul a:hover{color:var(--accent)}
.c-side ul small{display:block;font-family:var(--en);font-size:11px;font-weight:400;color:var(--ink-2)}
.c-side-cta{display:flex;flex-direction:column;justify-content:center;min-height:190px;border-radius:var(--r-lg);background:var(--grad);color:#fff;padding:22px 22px 20px}
.c-side-cta span{align-self:flex-start}
.c-side-cta p{font-size:12px;line-height:1.8}
.c-side-course{display:block;border:2px solid var(--accent);border-radius:var(--r-lg);padding:18px 20px;background:var(--white)}
.c-side-course p{font-size:12px;color:var(--ink-2)}
.c-side-course b{display:block;margin-top:4px;font-size:17px;color:var(--accent)}
.c-side-course span{display:block;margin-top:6px;font-size:12.5px;font-weight:700;color:var(--ink)}
.c-side-course:hover{background:var(--accent-tint-2)}
.c-side-cta b{display:block;margin-top:6px;font-size:17px;line-height:1.5}
.c-side-cta span{display:inline-block;margin-top:12px;background:#fff;color:var(--accent);font-weight:700;font-size:13px;padding:8px 18px;border-radius:var(--r-pill)}
.c-side .c-cat ul a{display:flex;justify-content:space-between;align-items:center;gap:8px}
.c-cat em{font-style:normal;font-family:var(--en);font-size:12px;color:var(--ink-2)}

/* 一覧ページ */
.c-hero{border-radius:var(--r-lg);background:var(--grad);color:#fff;padding:24px 30px;min-height:190px;display:flex;flex-direction:column;justify-content:center}
.c-hero-en{font-family:var(--en);font-size:12px;font-weight:600;letter-spacing:.22em;opacity:.95}
.c-hero h1{margin-top:4px;font-size:clamp(22px,2.6vw,28px);font-weight:700;line-height:1.4}
.c-hero p{margin-top:8px;font-size:14px;line-height:1.8;max-width:640px}
.c-start{display:block;margin-top:26px;border:2px solid var(--accent);border-radius:var(--r-md);padding:18px 22px}
.c-start:hover{background:var(--accent-tint-2)}
.c-start small{font-family:var(--en);font-size:11px;font-weight:700;letter-spacing:.2em;color:var(--accent)}
.c-start b{display:block;margin-top:4px;font-size:17px;line-height:1.55}
.c-start>span{display:block;margin-top:4px;font-size:13px;color:var(--ink-2)}
.c-filter{margin-top:26px;display:flex;flex-wrap:wrap;gap:8px}
.c-filter button{font:inherit;font-size:13px;font-weight:700;border:1px solid var(--line);background:var(--white);color:var(--ink);border-radius:var(--r-pill);padding:7px 16px;cursor:pointer}
.c-filter button:hover{border-color:var(--accent);color:var(--accent)}
.c-filter button.on{background:var(--accent);border-color:var(--accent);color:#fff}
.c-catsec{margin-top:8px}
.c-catsec p.c-catdesc{margin-top:10px;font-size:13.5px;color:var(--ink-2)}
.c-none{margin-top:16px;font-size:14px;color:var(--ink-2)}
.c-copy{margin-top:28px;padding:14px 18px;border:1px solid var(--line);border-radius:var(--r-sm);background:var(--gray-1);font-size:12.5px;line-height:1.85;color:var(--ink)}
.c-rows{margin-top:8px}
.c-row{border-bottom:1px solid var(--line)}
.c-row a{display:block;padding:16px 4px}
.c-row-m{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.c-row-t{display:block;margin-top:6px;font-size:16px;font-weight:700;line-height:1.6;color:var(--ink)}
.c-row-d{display:block;margin-top:4px;font-size:13.5px;line-height:1.75;color:var(--ink-2)}
.c-row a:hover .c-row-t{color:var(--accent);text-decoration:underline}
.c-jump{margin-top:24px;display:flex;flex-wrap:wrap;gap:8px}
.c-jump a{font-size:13px;font-weight:700;border:1px solid var(--line);border-radius:var(--r-pill);padding:6px 14px}
.c-jump a:hover{border-color:var(--accent);color:var(--accent)}
.c-catsec{scroll-margin-top:90px}
.art td.chk{white-space:nowrap}
.art td.chk button{font:inherit;font-size:17px;font-weight:700;width:34px;height:34px;border:1px solid var(--line);border-radius:50%;background:var(--white);color:var(--ink-2);cursor:pointer;margin-right:4px}
.art td.chk button.on{background:var(--accent);border-color:var(--accent);color:#fff}
"""


def page(title, desc, canon, chromes, main, noindex=False, ld="", og_type="article", extra_js=""):
    css, sprite, header, footer, mbar, script = chromes
    return """<!doctype html>
<html lang="ja">
<head>
<meta charset="utf-8">
<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-46Y18YF9H5"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-46Y18YF9H5');
</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noai, noimageai">
<title>%s</title>
<meta name="description" content="%s">
<link rel="canonical" href="%s">%s
<meta property="og:type" content="%s">
<meta property="og:site_name" content="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:url" content="%s">
<meta property="og:image" content="%sog-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#A51E6D">
<link rel="icon" type="image/svg+xml" href="../favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;500;700&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
%s<style>
%s
%s
</style>
</head>
<body>

%s

%s

%s

%s

%s
%s
%s
</body>
</html>
""" % (E(title), E(desc), canon, '\n<meta name="robots" content="noindex">' if noindex else "",
       og_type, SITE_NAME, E(title), E(desc), canon, SITE,
       ld, css, COL_CSS, sprite, header, main, footer, mbar, script, extra_js)


def side(arts, current=None):
    latest = [a for a in arts if a["slug"] != current and not a["draft"]][:5] or \
             [a for a in arts if a["slug"] != current][:5]
    rows = "".join('          <li><a href="%s.html"><small>%s</small>%s</a></li>\n'
                   % (a["slug"], a["published"].replace("-", "."), E(a["title"])) for a in latest)
    if not rows:
        rows = '          <li class="c-none" style="padding:10px 2px">記事が増えるとここに並びます。</li>\n'
    cats = "".join('          <li><a href="./#%s">%s<em>%d</em></a></li>\n'
                   % (CAT_KEY[n], E(n), len([a for a in arts if a["category"] == n])) for n, _, _ in CATS)
    return """    <aside class="c-side" aria-label="サイドメニュー">
      <a class="c-side-cta" href="../study-group.html?utm_source=column&utm_medium=side">
        <p>営業の「型」を、仲間と学ぶ</p>
        <b>月次定例勉強会</b>
        <p>毎月1テーマ・オンライン開催</p>
        <span>詳細・お申し込み ›</span>
      </a>
      <a class="c-side-course" href="../courses.html?utm_source=column&utm_medium=side">
        <p>テーマ別にじっくり学ぶ</p>
        <b>コース一覧</b>
        <span>SPIN・クロージング・インサイドセールスなど ›</span>
      </a>
      <div class="c-side-box">
        <p class="c-side-h">新着コラム</p>
        <ul>
%s        </ul>
      </div>
      <div class="c-side-box c-cat">
        <p class="c-side-h">カテゴリ</p>
        <ul>
%s        </ul>
      </div>
    </aside>
""" % (rows, cats)


# ---------- 5. 記事ページ ----------
def series_of(a, arts):
    if not a["series"]:
        return []
    return sorted([x for x in arts if x["series"] == a["series"] and (not x["draft"] or a["draft"])],
                  key=lambda x: x["no"])


def series_block(a, arts):
    """シリーズの地図。いま読んでいる記事を色で示し、ほかの記事へリンクする"""
    ser = series_of(a, arts)
    items = [x for x in ser if x["no"] > 0]
    if not items:
        return ""
    top = [x for x in ser if x["no"] == 0]
    groups = []
    for x in items:
        if not groups or groups[-1][0] != x["process"]:
            groups.append((x["process"], []))
        groups[-1][1].append(x)
    rows = ""
    for proc, xs in groups:
        n, _, name = proc.partition(" ")
        lis = "".join('<li%s><a href="%s.html"><span class="mp-n">%02d</span> %s</a></li>'
                      % (' class="now"' if x["slug"] == a["slug"] else "", x["slug"], x["no"], E(x["short"])) for x in xs)
        rows += ('<div class="mp-r"><div class="mp-h"><b>PROCESS %s</b><small>%s</small></div><ul class="mp-l">%s</ul></div>'
                 % (E(n), E(name), lis))
    head = E(a["series"])
    if top and top[0]["slug"] != a["slug"]:
        head = '<a href="%s.html">%s</a>' % (top[0]["slug"], E(a["series"]))
    return """      <section class="c-series">
        <div class="c-sh"><span class="c-sh-en">SERIES</span><h2>%s　全体マップ</h2></div>
        <figure class="fig fig-map art" style="margin-top:18px">%s</figure>
%s      </section>
""" % (head, rows, ('        <p class="c-series-all"><a href="%s.html">15の秘密の全体像を読む ›</a></p>\n' % top[0]["slug"])
       if top and top[0]["slug"] != a["slug"] else "")


def article_page(a, arts, chromes):
    body, toc, faq = render_body(a["body"])
    url = SITE + "column/" + a["slug"] + ".html"

    hsrc = a.get("hero") or ("../img/" + CAT_HERO[a["category"]] if a["category"] in CAT_HERO else "")
    hero = ""
    if hsrc:
        hero = ('      <img class="c-hero-img" src="%s" alt="" width="1200" height="514" loading="eager">\n' % E(hsrc))

    toc_html = ""
    if len(toc) >= 2:
        toc_html = """      <nav class="c-toc" aria-label="この記事の目次">
        <p class="c-toc-h">CONTENTS　目次</p>
        <ol>
%s        </ol>
      </nav>
""" % "".join('          <li><a href="#%s">%s</a></li>\n' % (i, E(t)) for i, t in toc)

    faq_html = ""
    if faq:
        faq_html = """      <section class="c-faq">
        <div class="c-sh" style="margin-top:0"><span class="c-sh-en">FAQ</span><h2>よくある質問</h2></div>
%s      </section>
""" % "".join("""        <div class="c-faq-i">
          <p class="c-faq-q"><span>Q</span>%s</p>
          <div class="c-faq-a"><span>A</span><div>%s</div></div>
        </div>
""" % (E(q), ans) for q, ans in faq)

    cta = """      <aside class="c-cta" aria-label="勉強会とコースのご案内">
        <div class="c-cta-in">
          <p class="c-cta-en">LEARN WITH US</p>
          <p class="c-cta-t">記事で読んだ「型」を、実際の商談に当てはめてみませんか。</p>
          <p class="c-cta-p">Sales Academyでは、毎月の<b>月次定例勉強会</b>で1つのテーマを講師が解説し、参加者どうしで自分の商談に当てはめて考えます。じっくり身につけたい方には、テーマ別の<b>コース</b>もご用意しています。どちらもオンライン開催です。</p>
          <div class="c-cta-btns">
            <a class="c-cta-btn" href="%s">月次定例勉強会の詳細を見る ›</a>
            <a class="c-cta-btn c-cta-btn--sub" href="%s">コース一覧を見る ›</a>
          </div>
        </div>
      </aside>
""" % (E(CTA_URL % a["slug"]), E("../courses.html?utm_source=column&utm_medium=article&utm_campaign=" + a["slug"]))

    # 前後の記事（公開日順。下書きは除く。自分が下書きなら全体から）
    pool = series_of(a, arts) or sorted([x for x in arts if not x["draft"] or a["draft"]],
                                        key=lambda x: x["published"])
    i = [x["slug"] for x in pool].index(a["slug"])
    prev = pool[i - 1] if i > 0 else None
    nxt = pool[i + 1] if i + 1 < len(pool) else None
    pn = ""
    if prev or nxt:
        pn = '      <nav class="c-pn" aria-label="前後の記事">\n'
        if prev:
            pn += '        <a href="%s.html"><small>‹ PREV</small>%s</a>\n' % (prev["slug"], E(prev["title"]))
        if nxt:
            pn += '        <a class="nx" href="%s.html"><small>NEXT ›</small>%s</a>\n' % (nxt["slug"], E(nxt["title"]))
        pn += "      </nav>\n"

    # 関連記事: 同じカテゴリ → タグの重なりが多い順。最大3本
    others = [x for x in arts if x["slug"] != a["slug"] and (not x["draft"] or a["draft"])]
    same = [x for x in others if a["process"] and x["process"] == a["process"] and x["series"] == a["series"]] + \
           [x for x in others if x["category"] == a["category"] and not (a["process"] and x["process"] == a["process"])]
    rest = sorted((x for x in others if x not in same), key=lambda x: -len(set(x["tags"]) & set(a["tags"])))
    rel = (same + rest)[:3]
    rel_html = ""
    if rel:
        rel_html = """      <section>
        <div class="c-sh"><span class="c-sh-en">RELATED</span><h2>あわせて読みたい</h2></div>
        <ul class="c-rows">
%s        </ul>
      </section>
""" % "".join(row(x, False) for x in rel)

    ld = """<script type="application/ld+json">
{"@context":"https://schema.org","@type":"Article",
 "headline":%s,"description":%s,"url":%s,
 "datePublished":"%s","dateModified":"%s","inLanguage":"ja",
 "author":{"@type":"Person","name":"鶴田 槙人","jobTitle":"MARKEY CONSULTING 代表"},
 "publisher":{"@type":"Organization","name":"MARKEY CONSULTING"},
 "mainEntityOfPage":{"@type":"WebPage","@id":%s}}
</script>
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
 {"@type":"ListItem","position":1,"name":"Sales Academy","item":"%s"},
 {"@type":"ListItem","position":2,"name":"コラム","item":"%scolumn/"},
 {"@type":"ListItem","position":3,"name":%s}]}
</script>
""" % (jstr(a["title"]), jstr(a["description"]), jstr(url), a["published"], a["updated"], jstr(url),
       SITE, SITE, jstr(a["title"]))
    if faq:
        ld += """<script type="application/ld+json">
{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[%s]}
</script>
""" % ",".join('{"@type":"Question","name":%s,"acceptedAnswer":{"@type":"Answer","text":%s}}'
               % (jstr(q), jstr(re.sub(r"<[^>]+>", "", ans).strip())) for q, ans in faq)

    upd = ""
    if a["updated"] != a["published"]:
        upd = '<span>更新 <b>%s</b></span>' % a["updated"].replace("-", ".")

    main = """<main class="c-wrap">
  <nav class="c-crumb" aria-label="パンくず"><a href="../">Sales Academy</a> › <a href="./">コラム</a> › <span>%s</span></nav>
  <div class="c-grid">
    <article style="min-width:0">
      %s%s
      <h1 class="c-h1">%s</h1>
      <p class="c-lead">%s</p>
      <p class="c-info"><span>公開 <b>%s</b></span>%s<span>約<b>%d</b>分で読めます</span><span>対象 <b>%s</b></span></p>
      <div class="c-sup">
        <img src="../profile.jpg" alt="鶴田 槙人" width="52" height="52">
        <p><small>監修</small>鶴田 槙人（MARKEY CONSULTING 代表／Sales Academy 主催）</p>
      </div>
%s      <div class="c-bar"></div>
%s      <div class="art">
%s
      </div>
%s%s%s      <section class="c-author">
        <img src="../profile.jpg" alt="鶴田 槙人" width="84" height="84">
        <div>
          <p class="c-author-en">SUPERVISOR</p>
          <p class="c-author-n">鶴田 槙人<small>MARKEY CONSULTING 代表</small></p>
          <p class="c-author-p">上場企業の営業として全国10位（1,500人中）。エリアマネージャーを経て経営コンサルティングファームへ移り、法人向けのコンサルティングセールスで複数回の表彰を受ける。指導したセールスパーソンは1,000名超。「営業は鍛えることができる」をモットーに、Sales Academyを主催。</p>
        </div>
      </section>
      <p class="c-copy">本コラムの文章・図表の著作権は、MARKEY CONSULTINGに帰属します。無断での転載・複製・転用、生成AIへの入力・学習への利用、生成AIを使った書き換えや再配布は、お断りします。これらの行為を確認した場合は、法的措置を含めて対応します。</p>
%s%s    </article>
%s  </div>
</main>""" % (E(a["title"]), draft_badge(a), chip(a["category"]), E(a["title"]), E(a["description"]),
              a["published"].replace("-", "."), upd, a["min"], E(a["audience"]),
              hero, toc_html, body, series_block(a, arts) if a["no"] > 0 else "", faq_html, cta, pn, rel_html, side(arts, a["slug"]))

    js = """<script>
/* 表の「◎ ○ △」のセルを、押して選べるボタンにする */
document.querySelectorAll('.art td').forEach(function(td){
  if (td.textContent.trim() !== '◎ ○ △') { return; }
  td.className = 'chk'; td.textContent = '';
  ['◎','○','△'].forEach(function(k){
    var b = document.createElement('button'); b.type = 'button'; b.textContent = k;
    b.setAttribute('aria-label', k === '◎' ? 'いつもできている' : (k === '○' ? 'ときどき' : 'これから'));
    b.addEventListener('click', function(){
      var was = b.classList.contains('on');
      td.querySelectorAll('button').forEach(function(x){ x.classList.remove('on'); });
      if (!was) { b.classList.add('on'); }
    });
    td.appendChild(b);
  });
});
</script>"""
    return page(a["title"] + "｜Sales Academy コラム", a["description"], url, chromes, main,
                noindex=a["draft"], ld=ld, extra_js=js)


# ---------- 6. 一覧ページ ----------
def index_page(arts, chromes):
    url = SITE + "column/"
    pub = [a for a in arts if a["category"] != CAT_INTRO]

    intro_html = ""
    intro = [a for a in arts if a["category"] == CAT_INTRO]
    if intro:
        a = intro[0]
        intro_html = """    <a class="c-start" href="%s.html">
      <small>START HERE</small>
      <b>%s%s</b>
      <span>コラムは、営業の流れに沿って分けています。最初にこの記事を読むと、全体がつかめます。 ›</span>
    </a>
""" % (a["slug"], draft_badge(a), E(a["title"]))

    btns = "".join('      <a href="#%s">%s（%d）</a>\n' % (CAT_KEY[n], E(n), len([a for a in pub if a["category"] == n]))
                   for n, _, _ in CATS)

    latest = "".join(row(a, False) for a in arts[:10])
    if not latest:
        latest = '        <li class="c-none">記事はまだありません。</li>\n'

    secs = ""
    for n, en, desc in CATS:
        items = [a for a in pub if a["category"] == n]
        lis = "".join(row(a) for a in items) if items else '      <li class="c-none">準備中です。</li>\n'
        secs += """    <section class="c-catsec" id="%s">
      <div class="c-sh"><span class="c-sh-en">%s</span><h2>%s</h2></div>
      <p class="c-catdesc">%s</p>
      <ul class="c-rows">
%s      </ul>
    </section>
""" % (CAT_KEY[n], en, E(n), E(desc), lis)

    main = """<main class="c-wrap">
  <nav class="c-crumb" aria-label="パンくず"><a href="../">Sales Academy</a> › <span>コラム</span></nav>
  <div class="c-grid">
    <div style="min-width:0">
    <div class="c-hero">
      <p class="c-hero-en">SALES ACADEMY COLUMN</p>
      <h1>Sales Academy コラム</h1>
      <p>営業の「型」を、つまずきやすい場面ごとに解説しています。業種を問わず、明日の商談で試せることを1つ持ち帰れる内容です。全文無料・登録不要です。</p>
    </div>
%s
    <section>
      <div class="c-sh"><span class="c-sh-en">LATEST</span><h2>新着コラム</h2></div>
      <ul class="c-rows">
%s      </ul>
    </section>
    <section>
      <div class="c-sh"><span class="c-sh-en">CATEGORY</span><h2>内容別に探す</h2></div>
      <nav class="c-jump" aria-label="カテゴリへ移動">
%s      </nav>
    </section>
%s    <p class="c-copy">当コラムの文章・図表の著作権は、MARKEY CONSULTINGに帰属します。無断での転載・複製・転用、生成AIへの入力・学習への利用、生成AIを使った書き換えや再配布は、お断りします。これらの行為を確認した場合は、法的措置を含めて対応します。</p>
    </div>
%s  </div>
</main>""" % (intro_html, latest, btns, secs, side(arts))

    js = """<script>
document.querySelectorAll('.c-filter button').forEach(function(b){
  b.addEventListener('click', function(){
    var c = b.getAttribute('data-c');
    document.querySelectorAll('.c-filter button').forEach(function(x){ x.classList.toggle('on', x === b); });
    document.querySelectorAll('#c-latest li[data-c]').forEach(function(li){
      li.style.display = (c === 'all' || li.getAttribute('data-c') === c) ? '' : 'none';
    });
  });
});
</script>"""

    ld = """<script type="application/ld+json">
{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
 {"@type":"ListItem","position":1,"name":"Sales Academy","item":"%s"},
 {"@type":"ListItem","position":2,"name":"コラム","item":"%scolumn/"}]}
</script>
""" % (SITE, SITE)

    return page("コラム｜Sales Academy by MARKEY CONSULTING",
                "営業の「型」を、つまずきやすい場面ごとに解説するSales Academyのコラム。ターゲット選び、信頼づくり、ヒアリング、提案、クロージングまで、業種を問わず使える営業の考え方をまとめています。",
                url, chromes, main, ld=ld, og_type="website", extra_js=js)


# ---------- 7. 実行 ----------
def main():
    chromes = chrome()
    if not os.path.isdir(SRC):
        die("原稿フォルダがありません: " + SRC)
    arts = []
    for f in sorted(x for x in os.listdir(SRC) if x.endswith(".md") and not x.startswith("_")):
        a = parse(os.path.join(SRC, f))
        a["min"] = minutes(a["body"])
        arts.append(a)
    arts.sort(key=lambda a: (a["published"], -a["no"]), reverse=True)

    for a in arts:
        write(os.path.join(COL, a["slug"] + ".html"), article_page(a, arts, chromes))
        print("  記事:", a["slug"] + ".html", "（下書き）" if a["draft"] else "", a["min"], "分")
    write(os.path.join(COL, "index.html"), index_page(arts, chromes))
    print("  一覧: sales-academy/column/index.html　記事", len(arts), "本")


if __name__ == "__main__":
    main()
