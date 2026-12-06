"""油山山麓古墳群 考古学研究データポータル  静的ページ生成スクリプト

使い方:  python3 tools/build.py
  - data/kofungun.json（古墳群マスター）と data/geo.js（KMLから抽出した座標）を読み、
    ルート直下に全HTMLと data/site.js（検索・地図用）を書き出す。
  - 古墳群の追加は data/kofungun.json に1件足して再実行するだけでよい。
  - 生成物はすべて相対パスで、HTMLファイルを直接開いても表示できる。
"""
import json, os, html, re, datetime

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), '..'))
J = json.load(open(os.path.join(ROOT, 'data/kofungun.json'), encoding='utf-8'))
GEO = json.loads(open(os.path.join(ROOT, 'data/geo.js'), encoding='utf-8').read().split('=', 1)[1].rstrip().rstrip(';'))
CL = J['clusters']
TARGET = [c for c in CL if c['status'] == 'target']
PLANNED = [c for c in CL if c['status'] == 'planned']
e = html.escape

GH = 'https://github.com/tateana1978/'
GISREPO = GH + 'GIS-Data'
RAW = 'https://raw.githubusercontent.com/tateana1978/GIS-Data/main/'
REPORTREPO = GH + 'Research-report'
CESIUM = 'https://tateana1978.github.io/abcesium/Apps/HelloWorld.html'
DS = GH + 'Aburayama-data-science'
TODAY = '2026-12-06'

def u(path):  # GitHub上のファイルURL（日本語名をエンコード）
    from urllib.parse import quote
    return quote(path)

def stats(c):
    f = GEO.get(c['geo'], [])
    tombs = sorted({x['n'] for x in f if x['tomb']})
    return {'features': len(f), 'tombs': len(tombs)}

# ---------------------------------------------------------------- 共通部品
LOGO = '''<svg viewBox="0 0 64 34" aria-hidden="true"><path d="M0 32 L19 9 L27 18 L36 5 L64 32Z" fill="#3b7148"/><path d="M8 32 L22 16 L30 24 L37 15 L55 32Z" fill="#24502f"/><path d="M36 5 L40 10 L37 12 L33 9Z M19 9 L22 13 L19 15 L16 13Z" fill="#9ec36b"/></svg>'''

NAV = [
    ('index.html', 'ホーム', None),
    (None, '古墳群から探す', [('kofungun.html', '古墳群一覧')] + [(f"kofun-{c['id']}.html", c['name']) for c in CL]),
    (None, 'データ・資料', [('gis.html', 'GIS・地理空間データ'), ('3d.html', 'Cesium・3D地形表示'), ('lidar.html', '航空レーザ測量・地形分析データ'), ('archive.html', '調査資料アーカイブ')]),
    (None, '研究ツール', [('artifacts.html', '考古遺物データベース'), ('research-data.html', 'AI分析・研究データ基盤')]),
    ('news.html', 'お知らせ', None),
    ('about.html', 'このサイトについて', None),
]

def header(cur):
    items = []
    for href, label, sub in NAV:
        if sub is None:
            ac = ' aria-current="page"' if href == cur else ''
            items.append(f'<li><a class="top" href="{href}"{ac}>{label}</a></li>')
        else:
            iscur = any(h == cur for h, _ in sub)
            links = ''.join(f'<a href="{h}"{" aria-current=page" if h == cur else ""}>{e(t)}</a>' for h, t in sub)
            items.append(f'<li class="{"cur" if iscur else ""}"><button class="top" type="button" aria-expanded="false">{label}</button><div class="drop">{links}</div></li>')
    return f'''<header class="hd" id="hd"><div class="wrap">
<a class="logo" href="index.html">{LOGO}<span><b>油山山麓古墳群</b><small>Aburayama Archaeological Research Platform</small></span></a>
<button class="menu-btn" type="button" aria-label="メニューを開く" aria-expanded="false" aria-controls="nav">☰</button>
<ul class="nav" id="nav">{''.join(items)}</ul>
<form class="srch" role="search" id="srch"><label class="sr" for="q">サイト内検索</label><input id="q" type="search" placeholder="サイト内検索…" autocomplete="off"><button type="submit" aria-label="検索"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="10.5" cy="10.5" r="7"/><path d="M16 16l5 5"/></svg></button><div class="srch-res" id="srch-res" hidden></div></form>
</div></header>'''

FOOTER = f'''<footer class="ft"><div class="wrap"><div class="cols">
<div><h4>油山山麓古墳群 考古学研究データポータル</h4><p>福岡市油山山麓に分布する古墳群の調査成果と研究データを整理・公開する研究プラットフォームです。発行：油山古墳研究室</p></div>
<div><h4>古墳群</h4><ul>{''.join(f'<li><a href="kofun-{c["id"]}.html">{e(c["name"])}</a></li>' for c in TARGET)}</ul></div>
<div><h4>データ・資料</h4><ul><li><a href="gis.html">GIS・地理空間データ</a></li><li><a href="3d.html">Cesium・3D地形表示</a></li><li><a href="lidar.html">航空レーザ測量データ</a></li><li><a href="archive.html">調査資料アーカイブ</a></li><li><a href="artifacts.html">考古遺物データベース</a></li><li><a href="research-data.html">研究データ基盤</a></li></ul></div>
<div><h4>このサイトについて</h4><ul><li><a href="about.html">研究目的</a></li><li><a href="about.html#sources">資料の出典</a></li><li><a href="about.html#terms">利用条件</a></li><li><a href="news.html">更新履歴</a></li><li><a class="ext" href="{GH}">GitHub（tateana1978）</a></li></ul></div>
</div><p class="cp">掲載資料の区分（発掘調査・現状調査・実測図・論文・GIS算出値・推定）は各ページに明示しています。確認できない情報は「未確認」「資料未登録」と表示しています。　最終生成：{TODAY}</p></div></footer>'''

