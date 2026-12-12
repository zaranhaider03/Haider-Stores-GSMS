
import re
from html import escape

import streamlit as st


# ==========================================
# CARD NAVIGATION
# ==========================================

CARD_NAVIGATION = {
    "Total Products": "Products",
    "Categories": "Categories",
    "Customers": "Customers",
    "Suppliers": "Suppliers",
    "Today's Sales": "Sales History",
    "Total Purchases": "Purchases",
    "Low-stock Products": "Inventory",
}


# ==========================================
# CARD ICONS
# ==========================================

CARD_ICONS = {
    "Total Products": "📦",
    "Categories": "🏷️",
    "Customers": "👥",
    "Suppliers": "🚚",
    "Today's Sales": "🛒",
    "Total Purchases": "📋",
    "Low-stock Products": "⚠️",
}


# ==========================================
# BACKGROUND GRAPHICS
# ==========================================

CARD_GRAPHICS = {
    "Total Products": "📦",
    "Categories": "🏷️",
    "Customers": "👥",
    "Suppliers": "🚚",
    "Today's Sales": "📈",
    "Total Purchases": "📋",
    "Low-stock Products": "⚠️",
}


# ==========================================
# CARD COLOUR THEMES
# ==========================================

CARD_THEMES = {
    "Total Products": "blue",
    "Categories": "orange",
    "Customers": "green",
    "Suppliers": "purple",
    "Today's Sales": "sales",
    "Total Purchases": "purchases",
    "Low-stock Products": "stock",
}


CARD_GRADIENTS = {
    "blue": "linear-gradient(135deg,#1683F5,#0753B7)",
    "orange": "linear-gradient(135deg,#FFB52E,#F07800)",
    "green": "linear-gradient(135deg,#36CE83,#07975C)",
    "purple": "linear-gradient(135deg,#8875F5,#5141C8)",
    "sales": "linear-gradient(120deg,#0879E8,#063F91)",
    "purchases": "linear-gradient(120deg,#FFB000,#E65A00)",
    "stock": "linear-gradient(120deg,#18BDA4,#087E79)",
}


# ==========================================
# CARD NAVIGATION FUNCTION
# ==========================================

def _navigate_to_page(page: str) -> None:
    """Request sidebar navigation to the selected page."""

    allowed_pages = st.session_state.get(
        "allowed_navigation_pages", []
    )

    if page in allowed_pages:
        st.session_state["pending_navigation_page"] = page


# ==========================================
# APPLY CARD STYLES
# ==========================================

def _apply_card_styles() -> None:
    """Apply premium GSMS dashboard card styling."""

    st.markdown(
        """
        <style>

        /* ==================================
           MAIN CLICKABLE CARD
        ================================== */

        div[class*="st-key-gsms_metric_"] button {

            position: relative !important;

            display: block !important;

            width: 100% !important;

            min-height: 190px !important;

            height: auto !important;

            padding: 20px 22px !important;

            border-radius: 19px !important;

            border: 1px solid
                rgba(255,255,255,0.25) !important;

            text-align: left !important;

            white-space: normal !important;

            overflow: hidden !important;

            box-shadow:
                0 8px 20px rgba(20,40,80,0.13);

            transition:
                transform 0.25s ease,
                box-shadow 0.25s ease,
                filter 0.25s ease;
        }


        /* Keep text above background graphics */

        div[class*="st-key-gsms_metric_"]
        button > div {

            position: relative !important;

            z-index: 2 !important;

            width: 100% !important;
        }


        /* General text formatting */

        div[class*="st-key-gsms_metric_"]
        button p {

            color: #FFFFFF !important;

            text-align: left !important;

            white-space: normal !important;

            overflow-wrap: anywhere !important;

            font-family:
                "Segoe UI", Arial, sans-serif !important;

            line-height: 1.4 !important;

            margin: 0 0 6px 0 !important;
        }


        /* ==================================
           NUMBER - FIRST LINE
        ================================== */

        div[class*="st-key-gsms_metric_"]
        button p:nth-of-type(1) {

            font-size: 38px !important;

            font-weight: 850 !important;

            line-height: 1.2 !important;

            letter-spacing: -0.7px !important;

            margin-bottom: 9px !important;
        }

        div[class*="st-key-gsms_metric_"]
        button p:nth-of-type(1) strong {

            font-size: 38px !important;

            font-weight: 850 !important;

            color: #FFFFFF !important;
        }


        /* ==================================
           CARD NAME - SECOND LINE
        ================================== */

        div[class*="st-key-gsms_metric_"]
        button p:nth-of-type(2) {

            font-size: 19px !important;

            font-weight: 800 !important;

            line-height: 1.35 !important;

            margin-bottom: 5px !important;
        }

        div[class*="st-key-gsms_metric_"]
        button p:nth-of-type(2) strong {

            font-size: 19px !important;

            font-weight: 800 !important;

            color: #FFFFFF !important;
        }


        /* ==================================
           DESCRIPTION - THIRD LINE
        ================================== */

        div[class*="st-key-gsms_metric_"]
        button p:nth-of-type(3) {

            font-size: 14px !important;

            font-weight: 450 !important;

            line-height: 1.5 !important;

            opacity: 0.96;

            margin-bottom: 0 !important;
        }


        /* ==================================
           HOVER EFFECT
        ================================== */

        div[class*="st-key-gsms_metric_"]
        button:hover {

            transform: translateY(-5px);

            box-shadow:
                0 15px 30px rgba(20,40,80,0.22);

            filter: brightness(1.05);
        }


        div[class*="st-key-gsms_metric_"]
        button:focus {

            outline:
                3px solid rgba(40,120,200,0.35)
                !important;
        }


        /* ==================================
           DECORATIVE BACKGROUND GRAPHICS
        ================================== */

        div[class*="st-key-gsms_metric_"]
        button::after {

            position: absolute;

            right: 12px;

            bottom: -16px;

            font-size: 105px;

            line-height: 1;

            opacity: 0.13;

            z-index: 1;

            pointer-events: none;
        }


        div.st-key-gsms_metric_total_products
        button::after {
            content: "📦";
        }


        div.st-key-gsms_metric_categories
        button::after {
            content: "🏷️";
        }


        div.st-key-gsms_metric_customers
        button::after {
            content: "👥";
        }


        div.st-key-gsms_metric_suppliers
        button::after {
            content: "🚚";
        }


        div.st-key-gsms_metric_today_s_sales
        button::after {
            content: "📈";
        }


        div.st-key-gsms_metric_total_purchases
        button::after {
            content: "📋";
        }


        div.st-key-gsms_metric_low_stock_products
        button::after {
            content: "⚠️";
        }


        /* ==================================
           INDIVIDUAL CARD GRADIENTS
        ================================== */

        div.st-key-gsms_metric_total_products button {

            background:
                linear-gradient(
                    135deg,
                    #1683F5,
                    #0753B7
                ) !important;
        }


        div.st-key-gsms_metric_categories button {

            background:
                linear-gradient(
                    135deg,
                    #FFB52E,
                    #F07800
                ) !important;
        }


        div.st-key-gsms_metric_customers button {

            background:
                linear-gradient(
                    135deg,
                    #36CE83,
                    #07975C
                ) !important;
        }


        div.st-key-gsms_metric_suppliers button {

            background:
                linear-gradient(
                    135deg,
                    #8875F5,
                    #5141C8
                ) !important;
        }


        div.st-key-gsms_metric_today_s_sales button {

            background:
                linear-gradient(
                    120deg,
                    #0879E8,
                    #063F91
                ) !important;
        }


        div.st-key-gsms_metric_total_purchases button {

            background:
                linear-gradient(
                    120deg,
                    #FFB000,
                    #E65A00
                ) !important;
        }


        div.st-key-gsms_metric_low_stock_products button {

            background:
                linear-gradient(
                    120deg,
                    #18BDA4,
                    #087E79
                ) !important;
        }


        /* ==================================
           RESPONSIVE CARD DESIGN
        ================================== */

        @media (max-width: 900px) {

            div[class*="st-key-gsms_metric_"] button {

                min-height: 175px !important;

                padding: 17px !important;
            }

            div[class*="st-key-gsms_metric_"]
            button p:nth-of-type(1) {

                font-size: 31px !important;
            }

            div[class*="st-key-gsms_metric_"]
            button p:nth-of-type(1) strong {

                font-size: 31px !important;
            }

            div[class*="st-key-gsms_metric_"]
            button p:nth-of-type(2) {

                font-size: 16px !important;
            }
        }

        </style>
        """,
        unsafe_allow_html=True,
    )


