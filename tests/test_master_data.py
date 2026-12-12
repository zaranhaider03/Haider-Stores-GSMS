import pytest

from services.master_data_service import (
    CategoryService,
    CustomerService,
    ProductService,
    SupplierService,
)


class FakeResponse:
    def __init__(self, data=None):
        self.data = data or []


class FakeQuery:
    def __init__(self, table_name, client, operation="select"):
        self.table_name = table_name
        self.client = client
        self.operation = operation
        self.payload = None
        self.filters = []

    def select(self, *args, **kwargs):
        return self

    def ilike(self, column, value):
        self.filters.append(("ilike", column, value))
        return self

    def eq(self, column, value):
        self.filters.append(("eq", column, value))
        return self

    def insert(self, payload):
        self.operation = "insert"
        self.payload = payload
        return self

    def update(self, payload):
        self.operation = "update"
        self.payload = payload
        return self

    def execute(self):
        self.client.last_operation = self.operation
        self.client.last_payload = self.payload
        self.client.last_filters = self.filters
        if self.operation in {"insert", "update"}:
            return FakeResponse([self.payload] if self.payload else [])
        return FakeResponse(self.client.rows_by_table.get(self.table_name, []))


class FakeClient:
    def __init__(self, rows_by_table=None):
        self.rows_by_table = rows_by_table or {}
        self.last_operation = None
        self.last_payload = None
        self.last_filters = []

    def table(self, table_name):
        return FakeQuery(table_name, self)


def test_category_create_rejects_duplicate_name_case_insensitively():
    client = FakeClient(
        {"categories": [{"category_id": 1, "category_name": "Beverages"}]}
    )
    service = CategoryService(client, "admin")

    with pytest.raises(ValueError, match="already exists"):
        service.create("Beverages", "Drinks")


def test_category_edit_updates_verified_fields():
    client = FakeClient({"categories": []})
    service = CategoryService(client, "manager")

    service.update(7, "Snacks", "Packaged food", False)

    assert client.last_payload == {
        "category_name": "Snacks",
        "description": "Packaged food",
        "is_active": False,
    }


def test_product_update_never_changes_current_stock():
    client = FakeClient({"products": []})
    service = ProductService(client, "admin")

    service.update(
        10,
        2,
        "Tea",
        "BAR-001",
        "20",
        "35",
        "5",
        True,
    )

    assert "current_stock" not in client.last_payload
    assert client.last_payload["min_stock_level"] == 5


def test_duplicate_barcode_is_rejected():
    client = FakeClient(
        {"products": [{"product_id": 12, "barcode": "BAR-001"}]}
    )
    service = ProductService(client, "manager")

    with pytest.raises(ValueError, match="barcode already exists"):
        service.create(1, "Tea", "BAR-001", "20", "35", 5)


@pytest.mark.parametrize("price", ["0", "-1", "abc"])
def test_invalid_product_prices_are_rejected(price):
    client = FakeClient({"products": []})
    service = ProductService(client, "admin")

    with pytest.raises(ValueError):
        service.create(1, "Tea", "", price, "35", 5)


def test_negative_minimum_stock_is_rejected():
    client = FakeClient({"products": []})
    service = ProductService(client, "admin")

    with pytest.raises(ValueError, match="cannot be negative"):
        service.create(1, "Tea", "", "20", "35", -1)


def test_cashier_cannot_create_product():
    client = FakeClient()
    service = ProductService(client, "cashier")

    with pytest.raises(PermissionError):
        service.create(1, "Tea", "", "20", "35", 5)


def test_cashier_cannot_create_customer():
    client = FakeClient()
    service = CustomerService(client, "cashier")

    with pytest.raises(PermissionError):
        service.create("Walk-in", "", "", "", True)


def test_product_search_and_category_filter_are_applied():
    client = FakeClient({"products": []})
    service = ProductService(client, "manager")

    service.list_products("tea", 3)

    assert ("ilike", "product_name", "%tea%") in client.last_filters
    assert ("eq", "category_id", 3) in client.last_filters


def test_cashier_product_search_only_lists_active_products():
    client = FakeClient({"products": []})
    service = ProductService(client, "cashier")

    service.list_products("tea")

    assert ("ilike", "product_name", "%tea%") in client.last_filters
    assert ("eq", "is_active", True) in client.last_filters


def test_supplier_invalid_email_is_rejected():
    client = FakeClient()
    service = SupplierService(client, "manager")

    with pytest.raises(ValueError, match="email is invalid"):
        service.create("Supplier", "123", "not-an-email", "", True)
