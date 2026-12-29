# イクマ管理ツール

フィットネスコーチング事業「イクマ」の運営を支援する管理ツール。

- フェーズ①「診断結果ページ」（公開）: 5問診断 → 4タイプ判定 → 結果表示 → LINE登録導線・結果シェア機能
- フェーズ②「見込み客管理」（陸斗さん専用・要ログイン）: 診断タイプ・LINE登録日・進捗ステータス・7日間チャレンジの進捗を一覧管理
- フェーズ③「コンテンツカレンダー」（陸斗さん専用・要ログイン）: 100本リール企画・コンテンツピラー分類・投稿予定日・投稿ステータス・投稿後の実績数値を管理
- フェーズ④「実績ダッシュボード」（陸斗さん専用・要ログイン）: コンテンツピラーごとの平均リーチ・保存率・DM転換率を集計し、効果の高い企画の型を可視化
- フェーズ⑤「今日のLINE配信リスト」（陸斗さん専用・要ログイン）: 見込み客の7日間チャレンジ進捗をもとに、今日送るべきLINEメッセージの文面を自動生成（送信自体は手動。LINE Messaging APIとの自動配信連携は未実装）
- フェーズ⑥「Instagramデータ管理」（陸斗さん専用・要ログイン）: Instagram Graph APIと連携し、フォロワー数・リーチなどのアカウント実績と投稿ごとの実績を自動取得。取得した投稿実績はコンテンツカレンダーに反映可能
- フェーズ⑦「X投稿予約」（陸斗さん専用・要ログイン）: X(旧Twitter)の投稿文と日時を登録すると、X API v2で予約日時に自動投稿。下書き保存・即時投稿・失敗時のエラー表示に対応
- フェーズ⑧「食事管理記録」: アカウント登録不要の公開ページ(`/meal`)で、誰でも食事内容・体重・一言メモを記録できる。陸斗さんは管理画面(`/admin/meals`)から全員の記録を名前ごとに閲覧し、体重の推移をグラフで確認できる
- フェーズ⑨「食事記録の集計(Googleスプレッドシート)」: Googleスプレッドシートに紐づくApps Scriptが毎日(または手動で)Supabaseの集計関数を呼び出し、全員分の「記録状況(継続率)」「体重推移」「カロリー・PFC平均」をシートに書き込む。陸斗さんは管理画面を開かなくても、スプレッドシートだけで全体の状況を確認できる

いずれも実装済み。スマホ表示前提のレスポンシブUI。

## 技術構成

- フロントエンド: React + TypeScript + Vite
- ルーティング: react-router-dom
- バックエンド/DB/認証: Supabase（診断結果の保存・管理画面ログイン）

## セットアップ

```bash
npm install
cp .env.example .env
# .env に Supabase の URL / anon key、LINE登録リンクを設定する
npm run dev
```

### 環境変数

| 変数名 | 説明 |
| --- | --- |
| `VITE_SUPABASE_URL` | SupabaseプロジェクトのURL |
| `VITE_SUPABASE_ANON_KEY` | Supabaseのanon(公開)キー |
| `VITE_LINE_URL` | 診断結果ページのLINE登録導線リンク先 |

環境変数が未設定の場合でも診断ページ自体は動作するが、診断結果はSupabaseに保存されない。
管理画面（`/admin/*`）はSupabaseが未設定だとログインできない。

### Supabaseのテーブル作成

`supabase/migrations/` 配下のSQLを、Supabaseの SQL Editor で番号順に実行する。

