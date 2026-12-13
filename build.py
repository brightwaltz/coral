"""サイトの HTML を data/site.json から書き出す（標準ライブラリだけ）。

    python3 -I build.py    index.html・en.html・symposium.html をこのディレクトリに書く

文言を直すときは、このファイルの中の本文か data/site.json を直して実行する。
中学生の名前は書かない。シンポジウムのページには、公開してよいと決まった項目だけを data/site.json の symposium に入れる
（2026-12-11 に主催・協力・日付（3/27）を承認、2026-12-12 に協力へサービス情報学研究室を追加、2026-12-14 に申込フォームを追加。時刻・教室・講師・発表者は、それぞれ決まってから足す）。
push の前に python3 -I ../tools/guard.py を流す。
"""
import html
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "data" / "site.json").read_text(encoding="utf-8"))
LAB_URL = "https://brightwaltz.github.io/shibakenlab/"
CONTACT_URL = "https://brightwaltz.github.io/contact/"
FONTS = ("https://fonts.googleapis.com/css2?family=Geist:wght@400;600;700"
         "&family=Noto+Sans+JP:wght@400;600;700&display=swap")

e = html.escape


def head(title, desc, lang="ja"):
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light">
<meta name="robots" content="noindex">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="assets/style.css">
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
</head>
"""


def header(current, lang="ja"):
    if lang == "en":
        items = [("index.html", "日本語"), ("en.html", "English")]
        home = "en.html"
        brand = ("Coral research partnership",
                 "Tamagawa Gakuen Coral Research Club × Shibata Lab, Tamagawa University")
        skip = "Skip to content"
    else:
        items = [("index.html#research", "研究"), ("index.html#publications", "発表"),
                 ("index.html#people", "教員"), ("index.html#links", "リンク"),
                 ("index.html#news", "お知らせ"), ("en.html", "English")]
        brand = ("サンゴの共同研究", "玉川学園中学部 サンゴ研究部 × 玉川大学 柴田研究室")
        home = "index.html"
        skip = "本文へ"
        if current == "index.html":
            # 同じページの中ではページ内リンクにする（/coral/ から開いたときに読み直さない）
            items = [(h.replace("index.html#", "#"), t) for h, t in items]
    cur = ' aria-current="page"'
    # 言語の切り替えリンクには、その言語を示す（WCAG 3.1.2）
    langs = {"en.html": "en", "index.html": "ja"}
    lis = "".join(
        f'<li><a href="{h}"{cur if h == current else ""}'
        + (f' lang="{langs[h]}" hreflang="{langs[h]}"' if h in langs and langs[h] != lang else "")
        + f'>{e(t)}</a></li>'
        for h, t in items)
    return f"""<body>
<a class="skip" href="#main">{skip}</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="{home}">{e(brand[0])}<small>{e(brand[1])}</small></a>
    <nav class="site-nav" aria-label="{'Site' if lang == 'en' else 'サイト内'}"><ul>{lis}</ul></nav>
  </div>
</header>
"""


def footer(lang="ja"):
    if lang == "en":
        return f"""<footer class="site-footer"><div class="wrap">
<p>Tamagawa Gakuen Junior High School Coral Research Club / Service Informatics Laboratory (Shibata Lab), Faculty of Engineering, Tamagawa University</p>
<p>Content and layout may change. Updated {DATA['updated']}</p>
</div></footer>
</body>
</html>
"""
    return f"""<footer class="site-footer"><div class="wrap">
<p>玉川学園中学部 サンゴ研究部 ／ 玉川大学 工学部 ソフトウェアサイエンス学科 サービス情報学研究室（柴田研究室）</p>
<p>お問い合わせは<a href="{CONTACT_URL}">柴田研究室の問い合わせ窓口</a>から。</p>
<p>内容と見た目は変わることがあります。更新 {DATA['updated']}</p>
</div></footer>
</body>
</html>
"""


def section(sid, title, body, tint=False, lang=None):
    cls = "sec tint" if tint else "sec"
    return f"""<section id="{sid}" class="{cls}" aria-labelledby="h-{sid}"><div class="wrap sec-grid">
  <h2 id="h-{sid}">{title}</h2>
  <div class="sec-body">
{body}
  </div>
