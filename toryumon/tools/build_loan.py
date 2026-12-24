#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
住宅営業登竜門「住宅ローン電卓」ページを作る
  python3 toryumon/tools/build_loan.py
→ toryumon/loan/index.html

・計算はすべてブラウザの中だけ（APIなし・保存なし・登録なし）
・数字はすべて入力例。実際の金利・審査基準は金融機関で異なる、と画面に明記する
・架空の事例・数字は書かない
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_column as bc  # noqa: E402

FORM = "https://docs.google.com/forms/d/e/1FAIpQLSeXdA2M9X1K752HWGvotF7mZeCLgl6GpLEEfQO9IqVgEXFgvA/viewform"
URL = "https://markey-consulting.com/toryumon/loan/"
TITLE = "住宅ローン電卓｜返済額・借入の目安・家賃から予算を計算｜住宅営業登竜門"
DESC = ("登録不要・無料の住宅ローン電卓。毎月の返済額、年収から借入できる目安、今の家賃から考える予算、"
        "ボーナス払い、金利が上がったときの返済額、100万円あたりの早見表、変動金利と固定金利の違いもわかります。")

FAQ = [
    ("この住宅ローン電卓の結果は、そのまま借りられる金額ですか？",
     "いいえ。結果は、入力した条件で計算した目安です。実際に借りられる金額や金利は、金融機関の審査や商品によって変わります。正確な金額は、金融機関にご確認ください。"),
    ("「審査で使う金利」とは何ですか？",
     "借入できる額を計算するとき、実際に借りる金利より高めの金利で計算する金融機関があります。その金利のことです。いくらで計算するかは金融機関によって違うため、この電卓では自分で入力できるようにしています。"),
    ("返済比率は何％で計算すればよいですか？",
     "返済比率は、年収に対する年間の返済額の割合です。上限は金融機関や年収によって違います。また、上限いっぱいまで借りることが、無理のない返済とは限りません。家計に合わせて、低めの比率でも計算してみてください。"),
    ("入力した数字は保存・送信されますか？",
     "されません。計算は、お使いのブラウザの中だけで行っています。ページを閉じると入力は消えます。"),
    ("ボーナス払いは、どう入力すればよいですか？",
     "「毎月の返済額」で、借りる金額のうちボーナス払いで返す分を入力してください。その分は年2回の返済として計算し、毎月の返済額とは別に「ボーナス月に足される額」を出します。ボーナス払いにできる割合の上限は、金融機関によって違います。"),
]

