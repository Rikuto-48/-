#!/usr/bin/env bash
# リポジトリのフォルダで1回だけ実行：GitHub CLI(gh)でラベルを作る
set -e
gh label create "担当:ピギー"   --color "F9A8D4" --description "ピギー（Claude Code）の番" --force
gh label create "担当:Codex"    --color "93C5FD" --description "Codexの番" --force
gh label create "要承認:代表"   --color "DC2626" --description "代表の判断待ち。リレーはここで止まる" --force
gh label create "完了"          --color "86EFAC" --description "終わり" --force
gh label create "日報"          --color "FDE68A" --description "MUSEが夕方に出す数字" --force
gh label create "代表への日報"  --color "C4B5FD" --description "ピギーが夜に出すまとめ" --force
echo "ラベル作成完了"
