# General Store Management System

A Python and Streamlit application for a single general store, backed by the existing Supabase PostgreSQL database.

## Phase 2 setup

Phase 2 adds project configuration and the Supabase SDK connection. It does not create or alter database objects or sample records.

### 1. Create a virtual environment

Use Python 3.12. It is the supported runtime for the pinned Streamlit, Pandas, and Supabase dependency set.

```powershell
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
```

### 2. Configure environment variables

Copy `.env.example` to `.env`, then set:

- `SUPABASE_URL`: the project URL from Supabase
- `SUPABASE_ANON_KEY`: the public publishable/anon key only

Never set or place a service-role key in this application or in Streamlit secrets.

### 3. Run the application

```powershell
streamlit run app.py
```

### 4. Run Phase 2 tests

```powershell
pytest -q
```

## Phase 3 security design

Phase 3 adds:

- Supabase email/password login and logout.
- Streamlit staff-session state with expiry and refresh handling.
- Central role-permission checks.
- Tests for expired sessions and role restrictions.
- A separate RLS proposal in `Database_SQL/phase3_rls_policy_proposal.sql`.

The proposed SQL is documentation only. It has not been executed and no database
records or schemas have been modified.

## Phase 4 dashboard and navigation

Phase 4 adds:

- A role-aware sidebar.
- A protected dashboard metric layout.
- Read-only dashboard queries for confirmed tables and columns.
- Clear unavailable states when RLS or network access prevents a query.
- Protected placeholders for modules that are not implemented yet.
- CSS for a modern navy, blue, and cyan retail dashboard theme.

No Products, Purchases, POS, Sales, Inventory, or Reports business functionality
has been added. No database objects or sample records are changed by Phase 4.

## Phase 5 master-data management

Phase 5 adds the Categories, Products, Suppliers, and Customers modules:

- Verified Supabase columns are used in all list and write payloads.
- Category names and product barcodes are checked before writes.
- Product prices, minimum stock, supplier email, and customer email are validated.
- Product CRUD never includes `current_stock`; stock remains reserved for later
  purchase and inventory transactions.
- Admin and Manager can manage all four modules.
- Cashiers can read active products and permitted active customer records only.

RLS is still at zero policies, so database operations may be denied until the
approved policy migration is applied. No database objects or records are changed
by this phase.
