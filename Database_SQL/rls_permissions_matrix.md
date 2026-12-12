# RLS Permissions Matrix

`SELECT` means visible through a policy and table/column privileges. No row is
accessible to an inactive staff account. The proposed migration leaves RLS
enabled on every table and uses no service-role key.

| Table | Admin | Manager | Cashier | Anonymous |
|---|---|---|---|---|
| categories | SELECT/INSERT/UPDATE | SELECT/INSERT/UPDATE | No access | No access |
| suppliers | SELECT/INSERT/UPDATE | SELECT/INSERT/UPDATE | No access | No access |
| customers | SELECT/INSERT/UPDATE all records | SELECT/INSERT/UPDATE all records | SELECT active records only | No access |
| users | SELECT all; INSERT/UPDATE other staff; cannot update/delete own row or change own role | SELECT own row only; no writes | SELECT own row only; no writes | No access |
| products | SELECT/INSERT/UPDATE all; current_stock not granted for CRUD | SELECT/INSERT/UPDATE all; current_stock not granted for CRUD | SELECT active products only | No access |
| purchases | SELECT only; no direct insert/update/delete | SELECT only; no direct insert/update/delete | No access | No access |
| purchase_items | SELECT only; no direct insert/update/delete | SELECT only; no direct insert/update/delete | No access | No access |
| orders | SELECT all; no direct insert/update/delete | SELECT all; no direct insert/update/delete | SELECT own rows only; no direct insert/update/delete | No access |
| order_items | SELECT through all visible parent orders; no direct writes | SELECT through all visible parent orders; no direct writes | SELECT items for own orders only; no direct writes | No access |

## SECURITY DEFINER helper behavior

- `public.is_active_staff()` is `SECURITY DEFINER`, returns true only for
  `auth.uid()` with `is_active = true` in `public.users`.
- `public.current_staff_role()` is `SECURITY DEFINER`, returns the role for the
  active authenticated UUID.
- Both are owned by `postgres`, use `search_path = pg_catalog`, execute
  permission for `authenticated`, and are revoked from `PUBLIC` and `anon`.
- The functions are read helpers. They do not write data or accept user-supplied
  identifiers.

## Staff and transaction notes

- Public policy changes do not create or disable Supabase Auth users.
- Admin staff provisioning/deprovisioning needs a separately reviewed server-only
  Auth workflow.
- No direct stock update is granted to `authenticated`.
- Purchases and sales require future atomic reviewed RPC functions. Their
  functions should validate role and active status, lock products/rows, prevent
  duplicate processing, and keep stock changes exactly once.
