# 研修ページ（テーマ3本＋実績1本）を作る。見た目は event_01.html の部品をそのまま使う。
# 使い方：python3 tools/build_training.py （リポジトリの一番上で）
# 決まり：自社の研修料金、会社名、月ごとの明細、研修の細かい中身、支援先の事例は書かない。
import json, re, html
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
SITE = "https://markey-consulting.com/"
T = (ROOT / "event_01.html").read_text(encoding="utf-8")

TOTAL = "50回以上"  # 2024年〜2026年12月。前の屋号の時期も含む

EN = "font-family: 'Archivo', sans-serif; font-stretch: 112%; font-weight: 800"
BODY = "font-weight: 700; line-height: 1.9; word-break: normal; line-break: strict"
def sec(label, h2, inner, bg="#FFFFFF", dark=False, id_=""):
    c = "#FFFFFF" if dark else "#101F38"; lc = "#C9A86A" if dark else "#8A6A2E"
    return (f'<section{f" id=\"{id_}\"" if id_ else ""} style="background: {bg}; color: {c}; padding: clamp(64px, 8vw, 104px) 0; border-top: 1px solid rgba(201,168,106,0.35)"><div class="tr-w">'
      f'<p style="margin: 0; display: flex; align-items: center; gap: 16px; font-family: \'Archivo\', sans-serif; font-stretch: 125%; font-weight: 800; font-size: 18px; letter-spacing: 0.14em; color: {lc}"><span aria-hidden="true" style="width: 48px; height: 3px; background: #C9A86A"></span>{label}</p>'
      f'<h2 style="margin: 20px 0 0; font-weight: 900; font-size: clamp(27px, 3.2vw, 46px); line-height: 1.4; letter-spacing: -0.02em; color: {c}">{h2}</h2>{inner}</div></section>\n')
def p(t, dark=False): return f'<p style="margin: 22px 0 0; max-width: 42em; font-size: 18px; {BODY}; color: {"#DCE2EA" if dark else "#2A3A54"}">{t}</p>'
def cards(items):
    return '<ul class="tr-cards">' + "".join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in items) + '</ul>'
def faq(items):
    return '<div class="tr-faq">' + "".join(f'<div><h3>{q}</h3><p>{a}</p></div>' for q, a in items) + '</div>'

CSS = """<style>
.tr-w{max-width:1200px;margin:0 auto;padding:0 40px}
@media(max-width:600px){.tr-w{padding:0 20px}.tr-w .tr-cards li{padding:22px 18px}}
.tr-cards{list-style:none;margin:40px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:18px}
.tr-cards li{padding:26px 28px;background:#fff;border-top:4px solid #C9A86A;color:#101F38}
.tr-cards b,.tr-steps b{display:block;font-size:20px;font-weight:900;line-height:1.5}
.tr-cards span,.tr-steps span{display:block;margin-top:8px;font-size:16px;font-weight:700;line-height:1.85;color:#3A4A64;word-break:normal}
.tr-steps{list-style:none;margin:36px 0 0;padding:0}
.tr-steps li{display:flex;gap:22px;padding:24px 0;border-bottom:1px solid #DCE2EA}
.tr-steps i{flex:none;font:800 28px/1.2 'Archivo',sans-serif;color:#C9A86A}
.tr-y{margin:44px 0 0;font-size:26px;font-weight:900}
.tr-rec{list-style:none;margin:12px 0 0;padding:0;border-top:2px solid #101F38}
.tr-rec li{display:grid;grid-template-columns:64px 190px 1fr;gap:6px 20px;padding:16px 4px;border-bottom:1px solid #DCE2EA;align-items:baseline}
.tr-rec b{font-size:19px;font-weight:900}.tr-co{font-size:15px;font-weight:700;color:#4A5A74}.tr-what{font-size:17px;font-weight:700;line-height:1.7;word-break:normal}
@media(max-width:700px){.tr-rec li{grid-template-columns:56px 1fr}.tr-what{grid-column:1/-1}}
.tr-faq{margin-top:32px}.tr-faq>div{padding:24px 0;border-bottom:1px solid #DCE2EA}
.tr-faq h3{margin:0;font-size:20px;font-weight:900;line-height:1.6;word-break:normal;line-break:strict}.tr-faq p{margin:10px 0 0;max-width:44em;font-size:17px;font-weight:700;line-height:1.9;color:#3A4A64;word-break:normal}
.tr-links{list-style:none;margin:32px 0 0;padding:0;display:grid;gap:12px}.tr-links a{display:block;padding:18px 22px;background:#fff;border-left:4px solid #C9A86A;color:#101F38;font-size:17px;font-weight:900;text-decoration:none;line-height:1.6}
.tr-note{margin:24px 0 0;font-size:15px;font-weight:700;line-height:1.8;color:#4A5A74;word-break:normal}
</style>
"""