def page(fname, title, body, cur=None, desc='', extra_js=''):
    cur = cur or fname
    doc = f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}｜油山山麓古墳群 考古学研究データポータル</title>
<meta name="description" content="{e(desc or title)}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@400;600&family=Noto+Serif+JP:wght@500;600&display=swap">
<link rel="stylesheet" href="css/style.css">
</head><body>
<a class="sr" href="#main">本文へ移動</a>
{header(cur)}
{body}
{FOOTER}
<script src="data/site.js"></script><script src="data/geo.js"></script><script src="js/main.js"></script>{extra_js}
</body></html>'''
    open(os.path.join(ROOT, fname), 'w', encoding='utf-8').write(doc)

def subhead(title, lead, crumb=None):
    cr = '<a href="index.html">ホーム</a>' + (f' › {crumb}' if crumb else '') + f' › {e(title)}'
    return f'<div class="page-hd"><div class="wrap"><div class="crumb">{cr}</div><h1>{e(title)}</h1><p>{lead}</p></div></div>'

def badge(kind, text):
    return f'<span class="badge b-{kind}">{e(text)}</span>'

METHOD_BADGE = {'発掘調査': 'ok', '現状調査': 'plan', '改訂版の公開': 'none'}

# ---------------------------------------------------------------- トップページ
def build_index():
    cards = ''.join(f'''<a class="kc" href="kofun-{c["id"]}.html"><img src="{c["card_img"]}" alt="{e(c["name"])}の石室写真（現状調査報告書Web版より）" loading="lazy"><span>{e(c["name"])}</span></a>''' for c in TARGET)
    legend = ''.join(f'<li><i style="background:{c["color"]}"></i>{e(c["name"])}</li>' for c in TARGET)
    total_t = sum(stats(c)['tombs'] for c in TARGET)
    body = f'''<main id="main">
<section class="hero">
  <div class="hero-img"><img src="img/hero-image.jpg" alt=""><span class="note hero-note">イメージ画像（デザイン確認用）。実際の油山の地形・古墳分布ではありません</span></div>
  <div class="wrap hero-in">
    <div class="hero-txt">
      <h1>油山山麓の古墳群を、<br>データから読み解く</h1>
      <p>地形・分布・調査成果を統合した<br>考古学研究のためのデータプラットフォーム</p>
      <a class="btn line" href="#overview">研究領域を俯瞰する <span aria-hidden="true">→</span></a>
    </div>
    <aside class="hero-map" aria-label="油山山麓古墳群の分布">
      <h2>油山山麓古墳群の分布</h2>
      <div class="hm-body"><svg id="mini-map" viewBox="0 0 220 170" role="img" aria-label="KML座標から描いた7古墳群の分布"></svg>
      <ul>{legend}</ul></div>
      <div class="hm-ft"><span>GIS-Data（KML）の座標から描画</span><a href="3d.html">3Dで見る</a></div>
    </aside>
  </div>
</section>

<nav class="flow" aria-label="研究の流れ"><div class="wrap"><ol>
<li><a href="#overview">研究領域を俯瞰する</a></li><li><a href="#overview">分布を把握する</a></li><li><a href="#clusters">古墳群を選ぶ</a></li><li><a href="archive.html">調査成果・資料を確認する</a></li><li><a href="gis.html">GIS・3D・地形データを取得する</a></li><li><a href="research-data.html">研究・分析に利用する</a></li>
</ol></div></nav>

<section class="wrap blk" id="clusters">
  <div class="panel cl-panel">
    <div class="sec-h"><h2>古墳群から探す</h2><span class="rule"></span><a class="more" href="kofungun.html">すべての古墳群を見る</a></div>
    <div class="kcs">{cards}</div>
    <p class="cap">写真：各古墳群「現状調査報告書（改訂）Web版」（油山古墳研究室）掲載写真。追加予定：{'・'.join(e(c['name']) for c in PLANNED)}（GISデータ公開済み／調査資料は未登録）</p>
  </div>
</section>

<section class="wrap blk dps">
  <a class="dp panel" href="gis.html"><div class="dp-img"><svg id="gis-thumb" viewBox="0 0 240 150" role="img" aria-label="KMLの古墳位置を描いた分布図"></svg></div>
    <div class="dp-txt"><h2>GIS・地理空間データ</h2><p>古墳群分布図（KML）を無償でダウンロード。QGIS・Google Earthで利用できます</p><span class="dp-ic">{badge("ok","公開中")}</span></div></a>
  <a class="dp panel" href="3d.html"><div class="dp-img"><img src="img/panel-3d-image.jpg" alt=""><span class="note">イメージ画像</span></div>
    <div class="dp-txt"><h2>3D・地形データ</h2><p>Cesiumで見る油山の古墳分布と地形</p><span class="dp-ic">{badge("ok","公開中")}</span></div></a>
  <a class="dp panel" href="artifacts.html"><div class="dp-img"><img src="img/panel-artifact-image.jpg" alt=""><span class="note">イメージ画像</span></div>
    <div class="dp-txt"><h2>考古遺物データベース</h2><p>遺物管理システムの説明と利用方法（GitHub連携）</p><span class="dp-ic">{badge("wait","公開準備中")}</span></div></a>
