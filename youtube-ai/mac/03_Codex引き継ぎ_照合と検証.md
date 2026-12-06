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

| ID | 確認対象のモデル・構成 | 参照先URL | 確認日 | 結果 | 台本の直し |
|---|---|---|---|---|---|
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
| V-03 | 「このMacについて」のチップ・メモリ・macOS表示 | macOSのバージョン | 本編1、素材S2 |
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
| V-03 | MacBook Air（M1, 2020） | https://support.apple.com/ja-jp/102869 | 2026-12-06 | 端末情報はM1、8GB、macOS 27.2.1を確認。画面実操作は保留。 | 使用機のテロップは現行比較の機種名と区別。 |
| V-04 | | (実演) | | | |
| V-05 | | (実演) | | | |
| V-06 | | (実演) | | | |

## D. 投稿・収益の記録(準備だけ)

- 投稿ごとに記録する項目の案:公開日/タイトル/尺/再生数/平均視聴時間/概要欄リンクのクリック数/成約件数(計測できる場合)/売上/費用
- 記録ファイルの場所と形式は、Codexから提案してほしい(このフォルダ内、またはイクマとは別のドライブフォルダ)
- アフィリエイトの登録はまだしない(りくとの判断待ち)

## E. 短尺01 v0の照合（2026-12-06）

| ID | 判定と制作への反映 |
|---|---|
| S-01・S-02 | 正式名はMacBook Neo。A18 Pro、8GBユニファイドメモリ、256GBまたは512GB SSD。USB-C形状のUSB 3（最大10Gb/s）とUSB 2（最大480Mb/s）が各1基、3.5mm端子。外部画面出力はUSB 3側。参照 https://www.apple.com/jp/macbook-neo/specs/ |
| S-03・S-04 | 手元のM1 AirのEditsはmacOS版（バンドルの対象はMacOSX、バージョン457.0.0）。2K/60の表示を確認し、エクスポートを押すと準備・進捗へ直接遷移。進行中に0%〜11%と注意文、完了表示を確認した範囲では残り秒数なし。録画は画質表示→エクスポート→進捗に修正。秒数の実測は未完了。 |
| S-05・S-07 | Apple比較ページの選択肢に対象3機種あり。保存容量（内蔵SSD）はストレージと対応。価格の映り込みと表示順は最終キャプチャで確認。 https://www.apple.com/jp/mac/compare/ |
| S-06 | YouTubeでは明らかに架空の2D映像単体は開示不要。AI生成音楽は開示例として明記されているため、BGM制作方法を最終版で確認し、該当する場合はStudioのAIの使用を「はい」。Instagramはリアルに聞こえる合成音声・写実的な生成映像が開示対象。この版の投稿設定は合成音声を維持する場合にAI情報ラベルを付ける運用とする。キャプションは「会話シーンはオリジナルの2Dアニメーション、ナレーションは音声合成」など制作実態に合わせる。 https://support.google.com/youtube/answer/14328491 ・ https://about.fb.com/news/2024/04/metas-approach-to-labeling-ai-generated-content-and-manipulated-media/ |
| S-08 | 音声モデルNIT ATR503 M001の配布元COPYINGはCC BY 3.0。商用を一律に禁じる条件なし。出力音声の扱いを明記する条項は確認できていないため、掲載時は「音声合成：Open JTalk / HTS Voice NIT ATR503 M001（HTS Working Group、CC BY 3.0、ピッチ・エコー加工あり）」とライセンスURLを両方の投稿文に添える運用。 https://sources.debian.org/src/hts-voice-nitech-jp-atr503-m001/1.05-8/COPYING ・ https://creativecommons.org/licenses/by/3.0/ |
| S-09 | READMEと台本を照合。実画面の差し込みは18.05〜23.10秒と23.10〜27.40秒。27.40秒以降も28.05秒まで音声が残るとREADMEにあるので、台本の「台詞なし」と揃える。MP4の全編視聴とv1の確認は保留。 |

