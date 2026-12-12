/*
RLS MIGRATION PREPARATION - REVISED FOR APPROVAL

STATUS: NOT EXECUTED
PURPOSE: Review only. Do not run this file until it is approved.

The migration uses only the columns and relationships supplied by the Phase 1
schema audit. It does not recreate tables, change records, or add columns.
All direct write paths on purchase/sale/stock tables are denied to regular
authenticated and anonymous roles. Purchase, sale, and inventory movements must
later use atomic SECURITY DEFINER RPC functions after separate review.

1. SECURITY DEFINER helpers
*/

create or replace function public.is_active_staff()
returns boolean
language sql
stable
security definer
set search_path = pg_catalog
as $$
  select
    auth.uid() is not null
    and exists (
      select 1
      from public.users u
      where u.user_id = auth.uid()
        and u.is_active = true
    );
$$;

create or replace function public.current_staff_role()
returns text
language sql
stable
security definer
set search_path = pg_catalog
as $$
  select u.role
  from public.users u
  where u.user_id = auth.uid()
    and u.is_active = true
  limit 1;
$$;

alter function public.is_active_staff() owner to postgres;
alter function public.current_staff_role() owner to postgres;
revoke execute on function public.is_active_staff() from public, anon, authenticated;
revoke execute on function public.current_staff_role() from public, anon, authenticated;
grant execute on function public.is_active_staff() to authenticated;
grant execute on function public.current_staff_role() to authenticated;

/*
2. Remove broad grants and grant only the column sets used by reviewed CRUD.
No service-role key is needed or referenced.
*/

revoke all on table public.categories from anon, authenticated;
revoke all on table public.suppliers from anon, authenticated;
revoke all on table public.customers from anon, authenticated;
revoke all on table public.users from anon, authenticated;
revoke all on table public.products from anon, authenticated;
revoke all on table public.purchases from anon, authenticated;
revoke all on table public.purchase_items from anon, authenticated;
revoke all on table public.orders from anon, authenticated;
revoke all on table public.order_items from anon, authenticated;

grant select on table public.categories to authenticated;
grant insert (category_name, description, is_active) on table public.categories to authenticated;
grant update (category_name, description, is_active) on table public.categories to authenticated;

grant select on table public.suppliers to authenticated;
grant insert (supplier_name, phone, email, address, is_active) on table public.suppliers to authenticated;
grant update (supplier_name, phone, email, address, is_active) on table public.suppliers to authenticated;

grant select on table public.customers to authenticated;
grant insert (customer_name, phone, email, address, is_active) on table public.customers to authenticated;
grant update (customer_name, phone, email, address, is_active) on table public.customers to authenticated;

grant select on table public.users to authenticated;
grant insert (user_id, full_name, role, is_active) on table public.users to authenticated;
grant update (full_name, role, is_active) on table public.users to authenticated;

grant select on table public.products to authenticated;
grant insert (
  category_id,
  product_name,
  barcode,
  purchase_price,
  selling_price,
  min_stock_level,
  is_active
) on table public.products to authenticated;
grant update (
  category_id,
  product_name,
  barcode,
  purchase_price,
  selling_price,
  min_stock_level,
  is_active,
  updated_at
) on table public.products to authenticated;

grant select on table public.purchases to authenticated;
grant select on table public.purchase_items to authenticated;
grant select on table public.orders to authenticated;
grant select on table public.order_items to authenticated;

/*
3. Enable RLS explicitly. This never disables RLS.
*/

alter table public.categories enable row level security;
alter table public.suppliers enable row level security;
alter table public.customers enable row level security;
alter table public.users enable row level security;
alter table public.products enable row level security;
alter table public.purchases enable row level security;
alter table public.purchase_items enable row level security;
alter table public.orders enable row level security;
alter table public.order_items enable row level security;

/*
4. Category policies
*/

drop policy if exists categories_select_admin_manager on public.categories;
create policy categories_select_admin_manager
on public.categories
for select
to authenticated
using (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
);

drop policy if exists categories_insert_admin_manager on public.categories;
create policy categories_insert_admin_manager
on public.categories
for insert
to authenticated
with check (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
);

drop policy if exists categories_update_admin_manager on public.categories;
create policy categories_update_admin_manager
on public.categories
for update
to authenticated
using (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
)
with check (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
);

/*
5. Supplier policies
*/

drop policy if exists suppliers_select_admin_manager on public.suppliers;
create policy suppliers_select_admin_manager
on public.suppliers
for select
to authenticated
using (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
);