</section>

<section class="wrap blk sub3">
  <a href="archive.html"><b>調査資料アーカイブ</b><span>発掘調査・現状調査・改訂版を調査主体と方法で区別して整理</span>{badge("ok","Web版7件")}</a>
  <a href="lidar.html"><b>航空レーザ測量・地形分析</b><span>DEM・陰影起伏図・傾斜量図などの公開を検討中</span>{badge("none","未公開")}</a>
  <a href="research-data.html"><b>AI分析・研究データ基盤</b><span>出典・形式・座標系・利用条件を揃えたデータ目録</span>{badge("plan","整備中")}</a>
</section>

<section class="wrap blk ov" id="overview">
  <div class="sec-h"><h2>研究領域を俯瞰する</h2><span class="rule"></span><a class="more" href="gis.html">GISデータへ</a></div>
  <div class="ov-grid">
    <div class="panel fig-box"><div class="fig" id="ov-fig"><svg id="ov-map" role="img" aria-label="油山山麓の古墳群分布図（KML座標による）"></svg></div>
      <p class="cap">GIS-Data リポジトリのKML（WGS84）から、名称に号数を含む地物の代表点を描画。目盛りは経度（横）・緯度（縦）で、格子は0.005度間隔。地物の代表点はPolygonの頂点平均で、GISによる算出値です。灰色は追加予定の古墳群。</p></div>
    <div class="ov-side">
      <dl class="figs"><div><dt>対象古墳群</dt><dd>{len(TARGET)}<small>群</small></dd></div><div><dt>追加予定</dt><dd>{len(PLANNED)}<small>群</small></dd></div><div><dt>報告書Web版</dt><dd>{sum(1 for c in TARGET if c["report_web"])}<small>件</small></dd></div><div><dt>KML上の号数地物</dt><dd>{total_t}<small>件</small></dd></div></dl>
      <p class="cap">「KML上の号数地物」はKMLに登録された地物名（例：A支群1号墳）の重複を除いた件数で、古墳の確定数ではありません。</p>
      <a class="btn ghost" href="kofungun.html">古墳群を比較する <span aria-hidden="true">→</span></a>
    </div>
  </div>
</section>

<section class="wrap blk btm">
  <div class="panel news">
    <div class="sec-h"><h2>お知らせ</h2><span class="rule"></span><a class="more" href="news.html">一覧を見る</a></div>
    <ul class="nl" id="news-top"></ul>
  </div>
  <div class="policy"><img src="img/policy-image.jpg" alt=""><div class="po-in"><h2>研究のためのデータを、次の時代へ</h2><p>油山山麓の古墳群に関する調査成果と地理空間データを公開し、考古学の新たな研究を支援します。出典・調査方法・利用条件を明示し、再利用しやすい形で提供します。</p><a class="btn line" href="about.html">公開方針を見る <span aria-hidden="true">→</span></a></div><span class="note po-note">背景：イメージ画像</span></div>
</section>
</main>'''
    page('index.html', 'ホーム', body, desc='油山山麓古墳群の調査成果、GIS・3D・地形データを公開する考古学研究データポータル')

# ---------------------------------------------------------------- 古墳群一覧
def build_list():
    rows = []
    for c in CL:
        s = stats(c)
        st = badge('ok', '研究対象') if c['status'] == 'target' else badge('plan', '追加予定')
        meth = '、'.join(sorted({x['method'] for x in c['surveys'] if x['method'] != '改訂版の公開'})) or '資料未登録'
        web = f'<a class="ext" href="{c["report_web"]}">Web版</a>' if c['report_web'] else '—'
        rows.append(f'<tr><td><a href="kofun-{c["id"]}.html"><b>{e(c["name"])}</b></a></td><td>{st}</td><td>{e(meth)}</td><td>{web}</td><td class="num">{s["tombs"]}</td><td><a class="ext" href="{GISREPO}/blob/main/{u(c["kml"])}">KML</a></td></tr>')
    rel = ''.join(f'<li><b>{e(r["name"])}</b>：{e(r["note"])}（<a class="ext" href="{GISREPO}/blob/main/{u(r["kml"])}">KML</a>）</li>' for r in J['related'])
    body = f'''{subhead("古墳群一覧", "研究対象の古墳群と、追加予定の古墳群です。古墳群を追加してもページ構成は変わりません。")}
