#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
「ハウスメーカー受注速報」一覧ページを作る（毎月更新）
  python3 toryumon/tools/build_juchu.py   → toryumon/juchu/index.html

毎月の更新：tools/juchu_data.json の months・v・cum・prev・extra・updated を直して実行する。
・数字は各社の公式発表だけを使う。確認できない数字は null（「—」と表示）。推測で埋めない
・URLは毎月変えない（評価を1ページに積み上げるため）
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_column as bc  # noqa: E402

E = bc.html.escape
HERE = os.path.dirname(os.path.abspath(__file__))
URL = "https://markey-consulting.com/toryumon/juchu/"
D = json.loads(bc.read(os.path.join(HERE, "juchu_data.json")))
CO = D["companies"]
Y, M = (int(x) for x in D["months"][-1].split("-"))
YM = "%d年%d月" % (Y, M)
MON = [int(x.split("-")[1]) for x in D["months"]]
UPD = "%d年%d月%d日" % tuple(int(x) for x in D["updated"].split("-"))


def sn(c):
    return c.get("short", c["name"])


def pct(n):
    if n is None:
        return "—"
    return "±0％" if n == 0 else ("+%d％" % n if n > 0 else "−%d％" % -n)


def word(n):
    return "前年並み" if n == 0 else ("%d％増" % n if n > 0 else "%d％減" % -n)


def cls(n):
    if n is None or n == 0:
        return "z"
    return ("u2" if n >= 10 else "u1") if n > 0 else ("d2" if n <= -10 else "d1")


def two(c):
    return None if c["v"][-1] is None or c.get("prev") is None else int((100 + c["v"][-1]) * (100 + c["prev"]) / 100.0 + 0.5) - 100


KNOWN = [c for c in CO if c["v"][-1] is not None]
RANK = sorted(KNOWN, key=lambda c: -c["v"][-1])
UP = [c for c in RANK if c["v"][-1] > 0]
DN = [c for c in RANK if c["v"][-1] < 0]
FL = [c for c in RANK if c["v"][-1] == 0]
CUP = [c for c in CO if c["cum"] is not None and c["cum"] > 0]

TITLE = "【%s】ハウスメーカー受注速報一覧｜大手%d社の前年同月比を毎月更新" % (YM, len(CO))
DESC = ("ハウスメーカー大手%d社の%sの受注速報を一覧にしました。前年同月を上回ったのは%s。"
        "積水ハウス・大和ハウス・住友林業・三井ホームなどの直近6か月の推移と累計を、各社の公式発表をもとに毎月更新しています。"
        % (len(CO), YM, "%d社" % len(UP) if UP else "ありませんでした"))

ANSWER = ("%sの受注速報（金額・前年同月比）は、公式の数字を確認できた大手%d社のうち、増加が<b>%d社</b>（%s）、減少が<b>%d社</b>でした%s。"
          "もっとも伸びたのは%sの%s、もっとも減ったのは%sの%sです。"
          % (YM, len(KNOWN), len(UP), "・".join(sn(c) for c in UP), len(DN), "（前年並み%d社）" % len(FL) if FL else "",
             sn(RANK[0]), word(RANK[0]["v"][-1]), sn(RANK[-1]), word(RANK[-1]["v"][-1])))

