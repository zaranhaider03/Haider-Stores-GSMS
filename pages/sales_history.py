
"""Premium Sales History page for HAIDER STORES."""

import html
import streamlit as st
import streamlit.components.v1 as components

from services.sales_history_service import SalesHistoryService


def escape(value):
    """Safely format values for HTML."""
    return html.escape(str(value if value is not None else ""))


def _money(value):
    return f"Rs. {float(value or 0):,.2f}"


def _logo_svg():
    """Create a simple professional HS shopping-bag logo."""
    return """
    <svg width="105" height="105" viewBox="0 0 120 120"
         xmlns="http://www.w3.org/2000/svg">
        <defs>
            <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1">
                <stop offset="0%" stop-color="#F4D58A"/>
                <stop offset="100%" stop-color="#B78B35"/>
            </linearGradient>
        </defs>
        <path d="M35 42 V30 C35 15 45 8 60 8
                 C75 8 85 15 85 30 V42"
              fill="none" stroke="url(#gold)" stroke-width="7"
              stroke-linecap="round"/>
        <path d="M24 40 Q20 40 18 49 L10 103
                 Q9 112 19 112 H101 Q111 112 110 103
                 L102 49 Q100 40 96 40 Z"
              fill="#10243C" stroke="url(#gold)" stroke-width="4"/>
        <text x="60" y="87" text-anchor="middle"
              font-family="Georgia,serif" font-size="39"
              font-weight="bold" fill="url(#gold)">HS</text>
    </svg>
    """


def _apply_sales_styles():
    """Apply premium navy and champagne gold theme."""

    st.markdown(
        """
        <style>
         
.stApp {
    background:
        radial-gradient(
            ellipse at 90% 5%,
            rgba(196,164,94,0.13),
            transparent 35%
        ),
        radial-gradient(
            ellipse at 5% 95%,
            rgba(196,164,94,0.10),
            transparent 32%
        ),
        linear-gradient(135deg, #071426, #0B1B30 55%, #071426);
    color: #EAF0F8;
}
/* Keep page content above decorative graphics */
[data-testid="stMainBlockContainer"] {
            max-width: 1500px;
            padding-top: 1.5rem;
            padding-bottom: 3rem;
        }

        [data-testid="stSidebar"] {
            background: #0B1930;
        }

        h1, h2, h3 {
            color: #F4F0E6 !important;
        }

        .sales-hero {
            background: linear-gradient(120deg, #142C49, #09182C);
            border: 1px solid #B99A55;
            border-radius: 18px;
            padding: 25px 28px;
            margin-bottom: 22px;
            box-shadow: 0 8px 25px rgba(0,0,0,.25);
        }

        .sales-title {
            color: #E5C77D;
            font-size: 30px;
            font-weight: 800;
            letter-spacing: .7px;
        }

        .sales-subtitle {
            color: #B8C6D9;
            font-size: 14px;
            margin-top: 7px;
        }

        .sales-section {
            color: #E5C77D;
            font-size: 19px;
            font-weight: 750;
            margin: 12px 0 14px;
        }

        .sales-card {
            background: linear-gradient(145deg, #142B46, #0C1B30);
            border: 1px solid #344B65;
            border-radius: 14px;
            padding: 17px;
            min-height: 105px;
        }

        .sales-card-label {
            color: #AFC0D4;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .sales-card-value {
            color: #E8CB83;
            font-size: 23px;
            font-weight: 800;
            margin-top: 10px;
        }

        .sales-info {
            background: #10243C;
            border: 1px solid #344B65;
            border-radius: 13px;
            padding: 17px;
            margin: 10px 0;
        }

        .sales-tip {
            background: linear-gradient(120deg, #172B43, #0C1B30);
            border: 1px solid #B99A55;
            border-radius: 13px;
            padding: 16px 19px;
            color: #D6C9A6;
            margin-top: 20px;
        }

        div.stButton > button {
            border-radius: 9px;
            border: 1px solid #B99A55;
            background: linear-gradient(120deg, #C4A45E, #E4C77F);
            color: #101C2C;
            font-weight: 750;
            transition: .2s ease;
        }

        div.stButton > button:hover {
            border-color: #F2D995;
            background: #F0D58E;
            color: #071426;
            box-shadow: 0 0 14px rgba(220,185,105,.25);
        }

        div[data-baseweb="input"] > div {
            background: #10243C;
            border: 1px solid #B99A55;
            border-radius: 9px;
        }

        [data-testid="stTextInput"] input {
            color: #F1F4F8 !important;
        }

        [data-testid="stTextInput"] input::placeholder {
            color: #AFC0D4 !important;
            opacity: 1;
        }

        [data-testid="stWidgetLabel"] p {
            color: #D6C9A6 !important;
        }

        [data-testid="stMetric"] {
            background: #10243C;
            border: 1px solid #344B65;
            border-radius: 12px;
            padding: 14px;
        }

        [data-testid="stMetricLabel"] {
            color: #B6C5D8 !important;
        }

        [data-testid="stMetricValue"] {
            color: #E5C77D !important;
        }

        [data-testid="stExpander"] {
            background: #10243C;
            border: 1px solid #344B65;
            border-radius: 12px;
        }

        [data-testid="stDataFrame"] {
            border: 1px solid #344B65;
            border-radius: 12px;
        }

        [data-testid="stHeader"] {
            background: #071426 !important;
        }

        hr {
            border-color: #31445C !important;
        }
</style>
        """,
        unsafe_allow_html=True,
    )


