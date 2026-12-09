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
