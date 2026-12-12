
"""Business reporting and financial summary operations."""

from datetime import date, datetime
from decimal import Decimal
from typing import Any

from auth.authentication import (
    StaffSession,
    get_authenticated_database_client,
)
from auth.permissions import require_permission
from services.master_data_service import DataAccessError


class ReportsService:
    """Retrieve sales and purchase reporting data."""

    def __init__(self, session: StaffSession):
        require_permission(session.role, "reports.view")

        self.session = session
        self.client = get_authenticated_database_client(session)

    @staticmethod
    def _validate_dates(start_date, end_date):
        """Validate the selected reporting period."""

        if start_date > end_date:
            raise ValueError(
                "Start date cannot be after end date."
            )

    def get_sales_report(
        self,
        start_date: str,
        end_date: str,
    ) -> list[dict[str, Any]]:
        """Retrieve completed sales within a date range."""

        try:
            response = (
                self.client.table("orders")
                .select(
                    """
                    order_id,
                    order_date,
                    total_amount,
                    status,
                    customer:customers(customer_name),
                    cashier:users(full_name)
                    """
                )
                .eq("status", "completed")
                .gte("order_date", start_date)
                .lte("order_date", end_date)
                .order("order_date", desc=True)
                .execute()
            )

            return response.data or []

        except Exception as exc:
            raise DataAccessError(
                f"Unable to load sales report: {exc}"
            ) from exc

    def get_purchase_report(
        self,
        start_date: str,
        end_date: str,
    ) -> list[dict[str, Any]]:
        """Retrieve purchases within a date range."""

        try:
            response = (
                self.client.table("purchases")
                .select(
                    """
                    purchase_id,
                    invoice_number,
                    purchase_date,
                    subtotal,
                    discount,
                    total_amount,
                    status,
                    supplier:suppliers(supplier_name),
                    employee:users(full_name)
                    """
                )
                .gte("purchase_date", start_date)
                .lte("purchase_date", end_date)
                .order("purchase_date", desc=True)
                .execute()
            )

            return response.data or []

        except Exception as exc:
            raise DataAccessError(
                f"Unable to load purchase report: {exc}"
            ) from exc

    def get_top_selling_products(
        self,
        start_date: str,
        end_date: str,
    ) -> list[dict[str, Any]]:
        """Calculate product-wise sales quantities and revenue."""

        try:
            response = (
                self.client.table("orders")
                .select(
                    """
                    order_date,
                    order_items(
                        quantity,
                        line_total,
                        product:products(product_name)
                    )
                    """
                )
                .eq("status", "completed")
                .gte("order_date", start_date)
                .lte("order_date", end_date)
                .execute()
            )

            summary = {}

            for order in response.data or []:
                for item in order.get("order_items") or []:
                    product = item.get("product") or {}
                    name = product.get(
                        "product_name", "Unknown"
                    )

                    if name not in summary:
                        summary[name] = {
                            "Product": name,
                            "Quantity Sold": Decimal("0"),
                            "Revenue": Decimal("0"),
                        }

                    summary[name]["Quantity Sold"] += Decimal(
                        str(item["quantity"])
                    )

                    summary[name]["Revenue"] += Decimal(
                        str(item["line_total"])
                    )

            return sorted(
                summary.values(),
                key=lambda item: item["Quantity Sold"],
                reverse=True,
            )

        except Exception as exc:
            raise DataAccessError(
                f"Unable to calculate top-selling products: {exc}"
            ) from exc

    def get_sales_summary(
        self,
        start_date: str,
        end_date: str,
    ) -> dict[str, Any]:
        """Calculate sales total and order count."""

        sales = self.get_sales_report(
            start_date, end_date
        )

        total_sales = sum(
            (
                Decimal(str(row["total_amount"]))
                for row in sales
            ),
            Decimal("0"),
        )

        return {
            "total_orders": len(sales),
            "total_sales": total_sales,
            "average_sale": (
                total_sales / len(sales)
                if sales else Decimal("0")
            ),
        }

    def get_purchase_summary(
        self,
        start_date: str,
        end_date: str,
    ) -> dict[str, Any]:
        """Calculate purchase total and record count."""

        purchases = self.get_purchase_report(
            start_date, end_date
        )

        total_purchases = sum(
            (
                Decimal(str(row["total_amount"]))
                for row in purchases
            ),
            Decimal("0"),
        )

        return {
            "total_purchases": len(purchases),
            "purchase_amount": total_purchases,
        }
