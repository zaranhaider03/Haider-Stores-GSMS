"""Protected module placeholders for not-yet-implemented Phase 4 navigation."""

import streamlit as st

from auth.authentication import StaffSession
from auth.permissions import require_permission


PERMISSION_BY_PAGE = {
    "Products": "products.view",
    "Categories": "categories.manage",
    "Suppliers": "suppliers.manage",
    "Customers": "customers.view",
    "Purchases": "purchases.view",
    "Point of Sale": "sales.manage",
    "Sales History": "sales.view",
    "Inventory": "inventory.view",
    "Reports": "reports.view",
    "User Management": "staff.manage",
}


def render_protected_placeholder(session: StaffSession, page_name: str) -> None:
    if page_name == "Sales History":
        permission = (
            "sales.view_all"
            if session.role in {"admin", "manager"}
            else "sales.view_own"
        )
    else:
        permission = PERMISSION_BY_PAGE.get(page_name)
    if permission is None:
        raise PermissionError("This page is not available.")
    require_permission(session.role, permission)

    st.title(page_name)
    st.info(
        f"{page_name} is approved for your role but is implemented in a later phase."
    )
