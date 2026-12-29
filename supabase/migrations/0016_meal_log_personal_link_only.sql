-- 食事記録を「専用リンクの名前(名前-合言葉10文字)」の人だけ使えるようにする。
-- 背景: 本番では4つの関数の実行許可がanonから外され、保存も表示も止まっていた(2026-12-29に確認)。
-- 名前だけの記録は、他の人に見られるおそれがあるため、止めたままにする。
-- 合言葉の文字は src/lib/mealPersonalLink.ts の CODE_CHARS / CODE_LENGTH と必ずそろえる。
-- 記録のデータは変わらない。何度実行しても同じ結果になる。
begin;

-- 1) 匿名からテーブルへの直接の読み書きを止める(0015と同じ内容を含む)
drop policy if exists "Allow anonymous insert on meal_logs" on public.meal_logs;
drop policy if exists "Allow anonymous update on meal_logs" on public.meal_logs;
revoke all on public.meal_logs from anon;

-- 2) 専用リンクの名前かどうか
create or replace function public.is_personal_meal_name(p_name text)
returns boolean
language sql
immutable
set search_path = public
as $$
  select coalesce(p_name ~ '^.+-[abcdefghijkmnpqrstuvwxyz23456789]{10}$', false);
$$;

-- 3) 保存・表示・返信を、専用リンクの名前だけに絞る
create or replace function public.upsert_meal_log(
  p_name text,
  p_log_date date,
  p_breakfast text,
  p_lunch text,
  p_dinner text,
  p_snack text,
  p_weight numeric,
  p_memo text,
  p_breakfast_photo_url text default null,
  p_lunch_photo_url text default null,
  p_dinner_photo_url text default null,
  p_snack_photo_url text default null,
  p_estimated_calories numeric default null,
  p_estimated_protein numeric default null,
  p_estimated_fat numeric default null,
  p_estimated_carbs numeric default null
)
returns void
language plpgsql
security definer
set search_path = public
as $$
begin
  if not public.is_personal_meal_name(p_name) then
    raise exception '専用リンクから開いてください';
  end if;

  insert into public.meal_logs (
    name, log_date, breakfast, lunch, dinner, snack, weight, memo,
    breakfast_photo_url, lunch_photo_url, dinner_photo_url, snack_photo_url,
    estimated_calories, estimated_protein, estimated_fat, estimated_carbs
  )
  values (
    p_name, p_log_date, p_breakfast, p_lunch, p_dinner, p_snack, p_weight, p_memo,
    p_breakfast_photo_url, p_lunch_photo_url, p_dinner_photo_url, p_snack_photo_url,
    p_estimated_calories, p_estimated_protein, p_estimated_fat, p_estimated_carbs
  )
  on conflict (name, log_date)
  do update set
    breakfast = excluded.breakfast,
    lunch = excluded.lunch,
    dinner = excluded.dinner,
    snack = excluded.snack,
    weight = excluded.weight,
    memo = excluded.memo,
    breakfast_photo_url = coalesce(excluded.breakfast_photo_url, public.meal_logs.breakfast_photo_url),
    lunch_photo_url = coalesce(excluded.lunch_photo_url, public.meal_logs.lunch_photo_url),
    dinner_photo_url = coalesce(excluded.dinner_photo_url, public.meal_logs.dinner_photo_url),
    snack_photo_url = coalesce(excluded.snack_photo_url, public.meal_logs.snack_photo_url),
    -- 推定に失敗した場合は上書きせず、過去の推定値を残す
    estimated_calories = coalesce(excluded.estimated_calories, public.meal_logs.estimated_calories),
    estimated_protein = coalesce(excluded.estimated_protein, public.meal_logs.estimated_protein),
    estimated_fat = coalesce(excluded.estimated_fat, public.meal_logs.estimated_fat),
    estimated_carbs = coalesce(excluded.estimated_carbs, public.meal_logs.estimated_carbs);
end;
$$;

create or replace function public.get_my_meal_logs(p_name text)
returns table(
  log_date date,
  breakfast text,
  lunch text,
  dinner text,
  snack text,
  weight numeric,
  memo text,
  breakfast_photo_url text,
  lunch_photo_url text,
  dinner_photo_url text,
  snack_photo_url text,
  coach_comment text,
  client_reply text,
  estimated_calories numeric,
  estimated_protein numeric,
  estimated_fat numeric,
  estimated_carbs numeric
)
language sql
security definer
set search_path = public
as $$
  select log_date, breakfast, lunch, dinner, snack, weight, memo,
         breakfast_photo_url, lunch_photo_url, dinner_photo_url, snack_photo_url,
         coach_comment, client_reply,
         estimated_calories, estimated_protein, estimated_fat, estimated_carbs
  from public.meal_logs
  where name = p_name and public.is_personal_meal_name(p_name)
  order by log_date desc;
$$;

create or replace function public.get_weight_history(p_name text)
returns table(log_date date, weight numeric)
language sql
security definer
set search_path = public
as $$
  select log_date, weight
  from public.meal_logs
  where name = p_name and public.is_personal_meal_name(p_name) and weight is not null
  order by log_date asc;
$$;

create or replace function public.set_client_reply(p_name text, p_log_date date, p_reply text)
returns void
language plpgsql
security definer
set search_path = public
as $$
begin
  if not public.is_personal_meal_name(p_name) then
    raise exception '専用リンクから開いてください';
  end if;

  update public.meal_logs
  set client_reply = p_reply
  where name = p_name and log_date = p_log_date;
end;
$$;

-- 4) 絞ったうえで、公開ページから使えるように戻す
grant execute on function public.is_personal_meal_name(text) to anon;
grant execute on function public.upsert_meal_log(
  text, date, text, text, text, text, numeric, text, text, text, text, text,
  numeric, numeric, numeric, numeric
) to anon;
grant execute on function public.get_my_meal_logs(text) to anon;
grant execute on function public.get_weight_history(text) to anon;
grant execute on function public.set_client_reply(text, date, text) to anon;

commit;

-- 5) 結果の確認(読むだけ)
select '保存・表示: ' || proname as "項目",
       has_function_privilege('anon', oid, 'execute')::text as "結果"
from pg_proc
where pronamespace = 'public'::regnamespace
  and proname in ('upsert_meal_log', 'get_my_meal_logs', 'get_weight_history', 'set_client_reply')
union all
select '許可: ' || policyname, array_to_string(roles, ',')
from pg_policies where tablename = 'meal_logs' or policyname ilike '%meal-photos%'
order by 1;