CSS = """
  .ln-hero { background: #0B1B45; color: #FFFFFF; }
  .ln-hero .in { max-width: 980px; margin: 0 auto; padding: 46px 24px 40px; }
  .ln-hero .brand { font-size: 13px; font-weight: 700; letter-spacing: .12em; color: #F0CB6A; }
  .ln-hero h1 { margin-top: 10px; font-family: 'Shippori Mincho', serif; font-size: 34px; line-height: 1.5; }
  .ln-hero h1 b { color: #F0CB6A; }
  .ln-hero h1 .nb { display: inline-block; }
  .ln-hero .ld { margin-top: 14px; font-size: 15px; line-height: 1.95; color: #DCE3F2; }
  .ln-hero .pts { margin-top: 16px; display: flex; flex-wrap: wrap; gap: 8px; }
  .ln-hero .pts span { border: 1px solid #F0CB6A; color: #F0CB6A; font-size: 12px; font-weight: 700; padding: 5px 12px; }
  .ln-band { height: 6px; background: #C2273F; }
  .ln-wrap { max-width: 980px; margin: 0 auto; padding: 30px 24px 0; }
  .ln-tabs { display: flex; flex-wrap: wrap; gap: 6px; }
  .ln-tabs button { flex: 1 1 160px; border: 1.5px solid #0B1B45; background: #FFFFFF; color: #0B1B45;
                    font-size: 14px; font-weight: 700; padding: 12px 10px; line-height: 1.4; }
  .ln-tabs button small { display: block; font-size: 11px; font-weight: 500; color: #6B6B6B; }
  .ln-tabs button.on { background: #0B1B45; color: #FFFFFF; }
  .ln-tabs button.on small { color: #C9D3EA; }
  .ln-pane { margin-top: 16px; background: #FFFFFF; border-top: 4px solid #0B1B45; padding: 26px 26px 28px; }
  .ln-pane h2 { font-size: 22px; color: #0B1B45; }
  .ln-pane .sub { margin-top: 6px; font-size: 14px; line-height: 1.85; color: #444444; }
  .ln-grid { margin-top: 18px; display: grid; grid-template-columns: 1fr 1fr; gap: 26px; }
  .ln-f { margin-bottom: 14px; }
  .ln-f label { display: block; font-size: 13px; font-weight: 700; color: #111111; margin-bottom: 6px; }
  .ln-f .box { display: flex; align-items: center; border: 1.5px solid #BFBFBF; background: #FFFFFF; }
  .ln-f .box:focus-within { border-color: #0B1B45; }
  .ln-f input[type=number] { flex: 1; min-width: 0; border: 0; padding: 11px 12px; font-size: 18px; font-weight: 700;
                             font-family: 'Archivo', 'Zen Kaku Gothic New', sans-serif; text-align: right; background: transparent; }
  .ln-f input:focus { outline: none; }
  .ln-f .u { padding: 0 12px 0 4px; font-size: 13px; color: #6B6B6B; white-space: nowrap; }
  .ln-f input[type=range] { width: 100%; margin-top: 8px; accent-color: #C2273F; }
  .ln-f .hint { margin-top: 5px; font-size: 12px; line-height: 1.7; color: #777777; }
  .ln-seg { display: flex; border: 1.5px solid #BFBFBF; }
  .ln-seg button { flex: 1; border: 0; background: #FFFFFF; padding: 10px; font-size: 13px; font-weight: 700; color: #444444; }
  .ln-seg button.on { background: #0B1B45; color: #FFFFFF; }
  .ln-res { background: #F5F2EA; padding: 20px 20px 18px; align-self: start; }
  .ln-res .lb { font-size: 12px; font-weight: 700; letter-spacing: .06em; color: #6B6B6B; }
  .ln-res .big { margin-top: 4px; font-family: 'Archivo', sans-serif; font-size: 40px; font-weight: 800; color: #C2273F; line-height: 1.2; }
  .ln-res .big small { font-family: 'Zen Kaku Gothic New', sans-serif; font-size: 16px; font-weight: 700; color: #111111; margin-left: 4px; }
  .ln-res table { width: 100%; margin-top: 14px; border-collapse: collapse; font-size: 14px; }
  .ln-res td { padding: 8px 0; border-top: 1px solid #DDD6C4; }
  .ln-res td:last-child { text-align: right; font-weight: 700; font-family: 'Archivo', 'Zen Kaku Gothic New', sans-serif; }
  .ln-res .up { margin-top: 14px; font-size: 13px; font-weight: 700; color: #0B1B45; }
  .ln-res .note { margin-top: 12px; font-size: 12px; line-height: 1.8; color: #6B6B6B; }
  .ln-talk { margin-top: 18px; border-left: 4px solid #F0CB6A; background: #FFFBEF; padding: 14px 16px; font-size: 14px; line-height: 1.9; }
  .ln-talk b { color: #0B1B45; }
  .ln-hy { margin-top: 18px; overflow-x: auto; }
  .ln-hy table { border-collapse: collapse; min-width: 560px; width: 100%; font-size: 14px; text-align: right;
                 font-family: 'Archivo', 'Zen Kaku Gothic New', sans-serif; }
  .ln-hy th, .ln-hy td { border: 1px solid #DDD6C4; padding: 9px 10px; }
  .ln-hy th { background: #0B1B45; color: #FFFFFF; font-weight: 700; text-align: center; }
  .ln-hy tbody th { background: #F5F2EA; color: #111111; }
  .ln-hy td.hl { background: #FCE9EC; color: #C2273F; font-weight: 800; }
  .ln-sec { margin-top: 40px; }
  .ln-sec h2 { font-size: 22px; color: #0B1B45; border-bottom: 2px solid #0B1B45; padding-bottom: 8px; }
  .ln-sec p { margin-top: 12px; font-size: 15px; line-height: 1.95; }
  .ln-links a { display: block; margin-top: 10px; background: #FFFFFF; border-left: 4px solid #C2273F; padding: 13px 16px;
                font-size: 15px; font-weight: 700; line-height: 1.6; }
  .ln-rt { text-align: left !important; font-family: 'Zen Kaku Gothic New', sans-serif !important; }
  .ln-rt td, .ln-rt tbody th { line-height: 1.7; vertical-align: top; }
  .ln-faq dt { margin-top: 18px; font-size: 16px; font-weight: 700; color: #0B1B45; }
  .ln-faq dt::before { content: "Q. "; color: #C2273F; }
  .ln-faq dd { margin: 6px 0 0; font-size: 15px; line-height: 1.9; }
  .ln-cta { margin-top: 44px; background: #0B1B45; color: #FFFFFF; padding: 30px 26px; }
  .ln-cta .h { font-family: 'Shippori Mincho', serif; font-size: 22px; font-weight: 800; line-height: 1.6; color: #F0CB6A; }
  .ln-cta p { margin-top: 10px; font-size: 14px; line-height: 1.95; color: #DCE3F2; }
  .ln-cta a.b1 { display: block; margin-top: 18px; background: #C2273F; color: #FFFFFF; text-align: center; font-size: 16px; font-weight: 700; padding: 16px; }
  .ln-cta a.b2 { display: block; margin-top: 12px; text-align: center; font-size: 14px; font-weight: 700; color: #F0CB6A; }
  .ln-disc { margin-top: 30px; font-size: 12px; line-height: 1.9; color: #6B6B6B; }
  @media (max-width: 760px) {
    .ln-hero .in { padding: 30px 16px 28px; }
    .ln-hero h1 { font-size: 22px; }
    .ln-wrap { padding: 20px 12px 0; }
    .ln-pane { padding: 20px 14px 22px; }
    .ln-grid { grid-template-columns: 1fr; gap: 10px; }
    .ln-tabs button { flex: 1 1 45%; font-size: 13px; padding: 10px 6px; }
    .ln-res .big { font-size: 34px; }
    .ln-rt { min-width: 0 !important; }
    .ln-rt thead { display: none; }
    .ln-rt tr { display: block; margin-bottom: 12px; border: 1px solid #DDD6C4; background: #FFFFFF; }
    .ln-rt tbody th { display: block; border: 0; text-align: left; font-size: 16px; color: #0B1B45; }
    .ln-rt td { display: block; border: 0; border-top: 1px solid #EFEADC; }
    .ln-rt td::before { content: attr(data-l); display: block; font-size: 12px; font-weight: 700; color: #C2273F; }
  }
"""


