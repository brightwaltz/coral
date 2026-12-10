"""サイトの HTML を data/site.json から書き出す（標準ライブラリだけ）。

    python3 -I build.py    index.html と en.html をこのディレクトリに書く

文言を直すときは、このファイルの中の本文か data/site.json を直して実行する。
中学生の名前は書かない。公開する版にシンポジウムの日時・会場・主催は入れない（主催の承認と日程の確定まで）。
"""
import html
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "data" / "site.json").read_text(encoding="utf-8"))
LAB_URL = "https://brightwaltz.github.io/shibakenlab/"
FONTS = ("https://fonts.googleapis.com/css2?family=Geist:wght@400;600;700"
         "&family=Noto+Sans+JP:wght@400;600;700&display=swap")

e = html.escape


def head(title, desc, lang="ja"):
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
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
        brand = ("Coral research partnership",
                 "Tamagawa Gakuen Coral Research Club × Shibata Lab, Tamagawa University")
        proto = "Prototype (December 2026). Content and layout may change."
        skip = "Skip to content"
    else:
        items = [("index.html#research", "研究"), ("index.html#publications", "発表と論文"),
                 ("index.html#team", "体制"), ("index.html#news", "お知らせ"), ("en.html", "English")]
        brand = ("サンゴの共同研究", "玉川学園中学部 サンゴ研究部 × 玉川大学 柴田研究室")
        proto = "試作版です（2026年12月）。内容と見た目は変わることがあります。"
        skip = "本文へ"
    cur = ' aria-current="page"'
    lis = "".join(
        f'<li><a href="{h}"{cur if h == current else ""}>{e(t)}</a></li>'
        for h, t in items)
    return f"""<body>
<a class="skip" href="#main">{skip}</a>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="brand" href="index.html">{e(brand[0])}<small>{e(brand[1])}</small></a>
    <nav class="site-nav" aria-label="{'Site' if lang == 'en' else 'サイト内'}"><ul>{lis}</ul></nav>
  </div>
</header>
<div class="proto"><div class="wrap"><p>{e(proto)}</p></div></div>
"""


def footer(lang="ja"):
    if lang == "en":
        return f"""<footer class="site-footer"><div class="wrap">
<p>Tamagawa Gakuen Junior High School Coral Research Club / Service Informatics Laboratory (Shibata Lab), Faculty of Engineering, Tamagawa University</p>
<p><a href="{LAB_URL}">Shibata Lab website</a> · Updated {DATA['updated']}</p>
</div></footer>
</body>
</html>
"""
    return f"""<footer class="site-footer"><div class="wrap">
<p>玉川学園中学部 サンゴ研究部 ／ 玉川大学 工学部 ソフトウェアサイエンス学科 サービス情報学研究室（柴田研究室）</p>
<p>お問い合わせは<a href="{LAB_URL}">柴田研究室のサイト</a>から。更新 {DATA['updated']}</p>
</div></footer>
</body>
</html>
"""