# ==========================================
# RENDER METRIC CARD
# ==========================================

def render_metric_card(
    label: str,
    value: str,
    detail: str = "",
) -> None:
    """Render a premium, colorful and clickable GSMS metric card."""

    _apply_card_styles()

    target_page = CARD_NAVIGATION.get(label)

    allowed_pages = st.session_state.get(
        "allowed_navigation_pages", []
    )

    card_key = re.sub(
        r"[^a-z0-9]+",
        "_",
        str(label).lower(),
    ).strip("_")

    icon = CARD_ICONS.get(label, "📊")

    # Number first, card name second,
    # and description third.
    # No heading symbols or hash characters.

    card_text = (
        f"**{value}**\n\n"
        f"**{label}**\n\n"
        f"{detail}"
    )

    # ======================================
    # CLICKABLE CARD
    # ======================================

    if target_page and target_page in allowed_pages:

        st.button(
            card_text,
            key=f"gsms_metric_{card_key}",
            use_container_width=True,
            on_click=_navigate_to_page,
            args=(target_page,),
        )

    # ======================================
    # NON-CLICKABLE FALLBACK CARD
    # ======================================

    else:

        theme = CARD_THEMES.get(label, "blue")

        gradient = CARD_GRADIENTS.get(
            theme,
            CARD_GRADIENTS["blue"],
        )

        graphic = CARD_GRAPHICS.get(
            label,
            "📊",
        )

        st.markdown(
            f"""
            <div style="
                position:relative;
                overflow:hidden;
                min-height:190px;
                padding:20px 22px;
                border-radius:19px;
                background:{gradient};
                color:white;
                box-shadow:
                    0 8px 20px rgba(20,40,80,0.13);
            ">

                <div style="
                    position:absolute;
                    right:12px;
                    bottom:-16px;
                    font-size:105px;
                    opacity:0.13;
                    pointer-events:none;
                ">
                    {graphic}
                </div>

                <div style="
                    position:relative;
                    z-index:2;
                ">

                    <div style="
                        font-size:38px;
                        font-weight:850;
                        line-height:1.2;
                        margin-bottom:9px;
                    ">
                        {escape(str(value))}
                    </div>

                    <div style="
                        font-size:19px;
                        font-weight:800;
                        line-height:1.35;
                        margin-bottom:5px;
                    ">
                        {escape(str(label))}
                    </div>

                    <div style="
                        font-size:14px;
                        font-weight:450;
                        line-height:1.5;
                    ">
                        {escape(str(detail))}
                    </div>

                </div>

            </div>
            """,
            unsafe_allow_html=True,
        )