<main id="main" class="sub"><div class="wrap">
<section><div class="fig panel" id="ov-fig"><svg id="ov-map" role="img" aria-label="古墳群分布図"></svg></div><p class="cap">KML座標による分布（GIS算出値）。目盛りは経緯度（WGS84）。地図上の古墳群名を選ぶと各ページへ移動します。</p></section>
<section><h2>古墳群の一覧</h2><div class="scroll"><table class="t stack"><thead><tr><th>古墳群</th><th>区分</th><th>調査の種類</th><th>報告書</th><th>KML上の号数地物</th><th>GIS</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<p class="cap">「KML上の号数地物」はKMLの地物名から重複を除いて数えた値（GIS算出値）で、報告書記載の基数とは一致しない場合があります。</p></section>
<section><h2>関連する古墳群</h2><ul class="prose">{rel}</ul></section>
</div></main>'''
    page('kofungun.html', '古墳群一覧', body, cur='kofungun.html')

# ---------------------------------------------------------------- 古墳群別ページ
def build_cluster(c):
    s = stats(c)
    planned = c['status'] == 'planned'
    if c['surveys']:
        srows = ''.join(f'<tr><td>{badge(METHOD_BADGE.get(x["method"],"none"), x["method"])}</td><td>{e(x["org"])}</td><td>{"<br>".join(e(i) for i in x["items"])}</td><td>{e(x["biblio"]) if x["biblio"] else badge("wait","書誌情報未登録")}</td></tr>' for x in c['surveys'])
        stable = f'<div class="scroll"><table class="t stack"><thead><tr><th>調査方法</th><th>調査主体</th><th>資料</th><th>書誌情報・備考</th></tr></thead><tbody>{srows}</tbody></table></div>'
    else:
        stable = '<p class="callout">この古墳群の調査資料は、まだ登録されていません（資料未登録）。</p>'
    links = []
    if c['report_web']: links.append(f'<a class="btn" href="{c["report_web"]}">現状調査報告書（改訂）Web版を開く <span class="ext"></span></a>')
    if c['report_pdf']: links.append(f'<a class="btn ghost" href="{REPORTREPO}/blob/main/{u(c["report_pdf"])}">PDF版（GitHub）<span class="ext"></span></a>')
    links.append(f'<a class="btn ghost" href="{RAW}{u(c["kml"])}">KMLをダウンロード</a>')
    links.append(f'<a class="btn ghost" href="{CESIUM}">3Dで見る（Cesium）<span class="ext"></span></a>')
    for x in c.get('extra_links', []): links.append(f'<a class="btn ghost" href="{x["url"]}">{e(x["label"])}<span class="ext"></span></a>')
    img = f'<figure class="cl-fig"><img src="{c["card_img"]}" alt="{e(c["name"])}の石室写真"><figcaption>出典：油山古墳研究室『{e(c["name"])} 現状調査報告書（改訂）』Web版 掲載写真（個別の古墳名は同報告書を参照）</figcaption></figure>' if c['card_img'] else '<figure class="cl-fig empty"><div>写真資料未登録</div></figure>'
    warn = f'<p class="callout">{e(c["name"])}は今後の研究対象として追加予定です。GISデータ（KML）は公開済みですが、調査資料は未登録です。</p>' if planned else ''
    body = f'''{subhead(c["name"], "調査成果・資料・地理空間データの一覧です。調査主体と調査方法を区別して表示しています。", '<a href="kofungun.html">古墳群一覧</a>')}
<main id="main" class="sub"><div class="wrap">{warn}
<section class="cl-top">{img}
<div><h2>概要</h2><dl class="kv">
<dt>区分</dt><dd>{"追加予定" if planned else "研究対象（油山山麓古墳群）"}</dd>
<dt>KML地物数</dt><dd>{s["features"]}件（うち号数名をもつ地物 {s["tombs"]}件・重複除外）<br><small class="cap">GIS算出値。支群範囲のポリゴン等を含みます</small></dd>
<dt>GISデータ</dt><dd><a class="ext" href="{GISREPO}/blob/main/{u(c["kml"])}">{e(c["kml"])}</a>（KML／WGS84）</dd>
<dt>報告書Web版</dt><dd>{f'<a class="ext" href="{c["report_web"]}">公開中</a>' if c["report_web"] else "資料未登録"}</dd>
<dt>墳形・石室・年代</dt><dd>本ポータルでは要約しません。各報告書の記載を参照してください</dd>
</dl><div class="btns">{"".join(links)}</div></div></section>
<section><h2>分布</h2><div class="fig panel" id="ov-fig" data-focus="{c["geo"]}"><svg id="ov-map" role="img" aria-label="{e(c["name"])}の位置"></svg></div><p class="cap">KML座標による分布（GIS算出値）。目盛りは経緯度（WGS84）。この古墳群を強調表示しています。</p></section>
<section><h2>調査成果・資料</h2>{stable}
<p class="cap">発掘調査の成果、現状調査の記録、改訂版の公開は性質が異なる資料です。報告書原本の書誌情報と所在は順次登録します。</p></section>
</div></main>'''
    page(f'kofun-{c["id"]}.html', c['name'], body, cur=f'kofun-{c["id"]}.html')

# ---------------------------------------------------------------- GIS
def build_gis():
    rows = ''.join(f'<tr><td>{e(c["name"])}</td><td>{badge("ok","対象") if c["status"]=="target" else badge("plan","追加予定")}</td><td><a class="ext" href="{GISREPO}/blob/main/{u(c["kml"])}">{e(c["kml"])}</a></td><td class="num">{stats(c)["features"]}</td><td class="num">{stats(c)["tombs"]}</td><td><a href="{RAW}{u(c["kml"])}">ダウンロード</a></td></tr>' for c in CL)
    body = f'''{subhead("GIS・地理空間データ", "古墳群分布図をKML形式で無償公開しています。QGIS、Google Earth などのGISツールで利用できます。")}
