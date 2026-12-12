# Phase 3 to Revised RLS Proposal Comparison

## Important changes

1. **Users policy recursion is addressed**
   The revised proposal defines two `SECURITY DEFINER` helpers. They query
   `public.users` as `postgres`, so the role/status lookup does not recurse
   through public `users` RLS policies.

2. **Inactive-user denial is explicit**
   Every policy starts with `public.is_active_staff()`, not only the login UI.

3. **Cashier scope is more explicit**
   Cashiers get active customer and active product visibility only. Purchase,
   supplier, and inventory direct access is denied.

4. **Direct transactional writes are blocked**
   The original proposal only described direct-write denial. The revised draft
   removes table privileges for purchases, purchase items, orders, and order
   items for regular application roles.

5. **Stock-column privilege is addressed**
   `current_stock` is excluded from authenticated insert/update column grants
   on products. This prevents ordinary CRUD from changing stock even though RLS
   policies cannot limit a specific column.

6. **Users cannot change their own row**
   The staff UPDATE policy requires `user_id <> auth.uid()`. It therefore
   prevents an admin changing their own role and prevents direct self-role edits
   by every role. There is no delete policy for staff records.

7. **Customer and order visibility are role-scoped**
   Cashiers read active customers and own orders only. Admin/Manager read all
   approved records.

8. **Transaction functions remain future work**
   Purchase and sale RPC functions are not installed here. The migration draft
   only reserves the direct-write-denied state that those reviewed functions
   must safely use.

## Unresolved items still requiring approval

- Exact purchase/sale statuses and numeric precision/scale.
- Existing sample-stock reconciliation.
- Walk-in customer representation.
- Admin staff provisioning/deprovisioning with Auth users.
- Table privileges baseline from the live database.
- Atomic purchase/sale RPC design, idempotency keys, and lock behavior.
