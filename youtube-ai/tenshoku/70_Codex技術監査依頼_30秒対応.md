# Codex技術監査の依頼:30秒対応の改修と絵コンテ

作成:2026-12-07 / 作成:Claude Code / 監査:Codex(独立監査) / 最終判断:代表
ブランチ:`claude/cool-davinci-8vhwxp`/基準コミット(改修前):`de85267`/監査対象のコミットは代表への報告に書く

## 1. 監査してほしいもの

| もの | 場所 |
|---|---|
| 台本と絵コンテ | `youtube-ai/tenshoku/67_原画アニメ_30秒_台本と絵コンテ.md`、`anime_v3/design/絵コンテ_30秒_縦.png`・`_横.png` |
| 必要素材リスト | `68_原画アニメ_30秒_必要素材リスト.md` |
| 改修記録・テスト結果・残っている課題 | `69_原画アニメ_30秒対応_改修記録とテスト結果.md`、`anime_v3/audit/30秒対応_テスト結果.json` |
| プログラム | `anime_v3/src/render.py`(差分は `git diff de85267 -- youtube-ai/tenshoku/anime_v3/src/render.py`)、`overlays.py`・`validate.py`・`prender.py`・`test30.py`・`storyboard30.py` |
| 30秒版の台本・配置 | `anime_v3/src/script30.json`・`layout30_9x16.json`・`layout30_16x9.json` |

## 2. 確認してほしい点

### A. 30秒対応(前回の指摘A項目)
- [ ] 10秒固定の値が残っていない(`render.py` の `int(DUR*FPS)`・`voice10.wav`・`mix10.wav` の固定。10秒版の既定値としてだけ残る)
- [ ] 尺・fps・音声・台詞・カット時刻を台本から読んでいる
- [ ] 900コマの通しで、欠落・重複・順番違いを見つけられる(テスト2・3b)
- [ ] 並列の1つが異常終了したとき、つなぎ合わせずに止まる(テスト3a)
- [ ] 音声の長さ・映像の長さ・字幕の時刻の照合(`validate.py`・`prender.py`、テスト4)
- [ ] 縦・横のレイアウトが別ファイル
- [ ] 10秒最終試作の全300コマが改修前と同じ(テスト5。縦・横)
- [ ] 試験用の異常の起こし方(`RENDER_FAULT`・`PRENDER_FAULT`)が、指定しないときは働かない

### B. 台本・絵コンテ
- [ ] 台詞・話し手・時間・字幕の文が `10_短尺01_台本_チャンネル紹介.md` と同じ(`script30.json` の `lines` と `short01/src/timeline.json` を比べる)
- [ ] 音声が短尺01の確定版のまま(`validate.py` の結果に sha256。`short01/audio/mix.wav`・`voice_only.wav`)
- [ ] 使っている人物の絵が、承認済みの原画だけ(新しい顔・体を描いていない)
- [ ] ロゴが顔にかからない(縦・横の締め)
- [ ] 縦の字幕・文字がShortsのセーフゾーンの目安にかからない(`セーフゾーン確認_30秒_縦.png`、テスト結果の「セーフゾーン(縦)」)
- [ ] 足りない原画の洗い出しに漏れが無い(`68_…md`)

### C. 事業ルール
- [ ] 30秒動画全体の本番書き出し・公開・チャンネル情報の変更・有料契約・アフィリエイト申請をしていない(`試写/` に30秒の新しい動画が無い)
- [ ] 追加支出0円
- [ ] 他の事業(イクマ・archive など)、アイコン・バナー、過去の原画・動画・記録を変更していない(`git diff --stat de85267` で `youtube-ai/` 以外・既存の動画に変更が無い)

## 3. 再現手順

前提:Python 3、opencv-python-headless、numpy、Pillow、ffmpeg 6.1、Noto Sans CJK フォント、git。GPUは不要。

```bash
cd youtube-ai/tenshoku/anime_v3/src
python3 segment.py
python3 validate.py script30.json
python3 test30.py
python3 storyboard30.py
```

- `segment.py`:原画から部品を作る(部品は保存済みなので、作り直しても差分が出ないことの確認にもなる)。
- `test30.py`:テスト1〜6。約7分。`../audit/30秒対応_テスト結果.json` を上書きする。改修前のプログラムは `git show de85267:…` で一時フォルダ(`anime_v3/_old_src_test`、終わると消える)に取り出す。
- `storyboard30.py`:絵コンテの画像を作り直す(`../design/` を上書き)。

## 4. 代表の判断が必要なこと

1. 絵コンテ(代用の場面を含む)で30秒の本番書き出しに進んでよいか、足りない原画を待つか。
2. 若手の髪型をどちらに合わせて描き直すか。
3. 横の締めの左の赤い帯のデザイン。