FAQ = [
    ("ハウスメーカーの受注速報は、いつ発表されますか？",
     "多くの会社が、翌月の上旬から中旬に公式サイトで発表します。たとえば2026年11月分は、パナソニック ホームズが12月7日、大和ハウス工業が12月9日、積水化学工業・タマホーム・日本ハウスホールディングスが12月10日、三井ホームが12月15日でした。このページは、各社の発表がそろう毎月中旬以降に更新します。"),
    ("受注速報の「前年同月比」は、何を表していますか？",
     "1年前の同じ月に比べて、受注した金額がどれだけ増えたか・減ったかを表します。受注した棟数や、会社の規模を表す数字ではありません。1棟あたりの金額が上がると、棟数が減っていても、金額の前年同月比は増えることがあります。"),
    ("%sの受注が増えたハウスメーカーはどこですか？" % YM,
     "公式の数字を確認できた%d社では、%sです。" % (len(KNOWN), "、".join("%s（%s）" % (sn(c), word(c["v"][-1])) for c in UP) or "該当する会社はありません")),
    ("一条工務店やアイ工務店の受注速報は、載っていませんか？",
     "このページには、毎月の受注速報を公式に発表していて、その数字を確認できた会社だけを載せています。一条工務店とアイ工務店は、月次の受注速報の公式発表を確認できていないため、載せていません。"),
    ("会社どうしの数字を、そのまま比べてもよいですか？",
     "目安として見てください。会社によって、戸建だけの数字か、集合住宅を含む数字か、子会社を含むかが違います。累計が始まる月も違います。また、どの会社も速報値のため、あとで確定した数字と変わることがあります。"),
]

