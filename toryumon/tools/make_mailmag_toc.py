# メルマガ目次画像（toc-01.png〜）を原稿CSVから作る。使い方: python make_mailmag_toc.py [号数…]
# 要: pip install playwright pillow / playwright install chromium（Noto Sans CJK JP フォント）
import csv,sys,html
from playwright.sync_api import sync_playwright
import os
CSV=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','メルマガ原稿','原稿_全50号.csv')
rows=list(csv.reader(open(CSV,encoding='utf-8-sig')))[1:]
def title(b):
    i=b.index('② 住宅営業コラム\n'); return b[i:].split('\n')[1]
CSS="""*{margin:0;padding:0;box-sizing:border-box}body{width:600px;font-family:'Noto Sans CJK JP';background:#fff}
.w{border:1px solid #1B2540}.hd{background:#1B2540;padding:26px 30px 22px;border-bottom:5px solid #B8143A}
.en{color:#C9A96E;font-size:12px;letter-spacing:.28em;font-weight:700}.h{color:#fff;font-size:30px;font-weight:900;margin:8px 0 6px}
.sub{color:#d8dbe4;font-size:13.5px;line-height:1.6}.no{display:inline-block;background:#C9A96E;color:#1B2540;font-weight:900;font-size:13px;padding:2px 10px;margin-left:10px;vertical-align:5px;border-radius:2px}
.bd{background:#F6F2EA;padding:6px 26px}.it{display:flex;align-items:center;padding:16px 0;border-bottom:1px dashed #c8bfae}.it:last-child{border:0}
.n{flex:0 0 46px;height:46px;border-radius:50%;background:#B8143A;color:#fff;font-size:22px;font-weight:900;display:flex;align-items:center;justify-content:center;margin-right:18px}
.tg{display:inline-block;color:#fff;font-size:12px;font-weight:700;padding:2px 9px;margin-bottom:5px}.tn{background:#1B2540}.tg2{background:#8A7550}.tr{background:#B8143A}
.t{color:#1B2540;font-size:19px;font-weight:900;line-height:1.35}.d{color:#666;font-size:12.5px;margin-top:3px}"""
def page(no,t):
    items=[("1","tn","毎週チェック","住宅市場レポート","受注動向・金利・制度など、市場の最新の動き"),
           ("2","tr","今週のテーマ",t,"住宅営業コラム ｜ 明日から使える考え方"),
           ("3","tg2","お知らせ","セールス診断（1分・無料）ほか","動画講座・セミナーのご案内も")]
    li="".join(f'<div class="it"><div class="n">{n}</div><div><span class="tg {c}">{g}</span><div class="t">{html.escape(a)}</div><div class="d">{d}</div></div></div>' for n,c,g,a,d in items)
    return f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="w"><div class="hd"><div class="en">JUTAKU EIGYO TORYUMON ｜ 住宅営業登竜門</div><div class="h">今週のお届け内容<span class="no">第{no}号</span></div><div class="sub">住宅営業の現場ですぐに使える考え方を、毎週1回お届けしています。</div></div><div class="bd">{li}</div></div></body></html>'
nos=sys.argv[1:] or [r[0] for r in rows]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':600,'height':400},device_scale_factor=2)
    for r in rows:
        if r[0] not in nos: continue
        pg.set_content(page(r[0],title(r[2]))); pg.wait_for_timeout(50)
        pg.locator('.w').screenshot(path=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','mailmag',f'toc-{int(r[0]):02d}.png'))
    b.close()
# ファイルを軽くする（128色に減色）
from PIL import Image
import glob
for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','assets','mailmag','toc-*.png')):
    Image.open(f).convert('RGB').quantize(colors=128,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).save(f)