</div></section>
"""


def hero(alt):
    return (f'<figure class="hero-photo"><img src="img/aquarium.jpg" alt="{e(alt)}" '
            f'width="1600" height="578" fetchpriority="high"></figure>\n')


def growth_block():
    g = DATA["growth"]
    payload = {k: g[k] for k in ("months", "default", "series")}
    # 狭い画面では略称だけを見せ、残りは読み上げ用に残す（見える名前が読み上げの名前の先頭になる。WCAG 2.5.3）
    assert all(s["name"].startswith(s["short"]) for s in g["series"])
    buttons = "".join(
        f'<button type="button" data-id="{s["id"]}" aria-pressed="{str(s["id"] == g["default"]).lower()}">'
        f'{e(s["short"])}<span class="rest">{e(s["name"][len(s["short"]):])}</span></button>'
        for s in g["series"])
    rows = "".join(
        "<tr><th scope=\"row\">" + e(s["name"]) + "</th>"
        + "".join(f"<td>{v:.2f}</td>" for v in s["values"]) + "</tr>"
        for s in g["series"])
    ths = "".join(f'<th scope="col">{e(m)}</th>' for m in g["months"])
    d = next(s for s in g["series"] if s["id"] == g["default"])
    return f"""<div class="chart-block" data-chart>
  <h3>水槽で育てている<wbr>サンゴ 5 種の<wbr>平均重量<wbr>（2025年2月〜10月）</h3>
  <p class="chart-sub" data-sub><strong>{e(d['name'])}</strong>の平均重量は、2月の <strong>{d['values'][0]:.1f}&nbsp;g</strong> から 10月の <strong>{d['values'][-1]:.1f}&nbsp;g</strong> になりました。</p>
  <fieldset class="picker">
    <legend>強調する種</legend>
    {buttons}
  </fieldset>
  <p class="chart-hint">グラフに触れるかマウスを置くと、その月の値が出ます。キーボードでは、グラフを選んで ← → キーで月を動かせます。</p>
  <div class="chart"><div class="tip" hidden aria-live="polite"></div></div>
  <p class="source">部員が毎月、{g['count']} 株を 1 株ずつ量った記録の種ごとの平均。出典：{g['cite']['authors']}、{g['cite']['venue']}、{g['cite']['year']}年。</p>
  <details class="table">
    <summary>表で見る（単位 g）</summary>
    <div class="table-scroll" tabindex="0" role="region" aria-label="種ごとの平均重量の表（横に送れます）"><table>
      <thead><tr><th scope="col">種</th>{ths}</tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
  </details>
  <script type="application/json" id="growth-data">{json.dumps(payload, ensure_ascii=False)}</script>
