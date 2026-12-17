# SNS投稿・KPI管理台帳仕様書
**SNS-PUBLISHING-KPI-LEDGER / v1.0｜2026-12-16 JST｜実装仕様案**

事業別正本を維持し共通定義で横断集計。既存台帳へのマッピングを優先し重複台帳を作らない。これは実装仕様であり、稼働中のDB/スプレッドシートを新設・変更したものではない。ID・項目名・状態名は初期案。既存ID、版、公開履歴、実績を保全する。

## 1. データモデルと主キー
| テーブル（論理名） | 主キー | 説明 |
|---|---|---|
| instructions | doc_id,version | 正本、適用状態、承認、変更履歴 |
| approvals | approval_id | 操作範囲、条件、証跡、有効期限 |
| plans | business_id,plan_period,media,format | 投稿目標・予定枠・承認版 |
| works | business_id,work_id | オリジナル作品（企画ID・シリーズ） |
| artifacts | business_id,work_id,variant_id,version | 固定派生版、ハッシュ、素材、設定 |
| reviews | review_id | 工程/対象版、点数、ゲート、根拠 |
| posts | logical_post_id | 媒体・アカウント・目的ごとの論理投稿 |
| attempts | attempt_id | 予約/投稿の個別試行 |
| verification | check_id | PRE/POSTの各項目結果 |
| metric_snapshots | snapshot_id | 投稿/媒体/事業別の計測 |
| revenue_events | revenue_event_id | 成約/報酬/入金の根拠付き事象 |
| expenses | expense_id | 費用・配賦・承認 |
| feedback | feedback_id | 匿名化された視聴者の意見 |
| experiments | experiment_id | A/B検証・判断・改善 |
| incidents | incident_id | 障害、停止、復旧 |
| task_events | event_id | 受領・状態履歴・担当・ロック |
| reports | report_id | 日次週次月次の確定時点と元データ |
必須共通項目: business_id（IKUMA/KT/CT）、created_at、updated_at（JST/ISO8601 offset付きまたはUTC＋JST表示）、actor_id/role、revision（比較更新用整数）、source_ref、evidence_refs、status。既存台帳で同等データがあれば流用。enum未確認を勝手に空文字や0にしない。

