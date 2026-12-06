# 油山山麓古墳群 考古学研究データポータル（試作版 2026-12-06）

静的HTMLサイトです。`index.html` をブラウザで直接開いても、GitHub Pages や tateana.com に置いても、同じように表示されます。

## フォルダ構成
```
index.html            トップページ
kofungun.html         古墳群一覧
kofun-<id>.html       古墳群別ページ（9件：対象7＋追加予定2）
gis.html 3d.html lidar.html archive.html artifacts.html research-data.html news.html about.html
css/style.css         共通CSS（全ページ共通・相対パス）
js/main.js            ナビ・検索・分布図描画（外部ライブラリなし）
data/kofungun.json    古墳群マスター（ここを編集する）
data/geo.js           KMLから抽出した座標（自動生成）
data/site.js          検索・地図用データ（自動生成）
img/                  画像
tools/build_geo.py    KML → data/geo.js
tools/build.py        data → 全HTML
```

## 古墳群の追加・更新
1. `data/kofungun.json` の `clusters` に1件追加する（不明な値は null のまま）
2. 新しい古墳群のKMLを使う場合は `tools/build_geo.py` の targets に名前を足し、
   `python3 tools/build_geo.py <GIS-Dataフォルダ>` を実行する
3. `python3 tools/build.py` を実行する

## 画像
- `img/card-*.jpg`：各古墳群「現状調査報告書（改訂）Web版」（Research-report）の掲載写真を縮小したもの
- `img/hero-image.jpg` `panel-3d-image.jpg` `panel-artifact-image.jpg` `policy-image.jpg`：デザイン参考画像から切り出したイメージ画像。画面上に「イメージ画像」と注記しています。実データの画像ができたら差し替えてください

## 接続済み（URLを確認済み）
- GIS-Data（KML）、abcesium（Cesium 3D）、Research-report（7古墳群のWeb版：すべて表示を確認済み）、Aburayama-data-science

## 未確認・要対応
- 遺物管理システム：公開リポジトリなし →「公開準備中」と表示
- 航空レーザ測量データ：実データ・ライセンスともに未確認 →「未公開」と表示
- 各リポジトリのライセンスが未設定 → about.html の利用条件は暫定の文言
- 報告書原本（福岡市・福岡大学・歴史研究部機関紙）の書誌情報 →「書誌情報未登録」と表示
- 七隈古墳群を対象に含めるかどうか → 現時点では関連資料として扱っています
