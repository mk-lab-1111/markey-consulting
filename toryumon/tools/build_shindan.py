#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
住宅営業登竜門「営業診断」ページを作る
  python3 toryumon/tools/build_shindan.py
→ toryumon/shindan/index.html

質問・結果の文章は、このファイルの QUESTIONS / STAGES / FW を直してから実行する。
中身は鶴田のX投稿・成約フレームワークから作る（架空の事例・数字は書かない）。
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_column as bc  # noqa: E402

FORM = "https://docs.google.com/forms/d/e/1FAIpQLSeXdA2M9X1K752HWGvotF7mZeCLgl6GpLEEfQO9IqVgEXFgvA/viewform"
URL = "https://markey-consulting.com/toryumon/shindan/"

# 5つの成約フレームワーク（成長の順番＝結果を表示する順番）
ORDER = ["look", "mind", "skill", "plan", "crm"]

# ---------- 質問 ----------
# kind "count"：年間受注棟数（選択肢ごとに加点）
# kind "freq" ：5段階（0〜2点）× add の重み を fw に加点
QUESTIONS = [
    {"kind": "count", "q": "この1年の受注棟数は？",
     "opts": [
         {"label": "3棟以下", "stage": 0, "add": {"look": 2, "mind": 2}},
         {"label": "4〜5棟", "stage": 1, "add": {"skill": 2}},
         {"label": "6〜8棟", "stage": 2, "add": {"plan": 2}},
         {"label": "9〜11棟", "stage": 3, "add": {"crm": 2}},
         {"label": "12棟以上", "stage": 4, "add": {"look": 1, "plan": 1, "crm": 1}},
     ]},
    {"kind": "freq", "q": "毎月の案件が少なくて困っている。商談が2回目・3回目で、連絡がつながらなくなってしまう。追客が苦手",
     "add": {"crm": 1, "look": 0.5, "plan": 0.5, "skill": 0.5}},
    {"kind": "freq", "q": "競合と比べられると、負けることが多い。最後は価格の話になってしまう",
     "add": {"plan": 1, "look": 0.5, "crm": 0.5}},
    {"kind": "freq", "q": "初回の来場から、次回のアポが取れない。2回目の来場につながらない",
     "add": {"look": 1, "skill": 1, "plan": 1}},
    {"kind": "freq", "q": "契約は取りたいと思っているが、なかなか努力ができない。本気を出せない",
     "add": {"mind": 1, "plan": 0.5}},
    {"kind": "freq", "q": "商談で、自分が話している時間のほうが長い。ヒアリングが質問攻めになりがちで、お客様の本音を聞き出せない",
     "add": {"skill": 1, "plan": 0.5}},
    {"kind": "freq", "q": "「検討します」「もう少し考えます」で、商談が止まることが多い",
     "add": {"plan": 1, "mind": 1, "skill": 1}},
    {"kind": "freq", "q": "月末になると、無理やりクロージングをかけることが多い",
     "add": {"crm": 1, "plan": 0.5, "mind": 0.5}},
    {"kind": "freq", "q": "集客が少ない期間は、数字がガクッと下がってしまう",
     "add": {"crm": 1}},
    {"kind": "freq", "q": "月末に契約予定だった案件が、どんどん飛んでいく（延期・失注になる）",
     "add": {"plan": 1, "crm": 0.5, "mind": 0.5}},
    {"kind": "freq", "q": "土地なしのお客様が苦手。土地を案内しても、一発で買付けまで進められない",
     "add": {"skill": 1, "plan": 0.5}},
]
# 左＝問題なし → 右＝いちばん問題（5段階）。点数は 0〜2
FREQ = [("ない", 0), ("あまりない", 0.5), ("ときどき", 1), ("よくある", 1.5), ("かなりある", 2)]

# ---------- 年間棟数ごとの見立て ----------
STAGES = [
    {"title": "まず「土台」をつくる段階です",
     "body": "年間3棟以下のときは、トークや知識より先に、もっと手前でつまずいていることがほとんどです。**お客様は、商品より先に「あなた」を見ています。**そして、断られることを否定と受け取ると、無意識に契約にブレーキを踏んでしまいます。==見た目と振る舞い、そして「売れるマインド」。==この2つが整うと、同じ商談でも、お客様の反応が変わり始めます。"},
    {"title": "「話す営業」から「聞く営業」へ変わる段階です",
     "body": "年間4〜5棟は、お客様に選ばれ始めている証拠です。次の壁は、営業知識・営業スキルです。==売れない営業ほど説明し、売れる営業ほど説明が短く、質問が多い==ものです。ヒアリングで、お客様の言葉の裏にある本当の願いにたどり着けるようになると、提案の手応えが変わります。"},
    {"title": "商談を「設計」する段階です",
     "body": "年間6〜8棟は、一つひとつの商談はできている段階です。ここからの差は、商談戦略です。次に何を話し、どこで「はい」をもらい、競合とどの土俵で戦うか。==戦略で負けた場面は、戦術では取り返せません。==流れを設計できると、価格で比べられる商談が減っていきます。"},
    {"title": "見込みを「育てる」段階です",
     "body": "年間9〜11棟は、商談の力は十分についています。ここからの伸びしろは、顧客管理です。住宅は検討期間が長い商品で、**決まる人は接触回数が多いだけ**のことがほとんどです。中長期のお客様を管理し、情報を届け続けると、月末に無理をしなくても契約が続く状態に近づきます。"},
    {"title": "一通りできている。ここから先は「別の次元」の段階です",
     "body": "年間12棟以上は、5つの力が一通りそろっている段階です。それでも数字が伸び悩むなら、**足りないのはクロージング力か、商談戦略のどちらか**です。クロージング力を上げるには、アピアランス・トナリティをもう一段上げる必要があります。簡単に言えば、==雰囲気と話し方が「カリスマクラス」にならないと、12棟から先には行きません。==同時に、契約率を高めるには、失注をほとんどなくさなければなりません。そのためには商談戦略を大きく引き上げること。そして多くの場合、中長期のお客様や紹介が取れておらず、顧客管理が甘くなっています。ここまで来ている人は多くありません。だからこそ、自分の勝ちパターンを言葉にして、もう一段上を目指してください。"},
]