</div>"""


def pubs_block():
    out = []
    years = sorted({p["year"] for p in DATA["publications"]}, reverse=True)
    for y in years:
        items = []
        for p in DATA["publications"]:
            if p["year"] != y:
                continue
            lang = ' lang="en"' if p.get("lang") == "en" else ""
            title = e(p["title"]) if p.get("lang") == "en" else f"「{e(p['title'])}」"
            items.append(
                f'<li><span class="t"{lang}>{title}</span>'
                f'<span class="a"{lang}>{e(p["authors"])}</span>'
                f'<span class="v">{e(p["venue"])}</span></li>')
        out.append(f"<h3>{y}年</h3><ol>{''.join(items)}</ol>")
    return ('<div class="pubs"><p class="note">中学生の発表者は名前を出さず、「サンゴ研究部の部員」と書いています。</p>'
            + "".join(out) + '</div>')


def new_tab(url, lang="ja", always=False):
    """新しいタブで開く属性と、そのことを知らせる印を返す（WCAG 技法 G201）。

    always（「リンク」の節。12/11 の先生の指示で全部）か、open_in_new_tab にある URL のとき。それ以外は空。"""
    if not always and url not in DATA.get("open_in_new_tab", []):
        return "", ""
    note = " (opens in a new tab)" if lang == "en" else "（新しいタブで開きます）"
    return (' target="_blank" rel="noopener"',
            f'<span class="newtab" aria-hidden="true">↗</span><span class="vh">{note}</span>')


def units(text):
    """空白で区切った語（「玉川大学学術研究所 サンゴ研究部門」など）を、途中で折り返さない塊にする。
    語の終わりの全角の括弧書き（「サービス情報学研究室（柴田研究室）」の「（柴田研究室）」）は、
    空白を入れずに別の塊にする（狭い幅で括弧の中が割れないように。12/12）。"""
    def word(w):
        m = re.fullmatch(r"(.+?)(（[^（）]*）)", w)
        parts = m.groups() if m else (w,)
        return "".join(f"<span class=unit>{e(x)}</span>" for x in parts)
    return " ".join(word(w) for w in text.split(" "))


def dd_value(v):
    """表の値。文字列は 1 行、リスト（協力に 2 つの組織を並べるときなど）は 1 項目ずつ改行する。"""
    if isinstance(v, list):
        return "<br>".join(units(x) for x in v)
    return units(v)


def people_block(lang="ja"):
    en = lang == "en"
    cards = []
    for t in DATA["teachers"]:
        links = "".join(
            f'<li><a href="{e(l["url"])}"{new_tab(l["url"], lang)[0]}>'
            f'{e(l["label_en"] if en else l["label"])}{new_tab(l["url"], lang)[1]}</a></li>'
            for l in t["links"])
        name = (f'<h3 lang="en">{e(t["latin"])}</h3>' if en else
                f'<h3>{e(t["name"])}<span class="latin" lang="en">{e(t["latin"])}</span></h3>')
        cards.append(f"""<div class="person">
  {name}
  <p class="org">{units(t["org_en"] if en else t["org"])}</p>
  <p class="role">{units(t["role_en"] if en else t["role"])}</p>
  <p class="role affil">{units(t["affil_en"] if en else t["affil"])}</p>
  <p class="bio">{e(t["bio_en"] if en else t["bio"])}</p>
  {f'<ul class="plinks">{links}</ul>' if links else ''}
</div>""")
    lead = ("The club and the lab work together as the Coral Research Division of the K-16 Center for Integrated Education Research, Tamagawa University Research Institute (established in 2025)."
            if en else
            "サンゴ研究部と柴田研究室は、玉川大学学術研究所 K-16一貫教育研究センターのサンゴ研究部門（2025年度発足）として連携しています。")
    return f'<p class="note">{lead}</p>\n<div class="people">{"".join(cards)}</div>'


def links_block(lang="ja"):
    en = lang == "en"
    groups = []
    for g in DATA["links"]:
        items = []
        for i in g["items"]:
            attrs, mark = new_tab(i["url"], lang, always=True)
            host = i["url"].split("://", 1)[1].rstrip("/")
            items.append(f'<li><a href="{e(i["url"])}"{attrs}><span>{e(i["label_en"] if en else i["label"])}{mark}</span>'
                         f'<span>{e(host)}</span></a></li>')
        groups.append(f'<div><h3>{e(g["group_en"] if en else g["group"])}</h3><ul>{"".join(items)}</ul></div>')
    return f'<div class="linkset">{"".join(groups)}</div>'


def news_block():
    return """<div class="news">
  <h3>第一回サンゴ研究シンポジウムを開きます（2027年3月27日）</h3>
  <p>中学生と大学生による研究の発表や、サンゴ養殖のノウハウなどを紹介する予定です。</p>
  <p><a href="symposium.html">シンポジウムの案内（開催の予定・内容・申し込み）</a></p>