<main id="main" class="sub"><div class="wrap">
<section><div class="fig panel" id="ov-fig"><svg id="ov-map" role="img" aria-label="古墳群分布図"></svg></div><p class="cap">下表のKMLから描画した分布図（GIS算出値）。</p></section>
<section><h2>データセット情報</h2><dl class="kv panel box">
<dt>名称</dt><dd>油山山麓の古墳群と周辺の遺跡分布 GISデータ</dd>
<dt>公開場所</dt><dd><a class="ext" href="{GISREPO}">github.com/tateana1978/GIS-Data</a></dd>
<dt>形式</dt><dd>KML（ファイルは古墳群・遺跡ごと、全49本）</dd>
<dt>座標系</dt><dd>WGS84 経緯度（KML仕様による）</dd>
<dt>内容</dt><dd>支群範囲のポリゴン、古墳の位置（Point／Polygon）、地物ごとの説明文（墳形・墳丘規模・発掘調査の有無などの転記）</dd>
<dt>最終更新</dt><dd>2024-04-30（リポジトリの最終コミット日）</dd>
<dt>作成方法</dt><dd>{badge("wait","未記載")} 作成手順・元資料の記録は今後整備</dd>
<dt>利用条件</dt><dd>{badge("wait","未設定")} リポジトリにライセンスが設定されていません。<a href="about.html#terms">利用条件</a>を参照</dd>
</dl></section>
<section><h2>古墳群別ファイル</h2><div class="scroll"><table class="t stack"><thead><tr><th>古墳群</th><th>区分</th><th>ファイル</th><th>地物数</th><th>号数地物</th><th>取得</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="cap">地物数・号数地物はKMLから機械的に数えた値です。七隈古墳群など周辺遺跡のKMLは<a class="ext" href="{GISREPO}">リポジトリ</a>から取得できます。</p></section>
<section class="prose"><h2>QGISでの読み込み</h2><p>「レイヤ」→「レイヤを追加」→「ベクタレイヤを追加」でKMLファイルを指定します。複数のレイヤを含むKMLでは、読み込むレイヤを選ぶ画面が出ます。地物の説明文は属性テーブルの description 列に入ります。</p></section>
</div></main>'''
    page('gis.html', 'GIS・地理空間データ', body)

def build_3d():
    body = f'''{subhead("Cesium・3D地形表示", "CesiumJSで構築した3D分布図で、地形と古墳群の分布を立体的に探索できます。", "データ・資料")}
<main id="main" class="sub"><div class="wrap">
<section class="grid2"><div class="panel box"><h2>油山山麓古墳群及び周辺遺跡 Cesium 3D分布図</h2>
<p>GIS-Data で配布しているKML（49ファイル）を3D表示したものです。早良平野西側山麓の古墳群から、油山山麓の古墳群、東の柏原古墳群までを確認できます（リポジトリ README より）。</p>
<p><a class="btn" href="{CESIUM}">3D分布図を開く <span class="ext"></span></a></p>
<dl class="kv"><dt>公開場所</dt><dd><a class="ext" href="{GH}abcesium">github.com/tateana1978/abcesium</a>（GitHub Pages）</dd><dt>公開日</dt><dd>2024-04-20（README記載）</dd><dt>表示データ</dt><dd>GIS-Data のKML</dd><dt>動作環境</dt><dd>WebGLに対応したブラウザ。外部サイトのため、接続できない場合も本ポータルの表示には影響しません</dd></dl></div>
<figure class="panel cl-fig"><img src="img/panel-3d-image.jpg" alt=""><figcaption>イメージ画像（デザイン確認用）。Cesium画面の実際の表示ではありません</figcaption></figure></section>
<section class="prose"><h2>今後の予定</h2><p>航空レーザ測量による地形データ（<a href="lidar.html">準備状況</a>）が公開できる段階になったら、3D表示の地形レイヤとして重ねることを検討します。</p></section>
</div></main>'''
    page('3d.html', 'Cesium・3D地形表示', body)

def build_lidar():
    items = [('DEM（数値標高モデル）', 'GeoTIFF'), ('DSM（数値表層モデル）', 'GeoTIFF'), ('陰影起伏図', 'GeoTIFF／PNGタイル'), ('等高線', 'GeoPackage／Shapefile'), ('傾斜量図', 'GeoTIFF'), ('地形解析用データ（赤色立体地図など）', '未定'), ('古墳分布分析に使う派生データ', '未定')]
    rows = ''.join(f'<tr><td>{e(n)}</td><td>{e(f)}（想定）</td><td>{badge("none","データ未確認")}</td><td>{badge("wait","未確認")}</td><td>—</td></tr>' for n, f in items)
    body = f'''{subhead("航空レーザ測量・地形分析データ", "航空機レーザ測量による地形データの公開を検討しています。現時点で公開しているデータはありません。", "データ・資料")}