## 2. 項目定義
下記の「必須」は状態到達に必要。未到達時はnull＋理由を許容、証跡なしで状態を進めない。
| テーブル | 必須キー以外の主要項目 |
|---|---|
| instructions | title, file_uri, commit_or_hash, status(DRAFT/APPROVED/ACTIVE/RETIRED), supersedes, reason, diff_ref, approver, approved_at, effective_at |
| approvals | approval_type, allowed_operations, media, account_id, target_scope, conditions, authority, source_ref, granted_at, expires_at/expiry_condition, active_status, checked_at, budget_limit/additional_charge_rule |
| plans | start/end JST, purpose, original_goal_by_format, publication_goal_by_media, slot_id/time, plan_version, approval_id, stock_target_days(原則7), goal_status/unknown_reason |
| works | plan_id, concept_id, purpose, main_kpi, title, original_type(VIDEO/IMAGE...), series_id/episode, owner, stage, dependencies, original_completed_at, trial_flag |
| artifacts | work_id, variant_media, parent_version, version, artifact_type, main_file_ref, sha256, size_bytes, cover_ref/hash_or_frame, text_ref/hash, settings_ref/hash, manifest_ref/hash, claim_refs, asset_rights_refs, approved_cta/target_ref, change_diff, revision_reason, frozen_at |
| reviews | work/variant/version/manifest_hash, gate_id, independent_role/actor, scope, method, checked_at, score(nullable), applicable_max, mandatory_statuses, result(PASS/FAIL/HOLD/N/A), notes, defect_ids, evidence_refs, re_review_of |
| posts | work/variant/version, manifest_hash, media, account_id, destination_id(ボード等), publish_intent_id, logical_key, plan_slot, planned_at, time_zone, visibility, G5_status/review_id, G6_status/review_id, auth_status/approval_id, publication_state, postcheck_state, status, owner, lock_id, remote_schedule_id, remote_post_id, actual_url, published_at, source_confirmation_at, verified_at, current_incident_id |
| attempts | logical_post_id, operation, manifest_hash, idempotency_key/provider_support, attempt_no, started_at/finished_at, actor, expected_destination, result(SUCCESS/FAIL_CONFIRMED/UNKNOWN), official_response_ref, remote_id, error_code/reason, retry_policy_ref, next_retry_at |
| verification | logical_post_id, attempt_id, checklist_version, phase(PRE/POST), item_id, result(PASS/FAIL/HOLD/N/A), scope, actual_method, evidence_ref, checked_at, actor_id, reason, next_action |
| metric_snapshots | level(POST/MEDIA/BUSINESS), post_id(nullable for other levels), media/account, metric_key, definition_version, value, unit, denominator/value or numerator, window_start/end, due_at, obtained_at, elapsed_seconds, data_status, no_data_reason, source_ref, estimated_method(if any), attribution_ref |
| revenue_events | source_event_id, source, business_id, type(CONVERSION/PENDING/CONFIRMED/PAID/REJECTED/REFUND), amount, currency, event_at, period, product_or_offer_id, status, related_event_id, post_id(nullable), attribution_status(VERIFIED/UNKNOWN/NOT_APPLICABLE), evidence |
| expenses | category, amount, currency, incurred_at, business/project, allocation_basis, approval_id, evidence_ref, data_status |
| feedback | target_post_id, category, urgency, anonymized_summary, action(返信/保留/担当引継ぎ等), authority_ref, status, linked_idea_id, evidence_minimum |
| experiments | hypothesis, comparison_posts, main_variable, invariant_conditions, main_metric/definition, baseline, target, required_sample/period, decision_rule, guardrails, outcome, confounders, decision, next_action, approval_if_needed |
| incidents | severity, suspected_or_confirmed, scope, detected_at, affected_ids, known/unknown, stop_status, evidence_refs, owner, escalation_at, action_auth_ref, root_cause, mitigation, recheck_refs, restart_authority, restarted_at, closure_at |
| task_events | task_id, work/post_id, event_type, prev_state, new_state, actor, expected_revision, checked_at, lock_owner/token/lease_until, dependency_refs, next_owner/next_action, due_at, ack_at, result_ref |
| reports | scope/period/cutoff, goal_refs, snapshot_refs, previous_period, revenue_refs/expense_refs, missing_fields, issues, decisions, approval_requests, report_status |

著作権/個人情報の原本を共用の公開リポジトリに置かず、アクセス制御された場所の参照・必要最小限の証拠を保管。認証情報を保存しない。

## 3. 二重投稿防止
- logical_key = business_id + media + account_id + destination_id + work_id + publish_intent_id（区切りは実装で衝突防止）。**版番号だけを変えて別の公開枠にしない。** 同一作品を同じアカウント/公開先で別目的再利用する際は別のintent_idと承認証跡を要求。予定時刻変更でintentを新規発行しない。
- unique(media,account_id,remote_post_id)、予約IDも媒体/アカウント単位で照合。hashは重複候補検出（別媒体を誤って禁止しない）。作品ID・意図・同じアカウントのハッシュ/内容・過去の予約/公開履歴を照合。
- 排他処理：原子的な条件付き更新で最新revision・ロック所有者を確認。同じlogical_keyに同時実行1件。Git運用なら現行正規ブランチへの競合チェックと単一実行者の確定を要し、単なるファイル名のロックだけで安全と主張しない。ロック解放前に実際の結果保存。期限切れロックは動作中・投稿状態照合後に承認済み引継ぎ。
- 試行開始前にattemptを永続化し、操作結果が返らなければUNKNOWN。公式管理画面/APIの実際の状態確認を行い、公開/予約成功なら記録し再送禁止、不成功が確定し再試行可能な場合のみ既存上限・権限・規約で再試行。失敗が確定しないなら保留。
- 依頼の重複：事業/案件/版/工程/媒体のタスクIDで受領・完了照合。同版の独立合格を再発注しない（新たな必要確認/権利期限などの理由は別事象）。修正後の版を旧版に統合しない。

