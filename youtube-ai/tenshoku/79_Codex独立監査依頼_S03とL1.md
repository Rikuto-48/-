# Codexへの依頼文:短尺S03・長尺L1台本の独立監査

作成:2026-12-09(Claude Code) / 記録先:監査の結果は Codex が `anime_v3/audit/独立監査/` に書く(制作側はこのフォルダに書かない)

## 依頼の範囲

1. **短尺S03「「辞めたい」は逃げ?」**:台本・音声・字幕・画面の設計・投稿文・ストーリー素材・描画の改修(資料77)
2. **長尺L1「初めての転職面談、何を準備する?」**:台本の初稿(資料78)。映像・音声はまだ無い

S03の**映像はまだ書き出していない**。新しい音声を `anime_v3/src/approved_audio.json` に登録するには代表の承認が要り、承認前のため `validate.py` が「承認済みの音声と違うWAV」で止める(これは仕様どおり)。今回は書き出し前の監査(台本・音声・設計・コード)をお願いし、書き出した後に動画の監査を追加でお願いしたい。

## 対象のファイル

| 種類 | ファイル |
|---|---|
| 資料 | `77_短尺S03_台本_投稿文_ストーリー.md`、`78_長尺L1_台本_初めての転職面談の準備.md`、企画 `76_…md` |
| 台詞・時間 | `short03/src/tts.py`、`short03/src/timeline.json`、`short03/lab/*.lab` |
| 音声 | `short03/audio/mix.wav`(sha256 b46dbeef…a598f63)、`short03/audio/voice_only.wav`(sha256 6ef4ba71…c34c203fd90392)、作り方 `short03/src/mix.py` |
| 口の形 | `short03/visemes.json`(`short03/src/visemes_from_lab.py` で作成) |
| 画面の設計 | `anime_v3/src/script_s03.json`、`anime_v3/src/layout_s03_9x16.json` |
| ストーリー | `short03/story/S03_ストーリー_{1_前日,2_当日,3_翌日}.png`、作り方 `short03/src/story.py` |
| 描画の改修 | `anime_v3/src/render.py`・`validate.py`・`overlays.py`(下の説明) |

## 描画の改修(追加のみ。既定の動きは変えない設計)

| ファイル | 変更 | 既存の動画への影響 |
|---|---|---|
| `render.py` | 台本に `visemes`(口の形データのパス)があればそれを使う。無ければ今までの `anime/src/visemes.json` | 30秒紹介・10秒試作の台本には `visemes` が無いので変わらない |
| `validate.py` | 同じく `visemes` を読み、ファイルが無ければ ScriptError | 同上 |
| `overlays.py` | アイコン `door`・`star` を追加。メモに `labels`(複数行)を追加(1行なら今までと同じ描き方)。カードが3枚でない時だけ中央寄せ | 3枚のカード・1行のメモは同じ計算式。script30 の 2.0・14.5・21.5 秒の静止画を改修の前後で書き出し、**バイト単位で一致**を確認(自己点検) |

再現の手順(書き出しの前):

```
cd youtube-ai/tenshoku/anime_v3/src
python3 validate.py script_s03.json    # 音声の未登録2件だけが出るはず
python3 validate.py script30.json      # 今までどおり合格
```

## 確認してほしいこと

S03は資料77の6章(S03-01〜06)、L1は資料78の7章(L1-01〜04)。とくに:

- S03-02:「逃げかどうかより」が、退職を勧める/我慢を勧めるのどちらにも聞こえないか
- S03-05:描画の改修で既存の30秒紹介の見た目が変わっていないか
- L1-01:【要照合 T-09】一般的な初回面談の流れの言い方
- 投稿文:プロフィールへの誘導の文が入っていないこと(代表の決定:紹介ページ完成後に開始)

## 書き出しの後(代表が音声を承認した後)