<main id="main" class="sub"><div class="wrap">
<p class="callout">以下は公開を検討している項目の一覧です。実データの有無、公開の可否、ライセンスはいずれも確認中で、公開済みのデータはありません。</p>
<section><h2>公開予定の項目</h2><div class="scroll"><table class="t stack"><thead><tr><th>データ</th><th>形式</th><th>データの有無</th><th>ライセンス</th><th>取得</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section><h2>公開時に記載する情報</h2><div class="grid3">
<div class="panel box"><h3>測量の由来</h3><p>測量の実施主体・年度・点密度・元データの提供元と利用規約</p></div>
<div class="panel box"><h3>処理の内容</h3><p>使用ソフトウェア、メッシュ間隔、フィルタ処理、陰影の光源方向などの作成条件</p></div>
<div class="panel box"><h3>座標と範囲</h3><p>座標参照系（例：JGD2011 平面直角座標系 第II系）、標高基準、対象範囲</p></div>
</div></section>
</div></main>'''
    page('lidar.html', '航空レーザ測量・地形分析データ', body)

DS_ITEMS = [
    ('2024-03-30', '油山古墳群石室開口方向①', 'RH_240330_油山古墳群石室開口方向①.pdf', 'Google Earthの3D分布図に石室開口方向を記入'),
    ('2024-01-13', '油山古墳群の変遷①', 'RH_240113_油山古墳群の変遷①.pdf', '発掘報告書をもとにした5世紀後半〜8世紀前半の石室変遷'),
    ('2024-01-03', '油山古墳群分布図照合', 'RH_240103_油山古墳群分布図照合.pdf', '機関誌『七隈』、福岡市文化財MAP、奈文研 文化財総覧WebGISの古墳分布比較'),
    ('2023-12-29', '油山古墳群における立地の一例', 'RH_231229_油山古墳群における立地の一例.pdf', '地理院地図の断面図による立地標高の分析'),
    ('2023-11-09', '油山周辺における古墳群と集落を考える', 'RH_231109_油山周辺における古墳群と集落を考える.pdf', '古墳群と周辺集落遺跡の関係'),
    ('2023-09-16', '油山周辺における失われた古墳', 'RH_230916_油山周辺における失われた古墳.pdf', '発掘調査された古墳（七隈古墳群など）'),
    ('2023-09-03', '油山古墳群における複室古墳', 'RH_230903_油山古墳群における複室古墳.pdf', '各支群内の複室石室の分布'),
    ('2023-08-27', '油山古墳分布図 年代別航空写真比較', 'RH_230827_油山古墳分布図年代別航空写真比較.pdf', '年代別航空写真による分布の比較'),
]

def build_archive():
    rows = []
    for c in TARGET:
        for x in c['surveys']:
            pub = (f'<a class="ext" href="{c["report_web"]}">Web版</a> / <a class="ext" href="{REPORTREPO}/blob/main/{u(c["report_pdf"])}">PDF</a>' if x['method'] == '改訂版の公開' else badge('wait', '所在未登録'))
            rows.append(f'<tr><td><a href="kofun-{c["id"]}.html">{e(c["name"])}</a></td><td>{badge(METHOD_BADGE.get(x["method"],"none"), x["method"])}</td><td>{e(x["org"])}</td><td>{"<br>".join(e(i) for i in x["items"])}</td><td>{pub}</td></tr>')
    rel = J['related'][0]
    rows.append(f'<tr><td>{e(rel["name"])}（関連）</td><td>{badge("ok","発掘調査")}</td><td>福岡市埋蔵文化財課</td><td>発掘調査報告書</td><td>{badge("wait","所在未登録")}</td></tr>')
    ds = ''.join(f'<tr><td class="num">{d}</td><td>{e(t)}</td><td>{e(n)}</td><td>R.H</td><td><a class="ext" href="{DS}/blob/main/{u(f)}">PDF</a></td></tr>' for d, t, f, n in DS_ITEMS)
    body = f'''{subhead("調査資料アーカイブ", "調査主体と調査方法を区別して、油山山麓古墳群の調査資料を整理しています。", "データ・資料")}
<main id="main" class="sub"><div class="wrap">
<section><h2>資料の区分</h2><div class="kinds">
<div>{badge("ok","発掘調査")}<p>発掘調査によって得られた成果。報告書の記載が一次資料です</p></div>
<div>{badge("plan","現状調査")}<p>現存する古墳の状態を、発掘せずに記録した成果（墳丘・石室の実測図など）</p></div>
<div>{badge("none","改訂版の公開")}<p>既刊の報告書の図版・記述を転用・再編集して公開した版。原典は各報告書</p></div>
<div>{badge("wait","論文・分析")}<p>資料にもとづく解釈・比定・推定を含む分析</p></div>
<div>{badge("plan","GIS算出値")}<p>GISで機械的に算出した値（地物数・代表点など）</p></div>
</div></section>
<section><h2>古墳群別の調査資料</h2><div class="scroll"><table class="t stack"><thead><tr><th>古墳群</th><th>調査方法</th><th>調査主体</th><th>資料</th><th>公開・所在</th></tr></thead><tbody>{"".join(rows)}</tbody></table></div>
<p class="cap">「所在未登録」は、報告書原本の書誌情報（書名・刊行年・発行者）と所在を本ポータルにまだ登録していないことを示します。</p></section>
<section><h2>分析資料（Aburayama-data-science）</h2><p class="callout info">GIS分布データにもとづく空間分析です。解釈・推定を含むため、報告書の記載とは区別して扱ってください。</p>
<div class="scroll"><table class="t stack"><thead><tr><th>日付</th><th>題目</th><th>内容</th><th>分析者</th><th>資料</th></tr></thead><tbody>{ds}</tbody></table></div></section>
<section><h2>関連資料</h2><ul class="prose"><li><a class="ext" href="https://tateana1978.github.io/Research-report/timeline/">北部九州考古学年表</a>（油山古墳研究室）</li><li><a class="ext" href="{REPORTREPO}">Research-report リポジトリ</a>（報告書Web版・PDF版）</li></ul></section>
</div></main>'''
    page('archive.html', '調査資料アーカイブ', body)

def build_artifacts():
    body = f'''{subhead("考古遺物データベース", "Claude Codeで構築した考古遺物管理システムを、GitHubで無償公開する計画です。", "研究ツール")}
