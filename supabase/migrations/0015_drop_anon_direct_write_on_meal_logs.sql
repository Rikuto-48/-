-- meal_logsへの、匿名(anon)からの直接の書き込み許可を消す。
-- 公開ページの保存・返信は SECURITY DEFINER 関数(upsert_meal_log / set_client_reply)だけを使うため、
-- 0008で付けた直接のINSERT/UPDATEの許可は不要。残すと、関数を通さずに記録を書き換えられるおそれがある。
-- 何度実行しても同じ結果になる。記録のデータは変わらない。
drop policy if exists "Allow anonymous insert on meal_logs" on public.meal_logs;
drop policy if exists "Allow anonymous update on meal_logs" on public.meal_logs;
