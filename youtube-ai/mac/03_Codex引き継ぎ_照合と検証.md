# Codex引き継ぎ:照合・検証メモ(最初の3本)

作成:2026-12-06 / 担当:Claude Code → Codex
対象:`01_企画表_最初の3本.md`、`02_台本_AirとProの選び方.md`

## 進め方

- 照合した項目ごとに、**確認対象のモデル(チップ・構成)/参照先URL/確認日/結果**を下の表に記入する
- 台本の数値・台詞はClaude Codeが直す。Codexは結果を書くところまで。台詞と違ったときは「台本の直しが必要」と書く
- 価格・仕様は Apple公式(apple.com/jp の製品ページ・技術仕様・比較ページ・オンラインストア)を一次情報にする。量販店・ニュース記事は使わない
- 有料ツールの契約・機材購入が必要になったら、作業を止めて、りくとの判断を待つ

---

## A. 仕様・価格の照合(1本目の台本)

合格基準:Apple公式の該当ページに同じ記載があり、URLと確認日が記録されていること。構成によって違う項目は、どの構成の値かが書かれていること。

| ID | 確認する内容 | 確認方法 | 関わる台詞・画面 |
|---|---|---|---|
| C-01 | 国内新品ストア | https://www.apple.com/jp/shop/buy-mac | 2026-12-06 | Neo、Air 13/15、Liquid Retina XDRのPro 14/16、別系統のPROLED XDR搭載Proを確認。 | 冒頭でNeoに触れ、詳細比較はAir 13型M5とPro 14型M6と明示。 |
| C-02 | Air 13/15、Liquid Retina XDR Pro 14/16、PROLED XDR Pro | https://www.apple.com/jp/mac/compare/ | 2026-12-06 | AirはM5。Liquid Retina XDRの14型はM6/M5 Pro/M5 Max、16型はM5 Pro/M5 Max。PROLED XDRはM5 Pro/M5 Max。 | 製品名のProとチップ名のProを区別。 |
| C-03 | Air M5 / Pro 14 M6 | https://www.apple.com/jp/newsroom/2026/03/apple-introduces-the-new-macbook-air-with-m5/ ・ https://support.apple.com/en-qa/148541 | 2026-12-06 | Airはファンレス、比較対象のPro 14 M6はApple修理資料にファンあり。 | 長時間の性能差は実測値として語らない。 |
| C-04 | Air 13 M5 / Pro 14 M6 | https://www.apple.com/jp/macbook-air/specs/ ・ https://www.apple.com/jp/macbook-pro/liquid-retina-xdr-display/specs/ | 2026-12-06 | Air 13.6型 Liquid Retina 500ニト。Pro 14.2型 Liquid Retina XDR、SDRは屋外最大1,000ニト、HDRピーク1,600ニト。 | 輝度の条件を表示。 |
| C-05 | Air 13 M5 / Pro 14 M6 | https://www.apple.com/jp/macbook-air/specs/ ・ https://www.apple.com/jp/macbook-pro/liquid-retina-xdr-display/specs/ | 2026-12-06 | Thunderbolt 4はAir 2基、Pro 3基。両方にMagSafe 3、3.5mm。ProにHDMIとSDXC。 | 比較対象の構成名を表示。 |
| C-06 | Air 13 M5 / Pro 14 M6 | https://www.apple.com/jp/macbook-air/specs/ ・ https://www.apple.com/jp/macbook-pro/liquid-retina-xdr-display/specs/ | 2026-12-06 | Air 1.23kg、動画最大18h・Web最大15h。Pro 1.55kg、動画最大24h・Web最大16h。Appleの試験種別ごとの公称最大値。試験脚注の詳細転記は保留。 | 動画とWebは分けて表示。 |
| C-07 | Air 13 M5 16GB/512GB / Pro 14 M6 16GB/1TB | https://www.apple.com/jp/shop/buy-mac ・ https://www.apple.com/jp-edu/shop/buy-mac | 2026-12-06 | 開始価格はAir 224,800円、Pro 339,800円（差115,000円）。学割は206,800円・322,800円。Neo 119,800円、PROLED XDR搭載Pro 499,800円から。 | 開始価格同士で標準SSD容量も違うと明記し、収録日に再確認。 |
| C-08 | Air 13 M5 / Pro 14 M6 | https://www.apple.com/jp/macbook-air/specs/ ・ https://www.apple.com/jp/macbook-pro/liquid-retina-xdr-display/specs/ | 2026-12-06 | 購入時構成はAir 16/24/32GB・512GB〜4TB、Pro M6は16GBから・1〜4TB。構成別の追加価格と購入後増設の公式根拠は保留。 | 内蔵SSDを指していると明確にする。 |

## B. 操作・実演の検証

合格基準:手元のmacOS(バージョンを記録)で、台本どおりの操作で同じ画面・結果になること。実演は同じ条件でもう一度やっても、台詞の結論が変わらないこと。

| ID | 検証する内容 | 条件として記録するもの | 関わる台詞・画面 |
|---|---|---|---|
| V-01 | ブラウザ+AIチャットを開いた状態のアクティビティモニタ(メモリ使用量・メモリプレッシャー・CPU) | 機種/macOS/ブラウザとタブ数/開いたサイト/再起動からの時間/他に起動中のアプリ | 本編4①、素材S3、冒頭10〜15秒 |
| V-02 | 動画書き出しの所要時間と、そのときのアクティビティモニタ | 機種/アプリとバージョン/素材の解像度・長さ/書き出し設定/電源接続の有無/2回の測定値 | 本編4②、素材S4 |
| V-03 | MacBook Air（M1, 2020） | https://support.apple.com/ja-jp/102869 | 2026-12-06 | 端末情報はM1、8GB、macOS 27.2.1を確認。画面実操作は保留。 | 使用機のテロップは現行比較の機種名と区別。 |
| V-04 | 2本目の5操作(Finder、command+スペース、shift+command+3/4/5と保存先、command+tab、赤いボタン/command+W/command+Q)が台詞どおりに動くか | macOSのバージョン、キーボード配列(JIS/US) | 2本目の台本(作成予定) |
| V-05 | 収録前の準備:集中モードで通知を止める手順、収録用ユーザーの作り方、メニューバー・デスクトップに個人情報が出ない状態 | macOSのバージョン | 素材S6、全動画の収録 |
| V-06 | アクティビティモニタの「メモリ」タブ、システム設定のストレージ画面の場所と表示項目 | macOSのバージョン | 3本目の台本(作成予定) |

## C. 記録欄

| ID | 確認対象のモデル・構成 | 参照先URL | 確認日 | 結果 | 台本の直し |
|---|---|---|---|---|---|
| C-01 | | | | | |
| C-02 | | | | | |
| C-03 | | | | | |
| C-04 | | | | | |
| C-05 | | | | | |
| C-06 | | | | | |
| C-07 | | | | | |
| C-08 | | | | | |
| V-01 | | (実演) | | | |
| V-02 | | (実演) | | | |
| V-03 | | (実演) | | | |
| V-04 | | (実演) | | | |
| V-05 | | (実演) | | | |
| V-06 | | (実演) | | | |

## D. 投稿・収益の記録(準備だけ)

- 投稿ごとに記録する項目の案:公開日/タイトル/尺/再生数/平均視聴時間/概要欄リンクのクリック数/成約件数(計測できる場合)/売上/費用
- 記録ファイルの場所と形式は、Codexから提案してほしい(このフォルダ内、またはイクマとは別のドライブフォルダ)
- アフィリエイトの登録はまだしない(りくとの判断待ち)
