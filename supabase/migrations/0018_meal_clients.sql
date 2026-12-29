-- 管理画面で作った専用リンクの人だけが、保存・表示・返信・目標・カロリー計算を使えるようにする。
-- 今までは「名前-合言葉10文字」の形さえ合っていれば、自分で作った名前でも使えた。
-- 今ある専用リンクは、記録か目標があるものを自動で登録するので、そのまま使える。
-- 記録は変わらない。何度実行しても同じ結果になる。
begin;

create table if not exists public.meal_clients (
  name text primary key check (name ~ '^.+-[abcdefghijkmnpqrstuvwxyz23456789]{10}$'),
  created_at timestamptz not null default now()
);

alter table public.meal_clients enable row level security;
revoke all on public.meal_clients from anon;
grant select, insert, update, delete on public.meal_clients to authenticated;

drop policy if exists "Allow authenticated all on meal_clients" on public.meal_clients;
create policy "Allow authenticated all on meal_clients"
  on public.meal_clients
  for all
  to authenticated
  using (true)
  with check (true);

insert into public.meal_clients (name)
select name from public.meal_logs where name ~ '^.+-[abcdefghijkmnpqrstuvwxyz23456789]{10}$'
union
select name from public.meal_targets where name ~ '^.+-[abcdefghijkmnpqrstuvwxyz23456789]{10}$'
on conflict (name) do nothing;

-- ほかの関数はすべてこの関数で確かめているので、ここを変えるだけで全部に効く
create or replace function public.is_personal_meal_name(p_name text)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (select 1 from public.meal_clients where name = p_name);
$$;

grant execute on function public.is_personal_meal_name(text) to anon, authenticated;

commit;

-- 結果の確認(読むだけ)。1が1以上、2と3がfalseなら成功
select '1 登録された専用リンクの数' as "項目", count(*)::text as "結果" from public.meal_clients
union all
select '2 登録のない名前で使える(falseが正しい)', public.is_personal_meal_name('確認-abcdefghij')::text
union all
select '3 登録の表を直接読める(falseが正しい)', has_table_privilege('anon', 'public.meal_clients', 'select')::text
order by 1;