CSS = """
  .jc-hero { background: #0B1B45; color: #FFFFFF; }
  .jc-hero .in { max-width: 980px; margin: 0 auto; padding: 44px 24px 38px; }
  .jc-crumb { font-size: 12px; color: #B9C4DE; }
  .jc-crumb a { color: #DCE3F2; }
  .jc-hero h1 { margin-top: 12px; font-family: 'Shippori Mincho', serif; font-size: 33px; line-height: 1.5; word-break: normal; }
  .jc-hero h1 b { color: #F0CB6A; }
  .jc-hero h1 .nb { display: inline-block; }
  .jc-hero .ld { margin-top: 12px; font-size: 15px; line-height: 1.95; color: #DCE3F2; }
  .jc-hero .up { margin-top: 14px; font-size: 13px; font-weight: 700; color: #F0CB6A; }
  .jc-band { height: 6px; background: #C2273F; }
  .jc { max-width: 980px; margin: 0 auto; padding: 28px 24px 0; }
  .jc-ans { background: #FFFFFF; border-left: 6px solid #C2273F; padding: 20px 24px; }
  .jc-ans .l { font-size: 13px; font-weight: 700; color: #C2273F; }
  .jc-ans p { margin-top: 6px; font-size: 16px; line-height: 1.95; }
  .jc h2 { margin-top: 44px; font-size: 23px; line-height: 1.5; color: #0B1B45; border-bottom: 2px solid #0B1B45; padding-bottom: 8px; word-break: normal; }
  .jc h3 { margin-top: 26px; font-size: 18px; line-height: 1.5; color: #0B1B45; word-break: normal; }
  .jc p.t { margin-top: 12px; font-size: 15px; line-height: 1.95; }
  .jc a.in, .jc p.t a { color: #C2273F; text-decoration: underline; }
  .jc-tb { margin-top: 16px; overflow-x: auto; -webkit-overflow-scrolling: touch; background: #FFFFFF; }
  .jc-tb table { width: 100%; min-width: 680px; border-collapse: collapse; font-size: 14px; }
  .jc-tb th, .jc-tb td { border: 1px solid #DDD6C4; padding: 10px 8px; text-align: center; white-space: nowrap; }
  .jc-tb thead th { background: #0B1B45; color: #FFFFFF; font-size: 13px; line-height: 1.5; }
  .jc-tb tbody th { position: sticky; left: 0; background: #F5F2EA; text-align: left; font-weight: 700; line-height: 1.45; white-space: normal; min-width: 128px; }
  .jc-tb tbody th a { color: #0B1B45; text-decoration: underline; text-underline-offset: 3px; }
  .jc-tb tbody th small { display: block; font-size: 11px; font-weight: 500; color: #6B6B6B; }
  .jc-tb td { font-weight: 700; font-variant-numeric: tabular-nums; }
  .jc-tb td.now { font-size: 16px; font-weight: 900; }
  .jc-tb .u2 { background: #D5E6F5; color: #0E4A7B; } .jc-tb .u1 { background: #EDF4FA; color: #0E4A7B; }
  .jc-tb .d1 { background: #FCEFF1; color: #A81F34; } .jc-tb .d2 { background: #F6D3D8; color: #8E1528; }
  .jc-tb .z { background: #FFFFFF; color: #444444; }
  .jc-tb.sm table { min-width: 0; } .jc-tb.sm th, .jc-tb.sm td { white-space: normal; }
  .jc-n { margin-top: 10px; font-size: 12px; line-height: 1.85; color: #6B6B6B; }
  .jc-n a { text-decoration: underline; }
  .jc-co { background: #FFFFFF; border-top: 3px solid #0B1B45; padding: 18px 22px 20px; margin-top: 16px; scroll-margin-top: 90px; }
  .jc-co h3 { margin-top: 0; }
  .jc-co p { margin-top: 8px; font-size: 15px; line-height: 1.9; }
  .jc-co .s { font-size: 13px; } .jc-co .s a { color: #C2273F; text-decoration: underline; }
  .jc ul.k { margin: 12px 0 0; padding-left: 1.2em; list-style: disc; }
  .jc ul.k li { font-size: 15px; line-height: 1.9; margin-top: 6px; }
  .jc ul.k a { color: #C2273F; text-decoration: underline; }
  .jc dt { margin-top: 18px; font-size: 16px; font-weight: 700; color: #0B1B45; line-height: 1.6; }
  .jc dt::before { content: "Q. "; color: #C2273F; }
  .jc dd { margin: 6px 0 0; font-size: 15px; line-height: 1.9; }
  .jc-mid { margin-top: 30px; border-left: 5px solid #C9A24B; background: #F6F3EA; padding: 20px 20px 18px; }
  .jc-mid.sub { margin-top: 12px; border-left-color: #C2273F; background: #F4F6FB; }
  .jc-mid .h { font-size: 16px; font-weight: 800; line-height: 1.6; color: #0B1B45; margin: 0; }
  .jc-mid p { margin: 6px 0 0; font-size: 14px; line-height: 1.85; }
  .jc-mid .l { display: flex; flex-wrap: wrap; gap: 8px 22px; margin-top: 10px; }
  .jc-mid a { font-weight: 700; color: #C2273F; text-decoration: underline; padding: 6px 0; }
  .jc-cta { margin-top: 44px; background: #0B1B45; color: #FFFFFF; padding: 30px 26px; }
  .jc-cta .h { font-family: 'Shippori Mincho', serif; font-size: 22px; font-weight: 800; line-height: 1.6; color: #F0CB6A; }
  .jc-cta p { margin-top: 10px; font-size: 14px; line-height: 1.95; color: #DCE3F2; }
  .jc-cta a.b1 { display: block; margin-top: 18px; background: #C2273F; color: #FFFFFF; text-align: center; font-size: 16px; font-weight: 700; padding: 16px; }
  .jc-cta a.b2 { display: block; margin-top: 12px; text-align: center; font-size: 14px; font-weight: 700; color: #F0CB6A; }
  @media (max-width: 760px) {
    .jc-hero .in { padding: 28px 16px 26px; } .jc-hero h1 { font-size: 23px; }
    .jc { padding: 18px 14px 0; } .jc-ans { padding: 16px 16px; } .jc-ans p { font-size: 15px; }
    .jc h2 { font-size: 19px; margin-top: 36px; } .jc-co { padding: 16px 16px 18px; }
    .jc-tb tbody th { min-width: 108px; max-width: 124px; font-size: 13px; }
  }
"""


