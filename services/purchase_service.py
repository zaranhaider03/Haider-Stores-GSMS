
"""Purchase management database operations."""

from decimal import Decimal, InvalidOperation
from typing import Any

from auth.authentication import (
    StaffSession,
    get_authenticated_database_client,
)
from auth.permissions import require_permission
from services.master_data_service import DataAccessError


class PurchaseService:
    """Handle supplier purchases and purchase records."""

    def __init__(self, session: StaffSession):
        require_permission(session.role, "purchases.manage")
        self.client = get_authenticated_database_client(session)
        self.session = session

    def list_suppliers(self) -> list[dict[str, Any]]:
        try:
            response = (
                self.client.table("suppliers")
                .select("supplier_id, supplier_name, phone")
                .eq("is_active", True)
                .order("supplier_name")
                .execute()
            )
            return response.data or []

        except Exception as exc:
            raise DataAccessError("Unable to load suppliers.") from exc

    def list_products(self) -> list[dict[str, Any]]:
        try:
            response = self.client.rpc(
                "get_staff_products",
                {}
            ).execute()

            products = response.data or []

            return [
                product
                for product in products
                if product["is_active"] is True
            ]

        except Exception as exc:
            raise DataAccessError("Unable to load products.") from exc

    def list_purchases(self, limit: int = 100) -> list[dict[str, Any]]:
        try:
            response = (
                self.client.table("purchases")
                .select(
                    "purchase_id, supplier_id, user_id, invoice_number, "
                    "purchase_date, subtotal, discount, total_amount, "
                    "status, notes"
                )
                .order("purchase_date", desc=True)
                .limit(limit)
                .execute()
            )
            return response.data or []

        except Exception as exc:
            raise DataAccessError("Unable to load purchase history.") from exc

    @staticmethod
    def validate_items(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        if not items:
            raise ValueError("Purchase must contain at least one product.")

        validated = []
        seen_products = set()

        for item in items:
            try:
                product_id = int(item["product_id"])
                quantity = Decimal(str(item["quantity"]))
                unit_cost = Decimal(str(item["unit_cost"]))

            except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
                raise ValueError("Invalid purchase item.") from exc

            if product_id <= 0:
                raise ValueError("Invalid product.")

            if product_id in seen_products:
                raise ValueError("Duplicate products are not allowed.")

            if (
                not quantity.is_finite()
                or not unit_cost.is_finite()
                or quantity <= 0
                or unit_cost < 0
            ):
                raise ValueError("Invalid quantity or purchase cost.")

            seen_products.add(product_id)

            validated.append(
                {
                    "product_id": product_id,
                    "quantity": float(quantity),
                    "unit_cost": float(unit_cost),
                }
            )

        return validated

    def create_purchase(
        self,
        supplier_id: int,
        items: list[dict[str, Any]],
        discount: float = 0,
        invoice_number: str | None = None,
        notes: str | None = None,
    ) -> dict[str, Any]:

        if supplier_id <= 0:
            raise ValueError("Please select a valid supplier.")

        validated_items = self.validate_items(items)

        try:
            discount_amount = Decimal(str(discount))

        except (InvalidOperation, TypeError, ValueError) as exc:
            raise ValueError("Invalid discount.") from exc

        if not discount_amount.is_finite() or discount_amount < 0:
            raise ValueError("Discount cannot be negative.")

        subtotal = sum(
            Decimal(str(item["quantity"]))
            * Decimal(str(item["unit_cost"]))
            for item in validated_items
        )

        if discount_amount > subtotal:
            raise ValueError("Discount cannot exceed subtotal.")

        try:
            response = self.client.rpc(
                "create_purchase",
                {
                    "p_supplier_id": supplier_id,
                    "p_items": validated_items,
                    "p_discount": float(discount_amount),
                    "p_invoice_number": invoice_number,
                    "p_notes": notes,
                },
            ).execute()

            result = response.data

            if isinstance(result, list):
                result = result[0] if result else None

            if not isinstance(result, dict):
                raise DataAccessError(
                    "Database returned an unexpected purchase response."
                )

            return result

        except DataAccessError:
            raise

        except Exception as exc:
            raise DataAccessError(
                "Unable to save purchase. Please check permissions and try again."
            ) from exc