```
cd youtube-ai/tenshoku/anime_v3/src
test ! -e ../../試写/04_S03_辞めたいは逃げ_縦.mp4 && python3 prender.py 9x16 ../../試写/04_S03_辞めたいは逃げ_縦.mp4 --script script_s03.json --quality prod --jobs 2 --ffmpeg-threads 2 --report <報告のJSON>
python3 check_final.py ../../試写/04_S03_辞めたいは逃げ_縦.mp4 --script script_s03.json --mode 9x16 --out <確認画像のフォルダ> --report <報告のJSON>
```

Macで2並列が厳しい場合は、30秒紹介と同じく1並列・FFmpeg 2スレッド。

## 制作側の自己点検の結果

- 台詞の読み(音素)を全11行確認。読み間違いなし
- 文字の位置:Shortsの範囲・TikTokの推定範囲を避けた(締めの文字は2行・60pxに変更して右のボタン列を避けた)
- 禁止事項・重複:資料77の2章・資料78の5章
- 費用:0円

---

## 追加の依頼(2026-12-09 2回目:代表の指示を受けて)

代表の指示:S03の音声をCodexの独立監査に回す。音声の正式承認(`approved_audio.json` への登録)は**監査結果を代表が確認した後**。承認後にメモリ保護を維持して書き出す。S04の制作と、L1を5〜7分にすること。

### A. 音声の監査(S03・S04)

承認済みの一覧に入れてよいかを、音声ごとに判定してください(登録そのものは代表の承認の後。制作側は登録しない)。

| 動画 | ファイル | sha256 | 長さ |
|---|---|---|---|
| S03 | `short03/audio/mix.wav` | `b46dbeef261975869a4f3499fd2c66b1218651f4e2ada471299d0a350a598f63` | 28.0秒 |
| S03 | `short03/audio/voice_only.wav` | `6ef4ba71f36816bb72f40a7404b5a87d10c080687056e85efed34c203fd90392` | 28.0秒 |
| S04 | `short04/audio/mix.wav` | `f3de4c09aae98016deec461505bda852ab4404238bc110b2d68f19180f0cff4d` | 30.0秒 |
| S04 | `short04/audio/voice_only.wav` | `66d3f5b110ee009ced7dbc3c4d32b0fb22de1ef04a519c368c262f52f4db1c50` | 30.0秒 |

見てほしいこと:台詞の読み(台本どおりか。S04の「なになにした」)、声と字幕の時間(`timeline.json`)、音割れ・ノイズ、BGM・効果音が声を邪魔していないか、声のクレジット(資料77の3章)が使い方と合っているか。

再現:各 `short0X/src/tts.py`(声。Open JTalk と MMDAgent_Example-1.8 の Voice が必要)→ `visemes_from_lab.py` → `mix.py ../audio/mix.wav ../audio/voice_only.wav`。

### B. S04

資料 `80_短尺S04_台本_投稿文_ストーリー.md` の6章(S04-01〜06)。描画プログラムの変更は無し。台本 `anime_v3/src/script_s04.json`・`layout_s04_9x16.json`。

### C. L1 第2稿

資料78を第2稿に更新した(5〜7分。推定 約5分30秒)。第1稿の「約9〜10分」は見積もりの誤りで、実際は約5分20秒相当だった(資料78の冒頭に訂正を記載)。見てほしいことは資料78の7章(L1-01〜05)。とくに練習の場面(おっちゃんが担当の役)で、特定のサービスの対応を約束していないか。

### D. 既存の動画への影響の再確認(制作側の自己点検)

S03で `render.py`・`validate.py`・`overlays.py` に足した機能が、既存の動画を変えていないことを、**全コマ**で確かめた。改修前(33deb02)と今の版で、30秒紹介(縦・横 各900コマ)と10秒試作(`script10.json`・`script10_f.json`、縦・横 各300コマ)を描き、コマごとのmd5を比べた。結果は下の表(制作側の記録。Codexの再確認をお願いします)。

再現:`render.py <9x16|16x9> null.raw --script <台本> --range 0 <コマ数> --manifest <記録.json>` を改修前と今の版で実行し、記録の「コマ」を比べる(`null.raw` は /dev/null へのリンク)。
