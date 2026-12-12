#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""鶴田 槙人 プロフィールページ（profile.html）を about.html の枠を使って作る。
  python3 toryumon/tools/make_profile.py
中身（文章・数字）はこのファイルの MAIN を直す。数字は鶴田本人に確認済みのものだけ。"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[2]
URL = "https://markey-consulting.com/profile.html"
TITLE = "鶴田 槙人（つるた まきと）代表プロフィール｜MARKEY CONSULTING"
DESC = ("MARKEY CONSULTING代表・住宅営業登竜門 監修者、鶴田 槙人のプロフィール。住宅営業で6年間累計102棟、全国256店舗中 年間受注伸長率1位、"
        "エリアマネージャーとして支店年間196棟。経営コンサルティング会社では法人営業で複数回表彰。1回100名以上・延べ1,000名超の営業研修合宿を企画・運営。"
        "独立前後で50社以上の企業を支援。")

LD = {
    "@context": "https://schema.org",
    "@graph": [
        {"@type": "ProfilePage", "@id": URL + "#page", "url": URL, "name": "鶴田 槙人 プロフィール",
         "isPartOf": {"@id": "https://markey-consulting.com/#website"},
         "mainEntity": {"@id": "https://markey-consulting.com/#person"}},
        {"@type": "Person", "@id": "https://markey-consulting.com/#person", "name": "鶴田 槙人",
         "alternateName": ["つるた まきと", "Makito Tsuruta"], "jobTitle": "代表", "url": URL,
         "image": "https://markey-consulting.com/assets/profile_ai.jpg",
         "worksFor": {"@id": "https://markey-consulting.com/#org"},
         "sameAs": ["https://x.com/makixx999"],
         "description": "MARKEY CONSULTING代表。住宅営業で6年間累計102棟を受注し、店長として全国256店舗中 年間受注伸長率1位。エリアマネージャーとして支店年間196棟。経営コンサルティング会社で約5年、法人営業で複数回表彰。1回100名以上・延べ1,000名超の営業研修合宿を企画・運営。独立前後で50社以上を支援。住宅営業登竜門の創設者・監修者。",
         "knowsAbout": ["住宅営業", "法人営業", "営業研修", "営業マネジメント", "営業人材育成", "SPIN営業", "住宅会社の経営", "住宅販売戦略"]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "MARKEY CONSULTING", "item": "https://markey-consulting.com/"},
            {"@type": "ListItem", "position": 2, "name": "鶴田 槙人 プロフィール", "item": URL}]},
    ],
}

NAVY, GOLD = "#101F38", "#C9A86A"


def num(n, unit, label):
    return ('<li class="pf-n"><p class="v"><span>%s</span><small>%s</small></p><p class="l">%s</p></li>' % (n, unit, label))