def growth_block():
    g = DATA["growth"]
    payload = {k: g[k] for k in ("months", "default", "series")}
    buttons = "".join(
        f'<button type="button" data-id="{s["id"]}" aria-label="{e(s["name"])}" aria-pressed="{str(s["id"] == g["default"]).lower()}">'
        f'<span class="l">{e(s["name"])}</span><span class="s">{e(s["short"])}</span></button>'
        for s in g["series"])
    rows = "".join(
        "<tr><th scope=\"row\">" + e(s["name"]) + "</th>"
        + "".join(f"<td>{v:.2f}</td>" for v in s["values"]) + "</tr>"
        for s in g["series"])
    ths = "".join(f'<th scope="col">{e(m)}</th>' for m in g["months"])
    d = next(s for s in g["series"] if s["id"] == g["default"])
    return f"""<div class="chart-card" data-chart>
  <h2>水槽で育てている<wbr>サンゴ 5 種の<wbr>平均重量<wbr>（2025年2月〜10月）</h2>
  <p class="chart-sub" data-sub><strong>{e(d['name'])}</strong>の平均重量は、2月の <strong>{d['values'][0]:.1f}&nbsp;g</strong> から 10月の <strong>{d['values'][-1]:.1f}&nbsp;g</strong> になりました。</p>
  <fieldset class="picker">
    <legend>強調する種を選ぶ</legend>
    {buttons}
  </fieldset>
  <div class="chart"><div class="tip" hidden></div></div>
  <p class="source">部員が毎月、{g['count']} 株を 1 株ずつ量った記録の種ごとの平均。出典：サンゴ研究部の部員による発表（日本サンゴ礁学会 第28回大会、2025年）。</p>
  <details class="table">
    <summary>表で見る（単位 g）</summary>
    <div class="table-scroll"><table>
      <thead><tr><th scope="col">種</th>{ths}</tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
  </details>
  <script type="application/json" id="growth-data">{json.dumps(payload, ensure_ascii=False)}</script>
</div>
"""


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
    papers = "".join(
        f'<li><span class="badge">{e(p["status"])}</span><span>{e(p["text"])}</span></li>'
        for p in DATA["papers"])
    return "".join(out) + f'<h3>論文</h3><ul class="papers">{papers}</ul>'


def news_block(detail):
    more = ('<p><a href="symposium.html">シンポジウムの詳しい案内（手元の版）</a></p>' if detail else
            "<p>日程と申込方法は、決まりしだいこのページでお知らせします。</p>")
    return f"""<div class="notice">
  <h3>第一回サンゴ研究シンポジウムを計画しています</h3>
  <p>中学生と大学生による研究の発表や、サンゴ養殖のノウハウなどを紹介する予定です。</p>
  {more}
</div>"""