| ファイル | 内容 |
| --- | --- |
| `0001_create_diagnosis_results.sql` | 診断結果テーブル（診断ページから匿名で書き込み可） |
| `0002_create_leads.sql` | 見込み客テーブル（認証ユーザーのみ読み書き可） |
| `0003_create_content_calendar.sql` | コンテンツカレンダーテーブル（認証ユーザーのみ読み書き可） |
| `0004_add_content_metrics.sql` | コンテンツカレンダーに `content_pillar`（企画の型）と投稿後の実績数値（`impressions` / `saves` / `profile_visits` / `dm_count`）を追加 |
| `0005_add_instagram_metrics.sql` | Instagram同期用テーブル `instagram_account_metrics`（アカウント日次実績）・`instagram_media_insights`（投稿ごとの実績）を追加 |
| `0006_add_diagnosis_source.sql` | 診断結果に流入元 `source` を追加（診断ページURLの `?src=x` 等を保存。X経由の診断数を計測） |
| `0007_create_x_posts.sql` | X予約投稿テーブル `x_posts` を追加（本文・予約日時・投稿ステータスを管理） |
| `0008_create_meal_logs.sql` | 食事管理ログテーブル `meal_logs` を追加（`name`+`log_date`がユニーク。anonはinsert/update可、authenticatedはselect可） |
| `0009_meal_log_upsert_function.sql` | `meal_logs`への書き込みをSECURITY DEFINER関数`upsert_meal_log`経由にする。anonにSELECTを与えずに「名前+日付が同じなら上書き」を実現する(ON CONFLICT DO UPDATEは競合先の既存行をSELECTできる必要があり、素のupsertだとRLSに弾かれるため) |
| `0010_meal_photos_and_weight_history.sql` | `meal_logs`に`photo_url`列を追加し、写真保存用のStorageバケット`meal-photos`(公開・anonはアップロードのみ可)を作成。`upsert_meal_log`を`photo_url`対応版に更新し、本人が自分の体重推移だけを取得できる関数`get_weight_history`を追加 |
| `0011_meal_photos_per_meal.sql` | 写真を「1日1枚」から「食事ごとに1枚」に変更。`photo_url`を`breakfast_photo_url`/`lunch_photo_url`/`dinner_photo_url`/`snack_photo_url`の4列に置き換え、`upsert_meal_log`も4枚のURLを受け取れるよう更新 |
| `0012_meal_log_coach_comments.sql` | `meal_logs`に`coach_comment`(陸斗さんのコメント)・`client_reply`(本人の返信)を追加。authenticatedにUPDATE権限を付与し、本人が自分の全記録を取得する`get_my_meal_logs`・返信を保存する`set_client_reply`関数を追加 |
| `0013_meal_nutrition_estimate.sql` | `meal_logs`に`estimated_calories`/`estimated_protein`/`estimated_fat`/`estimated_carbs`(AI推定のカロリー・PFC)を追加。`upsert_meal_log`・`get_my_meal_logs`を推定値の保存・取得に対応させる |
| `0014_meal_stats_for_sheets_sync.sql` | Googleスプレッドシート同期用に、全員分を横断集計する`get_meal_log_continuity_stats`(記録状況・継続率)・`get_weight_history_all`(体重推移)・`get_nutrition_averages`(カロリー・PFC平均)を追加。全員分のデータを返すため、他の関数と異なり**あえて`anon`/`authenticated`にはgrantしない**(service_roleキーでのみ呼び出し可能) |

### 管理画面ユーザーの作成

Supabaseダッシュボード > Authentication から、陸斗さん用のユーザー（メール+パスワード）を作成する。
アプリ側にサインアップ画面は無く、発行したアカウントで `/admin/login` からログインする運用。

## ディレクトリ構成

```
src/
  data/         診断の設問・タイプ定義、ステータス選択肢、コンテンツピラー、LINEメッセージテンプレート
  lib/          Supabaseクライアント・認証コンテキスト・保存処理・LINE配信キュー算出ロジック・食事記録の名前保存(localStorage)
  components/   共通UIコンポーネント(ProtectedRoute、体重推移グラフなど)
  pages/        診断ページ・結果ページ・食事記録ページ(/meal)
  pages/admin/  管理画面(ログイン・見込み客管理・コンテンツカレンダー・実績ダッシュボード・今日のLINE配信リスト・Instagramデータ管理・食事管理)
supabase/
  migrations/   Supabaseのテーブル定義
  functions/    Edge Function(Instagram Graph API同期、X自動投稿、食事内容からのカロリー・PFC推定)
apps-script/
  meal-stats-sync/  Googleスプレッドシート同期用Apps Scriptのソース(手動でエディタに貼り付けて使う。ビルド対象外)
```

## 食事管理記録について