<main id="main" class="sub"><div class="wrap">
<p class="callout">現在、公開リポジトリはありません（公開準備中）。公開できた時点で、このページにリポジトリと利用方法を掲載します。</p>
<section class="grid2"><div class="panel box"><h2>システムの概要</h2><dl class="kv">
<dt>元になるシステム</dt><dd>表採遺物情報収集システム（福岡大学歴史研究部OBOG有志が運用）</dd>
<dt>構成</dt><dd>FastAPI ／ SQLite ／ Docker</dd>
<dt>主な機能</dt><dd>遺物の一覧・詳細表示、多軸の絞り込み検索、地図表示、Excel台帳の取込、遺物台帳（個票）の出力、ロール別の権限管理、DBバックアップ</dd>
<dt>公開状況</dt><dd>{badge("wait","公開準備中")} 考古遺物管理の目的で再構築したうえでGitHubで公開予定</dd>
<dt>リポジトリ</dt><dd>未公開（URL未確定）</dd></dl></div>
<figure class="panel cl-fig"><img src="img/panel-artifact-image.jpg" alt=""><figcaption>イメージ画像（デザイン確認用）。実際の出土・表採遺物ではありません</figcaption></figure></section>
<section class="prose"><h2>遺物データの公開について</h2><p>システムの公開と、遺物データそのものの公開は別に扱います。油山山麓古墳群の遺物情報を公開する場合は、出土・表採の別、出典、所蔵機関、利用条件を明示します。</p></section>
</div></main>'''
    page('artifacts.html', '考古遺物データベース', body)

def build_research():
    cat = [
        ('GIS', 'GIS分布図（KML）', '9古墳群＋周辺遺跡（全49本）', 'KML', 'WGS84', '未設定', GISREPO),
        ('表', '鳥越古墳群 古墳データ', '39行（id・支群・現存状況・墳形・標高・墳丘径・石室・開口方位など）', 'CSV（UTF-8）', '—', '未設定', f'{REPORTREPO}/blob/main/torigoe_d/torigoe_kofun.csv'),
        ('表', '倉瀬戸古墳群 古墳データ', '18基（標高・墳丘径・石室規模・開口方向・状態など）', 'JSON', '—', '未設定', f'{REPORTREPO}/blob/main/kuraseto/data/kuraseto.json'),
        ('文書', '現状調査報告書（改訂）', '7古墳群', 'HTML／PDF', '—', '未設定', REPORTREPO),
        ('分析', '空間分析資料', '8件（2023〜2024年）', 'PDF', '—', '未設定', DS),
        ('3D', 'Cesium 3D分布図', 'GIS-Data のKMLを表示', 'Webアプリ', 'WGS84', 'CesiumJS: Apache-2.0', GH + 'abcesium'),
    ]
    rows = ''.join(f'<tr><td>{badge("plan",k)}</td><td><a class="ext" href="{l}">{e(n)}</a></td><td>{e(d)}</td><td>{e(f)}</td><td>{e(crs)}</td><td>{badge("wait",lic) if lic=="未設定" else e(lic)}</td></tr>' for k, n, d, f, crs, lic, l in cat)
    fields = [('データID', '一意の識別子'), ('名称', 'データの名称'), ('対象', '古墳群・支群・古墳'), ('資料区分', '発掘調査／現状調査／実測図／論文／GIS算出値／推定'), ('調査主体・作成者', '組織名・個人名'), ('作成方法', '測量・実測・デジタイズ・算出の手順'), ('出典', '報告書・機関紙などの書誌情報'), ('形式', 'KML・CSV・GeoTIFF など'), ('座標系', 'EPSGコードなど'), ('利用条件', 'ライセンス'), ('バージョン・更新日', '改訂の履歴')]
    frows = ''.join(f'<tr><td><b>{e(a)}</b></td><td>{e(b)}</td></tr>' for a, b in fields)
    body = f'''{subhead("AI分析・研究データ基盤", "GIS・地形・分布・実測図・遺物情報を組み合わせて分析できるよう、まずデータの出典・形式・座標系・利用条件を揃えます。", "研究ツール")}
<main id="main" class="sub"><div class="wrap">
<p class="callout info">AI分析の機能は、現時点では実装していません。データを再利用しやすい形に整える段階です。</p>
<section><h2>現在利用できるデータ</h2><div class="scroll"><table class="t stack"><thead><tr><th>種類</th><th>データ</th><th>内容</th><th>形式</th><th>座標系</th><th>利用条件</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="cap">表形式データには報告書値と、GIS・計測による算出値が混在しています。値の由来は各データの元ページで確認してください。</p></section>
<section><h2>データ目録の記載項目</h2><p>今後公開するデータは、次の項目を揃えて目録に登録します。</p><div class="scroll"><table class="t"><thead><tr><th>項目</th><th>内容</th></tr></thead><tbody>{frows}</tbody></table></div></section>
</div></main>'''
    page('research-data.html', 'AI分析・研究データ基盤', body)

NEWS = [
    ('2026.12.06', '研究データポータルの試作版を作成しました（GIS-Data・abcesium・Research-report と接続）', 'about.html'),
    ('2026.11', '倉瀬戸古墳群 現状調査報告 デジタル版（2026年11月改訂）を公開しました', 'kofun-kuraseto.html'),
    ('2024.04.30', 'GIS分布図（KML）リポジトリを更新しました', 'gis.html'),
    ('2024.04.20', 'Cesiumによる油山山麓古墳群及び周辺遺跡の3D分布図を公開しました', '3d.html'),
    ('2024.03.30', '分析資料「油山古墳群石室開口方向①」を公開しました', 'archive.html'),
]

def build_news():
    rows = ''.join(f'<tr><td class="num">{d}</td><td><a href="{l}">{e(t)}</a></td></tr>' for d, t, l in NEWS)
    body = f'''{subhead("お知らせ・データ更新履歴", "データと資料の公開・更新の履歴です。日付は各リポジトリの記載またはコミット日によります。")}
