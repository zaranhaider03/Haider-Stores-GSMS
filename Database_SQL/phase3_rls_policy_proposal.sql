/*
PHASE 3 - PROPOSED SQL ONLY
NOT EXECUTED

This file is a review document for the existing nine public tables.
Do not run it until it is approved and the missing schema details in Phase 1
are resolved. It assumes auth.uid() returns the authenticated staff UUID and
public.users.user_id is linked to auth.users.id.

Required proposed helpers:

create or replace function public.is_active_staff()
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1
    from public.users
    where user_id = auth.uid()
      and is_active = true
  );
$$;

create or replace function public.current_staff_role()
returns text
language sql
stable
security definer
set search_path = public
as $$
  select role
  from public.users
  where user_id = auth.uid()
    and is_active = true;
$$;

RLS policy intent:

- users:
  SELECT own row; Admin may SELECT all.
  INSERT/DELETE only by a separately authorized server function or admin workflow.
  UPDATE only by Admin, and a WITH CHECK must prevent the actor changing their
  own role and changing user_id.

- categories, suppliers, customers:
  SELECT by active staff.
  INSERT/UPDATE/DELETE by Admin or Manager.
  Customers are not auth users.

- products:
  SELECT by active staff.
  INSERT/UPDATE/DELETE by Admin or Manager.
  Direct stock updates are not allowed by regular RLS policies. Stock movement
  must use authorized purchase/sale/adjustment functions.

- purchases and purchase_items:
  SELECT by active Admin/Manager.
  Direct writes should be denied; use one atomic purchase PostgreSQL function
  callable by Admin/Manager that creates the header, items and stock movement.

- orders:
  SELECT by Admin/Manager; Cashiers may SELECT only user_id = auth.uid().
  INSERT only through an atomic sale PostgreSQL function for Admin/Manager/Cashier.
  Direct item/header writes should be denied.

- order_items:
  SELECT through the parent order authorization.
  Direct writes should be denied; the atomic sale function should create items.

Required database changes, still to be approved:

1. SECURITY DEFINER helper functions for role and active-status checks.
2. Purchase and sale RPC functions with transaction locks and idempotency keys.
3. An inventory-movement or audit table for manual adjustments and retry history.
4. A confirmed walk-in customer representation because orders.customer_id is NOT NULL.
5. Sequence/identity verification for bigint primary keys.
6. Reconciliation of existing purchase/sale stock history before enabling writes.
7. Authenticated server-only staff provisioning/deprovisioning workflow. Creating
   auth.users and granting admin/manager/cashier access cannot be performed safely
   with an anon key in Streamlit.

Example policy shape, not for execution:

alter table public.users enable row level security;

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

create policy users_admin_update
on public.users
for update
to authenticated
using (
  public.is_active_staff()
  and public.current_staff_role() = 'admin'
)
with check (
  public.is_active_staff()
  and public.current_staff_role() = 'admin'
  and user_id <> auth.uid()
);

No policy in this file should be applied until the team reviews exact status
values, numeric constraints, transaction requirements and staff provisioning.
*/