`/meal` はログイン不要の公開ページ。初回入力した名前をブラウザのlocalStorageに保存し、
次回以降は自動入力される(ブラウザやデバイスを変えると再入力が必要)。
同じ名前・同じ日付で送信すると、その日のレコードが上書きされる(1人1日1レコード)。
日中に複数回記録する場合、未入力のまま送信した項目は空で上書きされる点に注意(写真は
例外で、新しい写真を付けずに再送信した場合は既存の写真を消さずに残す)。

写真はアップロード前にブラウザ側(Canvas API)で幅900px・JPEG品質70%程度に圧縮してから
Storageバケット`meal-photos`にアップロードする。バケットは公開設定で、anonはアップロード
のみ許可(読み取りはランダムなファイル名の公開URLを知っている場合のみ)。

保存が完了すると、その場で本人の体重推移グラフが表示される(体重の記録がある場合)。
これは`get_weight_history`関数経由で「名前」をキーに取得しており、ログイン無しで
本人だけが自分の推移を振り返れるようにする目的。これも含め、本アプリの公開ページは
「名前」を本人確認の代わりに使う設計になっている点に留意(第三者が同じ名前を使うと
データが混ざる・覗ける可能性がある)。

陸斗さんは `/admin/meals` から全員の記録を名前ごとに一覧でき、名前をクリックすると
その人の日別記録(写真のサムネイル付き)と体重推移のグラフを確認できる。

保存時には、その日の食事内容(自由記述テキスト)からおおよそのカロリー・PFC(タンパク質・
脂質・炭水化物)をAIが推定し、本人の保存完了画面・過去記録、`/admin/meals`の日別記録に
表示する(詳細は後述の「食事記録のカロリー・PFC推定について」を参照)。推定に失敗しても
記録そのものの保存は失敗しない(推定値だけ空になる)。

### 継続のハードルを下げる工夫

- フォームは初期状態で「名前・日付・体重」だけが表示され、食事内容の入力欄(朝食/昼食/夕食/間食、
  写真つき)は「食事の内容を記録する・任意」ボタンで開く折りたたみ式になっている。体重だけ・
  食事だけ、どちらか片方のみの記録でも心理的なハードルが低くなるようにする狙い。
- 保存完了画面では、連続記録日数(前日以前から記録日が途切れずに続いている日数)を
  `get_my_meal_logs`の結果から計算し、2日以上続いている場合は「🔥n日連続記録中」のバッジと
  応援メッセージを表示する。

### LINE公式アカウントからの導線について

LINEリッチメニューや固定メッセージから `https://ikuma-app.vercel.app/meal` へワンタップで
遷移できるようにすると、毎回リンクを探す手間が減る。これはLINE公式アカウント管理画面
(LINE Official Account Manager)側の設定のみで完結し、本リポジトリのコード変更は不要。

1. LINE Official Account Managerにログイン
2. 「リッチメニュー」または「あいさつメッセージ/固定メッセージ」の設定画面を開く
3. 遷移先URLに `https://ikuma-app.vercel.app/meal` を設定する

## 食事記録のカロリー・PFC推定について

`/meal` で記録を保存すると、クライアント側からSupabase Edge Function `estimate-meal-nutrition`
を呼び出し、その日入力した朝食・昼食・夕食・間食のテキストをGoogle Gemini APIに渡しておおよその
カロリー・タンパク質・脂質・炭水化物を推定する。推定結果は`meal_logs`の
`estimated_calories`/`estimated_protein`/`estimated_fat`/`estimated_carbs`に保存される。

このEdge Functionはログイン不要の`/meal`ページから匿名で呼び出す必要があるため、
`post-to-x`や`sync-instagram`とは異なりAuthorizationヘッダーによる認証チェックは行わない。
代わりに、管理画面で作って`meal_clients`に登録された専用リンクの人かを確かめる
（APIキー自体はEdge Function側のシークレットとしてのみ保持し、クライアントには一切渡さない）。

表示側には「あくまで目安であり、正確な値ではありません」という注記を必ず添えており、
精度を保証するものではない。推定に失敗した場合は該当項目が空のまま記録が保存される
（同じ日を再度保存すれば再推定される）。

利用にはリポジトリの外で以下の準備が必要（APIキーは本リポジトリにはコミットしない）。