def index_page(detail=False):
    return head(
        "サンゴの共同研究｜玉川学園中学部サンゴ研究部 × 玉川大学 柴田研究室",
        "玉川学園中学部サンゴ研究部と玉川大学工学部 柴田研究室による、サンゴの育成と学びを支える共同研究の成果。",
    ) + header("index.html") + f"""<main id="main">
<div class="intro"><div class="wrap">
  <h1>中学部サンゴ研究部と<wbr>柴田研究室の<wbr>共同研究</h1>
  <p class="lead">玉川学園中学部のサンゴ研究部は、沖縄県伊江島のサンゴを学園の水槽で育て、伊江島の海に植え戻す活動をしています。玉川大学工学部の柴田研究室は 2025年度からこの活動に加わり、AI や 3D の技術を使って、育成の記録とサンゴの学びを支える研究に部員と一緒に取り組んでいます。成果は日本サンゴ礁学会などで発表しています。</p>
  {growth_block()}
</div></div>

<section id="research" aria-labelledby="h-research"><div class="wrap">
  <h2 id="h-research">研究のテーマ</h2>
  <article class="theme" aria-labelledby="h-grow">
    <div>
      <h3 id="h-grow">育てて記録する</h3>
      <p>部員は伊江島のサンゴを学園の水槽で育て、毎月 1 株ずつ写真を撮って重さを量っています。目標は、1年で重さを 5 倍にすることです。2025年2月から10月までの記録では、最もよく育った株は 8 か月で約 26 倍になりました。2026年には、どの大きさの断片がよく育つかも調べました。</p>
      <h4>3D で形を記録する</h4>
      <p>写真と重さだけでは、枝がどの向きにどれだけ伸びたかは分かりません。そこで大学生が、スマートフォンの LiDAR とアプリの Polycam で 1 株ずつ 3D モデルを作り、モデルの上で枝ごとの長さを測る方法を作りました。撮影は 1 株あたり 1〜2 分で、写真では重なって見える枝も、モデルを回せば数えられます。</p>
      <p class="refs">発表：日本サンゴ礁学会 第28回大会（2025年）、第29回大会（2026年）2件</p>
    </div>
    <div class="figs">
      <figure><img class="photo" src="img/aquarium.jpg" alt="サンゴ研究部の水槽。台に並んだ多くのサンゴ片が育っている" width="1600" height="578" fetchpriority="high"><figcaption>サンゴ研究部の水槽</figcaption></figure>
      <div class="figs figs-3" role="group" aria-label="同じ株の 3D モデル（2026年）">
        <figure><img src="img/model-04.jpg" alt="4月の 3D モデル。台座の上に短い枝が数本ある" width="900" height="770" loading="lazy"><figcaption>4月</figcaption></figure>
        <figure><img src="img/model-06.jpg" alt="6月の 3D モデル。枝が伸びている" width="900" height="770" loading="lazy"><figcaption>6月</figcaption></figure>
        <figure><img src="img/model-10.jpg" alt="10月の 3D モデル。枝がさらに伸びて広がっている" width="900" height="770" loading="lazy"><figcaption>10月</figcaption></figure>
      </div>
      <p class="source" style="margin:0">同じ株を 3 回記録した 3D モデル（2026年）</p>
    </div>
  </article>

  <article class="theme" aria-labelledby="h-identify">
    <div>
      <h3 id="h-identify">種を見分けて学ぶ</h3>
      <p>サンゴは種類が多く、見分けるには経験が要ります。大学生は、写真からサンゴの種を推定し、その根拠を示しながら見分け方を学べるアプリを作りました。AI には、部員が伊江島で撮った写真と、公開されている写真のデータベース（Global Reef Record）を学ばせています。</p>
      <p>アプリは写真の中のサンゴを囲んで示し、群体の形やポリプの数などの特徴を問うクイズを出します。中学生 5 名に試してもらったところ、使いやすさの尺度（SUS）の平均は 92.5 でした（一般的な目安は 68）。</p>
      <p class="refs">発表：日本サンゴ礁学会 第28回大会（2025年）、台湾サンゴ礁国際会議 TISCR 2026</p>
    </div>
    <div class="figs figs-2">
      <figure><img class="photo" src="img/app-detect.jpg" alt="海中のサンゴの写真。AI が見つけたサンゴを赤い枠で囲んでいる" width="614" height="379" loading="lazy"><figcaption>AI がサンゴを見つけて囲んだ例</figcaption></figure>
      <figure><div class="phone"><img src="img/app-input.png" alt="アプリの画面。調べたいサンゴの写真が表示されている" width="228" height="380" loading="lazy"></div><figcaption>アプリの画面</figcaption></figure>
    </div>
  </article>

  <article class="theme" aria-labelledby="h-read">
    <div>
      <h3 id="h-read">論文を読んで伝える</h3>
      <p>サンゴの論文や資料は専門的で、中学生には読みにくいものが多くあります。部員は生成 AI（NotebookLM）に沖縄県のサンゴ移植マニュアルを読み込ませ、その内容を短い解説動画にまとめました。</p>
      <p>中学 2 年生の 2 クラスにサンゴについての 3 問に答えてもらうと、動画を見たクラスの正答率は約 87%、見なかったクラスは約 53% でした。2026年度は、さまざまな言語で書かれた論文を題材に続けています。</p>
      <p class="refs">発表：日本サンゴ礁学会 第28回大会（2025年）、第29回大会（2026年）</p>
    </div>
    <div class="figs">
      <figure><img class="photo" src="img/video-frame.jpg" alt="解説動画の 1 場面。「サンゴ移植：希望と、その裏側」という題と、サンゴを植える手の絵" width="783" height="439" loading="lazy"><figcaption>生成 AI で作った解説動画の 1 場面</figcaption></figure>
    </div>
  </article>

  <div class="dev">
    <h3>開発中：AI に教えながら学ぶ</h3>
    <p>人に教えようとすると、自分の理解の足りない所に気づくことがあります。大学生の卒業研究として、学ぶ人が AI に教えることでサンゴの理解を深める仕組みを試作しています。</p>
  </div>
</div></section>

<section id="publications" class="pubs" aria-labelledby="h-pubs"><div class="wrap">
  <h2 id="h-pubs">発表と論文</h2>
  <p class="section-lead">中学生の発表者は名前を出さず、「サンゴ研究部の部員」と書いています。</p>
  {pubs_block()}
</div></section>

<section id="team" aria-labelledby="h-team"><div class="wrap">
  <h2 id="h-team">体制</h2>
  <div class="team">
    <div>
      <h3>玉川学園中学部 サンゴ研究部</h3>
      <p class="who">顧問：市川 信、ソン ケビン</p>
      <p>伊江島のサンゴの育成と植え戻し、水槽での記録、学会での発表</p>
    </div>
    <div>
      <h3>玉川大学 工学部 ソフトウェアサイエンス学科<br>サービス情報学研究室（柴田研究室）</h3>
      <p class="who">講師：柴田 健一</p>
      <p>AI や 3D を使った道具の開発と評価、学会での発表</p>
    </div>
  </div>
  <p>両者は、玉川大学学術研究所 K-16一貫教育研究センターのサンゴ研究部門（2025年度発足）として連携しています。</p>
</div></section>

<section id="news" class="news" aria-labelledby="h-news"><div class="wrap">
  <h2 id="h-news">お知らせ</h2>
  {news_block(detail)}
</div></section>
</main>
<script src="assets/chart.js" defer></script>
""" + footer()