# ---------- フレームワークごとの結果 ----------
FW = {
    "look": {
        "name": "アピアランス・トナリティ",
        "color": "#7A5A10",
        "lead": "お客様は、商品の前に「あなた」を見ています",
        "signs": ["来場直後から、お客様の表情が硬いまま", "2回目の来場につながらないことが多い",
                  "初回接客で、何を話しても手応えがない", "成績は出ているのに、最後の一押しで決めきれない"],
        "body": [
            "**人は、会って数秒で相手を判断します。**靴、表情、姿勢、清潔感、声のトーン、目線。お客様はその瞬間に「この人に任せて大丈夫か」「この人と商談するか、しないか」を見極めています。",
            "特に検討の初期は、奥様の意見が強いことが多いものです。初回で奥様のお眼鏡にかなわず、==候補から外されると、そのお客様は二度と戻ってきません==。次回のアポが取れないのは、トークの問題ではなく、その手前で外されているからかもしれません。",
            "そして、トップクラスになるほど、ここがもう一度問われます。**クロージング力を決めるのは、最後は雰囲気と話し方です**。逆に言えば、ここを極めれば圧倒的に有利になります。==「感じのいい営業」は、生まれ持った愛想ではなく、設計できるもの==です。まずは商品の前に、お客様の警戒を解くことから始めてください。",
        ],
        "todo": ["来場直後に「今日は決めなくて大丈夫ですよ」と伝える", "靴・爪・持ち物を、商談の前に必ず確かめる",
                 "声を「少し明るく」、大事なことほどゆっくり話す"],
        "arts": [("first-contact-30sec", "初回接客は最初の30秒で決まる"), ("first-contact-tips", "住宅営業の初回接客のコツ"),
                 ("cleanliness-hands-feet", "清潔感は「足元と手元」で決まる")],
    },
    "mind": {
        "name": "営業マインド",
        "color": "#111111",
        "lead": "契約が欲しいのに、自分でブレーキを踏んでいませんか",
        "signs": ["契約は取りたいのに、なかなか努力ができない。本気を出せない", "断られた商談を、しばらく引きずってしまう", "「今日は決めなくていいか」と、自分から話を終わらせてしまう",
                  "勧めることが、売り込みのように感じてしまう", "面倒な確認を省いて、短期でばばっと決めにいってしまう"],
        "body": [
            "断られることを「否定」と受け取る人は、次の商談で、**無意識に踏み込めなくなります**。自信がないと、商品を勧めること自体を「売り込み」だと感じてしまいます。",
            "すると、契約そのものを、無意識に怖がるようになります。==契約が欲しいのに、ブレーキを踏んでいる状態==です。この状態では、トークや知識をいくら足しても、最後の一歩が出ません。",
            "マインドは、丁寧さにも表れます。月末の契約予定が飛ぶ人は、面倒な確認を省いて、短期でばばっと取りにいく癖がついていることがあります。ハードルを一つずつ確かめ、ミスをなくそうとする姿勢は、**テクニックではなく、自分をコントロールするマインドの問題**です。",
            "==お客様は、商品ではなく「営業の自信」を買っています。==提案は売り込みではなく、お客様の人生に関わる仕事への責任です。まずは自分が、自社の家に惚れ込むこと。ここが変わると、同じ言葉でも、お客様への届き方が変わります。",
        ],
        "todo": ["自社の家の「自分が本当に好きなところ」を3つ書き出す", "断られた商談は、気持ちではなく事実として記録する",
                 "1日5分、その日の商談を振り返る"],
        "arts": [("confidence-and-trust", "お客様は「営業の自信」を買っている"), ("proposal-is-responsibility", "提案は「売り込み」ではなく「責任」"),
                 ("contract-5-causes", "住宅営業が売れない5つの原因")],
    },
    "skill": {
        "name": "営業知識・営業スキル",
        "color": "#C2273F",
        "lead": "ヒアリング力が足りず、お客様のことを知らないまま提案していませんか",
        "signs": ["商談のあと、自分が話した時間のほうが長かった", "お客様の休日の過ごし方や、要望の理由を言えない",
                  "ヒアリングが、取り調べのようになってしまう", "次回のアポにつながる話を、ヒアリングで拾えていない", "土地なしのお客様が苦手で、土地案内から買付けまで進められない"],
        "body": [
            "**売れない営業ほど、説明しています。**展示場で話し倒している営業の共通点は、お客様を見ていないことです。お客様を見ていないから、良い提案ができません。",
            "==営業は、話す仕事ではなく、聞く仕事です。==トップ営業ほど説明が短く、質問が多いものです。「広いリビングがほしい」という言葉の裏には、子どもを伸び伸び育てたい、家族と過ごす時間を増やしたい、といった本当の願いがあります。**本当の願いは、理由に紐づいています。**",
            "ヒアリングは、質問の数ではなく順番と聞き方で深さが変わります。**理由を伝え、許可をもらい、返答に反応する。**この3つだけで、質問攻めは会話に変わります。",
            "土地なしのお客様が苦手なのは、==土地なしの「王道の売り方」を知らない==からです。イメージできない土地は、お客様も判断できません。土地の基本を一言で説明でき、土地案内で暮らしを想像していただけると、一発で買付けまで進められるようになります。",
        ],
        "todo": ["要望が出たら「ご理由を伺ってもいいですか？」と聞く", "間取りの前に、休日の過ごし方を聞く",
                 "商談のあと、話した時間と聞いた時間を比べる"],
        "arts": [("hearing-tips", "住宅営業のヒアリングのコツ"), ("overexplaining", "売れる住宅営業と売れない住宅営業の違い"),
                 ("land-tour-advantage", "土地案内は、差別化になる")],
    },
    "plan": {
        "name": "商談戦略",
        "color": "#17547E",
        "lead": "その場の流れで話して、最後に価格で比べられていませんか",
        "signs": ["次回のアポにつながる「次に会う理由」を、商談の中で作れていない", "毎回その場の思いつきで話していて、商談の流れを決めていない", "最後は他社との価格比べや、値引きの話になる",
                  "「検討します」と言われて、そのまま止まる", "月末の契約予定が、直前で延期や失注になる"],
        "body": [
            "次に何を話すか、基本の流れを設計しているでしょうか。==営業は結局、「はい」をもらう仕事です。==何でお客様に感動していただき、どういう言葉で「はい」をもらうか。小さなYESを重ねた先に、最後の「このまま進めて良いですか」への「はい」があります。",
            "競合に負けるときは、ファン化が弱く、アンカリング（比べる基準を先に置くこと）ができておらず、**相手の土俵で戦っている**ことが多いものです。強みを語る前に、お客様が比べる基準を置く。価格は、価値が伝わってから見せる。**ファン化が先、見積もりが後。**この順番が崩れると、どれだけ良い家でも、価格で比べられてしまいます。==価格で負けるのは、ファン化が弱く、付加価値を足せていないから==です。",
            "月末に契約予定がどんどん飛んでいくのは、==ハードルの押さえが甘いまま、クロージングに入っている==からです。資金、土地、親の意見、時期、競合。契約を止める要因を、内諾の前に一つずつ外しておく。「検討します」は、断り文句ではなく「まだ不安がある」という合図です。クロージングは最後に頑張るものではなく、不安を一つずつ消していくもの。**不安がゼロになれば、契約です。**",
        ],
        "todo": ["契約予定のお客様のハードル（資金・土地・親・時期・競合）を、内諾の前に書き出して確かめる", "次の商談の流れを書き出し、どこで「はい」をもらうか決める", "他社と比べられたら、まず「どのポイントで比べていますか？」と聞く",
                 "見積もりは、価値が伝わってから出す"],
        "arts": [("closing-tips", "住宅営業のクロージング"), ("anchoring", "住宅営業のアンカリング"),
                 ("win-against-competitors", "住宅営業で競合に勝つ準備")],
    },
    "crm": {
        "name": "顧客管理",
        "color": "#4A2E6E",
        "lead": "月末に追い込まれるのは、見込みを育てていないからかもしれません",
        "signs": ["1回商談して音沙汰がないお客様を、そのままにしている", "月末になると、無理やりクロージングをかけている",
                  "毎月、案件がゼロからのスタートになる", "集客が少ない時期に、数字がガクッと下がる", "OBのお客様からの紹介が、ほとんど出ない"],
        "body": [
            "住宅は、検討期間が数か月から数年にわたる商品です。1回で決まらないのが普通で、**決まる人は、ただ接触回数が多いだけ**ということが少なくありません。==見込みが薄いのではなく、接触が足りていないだけ==のことが、本当に多いのです。",
            "月末に無理やりクロージングをかけるのは、案件が少なく、来月以降の見込みが手元にないからです。集客が少ない時期に数字がガクッと下がるのも同じで、中長期のお客様を管理できていないと、その月の集客に成績が左右されてしまいます。押されたお客様は引き、案件はまたゼロに戻ります。この繰り返しから抜けるには、中長期のお客様を管理し、育てていくことが欠かせません。",
            "**「売り込みは嫌われ、情報は感謝される」。**催促ではなく、商談で出た話題をもとに役立つ情報を届け続ける。お客様の気持ちが上がった瞬間に、ちょうど届く。それが、==月末に無理をしなくても契約が続く営業の仕組み==です。",
        ],
        "todo": ["紹介は契約日から動く。契約のお客様に、紹介のお願いの準備をしておく", "連絡が途絶えたお客様を書き出し、ランク分けする", "追客は「その後いかがですか」ではなく、情報提供で送る",
                 "受注は再来場の回数に比例する。来月の商談数を先に決める"],
        "arts": [("follow-up", "住宅営業の追客"), ("referral-ask", "住宅営業で紹介が出る人の一言"),
                 ("kpi-return-visits", "受注は「再来場の回数」に比例する")],
    },
}