## 4. 状態遷移
状態の正規名称（既存台帳へ変換可）。品質・権限・公開状態・検証を独立に保持。
| 状態 | 条件・次にできること |
|---|---|
| PLANNED / PRODUCING | 企画済み/制作中、試作は別フラグ |
| REVIEWING | 固定版の独立審査依頼、受領済み |
| REVISION_REQUIRED | 確認された不合格。指摘差戻し→新版を再審査 |
| HOLD_REVIEW | 必須証拠不足・審査未確認。別経路の確認のみ |
| QUALITY_PASSED | G5 PASS、まだ公開許可ではない |
| AWAITING_OWNER / HOLD_AUTH | 代表の最終承認/現行投稿許可が未確認。投稿/予約不可 |
| READY | G5/G6 PASS、承認証跡、PRE全必須確認、他の停止なし |
| EXECUTING | 有効なロックと試行記録。実行者は権限担当 |
| SCHEDULED | 正式予約ID・予定・設定確認。公開数に未加算 |
| UNKNOWN_RESULT | 実行結果不明、照合まで再試行/二重実行禁止 |
| FAILED_CONFIRMED | 不成功確定、原因/再試行ポリシーを確認 |
| PUBLIC_VERIFYING | 実公開を確認、G7未完/未確認。公開数には含む、完了数には含めない |
| VERIFIED | G7 PASS・必要証跡保存。投稿業務完了 |
| PUBLIC_INCIDENT | 公開済み問題判明。緊急手順へ |
| PAUSED / CANCELED | 停止・取り消し理由、旧版/履歴保全 |
典型: PLANNED→PRODUCING→REVIEWING→QUALITY_PASSED→READY→EXECUTING→SCHEDULED又はPUBLIC_VERIFYING→VERIFIED。各ゲート実証のみ進行。権限/版が変化したらREADYや予約の再検査・停止を記録。SCHEDULEDからPUBLIC_VERIFYINGへは実公開確認後のみ。

## 5. 計測のデータ型・品質
data_status = OBSERVED（実測）、ESTIMATED（推定、実績に算入不可）、NOT_COLLECTED（未取得）、UNAVAILABLE（取得不可）、PENDING（集計待ち）、NOT_APPLICABLE（対象外）、INSUFFICIENT_SAMPLE（判定保留）。未取得系value=nullを原則。実測ゼロのみ0を許す。OBSERVEDはsource_ref/obtained_at/definition_version必須。取得時点の累積と期間差分を混同しない。
- 毎日および公開後24h/72h/7d/30d（KT/CT等の既存1hを維持）。due_atはpublished_atから計算、遅延は実elapsed_secondsを保存。時点の値を後から発明しない。新しいsnapshot追記、旧値を上書きしない。修正データは旧値との関係・理由を記録。
- 同じ媒体・定義・期間/尺帯/目的・時点の比較。媒体別のリーチ/再生定義が異なる場合は個別に表示。合算再生は媒体の延べ値・定義差の注記が必要、ユニーク人数の合算を禁止。フォロワー増分は期間始終差又は公式純増を区別。

