
"""Inventory monitoring and stock adjustment operations."""

from typing import Any

from auth.authentication import (
    StaffSession,
    get_authenticated_database_client,
)
from auth.permissions import require_permission
from services.master_data_service import DataAccessError


class InventoryService:
    """Retrieve and monitor store inventory."""

    def __init__(self, session: StaffSession):
        require_permission(session.role, "inventory.view")
        self.session = session
        self.client = get_authenticated_database_client(session)

    def list_inventory(
        self,
        search: str = "",
        low_stock_only: bool = False,
    ) -> list[dict[str, Any]]:
        """Return products with their current inventory levels."""

        try:
            query = (
                self.client.table("products")
                .select(
                    "product_id, product_name, barcode, purchase_price, "
                    "selling_price, current_stock, min_stock_level, is_active"
                )
                .eq("is_active", True)
                .order("product_name")
            )

            if search.strip():
                query = query.ilike("product_name", f"%{search.strip()}%")

            response = query.execute()
            rows = response.data or []

            if low_stock_only:
                rows = [
                    row for row in rows
                    if float(row.get("current_stock") or 0)
                    <= float(row.get("min_stock_level") or 0)
                ]

            return rows

        except Exception as exc:
            raise DataAccessError("Unable to load inventory.") from exc

    def get_inventory_summary(self) -> dict[str, Any]:
        """Calculate basic inventory statistics."""

        rows = self.list_inventory()

        total_products = len(rows)
        total_units = sum(
            float(row.get("current_stock") or 0)
            for row in rows
        )
        low_stock = [
            row for row in rows
            if float(row.get("current_stock") or 0)
            <= float(row.get("min_stock_level") or 0)
        ]
        out_of_stock = [
            row for row in rows
            if float(row.get("current_stock") or 0) <= 0
        ]
        stock_value = sum(
            float(row.get("current_stock") or 0)
            * float(row.get("purchase_price") or 0)
            for row in rows
        )

        return {
            "total_products": total_products,
            "total_units": total_units,
            "low_stock_products": len(low_stock),
            "out_of_stock_products": len(out_of_stock),
            "stock_value": stock_value,
        }

    def prepare_stock_adjustment(
        self,
        product_id: int,
        new_quantity: float,
        reason: str,
    ) -> dict[str, Any]:
        """Validate an adjustment request without directly changing stock."""

        require_permission(self.session.role, "inventory.manage")

        if product_id <= 0:
            raise ValueError("Invalid product ID.")

        try:
            quantity = float(new_quantity)
        except (TypeError, ValueError) as exc:
            raise ValueError("Enter a valid stock quantity.") from exc

        if quantity < 0 or not quantity < float("inf"):
            raise ValueError("Stock quantity must be a finite non-negative number.")

        reason = reason.strip()
        if not reason:
            raise ValueError("Please provide an adjustment reason.")

        return {
            "product_id": product_id,
            "new_quantity": quantity,
            "reason": reason,
        }
