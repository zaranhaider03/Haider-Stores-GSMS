
"""Premium Purchase Management Frontend."""

import html
import streamlit as st

from services.purchase_service import PurchaseService


def _inject_purchase_styles():
    """Apply premium navy and champagne-gold styling."""

    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(
                    ellipse at 88% 8%,
                    rgba(197, 164, 94, 0.13),
                    transparent 32%
                ),
                radial-gradient(
                    ellipse at 5% 60%,
                    rgba(56, 104, 151, 0.12),
                    transparent 35%
                ),
                linear-gradient(
                    135deg,
                    #071426 0%,
                    #0B1930 55%,
                    #101F35 100%
                );
            background-attachment: fixed;
        }

        .stApp::before {
            content: "";
            position: fixed;
            top: -190px;
            right: -160px;
            width: 620px;
            height: 620px;
            border: 1px solid rgba(229, 199, 125, 0.13);
            border-radius: 48% 52% 60% 40%;
            transform: rotate(-28deg);
            box-shadow: 0 0 40px rgba(229, 199, 125, 0.05);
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
            pointer-events: none;
            z-index: 0;
        }

        .block-container {
            position: relative;
            z-index: 1;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        .purchase-header {
            position: relative;
            padding: 28px 30px;
            margin-bottom: 25px;
            border: 1px solid rgba(229, 199, 125, 0.25);
            border-radius: 18px;
            background: linear-gradient(
                110deg,
                rgba(17, 35, 59, 0.98),
                rgba(10, 25, 44, 0.94)
            );
            box-shadow: 0 12px 35px rgba(0, 0, 0, 0.20);
            overflow: hidden;
        }

        .purchase-header::after {
            content: "";
            position: absolute;
            top: -90px;
            right: -35px;
            width: 260px;
            height: 260px;
            border: 1px solid rgba(229, 199, 125, 0.18);
            border-radius: 50%;
            box-shadow: 0 0 35px rgba(229, 199, 125, 0.08);
        }

        .purchase-eyebrow {
            color: #D9BD7A;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 3px;
            margin-bottom: 9px;
        }

        .purchase-heading {
            color: #F5E9C8 !important;
            font-size: 29px !important;
            font-weight: 800 !important;
            margin: 0 !important;
        }

        .purchase-subtitle {
            color: #AAB8C9;
            font-size: 13px;
            margin-top: 8px;
        }

        .purchase-section {
            color: #E9D49B;
            font-size: 18px;
            font-weight: 750;
            margin: 25px 0 13px 0;
        }

        .purchase-section-note {
            color: #91A2B7;
            font-size: 12px;
            margin-top: -8px;
            margin-bottom: 15px;
        }

        .purchase-panel {
            padding: 17px 19px;
            border-radius: 14px;
            background: rgba(16, 34, 56, 0.88);
            border: 1px solid rgba(229, 199, 125, 0.19);
            margin-bottom: 12px;
        }

        .purchase-panel-title {
            color: #E9D49B;
            font-size: 14px;
            font-weight: 750;
            margin-bottom: 5px;
        }

        .purchase-panel-description {
            color: #9EADBF;
            font-size: 12px;
        }

        .purchase-summary-card {
            min-height: 105px;
            padding: 17px;
            border: 1px solid rgba(229, 199, 125, 0.20);
            border-radius: 14px;
            background: linear-gradient(
                145deg,
                rgba(23, 43, 68, 0.97),
                rgba(10, 26, 46, 0.97)
            );
            box-shadow: 0 8px 22px rgba(0, 0, 0, 0.14);
        }

        .purchase-summary-label {
            color: #AAB8C9;
            font-size: 11px;
            font-weight: 700;
            letter-spacing: 1px;
            text-transform: uppercase;
        }

        .purchase-summary-value {
            color: #F4E9C9;
            font-size: 22px;
            font-weight: 800;
            margin-top: 12px;
            overflow-wrap: anywhere;
        }

        .purchase-total-card {
            border-color: rgba(229, 199, 125, 0.45);
            background: linear-gradient(
                145deg,
                rgba(46, 48, 48, 0.95),
                rgba(18, 35, 53, 0.98)
            );
        }

        div[data-testid="stTextInput"] label,
        div[data-testid="stSelectbox"] label,
        div[data-testid="stNumberInput"] label {
            color: #D9C58E !important;
            font-weight: 650 !important;
        }

        div[data-testid="stTextInput"] input,
        div[data-testid="stNumberInput"] input {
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

        div[data-testid="stDataFrame"] {
            border: 1px solid rgba(229, 199, 125, 0.20);
            border-radius: 12px;
            overflow: hidden;
        }

        div[data-testid="stButton"] button {
            border-radius: 9px;
            font-weight: 700;
            min-height: 42px;
            transition: all 0.2s ease;
        }

        div[data-testid="stButton"] button[kind="primary"] {
            background: linear-gradient(
                110deg,
                #E8CD8B,
                #C49B4E
            );
            color: #101D2D;
            border: 1px solid #E8CD8B;
        }

        div[data-testid="stButton"] button[kind="primary"]:hover {
            background: #F1DDA9;
            border-color: #F1DDA9;
            color: #071426;
        }

        div[data-testid="stButton"] button[kind="secondary"] {
            background: rgba(17, 37, 60, 0.95);
            color: #E9D49B;
            border: 1px solid rgba(229, 199, 125, 0.35);
        }

        div[data-testid="stButton"] button[kind="secondary"]:hover {
            border-color: #E9D49B;
            color: #FFFFFF;
        }

        hr {
            border-color: rgba(229, 199, 125, 0.18) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _summary_card(label, value, total=False):
    """Render purchase amount summary."""

    extra_class = " purchase-total-card" if total else ""

    st.markdown(
        f"""
        <div class="purchase-summary-card{extra_class}">
            <div class="purchase-summary-label">
                {html.escape(str(label))}
            </div>
            <div class="purchase-summary-value">
                {html.escape(str(value))}
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_purchases(session):
    """Render purchase management dashboard."""

    _inject_purchase_styles()

    st.markdown(
        """
        <div class="purchase-header">
            <div class="purchase-eyebrow">
                HAIDER STORES · MANAGEMENT SYSTEM
            </div>
            <h1 class="purchase-heading">
                Purchase Management
            </h1>
            <div class="purchase-subtitle">
                Manage supplier purchases, record incoming products
                and monitor your purchase history.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        service = PurchaseService(session)
        suppliers = service.list_suppliers()
        products = service.list_products()

    except Exception as exc:
        st.error(f"Unable to load purchase data: {exc}")
        return

    if not suppliers:
        st.warning("No active suppliers found. Add a supplier first.")
        return

    if not products:
        st.warning("No active products found. Add a product first.")
        return

    suppliers_by_id = {
        int(s["supplier_id"]): s for s in suppliers
    }

    products_by_id = {
        int(p["product_id"]): p for p in products
    }

    if "purchase_cart" not in st.session_state:
        st.session_state.purchase_cart = []

    # Create purchase
    st.markdown(
        '<div class="purchase-section">01 · Purchase Information</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="purchase-section-note">'
        'Select the supplier and enter the purchase reference details.'
        '</div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        supplier_id = st.selectbox(
            "Select Supplier",
            options=list(suppliers_by_id.keys()),
            format_func=lambda sid: suppliers_by_id[sid]["supplier_name"],
        )

        col1, col2 = st.columns(2)

        with col1:
            invoice_number = st.text_input(
                "Invoice Number (Optional)",
                placeholder="Enter supplier invoice number",
            )

        with col2:
            notes = st.text_input(
                "Purchase Notes (Optional)",
                placeholder="Add any purchase notes",
            )

    # Product selection
    st.markdown(
        '<div class="purchase-section">02 · Add Products</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="purchase-section-note">'
        'Choose products, set quantities and enter their purchase costs.'
        '</div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        product_id = st.selectbox(
            "Select Product",
            options=list(products_by_id.keys()),
            format_func=lambda pid: (
                f'{products_by_id[pid]["product_name"]} '
                f'(Current Stock: {products_by_id[pid]["current_stock"]})'
            ),
        )

        selected_product = products_by_id[product_id]

        col1, col2 = st.columns(2)

        with col1:
            quantity = st.number_input(
                "Purchase Quantity",
                min_value=0.01,
                value=1.0,
                step=1.0,
                key="purchase_quantity",
            )

        with col2:
            unit_cost = st.number_input(
                "Unit Purchase Cost (Rs.)",
                min_value=0.0,
                value=float(selected_product["purchase_price"]),
                step=1.0,
                key=f"purchase_cost_{product_id}",
            )

        if st.button(
            "＋ Add Product to Purchase",
            use_container_width=True,
        ):
            existing = next(
                (
                    item for item in st.session_state.purchase_cart
                    if int(item["product_id"]) == product_id
                ),
                None,
            )

            if existing:
                st.error(
                    "This product is already in the purchase cart."
                )
            else:
                st.session_state.purchase_cart.append({
                    "product_id": product_id,
                    "quantity": quantity,
                    "unit_cost": unit_cost,
                })
                st.success("Product added to purchase cart.")
                st.rerun()

    # Purchase cart
    st.markdown(
        '<div class="purchase-section">03 · Purchase Cart</div>',
        unsafe_allow_html=True,
    )

    cart = st.session_state.purchase_cart

    if not cart:
        st.info(
            "Your purchase cart is empty. Add products to start a purchase."
        )

    else:
        cart_rows = []
        subtotal = 0.0

        for item in cart:
            product = products_by_id.get(int(item["product_id"]))

            if product is None:
                continue

            line_total = (
                float(item["quantity"]) * float(item["unit_cost"])
            )
            subtotal += line_total

            cart_rows.append({
                "Product": product["product_name"],
                "Quantity": item["quantity"],
                "Unit Cost (Rs.)": item["unit_cost"],
                "Line Total (Rs.)": round(line_total, 2),
            })

        if cart_rows:
            st.dataframe(
                cart_rows,
                use_container_width=True,
                hide_index=True,
            )

            discount = st.number_input(
                "Purchase Discount (Rs.)",
                min_value=0.0,
                max_value=float(subtotal),
                value=0.0,
                step=1.0,
            )

            total = subtotal - discount

            st.markdown(
                '<div class="purchase-section">Purchase Summary</div>',
                unsafe_allow_html=True,
            )

            col1, col2, col3 = st.columns(3)

            with col1:
                _summary_card(
                    "Subtotal",
                    f"Rs. {subtotal:,.2f}",
                )

            with col2:
                _summary_card(
                    "Discount",
                    f"Rs. {discount:,.2f}",
                )

            with col3:
                _summary_card(
                    "Grand Total",
                    f"Rs. {total:,.2f}",
                    total=True,
                )

            st.markdown("")

            col1, col2 = st.columns(2)

            with col1:
                if st.button(
                    "✓ Save Purchase",
                    type="primary",
                    use_container_width=True,
                ):
                    try:
                        result = service.create_purchase(
                            supplier_id=supplier_id,
                            items=cart,
                            discount=discount,
                            invoice_number=invoice_number.strip() or None,
                            notes=notes.strip() or None,
                        )

                        st.session_state.purchase_cart = []

                        st.success(
                            f"Purchase #{result['purchase_id']} "
                            "saved successfully!"
                        )

                        st.write("Purchase Details:", result)
                        st.rerun()

                    except Exception as exc:
                        st.error(
                            f"Purchase could not be saved: {exc}"
                        )

            with col2:
                if st.button(
                    "Clear Cart",
                    use_container_width=True,
                ):
                    st.session_state.purchase_cart = []
                    st.rerun()

    # Purchase history
    st.markdown(
        '<div class="purchase-section">04 · Recent Purchase History</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="purchase-section-note">'
        'Review previously recorded supplier purchases.'
        '</div>',
        unsafe_allow_html=True,
    )

    try:
        purchases = service.list_purchases()

        if purchases:
            st.dataframe(
                purchases,
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("No purchase records found.")

    except Exception as exc:
        st.error(f"Unable to load purchase history: {exc}")