def en_page():
    pubs = "".join(
        f'<li><span class="t">{e(p["title"]) if p.get("lang") == "en" else e(EN_TITLES[p["title"]])}</span>'
        f'<span class="a">{e(p["authors"]) if p.get("lang") == "en" else e(EN_AUTHORS.get(p["authors"], p["authors"]))}</span>'
        f'<span class="v">{e(p.get("venue_en") or EN_VENUES[p["venue"]])}</span></li>'
        for p in DATA["publications"])
    return head("Coral research partnership | Tamagawa Gakuen Coral Research Club × Shibata Lab",
                "A school–university coral research partnership at Tamagawa Gakuen and Tamagawa University.",
                lang="en") + header("en.html", lang="en") + f"""<main id="main">
<div class="intro"><div class="wrap">
  <h1>A school–university partnership for coral research</h1>
  <p class="lead">The Coral Research Club at Tamagawa Gakuen Junior High School grows corals from Ie Island, Okinawa, in aquaria on campus and returns them to the sea. Since 2025, the Service Informatics Laboratory (Shibata Lab) at Tamagawa University has worked with the club on tools for recording coral growth and for learning about corals, using AI and 3D scanning.</p>
</div></div>
<section aria-labelledby="h-en-work"><div class="wrap">
  <h2 id="h-en-work">What we work on</h2>
  <div class="team">
    <div><h3>Growing and recording</h3><p>Club members weigh and photograph every fragment each month (162 fragments of five species in 2025). University students added smartphone LiDAR scans to measure branch growth in 3D.</p></div>
    <div><h3>Learning to identify corals</h3><p>An AI-assisted app (SSD MobileNet V2) finds corals in a photo, quizzes learners on morphological features, and explains its reasoning. In a pilot with five junior high students, the mean SUS score was 92.5.</p></div>
    <div><h3>Reading research papers</h3><p>Club members used generative AI to turn a coral transplantation manual into a short explainer video for their classmates.</p></div>
    <div><h3>In development</h3><p>A learning-by-teaching system in which students deepen their understanding by teaching an AI.</p></div>
  </div>
</div></section>
<section class="pubs" aria-labelledby="h-en-pubs"><div class="wrap">
  <h2 id="h-en-pubs">Presentations</h2>
  <p class="section-lead">Titles of presentations given in Japanese are translated, and their authors are listed by family name. Junior high school student authors are not named.</p>
  <ol>{pubs}</ol>
</div></section>
</main>
""" + footer("en")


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
    print("公開する版: index.html, en.html")


if __name__ == "__main__":
    main()
