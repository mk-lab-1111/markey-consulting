# MARKEY本体のページに、スマホ用の余白（文章の幅を広げる）を入れる。何度実行しても同じ結果になる。
# 使い方：python3 tools/apply_sp_width.py （ページを新しく作った・直したあとに）
import re
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
PAGES = [p for p in sorted(ROOT.glob("*.html")) if 'class="mk-nav"' in p.read_text(encoding="utf-8")]
outer, card = set(), set()
for p in PAGES:
    for tag, st in re.findall(r'<(\w+)[^>]*? style="([^"]*)"', p.read_text(encoding="utf-8")):
        m = re.search(r'(?:^|; ?)(padding: [^;"]+)', st)
        if not m or tag in ("a", "button", "nav"): continue
        v = m[1]; n = [int(x) for x in re.findall(r'(\d+)(?:px)?(?= |$)', v[9:])]
        if tag == "section" or v.endswith(" 0"): continue
        if "clamp" in v:
            card.add(v); continue
        if not n: continue
        t, r = n[0], n[1] if len(n) > 1 else n[0]; l = n[3] if len(n) > 3 else r
        if r == 40 and l == 40 and len(n) > 1: outer.add(v)
        elif r >= 20 and l >= 20 and t >= 18: card.add(v)
def sel(vs): return ",".join(f'[style*="{v}"]' for v in sorted(vs))
CSS = f'''<style id="mk-sp-width">@media (max-width:600px){{
{sel(outer)}{{padding-left:20px!important;padding-right:20px!important}}
{sel(card)}{{padding-left:18px!important;padding-right:18px!important}}
p,li,summary,li span,p span{{text-wrap:wrap!important}}
section li,section p,section li span,section h3{{word-break:normal!important;overflow-wrap:break-word!important;line-break:strict}}
#themes li{{gap:12px!important;padding-left:16px!important;padding-right:6px!important}}#themes li>span:first-child{{font-size:26px!important;line-height:1.3!important}}
}}</style>'''
for p in PAGES:
    s = p.read_text(encoding="utf-8")
    s = re.sub(r'<style id="mk-sp-width">.*?</style>\n?', '', s, flags=re.S)
    s = s.replace("</head>", CSS + "\n</head>", 1)
    p.write_bytes(s.encode("utf-8"))
print(len(PAGES), "ページ", sorted(outer), sorted(card))
