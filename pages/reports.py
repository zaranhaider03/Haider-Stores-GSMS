
"""Premium Reports and Analytics Dashboard."""

import html
import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import date, timedelta

from services.reports_service import ReportsService
from services.master_data_service import DataAccessError


def _inject_reports_styles():
    """Premium navy, shining gold and glowing background."""

    st.markdown(
        """
        <style>
        .stApp {
            background:
                radial-gradient(
                    ellipse at 88% 5%,
                    rgba(226, 185, 91, 0.19),
                    transparent 32%
                ),
                radial-gradient(
                    ellipse at 5% 48%,
                    rgba(62, 115, 164, 0.15),
                    transparent 34%
                ),
                radial-gradient(
                    ellipse at 82% 90%,
                    rgba(226, 185, 91, 0.13),
                    transparent 30%
                ),
                linear-gradient(
                    135deg,
                    #061326 0%,
                    #0B1930 55%,
                    #111F36 100%
                );
            background-attachment: fixed;
        }

        .stApp::before {
            content: "";
            position: fixed;
            top: -210px;
            right: -160px;
            width: 650px;
            height: 650px;
            border: 2px solid rgba(229, 199, 125, 0.19);
            border-radius: 46% 54% 60% 40%;
            transform: rotate(-32deg);
            box-shadow:
                0 0 30px rgba(229, 199, 125, 0.10),
                0 0 85px rgba(229, 199, 125, 0.055),
                inset 0 0 35px rgba(229, 199, 125, 0.04);
            pointer-events: none;
            z-index: 0;
        }

        .stApp::after {
            content: "";
            position: fixed;
            bottom: -340px;
            left: -190px;
            width: 720px;
            height: 720px;
            border: 2px solid rgba(229, 199, 125, 0.15);
            border-radius: 50%;
            box-shadow:
                0 0 40px rgba(229, 199, 125, 0.08),
                inset 0 0 35px rgba(229, 199, 125, 0.04);
            pointer-events: none;
            z-index: 0;
        }

        .block-container {
            position: relative;
            z-index: 1;
            padding-top: 2rem;
            padding-bottom: 3rem;
        }

        /* Main header */
        .reports-header {
            position: relative;
            padding: 30px;
            margin-bottom: 25px;
            border: 1px solid rgba(229, 199, 125, 0.40);
            border-radius: 19px;
            background:
                linear-gradient(
                    110deg,
                    rgba(19, 39, 65, 0.98),
                    rgba(8, 23, 42, 0.95)
                );
            box-shadow:
                0 12px 35px rgba(0, 0, 0, 0.25),
                0 0 25px rgba(229, 199, 125, 0.055);
            overflow: hidden;
        }

        .reports-header::before {
            content: "";
            position: absolute;
            top: -110px;
            right: 40px;
            width: 300px;
            height: 300px;
            border: 2px solid rgba(229, 199, 125, 0.23);
            border-radius: 50%;
            box-shadow: 0 0 30px rgba(229, 199, 125, 0.10);
        }

        .reports-eyebrow {
            color: #E8CA83;
            font-size: 11px;
            font-weight: 850;
            letter-spacing: 3.5px;
            margin-bottom: 10px;
            text-shadow: 0 0 12px rgba(229, 199, 125, 0.35);
        }

        .reports-heading {
            color: #F7E6B5 !important;
            font-size: 31px !important;
            font-weight: 850 !important;
            margin: 0 !important;
            text-shadow:
                0 1px 2px #000,
                0 0 16px rgba(229, 199, 125, 0.25);
        }

        .reports-subtitle {
            color: #C1CAD6;
            font-size: 13px;
            margin-top: 9px;
        }

        /* Section titles */
        .reports-section {
            color: #F0D48E;
            font-size: 19px;
            font-weight: 800;
            margin: 27px 0 14px 0;
            text-shadow: 0 0 13px rgba(229, 199, 125, 0.18);
        }

        .reports-section-note {
            color: #AAB8C9;
            font-size: 12px;
            margin-top: -9px;
            margin-bottom: 15px;
        }

        /* Summary cards */
        .reports-card {
            position: relative;
            min-height: 126px;
            padding: 19px;
            border: 1px solid rgba(229, 199, 125, 0.30);
            border-radius: 15px;
            background:
                linear-gradient(
                    145deg,
                    rgba(25, 46, 72, 0.98),
                    rgba(9, 25, 45, 0.98)
                );
            box-shadow:
                0 9px 25px rgba(0, 0, 0, 0.18),
                inset 0 1px 0 rgba(255, 255, 255, 0.035);
            overflow: hidden;
        }

        .reports-card::after {
            content: "";
            position: absolute;
            width: 105px;
            height: 105px;
            right: -45px;
            bottom: -48px;
            border: 1px solid rgba(229, 199, 125, 0.25);
            border-radius: 50%;
            box-shadow: 0 0 20px rgba(229, 199, 125, 0.07);
        }

        .reports-card-label {
            color: #C3CAD4;
            font-size: 11px;
            font-weight: 750;
            letter-spacing: 1.1px;
            text-transform: uppercase;
        }

        .reports-card-value {
            color: #F5DEA1;
            font-size: clamp(19px, 1.65vw, 27px);
            font-weight: 850;
            margin-top: 15px;
            line-height: 1.3;
            overflow-wrap: anywhere;
            text-shadow: 0 0 13px rgba(229, 199, 125, 0.16);
        }

        .reports-card-line {
            width: 37px;
            height: 3px;
            border-radius: 5px;
            background: linear-gradient(90deg, #F4D995, #BD944B);
            margin-top: 13px;
            box-shadow: 0 0 12px rgba(229, 199, 125, 0.5);
        }

        /* Filters */
        .filter-panel {
            padding: 18px 20px 7px 20px;
            border: 1px solid rgba(229, 199, 125, 0.25);
            border-radius: 15px;
            background: rgba(14, 31, 51, 0.88);
            margin-bottom: 18px;
        }

        div[data-testid="stDateInput"] label {
            color: #E8CF95 !important;
            font-weight: 700 !important;
        }

        div[data-testid="stDateInput"] input {
            background: #102238 !important;
            color: #F6EBD1 !important;
            border: 1px solid rgba(229, 199, 125, 0.35) !important;
            border-radius: 9px !important;
        }

        /* Tables */
        div[data-testid="stDataFrame"] {
            border: 1px solid rgba(229, 199, 125, 0.27);
            border-radius: 13px;
            overflow: hidden;
            box-shadow: 0 7px 22px rgba(0, 0, 0, 0.14);
        }

        /* Plotly chart container */
        div[data-testid="stPlotlyChart"] {
            border: 1px solid rgba(229, 199, 125, 0.25);
            border-radius: 15px;
            padding: 8px;
            background: rgba(12, 28, 48, 0.78);
            box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
        }

        hr {
            border-color: rgba(229, 199, 125, 0.22) !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _summary_card(label, value):
    """Render a premium analytics summary card."""

    st.markdown(
        f"""
        <div class="reports-card">
            <div class="reports-card-label">
                {html.escape(str(label))}
            </div>
            <div class="reports-card-value">
                {html.escape(str(value))}
            </div>
            <div class="reports-card-line"></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _style_chart(fig, title, y_title):
    """Apply consistent premium dark and gold chart styling."""

    fig.update_layout(
        title={
            "text": title,
            "font": {
                "size": 18,
                "color": "#F0D48E",
            },
        },
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={
            "family": "Arial",
            "color": "#E9E4D8",
            "size": 12,
        },
        margin=dict(l=20, r=20, t=65, b=35),
        xaxis=dict(
            title="",
            showgrid=False,
            color="#D8C89E",
        ),
        yaxis=dict(
            title=y_title,
            gridcolor="rgba(210, 198, 164, 0.12)",
            zerolinecolor="rgba(229, 199, 125, 0.2)",
            color="#D8C89E",
        ),
        hoverlabel=dict(
            bgcolor="#142A43",
            bordercolor="#D9B96E",
            font_color="#F5E9C8",
        ),
    )

    fig.update_traces(
        marker_color="#D9B96E",
        marker_line_color="#F4DEA5",
        marker_line_width=0.8,
        opacity=0.92,
    )

    return fig


def render_reports(session):
    """Display sales, purchase and product performance reports."""

    _inject_reports_styles()

    st.markdown(
        """
        <div class="reports-header">
            <div class="reports-eyebrow">
                HAIDER STORES · BUSINESS INTELLIGENCE
            </div>
            <h1 class="reports-heading">
                Reports & Analytics
            </h1>
            <div class="reports-subtitle">
                Understand business performance through sales,
                purchases and product analytics.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Date filters
    st.markdown(
        '<div class="reports-section">01 · Report Filters</div>',
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        col1, col2 = st.columns(2)

        with col1:
            start_date = st.date_input(
                "Start Date",
                value=date.today() - timedelta(days=30),
            )

        with col2:
            end_date = st.date_input(
                "End Date",
                value=date.today(),
            )

    if start_date > end_date:
        st.error("Start date cannot be after end date.")
        return

    start = f"{start_date.isoformat()}T00:00:00"
    end = f"{end_date.isoformat()}T23:59:59.999999+00:00"

    try:
        service = ReportsService(session)

        sales = service.get_sales_report(start, end)
        purchases = service.get_purchase_report(start, end)
        sales_summary = service.get_sales_summary(start, end)
        purchase_summary = service.get_purchase_summary(start, end)
        top_products = service.get_top_selling_products(start, end)

    except (DataAccessError, PermissionError) as exc:
        st.error(str(exc))
        return

    except Exception as exc:
        st.error(f"Unable to load reports: {exc}")
        return

    # Business overview
    st.markdown(
        '<div class="reports-section">02 · Business Overview</div>',
        unsafe_allow_html=True,
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        _summary_card(
            "Total Sales",
            f"Rs. {float(sales_summary['total_sales']):,.2f}",
        )

    with col2:
        _summary_card(
            "Total Orders",
            f"{sales_summary['total_orders']:,}",
        )

    with col3:
        _summary_card(
            "Total Purchases",
            f"Rs. {float(purchase_summary['purchase_amount']):,.2f}",
        )

    with col4:
        _summary_card(
            "Purchase Records",
            f"{purchase_summary['total_purchases']:,}",
        )

    # Sales report
    st.markdown(
        '<div class="reports-section">03 · Sales Report</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="reports-section-note">'
        'Review completed sales records and sales performance.'
        '</div>',
        unsafe_allow_html=True,
    )

    if sales:
        sales_rows = []

        for order in sales:
            customer = order.get("customer") or {}
            cashier = order.get("cashier") or {}

            sales_rows.append({
                "Order ID": order["order_id"],
                "Date": order["order_date"],
                "Customer": customer.get("customer_name", "Walk-in"),
                "Cashier": cashier.get("full_name", "-"),
                "Total Amount": float(order["total_amount"]),
                "Status": order["status"],
            })

        sales_df = pd.DataFrame(sales_rows)

        st.dataframe(
            sales_df,
            use_container_width=True,
            hide_index=True,
        )

        sales_chart = px.bar(
            sales_df,
            x="Date",
            y="Total Amount",
            hover_data=["Order ID", "Customer", "Status"],
        )

        sales_chart = _style_chart(
            sales_chart,
            "Sales by Order",
            "Sales Amount (Rs.)",
        )

        st.plotly_chart(
            sales_chart,
            use_container_width=True,
        )

    else:
        st.info("No sales records found for this date range.")

    # Purchase report
    st.markdown(
        '<div class="reports-section">04 · Purchase Report</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="reports-section-note">'
        'Monitor supplier purchases and incoming stock expenses.'
        '</div>',
        unsafe_allow_html=True,
    )

    if purchases:
        purchase_rows = []

        for purchase in purchases:
            supplier = purchase.get("supplier") or {}
            employee = purchase.get("employee") or {}

            purchase_rows.append({
                "Purchase ID": purchase["purchase_id"],
                "Invoice": purchase.get("invoice_number") or "-",
                "Date": purchase["purchase_date"],
                "Supplier": supplier.get("supplier_name", "-"),
                "Recorded By": employee.get("full_name", "-"),
                "Total Amount": float(purchase["total_amount"]),
                "Status": purchase["status"],
            })

        purchase_df = pd.DataFrame(purchase_rows)

        st.dataframe(
            purchase_df,
            use_container_width=True,
            hide_index=True,
        )

        purchase_chart = px.bar(
            purchase_df,
            x="Date",
            y="Total Amount",
            hover_data=["Purchase ID", "Supplier", "Status"],
        )

        purchase_chart = _style_chart(
            purchase_chart,
            "Purchases by Date",
            "Purchase Amount (Rs.)",
        )

        st.plotly_chart(
            purchase_chart,
            use_container_width=True,
        )

    else:
        st.info("No purchase records found for this date range.")

    # Top selling products
    st.markdown(
        '<div class="reports-section">05 · Top-Selling Products</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="reports-section-note">'
        'Identify the products generating the highest sales quantities.'
        '</div>',
        unsafe_allow_html=True,
    )

    if top_products:
        top_df = pd.DataFrame(top_products)

        top_df["Quantity Sold"] = top_df["Quantity Sold"].astype(float)
        top_df["Revenue"] = top_df["Revenue"].astype(float)

        st.dataframe(
            top_df,
            use_container_width=True,
            hide_index=True,
        )

        product_chart = px.bar(
            top_df.head(10),
            x="Product",
            y="Quantity Sold",
            hover_data=["Revenue"],
        )

        product_chart = _style_chart(
            product_chart,
            "Top 10 Products by Quantity Sold",
            "Quantity Sold",
        )

        product_chart.update_layout(
            xaxis_tickangle=-25,
        )

        st.plotly_chart(
            product_chart,
            use_container_width=True,
        )

    else:
        st.info("No product sales found for this date range.")
