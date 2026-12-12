/*
RLS verification queries - run read-only after an approved migration.
No write/rollback query is included.
*/

-- RLS must remain enabled on every existing table.
select tablename, rowsecurity
from pg_tables
where schemaname = 'public'
  and tablename in (
    'categories','suppliers','customers','users','products','purchases',
    'purchase_items','orders','order_items'
  )
order by tablename;

-- Review all policies and commands.
select schemaname, tablename, policyname, permissive, roles, cmd
from pg_policies
where schemaname = 'public'
  and tablename in (
    'categories','suppliers','customers','users','products','purchases',
    'purchase_items','orders','order_items'
  )
order by tablename, policyname;

-- Confirm active JWT user resolution helper behavior.
select auth.uid() as jwt_user_id,
       public.is_active_staff() as active_staff,
       public.current_staff_role() as role;

-- Confirm direct role-granted table privileges.
select table_name, privilege_type
from information_schema.role_table_grants
where table_schema = 'public'
  and grantee in ('authenticated', 'anon')
order by table_name, grantee, privilege_type;

-- Confirm product column privileges; current_stock must not appear.
select grantee, table_name, column_name, privilege_type
from information_schema.column_privileges
where table_schema = 'public'
  and table_name = 'products'
  and grantee in ('authenticated', 'anon')
order by grantee, column_name, privilege_type;