MAIN = """
<div id="pf-back" class="pf-back" hidden><a href="#" id="pf-back-a">← 戻る</a></div>
<main class="pf">
  <section class="pf-lead">
    <div class="pf-photo"><img src="assets/profile_ai.jpg" alt="鶴田 槙人" width="600" height="600"><p><span>MARKEY CONSULTING 代表</span>鶴田 槙人</p></div>
    <div class="pf-tx">
      <p class="pf-en">PROFILE</p>
      <h2>現場を知り、経営を理解し、<br>成長の道筋を描く。</h2>
      <p class="pf-sub">住宅営業の現場から店舗経営、エリアマネジメント、<br>そして経営コンサルティングへ。</p>
      <p>住宅業界の最前線で営業・組織運営に携わり、その後、経営コンサルタントとしてさまざまな企業の成長を支援してきました。</p>
      <p>現場で何が起きているのか。お客様は何を求めているのか。事業を成長させるために、何を変えるべきなのか。現場と経営の両方を知る立場から、課題の本質を見極め、戦略の立案から実行まで一貫して取り組んでいます。</p>
    </div>
  </section>

  <section class="pf-nums">
    <h2><span class="pf-en2">CAREER</span>主な実績</h2>
    <ul>
      %s
    </ul>
    <p class="pf-note">※住宅会社での数字は在籍時のもの。支援社数は独立前後の合計です。</p>
  </section>

  <section class="pf-tl">
    <div class="pf-item">
      <h3>大手住宅会社</h3>
      <p class="pf-role">住宅営業・店舗責任者・エリアマネージャー</p>
      <p>住宅営業としてキャリアをスタート。26カ月連続受注を達成し、住宅営業時代の6年間で累計102棟を受注。</p>
      <p>店舗責任者として、年間受注棟数を13棟から45棟へ拡大し、全国256店舗の中で年間受注伸長率1位を達成。29歳でエリアマネージャーに就任し、5店舗・約50名の組織を統括。支店で年間196棟を受注。営業だけでなく、施工・設計・利益管理・人材育成など、事業運営全体に携わる。</p>
    </div>
    <div class="pf-item">
      <h3>株式会社リブ・コンサルティング</h3>
      <p class="pf-role">Associate Manager</p>
      <p>約5年間、経営コンサルタントとして住宅・不動産業界を中心に、経営戦略、マーケティング、営業改革、組織づくりなどを支援。法人営業で複数回の表彰を受ける。</p>
      <p>業界を越えて、SaaS事業の商品開発や市場参入、営業拡大などにも携わる。</p>
    </div>
    <div class="pf-item">
      <h3>営業研修・人材育成</h3>
      <p class="pf-role">研修企画・運営／セミナー登壇</p>
      <p>全国から1回100名以上の営業が集まる3日間の営業研修合宿を、企画から運営まで担当。延べ参加者は1,000名を超える。経営者向けのセミナーにも登壇。</p>
      <div class="pf-img"><img src="assets/boss_seminar.jpg" alt="研修・セミナーで登壇する鶴田 槙人" loading="lazy"></div>
    </div>
    <div class="pf-item gold">
      <h3>MARKEY CONSULTING</h3>
      <p class="pf-role">代表</p>
      <p>2024年5月に設立。独立前後を合わせ、50社以上の企業を支援。課題の把握から戦略の設計、実行まで、代表自らがプロジェクト全体を統括する。</p>
      <p>住宅営業の教育メディア「住宅営業登竜門」と動画講座、業界を問わず営業を学ぶ「SALES ACADEMY」、住宅市場レポート、AI×経営の事業「NoBASE AI」を運営。</p>
    </div>
  </section>

  <section class="pf-go">
    <p class="pf-en">NEXT</p>
    <h2>目的に合わせて、ご覧ください</h2>
    <div class="pf-cards">
      <a href="toryumon/"><span class="k">住宅営業を学びたい方へ</span><span class="t">住宅営業登竜門</span><span class="d">トップセールスの「型」が学べるコラムと動画講座。</span><span class="b">登竜門を見る ›</span></a>
      <a href="index.html#contact"><span class="k">住宅会社・工務店の経営者様へ</span><span class="t">MARKEY CONSULTING</span><span class="d">受注拡大、営業組織の改革、事業成長のご相談。</span><span class="b">経営の相談をする ›</span></a>
      <a href="sales-academy/"><span class="k">業界を問わず営業を学びたい方へ</span><span class="t">SALES ACADEMY</span><span class="d">売り込まずに売れるSPIN営業を、勉強会とコースで。</span><span class="b">SALES ACADEMYを見る ›</span></a>
    </div>
    <p class="pf-x"><a href="https://x.com/makixx999" target="_blank" rel="noopener">X（@makixx999） ›</a></p>
  </section>
</main>
<script>
(function(){
  var M = {toryumon:["住宅営業登竜門に戻る","toryumon/"], column:["コラムに戻る","toryumon/column/"], markey:["MARKEY CONSULTINGに戻る","index.html#profile"], sa:["SALES ACADEMYに戻る","sales-academy/"]};
  var f = (location.search.match(/[?&]from=([a-z]+)/) || [])[1], bar = document.getElementById("pf-back"), a = document.getElementById("pf-back-a");
  var ref = document.referrer, same = ref && ref.indexOf(location.origin) === 0;
  if (f && M[f]) { a.textContent = "← " + M[f][0]; a.href = (f === "column" && same) ? ref : M[f][1]; bar.hidden = false; }
  else if (same) { a.textContent = "← 前のページに戻る"; a.href = ref; a.addEventListener("click", function(e){ e.preventDefault(); history.back(); }); bar.hidden = false; }
})();
</script>
""" % "\n      ".join([
    num("102", "棟", "住宅営業時代<br>6年間の累計受注棟数"),
    num("1", "位", "全国256店舗中<br>店舗年間受注伸長率"),
    num("196", "棟", "エリアマネージャー時代<br>支店で年間196棟を受注"),
    num("50", "社以上", "住宅経営コンサルティングの<br>支援実績（独立前後の合計）"),
    num("複数回", "", "経営コンサルティング会社で<br>法人営業の表彰"),
    num("1,000", "名超", "営業研修合宿の<br>延べ参加者（1回100名以上）"),
])