</div>"""


def symposium_page():
    s = DATA["symposium"]

    def lis(xs):
        return "<ul>" + "".join(f"<li>{e(x)}</li>" for x in xs) + "</ul>"

    outline = '<dl class="dl">' + "".join(
        f'<dt>{e(k)}</dt><dd>{dd_value(v)}</dd>'
        for k, v in s["outline"]) + "</dl>"
    program = (lis(s["program"]) + '<p>発表は、日本サンゴ礁学会などで発表した研究がもとになります。'
               '<a href="index.html#publications">これまでの発表</a></p>')
    apply = (f'<p>{e(s["apply"])}</p>\n'
             f'<p><a href="{e(s["apply_form"])}">参加申込フォーム（Google フォーム）</a></p>\n'
             f'<p>お問い合わせ：<a href="{CONTACT_URL}">柴田研究室の問い合わせ窓口</a></p>')
    return head(f'{s["title"]}「{s["subtitle"]}」｜サンゴの共同研究',
                f'{s["title"]}「{s["subtitle"]}」（2027年3月27日、玉川大学）の案内。') + header("symposium.html") + f"""<main id="main">
<div class="intro"><div class="wrap intro-grid">
  <div>
    <h1>第一回<wbr>サンゴ研究<wbr>シンポジウム</h1>
    <p class="subtitle">{e(s["subtitle"])}</p>
  </div>
  <div>
    <p class="lead">{e(s["lead"])}</p>
  </div>
</div></div>
""" + section("outline", "開催の予定", outline) + section("program", "内容", program, tint=True) \
        + section("aims", "ねらい", lis(s["aims"])) + section("apply", "申し込み", apply, tint=True) + "</main>\n" + footer()


RESEARCH = """<article class="theme" aria-labelledby="h-grow">
  <div>
    <h3 id="h-grow">育てて記録する</h3>
    <p>部員は伊江島のサンゴを学園の水槽で育て、毎月 1 株ずつ写真を撮って重さを量っています。目標は、1年で重さを 5 倍にすることです。2025年2月から10月までの記録では、最もよく育った株は 8 か月で約 26 倍になりました。2026年には、どの大きさの断片がよく育つかも調べました。</p>
    <h4>3D で形を記録する</h4>
    <p>写真と重さだけでは、枝がどの向きにどれだけ伸びたかは分かりません。そこで大学生が、スマートフォンの LiDAR とアプリの Polycam で 1 株ずつ 3D モデルを作り、モデルの上で枝ごとの長さを測る方法を作りました。撮影は 1 株あたり 1〜2 分で、写真では重なって見える枝も、モデルを回せば数えられます。</p>
    <p class="refs">発表：日本サンゴ礁学会 第28回大会（2025年）、第29回大会（2026年）2件</p>
  </div>
  <figure>
    <div class="trio">
      <figure><img src="img/model-04.jpg" alt="4月の 3D モデル。台座の上に短い枝が数本ある" width="900" height="770" loading="lazy"><figcaption>4月</figcaption></figure>
      <figure><img src="img/model-06.jpg" alt="6月の 3D モデル。枝が伸びている" width="900" height="770" loading="lazy"><figcaption>6月</figcaption></figure>
      <figure><img src="img/model-10.jpg" alt="10月の 3D モデル。枝がさらに伸びて広がっている" width="900" height="770" loading="lazy"><figcaption>10月</figcaption></figure>
    </div>
    <figcaption>同じ株を 3 回記録した 3D モデル（2026年）</figcaption>
  </figure>
</article>

<article class="theme" aria-labelledby="h-identify">
  <div>
    <h3 id="h-identify">種を見分けて学ぶ</h3>
    <p>サンゴは種類が多く、見分けるには経験が要ります。大学生は、写真からサンゴの種を推定し、その根拠を示しながら見分け方を学べるアプリを作りました。AI には、部員が伊江島で撮った写真と、公開されている写真のデータベース（Global Reef Record）を学ばせています。</p>
    <p>アプリは写真の中のサンゴを囲んで示し、群体の形やポリプの数などの特徴を問うクイズを出します。中学生 5 名に試してもらったところ、使いやすさの尺度（SUS）の平均は 92.5 でした（一般的な目安は 68）。</p>
    <p class="refs">発表：日本サンゴ礁学会 第28回大会（2025年）、台湾サンゴ礁国際会議 TISCR 2026</p>
  </div>
  <div class="pair">
    <figure><img src="img/app-detect.jpg" alt="海中のサンゴの写真。AI が見つけたサンゴを赤い枠で囲んでいる" width="614" height="379" loading="lazy"><figcaption>AI がサンゴを見つけて囲んだ例</figcaption></figure>
    <figure><img class="shot" src="img/app-input.png" alt="アプリの画面。調べたいサンゴの写真が表示されている" width="228" height="380" loading="lazy"><figcaption>アプリの画面</figcaption></figure>
  </div>
