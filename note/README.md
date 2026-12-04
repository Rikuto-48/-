# イクマ note事業

イクマのnote記事(企画・下書き・実績データ)をまとめるフォルダ。CLAUDE.mdの「note運用のルール」が上位ルール。

ツールやCLIは使わない。note担当は、他の担当(ネタ担当・台本構成担当など)と同じく、CLAUDE.md + GitHub Issueベースで記事を書く。品質チェック(数字・実話・禁止語がCLAUDE.mdとずれていないか)はCodexのダブルチェックで行う。

## ディレクトリ構成

```
note/
  drafts/   下書き(1記事1フォルダ。article.md・review.json・cover.png・sources.jsonなど)
  data/     企画・市場調査データ(ideas.json・research.json・past-titles.json・examples/)
  reports/  これまでの実装・検証記録(phase1.md・phase1-followup.md)
```

- `drafts/`配下の`review.json`に、各下書きの現在の状態(価格・品質チェック結果など)が入っている
- `data/past-titles.json`は、過去に公開した23記事のタイトル一覧(新しい記事が重複しないかの確認用)
- `data/ideas.json`は企画バックログ(未着手のネタも含む)

## 経緯

もとは`Rikuto-48/ikuma-note-business`(Codexが開発・運営する別リポジトリ)のPhase 1検証として作られた。2026-12、note事業の担当がCodexからピギーのチームに移ったことに伴い、このフォルダに統合した。ツール部分(TypeScript製CLI・SQLite)は移さず、他の担当と同じ運用方法に揃えている。旧リポジトリはアーカイブ済み(削除はしていない)。