CSS = """
.sd-hero{position:relative;overflow:hidden;background:radial-gradient(120% 150% at 82% 0%,#1D469A 0%,#12306E 34%,#0B1B45 66%,#070F28 100%);border-bottom:4px solid #C9962E;color:#FFF}
.sd-hero .in{max-width:880px;margin:0 auto;padding:40px 20px 0;display:flex;align-items:flex-end;gap:10px}
.sd-hero .tx{flex:1 1 auto;padding-bottom:36px;min-width:0}
.sd-hero .man{flex:0 0 auto;width:230px;align-self:flex-end}
.sd-hero .man img{display:block;width:100%;height:auto}
.sd-hero .kk{display:inline-block;font-size:12px;font-weight:700;letter-spacing:.18em;color:#0B1B45;background:linear-gradient(90deg,#C9962E,#F0CB6A,#C9962E);padding:5px 12px}
.sd-hero .brand{font-family:"Shippori Mincho",serif;font-size:22px;font-weight:800;line-height:1.3;color:#F0CB6A;letter-spacing:.06em}
.sd-hero .brand span{display:inline-block;margin-top:4px;font-size:54px;letter-spacing:.08em;background:linear-gradient(180deg,#FFF1C4,#F0CB6A 45%,#C9962E);-webkit-background-clip:text;background-clip:text;color:transparent}
.sd-hero h1{margin-top:18px;font-family:"Shippori Mincho",serif;font-size:30px;line-height:1.45;color:#FFF}
.sd-hero .cp{margin-top:16px;font-family:"Shippori Mincho",serif;font-size:21px;font-weight:800;line-height:1.75;color:#FFF;border-left:4px solid #C9962E;padding-left:14px;text-shadow:0 0 14px rgba(240,203,106,.35)}
.sd-hero .cp strong em{font-style:normal;font-size:1.18em;background:linear-gradient(180deg,#FF9A9A 0%,#F03A4A 55%,#C2273F 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 0 12px rgba(240,58,74,.55))}
.sd-hero .sp{margin-top:10px;font-size:15px;font-weight:700;color:#F0CB6A}
.sd-hero .cp strong{display:inline-block;margin-top:4px;font-size:27px;font-weight:800;background:linear-gradient(180deg,#FFF6D6,#F0CB6A 50%,#C9962E);-webkit-background-clip:text;background-clip:text;color:transparent;text-shadow:none;filter:drop-shadow(0 0 10px rgba(240,203,106,.45))}
.sd-hero h1 b{color:#F0CB6A}
.sd-hero p{margin-top:14px;font-size:15px;line-height:1.95;color:#DCE3F2}
.sd-hero .pts{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}
.sd-hero .pts span{font-size:12px;font-weight:700;border:1px solid rgba(240,203,106,.7);color:#F0CB6A;padding:4px 10px}
.sd-band{height:8px;background:linear-gradient(90deg,#8A6516,#F0CB6A 30%,#C9962E 60%,#F7DE93 80%,#8A6516)}
.sd-wrap{max-width:820px;margin:0 auto;padding:0 18px}
.sd-prog{position:sticky;top:0;z-index:5;background:#0B1B45;padding:10px 18px;color:#F0CB6A;font-size:13px;font-weight:700;display:flex;align-items:center;gap:12px}
.sd-prog .sd-pbar{flex:1;height:6px;background:rgba(255,255,255,.18)}
.sd-prog .sd-pbar i{display:block;height:100%;width:0;background:linear-gradient(90deg,#C9962E,#F0CB6A);transition:width .3s}
.sd-q{position:relative;border:1px solid #DCD6C8;border-left:5px solid #C9962E;background:#FFF;padding:20px 18px;margin-top:16px;box-shadow:0 4px 14px rgba(11,27,69,.06);transition:opacity .2s}
.sd-q.done{opacity:.72}
.sd-q p.q{font-size:16px;font-weight:700;line-height:1.75;color:#0B1B45}
.sd-q .n{display:inline-flex;align-items:center;justify-content:center;width:30px;height:30px;border-radius:50%;background:#0B1B45;color:#F0CB6A;font-family:Archivo,sans-serif;font-weight:800;font-size:13px;margin-right:10px;vertical-align:2px}
.sd-scale{display:flex;gap:6px;margin-top:16px}
.sd-scale button{flex:1 1 0;min-height:58px;border:2px solid var(--c);background:#FFF;color:#0B1B45;font-size:12px;font-weight:700;line-height:1.3;cursor:pointer;font-family:inherit;padding:6px 2px}
.sd-scale button .d{display:block;width:12px;height:12px;border-radius:50%;background:var(--c);margin:0 auto 5px}
.sd-scale button.on{background:var(--c);color:#FFF}
.sd-scale button.on .d{background:#FFF}
.sd-ends{display:flex;justify-content:space-between;margin-top:6px;font-size:11px;color:#8A8A8A}
.sd-cnt{display:flex;flex-wrap:wrap;gap:8px;margin-top:16px}
.sd-cnt button{flex:1 1 120px;min-height:50px;border:2px solid #0B1B45;background:#FFF;color:#0B1B45;font-size:15px;font-weight:700;cursor:pointer;font-family:inherit}
.sd-cnt button.on{background:#0B1B45;color:#F0CB6A}
.sd-go{display:block;width:100%;max-width:480px;margin:30px auto 0;background:linear-gradient(90deg,#C9962E,#F0CB6A,#C9962E);color:#0B1B45;font-size:18px;font-weight:900;padding:19px;border:0;cursor:pointer;font-family:inherit;letter-spacing:.06em}
.sd-go.wait{background:#BFB8A6;color:#FFF}
.sd-q.miss{border-color:#C2273F;border-left-color:#C2273F;box-shadow:0 0 0 3px rgba(194,39,63,.18)}
.sd-q.miss p.q::after{content:"未回答";display:inline-block;margin-left:8px;font-size:11px;font-weight:700;color:#FFF;background:#C2273F;padding:2px 7px;vertical-align:2px}
.sd-miss{margin-top:24px;padding:12px 14px;background:#FDECEE;border:1px solid #C2273F;color:#8E1A2C;font-size:14px;line-height:1.8;text-align:center}
.sd-res mark{background:linear-gradient(transparent 55%,#FFE56B 55%);color:inherit;padding:0 1px}
.sd-res b{font-weight:900}
.sd-top{margin-top:34px;background:radial-gradient(120% 150% at 82% 0%,#1D469A 0%,#12306E 34%,#0B1B45 66%,#070F28 100%);color:#FFF;padding:26px 22px;border:1px solid #C9962E;outline:3px solid #0B1B45;outline-offset:-8px}
.sd-top .lb{font-size:12px;font-weight:700;letter-spacing:.2em;color:#F0CB6A}
.sd-top h2{margin-top:10px;font-family:"Shippori Mincho",serif;font-size:25px;line-height:1.5;color:#FFF}
.sd-top p{margin-top:12px;font-size:15px;line-height:2;color:#E3E8F4}
.sd-top b{color:#FFF}
.sd-top mark{background:linear-gradient(transparent 58%,rgba(240,203,106,.55) 58%);color:#FFF}
.sd-weak{margin-top:18px;padding:16px 18px;border-top:1px solid rgba(240,203,106,.5)}
.sd-weak .h{font-size:13px;font-weight:700;color:#F0CB6A}
.sd-tags{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.sd-tags span{font-size:15px;font-weight:900;padding:7px 12px;background:#F0CB6A;color:#0B1B45}
.sd-tags span.w{background:transparent;color:#F0CB6A;border:1px solid #F0CB6A;font-weight:700}
.sd-bars{margin-top:20px;background:#FFF;padding:16px 16px 18px;border:1px solid #DCD6C8}
.sd-bar{display:flex;align-items:center;gap:10px;margin-top:9px;font-size:13px}
.sd-bar .t{flex:0 0 150px;font-weight:700;color:#0B1B45}
.sd-bar .g{flex:1;height:12px;background:#EEE9DD}
.sd-bar .g i{display:block;height:100%}
.sd-bar .s{flex:0 0 64px;text-align:right;font-weight:900}
.sd-card{border:1px solid #DCD6C8;background:#FFF;margin-top:24px;box-shadow:0 6px 18px rgba(11,27,69,.07)}
.sd-card .hd{color:#FFF;padding:16px 20px;border-bottom:4px solid #C9962E}
.sd-card .hd .lb{font-size:12px;font-weight:700;letter-spacing:.08em;color:#F0CB6A}
.sd-card .hd .nm{font-size:22px;font-weight:900;margin-top:4px}
.sd-card .bd{padding:18px 20px 22px}
.sd-card .bd p{font-size:15px;line-height:2.05;margin-top:13px}
.sd-card .bd .lead{font-size:18px;font-weight:900;line-height:1.7;margin-top:0;color:#0B1B45}
.sd-card ul{margin-top:10px;padding:12px 14px;list-style:none;background:#FBF8F0;border-left:3px solid #C9962E}
.sd-card li{font-size:14px;line-height:1.9;padding-left:1.3em;text-indent:-1.3em}
.sd-card h3{font-size:14px;margin-top:20px;color:#0B1B45}
.sd-course{display:flex;gap:14px;align-items:center;margin-top:20px;padding:14px;background:#0B1B45;color:#FFF;text-decoration:none}
.sd-course img{flex:0 0 120px;width:120px;height:auto;display:block}
.sd-card a.sd-course,.sd-card a.sd-course:hover{color:#FFF}
.sd-course .c1{font-size:12px;color:#F0CB6A;font-weight:700}
.sd-course .c2{color:#FFF;font-size:15px;font-weight:900;line-height:1.6;margin-top:3px}
.sd-course .c3{color:#FFF;display:inline-block;margin-top:8px;font-size:13px;font-weight:700;background:#C2273F;padding:6px 12px}
.sd-card a.ar{display:block;margin-top:9px;font-size:15px;font-weight:700;color:#C2273F}
.sd-cta{margin-top:32px;background:#070F28;color:#FFF;border-top:5px solid #C9962E}
.sd-cta .in{padding:24px 22px}
@media (max-width:640px){.sd-hero .in{display:block;position:relative;padding-top:28px}.sd-hero .man{position:absolute;right:-4px;top:10px;width:100px;margin:0}.sd-hero .brand,.sd-hero h1,.sd-hero .cp{padding-right:92px}.sd-hero h1{font-size:22px}.sd-hero .brand{font-size:16px}.sd-hero .brand span{font-size:34px}.sd-hero .cp{font-size:17px}.sd-hero .cp strong{font-size:22px}.sd-bar .t{flex-basis:118px;font-size:12px}.sd-course img{flex-basis:96px;width:96px}}
"""