## F. 短尺01 v1の照合（2026-12-06）

- S-10：voice.pyでMMDAgent_Example-1.8のtakumi_happy.htsvoiceとmei_normal.htsvoiceを確認。配布プロジェクト https://mmdagent.sourceforge.io/ と公開クレジット例 https://docs.yeonhong.studio/en/yeonhong/voice/credits は既存の著作者・CC BY 3.0表記と整合。実際に取得したアーカイブ内の各モデルのCOPYING原文は未照合。概要欄・キャプションのクレジットは維持し、ライセンスURLと併せて配布元URLを入れる。広島弁の聞こえ方は聴取未確認。
- S-11：GitHub上のMP4ヘッダーで30.0秒・1080×1920・映像900フレーム・AVC/AACを確認。READMEとtimeline.jsonはEdits 19.30〜23.10秒、公式比較 23.10〜28.00秒で一致。最後の字幕の指定は28.68秒まで、保存CTAは28.00秒開始。0.68秒の重なりを意図として台本に書くか、CTAを28.68秒以降にずらす。MP4の全編視聴と最終実画面の照合は保留。
- S-12：キャプションの制作方法の記載はREADMEと整合。Instagramでは合成音声を維持する場合は投稿画面のAI情報をオンにする運用。YouTubeは架空と分かる2D映像単体で開示不要。実在人物を模倣しない合成音声・プログラム合成BGMについては、最終版の実音とBGMの作り方を確認してStudioの開示設定を判断。 https://support.google.com/youtube/answer/14328491 ・ https://about.fb.com/news/2024/04/metas-approach-to-labeling-ai-generated-content-and-manipulated-media/

## G. 短尺01 v2の照合（2026-12-06）

- S-13：scene.htmlと投稿文面に球団名・ロゴ・背番号の使用は確認されず、赤い無地の観戦服として描画。球団名を会話で観戦先として説明する場合と、チャンネル名・アイコン等で出所や提携を示すように使う場合は判断が異なる。現行デザインで制作を継続できる。ロゴや公式ユニフォーム意匠の追加は、完成デザインと用途を別に確認する。特許庁 https://www.jpo.go.jp/system/laws/rule/kaisetu/h26/document/tokkyo_kaisei26_36/04syou.pdf
- S-14：v2台本とtimeline.jsonで実画面はEdits 18.10〜22.00秒、Apple 22.00〜27.31秒。最後の台詞の終端は27.16秒、保存画面への切り替えは27.31秒（0.15秒後）。scene.htmlではCTA時に会話字幕を非表示にする。開始台詞の句読点（台本「！」、画面用「。」）等の軽微な差あり。MP4の取得は確認。全編の視聴・聴取および差し込み後の検証は未実施。
- S-10・S-12：投稿文面にTakumi・Meiの配布元URLとCC BY 3.0へのリンクを確認。配布データ内のライセンス原文確認は引き続き保留。InstagramのAI情報とYouTubeの最終設定はF節の方針を適用する。本文のNeo正式表記の確認待ち記述は整理可能。

## H. 短尺01 v3の照合（2026-12-06）

- 代表の試写フィードバック「今回作成したのいいよ」を受領。観戦前のおっちゃんのキャラクターと演出はv3を採用。実画面の差し込みと完成版の確認は未完了。
- S-15：カープは観戦先としてセリフ・字幕で言及し、キャプションはその引用。投稿文面に球団・選手との関係がない旨あり。チャンネルの出所表示とは分けた現行案で制作を継続する判断。参考 https://www.jpo.go.jp/system/laws/rule/kaisetu/h26/document/tokkyo_kaisei26_36/04syou.pdf
- S-16：timeline.json、SRT、描画ソースを照合。最後の台詞の終端28.01秒、退場28.20秒、保存画面開始28.30秒で、退場から0.10秒後。Edits 19.20〜21.60秒、Apple比較ページ21.60〜25.90秒。完成MP4の通し確認と、短くなった比較画面の文字の読みやすさは差し込み後に確認する。