drop policy if exists suppliers_insert_admin_manager on public.suppliers;
create policy suppliers_insert_admin_manager
on public.suppliers
for insert
to authenticated
with check (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
);

drop policy if exists suppliers_update_admin_manager on public.suppliers;
create policy suppliers_update_admin_manager
on public.suppliers
for update
to authenticated
using (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
)
with check (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
);

/*
6. Customer policies
*/

drop policy if exists customers_select_active_staff on public.customers;
create policy customers_select_active_staff
on public.customers
for select
to authenticated
using (
  public.is_active_staff()
  and (
    public.current_staff_role() in ('admin', 'manager')
    or is_active = true
  )
);

drop policy if exists customers_insert_admin_manager on public.customers;
create policy customers_insert_admin_manager
on public.customers
for insert
to authenticated
with check (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
);

drop policy if exists customers_update_admin_manager on public.customers;
create policy customers_update_admin_manager
on public.customers
for update
to authenticated
using (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
)
with check (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
);

/*
7. Staff user policies
The helpers above avoid recursive policy checks on public.users.
*/

drop policy if exists users_select_own_or_admin on public.users;
create policy users_select_own_or_admin
on public.users
for select
to authenticated
using (
  public.is_active_staff()
  and (
    user_id = auth.uid()
    or public.current_staff_role() = 'admin'
  )
);

drop policy if exists users_insert_admin on public.users;
create policy users_insert_admin
on public.users
for insert
to authenticated
with check (
  public.is_active_staff()
  and public.current_staff_role() = 'admin'
);

drop policy if exists users_update_admin_not_self on public.users;
create policy users_update_admin_not_self
on public.users
for update
to authenticated
using (
  public.is_active_staff()
  and public.current_staff_role() = 'admin'
  and user_id <> auth.uid()
)
with check (
  public.is_active_staff()
  and public.current_staff_role() = 'admin'
  and user_id <> auth.uid()
);

/*
No delete policy is added for public.users. Deprovisioning must deactivate an
existing user, not delete public or auth records directly.
*/

/*
8. Product policies
*/

drop policy if exists products_select_active_staff on public.products;
create policy products_select_active_staff
on public.products
for select
to authenticated
using (
  public.is_active_staff()
  and (
    public.current_staff_role() in ('admin', 'manager')
    or is_active = true
  )
);

drop policy if exists products_insert_admin_manager on public.products;
create policy products_insert_admin_manager
on public.products
for insert
to authenticated
with check (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
);

drop policy if exists products_update_admin_manager on public.products;
create policy products_update_admin_manager
on public.products
for update
to authenticated
using (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
)
with check (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
);

/*
current_stock is excluded from the authenticated role's UPDATE/INSERT column
privileges. Regular API inserts or updates cannot stock-move the table.
This is column-level authorization, not an RLS stock transaction.
*/

/*
9. Purchase and purchase-item policies
No direct INSERT, UPDATE, or DELETE policy is defined.
*/

drop policy if exists purchases_select_admin_manager on public.purchases;
create policy purchases_select_admin_manager
on public.purchases
for select
to authenticated
using (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
);

drop policy if exists purchase_items_select_admin_manager on public.purchase_items;
create policy purchase_items_select_admin_manager
on public.purchase_items
for select
to authenticated
using (
  public.is_active_staff()
  and public.current_staff_role() in ('admin', 'manager')
);

/*
10. Order and order-item policies
Regular authenticated writes are revoked; future atomic sale RPC functions
must be separately reviewed and may write as their SECURITY DEFINER owner.
*/

drop policy if exists orders_select_role_scoped on public.orders;
create policy orders_select_role_scoped
on public.orders
for select
to authenticated
using (
  public.is_active_staff()
  and (
    public.current_staff_role() in ('admin', 'manager')
    or (
      public.current_staff_role() = 'cashier'
      and user_id = auth.uid()
    )
  )
);

drop policy if exists order_items_select_role_scoped on public.order_items;
create policy order_items_select_role_scoped
on public.order_items
for select
to authenticated
using (
  public.is_active_staff()
  and exists (
    select 1
    from public.orders o
    where o.order_id = order_items.order_id
      and (
        public.current_staff_role() in ('admin', 'manager')
        or (
          public.current_staff_role() = 'cashier'
          and o.user_id = auth.uid()
        )
      )
  )
);
