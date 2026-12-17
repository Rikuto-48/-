# ちょい待ち転職｜正規指示書管理索引（2026-12-17）
案件 ID: CT-INTEGRATION-20261217。代表の添付ZIP統合指示の範囲で登録。対象はCTだけ。管理先は既存制作ブランチの youtube-ai/tenshoku/指示書/。main・他事業は変更しない。

## 作業開始・再開・委任・審査・定期起動
1. 最新の [共通参照資料](../ちょい待ち.md)、この索引、[適用差分](適用差分.md)、[管理台帳](管理台帳.json)、担当の原本全文、既存承認・台帳・固定成果物を取得する。案件ID、パス、版、SHA-256、読了JST、担当、承認を記録する。原本が読めなければ当該工程のみHOLD。
2. 法令・規約・安全・権利 → 最新の有効な代表決定 → 組織共通規範 → CT固有の有効な専門基準 → 個別タスク。具体的で厳格な既存ゲートを維持し、REVIEW/導入案を承認済みとしない。意図しない旧方針復活を禁止。
3. [担当別の引継ぎ・実地受入](担当別引継ぎ.md)で責任者、実接続、受領・着手・成果・判定を点検する。登録・送信と稼働は別。旧体制・成果物を保全し、新体制へ切替前に総合実地合格を得る。
4. 作業後、固定成果物と指示書の適用結果・未確認事項を照合して次工程を起動。代表を通常の伝言係にしない。接続障害は対象限定停止・原因記録・既承認経路で復旧。

## 原本（同一文書のMD/JSON/PDFは重複適用しない）
すべて [原本/2026-12-17](原本/2026-12-17/) 内。台帳に32ファイルの元ファイル名、版、バイト数、SHA-256、Git blob、適用範囲を記録。ダウンロード名の末尾 (1) のみ正規化し、本文とバイトは変更しない。

| 分野 | 原本（拡張子省略なし） | 適用 |
|---|---|---|
| 経営 | COMMON_BUSINESS_STRATEGY_v1.0.md / .json / .pdf、CT_BUSINESS_BRAND_STRATEGY_v1.0.md / .json / .pdf | REVIEW。承認済み決定との一致部分のみ現行運営へ。文書全体の正式発効は別 |
| 組織 | AI_ORGANIZATION_OPERATIONS_v1.0.md、AI_ORGANIZATION_ROLE_HANDOFF_v1.0.md、AI_ORGANIZATION_LEDGER_SPEC_v1.0.md、AI_ORGANIZATION_RECORD_TEMPLATES_v1.0.md、AI_ORGANIZATION_ROLLOUT_REVIEW_v1.0.md、README_AI_ORGANIZATION_v1.0.md | 方針確定・導入確認。実装/資格/権限は別 |
| 企画・台本 | CT_SNS_PLANNING_v1.0.md、CT_SCRIPT_AUTHORING_v1.0.md | 現行ブランド・根拠・専用基準と照合。初期実装案は試験 |
| 画像・動画 | CT_IMAGE_PRODUCTION_v1.0.md、CT_VIDEO_INDEPENDENT_REVIEW_v1.0.md | 原画・C/B・編集正本を優先、G0〜G7・必須ゲート・全編実視聴/実聴 |
| SNS | CT_SNS_PUBLISHING_v1.0.md、SNS_PUBLISHING_COMMON_v1.0.md、SNS_PRE_PUBLISH_CHECKLIST_v1.0.md、SNS_POST_PUBLISH_CHECKLIST_v1.0.md、SNS_PUBLISHING_KPI_LEDGER_SPEC_v1.0.md、SNS_INCIDENT_RESPONSE_v1.0.md | 既承認の3媒体のみ、G6/G7・重複・事故・実測 |
| 記事 | CT_ARTICLE_AUTHORING_v1.0.md、ARTICLE_COMMON_OPERATIONS_v1.0.md、ARTICLE_AI_EXECUTION_PROMPTS_v1.0.md、ARTICLE_RECORD_TEMPLATES_v1.0.md、ARTICLE_REVIEW_CHECKLIST_v1.0.md、README_ARTICLE_AUTHORING_v1.0.md | 準備・調査の規範。媒体・記事公開は未決定 |
| 収益 | CT_MONETIZATION_STRATEGY_v1.0.md、MONETIZATION_COMMON_STRATEGY_v1.0.md、MONETIZATION_AI_OPERATIONS_v1.0.md | 最新100万円目標、契約/案件/広告承認の維持 |
| 分析 | README_DATA_ANALYSIS_v1.0.md | 索引のみ受領。実務原本不足。現行のKPI集計を継続 |

## 導入証跡
[ローカル模擬テスト](導入検証/README.md) は本番と隔離。実AI、Mac、各SNS、ASP、実地監査の稼働はこの試験とは別。規程の登録承認は、その他の操作許可や新組織の切替承認ではない。