def main():
    css, head_html, foot_html = bc.chrome()
    # chrome() はコラム用（column/ 内）に作られている。「コラム」へのリンクだけ直す
    head_html = head_html.replace('href="./"', 'href="../column/"').replace('href="./#', 'href="../column/#').replace('href="framework-intro.html"', 'href="../column/framework-intro.html"')
    foot_html = foot_html.replace('href="./"', 'href="../column/"').replace('href="./#', 'href="../column/#').replace('href="framework-intro.html"', 'href="../column/framework-intro.html"')

    qs_html = ""
    for i, q in enumerate(QUESTIONS):
        if q["kind"] == "count":
            body = '<div class="sd-cnt">%s</div>' % "".join(
                '<button type="button" data-v="%d">%s</button>' % (j, bc.html.escape(o["label"]))
                for j, o in enumerate(q["opts"]))
        else:
            cols = ["#2E8B57", "#8DB255", "#D9A62E", "#E07A2E", "#C2273F"]
            body = ('<div class="sd-scale">%s</div><div class="sd-ends"><span>← 問題なし</span><span>いちばん当てはまる →</span></div>'
                    % "".join('<button type="button" data-v="%s" style="--c:%s"><span class="d"></span>%s</button>'
                              % (v, cols[j], lb) for j, (lb, v) in enumerate(FREQ)))
        qs_html += ('<div class="sd-q" data-i="%d"><p class="q"><span class="n">%d</span>%s</p>%s</div>\n'
                    % (i, i + 1, bc.html.escape(q["q"]), body))

    data = json.dumps({"q": QUESTIONS, "stages": STAGES, "fw": FW, "order": ORDER}, ensure_ascii=False)
    nq = len(QUESTIONS)

    main_html = """<main style="background: #F5F2EA; padding-bottom: 70px;">
  <section class="sd-hero"><div class="in">
    <div class="tx">
      <p class="brand">住宅営業登竜門<br><span>セールス診断</span></p>
      <h1>もっと売るために、<br><b>足りないもの</b>は何か。</h1>
      <p class="cp">足りないものが分かれば、改善できる。<br>改善できれば、成果が出る。<br><strong><em>すべてが変わる。</em></strong></p>
      <p>%d問にボタンで答えるだけ。<b style="color:#F0CB6A;">あなたの営業がどこで止まっているか</b>が分かります。</p>
      <div class="pts"><span>約1分</span><span>登録不要</span><span>結果はすぐ表示</span></div>
    </div>
    <div class="man"><img src="../assets/shindan-man.jpg" alt="住宅営業登竜門" width="255" height="600"></div>
  </div></section>
  <div class="sd-band"></div>
  <div class="sd-prog" id="prog"><span id="left">0 / %d</span><span class="sd-pbar"><i id="pbar"></i></span></div>
  <div class="sd-wrap">
    <form id="sd" onsubmit="return false;">
%s
      <p id="miss" class="sd-miss" hidden></p>
      <button type="button" class="sd-go" id="go">診断結果を見る</button>
    </form>
    <div id="res" class="sd-res" hidden></div>
    <p style="margin-top: 34px; font-size: 12px; line-height: 1.9; color: #6B6B6B;">※この診断は、住宅営業登竜門の<a href="../column/framework-intro.html">成約フレームワーク</a>にもとづく目安です。成果を保証するものではありません。回答はサーバーに送られず、お使いのブラウザの中だけで計算しています。</p>
  </div>
</main>
<script>
var D = %s;
var FORM = %s, URL = %s, NQ = %d;
var PROG = {mind: ["営業マインド研修", "若手ビジネスマインド研修", "成長マインドセット研修"], skill: ["商談スキル／商談マインド研修", "クロージング実践研修"], plan: ["商談の全体像研修", "障壁解除と熱上げ研修", "予算コントロール研修", "土地研修", "家を買うなら今研修"], look: ["アピアランス研修", "トナリティ研修"], crm: ["中長期管理研修", "再来顧客管理研修"]};
var ans = {};
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c];});}
function md(s){return esc(s).replace(/\\*\\*(.+?)\\*\\*/g,"<b>$1</b>").replace(/==(.+?)==/g,"<mark>$1</mark>");}
function upd(){var n=Object.keys(ans).length;document.getElementById("left").textContent=n+" / "+NQ;document.getElementById("pbar").style.width=(n/NQ*100)+"%%";var g=document.getElementById("go");g.classList.toggle("wait",n<NQ);g.textContent=n<NQ?"診断結果を見る（あと"+(NQ-n)+"問）":"診断結果を見る";if(n===NQ){document.getElementById("miss").hidden=true;}}
document.querySelectorAll(".sd-q").forEach(function(box){
  box.addEventListener("click", function(e){
    var b = e.target.closest("button"); if(!b) return;
    box.querySelectorAll("button").forEach(function(x){x.classList.remove("on");});
    b.classList.add("on"); box.classList.add("done"); box.classList.remove("miss"); ans[box.getAttribute("data-i")] = +b.getAttribute("data-v"); upd();
    var nx = box.nextElementSibling;
    while (nx && nx.classList.contains("sd-q") && (nx.getAttribute("data-i") in ans)) { nx = nx.nextElementSibling; }
    if (nx) { setTimeout(function(){ nx.scrollIntoView({behavior:"smooth", block:"center"}); }, 150); }
  });
});
upd();
document.getElementById("go").addEventListener("click", function(){
  var left = [];
  document.querySelectorAll(".sd-q").forEach(function(box){ var i = box.getAttribute("data-i"); if (!(i in ans)) { left.push(+i + 1); box.classList.add("miss"); } });
  if (left.length) {
    var ms = document.getElementById("miss");
    ms.innerHTML = "まだ答えていない質問があります（<b>" + left.map(function(n){return "Q" + n;}).join("・") + "</b>）。赤い枠の質問に答えてください。";
    ms.hidden = false;
    document.querySelector(".sd-q.miss").scrollIntoView({behavior:"smooth", block:"center"});
    return;
  }
  // 採点：各フレームワークの「課題の度合い」を 0〜1 で出す
  //  主につながる質問（重み1）と、従につながる質問（重み0.35）の加重平均
  //  → 年間棟数が多いほど辛口にならないよう、段階ごとの係数をかける
  //  → その段階の主な課題には少しだけ上乗せ
  //  → 主につながる質問に「よくある」以上と答えたものは、最低でも「伸ばせる」にする
  var sum = {}, wt = {}, sc = {}, hi = {}, stage = 4, bump = {}, k;
  D.order.forEach(function(k){sum[k]=0; wt[k]=0; bump[k]=0; hi[k]=0;});
  D.q.forEach(function(q, i){
    var v = ans[i];
    if (q.kind === "count") { var o = q.opts[v]; stage = o.stage; for (k in o.add) bump[k] = 1; }
    else { for (k in q.add) { var w = q.add[k] >= 1 ? 1 : 0.35; sum[k] += (v / 2) * w; wt[k] += w; if (w === 1 && v >= 1.5) hi[k] = 1; } }
  });
  var FAC = [1, 0.9, 0.78, 0.66, 0.55][stage];
  D.order.forEach(function(k){ var a = wt[k] ? sum[k] / wt[k] : 0; sc[k] = Math.min(1, a * FAC + (bump[k] ? 0.12 : 0)); if (hi[k] && sc[k] < 0.35) sc[k] = 0.35; });
  var weak = D.order.filter(function(k){return sc[k] >= 0.6;});
  var warn = D.order.filter(function(k){return sc[k] >= 0.35 && sc[k] < 0.6;});
  var st = D.stages[stage], h = "";
  h += '<div class="sd-top"><p class="lb">YOUR RESULT　診断結果</p><h2>' + esc(st.title) + '</h2><p>' + md(st.body) + '</p>';
  h += '<div class="sd-weak">';
  if (weak.length) {
    h += '<p class="h">あなたに足りないもの（伸びしろ）</p><div class="sd-tags">' + weak.map(function(k){return '<span>' + esc(D.fw[k].name) + '</span>';}).join("") + warn.map(function(k){return '<span class="w">伸ばせる：' + esc(D.fw[k].name) + '</span>';}).join("") + '</div>';
    h += '<p style="font-size:14px;">成果が出ない原因は、<b>1つではありません</b>。いくつかが重なっていることがほとんどです。上から順に、土台に近いものから埋めていきましょう。うまくいっている営業ほど、ここに並ぶものは少なくなります。ただし、並んだからダメなのではありません。<mark>ここに出たものは、あなたの「伸びしろ」です。</mark>トップセールスにも、伸びしろはあります。</p>';
  } else {
    h += '<p class="h">大きな穴は見つかりませんでした</p>' + (warn.length ? '<div class="sd-tags">' + warn.map(function(k){return '<span class="w">伸ばせる：' + esc(D.fw[k].name) + '</span>';}).join("") + '</div>' : '') + '<p style="font-size:14px;">次は、契約の勝ちパターンを言葉にして、<mark>再現できる力</mark>にしていきましょう。</p>';
  }
  h += '</div></div>';
  h += '<div class="sd-bars"><p style="font-size:13px;font-weight:700;color:#0B1B45;">5つの成約フレームワーク　<span style="font-weight:500;color:#8A8A8A;">（棒が短いほど、できています）</span></p>';
  D.order.forEach(function(k){ h += '<div class="sd-bar"><span class="t">' + esc(D.fw[k].name) + '</span><span class="g"><i style="width:' + Math.max(Math.round(sc[k]*100),4) + '%%;background:' + D.fw[k].color + ';"></i></span><span class="s" style="color:' + (sc[k] >= 0.6 ? "#C2273F" : sc[k] >= 0.35 ? "#C9962E" : "#2E8B57") + ';">' + (sc[k] >= 0.6 ? "足りない" : sc[k] >= 0.35 ? "伸ばせる" : "OK") + '</span></div>'; });
  h += '</div>';
  weak.concat(warn).forEach(function(k){
    var f = D.fw[k];
    h += '<div class="sd-card"><div class="hd" style="background:' + f.color + ';"><p class="lb">' + (weak.indexOf(k) > -1 ? "足りない" : "伸ばせる") + '</p><p class="nm">' + esc(f.name) + '</p></div><div class="bd">';
    h += '<p class="lead">' + esc(f.lead) + '</p><h3>こんなこと、ありませんか？</h3><ul>' + f.signs.map(function(s){return '<li>✓ ' + esc(s) + '</li>';}).join("") + '</ul>';
    h += f.body.map(function(p){return '<p>' + md(p) + '</p>';}).join("");
    h += '<h3>明日から試すこと</h3><ul>' + f.todo.map(function(s){return '<li>▶ ' + esc(s) + '</li>';}).join("") + '</ul>';
    h += '<h3>この「' + esc(f.name) + '」を身につける研修</h3><ul>' + PROG[k].map(function(s){return '<li>▶ ' + esc(s) + '</li>';}).join("") + '</ul>';
    h += '<a class="sd-course" data-lp="card" href="../../toryumon-lp/?from=shindan&fw=' + k + '"><img src="../assets/video-course.jpg" alt="住宅営業登竜門 動画講座" width="900" height="670" loading="lazy"><span><span class="c1">「' + esc(f.name) + '」の型を、体系立てて学ぶ</span><span class="c2" style="display:block;">住宅営業登竜門 実践型動画研修</span><span class="c3">詳しく見る ›</span></span></a>';
    h += '<h3>あわせて読みたい記事</h3>' + f.arts.map(function(a){return '<a class="ar" href="../column/' + a[0] + '.html">' + esc(a[1]) + ' ›</a>';}).join("");
    h += '</div></div>';
  });
  if (!weak.length && !warn.length) {
    h += '<div class="sd-card"><div class="bd"><a class="sd-course" data-lp="top" href="../../toryumon-lp/?from=shindan"><img src="../assets/video-course.jpg" alt="住宅営業登竜門 動画講座" width="900" height="670" loading="lazy"><span><span class="c1">勝ちパターンを、さらに磨く</span><span class="c2" style="display:block;">住宅営業登竜門 実践型動画研修</span><span class="c3">詳しく見る ›</span></span></a><h3>あわせて読みたい記事</h3><a class="ar" href="../column/win-pattern.html">住宅営業の契約の勝ちパターン ›</a><a class="ar" href="../column/standardize-top-sales.html">売れる住宅営業（トップセールス）は真似できる ›</a><a class="ar" href="../column/contract-analysis-team.html">契約分析を組織で共有する ›</a></div></div>';
  }
  var names = weak.length ? weak.map(function(k){return D.fw[k].name;}).join("・") : "大きな穴なし";
  var tw = "住宅営業登竜門のセールス診断をやってみた。足りないのは「" + names + "」でした。 #住宅営業登竜門";
  h += '<div class="sd-cta"><div class="in">';
  h += '<p style="font-family:Shippori Mincho,serif;font-size:22px;font-weight:800;line-height:1.6;color:#F0CB6A;">伸びしろを、1つずつ埋めていきましょう</p><p style="margin-top:8px;font-size:15px;font-weight:700;line-height:1.8;color:#FFF;">足りないものが分かった今が、きっかけです。このきっかけをつかめれば、すべてが変わるはずです。住宅営業登竜門が、その一歩を支えます。</p>';
  h += '<p style="margin-top:12px;font-size:14px;line-height:1.95;color:#DCE3F2;">メルマガでは、営業が強くなる特別コラムと住宅市場レポートをお届けしています。ご登録の方には、<b style="color:#FFF;">営業ツール6点セット（Excel 5点＋住宅営業のヒアリングシート）</b>をプレゼントしています。</p>';
  h += '<a href="' + FORM + '" target="_blank" rel="noopener" style="display:block;margin-top:18px;background:#C2273F;color:#FFF;text-align:center;font-size:16px;font-weight:700;padding:16px;">メルマガに登録して受け取る ›</a>';
  h += '<a data-lp="end" href="../../toryumon-lp/?from=shindan' + ((weak[0] || warn[0]) ? '&fw=' + (weak[0] || warn[0]) : '') + '" style="display:block;margin-top:12px;border:1.5px solid #F0CB6A;padding:14px;text-align:center;font-size:15px;font-weight:700;color:#F0CB6A;">足りないものを埋める研修を見る（月5,480円・税込） ›</a></div></div>';
  h += '<p style="margin-top:20px;text-align:center;"><a href="https://x.com/intent/post?text=' + encodeURIComponent(tw) + '&url=' + encodeURIComponent(URL) + '" target="_blank" rel="noopener" style="display:inline-block;border:1.5px solid #0B1B45;padding:10px 20px;font-size:14px;font-weight:700;color:#0B1B45;">結果をXでシェアする</a>　<a href="./" style="font-size:14px;color:#0B1B45;">もう一度診断する</a></p>';
  var r = document.getElementById("res"); r.innerHTML = h; r.hidden = false;
  document.getElementById("sd").hidden = true; document.getElementById("prog").hidden = true;
  window.scrollTo(0, r.getBoundingClientRect().top + window.scrollY - 20);
  if (window.gtag) { gtag("event", "shindan_complete", {stage: st.title, weak: names}); }
  r.addEventListener("click", function(e){
    var a = e.target.closest("a"); if (!a || !window.gtag) return;
    if (a.hasAttribute("data-lp")) gtag("event", "shindan_to_lp", {position: a.getAttribute("data-lp"), weak: names, transport_type: "beacon"});
    else if (a.href.indexOf("docs.google.com/forms") > -1) gtag("event", "mailmag_click", {position: "shindan", transport_type: "beacon"});
  });
});
</script>
""" % (nq, nq, qs_html, data, json.dumps(FORM), json.dumps(URL), nq)

    ld = ('<script type="application/ld+json">%s</script>\n' % json.dumps({
        "@context": "https://schema.org", "@type": "WebPage", "@id": URL + "#webpage", "url": URL,
        "name": "住宅営業登竜門 セールス診断",
        "isPartOf": {"@id": "https://markey-consulting.com/toryumon/#website"},
        "publisher": {"@id": "https://markey-consulting.com/toryumon/#org"},
    }, ensure_ascii=False))
    out = bc.page("住宅営業のセールス診断（営業診断）：もっと売るために足りないものが分かる｜住宅営業登竜門",
                  "住宅営業登竜門のセールス診断（営業診断）。年間受注棟数と、よくある困りごとの質問にボタンで答えるだけで、成約フレームワーク（営業マインド・営業スキル・商談戦略・アピアランス・顧客管理）のうち足りないものと、明日から試すこと、おすすめ記事が分かります。登録不要・約1分。",
                  URL, css + CSS, head_html, foot_html, main_html, ld=ld)
    path = os.path.join(bc.ROOT, "shindan", "index.html")
    bc.write(path, out)
    print("  診断:", path)


if __name__ == "__main__":
    main()