## 6. 集計仕様
集計範囲・時点・対象IDを明示し不明データは「取得済み範囲」と表示。投稿目標の期間は計画のJST日付に従う。
- 制作数＝完成日時対象期間内、trial_flag=false、オリジナルwork_id distinct（種別ごと）。独立合格数＝現行の対象版G5 PASSのdistinct work_id（派生合格数は別）。試作、改訂版、媒体派生を制作本数に加えない。
- 予約数＝有効予約IDの件数（公開済み/取り消しは除外）。公開数＝意図した公開状態を実際に確認した投稿ID distinct（当日の実公開日時基準）。G7保留の投稿も公開確認済み数に含めるが検証完了件数とは別。検証済み＝G7 PASSかつ証跡保存。事後削除等は公開履歴と現在の状態を別集計。
- 目標未達＝max(確認済み目標−対象の実公開数,0)。目標未取得ならnull。公開数の欠測がある場合の値は「確認済み範囲での暫定差」と明記。目標超過、媒体別不足、持越、回復枠を区別。
- 7日ストック：今後7日の媒体別計画枠と、割当可能なREADY/予約済みの一意な論理投稿枠を照合。空き枠×同一素材の二重計上禁止。単なる完成/審査待ち/代表未承認は別列。画像/動画と媒体枠を分離。計画枠不足の補完で無断投稿しない。
- 保存率＝保存数/同期間・同定義の採用分母（例再生）×100。CTR＝該当クリック/定義された表示等×100。成約率＝成約/対象流入×100。完視聴率/視聴維持は媒体定義を優先。分母0/不明/期間不一致ではnull。率の単純平均や異なる分母の比較禁止。集計率は合計分子/合計分母（比較可能時）。
- 収益：発生、確定、入金、却下/返金を別々に集計し、同じ取引の状態移行を重複加算しない。発生/確定の集計日は各イベント日や台帳の会計定義を明示。アフィリエイト利益の管理値＝同期間確定報酬−対応する費用（根拠のある調整含む）、イクマは承認済み売上認識基準−対応費用。入金ベース損益は別列。費用未取得なら確定利益を表示しない。法定会計・税務の利益とは安易に同一視しない。
- 月達成率＝対象月の承認済み主目標の実績/目標（>0）×100。ROIは承認済み定義、例（帰属確認済みの成果額−費用）/費用×100、費用0/不明・成果帰属不明ならN/A/未取得。課金0円は承認条件であり実績0を証明しない。
- KPIの帰属は明示的に確認できた投稿/媒体/記事/案件だけ紐付け。相関のみから成約の原因を断定しない。

## 7. 報告テンプレート
日次/週次/月次で同一のcutoffを示し、下記を必要な粒度で返す。
- 対象事業・期間・集計日時JST・参照台帳版・取得範囲：
- 結論（目標差・収益・重大保留）：
- 本数：制作目標/完成（種別）/試作/独立合格/予約/公開確認/G7完了/不足・回復計画。媒体別と合計：
- KPI：指標/実績/目標/前期比/定義・取得状態：
- 収益：発生/確定/入金/売上/費用/利益/目標達成率（別列）：
- 異常・未確認（理由・担当・期限）、次の業務と改善：
- 代表承認事項（費用・リスク・選択肢・推奨・期限）、未承認保留：
- 次の定例・引継ぎ：

## 8. 実装確認用ケース（模擬、実績ではない）
| ケース | 入力 | 期待結果 |
|---|---|---|
| A | 作品W1を3媒体に実公開済、G7は2件PASS | 制作1、公開3、検証2 |
| B | G5 PASS、G6 HOLD、承認なし | READY不可、投稿不可 |
| C | 予約ID有、公開URL未確認 | 予約1、公開0（当該1件の状態として）、検証0 |
| D | 同一logical_keyで版だけ更新/送達不明 | ロック・照合、再送不可 |
| E | 実測再生0、保存未取得 | 再生0、保存null、保存率null |
| F | 発生1000、同取引確定1000、後日入金1000 | 各指標1000を別々に表示、合計売上3000にしない |
| G | 目標5万円、確定2万円（模擬） | 達成40% |
| H | 公開済みだが配信音声未聴取 | PUBLIC_VERIFYING、G7 HOLD |
| I | 重大事案、代表停止指示 | 影響範囲停止、再開は承認待ち |
| J | 代表承認済み文面を変更後に旧版合格を参照 | PRE-05/06 HOLD又はFAIL、新版の必要再審査 |
現行環境で模擬テスト後、証跡を保全。表に期待値が書かれているだけではテスト実行済みではない。
