from pathlib import Path


SQL_PATH = (
    Path(__file__).resolve().parents[1]
    / "Database_SQL"
    / "rls_migration_preparation.sql"
)


def test_rls_migration_contains_no_service_role_key():
    sql = SQL_PATH.read_text(encoding="utf-8")
    assert "service_role" not in sql.lower()
    assert "anon key" not in sql.lower()


def test_rls_migration_keeps_rls_enabled_for_all_nine_tables():
    sql = SQL_PATH.read_text(encoding="utf-8")
    tables = [
        "categories",
        "suppliers",
        "customers",
        "users",
        "products",
        "purchases",
        "purchase_items",
        "orders",
        "order_items",
    ]
    for table in tables:
        assert f"alter table public.{table} enable row level security;" in sql


def test_rls_migration_uses_auth_uid_and_active_role_helpers():
    sql = SQL_PATH.read_text(encoding="utf-8")
    assert "auth.uid()" in sql
    assert "public.is_active_staff()" in sql
    assert "public.current_staff_role()" in sql
    assert sql.count("set search_path = pg_catalog") == 2
    assert "from public.users u" in sql
    assert "revoke execute" in sql
    assert "grant execute" in sql


def test_rls_migration_blocks_cashier_purchase_inventory_access():
    sql = SQL_PATH.read_text(encoding="utf-8")
    assert "grant select on table public.purchases" in sql
    assert "cashier" in sql
    assert "purchases_select_admin_manager" in sql
    assert "purchase_items_select_admin_manager" in sql


def test_rls_migration_excludes_product_current_stock():
    sql = SQL_PATH.read_text(encoding="utf-8")
    product_grants = sql[
        sql.index("grant select on table public.products"):
        sql.index("grant select on table public.purchases")
    ]
    assert "current_stock" not in product_grants
