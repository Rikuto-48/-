# Codexへの依頼文(代表がそのまま渡す用)と、監査合格後の手順

作成:2026-12-09 / 作成:Claude Code(制作側) / 代表承認:2026-12-09(独立再監査の依頼、合格後の30秒本番書き出し)

## 1. Codexへの依頼文

```
Codexへ:原画アニメ30秒対応の安定化について、独立再監査をお願いします。

・ブランチ:claude/cool-davinci-8vhwxp
・監査対象コミット:8fba541 以降の最新(制作の実体は 4bb61b4。4bb61b4 以後は資料・試験結果・確認用プログラムだけ)
・前回の監査対象:1c3ca4a(制作実体 98283ba)
・手順と確認点:youtube-ai/tenshoku/72_Codex再監査引き継ぎ_30秒_安定化.md
・修正記録:youtube-ai/tenshoku/71_原画アニメ_30秒_安定化_修正記録と検証結果.md(回帰試験は31項目。軽量24・人物入り7)
・監査記録は youtube-ai/tenshoku/anime_v3/audit/独立監査/監査_<監査日>_<対象コミット7桁>.md に、テンプレート.md の書式で保存してください(制作側はこのフォルダを書きません)
・合否と、A/B/Cの指摘、再監査の条件を書いてください

代表の承認:独立監査に合格したら、30秒の本番動画を書き出します(2並列・FFmpeg 2スレッド、既存ファイルは上書きしない)。公開は代表の確認後です。
```

## 2. 監査に合格した後の手順(制作側。代表への再承認は不要)

```bash
cd youtube-ai/tenshoku/anime_v3/src
test ! -e ../../試写/03_チャンネル紹介_原画アニメ30秒_縦.mp4 && python3 prender.py 9x16 ../../試写/03_チャンネル紹介_原画アニメ30秒_縦.mp4 --script script30.json --quality prod --jobs 2 --ffmpeg-threads 2 --report ../audit/本番書き出し_30秒_縦.json
test ! -e ../../試写/03_チャンネル紹介_原画アニメ30秒_横.mp4 && python3 prender.py 16x9 ../../試写/03_チャンネル紹介_原画アニメ30秒_横.mp4 --script script30.json --quality prod --jobs 2 --ffmpeg-threads 2 --report ../audit/本番書き出し_30秒_横.json
python3 check_final.py ../../試写/03_チャンネル紹介_原画アニメ30秒_縦.mp4 --script script30.json --mode 9x16 --out ../design/最終確認_30秒_縦 --report ../audit/最終確認_30秒_縦.json
python3 check_final.py ../../試写/03_チャンネル紹介_原画アニメ30秒_横.mp4 --script script30.json --mode 16x9 --out ../design/最終確認_30秒_横 --report ../audit/最終確認_30秒_横.json
```

- `prender.py` は、点検にすべて合格したときだけ出力の名前に置く。`prender.py` 自体は既存ファイルの上書きを止めないため、コマンドの先頭の `test ! -e …` で、同じ名前のファイルがあるときは書き出さない(監査対象のプログラムは変えない)。今は `試写/03_…` は無い
- `check_final.py`:仕様(1080×1920・30fps・900コマ・H.264 yuv420p・AAC・faststart)、音量(-14 LUFS 目安)を機械で確認し、字幕・口の動き・全体の確認画像を作る。字幕・口の動き・表情・外見・ロゴ・締めは画像を見て確かめ、結果を記録に書く
- 投稿用の情報:`74_30秒チャンネル紹介_投稿用情報.md`
- 確認方法の試し:承認済みの10秒最終試作(`試写/02_…縦_最終試作.mp4`)で `check_final.py` を実行し、機械の確認に合格・確認画像で口の動きが見えることを確かめた(2026-12-09)
