"""Validated CRUD services for categories, products, suppliers and customers."""

from decimal import Decimal, InvalidOperation
import re
from typing import Any

from auth.permissions import require_permission


class DataAccessError(RuntimeError):
    pass


def _execute(operation: Any) -> list[dict]:
    """Execute a Supabase query and report the original error in the terminal."""
    try:
        response = operation.execute()
        return response.data or []
    except Exception as exc:
        print("\n========== SUPABASE ORIGINAL ERROR ==========")
        print("Error Type:", type(exc).__name__)
        print("Error Details:", repr(exc))
        print("=============================================\n")
        raise DataAccessError(
            "Supabase operation failed. "
            "Please check the VS Code terminal for details."
        ) from exc


def _money(
    value: str | float | int,
    field_name: str,
    allow_zero: bool = False
) -> float:
    try:
        decimal_value = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError(f"{field_name} must be a valid number.")

    if decimal_value < 0 or (not allow_zero and decimal_value <= 0):
        qualifier = "zero or negative" if allow_zero else "negative or zero"
        raise ValueError(f"{field_name} cannot be {qualifier}.")

    return float(decimal_value)


def _nonnegative_int(value: str | int, field_name: str) -> int:
    try:
        parsed = int(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError(f"{field_name} must be a whole number.")

    if parsed < 0:
        raise ValueError(f"{field_name} cannot be negative.")

    return parsed


def _required_text(
    value: str,
    field_name: str,
    max_length: int = 255
) -> str:
    text = value.strip()

    if not text:
        raise ValueError(f"{field_name} is required.")

    if len(text) > max_length:
        raise ValueError(
            f"{field_name} cannot exceed {max_length} characters."
        )

    return text


class CategoryService:

    def __init__(self, client: Any, role: str):
        self.client = client
        self.role = role

    def list_categories(self, search: str = "") -> list[dict]:
        require_permission(self.role, "categories.manage")

        query = self.client.table("categories").select(
            "category_id, category_name, description, is_active, created_at"
        )

        if search.strip():
            query = query.ilike(
                "category_name",
                f"%{search.strip()}%"
            )

        return _execute(query)

    def create(
        self,
        name: str,
        description: str,
        is_active: bool = True
    ) -> list[dict]:
        require_permission(self.role, "categories.manage")

        name = _required_text(name, "Category name")
        self._ensure_name_available(name)

        payload = {
            "category_name": name,
            "description": description.strip() or None,
            "is_active": bool(is_active),
        }

        return _execute(
            self.client.table("categories").insert(payload)
        )

    def update(
        self,
        category_id: int,
        name: str,
        description: str,
        is_active: bool
    ) -> list[dict]:
        require_permission(self.role, "categories.manage")

        name = _required_text(name, "Category name")
        self._ensure_name_available(name, category_id)

        payload = {
            "category_name": name,
            "description": description.strip() or None,
            "is_active": bool(is_active),
        }

        return _execute(
            self.client.table("categories")
            .update(payload)
            .eq("category_id", category_id)
        )

    def _ensure_name_available(
        self,
        name: str,
        excluding_id: int | None = None
    ) -> None:
        query = (
            self.client.table("categories")
            .select("category_id")
            .ilike("category_name", name)
        )

        rows = _execute(query)

        for row in rows:
            if (
                excluding_id is None
                or int(row["category_id"]) != int(excluding_id)
            ):
                raise ValueError(
                    "A category with this name already exists."
                )


class ProductService:

    def __init__(self, client: Any, role: str):
        self.client = client
        self.role = role

    def list_products(
        self,
        search: str = "",
        category_id: int | None = None
    ) -> list[dict]:
        require_permission(self.role, "products.view")

        try:
            response = self.client.rpc(
                "get_staff_products",
                {}
            ).execute()

            products = response.data or []

            # Cashiers can see active products only.
            if self.role == "cashier":
                products = [
                    product
                    for product in products
                    if product.get("is_active") is True
                ]

            # Apply product-name search.
            if search.strip():
                search_text = search.strip().lower()
                products = [
                    product
                    for product in products
                    if search_text in str(
                        product.get("product_name", "")
                    ).lower()
                ]

            # Apply category filter.
            if category_id is not None:
                products = [
                    product
                    for product in products
                    if product.get("category_id") is not None
                    and int(product["category_id"]) == int(category_id)
                ]

            return products
        except Exception as exc:
            raise DataAccessError(
                f"Unable to load products: {exc}"
            ) from exc

    def create(
        self,
        category_id: int,
        name: str,
        barcode: str,
        purchase_price: str | float,
        selling_price: str | float,
        min_stock_level: str | int,
        is_active: bool = True,
        current_stock: str | int = 0,
    ) -> list[dict]:
        require_permission(self.role, "products.manage")

        name = _required_text(name, "Product name")
        barcode = barcode.strip() or None

        if barcode:
            barcode = _required_text(barcode, "Barcode", 255)
            self._ensure_barcode_available(barcode)

        payload = {
            "category_id": int(category_id),
            "product_name": name,
            "barcode": barcode,
            "purchase_price": _money(purchase_price, "Purchase price"),
            "selling_price": _money(selling_price, "Selling price"),
            "min_stock_level": _nonnegative_int(
                min_stock_level,
                "Minimum stock level"
            ),
            "current_stock": _nonnegative_int(
                current_stock,
                "Opening stock"
            ),
            "is_active": bool(is_active),
        }

        return _execute(
            self.client.table("products").insert(payload)
        )

    def update(
        self,
        product_id: int,
        category_id: int,
        name: str,
        barcode: str,
        purchase_price: str | float,
        selling_price: str | float,
        min_stock_level: str | int,
        is_active: bool,
    ) -> list[dict]:
        require_permission(self.role, "products.manage")

        name = _required_text(name, "Product name")
        barcode = barcode.strip() or None

        if barcode:
            barcode = _required_text(barcode, "Barcode", 255)
            self._ensure_barcode_available(barcode, product_id)

        payload = {
            "category_id": int(category_id),
            "product_name": name,
            "barcode": barcode,
            "purchase_price": _money(purchase_price, "Purchase price"),
            "selling_price": _money(selling_price, "Selling price"),
            "min_stock_level": _nonnegative_int(
                min_stock_level,
                "Minimum stock level"
            ),
            "is_active": bool(is_active),
        }

        # Deliberately omit current_stock: purchases and inventory handle stock.
        return _execute(
            self.client.table("products")
            .update(payload)
            .eq("product_id", product_id)
        )

    def _ensure_barcode_available(
        self,
        barcode: str,
        excluding_id: int | None = None
    ) -> None:
        rows = _execute(
            self.client.table("products")
            .select("product_id")
            .eq("barcode", barcode)
        )

        for row in rows:
            if (
                excluding_id is None
                or int(row["product_id"]) != int(excluding_id)
            ):
                raise ValueError(
                    "A product with this barcode already exists."
                )


class SupplierService:

    def __init__(self, client: Any, role: str):
        self.client = client
        self.role = role

    def list_suppliers(self, search: str = "") -> list[dict]:
        require_permission(self.role, "suppliers.manage")

        query = self.client.table("suppliers").select(
            "supplier_id, supplier_name, phone, email, "
            "address, is_active, created_at"
        )

        if search.strip():
            query = query.ilike(
                "supplier_name",
                f"%{search.strip()}%"
            )

        return _execute(query)

    def create(
        self,
        name: str,
        phone: str,
        email: str,
        address: str,
        is_active: bool
    ) -> list[dict]:
        require_permission(self.role, "suppliers.manage")

        payload = self._payload(
            name, phone, email, address, is_active
        )

        return _execute(
            self.client.table("suppliers").insert(payload)
        )

    def update(
        self,
        supplier_id: int,
        name: str,
        phone: str,
        email: str,
        address: str,
        is_active: bool
    ) -> list[dict]:
        require_permission(self.role, "suppliers.manage")

        payload = self._payload(
            name, phone, email, address, is_active
        )

        return _execute(
            self.client.table("suppliers")
            .update(payload)
            .eq("supplier_id", supplier_id)
        )

    def _payload(
        self,
        name: str,
        phone: str,
        email: str,
        address: str,
        is_active: bool
    ) -> dict:
        name = _required_text(name, "Supplier name")
        email = email.strip() or None

        if email and not re.match(
            r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
            email
        ):
            raise ValueError("Supplier email is invalid.")

        return {
            "supplier_name": name,
            "phone": phone.strip() or None,
            "email": email,
            "address": address.strip() or None,
            "is_active": bool(is_active),
        }


class CustomerService:

    def __init__(self, client: Any, role: str):
        self.client = client
        self.role = role

    def list_customers(self, search: str = "") -> list[dict]:
        require_permission(self.role, "customers.view")

        query = self.client.table("customers").select(
            "customer_id, customer_name, phone, email, "
            "address, is_active, created_at"
        )

        if search.strip():
            query = query.ilike(
                "customer_name",
                f"%{search.strip()}%"
            )

        if self.role == "cashier":
            query = query.eq("is_active", True)

        return _execute(query)

    def create(
        self,
        name: str,
        phone: str,
        email: str,
        address: str,
        is_active: bool
    ) -> list[dict]:
        require_permission(self.role, "customers.manage")

        payload = self._payload(
            name, phone, email, address, is_active
        )

        return _execute(
            self.client.table("customers").insert(payload)
        )

    def update(
        self,
        customer_id: int,
        name: str,
        phone: str,
        email: str,
        address: str,
        is_active: bool
    ) -> list[dict]:
        require_permission(self.role, "customers.manage")

        payload = self._payload(
            name, phone, email, address, is_active
        )

        return _execute(
            self.client.table("customers")
            .update(payload)
            .eq("customer_id", customer_id)
        )

    def _payload(
        self,
        name: str,
        phone: str,
        email: str,
        address: str,
        is_active: bool
    ) -> dict:
        name = _required_text(name, "Customer name")
        email = email.strip() or None

        if email and not re.match(
            r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
            email
        ):
            raise ValueError("Customer email is invalid.")

        return {
            "customer_name": name,
            "phone": phone.strip() or None,
            "email": email,
            "address": address.strip() or None,
            "is_active": bool(is_active),
        }