def field(fid, label, val, unit, mn, mx, step, hint=""):
    h = '<p class="hint">%s</p>' % hint if hint else ""
    return ('<div class="ln-f"><label for="%s">%s</label><div class="box"><input type="number" id="%s" value="%s" '
            'min="%s" max="%s" step="%s" inputmode="decimal"><span class="u">%s</span></div>'
            '<input type="range" data-for="%s" min="%s" max="%s" step="%s" value="%s" aria-hidden="true" tabindex="-1">%s</div>'
            % (fid, label, fid, val, mn, mx, step, unit, fid, mn, mx, step, val, h))


def main():
    css, head_html, foot_html = bc.chrome()
    head_html = head_html.replace('href="./"', 'href="../column/"').replace('href="./#', 'href="../column/#').replace('href="framework-intro.html"', 'href="../column/framework-intro.html"')
    foot_html = foot_html.replace('href="./"', 'href="../column/"').replace('href="./#', 'href="../column/#').replace('href="framework-intro.html"', 'href="../column/framework-intro.html"')

    pane1 = """<section class="ln-pane" id="p1">
      <h2>毎月の返済額を計算する</h2>
      <p class="sub">借りる金額・金利・返済期間から、毎月の返済額と、返し終わるまでの合計を出します。金利が上がったときの返済額も一緒に見られます。</p>
      <div class="ln-grid"><div>
        %s%s%s%s
        <div class="ln-f"><label>返済方法</label><div class="ln-seg" id="a_type"><button type="button" class="on" data-v="1">元利均等（毎月同じ額）</button><button type="button" data-v="2">元金均等</button></div>
        <p class="hint">迷ったら「元利均等」。多くの住宅ローンで使われている、毎月の返済額が同じになる返し方です。</p></div>
      </div>
      <div class="ln-res" aria-live="polite">
        <p class="lb" id="a_lb">毎月の返済額</p>
        <p class="big"><span id="a_m">-</span><small>円</small></p>
        <table><tr id="a_brow" hidden><td>ボーナス月に足される額（年2回）</td><td id="a_bm">-</td></tr><tr><td>返し終わるまでの合計</td><td id="a_t">-</td></tr><tr><td>そのうち利息</td><td id="a_i">-</td></tr></table>
        <p class="up" id="a_uph">金利が上がったら、毎月いくら？</p>
        <table id="a_up"></table>
        <p class="note">※金利が上がったときの額は、借りた最初から、その金利だったとした場合の目安です。変動金利で途中から上がる場合とは、計算が異なります。</p>
      </div></div>
    </section>""" % (
        field("a_p", "借りる金額", 3500, "万円", 100, 10000, 10),
        field("a_r", "金利（年）", 1.0, "％", 0, 5, 0.05, "入力例です。実際の金利は、金融機関や商品、時期によって変わります。"),
        field("a_n", "返済期間", 35, "年", 1, 50, 1),
        field("a_b", "そのうちボーナス払いで返す金額", 0, "万円", 0, 10000, 10, "0のままなら、ボーナス払いなしで計算します。ボーナス払いにできる割合の上限は、金融機関によって違います。"))

    pane2 = """<section class="ln-pane" id="p2" hidden>
      <h2>年収から、借入できる目安を計算する</h2>
      <p class="sub">金融機関の審査でよく使われる「返済比率」（年収に対する、年間の返済額の割合）から、借入できる金額の目安を出します。</p>
      <div class="ln-grid"><div>
        %s%s%s%s%s
      </div>
      <div class="ln-res" aria-live="polite">
        <p class="lb">借入できる目安</p>
        <p class="big"><span id="b_max">-</span><small>万円</small></p>
        <table><tr><td>年間の返済額の上限（ほかのローンを含む）</td><td id="b_y">-</td></tr><tr><td>そのうち住宅ローンに使える毎月の額</td><td id="b_m">-</td></tr></table>
        <p class="up">返済比率を下げると</p>
        <table id="b_alt"></table>
        <p class="note">※審査の基準は金融機関によって違います。この計算は目安で、借入をお約束するものではありません。上限いっぱいまで借りることが、無理のない返済とは限りません。</p>
      </div></div>
    </section>""" % (
        field("b_inc", "税込の年収（世帯で合算する場合は合計）", 600, "万円", 100, 3000, 10),
        field("b_ratio", "返済比率", 30, "％", 10, 40, 1, "年収に対する年間の返済額の割合です。上限は金融機関や年収によって違います。"),
        field("b_r", "審査で使う金利（年）", 3.0, "％", 0.1, 6, 0.05, "実際の金利より高めの金利で計算する金融機関があります。数字は入力例です。"),
        field("b_n", "返済期間", 35, "年", 1, 50, 1),
        field("b_other", "ほかのローンの毎月の返済（車など）", 0, "円", 0, 200000, 1000))

    pane3 = """<section class="ln-pane" id="p3" hidden>
      <h2>今の家賃から、予算を考える</h2>
      <p class="sub">「今の家賃と同じくらいの月々なら、いくらまでの借入を返していけるか」を出します。</p>
      <div class="ln-grid"><div>
        %s%s%s%s%s%s
      </div>
      <div class="ln-res" aria-live="polite">
        <p class="lb">同じ月々で返せる借入額の目安</p>
        <p class="big"><span id="c_max">-</span><small>万円</small></p>
        <table><tr><td>今の住まいにかかっている毎月の額</td><td id="c_now">-</td></tr><tr><td>住宅ローンに回せる毎月の額</td><td id="c_m">-</td></tr><tr><td>頭金を足した予算の目安</td><td id="c_tot">-</td></tr></table>
        <p class="note">※持ち家になると、固定資産税や、将来の修繕のための積み立てなど、賃貸ではかからなかった費用が出てきます。「持ち家でかかる毎月の費用」の欄で、その分を差し引いて計算しています。金額は入力例です。実際に借りられるかどうかは、年収や審査で決まります。「借入できる目安」もあわせて確認してください。</p>
      </div></div>
    </section>""" % (
        field("c_rent", "今の家賃（管理費・共益費を含む）", 8, "万円／月", 0, 40, 0.1),
        field("c_park", "駐車場代など（持ち家ではかからなくなる分）", 1, "万円／月", 0, 10, 0.1),
        field("c_keep", "持ち家でかかる毎月の費用（税金・修繕の積み立てなど）", 1.5, "万円／月", 0, 10, 0.1, "入力例です。建物や地域によって変わります。"),
        field("c_r", "金利（年）", 1.0, "％", 0, 5, 0.05),
        field("c_n", "返済期間", 35, "年", 1, 50, 1),
        field("c_down", "頭金（自己資金から出す分）", 0, "万円", 0, 5000, 10))

    pane4 = """<section class="ln-pane" id="p4" hidden>
      <h2>100万円あたりの返済額 早見表</h2>
      <p class="sub">100万円を借りたときの、毎月の返済額（元利均等）です。借りる金額が3,000万円なら、表の金額を30倍すると、毎月の返済額の目安になります。</p>
      <div class="ln-f" style="max-width:360px;margin-top:16px;"><label for="d_p">借りる金額で掛け算して表示する</label><div class="box"><input type="number" id="d_p" value="100" min="100" max="10000" step="10" inputmode="decimal"><span class="u">万円</span></div></div>
      <p id="d_h" style="margin-top:14px;font-size:14px;font-weight:700;color:#0B1B45;"></p><div class="ln-hy"><table id="d_tb"></table></div>
      <p class="note" style="margin-top:10px;font-size:12px;line-height:1.8;color:#6B6B6B;">※元利均等返済・ボーナス払いなしで計算した目安です。単位は円（1円未満は四捨五入）。</p>
    </section>"""

    faq_html = "".join('<dt>%s</dt><dd>%s</dd>' % (bc.html.escape(q), bc.html.escape(a)) for q, a in FAQ)

    main_html = """<main style="background: #F5F2EA; padding-bottom: 70px;">
  <section class="ln-hero"><div class="in">
    <p class="brand">住宅営業登竜門 ／ 住宅ローン電卓</p>
    <h1><span class="nb">住宅ローンの<b>「月々いくら」</b>を、</span><span class="nb">その場で計算する。</span></h1>
    <p class="ld">毎月の返済額、年収から借入できる目安、今の家賃から考える予算、100万円あたりの早見表を、登録なしでその場で計算できます。</p>
    <div class="pts"><span>登録不要</span><span>入力は保存されません</span><span>スマホでも使える</span></div>
  </div></section>
  <div class="ln-band"></div>
  <div class="ln-wrap">
    <div class="ln-tabs" role="tablist" aria-label="計算の種類">
      <button type="button" role="tab" aria-selected="true" class="on" data-p="p1">毎月の返済額<small>借りる額から</small></button>
      <button type="button" role="tab" aria-selected="false" data-p="p2">借入できる目安<small>年収から</small></button>
      <button type="button" role="tab" aria-selected="false" data-p="p3">家賃から予算<small>今の住まいから</small></button>
      <button type="button" role="tab" aria-selected="false" data-p="p4">早見表<small>100万円あたり</small></button>
    </div>
    %s
    %s
    %s
    %s

    <section class="ln-sec">
      <h2>変動金利と固定金利の違い</h2>
      <p>住宅ローンの金利には、大きく分けて3つのタイプがあります。いちばんの違いは、<b>返し終わるまでに、返済額が変わる可能性があるかどうか</b>です。</p>
      <div class="ln-hy"><table class="ln-rt">
        <thead><tr><th>金利タイプ</th><th>しくみ</th><th>よいところ</th><th>気をつけたいところ</th></tr></thead>
        <tbody>
          <tr><th>変動金利</th><td data-l="しくみ">市場の金利の動きに合わせて、借りている途中でも金利が見直される</td><td data-l="よいところ">固定金利より、金利が低めに設定されていることが多い</td><td data-l="気をつけたいところ">金利が上がると、返済額や利息が増える可能性がある</td></tr>
          <tr><th>固定期間選択型</th><td data-l="しくみ">最初の一定期間（例：3年・10年）だけ金利が固定され、終わったらその時の金利で選び直す</td><td data-l="よいところ">固定の期間中は、返済額が変わらない</td><td data-l="気をつけたいところ">固定の期間が終わったとき、金利が上がっていると返済額が増える</td></tr>
          <tr><th>全期間固定金利</th><td data-l="しくみ">借りたときの金利が、返し終わるまで変わらない</td><td data-l="よいところ">返済額がずっと同じなので、家計の計画を立てやすい</td><td data-l="気をつけたいところ">変動金利より、金利が高めに設定されていることが多い</td></tr>
        </tbody></table></div>
      <p>どれがよいかは、家計のゆとりや、これからの教育費などの予定によって変わります。「毎月の返済額」で、金利が0.5％・1％上がったときの額も見ておくと、変動金利を選んだときの備えが考えやすくなります。金利の見直しの時期やルールは商品によって違うため、くわしくは金融機関に確認してください。</p>
    </section>

    <section class="ln-sec">
      <h2>よくある質問</h2>
      <dl class="ln-faq">%s</dl>
    </section>

    <p class="ln-disc">※この電卓の結果は、入力した条件で計算した目安です。実際の返済額・借入できる額・金利は、金融機関の審査や商品、時期によって変わります。保証料・手数料・団体信用生命保険の上乗せ金利・税金などは含みません。入力した数字はサーバーに送られず、お使いのブラウザの中だけで計算しています。</p>
  </div>
</main>
<script>
(function(){
function $(id){return document.getElementById(id);}
function v(id){var e=$(id),x=parseFloat(e.value);if(isNaN(x))return NaN;var lo=parseFloat(e.min),hi=parseFloat(e.max);if(!isNaN(lo)&&x<lo)x=lo;if(!isNaN(hi)&&x>hi)x=hi;return x;}
function z(id){var x=v(id);return isNaN(x)?0:x;}
function ok(){for(var i=0;i<arguments.length;i++){var x=v(arguments[i]);if(isNaN(x))return false;}return true;}
function yen(n){return Math.round(n).toLocaleString("ja-JP")+"円";}
function man(n){return (Math.floor(n/10000/10)*10).toLocaleString("ja-JP");}
function pmt(P,ry,y){var n=Math.round(y*12),r=ry/100/12;if(n<=0)return 0;if(r===0)return P/n;return P*r/(1-Math.pow(1+r,-n));}
function pv(M,ry,y){var n=Math.round(y*12),r=ry/100/12;if(n<=0||M<=0)return 0;if(r===0)return M*n;return M*(1-Math.pow(1+r,-n))/r;}
var aType=1;
function calcA(){
  if(!ok("a_p","a_r","a_n")||v("a_p")<=0||v("a_n")<1){$("a_m").textContent="-";$("a_t").textContent="";$("a_i").textContent="";$("a_brow").hidden=true;$("a_up").innerHTML="<tr><td colspan='2'>借りる金額・金利・返済期間を入力してください。</td></tr>";return;}
  var P=v("a_p")*10000,r=v("a_r"),y=v("a_n"),n=Math.round(y*12),n2=Math.round(y*2),B=Math.min(z("a_b")*10000,P),M=P-B;
  function one(rr){var m,b,t,R=rr/100/12,R2=rr/100/2;
    if(aType===1){m=pmt(M,rr,y);b=B>0?(R2===0?B/n2:B*R2/(1-Math.pow(1+R2,-n2))):0;t=m*n+b*n2;}
    else{m=M/n+M*R;b=B>0?B/n2+B*R2:0;t=M+M*R*(n+1)/2+B+B*R2*(n2+1)/2;}
    return {m:m,b:b,t:t};}
  var o=one(r);
  if(aType===1){$("a_lb").textContent="毎月の返済額";$("a_uph").textContent="金利が上がったら、毎月いくら？";}
  else{$("a_lb").textContent="最初の月の返済額（だんだん減ります）";$("a_uph").textContent="金利が上がったら、最初の月はいくら？";}
  $("a_m").textContent=Math.round(o.m).toLocaleString("ja-JP");$("a_t").textContent=yen(o.t);$("a_i").textContent=yen(o.t-P);
  $("a_brow").hidden=!(B>0);$("a_bm").textContent=yen(o.b)+(aType===2?"（初回）":"");
  var h="";[0.5,1.0].forEach(function(d){var q=one(r+d);h+="<tr><td>金利 "+(r+d).toFixed(2)+"％（+"+d.toFixed(1)+"）</td><td>"+yen(q.m)+"（+"+Math.round(q.m-o.m).toLocaleString("ja-JP")+"円）"+(B>0?"<br><small>ボーナス月 +"+yen(q.b)+"</small>":"")+"</td></tr>";});
  $("a_up").innerHTML=h;
}
function maxB(ratio){var y=v("b_inc")*10000*ratio/100-z("b_other")*12;return {y:y,P:pv(y/12,v("b_r"),v("b_n"))};}
function calcB(){
  if(!ok("b_inc","b_ratio","b_r","b_n")||v("b_inc")<=0||v("b_n")<1){$("b_max").textContent="-";$("b_y").textContent="";$("b_m").textContent="";$("b_alt").innerHTML="<tr><td colspan='2'>年収・返済比率・審査で使う金利・返済期間を入力してください。</td></tr>";return;}
  var o=maxB(v("b_ratio"));
  $("b_y").textContent=yen(v("b_inc")*10000*v("b_ratio")/100);
  if(o.y<=0){$("b_max").textContent="0";$("b_m").textContent="0円";$("b_alt").innerHTML="<tr><td colspan='2'>ほかのローンの返済だけで、上限に達しています。</td></tr>";return;}
  $("b_max").textContent=man(o.P);$("b_m").textContent=yen(o.y/12);
  var h="";[25,20].forEach(function(q){if(q<v("b_ratio")){var a=maxB(q);h+="<tr><td>返済比率 "+q+"％なら</td><td>"+(a.y>0?man(a.P)+"万円（毎月 "+yen(a.y/12)+"）":"ほかのローンで上限に達します")+"</td></tr>";}});
  $("b_alt").innerHTML=h||"<tr><td colspan='2'>今の返済比率が低いので、ここは表示していません。</td></tr>";
}
function calcC(){
  if(!ok("c_rent","c_r","c_n")||v("c_n")<1){$("c_max").textContent="-";$("c_now").textContent="";$("c_m").textContent="";$("c_tot").textContent="今の家賃・金利・返済期間を入力してください";return;}
  var now=(v("c_rent")+z("c_park"))*10000,M=now-z("c_keep")*10000,P=pv(M,v("c_r"),v("c_n")),dn=z("c_down")*10000;
  $("c_now").textContent=yen(now);$("c_m").textContent=yen(Math.max(M,0));$("c_max").textContent=M>0?man(P):"0";
  $("c_tot").textContent=man(Math.max(P,0)+dn)+"万円";
}
function calcD(){
  var amt=v("d_p");if(isNaN(amt)||amt<=0)amt=100;var k=amt/100;
  $("d_h").textContent=amt.toLocaleString("ja-JP")+"万円を借りた場合の、毎月の返済額（円）";
  var rs=[0.5,0.75,1.0,1.25,1.5,1.75,2.0,2.5,3.0],ys=[20,25,30,35,40],h="<thead><tr><th>金利＼期間</th>";
  ys.forEach(function(y){h+="<th>"+y+"年</th>";});h+="</tr></thead><tbody>";
  rs.forEach(function(r){h+="<tr><th>"+r.toFixed(2)+"％</th>";ys.forEach(function(y){h+="<td"+(y===35?" class='hl'":"")+">"+Math.round(pmt(1000000*k,r,y)).toLocaleString("ja-JP")+"</td>";});h+="</tr>";});
  $("d_tb").innerHTML=h+"</tbody>";
}
function all(){calcA();calcB();calcC();calcD();}
document.querySelectorAll(".ln-f").forEach(function(f){
  var num=f.querySelector("input[type=number]"),rg=f.querySelector("input[type=range]");
  if(num){num.addEventListener("input",function(){if(rg&&num.value!=="")rg.value=num.value;all();});}
  if(rg){rg.addEventListener("input",function(){num.value=rg.value;all();});}
});
document.querySelectorAll("#a_type button").forEach(function(b){b.addEventListener("click",function(){
  document.querySelectorAll("#a_type button").forEach(function(x){x.classList.remove("on");});b.classList.add("on");aType=+b.getAttribute("data-v");calcA();});});
var sent={};
document.querySelectorAll(".ln-tabs button").forEach(function(b){b.addEventListener("click",function(){
  document.querySelectorAll(".ln-tabs button").forEach(function(x){x.classList.remove("on");x.setAttribute("aria-selected","false");});b.classList.add("on");b.setAttribute("aria-selected","true");
  ["p1","p2","p3","p4"].forEach(function(p){$(p).hidden=(p!==b.getAttribute("data-p"));});
  if(window.innerWidth<=760){$(b.getAttribute("data-p")).scrollIntoView({behavior:"smooth",block:"start"});}
  var p=b.getAttribute("data-p");if(window.gtag&&!sent[p]){sent[p]=1;gtag("event","loan_tab",{tab:p});}
});});
all();
})();
</script>
""" % (pane1, pane2, pane3, pane4, faq_html)

    ld = ('<script type="application/ld+json">%s</script>\n<script type="application/ld+json">%s</script>\n' % (
        json.dumps({
            "@context": "https://schema.org", "@type": "WebApplication", "@id": URL + "#app", "url": URL,
            "name": "住宅ローン電卓（住宅営業登竜門）", "applicationCategory": "FinanceApplication",
            "operatingSystem": "Web", "inLanguage": "ja", "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "JPY"},
            "description": DESC,
            "dateModified": "2026-12-20",
            "author": {"@type": "Person", "@id": "https://markey-consulting.com/#person", "name": "鶴田 槙人"},
            "isPartOf": {"@id": "https://markey-consulting.com/toryumon/#website"},
            "publisher": {"@id": "https://markey-consulting.com/toryumon/#org"},
        }, ensure_ascii=False),
        json.dumps({
            "@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ],
        }, ensure_ascii=False)))
    out = bc.page(TITLE, DESC, URL, css + CSS, head_html, foot_html, main_html, ld=ld)
    out = out.replace('<meta property="og:type" content="article">', '<meta property="og:type" content="website">', 1)
    out = out.replace('<meta name="twitter:card" content="summary_large_image">',
                      '<meta property="og:image" content="https://markey-consulting.com/toryumon/assets/video-course.jpg">\n'
                      '<meta name="twitter:card" content="summary_large_image">', 1)
    path = os.path.join(bc.ROOT, "loan", "index.html")
    bc.write(path, out)
    print("  住宅ローン電卓:", path)


if __name__ == "__main__":
    main()
