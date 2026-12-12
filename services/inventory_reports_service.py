
"""Inventory reports database operations."""

from typing import Any
from decimal import Decimal

from auth.authentication import (
    StaffSession,
    get_authenticated_database_client,
)
from auth.permissions import require_permission
from services.master_data_service import DataAccessError


class InventoryReportsService:
    """Retrieve inventory reports according to staff permissions."""

    def __init__(self, session: StaffSession):
        self.session = session
        self.client = get_authenticated_database_client(session)

        require_permission(session.role, "inventory.view")

    def list_inventory(self) -> list[dict[str, Any]]:
        """Return inventory according to staff role."""

        try:
            if self.session.role in ("admin", "manager"):
                response = self.client.rpc(
                    "get_staff_products",
                    {}
                ).execute()

                products = response.data or []

                category_response = (
                    self.client.table("categories")
                    .select("category_id, category_name")
                    .execute()
                )

                categories = {
                    item["category_id"]: item["category_name"]
                    for item in (category_response.data or [])
                }

                for product in products:
                    product["category"] = {
                        "category_name": categories.get(
                            product["category_id"],
                            "Uncategorized"
                        )
                    }

                return products

            response = (
                self.client.table("products")
                .select(
                    "product_id, category_id, product_name, barcode, "
                    "selling_price, current_stock, min_stock_level, "
                    "is_active"
                )
                .eq("is_active", True)
                .order("product_name")
                .execute()
            )

            products = response.data or []

            category_response = (
                self.client.table("categories")
                .select("category_id, category_name")
                .execute()
            )

            categories = {
                item["category_id"]: item["category_name"]
                for item in (category_response.data or [])
            }

            for product in products:
                product["category"] = {
                    "category_name": categories.get(
                        product["category_id"],
                        "Uncategorized"
                    )
                }

            return products

        except Exception as exc:
            raise DataAccessError(
                "Unable to load inventory report."
            ) from exc

    def get_low_stock_products(self) -> list[dict[str, Any]]:
        """Return active products at or below minimum stock level."""

        try:
            response = (
                self.client.table("products")
                .select(
                    "product_id, product_name, current_stock, "
                    "min_stock_level, category:categories(category_name)"
                )
                .eq("is_active", True)
                .execute()
            )

            products = response.data or []

            return [
                product
                for product in products
                if Decimal(str(product["current_stock"]))
                <= Decimal(str(product["min_stock_level"]))
                and Decimal(str(product["current_stock"])) > 0
            ]

        except Exception as exc:
            raise DataAccessError(
                "Unable to load low-stock report."
            ) from exc

    def get_out_of_stock_products(self) -> list[dict[str, Any]]:
        """Return active products with zero or negative stock."""

        try:
            response = (
                self.client.table("products")
                .select(
                    "product_id, product_name, current_stock, "
                    "min_stock_level, category:categories(category_name)"
                )
                .eq("is_active", True)
                .lte("current_stock", 0)
                .order("product_name")
                .execute()
            )

            return response.data or []

        except Exception as exc:
            raise DataAccessError(
                "Unable to load out-of-stock report."
            ) from exc

    def get_stock_valuation(self) -> dict[str, Any]:
        """Calculate inventory value using purchase prices."""

        require_permission(self.session.role, "reports.view")

        if self.session.role not in ("admin", "manager"):
            raise PermissionError(
                "You are not authorized to view stock valuation."
            )

        try:
            response = self.client.rpc(
                "get_staff_products",
                {}
            ).execute()

            products = [
                product
                for product in (response.data or [])
                if product["is_active"] is True
            ]

            total_units = Decimal("0")
            total_value = Decimal("0")

            for product in products:
                stock = Decimal(str(product["current_stock"]))
                price = Decimal(str(product["purchase_price"]))

                total_units += stock
                total_value += stock * price

            return {
                "total_products": len(products),
                "total_units": total_units,
                "total_stock_value": total_value,
            }

        except Exception as exc:
            raise DataAccessError(
                "Unable to calculate stock valuation."
            ) from exc