</article>

<article class="theme" aria-labelledby="h-read">
  <div>
    <h3 id="h-read">論文を読んで伝える</h3>
    <p>サンゴの論文や資料は専門的で、中学生には読みにくいものが多くあります。部員は生成 AI（NotebookLM）に沖縄県のサンゴ移植マニュアルを読み込ませ、その内容を短い解説動画にまとめました。</p>
    <p>中学 2 年生の 2 クラスにサンゴについての 3 問に答えてもらうと、動画を見たクラスの正答率は約 87%、見なかったクラスは約 53% でした。2026年度は、さまざまな言語で書かれた論文を題材に続けています。</p>
    <p class="refs">発表：日本サンゴ礁学会 第28回大会（2025年）、第29回大会（2026年）</p>
  </div>
  <figure><img src="img/video-frame.jpg" alt="解説動画の 1 場面。「サンゴ移植：希望と、その裏側」という題と、サンゴを植える手の絵" width="783" height="439" loading="lazy"><figcaption>生成 AI で作った解説動画の 1 場面</figcaption></figure>
</article>

<div class="dev">
  <h3>開発中：AI に教えながら学ぶ</h3>
  <p>人に教えようとすると、自分の理解の足りない所に気づくことがあります。大学生の卒業研究として、学ぶ人が AI に教えることでサンゴの理解を深める仕組みを試作しています。</p>
</div>"""


def index_page():
    return head(
        "サンゴの共同研究｜玉川学園中学部サンゴ研究部 × 玉川大学 柴田研究室",
        "玉川学園中学部サンゴ研究部と玉川大学工学部 柴田研究室による、サンゴの育成と学びを支える共同研究の成果。",
    ) + header("index.html") + f"""<main id="main">
{hero("サンゴ研究部の水槽。台の上に多くのサンゴ片が並んで育っている")}<div class="intro"><div class="wrap intro-grid">
  <h1>中学部サンゴ研究部と<wbr>柴田研究室の<wbr>共同研究</h1>
  <div>
    <p class="lead">玉川学園中学部のサンゴ研究部は、沖縄県伊江島のサンゴを学園の水槽で育て、伊江島の海に植え戻す活動をしています。玉川大学工学部の柴田研究室は 2025年度からこの活動に加わり、AI や 3D の技術を使って、育成の記録とサンゴの学びを支える研究に部員と一緒に取り組んでいます。成果は日本サンゴ礁学会などで発表しています。</p>
    <p class="photo-note">写真：サンゴ研究部の水槽</p>
  </div>
</div></div>
""" + section("growth", "育ちの記録", growth_block()) \
        + section("research", "研究のテーマ", RESEARCH) \
        + section("publications", "発表", pubs_block()) \
        + section("people", "教員", people_block(), tint=True) \
        + section("links", "リンク", links_block()) \
        + section("news", "お知らせ", news_block()) + """</main>
<script src="assets/chart.js" defer></script>
""" + footer()


def en_page():
    pubs = "".join(
        f'<li><span class="t">{e(p["title"]) if p.get("lang") == "en" else e(EN_TITLES[p["title"]])}</span>'
        f'<span class="a">{e(p["authors"]) if p.get("lang") == "en" else e(EN_AUTHORS.get(p["authors"], p["authors"]))}</span>'
        f'<span class="v">{e(p.get("venue_en") or EN_VENUES[p["venue"]])}</span></li>'
        for p in DATA["publications"])
    work = """<div class="cols">
  <div><h3>Growing and recording</h3><p>Club members weigh and photograph every fragment each month (162 fragments of five species in 2025). University students added smartphone LiDAR scans to measure branch growth in 3D.</p></div>
  <div><h3>Learning to identify corals</h3><p>An AI-assisted app (SSD MobileNet V2) finds corals in a photo, quizzes learners on morphological features, and explains its reasoning. In a pilot with five junior high students, the mean SUS score was 92.5.</p></div>
  <div><h3>Reading research papers</h3><p>Club members used generative AI to turn a coral transplantation manual into a short explainer video for their classmates.</p></div>
  <div><h3>In development</h3><p>A learning-by-teaching system in which students deepen their understanding by teaching an AI.</p></div>
