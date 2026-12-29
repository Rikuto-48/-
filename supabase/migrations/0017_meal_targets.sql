-- お客様ごとの1日の目標(カロリー・PFC)。代表が管理画面で決め、お客様は自分の分を見るだけ。
-- 目標を変えても前の日の表示が変わらないように、いつからの目標かを残す。
-- 今までの記録は変わらない。何度実行しても同じ結果になる。
begin;

create table if not exists public.meal_targets (
  name text not null,
  start_date date not null,
  calories numeric not null check (calories > 0),
  protein numeric not null check (protein > 0),
  fat numeric check (fat > 0),
  carbs numeric check (carbs > 0),
  primary key (name, start_date)
);

alter table public.meal_targets enable row level security;
revoke all on public.meal_targets from anon;
grant select, insert, update, delete on public.meal_targets to authenticated;

drop policy if exists "Allow authenticated all on meal_targets" on public.meal_targets;
create policy "Allow authenticated all on meal_targets"
  on public.meal_targets
  for all
  to authenticated
  using (true)
  with check (true);

create or replace function public.get_my_meal_targets(p_name text)
returns table(start_date date, calories numeric, protein numeric, fat numeric, carbs numeric)
language sql
security definer
set search_path = public
as $$
  select start_date, calories, protein, fat, carbs
  from public.meal_targets
  where name = p_name and public.is_personal_meal_name(p_name)
  order by start_date desc;
$$;

grant execute on function public.get_my_meal_targets(text) to anon;

commit;

-- 結果の確認(読むだけ)。1行目がtrue、2行目がfalseなら成功
select '1 お客様が自分の目標を見られる' as "項目",
       has_function_privilege('anon', 'public.get_my_meal_targets(text)', 'execute')::text as "結果"
union all
select '2 目標の表を直接読める(falseが正しい)',
       has_table_privilege('anon', 'public.meal_targets', 'select')::text
order by 1;
