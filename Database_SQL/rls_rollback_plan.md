# RLS Rollback Plan

This plan restores the database to RLS-enabled/no-policy behavior only. It does
not restore application behavior or unknown historical grants. Record a schema
and policy snapshot before applying any migration.

## Pre-rollback

1. Record the current policy and privilege state.
2. Stop master-data and dashboard write testing.
3. Keep RLS enabled; do not use a broad `DISABLE ROW LEVEL SECURITY`.
4. Do not use the service-role key in Streamlit or browser code.

## Policy rollback

Drop each migration policy in the revised migration file, including all
category, supplier, customer, user, product, purchase, purchase-item, order,
and order-item policies.

Drop the two helper functions only after every policy that references them has
been dropped.

## Privilege rollback

Revoke the migration-added `authenticated` and `anon` privileges for the nine
tables and the helper execute grants. Do not grant broad table privileges unless
the previously captured schema proves that grant existed.

Then restore the exact pre-migration privilege snapshot. The audit did not
provide a complete baseline grant matrix, so the safe rollback is to verify and
restore captured privileges rather than guess them.

## Final verification

Confirm RLS remains enabled on all nine tables. Confirm the policy count is
back to the approved baseline and no helper or policy remains unexpectedly.
Confirm there are no sample-data or schema changes.