def main():
    css, head_html, foot_html = bc.chrome()
    fix = lambda s: s.replace('href="./"', 'href="../column/"').replace('href="./#', 'href="../column/#').replace('href="framework-intro.html"', 'href="../column/framework-intro.html"')
    head_html, foot_html = fix(head_html), fix(foot_html)

    rows = "".join(
        '<tr><th scope="row"><a href="#%s">%s</a><small>%s</small></th>%s<td class="%s">%s<br><small style="font-weight:500">%s〜</small></td></tr>'
        % (c["id"], E(sn(c)), E(c["seg"]),
           "".join('<td class="%s%s">%s</td>' % (cls(n), " now" if i == 0 else "", pct(n)) for i, n in enumerate(reversed(c["v"]))),
           cls(c["cum"]), pct(c["cum"]), c["cumfrom"]) for c in RANK)
    heads = "".join("<th scope=\"col\">%s%d月</th>" % ("%d年<br>" % Y if i == 0 else "", m) for i, m in enumerate(reversed(MON)))

    t2 = [c for c in RANK if two(c) is not None]
    t2.sort(key=lambda c: -two(c))
    rows2 = "".join('<tr><th scope="row">%s</th><td class="%s">%s</td><td class="%s">%s</td><td class="%s now">約%s</td></tr>'
                    % (E(sn(c)), cls(c["prev"]), pct(c["prev"]), cls(c["v"][-1]), pct(c["v"][-1]), cls(two(c)), pct(two(c))) for c in t2)
    t2up = [c for c in t2 if two(c) > 0]

    cos = ""
    for c in CO:
        n, p = c["v"][-1], c["v"][-2]
        if n is None:
            s = "%sの数字は、公式の発表を確認できていません。" % YM
        else:
            s = "%sの受注速報（%s）は、前年同月比<b>%s</b>でした。" % (YM, E(c["seg"]), word(n))
            if p is not None:
                mv = "増加に転じました" if n > 0 >= p else "減少に転じました" if n < 0 <= p else "減少が続いています" if n < 0 and p < 0 else "増加が続いています" if n > 0 and p > 0 else ""
                s += "前の月（%d月）は%sで、%s。" % (MON[-2], word(p), mv) if mv else "前の月（%d月）は%sでした。" % (MON[-2], word(p))
            s += "%sからの累計は%sです。" % (c["cumfrom"], word(c["cum"]))
        cos += ('<section class="jc-co" id="%s"><h3>%sの受注速報</h3><p>%s%s</p><p class="s">出典：<a href="%s" target="_blank" rel="noopener">%s（公式発表）</a></p></section>'
                % (c["id"], E(c["name"]), s, E(c["extra"]), c.get("link", c["url"]), E(sn(c))))

    faq = "".join("<dt>%s</dt><dd>%s</dd>" % (E(q), E(a)) for q, a in FAQ)
    main_html = """<main style="background: #F5F2EA; padding-bottom: 70px;">
  <section class="jc-hero"><div class="in">
    <nav class="jc-crumb" aria-label="パンくず"><a href="../">住宅営業登竜門</a> › <a href="../reports/">住宅市場レポート</a> › 受注速報一覧</nav>
    <h1><span class="nb">ハウスメーカー<b>受注速報</b>一覧</span><span class="nb">【%(ym)s】</span></h1>
    <p class="ld">大手ハウスメーカー%(n)d社の受注速報を、前年同月比で一覧にしました。各社の公式発表をもとに、毎月更新しています。</p>
    <p class="up">更新日：<time datetime="%(iso)s">%(upd)s</time>　次の更新：%(nm)d月分（%(nn)d月中旬以降）</p>
  </div></section>
  <div class="jc-band"></div>
  <div class="jc">
    <div class="jc-ans"><p class="l">%(ym)sのまとめ</p><p>%(ans)s</p></div>

    <h2 id="list">%(ym)sの受注速報一覧（前年同月比）</h2>
    <p class="t">%(m)d月の前年同月比が高い順に並べています。会社名を押すと、その会社の説明に移ります。</p>
    <div class="jc-tb"><table><thead><tr><th scope="col">会社</th>%(heads)s<th scope="col">期初からの<br>累計</th></tr></thead><tbody>%(rows)s</tbody></table></div>
    <p class="jc-n">※金額ベースの速報値です。確定した数字とは異なる場合があります。並び順は前年同月比の順で、受注額の大きさの順ではありません。<br>※旭化成ホームズと積水化学工業は、集合住宅を含みます。累計は、各社の会計年度の始まりからの数字です。</p>

    <div class="jc-mid">
      <p class="h">経営者・店長の方へ：住宅市場の動きを、メールで受け取れます</p>
      <p>住宅市場の最新の動きをまとめたレポートを、住宅会社の方に無料でお届けしています。</p>
      <p class="l"><a href="../../index.html#newsletter">法人向けメルマガに登録する（無料） ›</a><a href="../corporate.html?from=juchu-mid">営業チームの育て方を見る ›</a></p>
    </div>
    <div class="jc-mid sub">
      <p class="h">営業の方へ：市場が厳しい月に、売れる人がやっていること</p>
      <p>「検討します」と言われたときの返し方など、実際の研修を4本、最後まで無料で見られます。登録はいりません。</p>
      <p class="l"><a href="../../toryumon-lp/?from=juchu-mid#trial">無料の研修動画を見る ›</a></p>
    </div>

    <h2 id="two">2年前と比べると、どう見えるか</h2>
    <p class="t">前年同月比は、1年前の数字が高かったか低かったかで、見え方が変わります。そこで、1年前の増減と今年の増減をかけ合わせて、<b>2年前の同じ月と比べた目安</b>を計算しました。</p>
    <div class="jc-tb sm"><table><thead><tr><th scope="col">会社</th><th scope="col">%(py)d年%(m)d月</th><th scope="col">%(y)d年%(m)d月</th><th scope="col">2年前比（目安）</th></tr></thead><tbody>%(rows2)s</tbody></table></div>
    <p class="t">%(two)s</p>
    <p class="jc-n">※2年前比は、公表された増減率（整数）から当サイトが計算した目安です。各社が発表している数字ではありません。%(py)d年%(m)d月の数字は、各社の公式発表と、<a href="https://jfpj.jp/received/" target="_blank" rel="noopener">日刊木材新聞社の集計</a>で確認しました。</p>

    <h2 id="companies">会社ごとの受注速報</h2>
    %(cos)s
    <p class="jc-n">※ヤマダホームズとヒノキヤグループは、公式の数字を確認でき次第、追加します。</p>

    <h2 id="use">住宅営業は、受注速報をどう使うか</h2>
    <p class="t">受注速報は、「業界が悪いから売れない」という言い訳の材料ではありません。同じ月でも、伸びている会社と減っている会社があります。営業の現場では、次のように使えます。</p>
    <ul class="k">
      <li><b>競合の動きを知る</b>：お客様が比較している会社の数字を見ておくと、その会社が今、注文住宅と分譲住宅のどちらに力を入れているかを考える手がかりになります。（<a href="../column/competitor-comparison.html">他社と比較されたときの聞き方</a>）</li>
      <li><b>お客様に、数字で不安をあおらない</b>：他社の数字の悪さを商談で話すと、自分の信頼を下げます。（<a href="../column/competitor-response.html">他社の悪口は、自分の価値を下げる</a>）</li>
      <li><b>自分の行動に戻る</b>：市場の数字は変えられませんが、再来場の回数や次回アポは変えられます。（<a href="../column/kpi-return-visits.html">受注は再来場の回数に比例する</a>）</li>
    </ul>
    <p class="t">金利・着工・建材価格などの動きは、<a href="../reports/">住宅市場レポート（毎週更新）</a>で、これからの市場の見方は<a href="../column/housing-industry-future.html">住宅業界の今後</a>で解説しています。</p>

    <h2 id="faq">受注速報のよくある質問</h2>
    <dl>%(faq)s</dl>

    <section id="terms" aria-label="著作権について">
      <p class="jc-n"><b>著作権について</b><br>受注の数字は、各社の公式発表によるものです。当サイトに掲載している記事・文章・画像などの著作権は、MARKEY CONSULTINGに帰属します。許可なく転載・複製・改変すること（生成AIなどを使って書き換え、再利用することを含みます）を禁止します。</p>
    </section>

    <section class="jc-cta">
      <p class="h">市場が厳しいときほど、営業の「型」で差がつきます。</p>
      <p>初回接客から、ヒアリング、クロージング、長期のお客様の追客まで。法人研修でしか明かしてこなかったノウハウを、実践型動画研修で学べます。</p>
      <a class="b1" href="../../toryumon-lp/?from=juchu">住宅営業登竜門の動画研修を見る ›</a>
      <a class="b2" href="../shindan/">自分に足りないものを知る（セールス診断・約1分）›</a>
    </section>
  </div>
</main>
""" % dict(ym=YM, y=Y, py=Y - 1, m=M, n=len(CO), iso=D["updated"], upd=UPD, nm=M % 12 + 1, nn=(M + 1) % 12 + 1, ans=ANSWER,
           heads=heads, rows=rows, rows2=rows2, cos=cos, faq=faq,
           two=("2年前の水準を上回っているのは、%sです。前年同月比だけを見ると大きく減った会社でも、1年前が大きく伸びていた反動という面があるため、1か月の数字だけで「好調」「不調」と決めつけないほうが安全です。"
                % "・".join(sn(c) for c in t2up)) if t2up else "2年前の水準を上回った会社はありませんでした。")

    # 型と名前を必ず入れる（@id だけだと Search Console で「オブジェクト タイプが無効」になる）
    ref = {"@type": "Organization", "@id": "https://markey-consulting.com/toryumon/#org", "name": "住宅営業登竜門",
           "url": "https://markey-consulting.com/toryumon/",
           "logo": {"@type": "ImageObject", "url": "https://markey-consulting.com/toryumon/assets/toryumon-logo.png"}}
    blocks = [
        {"@context": "https://schema.org", "@type": "Dataset", "@id": URL + "#data", "url": URL,
         "name": "ハウスメーカー受注速報一覧（前年同月比）", "description": DESC, "inLanguage": "ja", "isAccessibleForFree": True,
         "temporalCoverage": "%s/%s" % (D["months"][0], D["months"][-1]), "dateModified": D["updated"], "datePublished": "2026-12-25",
         "variableMeasured": "受注金額の前年同月比（％）", "spatialCoverage": "日本", "creator": ref, "publisher": ref, "license": URL + "#terms",
         "isBasedOn": [c.get("link", c["url"]) for c in CO]},
        {"@context": "https://schema.org", "@type": "Article", "headline": TITLE, "description": DESC, "mainEntityOfPage": URL,
         "datePublished": "2026-12-25", "dateModified": D["updated"], "inLanguage": "ja",
         "image": "https://markey-consulting.com/toryumon/assets/report-photo.jpg",
         "author": {"@type": "Person", "@id": "https://markey-consulting.com/#person", "name": "鶴田 槙人"}, "publisher": ref},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "住宅営業登竜門", "item": "https://markey-consulting.com/toryumon/"},
            {"@type": "ListItem", "position": 2, "name": "住宅市場レポート", "item": "https://markey-consulting.com/toryumon/reports/"},
            {"@type": "ListItem", "position": 3, "name": "ハウスメーカー受注速報一覧", "item": URL}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]},
    ]
    ld = "".join('<script type="application/ld+json">%s</script>\n' % json.dumps(b, ensure_ascii=False) for b in blocks)
    out = bc.page(TITLE, DESC, URL, css + CSS, head_html, foot_html, main_html, ld=ld)
    out = out.replace('<meta name="twitter:card" content="summary_large_image">',
                      '<meta property="og:image" content="https://markey-consulting.com/toryumon/assets/report-photo.jpg">\n<meta name="twitter:card" content="summary_large_image">', 1)
    path = os.path.join(bc.ROOT, "juchu", "index.html")
    bc.write(path, out)
    print("  受注速報:", path)


if __name__ == "__main__":
    main()