</div>"""
    pub_body = ('<div class="pubs"><p class="note">Titles of presentations given in Japanese are translated, and their authors are listed by family name. Junior high school student authors are not named.</p>'
                f"<ol>{pubs}</ol></div>")
    return head("Coral research partnership | Tamagawa Gakuen Coral Research Club × Shibata Lab",
                "A school–university coral research partnership at Tamagawa Gakuen and Tamagawa University.",
                lang="en") + header("en.html", lang="en") + f"""<main id="main">
{hero("The Coral Research Club's aquarium, with many coral fragments growing on racks")}<div class="intro"><div class="wrap intro-grid">
  <h1>A school–university partnership for coral research</h1>
  <div><p class="lead">The Coral Research Club at Tamagawa Gakuen Junior High School grows corals from Ie Island, Okinawa, in aquaria on campus and returns them to the sea. Since 2025, the Service Informatics Laboratory (Shibata Lab) at Tamagawa University has worked with the club on tools for recording coral growth and for learning about corals, using AI and 3D scanning.</p></div>
</div></div>
""" + section("work", "What we work on", work) \
        + section("presentations", "Presentations", pub_body) \
        + section("people", "People", people_block("en"), tint=True) \
        + section("links", "Links", links_block("en")) + "</main>\n" + footer("en")


EN_TITLES = {
    "スギノキミドリイシの水槽養殖における最適な断片サイズの検討": "Optimal fragment size for aquarium culture of an Acropora coral (in Japanese)",
    "多国語論文を題材とした学びの実践": "Learning with research papers written in multiple languages (in Japanese)",
    "3Dモデルを活用したサンゴ観察支援システムの構築": "Development of 3D model–based coral observation support system for student-led growth monitoring (in Japanese)",
    "サンゴ研究論文を題材とした学びの実践": "Learning with coral research papers (in Japanese)",
    "サンゴ育成支援のための判断根拠可視化による学習支援システムの提案": "A learning support system that visualizes the reasoning behind coral identification (in Japanese)",
    "サンゴ研究部が挑む青い未来へのMISSION": "The Coral Research Club's mission for a blue future (in Japanese)",
}
EN_AUTHORS = {
    "玉川学園中学部 サンゴ研究部": "Tamagawa Gakuen Junior High School Coral Research Club",
    "サンゴ研究部の部員, 徳永 瑞樹, ソン ケビン, 市川 信, 柴田 健一": "Coral Research Club members, Tokunaga, Song, Ichikawa, Shibata",
    "中村 心, ソン ケビン, 市川 信, 柴田 健一": "Nakamura, Song, Ichikawa, Shibata",
    "サンゴ研究部の部員, 徳永 瑞樹, 柴田 健一, 市川 信": "Coral Research Club members, Tokunaga, Shibata, Ichikawa",
    "石川 琢磨, 徳永 瑞樹, 柴田 健一": "Ishikawa, Tokunaga, Shibata",
}
EN_VENUES = {
    "日本サンゴ礁学会 第29回大会（2026年11月、喜界島）": "29th Meeting of the Japanese Coral Reef Society (November 2026, Kikai Island)",
    "日本サンゴ礁学会 第28回大会（2025年11月、名護）": "28th Meeting of the Japanese Coral Reef Society (November 2025, Nago)",
}


def main():
    (HERE / "index.html").write_text(index_page(), encoding="utf-8")
    (HERE / "en.html").write_text(en_page(), encoding="utf-8")
    (HERE / "symposium.html").write_text(symposium_page(), encoding="utf-8")
    print("公開する版: index.html, en.html, symposium.html")


if __name__ == "__main__":
    main()