CSS = """<style>
.pf-back{background:#0B1630;border-bottom:1px solid rgba(201,168,106,.35)}
.pf-back a{display:block;max-width:1100px;margin:0 auto;padding:12px 24px;color:#F3DFAE;font-weight:700;font-size:15px;text-decoration:none}
.pf{max-width:1100px;margin:0 auto;padding:56px 24px 96px;color:#101F38}
.pf h2{margin:8px 0 0;font-weight:900;font-size:clamp(24px,3vw,36px);line-height:1.45}
.pf p{font-size:17px;line-height:2.05;font-weight:500}
.pf-en{margin:0;font-family:'Archivo',sans-serif;font-stretch:125%;font-weight:800;font-size:15px!important;letter-spacing:.14em;color:#C9A86A}
.pf-lead{display:flex;flex-wrap:wrap;gap:40px;align-items:flex-start}
.pf-photo{position:relative;flex:0 0 360px;max-width:100%;border-bottom:4px solid #C9A86A}
.pf-photo img{display:block;width:100%;height:auto}
.pf-photo p{position:absolute;left:0;right:0;bottom:0;margin:0;padding:40px 20px 16px;background:linear-gradient(transparent,rgba(16,31,56,.92));color:#FFF;font-size:26px!important;font-weight:900;line-height:1.4!important}
.pf-photo p span{display:block;margin-bottom:4px;font-size:12px;font-weight:700;line-height:1.6;color:#C9A86A;letter-spacing:.04em;word-break:normal}
.pf-tx{flex:1 1 420px;min-width:0}
.pf-nums{margin-top:72px}
.pf-nums ul{list-style:none;margin:24px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:14px}
.pf-n{background:#101F38;color:#FFF;padding:24px 24px 26px}
.pf-n .v{margin:0;line-height:1.1!important}
.pf-n .v span{font-family:'Archivo',sans-serif;font-weight:800;font-size:46px}
.pf-n .v small{margin-left:4px;font-size:18px;font-weight:900}
.pf-n .l{margin:10px 0 0;font-size:14px!important;line-height:1.7!important;color:#DCE2EA}
.pf-note{margin-top:10px;font-size:13px!important;color:#6B7280}
.pf-sub{margin-top:16px!important;font-size:19px!important;font-weight:900!important;line-height:1.8!important}
.pf-en2{font-family:'Archivo',sans-serif;font-stretch:112%;font-weight:800;color:#145BCE;margin-right:14px}
.pf-tl{margin-top:64px}
.pf-item{position:relative;padding:0 0 36px 34px;border-left:2px solid #DCE2EA;margin-left:6px}
.pf-item::before{content:"";position:absolute;left:-8px;top:6px;width:14px;height:14px;background:#145BCE}
.pf-item.gold::before{background:#C9A86A}
.pf-item h3{margin:0;font-size:22px;font-weight:900;line-height:1.5}
.pf-item .pf-role{margin:2px 0 6px;font-size:14px!important;font-weight:700;color:#145BCE;line-height:1.6!important}
.pf-item.gold .pf-role{color:#A8853F}
.pf-item p{margin:8px 0 0;font-size:16px}
.pf-img{margin:20px 0 4px;max-width:460px}
.pf-img img{display:block;width:100%;height:auto}
.pf-go{margin-top:80px;background:#101F38;color:#FFF;padding:40px clamp(20px,4vw,48px) 44px;border-top:4px solid #C9A86A}
.pf-go h2{color:#FFF}
.pf-cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin-top:26px}
.pf-cards a{display:flex;flex-direction:column;background:#FFF;color:#101F38;text-decoration:none;padding:22px 22px 20px;border-top:4px solid #C9A86A}
.pf-cards a:hover{box-shadow:0 10px 26px rgba(0,0,0,.25)}
.pf-cards .k{font-size:13px;font-weight:700;color:#8A6A2E}
.pf-cards .t{margin-top:6px;font-size:21px;font-weight:900}
.pf-cards .d{margin-top:8px;font-size:14px;line-height:1.8;flex:1}
.pf-cards .b{margin-top:14px;font-size:14px;font-weight:900;color:#145BCE}
.pf-x{margin-top:22px!important;text-align:center}
.pf-x a{color:#F3DFAE;font-weight:700;font-size:15px}
@media (max-width:700px){.pf-photo{flex-basis:100%}.pf p{font-size:16px}.pf-n .v span{font-size:38px}}
</style>
"""


def main():
    src = (ROOT / "about.html").read_bytes().decode("utf-8")
    crlf = "\r\n" in src
    t = src.replace("\r\n", "\n")
    t = re.sub(r"<title>.*?</title>", "<title>%s</title>" % TITLE, t, 1)
    t = t.replace('href="https://markey-consulting.com/about.html"', 'href="%s"' % URL)
    t = t.replace('content="https://markey-consulting.com/about.html"', 'content="%s"' % URL)
    t = re.sub(r'(<meta property="og:title" content=")[^"]*', r"\g<1>" + TITLE, t, 1)
    t = re.sub(r'<meta property="og:type" content="[^"]*">', '<meta property="og:type" content="profile">', t, 1)
    t = re.sub(r'(<meta name="description" content=")[^"]*', r"\g<1>" + DESC, t, 1)
    t = re.sub(r'<script type="application/ld\+json">.*?</script>', "", t, flags=re.S)
    t = t.replace("</head>", '<script type="application/ld+json">%s</script>\n%s</head>' % (json.dumps(LD, ensure_ascii=False), CSS), 1)
    t = re.sub(r'(<p style="margin: 0; font-family: \'Archivo\'[^>]*>)ABOUT(</p>)', r"\1PROFILE\2", t, 1)
    t = re.sub(r'(<h1 [^>]*>)運営者情報(</h1>)', r"\1代表プロフィール\2", t, 1)
    t = re.sub(r"<main .*?</main>", lambda m: MAIN.strip(), t, 1, flags=re.S)
    if crlf:
        t = t.replace("\n", "\r\n")
    (ROOT / "profile.html").write_bytes(t.encode("utf-8"))
    print("  profile.html を作りました")


if __name__ == "__main__":
    main()