def build_receipt_html(sale, items, receipt_format):
    """Build branded Thermal or A4 sales receipt."""

    order_id = sale["order_id"]
    order_date = sale["order_date"]
    total_amount = float(sale["total_amount"])
    status = sale["status"]

    customer = sale.get("customer") or {}
    cashier = sale.get("cashier") or {}

    customer_name = escape(
        customer.get("customer_name", "Walk-in Customer")
    )
    cashier_name = escape(
        cashier.get("full_name", "Not available")
    )

    logo = _logo_svg()

    product_rows = ""

    for item in items:
        product = item.get("product") or {}
        product_name = escape(
            product.get("product_name", "Not available")
        )

        quantity = float(item["quantity"])
        unit_price = float(item["unit_price"])
        line_total = float(item["line_total"])

        product_rows += f"""
        <tr>
            <td>{product_name}</td>
            <td>{quantity:g}</td>
            <td>Rs. {unit_price:,.2f}</td>
            <td>Rs. {line_total:,.2f}</td>
        </tr>
        """

    if receipt_format == "thermal":
        page_style = """
        @page {
            size: 80mm auto;
            margin: 4mm;
        }

        body {
            width: 72mm;
            margin: auto;
            font-family: Arial, sans-serif;
            font-size: 10px;
        }

        .receipt {
            width: 100%;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 9px;
        }

        th, td {
            padding: 5px 2px;
            text-align: left;
            border-bottom: 1px dashed #777;
        }

        .logo svg {
            width: 65px;
            height: 65px;
        }

        .store-name {
            font-size: 19px;
        }

        .total {
            font-size: 16px;
        }
        """

    else:
        page_style = """
        @page {
            size: A4;
            margin: 18mm;
        }

        body {
            width: 100%;
            margin: auto;
            font-family: Arial, sans-serif;
            font-size: 14px;
        }

        .receipt {
            max-width: 750px;
            margin: auto;
            padding: 25px;
            border: 1px solid #ddd;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 25px;
        }

        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #ddd;
        }

        th {
            background: #10243C;
            color: white;
        }

        .logo svg {
            width: 100px;
            height: 100px;
        }

        .store-name {
            font-size: 29px;
        }

        .total {
            font-size: 23px;
        }
        """

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>HAIDER STORES - Receipt #{order_id}</title>

        <style>
            {page_style}

            * {{
                box-sizing: border-box;
            }}

            body {{
                color: #222;
                background: white;
            }}

            .receipt {{
                background: white;
            }}

            .header {{
                text-align: center;
                margin-bottom: 18px;
            }}

            .logo {{
                margin-bottom: 5px;
            }}

            .store-name {{
                color: #10243C;
                font-family: Georgia, serif;
                font-weight: bold;
                margin: 3px 0;
            }}

            .tagline {{
                color: #80652F;
                font-size: 11px;
                font-weight: bold;
            }}

            .receipt-title {{
                color: #10243C;
                border-top: 2px solid #C4A45E;
                border-bottom: 2px solid #C4A45E;
                padding: 9px 0;
                margin-top: 15px;
                letter-spacing: 1px;
            }}

            .details {{
                line-height: 1.9;
                margin: 16px 0;
            }}

            .total-section {{
                text-align: right;
                margin-top: 20px;
                border-top: 2px solid #C4A45E;
                padding-top: 12px;
            }}

            .total {{
                color: #10243C;
                font-weight: bold;
            }}

            .footer {{
                text-align: center;
                margin-top: 30px;
                font-size: 11px;
            }}

            .print-button {{
                display: block;
                margin: 20px auto;
                padding: 12px 25px;
                background: #10243C;
                color: white;
                border: none;
                border-radius: 6px;
                cursor: pointer;
                font-size: 14px;
            }}

            @media print {{
                .print-button {{
                    display: none !important;
                }}

                body {{
                    -webkit-print-color-adjust: exact;
                    print-color-adjust: exact;
                }}
            }}
        </style>
    </head>

    <body>
        <div class="receipt">

            <div class="header">
                <div class="logo">{logo}</div>
                <div class="store-name">HAIDER STORES</div>
                <div class="tagline">
                    Quality • Trust • Convenience
                </div>
                <h3 class="receipt-title">SALES RECEIPT</h3>
                <strong>Invoice #{order_id}</strong>
            </div>

            <div class="details">
                <strong>Date:</strong> {escape(order_date)}<br>
                <strong>Customer:</strong> {customer_name}<br>
                <strong>Cashier:</strong> {cashier_name}<br>
                <strong>Status:</strong> {escape(status)}
            </div>

            <table>
                <thead>
                    <tr>
                        <th>Product</th>
                        <th>Qty</th>
                        <th>Price</th>
                        <th>Total</th>
                    </tr>
                </thead>
                <tbody>
                    {product_rows}
                </tbody>
            </table>

            <div class="total-section">
                <div class="total">
                    Grand Total: Rs. {total_amount:,.2f}
                </div>
            </div>

            <div class="footer">
                <h3>Thank You for Shopping!</h3>
                <p>Quality • Trust • Convenience</p>
                <strong>HAIDER STORES</strong>
                <p>Please Visit Again.</p>
            </div>

            <button class="print-button" onclick="window.print()">
                Print Receipt
            </button>

        </div>
    </body>
    </html>
    """


def render_sales_history(session):
    """Render premium Sales History interface."""

    _apply_sales_styles()

    st.markdown(
        """
        <div class="sales-hero">
            <div class="sales-title">HAIDER STORES | SALES HISTORY</div>
            <div class="sales-subtitle">
                Manage transactions, review invoices and print receipts.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    try:
        service = SalesHistoryService(session)
    except Exception as exc:
        st.error(f"Unable to access sales history: {exc}")
        return

    search_order_id = st.text_input(
        "Search by Invoice / Order ID",
        placeholder="Enter an order ID...",
        key="sales_history_search",
    )

    try:
        sales = service.list_sales(
            search_order_id=search_order_id,
            limit=100,
        )
    except Exception as exc:
        st.error(f"Unable to load sales: {exc}")
        return

    if not sales:
        st.info("No sales records found.")
        return

    total_revenue = sum(
        float(sale.get("total_amount", 0) or 0)
        for sale in sales
    )

    unique_customers = len({
        (sale.get("customer") or {}).get("customer_name")
        for sale in sales
        if (sale.get("customer") or {}).get("customer_name")
    })

    average_sale = total_revenue / len(sales) if sales else 0

    st.markdown(
        '<div class="sales-section">Sales Overview</div>',
        unsafe_allow_html=True,
    )

    col1, col2, col3, col4 = st.columns(4)

    metrics = [
        ("Loaded Sales", str(len(sales))),
        ("Revenue (Loaded Records)", _money(total_revenue)),
        ("Unique Customers", str(unique_customers)),
        ("Average Sale", _money(average_sale)),
    ]

    for column, (label, value) in zip(
        [col1, col2, col3, col4], metrics
    ):
        with column:
            st.markdown(
                f"""
                <div class="sales-card">
                    <div class="sales-card-label">{label}</div>
                    <div class="sales-card-value">{value}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.divider()

    st.markdown(
        '<div class="sales-section">Recent Transactions</div>',
        unsafe_allow_html=True,
    )

    st.caption(
        "Showing the latest records returned by the sales history service."
    )

    for sale in sales:
        order_id = sale["order_id"]
        order_date = sale["order_date"]
        total_amount = float(sale["total_amount"])
        status = sale["status"]

        customer = sale.get("customer") or {}
        customer_name = customer.get(
            "customer_name", "Walk-in Customer"
        )

        with st.expander(
            f"Invoice #{order_id}  |  {customer_name}  |  "
            f"{_money(total_amount)}  |  {status}"
        ):
            col_a, col_b = st.columns(2)

            with col_a:
                st.write(f"**Invoice ID:** {order_id}")
                st.write(f"**Date:** {order_date}")
                st.write(f"**Customer:** {customer_name}")

            with col_b:
                cashier = sale.get("cashier") or {}
                st.write(
                    f"**Cashier:** "
                    f"{cashier.get('full_name', 'Not available')}"
                )
                st.write(f"**Status:** {status}")
                st.write(f"**Total:** {_money(total_amount)}")

            if st.button(
                "View Full Details & Receipt",
                key=f"sale_details_{order_id}",
                use_container_width=True,
            ):
                st.session_state["selected_sale_id"] = order_id
                st.session_state.pop("receipt_format", None)
                st.rerun()

    st.markdown(
        """
        <div class="sales-tip">
            <strong>HAIDER STORES TIP</strong><br>
            Select any transaction to view its products and generate
            a professional Thermal or A4 receipt.
        </div>
        """,
        unsafe_allow_html=True,
    )

    selected_sale_id = st.session_state.get("selected_sale_id")

    if selected_sale_id is not None:
        st.divider()

        st.markdown(
            f'<div class="sales-section">'
            f'Invoice Details — #{selected_sale_id}</div>',
            unsafe_allow_html=True,
        )

        try:
            details = service.get_sale_details(selected_sale_id)

            sale_details = details["order"]
            items = details["items"]

            if not items:
                st.info("No product details found for this sale.")
            else:
                item_rows = []

                for item in items:
                    product = item.get("product") or {}

                    item_rows.append({
                        "Product": product.get(
                            "product_name", "Not available"
                        ),
                        "Quantity": item["quantity"],
                        "Unit Price": _money(item["unit_price"]),
                        "Line Total": _money(item["line_total"]),
                    })

                st.dataframe(
                    item_rows,
                    use_container_width=True,
                    hide_index=True,
                )

                st.markdown(
                    f"""
                    <div class="sales-info">
                        <div class="sales-card-label">Invoice Grand Total</div>
                        <div class="sales-card-value">
                            {_money(sale_details["total_amount"])}
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

                st.markdown(
                    '<div class="sales-section">'
                    'Generate Professional Receipt</div>',
                    unsafe_allow_html=True,
                )

                col1, col2 = st.columns(2)

                with col1:
                    if st.button(
                        "Thermal Receipt (80mm)",
                        use_container_width=True,
                    ):
                        st.session_state["receipt_format"] = "thermal"

                with col2:
                    if st.button(
                        "A4 Invoice",
                        use_container_width=True,
                    ):
                        st.session_state["receipt_format"] = "a4"

                receipt_format = st.session_state.get("receipt_format")

                if receipt_format:
                    receipt_html = build_receipt_html(
                        sale_details,
                        items,
                        receipt_format,
                    )

                    st.success(
                        "Your branded receipt is ready. "
                        "Use the Print Receipt button in the preview."
                    )

                    components.html(
                        receipt_html,
                        height=680 if receipt_format == "a4" else 580,
                        scrolling=True,
                    )

        except Exception as exc:
            st.error(f"Unable to load sale details: {exc}")

        if st.button("Close Invoice Details"):
            st.session_state.pop("selected_sale_id", None)
            st.session_state.pop("receipt_format", None)
            st.rerun()