<main id="main" class="sub"><div class="wrap"><section><table class="t"><thead><tr><th>日付</th><th>内容</th></tr></thead><tbody>{rows}</tbody></table></section></div></main>'''
    page('news.html', 'お知らせ', body)

def build_about():
    body = f'''{subhead("このサイトについて", "研究目的、資料の取り扱い、出典、利用条件を説明します。")}
<main id="main" class="sub"><div class="wrap prose">
<section><h2>研究目的</h2><p>油山山麓に分布する古墳群について、これまで蓄積されてきた考古学的調査成果を整理・公開し、GIS・3D地形・航空レーザ測量・遺物情報などの研究データを無償で提供します。研究者や学生が自らデータを取得し、分析・再利用できる環境をつくることを目的としています。</p><p>利用者別の入口は設けず、すべての利用者が同じ研究情報・調査資料・地理空間データにアクセスできる構成にしています。</p></section>
<section><h2>対象範囲</h2><p>研究対象：{"・".join(e(c["name"]) for c in TARGET)}の{len(TARGET)}古墳群。</p><p>追加予定：{"・".join(e(c["name"]) for c in PLANNED)}。</p><p>七隈古墳群は関連資料として扱い、対象に含めるかは研究範囲の確認後に判断します。</p></section>
<section><h2>資料の取り扱い</h2><ul><li>一次資料（発掘報告書・実測図・写真・測量データ）を優先します</li><li>発掘調査・現状調査・実測図・論文による解釈・GIS算出値・推定を区別して表示します</li><li>出典を確認できない情報は事実として掲載せず、「未確認」「資料未登録」と表示します</li><li>古墳の形状・石室構造・年代・遺物の情報を、AIの一般知識で補うことはしません</li><li>デザイン確認用の画像には「イメージ画像」と表示しています</li></ul></section>
<section id="sources"><h2>資料の出典</h2><ul>
<li>報告書Web版・PDF版：油山古墳研究室 <a class="ext" href="{REPORTREPO}">Research-report</a>（掲載図版の一部は、福岡大学の書面による了解のもと既刊報告書から転用）</li>
<li>GIS分布図：<a class="ext" href="{GISREPO}">GIS-Data</a></li>
<li>3D分布図：<a class="ext" href="{GH}abcesium">abcesium</a>（CesiumJS）</li>
<li>分析資料：<a class="ext" href="{DS}">Aburayama-data-science</a></li></ul></section>
<section id="terms"><h2>利用条件</h2><p class="callout">現在、各リポジトリにはライセンスが設定されていません。データを論文・授業・二次配布などで利用する場合の条件は、ライセンスの設定後にこの欄で案内します。それまでは出典（リポジトリ名とURL）を明記し、二次配布の前に運営者へ確認してください。</p><p>既刊報告書から転用した図版の著作権は、原典の発行者に帰属します。</p></section>
<section><h2>発行者</h2><p>油山古墳研究室</p></section>
</div></main>'''
    page('about.html', 'このサイトについて', body)

# ---------------------------------------------------------------- 検索・地図用データ
def build_sitejs():
    idx = [{'t': '古墳群一覧', 'u': 'kofungun.html', 'k': '古墳群 一覧 比較'}]
    for c in CL:
        idx.append({'t': c['name'], 'u': f'kofun-{c["id"]}.html', 'k': ' '.join([c['name'], c['geo'], '追加予定' if c['status'] == 'planned' else '', ' '.join(x['org'] + ' ' + x['method'] + ' ' + ' '.join(x['items']) for x in c['surveys'])])})
    for f, t, k in [('gis.html', 'GIS・地理空間データ', 'GIS KML QGIS ダウンロード 分布図 座標'), ('3d.html', 'Cesium・3D地形表示', 'Cesium 3D 地形'), ('lidar.html', '航空レーザ測量・地形分析データ', '航空レーザ LiDAR DEM DSM 陰影起伏図 等高線 傾斜量図'), ('archive.html', '調査資料アーカイブ', '報告書 発掘調査 現状調査 実測図 分析 論文 石室開口方向 変遷 七隈'), ('artifacts.html', '考古遺物データベース', '遺物 GitHub 管理システム'), ('research-data.html', 'AI分析・研究データ基盤', 'AI データサイエンス CSV JSON メタデータ'), ('news.html', 'お知らせ・更新履歴', 'お知らせ 更新'), ('about.html', 'このサイトについて', '目的 出典 利用条件 ライセンス')]:
        idx.append({'t': t, 'u': f, 'k': k})
    data = {'clusters': [{'id': c['id'], 'name': c['name'], 'geo': c['geo'], 'color': c['color'], 'status': c['status']} for c in CL], 'search': idx, 'news': [{'d': d, 't': t, 'u': l} for d, t, l in NEWS]}
    open(os.path.join(ROOT, 'data/site.js'), 'w', encoding='utf-8').write('// 自動生成: tools/build.py\nwindow.SITE=' + json.dumps(data, ensure_ascii=False) + ';\n')

if __name__ == '__main__':
    build_sitejs(); build_index(); build_list()
    for c in CL: build_cluster(c)
    build_gis(); build_3d(); build_lidar(); build_archive(); build_artifacts(); build_research(); build_news(); build_about()
    print('built', len([f for f in os.listdir(ROOT) if f.endswith('.html')]), 'pages')