def page(name, title, desc, crumb, h1, lead, tags, img, body, faqs, service):
    s = T
    old_title = re.search(r"<title>(.*?)</title>", s)[1]
    old_desc = re.search(r'<meta name="description" content="(.*?)">', s)[1]
    s = s.replace(old_title, title).replace(old_desc, desc).replace(SITE + "event_01.html", SITE + name)
    ld = [{"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
            {"@type":"ListItem","position":1,"name":"トップ","item":SITE},
            {"@type":"ListItem","position":2,"name":"研修・セミナー","item":SITE+"training.html"},
            {"@type":"ListItem","position":3,"name":crumb,"item":SITE+name}]},
          {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":re.sub("<[^>]+>","",a)}} for q,a in faqs]}]
    if service: ld.append({"@context":"https://schema.org","@type":"Service","name":service,"serviceType":"住宅営業研修","description":desc,"url":SITE+name,"areaServed":"JP","provider":{"@type":"Organization","name":"MARKEY CONSULTING","url":SITE}})
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', lambda m: "".join(f'<script type="application/ld+json">\n{json.dumps(x, ensure_ascii=False)}\n</script>\n' for x in ld), s, count=1, flags=re.S)
    s = s.replace("</head>", CSS + "</head>", 1)
    a = s.index('<div style="position: relative; max-width: 1360px; margin: 0 auto; padding: 56px 40px 96px'); b = s.index("</header>")
    chips = "".join(f'<span style="display: inline-block; padding: 10px 18px; background: rgba(255,255,255,0.08); border: 1px solid rgba(201,168,106,0.6); font-size: 16px; font-weight: 900">{t}</span>' for t in tags)
    hero = (f'<div style="position: relative; max-width: 1360px; margin: 0 auto; padding: 48px clamp(22px, 4vw, 40px) 80px; box-sizing: border-box">'
      f'<p style="margin: 0; display: flex; flex-wrap: wrap; align-items: center; gap: 10px 16px"><a href="training.html" style="color: #DCE2EA; font-size: 15px; font-weight: 700; text-decoration: none">← 研修・セミナー</a><span style="font-family: \'Archivo\', sans-serif; font-stretch: 125%; font-weight: 800; font-size: 18px; letter-spacing: 0.12em; color: #C9A86A">TRAINING</span></p>'
      f'<h1 style="margin: 20px 0 0; max-width: 16em; font-weight: 900; font-size: clamp(32px, 4.2vw, 60px); line-height: 1.32; letter-spacing: -0.02em">{h1}</h1>'
      f'<p style="margin: 24px 0 0; max-width: 38em; font-size: 18px; {BODY}; color: #EEF2F7">{lead}</p><div style="margin-top: 30px; display: flex; flex-wrap: wrap; gap: 10px">{chips}</div></div>\n')
    s = s[:a] + hero + s[b:]
    s = s.replace("assets/photo_closing.jpg", "assets/" + img, 1)
    # 講師欄は残し、セミナー用の本文だけ入れ替える
    st = s.index('<section aria-label="開催終了のお知らせ"')
    sp = s.index('<section style="background: #0C1A31; color: #FFFFFF; padding: 112px 0'); 
    s = s[:st] + body + s[sp:]
    (ROOT / name).write_text(s, encoding="utf-8")

STYLE = sec("STYLE", "選べる3つの形", p("内容、人数、日数は、会社の状況に合わせて組み立てます。まずはお話を聞かせてください。") + cards([
  ("スポット研修","約2時間・オンライン。全体の考え方を短い時間でつかみます。"),
  ("本研修","4時間以上・ロープレ形式。話し方を、その場でくり返し練習します。"),
  ("個社研修","会社に伺って実施します。自社の状況に合わせて内容を作ります。")]), "#F4F6F9")
def links(items): return sec("RELATED", "あわせて読む", '<ul class="tr-links">' + "".join(f'<li><a href="{u}">{t}</a></li>' for u, t in items) + '</ul>', "#F8F6F1")
def track(theme):
    return sec("TRACK RECORD", "住宅会社で、続けてきた研修です", p(f"2024年から2026年12月までに、住宅会社で{TOTAL}の営業研修を行ってきました。{theme}は、その中でくり返し扱っているテーマです。") +
      '<p class="tr-note">研修先の会社名と内容は、守秘のため公開していません。<a href="training-results.html" style="color:#145BCE">研修の実績を見る</a></p>')
# 1 競合対策
F = [("大手ハウスメーカーとローコストでは、対策は違いますか？","違います。大手には自社の提案力や担当者の対応、ローコストには暮らし始めてからの費用や満足度など、比べていただく点を変えます。研修では、実際に競合することの多い会社を2〜3社決めて準備します。"),
     ("他社の悪いところを伝える研修ですか？","いいえ。他社の悪口は、自分の価値を下げてしまいます。事実を伝えたうえで、自社の考えをお客様に選んでいただく話し方を練習します。"),
     ("営業が3人しかいなくても受けられますか？","受けられます。オンラインのスポット研修から始める会社もあります。人数が少ない場合の進め方は、ご相談ください。")]
page("training-competitor.html","住宅営業の競合対策研修｜大手・ローコストに負けない商談の作り方｜MARKEY CONSULTING",
 "住宅会社向けの競合対策研修です。よく競合する会社を決め、強みと弱みを書き出し、自社が選ばれる商談の順番とトークをロープレで練習します。身につくことと、研修の形をご案内します。",
 "競合対策研修","住宅営業の<wbr><span style=\"color: #C9A86A\">競合対策研修</span>","よく競合する会社を実際に決めて、自社が選ばれる話し方を、その場で作って練習する研修です。価格で比べられて負けることが増えた住宅会社に向いています。",
 ["大手・ローコスト・建売に対応","ロープレ形式"],"photo_team.jpg",
 sec("PROBLEM","こんな負け方が増えていませんか", cards([
  ("最後に、金額だけで決められる","何度も打ち合わせをしたのに、「他社さんの方が安かったので」と断られてしまう。"),
  ("競合の名前を聞くだけで終わる","どの会社と比べているかは聞けても、何が良いと感じているのかまで聞けていない。"),
  ("営業によって、言うことが違う","自社の強みを、人によってばらばらに説明している。店長も、誰が何を話しているか分からない。")]), "#F8F6F1")
 + sec("APPROACH","競合対策は、競合する前に決まります", p("他社の見積りが出てから慌てても、比べられるのは金額だけになります。なので、初回の接客から「何で比べていただくか」を決めておくことが重要です。相手の得意なところで張り合わず、自社が強いところでお客様に比べていただく流れを作ります。"))
 + sec("GOAL","この研修で身につくこと", cards([
  ("比べられ方を、自社で決める","金額だけで比べられる前に、何を見て選んでいただくかを決めておけるようになります。"),
  ("自社の強みを、自分の言葉で話す","営業全員が、同じ強みを、お客様に伝わる言葉で話せるようになります。"),
  ("その場で返せるようになる","他社の名前が出たときに慌てないように、ロープレでくり返し練習します。")]))
 + track("競合対策") + STYLE
 + sec("FAQ","よくある質問",faq(F))
 + links([("toryumon/column/win-against-competitors.html","住宅営業で競合に勝つ準備：後出しじゃんけんと「自社の土俵」で選ばれる"),("toryumon/column/competitor-response.html","他社の悪口は、自分の価値を下げる：事実と「想い」で差別化する"),("training-closing.html","クロージング研修"),("training-land.html","土地なしのお客様への対応研修")]),
 F,"競合対策研修")

# 2 クロージング
F = [("押しの強い営業になる研修ですか？","いいえ。お客様に残っている不安を確かめて、一つずつ解消していく研修です。無理に決めていただくと、契約のあとのキャンセルにもつながります。"),
     ("新人でも受けられますか？","受けられます。新人は、毎回の商談で次の約束をいただくところから練習します。中堅の方は、「検討します」と言われたあとの進め方を中心に行います。"),
     ("研修のあと、社内では何を続ければいいですか？","週に1回でいいので、店長が一人ずつ、今のお客様に残っている不安を一緒に確認してください。研修で使う確認の項目は、そのまま社内で使えます。")]
page("training-closing.html","住宅営業のクロージング研修｜「検討します」で終わらせない商談へ｜MARKEY CONSULTING",
 "住宅会社向けのクロージング研修です。お客様に残る不安の見つけ方、「検討します」と言われたあとの聞き方、小さな合意の重ね方をロープレで練習します。身につくことと、研修の形をご案内します。",
 "クロージング研修","住宅営業の<wbr><span style=\"color: #C9A86A\">クロージング研修</span>","最後の一押しを強くする研修ではありません。お客様に残っている不安を見つけて、一つずつ解消し、納得して決めていただくための研修です。",
 ["新人から店長まで","ロープレ形式"],"photo_closing.jpg",
 sec("PROBLEM","こんなところで止まっていませんか", cards([
  ("「検討します」のあとが続かない","何を検討するのかを聞けないまま、連絡が取れなくなってしまう。"),
  ("契約の話を切り出せない","断られるのが怖くて、いつまでもプランの修正が続いてしまう。"),
  ("最後の場面だけで頑張っている","途中の確認がないので、最後の商談で初めて家族の反対やお金の不安が出てくる。")]), "#F8F6F1")
 + sec("APPROACH","決まらない理由は、最後の商談より前にあります", p("土地、建物、お金、時期、家族、会社や担当者への信頼。このどれかに不安が残っていると、お客様は決められません。最後にまとめて聞くのではなく、毎回の商談で確かめて、小さな合意を重ねていくことが重要です。"))
 + sec("GOAL","この研修で身につくこと", cards([
  ("残っている不安に気づく","お客様が決められない理由を、早い段階で見つけられるようになります。"),
  ("「検討します」のあとを聞ける","気になっている点を、自然に聞けるようになります。"),
  ("最後に頑張らない商談を作る","毎回の商談で確認を重ねて、納得して決めていただく流れを作れるようになります。")]))
 + track("クロージング") + STYLE
 + sec("FAQ","よくある質問",faq(F))
 + links([("toryumon/column/closing-tips.html","住宅営業のクロージング：基準を「今」に定めてから、最後の一押し"),("toryumon/column/kentou-shimasu.html","「検討します」は断り文句？住宅営業で言われたときの本当の意味と返し方"),("toryumon/column/test-closing.html","住宅営業のテストクロージング：お客様に答えていただく質問例"),("training-competitor.html","競合対策研修")]),
 F,"クロージング研修")

# 3 土地
F = [("土地の仕入れや、不動産の知識を学ぶ研修ですか？","仕入れの研修ではありません。土地が決まっていないお客様と、土地探しから契約まで進める営業の研修です。必要な土地の基礎知識も扱います。"),
     ("不動産部門がない会社でも受けられますか？","受けられます。不動産会社とどう連携して、土地案内に自社の営業がどう関わるかも一緒に整理します。"),
     ("土地が出てこない地域でも効果はありますか？","条件に合う土地が少ない地域ほど、お客様の優先順位を先に決めておくことが重要になります。効果は地域の状況や会社の体制によって変わるので、事前にお話を伺います。")]
page("training-land.html","土地なし客への住宅営業研修｜土地案内・予算・買い時の伝え方｜MARKEY CONSULTING",
 "土地が決まっていないお客様への対応を学ぶ、住宅会社向けの研修です。土地案内、予算の組み立て方、買い時の伝え方をロープレで練習します。身につくことと、研修の形をご案内します。",
 "土地なしのお客様への対応研修","土地なし客への<wbr><span style=\"color: #C9A86A\">住宅営業研修</span>","土地が決まっていないお客様を、「土地が見つかったら連絡してください」で終わらせないための研修です。土地案内から契約までの進め方を、ロープレで練習します。",
 ["土地案内・予算・時期","ロープレ形式"],"boss_seminar.jpg",
 sec("PROBLEM","土地探しで、止まっていませんか", cards([
  ("土地情報を送るだけになっている","条件に合う土地を送り続けても、返事が来なくなってしまう。"),
  ("良い土地が、いつまでも決まらない","希望の条件が多すぎて、100点の土地を待ち続けている。"),
  ("土地にお金を使いすぎる","土地が決まったときには、建物の予算が足りなくなっている。")]), "#F8F6F1")
 + sec("APPROACH","土地を探す前に、決めておくことがあります", p("土地案内の前に、優先順位と予算、見に行ったときに何を基準に決めるかを、お客様と先に話しておくことが重要です。準備をしないまま現地に行くと、良い土地でも「もう少し見てから」になってしまいます。"))
 + sec("GOAL","この研修で身につくこと", cards([
  ("土地案内を、営業の強みにする","現地で暮らしのイメージまで伝えられるようになります。"),
  ("総額で考えていただく","土地だけでなく、建物と毎月の支払いまで含めて話せるようになります。"),
  ("時期の話を、事実で伝える","不安をあおらずに、判断の材料をお渡しできるようになります。")]))
 + track("土地なしのお客様への対応") + STYLE
 + sec("FAQ","よくある質問",faq(F))
 + links([("toryumon/column/land-tour-advantage.html","土地案内は、差別化になる：イメージできないものは、お客様は買えない"),("toryumon/column/money-plan-first.html","資金計画は先に話す：予算の話を後回しにしない理由"),("training-closing.html","クロージング研修"),("training-competitor.html","競合対策研修")]),
 F,"土地なしのお客様への対応研修")

# 4 実績
F = [("会社名は教えてもらえますか？","守秘のため、公開していません。ご相談いただいた場合も、ほかの会社名や個別の内容はお伝えしていません。同じように、御社の内容も外には出しません。"),
     ("1回だけの研修も頼めますか？","頼めます。ただ、研修は1回聞いただけでは身につきにくいので、間に練習をはさんで数回に分ける会社が多くなっています。"),
     ("若手だけの研修もできますか？","できます。3日間の合宿で基礎をまとめて学ぶ形と、月に1回ずつ続ける形があります。")]
page("training-results.html","住宅営業研修の実績｜住宅会社で50回以上｜MARKEY CONSULTING",
 "MARKEY CONSULTINGの住宅営業研修の実績です。2024年から2026年12月までに、住宅会社で50回以上の営業研修を行いました。扱ってきたテーマ、対象、研修の形をご案内します。",
 "研修の実績","住宅営業研修の<wbr><span style=\"color: #C9A86A\">実績</span>","住宅会社の営業研修を、毎月続けています。2024年から2026年12月までに、50回以上行いました。",
 ["50回以上","住宅会社に特化","全体研修・若手研修・合宿"],"photo_study.jpg",
 sec("THEME","扱ってきたテーマ", cards([
  ('<a href="training-competitor.html" style="color:inherit">競合対策</a>',"比べられたときに、自社を選んでいただくための研修です。"),
  ('<a href="training-closing.html" style="color:inherit">クロージング</a>',"お客様の不安を解消し、納得して決めていただくための研修です。"),
  ('<a href="training-land.html" style="color:inherit">土地なしのお客様への対応</a>',"土地探しから契約まで進めるための研修です。"),
  ("ファンになっていただく営業","価格が上がっても、選んでいただくための研修です。"),
  ("SPIN・ヒアリング","お客様の困りごとを、質問で引き出すための研修です。"),
  ("購買心理の基礎","新人や若手が、お客様の気持ちの動きを学ぶ研修です。")]), "#F8F6F1")
 + sec("FOR","対象に合わせて行っています", cards([
  ("営業全体の研修","月に1回など、続けて行う会社が中心です。"),
  ("若手・新人の研修","基礎から順番に、数か月かけて学びます。"),
  ("3日間の営業合宿","短い期間に集中して、ロープレまで行います。")])
  + '<p class="tr-note">※研修先の会社名と、研修の細かい内容は、守秘のため公開していません。回数には、前の屋号で活動していた時期も含みます。</p>')
 + STYLE + sec("FAQ","よくある質問",faq(F)),
 F,None)
print("ok")
