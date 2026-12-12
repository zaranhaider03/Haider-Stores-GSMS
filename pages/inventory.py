
"""Premium Inventory Management Dashboard."""

import html

import streamlit as st

from services.inventory_reports_service import InventoryReportsService
from services.master_data_service import DataAccessError
from auth.permissions import role_has_permission


def _inject_inventory_styles():
    """Apply premium navy and champagne-gold dashboard styling."""

    st.markdown(
        """
        <style>
        /* Main background with subtle gold glow and flowing curves */
        .stApp {
            background:
                radial-gradient(
                    ellipse at 88% 8%,
                    rgba(197, 164, 94, 0.13) 0%,
                    transparent 31%
                ),
                radial-gradient(
                    ellipse at 5% 48%,
                    rgba(56, 104, 151, 0.12) 0%,
                    transparent 35%
                ),
                radial-gradient(
                    ellipse at 85% 88%,
                    rgba(197, 164, 94, 0.09) 0%,
                    transparent 30%
                ),
                linear-gradient(135deg, #071426 0%, #0B1930 55%, #101F35 100%);
            background-attachment: fixed;
        }

        /* Decorative golden curves */
        .stApp::before {
            content: "";
            position: fixed;
            top: -180px;
            right: -170px;
            width: 620px;
            height: 620px;
            border: 1px solid rgba(229, 199, 125, 0.13);
            border-radius: 48% 52% 60% 40%;
            transform: rotate(-28deg);
            box-shadow:
                0 0 35px rgba(229, 199, 125, 0.045),
                inset 0 0 35px rgba(229, 199, 125, 0.025);
            pointer-events: none;
            z-index: 0;
        }

        .stApp::after {
            content: "";
            position: fixed;
            bottom: -300px;
            left: -180px;
            width: 650px;
            height: 650px;
            border: 1px solid rgba(229, 199, 125, 0.10);
            border-radius: 50%;
            transform: rotate(25deg);
            box-shadow:
                0 0 45px rgba(229, 199, 125, 0.035),
                inset 0 0 40px rgba(229, 199, 125, 0.025);
            pointer-events: none;
            z-index: 0;
        }

        .block-container {
            position: relative;
            z-index: 1;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        /* Header */
        .inventory-header {
            position: relative;
            padding: 27px 30px;
            margin-bottom: 25px;
            border: 1px solid rgba(229, 199, 125, 0.24);
            border-radius: 18px;
            background:
                linear-gradient(
                    110deg,
                    rgba(17, 35, 59, 0.97),
                    rgba(10, 25, 44, 0.91)
                );
            box-shadow: 0 12px 35px rgba(0, 0, 0, 0.20);
            overflow: hidden;
        }

        .inventory-header::after {
            content: "";
            position: absolute;
            top: -90px;
            right: -35px;
            width: 260px;
            height: 260px;
            border: 1px solid rgba(229, 199, 125, 0.17);
            border-radius: 50%;
            box-shadow: 0 0 35px rgba(229, 199, 125, 0.08);
        }

        .inventory-eyebrow {
            color: #D9BD7A;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 3px;
            text-transform: uppercase;
            margin-bottom: 9px;
        }

        .inventory-heading {
    color: #F5E9C8 !important;
    font-size: 29px !important;
    font-weight: 800 !important;
    margin: 0;
    letter-spacing: 0.2px;
    text-shadow: 0 2px 12px rgba(229, 199, 125, 0.15);
}

        .inventory-subtitle {
            color: #AAB8C9;
            font-size: 13px;
            margin-top: 8px;
        }

        /* Metric cards */
        .inventory-metric {
            min-height: 125px;
            padding: 19px 18px;
            border: 1px solid rgba(229, 199, 125, 0.19);
            border-radius: 15px;
            background:
                linear-gradient(
                    145deg,
                    rgba(23, 43, 68, 0.96),
                    rgba(10, 26, 46, 0.96)
                );
            box-shadow: 0 8px 22px rgba(0, 0, 0, 0.15);
            position: relative;
            overflow: hidden;
        }

        .inventory-metric::after {
            content: "";
            position: absolute;
            width: 95px;
            height: 95px;
            right: -38px;
            bottom: -45px;
            border: 1px solid rgba(229, 199, 125, 0.17);
            border-radius: 50%;
        }

        .metric-label {
            color: #AAB8C9;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1.1px;
            text-transform: uppercase;
        }

        .metric-value {
    color: #F4E9C9 !important;
    font-size: clamp(19px, 1.5vw, 27px);
    font-weight: 800;
    margin-top: 12px;
    line-height: 1.3;
    overflow-wrap: normal;
    word-break: normal;
}

        .metric-accent {
            width: 35px;
            height: 3px;
            border-radius: 5px;
            background: #D9B96E;
            margin-top: 12px;
            box-shadow: 0 0 10px rgba(217, 185, 110, 0.4);
        }

        /* Section headings */
        .inventory-section {
            color: #E9D49B;
            font-size: 17px;
            font-weight: 750;
            margin: 22px 0 13px 0;
            letter-spacing: 0.2px;
        }

        .inventory-section-note {
            color: #91A2B7;
            font-size: 12px;
            margin-top: -8px;
            margin-bottom: 15px;
        }

        /* Alert panels */
        .inventory-alert {
            padding: 17px 19px;
            border-radius: 14px;
            background: rgba(16, 34, 56, 0.88);
            border: 1px solid rgba(229, 199, 125, 0.18);
            min-height: 85px;
        }

        .alert-title {
            color: #E9D49B;
            font-size: 14px;
            font-weight: 750;
            margin-bottom: 5px;
        }

        .alert-description {
            color: #9EADBF;
            font-size: 12px;
        }

        /* Dataframe and inputs */
        div[data-testid="stDataFrame"] {
            border: 1px solid rgba(229, 199, 125, 0.18);
            border-radius: 12px;
            overflow: hidden;
        }

        div[data-testid="stTextInput"] label,
        div[data-testid="stSelectbox"] label {
            color: #D9C58E !important;
            font-weight: 650 !important;
        }

        div[data-testid="stTextInput"] input {
            background: rgba(12, 28, 48, 0.94) !important;
            color: #F3F0E8 !important;
            border: 1px solid rgba(229, 199, 125, 0.25) !important;
            border-radius: 9px !important;
        }

        div[data-testid="stSelectbox"] > div > div {
            background: rgba(12, 28, 48, 0.94) !important;
            color: #F3F0E8 !important;
            border-color: rgba(229, 199, 125, 0.25) !important;
            border-radius: 9px !important;
        }

        div[data-testid="stAlert"] {
            border-radius: 10px;
        }

        hr {
            border-color: rgba(229, 199, 125, 0.18) !important;
        }

        /* Captions */
        .inventory-caption {
            color: #91A2B7;
            font-size: 12px;
            margin-top: 8px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _metric_card(label, value):
    """Render a premium inventory metric card."""

    st.markdown(
        f"""
        <div class="inventory-metric">
            <div class="metric-label">{html.escape(str(label))}</div>
            <div class="metric-value">{html.escape(str(value))}</div>
            <div class="metric-accent"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_inventory(session):
    """Render inventory dashboard and stock reports."""

    _inject_inventory_styles()

    st.markdown(
        """
        <div class="inventory-header">
            <div class="inventory-eyebrow">HAIDER STORES · MANAGEMENT SYSTEM</div>
            <h1 class="inventory-heading">Inventory Management</h1>
            <div class="inventory-subtitle">
                Monitor product availability, stock health and inventory performance.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    show_purchase_price = role_has_permission(
        session.role, "reports.view"
    )

    try:
        service = InventoryReportsService(session)

        inventory = service.list_inventory()
        low_stock = service.get_low_stock_products()
        out_of_stock = service.get_out_of_stock_products()

    except (DataAccessError, PermissionError) as exc:
        st.error(str(exc))
        return

    except Exception as exc:
        st.error(f"Unable to load inventory: {exc}")
        return

    active_inventory = [
        product for product in inventory
        if product.get("is_active")
    ]

    total_products = len(active_inventory)

    total_units = sum(
        float(product.get("current_stock") or 0)
        for product in active_inventory
    )

    low_stock_count = len(low_stock)
    out_of_stock_count = len(out_of_stock)

    # Inventory valuation remains restricted by existing permission.
    valuation = None

    if show_purchase_price:
        try:
            valuation_data = service.get_stock_valuation()
            valuation = float(
                valuation_data["total_stock_value"]
            )
        except Exception as exc:
            st.warning(f"Stock valuation unavailable: {exc}")

    st.markdown(
        '<div class="inventory-section">Inventory Overview</div>',
        unsafe_allow_html=True,
    )

    if show_purchase_price and valuation is not None:
        metric_columns = st.columns(5)

        metric_values = [
            ("Total Products", f"{total_products:,}"),
            ("Total Stock Units", f"{total_units:,.2f}"),
            ("Low Stock", f"{low_stock_count:,}"),
            ("Out of Stock", f"{out_of_stock_count:,}"),
            ("Stock Valuation", f"Rs. {valuation:,.2f}"),
        ]
    else:
        metric_columns = st.columns(4)

        metric_values = [
            ("Total Products", f"{total_products:,}"),
            ("Total Stock Units", f"{total_units:,.2f}"),
            ("Low Stock", f"{low_stock_count:,}"),
            ("Out of Stock", f"{out_of_stock_count:,}"),
        ]

    for column, (label, value) in zip(metric_columns, metric_values):
        with column:
            _metric_card(label, value)

    # Stock alerts
    st.markdown(
        '<div class="inventory-section">Stock Alerts</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="inventory-section-note">
            Products that need attention based on their current stock levels.
        </div>
        """,
        unsafe_allow_html=True,
    )

    alert_col1, alert_col2 = st.columns(2)

    with alert_col1:
        st.markdown(
            """
            <div class="inventory-alert">
                <div class="alert-title">⚠️ Low Stock Products</div>
                <div class="alert-description">
                    Products approaching or reaching their minimum stock level.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if low_stock:
            st.dataframe(
                [
                    {
                        "Product": p["product_name"],
                        "Current Stock": p["current_stock"],
                        "Minimum Stock": p["min_stock_level"],
                    }
                    for p in low_stock
                ],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.success("No low-stock products. Stock levels look healthy.")

    with alert_col2:
        st.markdown(
            """
            <div class="inventory-alert">
                <div class="alert-title">🔴 Out of Stock Products</div>
                <div class="alert-description">
                    Products currently unavailable in your store.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if out_of_stock:
            st.dataframe(
                [
                    {
                        "Product": p["product_name"],
                        "Current Stock": p["current_stock"],
                    }
                    for p in out_of_stock
                ],
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.success("No out-of-stock products.")

    # Complete inventory
    st.markdown(
        '<div class="inventory-section">Complete Inventory</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="inventory-section-note">
            Search, filter and review all active products in your store.
        </div>
        """,
        unsafe_allow_html=True,
    )

    search_col, category_col = st.columns([1.5, 1])

    with search_col:
        search = st.text_input(
            "Search Product",
            placeholder="Search by product name or barcode...",
        )

    categories = sorted({
        (p.get("category") or {}).get(
            "category_name", "Uncategorized"
        )
        for p in active_inventory
    })

    with category_col:
        selected_category = st.selectbox(
            "Filter by Category",
            ["All Categories"] + categories,
        )

    filtered_products = active_inventory

    if search.strip():
        search_text = search.strip().lower()

        filtered_products = [
            p for p in filtered_products
            if search_text in str(
                p.get("product_name", "")
            ).lower()
            or search_text in str(
                p.get("barcode") or ""
            ).lower()
        ]

    if selected_category != "All Categories":
        filtered_products = [
            p for p in filtered_products
            if (p.get("category") or {}).get(
                "category_name", "Uncategorized"
            ) == selected_category
        ]

    inventory_rows = []

    for product in filtered_products:
        category = product.get("category") or {}
        stock = float(product.get("current_stock") or 0)
        minimum = float(product.get("min_stock_level") or 0)

        if stock <= 0:
            status = "Out of Stock"
        elif stock <= minimum:
            status = "Low Stock"
        else:
            status = "In Stock"

        row = {
            "Product ID": product["product_id"],
            "Product Name": product["product_name"],
            "Category": category.get(
                "category_name", "Uncategorized"
            ),
            "Barcode": product.get("barcode") or "-",
            "Selling Price": float(product["selling_price"]),
            "Current Stock": stock,
            "Minimum Stock": minimum,
            "Status": status,
        }

        if show_purchase_price:
            row["Purchase Price"] = float(
                product["purchase_price"]
            )

        inventory_rows.append(row)

    if inventory_rows:
        st.dataframe(
            inventory_rows,
            use_container_width=True,
            hide_index=True,
        )

        st.markdown(
            f"""
            <div class="inventory-caption">
                Showing {len(inventory_rows):,} of
                {total_products:,} active products.
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.info(
            "No products match your search or selected category."
        )
