
"""Role-aware premium dashboard with Deep Navy + Champagne Gold theme."""

from datetime import date
from html import escape

import plotly.express as px
import streamlit as st

from auth.authentication import get_authenticated_database_client
from auth.authentication import StaffSession
from auth.permissions import require_permission
from services.dashboard_service import load_dashboard_summary


PRODUCTS_TO_DISPLAY = 12
PRODUCTS_PER_ROW = 4

# Official GSMS Premium Theme
NAVY_BLUE = "#071426"
ROYAL_BLUE = "#2463A6"

PREMIUM_ORANGE = "#D4A84F"  # Rich metallic gold
GOLD_LIGHT = "#F7DFA0"      # Champagne highlight
GOLD_DEEP = "#A87524"       # Deep antique gold

LIGHT_BACKGROUND = "#EAF1FA"

def _display_value(value: int | float | None, prefix: str = "") -> str:
    if value is None:
        return "Unavailable"

    if isinstance(value, float):
        return f"{prefix}{value:,.2f}"

    return f"{prefix}{value:,}"


def _apply_dashboard_styles() -> None:
    """Apply the premium midnight-navy and champagne-gold dashboard theme."""

    st.markdown(
        """
        <style>
        /* Deep navy canvas with layered gold curves and soft blue glow */
        .stApp,
        [data-testid="stAppViewContainer"] {
            background-color: #071426 !important;
            background-image:
                radial-gradient(ellipse at 88% 8%, rgba(35, 91, 151, 0.30), transparent 34%),
                radial-gradient(ellipse at 8% 92%, rgba(25, 68, 111, 0.25), transparent 38%),
                radial-gradient(ellipse 82% 66% at 100% 0%, transparent 69%,
                    rgba(229, 199, 125, 0.24) 70%, transparent 70.45%),
                radial-gradient(ellipse 76% 61% at 100% 0%, transparent 77%,
                    rgba(229, 199, 125, 0.14) 78%, transparent 78.45%),
                radial-gradient(ellipse 58% 45% at 0% 100%, transparent 78%,
                    rgba(229, 199, 125, 0.10) 79%, transparent 79.5%),
                linear-gradient(135deg, #06111F 0%, #0A1D33 52%, #071426 100%) !important;
            background-attachment: fixed !important;
        }

        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"],
        .main,
        .block-container {
            background: transparent !important;
        }

        [data-testid="stHeader"] {
            background: rgba(7, 20, 38, 0.82) !important;
        }

        [data-testid="stMain"] * {
            color-scheme: dark;
        }

        h1, h2, h3 {
            color: #F3D995;
            font-weight: 800;
            letter-spacing: -0.35px;
        }

        h2 {
            margin-top: 8px;
            margin-bottom: 12px;
        }

        .dashboard-header {
            position: relative;
            isolation: isolate;
            overflow: hidden;
            background:
                radial-gradient(circle at 88% 18%, rgba(45, 111, 190, 0.48), transparent 30%),
                linear-gradient(112deg, #061832 0%, #0A2B55 53%, #124B88 100%);
            padding: 36px 38px;
            border-radius: 24px;
            border-left: 8px solid #E5C77D;
            color: #FFFFFF;
            margin-bottom: 24px;
            box-shadow: 0 16px 38px rgba(0, 0, 0, 0.28);
        }

        .dashboard-header::before {
            content: "";
            position: absolute;
            z-index: -1;
            width: 300px;
            height: 300px;
            right: -90px;
            top: -150px;
            border: 30px solid rgba(255, 220, 145, 0.10);
            border-radius: 50%;
        }

        .dashboard-header::after {
            content: "";
            position: absolute;
            z-index: -1;
            width: 360px;
            height: 90px;
            right: -85px;
            bottom: -54px;
            border-top: 3px solid rgba(236, 190, 91, 0.82);
            border-radius: 50%;
            transform: rotate(-17deg);
            box-shadow: 0 -12px 0 -9px rgba(236, 190, 91, 0.48);
        }

        .dashboard-header h2 {
            color: #F7D987 !important;
            background: linear-gradient(
                105deg,
                #FFF5C7 0%,
                #F8DF91 24%,
                #E5C77D 48%,
                #FFF0B5 68%,
                #C99A43 100%
            );
            background-clip: text;
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            font-size: 34px;
            font-weight: 900;
            margin: 12px 0;
            position: relative;
            z-index: 1;
            text-shadow: 0 0 10px rgba(229, 199, 125, 0.28),
                         0 0 22px rgba(229, 199, 125, 0.16);
            filter: drop-shadow(0 0 7px rgba(229, 199, 125, 0.22));
        }

        .dashboard-header p {
            color: #DCE8F8;
            margin-bottom: 7px;
            position: relative;
            z-index: 1;
        }

        .dashboard-brand {
            color: #F5D98D !important;
            font-size: 12px;
            font-weight: 850;
            letter-spacing: 2.2px;
        }

        .dashboard-description {
            font-size: 15px;
            color: #DCE8F8 !important;
        }

        .dashboard-role {
            display: inline-block;
            background: linear-gradient(135deg, #FFF0B5 0%, #E5C77D 55%, #B98220 100%);
            color: #102344;
            padding: 9px 17px;
            border-radius: 30px;
            font-size: 12px;
            font-weight: 850;
            margin-top: 10px;
            box-shadow: 0 4px 18px rgba(214, 166, 64, 0.28);
        }

        .dashboard-date {
            display: inline-block;
            background: rgba(255,255,255,0.08);
            border: 1px solid rgba(231, 204, 145, 0.34);
            padding: 12px 18px;
            border-radius: 13px;
            color: #FFFFFF;
            font-size: 13px;
            margin-top: 19px;
            backdrop-filter: blur(8px);
        }

        /* Section titles: luminous champagne gold */
        .section-heading,
        .product-gallery-heading {
            color: #F7DFA0 !important;;
            font-family: "Georgia", "Palatino Linotype", serif;
            font-size: 25px;
            font-weight: 800;
            letter-spacing: 0.15px;
            margin-top: 13px;
            margin-bottom: 5px;
            text-shadow:
                0 0 8px rgba(229, 199, 125, 0.32),
                0 2px 14px rgba(0, 0, 0, 0.38);
        }

        .section-subtitle,
        .product-gallery-subtitle {
            color: #B8C7D9 !important;
            font-size: 13px;
            margin-bottom: 17px;
        }

        /* Compact overview metric cards */
        .dashboard-metric-card {
            min-height: 148px;
            height: 100%;
            box-sizing: border-box;
            padding: 19px 18px 16px;
            border: 1px solid rgba(229, 199, 125, 0.58);
            border-top: 3px solid #E5C77D;
            border-radius: 15px;
            background:
                radial-gradient(circle at 100% 0%, rgba(229, 199, 125, 0.13), transparent 42%),
                linear-gradient(145deg, rgba(19, 44, 72, 0.98), rgba(8, 25, 45, 0.98));
            box-shadow: 0 8px 23px rgba(0, 0, 0, 0.22);
            transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
            overflow: hidden;
        }

        .dashboard-metric-card:hover {
            transform: translateY(-3px);
            border-color: #FFE6A3;
            box-shadow: 0 12px 28px rgba(0, 0, 0, 0.30), 0 0 15px rgba(229, 199, 125, 0.10);
        }

        .dashboard-metric-value {
            color: #F7DFA0 !important;
            font-size: clamp(27px, 2.2vw, 35px);
            font-weight: 900;
            line-height: 1.08;
            letter-spacing: -0.7px;
            margin-bottom: 9px;
            overflow-wrap: anywhere;
            text-shadow: 0 0 12px rgba(229, 199, 125, 0.20);
        }

        .dashboard-metric-label {
            color: #F5F0E5 !important;
            font-size: 15px;
            line-height: 1.3;
            font-weight: 800;
            margin-bottom: 6px;
        }

        .dashboard-metric-detail {
            color: #B9C9DA !important;
            font-size: 11px;
            line-height: 1.4;
            overflow-wrap: anywhere;
        }

        /* Product gallery cards */
        div[data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 16px;
            border: 1px solid rgba(229, 199, 125, 0.42);
            background: linear-gradient(145deg, rgba(17, 40, 66, 0.98), rgba(8, 25, 45, 0.98));
            box-shadow: 0 7px 20px rgba(0, 0, 0, 0.22);
            transition: all 0.22s ease;
        }

        div[data-testid="stVerticalBlockBorderWrapper"]:hover {
            border-color: #E5C77D;
            box-shadow: 0 10px 26px rgba(0, 0, 0, 0.30), 0 0 12px rgba(229, 199, 125, 0.10);
            transform: translateY(-2px);
        }

        .product-card-name {
            color: #F5F0E5 !important;
            font-size: 14px;
            line-height: 1.35;
            font-weight: 800;
            min-height: 38px;
            overflow-wrap: anywhere;
            margin: 8px 0 7px;
        }

        .product-card-price-label {
            color: #B9C9DA !important;
            font-size: 10px;
            font-weight: 800;
            letter-spacing: 1px;
            margin-bottom: 2px;
        }

        .product-card-price {
            color: #FFE6A3 !important;
            font-size: 21px;
            line-height: 1.25;
            font-weight: 900;
            overflow-wrap: anywhere;
            text-shadow: 0 0 10px rgba(229, 199, 125, 0.18);
            margin-bottom: 9px;
        }

        div[data-testid="stImage"] img {
            width: 100% !important;
            height: 145px !important;
            object-fit: contain !important;
            border-radius: 10px;
            background: #E8EDF4;
            padding: 5px;
        }

        div.stButton > button[kind="primary"] {
            background: linear-gradient(135deg, #FFF0B5 0%, #E5C77D 58%, #B98220 100%);
            border: 1px solid #E5C77D;
            color: #102344;
            border-radius: 11px;
            font-weight: 800;
            box-shadow: 0 4px 12px rgba(190, 139, 42, 0.18);
        }

        div.stButton > button[kind="primary"]:hover {
            background: linear-gradient(135deg, #FFE9A8, #D9B45E);
            border-color: #FFE6A3;
            color: #071B3A;
        }

        /* Dark navy and gold data tables */
        .premium-table-wrapper {
            width: 100%;
            overflow-x: auto;
            border: 1px solid #B9954D;
            border-radius: 13px;
            background: #0B1D32;
            box-shadow: 0 6px 20px rgba(0, 0, 0, 0.20);
            margin: 10px 0 20px 0;
        }

        .premium-table {
            width: 100%;
            border-collapse: collapse;
            min-width: 600px;
            font-size: 13px;
        }

        .premium-table thead {
            background: linear-gradient(110deg, #061426, #173657, #061426);
        }

        .premium-table th {
            color: #F3D99D;
            padding: 15px 13px;
            text-align: left;
            font-size: 11px;
            font-weight: 800;
            letter-spacing: 0.8px;
            white-space: nowrap;
            border-bottom: 2px solid #D6AD61;
        }

        .premium-table td {
            padding: 14px 13px;
            color: #E5EDF7;
            border-bottom: 1px solid rgba(205, 220, 238, 0.12);
            white-space: nowrap;
        }

        .premium-table tbody tr:nth-child(even) {
            background: #10263E;
        }

        .premium-table tbody tr:nth-child(odd) {
            background: #0B1D32;
        }

        .premium-table tbody tr:hover {
            background: #1A3551;
        }

        .premium-table tbody tr:last-child td {
            border-bottom: none;
        }

        .premium-table .gold-value {
            color: #FFE6A3;
            font-weight: 800;
        }

        .premium-status {
            display: inline-block;
            padding: 5px 10px;
            border-radius: 20px;
            font-size: 10px;
            font-weight: 800;
            text-transform: capitalize;
        }

        .premium-status.paid,
        .premium-status.completed {
            color: #A9F0C8;
            background: #174A37;
        }

        .premium-status.pending,
        .premium-status.warning {
            color: #FFE0A0;
            background: #59451E;
        }

        .premium-status.cancelled,
        .premium-status.failed,
        .premium-status.low {
            color: #FFC0C0;
            background: #572B32;
        }

        .premium-empty {
            padding: 20px;
            text-align: center;
            color: #C1CEDD;
            background: #10263E;
            border: 1px dashed #B9954D;
            border-radius: 12px;
            margin: 10px 0 20px 0;
        }

        [data-testid="stDataFrame"] {
            border: 1px solid rgba(229, 199, 125, 0.45);
            border-radius: 13px;
            overflow: hidden;
            background: #0B1D32;
        }

        hr {
            border-color: rgba(229, 199, 125, 0.30);
            margin-top: 24px;
            margin-bottom: 24px;
        }

        div[data-testid="stAlert"] {
            border-radius: 12px;
        }

        [data-testid="stCaptionContainer"] {
            color: #B9C9DA;
        }

        /* Dashboard metric-card navigation buttons */
        div.stButton > button {
            min-height: 38px;
            margin-top: 7px;
            border: 1px solid rgba(229, 199, 125, 0.62) !important;
            border-radius: 10px !important;
            background: linear-gradient(110deg, #173451, #102943) !important;
            color: #F5D98D !important;
            font-size: 0.82rem !important;
            font-weight: 750 !important;
            transition: all 0.18s ease;
        }

        div.stButton > button:hover {
            border-color: #FFE8A8 !important;
            background: linear-gradient(110deg, #DDBB70, #B98D42) !important;
            color: #102238 !important;
            box-shadow: 0 0 15px rgba(229, 199, 125, 0.24);
            transform: translateY(-1px);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_dashboard_metric_card(label: str, value: str, detail: str) -> None:
    """Render a compact metric card with value, label and detail on separate lines."""

    st.markdown(
        f"""
        <div class="dashboard-metric-card">
            <div class="dashboard-metric-value">{escape(str(value))}</div>
            <div class="dashboard-metric-label">{escape(str(label))}</div>
            <div class="dashboard-metric-detail">{escape(str(detail))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_dashboard_header(session: StaffSession) -> None:
    """Render premium dashboard welcome banner."""

    role_titles = {
        "admin": "Administrator",
        "manager": "Store Manager",
        "cashier": "Cashier",
    }

    role_name = role_titles.get(session.role, "Staff Member")
    current_date = date.today().strftime("%A, %d %B %Y")
    full_name = escape(str(session.full_name))

    st.html(
        f"""
        <div class="dashboard-header">
            <p class="dashboard-brand">
                GENERAL STORE MANAGEMENT SYSTEM
            </p>

            <h2>Welcome, {full_name}!</h2>

            <p class="dashboard-description">
                Your store operations, performance and business insights
                — all in one place.
            </p>

            <span class="dashboard-role">{role_name}</span>

            <div>
                <span class="dashboard-date">
                    {current_date}
                </span>
            </div>
        </div>
        """
    )


def _render_section_heading(title: str, subtitle: str) -> None:
    """Render a consistent dashboard section heading."""

    st.markdown(
        f"""
        <div class="section-heading">{escape(title)}</div>
        <div class="section-subtitle">{escape(subtitle)}</div>
        """,
        unsafe_allow_html=True,
    )


def _render_premium_table(
    rows: list[dict],
    columns: list[tuple[str, str]],
    empty_message: str,
) -> None:
    """Render a premium navy and champagne-gold data table."""

    if not rows:
        st.markdown(
            f'<div class="premium-empty">{escape(empty_message)}</div>',
            unsafe_allow_html=True,
        )
        return

    table_html = """
    <div class="premium-table-wrapper">
        <table class="premium-table">
            <thead>
                <tr>
    """

    for key, label in columns:
        table_html += f"<th>{escape(label)}</th>"

    table_html += """
                </tr>
            </thead>
            <tbody>
    """

    for row in rows:
        table_html += "<tr>"

        for key, label in columns:
            value = row.get(key)

            if key == "total_amount":
                try:
                    display_value = f"Rs. {float(value):,.2f}"
                except (TypeError, ValueError):
                    display_value = "Unavailable"

                table_html += (
                    f'<td class="gold-value">'
                    f'{escape(display_value)}</td>'
                )

            elif key == "stock_status":
                try:
                    current = float(row.get("current_stock") or 0)
                    minimum = float(row.get("min_stock_level") or 0)

                    if current <= minimum:
                        status = "Reorder Required"
                        css_class = "low"
                    else:
                        status = "Running Low"
                        css_class = "warning"

                except (TypeError, ValueError):
                    status = "Check Stock"
                    css_class = "warning"

                table_html += (
                    f'<td><span class="premium-status {css_class}">'
                    f'{escape(status)}</span></td>'
                )

            elif key == "status":
                status = str(value or "Unknown")
                normalized = status.strip().lower().replace(" ", "_")

                allowed_classes = {
                    "paid": "paid",
                    "completed": "completed",
                    "pending": "pending",
                    "cancelled": "cancelled",
                    "failed": "failed",
                }

                css_class = allowed_classes.get(normalized, "warning")

                table_html += (
                    f'<td><span class="premium-status {css_class}">'
                    f'{escape(status)}</span></td>'
                )

            elif value is None:
                table_html += "<td>—</td>"

            elif key in {"current_stock", "min_stock_level"}:
                try:
                    display_value = f"{float(value):g}"
                except (TypeError, ValueError):
                    display_value = str(value)

                table_html += f"<td>{escape(display_value)}</td>"

            else:
                table_html += f"<td>{escape(str(value))}</td>"

        table_html += "</tr>"

    table_html += """
            </tbody>
        </table>
    </div>
    """

    st.markdown(table_html, unsafe_allow_html=True)


def _render_product_card(product: dict) -> None:
    """Display one product using native Streamlit components."""

    image_url = product.get("image_url")
    image_alt = str(
        product.get("image_alt")
        or product.get("product_name")
        or "Product"
    )
    product_name = str(product.get("product_name") or "Unnamed Product")

    price = product.get("selling_price")
    stock = product.get("current_stock")
    minimum_stock = product.get("min_stock_level")

    try:
        price_value = float(price) if price is not None else None
    except (TypeError, ValueError):
        price_value = None

    if price_value is None:
        formatted_price = "Unavailable"
    else:
        formatted_price = f"Rs. {price_value:,.2f}"

    try:
        stock_value = float(stock) if stock is not None else None
    except (TypeError, ValueError):
        stock_value = None

    try:
        minimum_value = (
            float(minimum_stock) if minimum_stock is not None else 5
        )
    except (TypeError, ValueError):
        minimum_value = 5

    with st.container(border=True):

        if (
            image_url
            and isinstance(image_url, str)
            and image_url.startswith(("https://", "http://"))
        ):
            try:
                st.image(
                    image_url,
                    caption=image_alt,
                    use_container_width=True,
                )
            except Exception:
                st.info("Product image unavailable")
        else:
            st.info("Product image unavailable")

        st.markdown(
            f'<div class="product-card-name">{escape(product_name)}</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            f"""
            <div class="product-card-price-label">SELLING PRICE</div>
            <div class="product-card-price">{escape(formatted_price)}</div>
            """,
            unsafe_allow_html=True,
        )

        if stock_value is None:
            st.caption("Stock information unavailable")

        elif stock_value <= minimum_value:
            st.error(f"Low Stock: {stock_value:g}")

        elif stock_value <= minimum_value * 2:
            st.warning(f"Limited Stock: {stock_value:g}")

        else:
            st.success(f"In Stock: {stock_value:g}")


def _show_product_gallery(products: list[dict]) -> None:
    """Display up to 12 products in a four-column gallery."""

    st.markdown(
        """
        <div class="product-gallery-heading">
            Featured Products
        </div>
        <div class="product-gallery-subtitle">
            Explore your store's product collection and stock availability.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not products:
        st.info("No featured products are currently available.")
        return

    products = products[:PRODUCTS_TO_DISPLAY]

    for start in range(0, len(products), PRODUCTS_PER_ROW):
        product_row = products[start:start + PRODUCTS_PER_ROW]
        columns = st.columns(PRODUCTS_PER_ROW)

        for column, product in zip(columns, product_row):
            with column:
                _render_product_card(product)



def _render_analytics(analytics: dict) -> None:
    """Display premium dashboard analytics charts."""

    _render_section_heading(
        "Analytics & Reports",
        "Monitor sales trends, product performance and purchasing activity.",
    )

    sales_trend = analytics.get("sales_trend", [])
    top_products = analytics.get("top_products", [])
    sales_by_category = analytics.get("sales_by_category", [])
    purchase_vs_sales = analytics.get("purchase_vs_sales", [])

    chart_config = {"displayModeBar": False}

    # Premium chart styling
    def style_chart(fig):
        """Apply midnight navy, shining black and gold styling."""

        chart_shapes = [
            {
                "type": "circle",
                "xref": "paper",
                "yref": "paper",
                "x0": 0.72,
                "y0": 0.62,
                "x1": 1.12,
                "y1": 1.22,
                "line": {
                    "color": "rgba(214,166,64,0.13)",
                    "width": 2,
                },
                "layer": "below",
            },
            {
                "type": "circle",
                "xref": "paper",
                "yref": "paper",
                "x0": 0.78,
                "y0": 0.70,
                "x1": 1.04,
                "y1": 1.10,
                "line": {
                    "color": "rgba(214,166,64,0.08)",
                    "width": 2,
                },
                "layer": "below",
            },
            {
                "type": "line",
                "xref": "paper",
                "yref": "paper",
                "x0": 0,
                "y0": 0,
                "x1": 1,
                "y1": 1,
                "line": {
                    "color": "rgba(80,145,210,0.06)",
                    "width": 1,
                },
                "layer": "below",
            },
        ]

        fig.update_layout(
            template="plotly_dark",
            margin=dict(l=15, r=25, t=25, b=40),
            font=dict(
                family="Arial",
                size=12,
                color="#E6EDF7",
            ),
            paper_bgcolor="#07111F",
            plot_bgcolor="#0B1B30",
            showlegend=False,
            shapes=chart_shapes,
        )

        fig.update_xaxes(
            showgrid=True,
            gridcolor="rgba(170,190,220,0.12)",
            zeroline=False,
            title=None,
            color="#B9C9DD",
            tickfont=dict(color="#B9C9DD"),
        )

        fig.update_yaxes(
            showgrid=True,
            gridcolor="rgba(170,190,220,0.08)",
            zeroline=False,
            title=None,
            color="#DCE6F3",
            tickfont=dict(color="#DCE6F3"),
        )

        return fig

    # ==========================================
    # FIRST ROW: SALES TREND AND TOP PRODUCTS
    # ==========================================

    left, right = st.columns(2, gap="medium")

    with left:
        with st.container(border=True):
            st.markdown("**Daily Sales Trend**")

            if sales_trend:
                fig = px.line(
                    x=[row["date"] for row in sales_trend],
                    y=[row["sales"] for row in sales_trend],
                    markers=True,
                    labels={
                        "x": "Date",
                        "y": "Sales (Rs.)",
                    },
                )

                fig.update_traces(
                    line=dict(
                        color=ROYAL_BLUE,
                        width=3,
                    ),
                    marker=dict(
                        color=PREMIUM_ORANGE,
                        size=8,
                    ),
                    hovertemplate=(
                        "Date: %{x}<br>"
                        "Sales: Rs. %{y:,.2f}"
                        "<extra></extra>"
                    ),
                )

                fig.update_yaxes(
                    tickprefix="Rs. ",
                    tickformat=",.0f",
                )

                fig.update_layout(height=280)

                st.plotly_chart(
                    style_chart(fig),
                    use_container_width=True,
                    config=chart_config,
                )
            else:
                st.info("No sales trend data available.")

    with right:
        with st.container(border=True):
            st.markdown("**Top Selling Products**")

            if top_products:
                rows = list(reversed(top_products))

                fig = px.bar(
                    x=[row["quantity"] for row in rows],
                    y=[row["product"] for row in rows],
                    orientation="h",
                    labels={
                        "x": "Quantity Sold",
                        "y": "Product",
                    },
                    text=[
                        f'{row["quantity"]:g}'
                        for row in rows
                    ],
                )

                fig.update_traces(
                    marker_color=PREMIUM_ORANGE,
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate=(
                        "%{y}<br>"
                        "Quantity: %{x}"
                        "<extra></extra>"
                    ),
                )

                fig.update_xaxes(
                    rangemode="tozero",
                    dtick=1,
                )

                fig.update_layout(
                    height=max(280, len(rows) * 28 + 50),
                    margin=dict(
                        l=10,
                        r=35,
                        t=20,
                        b=35,
                    ),
                )

                st.plotly_chart(
                    style_chart(fig),
                    use_container_width=True,
                    config=chart_config,
                )
            else:
                st.info("No product sales data available.")

    # ==========================================
    # SECOND ROW: CATEGORY AND PURCHASE COMPARISON
    # ==========================================

    left, right = st.columns(2, gap="medium")

    with left:
        with st.container(border=True):
            st.markdown("**Sales by Category**")

            if sales_by_category:
                rows = list(reversed(sales_by_category))

                fig = px.bar(
                    x=[row["sales"] for row in rows],
                    y=[row["category"] for row in rows],
                    orientation="h",
                    labels={
                        "x": "Sales (Rs.)",
                        "y": "Category",
                    },
                    text=[
                        f'Rs. {row["sales"]:,.0f}'
                        for row in rows
                    ],
                )

                fig.update_traces(
                    marker_color=ROYAL_BLUE,
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate=(
                        "%{y}<br>"
                        "Sales: Rs. %{x:,.2f}"
                        "<extra></extra>"
                    ),
                )

                max_sales = max(
                    row["sales"] for row in rows
                )

                fig.update_xaxes(
                    range=[
                        0,
                        max_sales * 1.4 if max_sales > 0 else 1,
                    ],
                    tickprefix="Rs. ",
                    tickformat=",.0f",
                )

                fig.update_layout(
                    height=max(280, len(rows) * 30 + 55),
                    margin=dict(
                        l=15,
                        r=85,
                        t=20,
                        b=35,
                    ),
                )

                st.plotly_chart(
                    style_chart(fig),
                    use_container_width=True,
                    config=chart_config,
                )
            else:
                st.info("No category sales data available.")

    with right:
        with st.container(border=True):
            st.markdown("**Purchase vs Sales**")

            if purchase_vs_sales:
                fig = px.bar(
                    x=[
                        row["type"]
                        for row in purchase_vs_sales
                    ],
                    y=[
                        row["amount"]
                        for row in purchase_vs_sales
                    ],
                    color=[
                        row["type"]
                        for row in purchase_vs_sales
                    ],
                    color_discrete_map={
                        "Sales": ROYAL_BLUE,
                        "Purchases": PREMIUM_ORANGE,
                    },
                    labels={
                        "x": "Transaction",
                        "y": "Amount (Rs.)",
                    },
                    text=[
                        f'Rs. {row["amount"]:,.0f}'
                        for row in purchase_vs_sales
                    ],
                )

                fig.update_traces(
                    textposition="outside",
                    cliponaxis=False,
                    hovertemplate=(
                        "%{x}<br>"
                        "Amount: Rs. %{y:,.2f}"
                        "<extra></extra>"
                    ),
                )

                fig.update_yaxes(
                    tickprefix="Rs. ",
                    tickformat=",.0f",
                    rangemode="tozero",
                )

                fig.update_layout(
                    height=280,
                    margin=dict(
                        l=15,
                        r=35,
                        t=20,
                        b=35,
                    ),
                )

                st.plotly_chart(
                    style_chart(fig),
                    use_container_width=True,
                    config=chart_config,
                )
            else:
                st.info("No purchase comparison data available.")

      
def render_dashboard(session: StaffSession) -> None:
    """Render the complete role-aware dashboard."""

    # Check dashboard permission
    require_permission(session.role, "dashboard.view")

    # Apply dashboard theme
    _apply_dashboard_styles()

    # Role-specific descriptions
    role_notes = {
        "admin": "Monitor your store's overall performance and operations.",
        "manager": "Review store operations, inventory and sales activity.",
        "cashier": "Access your sales workspace and store information.",
    }

    # Dashboard welcome header
    _render_dashboard_header(session)

    st.caption(
        role_notes.get(
            session.role,
            "Welcome to your store dashboard.",
        )
    )

    st.divider()

    # Load dashboard information
    try:
        client = get_authenticated_database_client(session)
        summary = load_dashboard_summary(client)

    except Exception:
        st.error(
            "Dashboard information could not be loaded. "
            "Please check your database connection and permissions."
        )

        summary = {
            "products": None,
            "categories": None,
            "customers": None,
            "suppliers": None,
            "purchases": None,
            "today_sales": None,
            "today_orders": None,
            "low_stock_count": None,
            "low_stock_items": [],
            "featured_products": [],
            "recent_sales": [],
            "analytics": {},
        }

    admin_and_manager = session.role in {"admin", "manager"}

    # Primary business metrics
    _render_section_heading(
        "Store Overview",
        "A quick overview of your store's key records.",
    )

    columns = st.columns(4)

    first_row = [
        (
            "Total Products",
            _display_value(summary["products"]),
            "Active catalog records",
        ),
        (
            "Categories",
            _display_value(summary["categories"]),
            "Configured categories",
        ),
        (
            "Customers",
            _display_value(summary["customers"]),
            "Registered customers",
        ),
        (
            "Suppliers",
            _display_value(summary["suppliers"]),
            "Registered suppliers",
        ),
    ]

    overview_destinations = {
        "Total Products": ("Products", "📦"),
        "Categories": ("Categories", "🗂️"),
        "Customers": ("Customers", "👥"),
        "Suppliers": ("Suppliers", "🚚"),
    }

    allowed_pages = st.session_state.get("allowed_navigation_pages", [])

    for column, (label, value, detail) in zip(columns, first_row):
        with column:
            _render_dashboard_metric_card(label, value, detail)
            destination, icon = overview_destinations[label]
            if destination in allowed_pages:
                if st.button(
                    f"{icon}  Open {destination}  →",
                    key=f"dashboard_open_{destination.lower().replace(' ', '_')}",
                    use_container_width=True,
                ):
                    st.session_state["pending_navigation_page"] = destination
                    st.rerun()

    st.write("")

    # Operational metrics
    _render_section_heading(
        "Business Performance",
        "Track today's activity and important inventory information.",
    )

    columns = st.columns(3)

    second_row = [
        (
            "Today's Sales",
            _display_value(summary["today_sales"], "Rs. "),
            "Sales amount for today",
        ),
        (
            "Total Purchases",
            _display_value(summary["purchases"]),
            "Purchase records",
        ),
        (
            "Low-stock Products",
            _display_value(summary["low_stock_count"]),
            "Below minimum stock level",
        ),
    ]

    performance_destinations = {
        "Today's Sales": ("Sales History", "📊"),
        "Total Purchases": ("Purchases", "🛒"),
        "Low-stock Products": ("Inventory", "🏬"),
    }

    for column, (label, value, detail) in zip(columns, second_row):
        with column:
            _render_dashboard_metric_card(label, value, detail)
            destination, icon = performance_destinations[label]
            if destination in allowed_pages:
                if st.button(
                    f"{icon}  Open {destination}  →",
                    key=f"dashboard_open_{destination.lower().replace(' ', '_')}",
                    use_container_width=True,
                ):
                    st.session_state["pending_navigation_page"] = destination
                    st.rerun()

    st.write("")

    # Featured products
    _show_product_gallery(
        summary.get("featured_products", [])
    )

    st.divider()

    # Admin and Manager sections
    if admin_and_manager:

        _render_analytics(
            summary.get("analytics", {})
        )

        st.divider()

        # Recent Sales Table
        _render_section_heading(
            "Recent Sales",
            "Review the latest transactions recorded in your store.",
        )

        _render_premium_table(
            rows=summary.get("recent_sales") or [],
            columns=[
                ("order_id", "INVOICE ID"),
                ("order_date", "DATE"),
                ("customer_id", "CUSTOMER ID"),
                ("user_id", "STAFF ID"),
                ("total_amount", "TOTAL AMOUNT"),
                ("status", "STATUS"),
            ],
            empty_message="No recent sales are available.",
        )

        st.write("")

        # Inventory Alerts Table
        _render_section_heading(
            "Inventory Alerts",
            "Products that may need restocking or attention.",
        )

        _render_premium_table(
            rows=summary.get("low_stock_items") or [],
            columns=[
                ("product_id", "PRODUCT ID"),
                ("product_name", "PRODUCT NAME"),
                ("current_stock", "CURRENT STOCK"),
                ("min_stock_level", "MINIMUM STOCK"),
                ("stock_status", "STOCK STATUS"),
            ],
            empty_message=(
                "No low-stock products found or "
                "stock information is unavailable."
            ),
        )

    else:
        # Cashier Workspace
        _render_section_heading(
            "Cashier Workspace",
            "Your daily sales workspace.",
        )

        st.info(
            "Use Point of Sale to record sales and "
            "Sales History to review your activity."
        )
          

