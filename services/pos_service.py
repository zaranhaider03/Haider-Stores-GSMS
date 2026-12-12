
"""Point of Sale database operations."""

from decimal import Decimal, InvalidOperation
from typing import Any

from auth.authentication import (
    StaffSession,
    get_authenticated_database_client,
)
from auth.permissions import require_permission
from services.master_data_service import DataAccessError


class POSService:
    """Handle authenticated POS operations."""

    def __init__(self, session: StaffSession):
        require_permission(session.role, "sales.manage")
        self.client = get_authenticated_database_client(session)
        self.session = session

    def list_products(self, search: str = "") -> list[dict[str, Any]]:
        """Return active products with their current stock."""

        try:
            query = (
                self.client.table("products")
                .select(
                    "product_id, product_name, barcode, selling_price, current_stock"
                )
                .eq("is_active", True)
                .order("product_name")
            )

            if search.strip():
                query = query.ilike("product_name", f"%{search.strip()}%")

            response = query.execute()
            return response.data or []

        except Exception as exc:
            raise DataAccessError("Unable to load products.") from exc

    def list_customers(self) -> list[dict[str, Any]]:
        """Return active customers for the POS customer selector."""

        try:
            response = (
                self.client.table("customers")
                .select("customer_id, customer_name, phone")
                .eq("is_active", True)
                .order("customer_name")
                .execute()
            )
            return response.data or []

        except Exception as exc:
            raise DataAccessError("Unable to load customers.") from exc

    @staticmethod
    def validate_cart(cart: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Validate cart items before submitting a sale."""

        if not cart:
            raise ValueError("Your cart is empty.")

        validated_items = []
        seen_products = set()

        for item in cart:
            try:
                product_id = int(item["product_id"])
                quantity = Decimal(str(item["quantity"]))
            except (KeyError, TypeError, ValueError, InvalidOperation) as exc:
                raise ValueError("Invalid product or quantity in cart.") from exc

            if product_id <= 0:
                raise ValueError("Invalid product ID.")

            if product_id in seen_products:
                raise ValueError("A product appears more than once in the cart.")

            if not quantity.is_finite() or quantity <= 0:
                raise ValueError("Product quantity must be greater than zero.")

            seen_products.add(product_id)

            validated_items.append(
                {
                    "product_id": product_id,
                    "quantity": float(quantity),
                }
            )

        return validated_items

    def complete_sale(
        self,
        customer_id: int,
        cart: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """Submit a sale through the atomic PostgreSQL RPC function."""

        if customer_id <= 0:
            raise ValueError("Please select a valid customer.")

        items = self.validate_cart(cart)

        try:
            response = self.client.rpc(
                "complete_pos_sale",
                {
                    "p_customer_id": customer_id,
                    "p_items": items,
                },
            ).execute()

            result = response.data

            if isinstance(result, list):
                result = result[0] if result else None

            if not isinstance(result, dict):
                raise DataAccessError(
                    "The database returned an unexpected sale response."
                )

            return result

        except DataAccessError:
            raise
        except Exception as exc:
            raise DataAccessError(
                "Unable to complete sale. Please check stock and try again."
            ) from exc
