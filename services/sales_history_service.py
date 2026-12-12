
"""Sales history database operations."""

from typing import Any

from auth.authentication import (
    StaffSession,
    get_authenticated_database_client,
)
from auth.permissions import require_permission
from services.master_data_service import DataAccessError


class SalesHistoryService:
    """Retrieve sales records according to staff permissions."""

    def __init__(self, session: StaffSession):
        self.session = session
        self.client = get_authenticated_database_client(session)

        if session.role == "cashier":
            require_permission(session.role, "sales.view_own")
        else:
            require_permission(session.role, "sales.view_all")

    def list_sales(
        self,
        search_order_id: str = "",
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        """Return recent sales visible to the authenticated staff member."""

        if limit < 1 or limit > 500:
            raise ValueError("Limit must be between 1 and 500.")

        try:
            query = (
                self.client.table("orders")
                .select(
                    """
                    order_id,
                    customer_id,
                    user_id,
                    order_date,
                    status,
                    total_amount,
                    customer:customers(customer_name),
                    cashier:users(full_name)
                    """
                )
                .order("order_date", desc=True)
                .limit(limit)
            )

            if self.session.role == "cashier":
                query = query.eq("user_id", self.session.user_id)

            if search_order_id.strip():
                if not search_order_id.strip().isdigit():
                    return []

                query = query.eq(
                    "order_id",
                    int(search_order_id.strip())
                )

            response = query.execute()
            return response.data or []

        except Exception as exc:
            raise DataAccessError(
                "Unable to load sales history."
            ) from exc

    def get_sale_details(self, order_id: int) -> dict[str, Any]:
        """Return an order and its associated line items."""

        if order_id <= 0:
            raise ValueError("Invalid order ID.")

        try:
            order_response = (
                self.client.table("orders")
                .select(
                    """
                    order_id,
                    customer_id,
                    user_id,
                    order_date,
                    status,
                    total_amount,
                    customer:customers(customer_name),
                    cashier:users(full_name)
                    """
                )
                .eq("order_id", order_id)
                .maybe_single()
                .execute()
            )

            order = order_response.data

            if not order:
                raise ValueError(
                    "Sale not found or access denied."
                )

            items_response = (
                self.client.table("order_items")
                .select(
                    """
                    order_item_id,
                    order_id,
                    product_id,
                    quantity,
                    unit_price,
                    line_total,
                    product:products(product_name)
                    """
                )
                .eq("order_id", order_id)
                .execute()
            )

            return {
                "order": order,
                "items": items_response.data or [],
            }

        except ValueError:
            raise

        except Exception as exc:
            raise DataAccessError(
                "Unable to load sale details."
            ) from exc
    