1. [Google AI Studio](https://aistudio.google.com/) にログインし、「Get API key」からAPIキーを発行する
   （無料枠が使える。クレジットカード登録は不要）
2. Supabaseに以下のシークレットを設定する

   ```bash
   supabase secrets set GEMINI_API_KEY=xxxx
   ```

3. Edge Functionをデプロイする（匿名呼び出しを許可するため `--no-verify-jwt` が必須）

   ```bash
   supabase functions deploy estimate-meal-nutrition --no-verify-jwt
   ```

Gemini APIは無料枠内で利用できる（1分あたり・1日あたりのリクエスト数に上限はあるが、
この用途の利用規模では十分に収まる）。

## 食事管理データの集計表(Googleスプレッドシート)について

Googleスプレッドシートに紐づくApps Script(`apps-script/meal-stats-sync/Code.gs`)が、毎日の
時間主導型トリガー、またはシートのメニュー「イクマ集計」→「今すぐ更新」から、Supabaseの
集計関数を3つ呼び出し、結果をシート上の4つのタブに書き込む。

- `記録状況`: 名前ごとの総記録日数・最終記録日・直近7日/30日の記録日数と継続率
- `体重推移`: 名前・日付・体重の一覧(全員分。シート側でフィルタやピボットテーブルを使って人ごとに見る想定)
- `カロリーPFC平均`: 名前ごとのAI推定カロリー・タンパク質・脂質・炭水化物の平均値
- `同期ログ`: 実行日時・成功/エラー・詳細(トリガー実行分も含め毎回記録されるので、Apps Scriptの
  実行ログ画面を見なくてもシート上で同期状況が分かる)

Edge Functionを使わない構成のため、他の連携機能にある「`supabase secrets set`」のステップは無い。
代わりに、認証情報(Supabaseのservice_roleキー)はApps Scriptのメニューから設定する。

**セキュリティ上の注意**: service_roleキーはRLS(Row Level Security)を完全にバイパスする強い権限
を持つため、Apps Scriptの「プロパティ サービス」(`PropertiesService`、非公開のキー保管領域)にのみ
保持すること。シートのセルに書いたり、シートを複製・共有した先にコピーしたりしないこと。また、
このために追加した3つのSupabase関数(`get_meal_log_continuity_stats` / `get_weight_history_all` /
`get_nutrition_averages`)は、本アプリの他のSECURITY DEFINER関数と異なり**あえて`anon`/`authenticated`
にgrantしていない**(全員分のデータを返すため、公開されているanonキーだけで読めてしまうと困る)。
Postgresは新規関数の実行権限をデフォルトで`PUBLIC`(≒全ロール)に自動付与するため、migration内で
明示的に`revoke execute ... from public`している。service_roleキーでのみ呼び出せる。

利用にはリポジトリの外で以下の準備が必要（service_roleキーは本リポジトリにはコミットしない）。

1. Supabaseの SQL Editor で `supabase/migrations/0014_meal_stats_for_sheets_sync.sql` を実行する
2. 集計結果を表示したいGoogleスプレッドシートを開き(無ければ新規作成)、「拡張機能 > Apps Script」を開く
3. `apps-script/meal-stats-sync/Code.gs` の内容をまるごと貼り付け、先頭の `SUPABASE_PROJECT_URL` を
   自分のSupabaseプロジェクトURLに書き換えて保存する
4. スプレッドシートを開き直し、Googleの権限承認ダイアログが出たら許可する
5. メニュー「イクマ集計」→「APIキーを設定」で、Supabaseダッシュボードの
   Project Settings > API > `service_role` キーを貼り付ける
6. メニュー「イクマ集計」→「今すぐ更新」を実行し、4つのタブに実データが入ることを確認する
7. メニュー「イクマ集計」→「毎日自動更新を設定」を実行し、日次の自動更新を有効にする
   （Apps ScriptのTriggers画面から手動で時間主導型トリガーを設定・変更することも可能）

データはシートを更新した時点のスナップショットであり、常にリアルタイムで反映されるわけではない。
Apps Scriptの無料枠(1日あたりの実行時間・呼び出し回数の上限)は、この規模の利用では十分に収まる。

## 今日のLINE配信リストについて

見込み客の `line_registered_at`（LINE登録日）と `challenge_progress`（7日間チャレンジの進捗）から、
その日に送るべきメッセージ（初日ウェルカム・進捗リマインド・励まし・卒業お祝い・再エンゲージメント）の
文面を自動生成して一覧表示する。あくまで文面の下準備までで、LINE公式アカウントへの実際の送信は手動。
LINE Messaging APIとの連携（チャネルアクセストークン発行・Webhook・自動配信バッチ）は未実装。

## Instagramデータ管理について

`/admin/instagram` から「今すぐ同期」を実行すると、Supabase Edge Function `sync-instagram` が
Instagram Graph APIを呼び出し、アカウント実績（フォロワー数・リーチ・プロフィール閲覧・エンゲージ数）と
直近25件の投稿ごとの実績（リーチ・保存・いいね等）を取得して保存する。投稿の実績はコンテンツカレンダーの
該当リールを選んで「反映」すると、そのリールの `impressions` / `saves` に自動入力される。

利用にはリポジトリの外で以下の準備が必要（アクセストークンなどの認証情報は本リポジトリにはコミットしない）。

1. [Meta for Developers](https://developers.facebook.com/) でアプリを作成し、Instagram Graph APIを追加する
2. 対象のInstagramアカウントをビジネス/クリエイターアカウントに変換し、Facebookページと連携する
3. `instagram_basic` / `instagram_manage_insights` / `pages_read_engagement` 権限を持つ長期アクセストークンを発行し、
   InstagramビジネスアカウントIDを控える
4. Supabaseに以下のシークレットを設定する

   ```bash
   supabase secrets set INSTAGRAM_ACCESS_TOKEN=xxxx INSTAGRAM_BUSINESS_ACCOUNT_ID=xxxx
   ```

5. Edge Functionをデプロイする

   ```bash
   supabase functions deploy sync-instagram
   ```

アクセストークンは60日程度で失効するため、定期的な再発行・再設定が必要（自動更新は未実装）。

## X投稿予約について

`/admin/x-posts` で投稿文と日時を登録すると、Edge Function `post-to-x` がX API v2で自動投稿する。
日時を空にすると下書きとして保存され、「今すぐ投稿」ボタンで即時投稿もできる。

利用にはリポジトリの外で以下の準備が必要（APIキーなどの認証情報は本リポジトリにはコミットしない）。

1. [X Developer Portal](https://developer.x.com/) で無料プランに登録し、アプリを作成する
2. アプリの「User authentication settings」で App permissions を **Read and write** に設定する
3. 「Keys and tokens」から API Key / API Key Secret / Access Token / Access Token Secret を発行する
   （権限をRead and writeに変えた**後に**Access Tokenを再生成しないと書き込み権限が付かない点に注意）
4. Supabaseに以下のシークレットを設定する

   ```bash
   supabase secrets set X_API_KEY=xxxx X_API_SECRET=xxxx X_ACCESS_TOKEN=xxxx X_ACCESS_TOKEN_SECRET=xxxx
   ```

5. Edge Functionをデプロイする

   ```bash
   supabase functions deploy post-to-x
   ```

6. 予約日時での自動投稿を有効にするには、Supabaseの SQL Editor で `pg_cron` と `pg_net` 拡張を有効化し、
   5分おきにEdge Functionを呼び出すジョブを登録する（`<project-ref>` と `<service_role_key>` は自分の値に置き換える）

   ```sql
   select cron.schedule(
     'post-to-x-every-5min',
     '*/5 * * * *',
     $$
     select net.http_post(
       url := 'https://<project-ref>.supabase.co/functions/v1/post-to-x',
       headers := jsonb_build_object(
         'Authorization', 'Bearer <service_role_key>',
         'Content-Type', 'application/json'
       ),
       body := '{}'::jsonb
     );
     $$
   );
   ```

X APIの無料プランは投稿数に月間上限がある（時期により変動。1日1〜2投稿の運用なら十分収まる）。
cronを設定しなくても、管理画面の「今すぐ投稿」だけで使うこともできる。

## 開発コマンド

```bash
npm run dev      # 開発サーバー起動
npm run build    # 本番ビルド
npm run lint     # Lint実行
```
