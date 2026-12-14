"""Haider Stores - Premium navy and champagne-gold sidebar navigation."""

import html
from pathlib import Path

import streamlit as st

from auth.permissions import normalize_role


# ==========================================
# NAVIGATION - EXISTING ROLE PERMISSIONS
# ==========================================

NAVIGATION = {
    "admin": [
        "Dashboard",
        "Products",
        "Categories",
        "Suppliers",
        "Customers",
        "Purchases",
        "Point of Sale",
        "Sales History",
        "Inventory",
        "Reports",
        "User Management",
    ],
    "manager": [
        "Dashboard",
        "Products",
        "Categories",
        "Suppliers",
        "Customers",
        "Purchases",
        "Point of Sale",
        "Sales History",
        "Inventory",
        "Reports",
    ],
    "cashier": [
        "Dashboard",
        "Products",
        "Customers",
        "Point of Sale",
        "Sales History",
    ],
}

# Icons are presentation-only: the actual page values remain unchanged,
# so app.py routing and role permissions continue to work exactly as before.
NAVIGATION_ICONS = {
    "Dashboard": "🏠",
    "Products": "📦",
    "Categories": "🗂️",
    "Suppliers": "🚚",
    "Customers": "👥",
    "Purchases": "🛒",
    "Point of Sale": "🧾",
    "Sales History": "📊",
    "Inventory": "🏬",
    "Reports": "📈",
    "User Management": "👤",
}


# ==========================================
# BRAND SETTINGS
# ==========================================

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"

# Prefer transparent PNG if available; otherwise use the existing JPEG.
PNG_LOGO_PATH = ASSETS_DIR / "logo.png"
JPEG_LOGO_PATH = ASSETS_DIR / "logo.jpeg"
LOGO_PATH = PNG_LOGO_PATH if PNG_LOGO_PATH.exists() else JPEG_LOGO_PATH


# ==========================================
# NAVIGATION FUNCTION
# ==========================================

def get_navigation(role: str | None) -> list[str]:
    """Return navigation items for the normalized staff role."""
    normalized = normalize_role(role)
    return NAVIGATION.get(normalized, [])


# ==========================================
# PREMIUM SIDEBAR STYLES
# ==========================================

def _apply_sidebar_styles() -> None:
    """Apply the Haider Stores navy and shining-gold visual theme."""

    st.markdown(
        """
        <style>
        /* Main sidebar surface */
        [data-testid="stSidebar"] {
            background: #0B1930 !important;
            border-right: 1px solid rgba(221, 183, 105, 0.30);
        }

        [data-testid="stSidebar"] > div:first-child {
            background:
                radial-gradient(
                    circle at 12% 4%,
                    rgba(220, 178, 94, 0.16),
                    transparent 29%
                ),
                radial-gradient(
                    circle at 92% 68%,
                    rgba(56, 91, 139, 0.22),
                    transparent 34%
                ),
                linear-gradient(
                    160deg,
                    #101F38 0%,
                    #0B1930 55%,
                    #081426 100%
                ) !important;
            position: relative;
            isolation: isolate;
        }

        /* Subtle decorative gold rings */
        [data-testid="stSidebar"] > div:first-child::before {
            content: "";
            position: absolute;
            width: 210px;
            height: 210px;
            right: -125px;
            top: 205px;
            border: 1px solid rgba(225, 190, 119, 0.10);
            border-radius: 50%;
            box-shadow:
                0 0 0 18px rgba(225, 190, 119, 0.025),
                0 0 0 38px rgba(225, 190, 119, 0.018);
            pointer-events: none;
            z-index: 0;
            pointer-events: none !important;
        }

        [data-testid="stSidebar"] > div:first-child::after {
            content: "";
            position: absolute;
            width: 150px;
            height: 150px;
            left: -105px;
            bottom: 65px;
            border: 1px solid rgba(225, 190, 119, 0.08);
            border-radius: 50%;
            pointer-events: none;
            z-index: 0;
            pointer-events: none !important;
        }

        [data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
            position: relative;
            z-index: 2;
        }

        /* Keep the native Streamlit navigation fully interactive. */
        [data-testid="stSidebar"] [data-testid="stRadio"],
        [data-testid="stSidebar"] div[role="radiogroup"],
        [data-testid="stSidebar"] div[role="radiogroup"] label,
        [data-testid="stSidebar"] div[role="radiogroup"] label * {
            position: relative;
            z-index: 5 !important;
            pointer-events: auto !important;
        }

        /* Sidebar text and separators */
        [data-testid="stSidebar"] p {
            color: #E8EDF5 !important;
        }

        [data-testid="stSidebar"] hr {
            border-color: rgba(222, 187, 116, 0.20) !important;
        }

        /* Brand header */
        .haider-brand {
            text-align: center;
            padding: 4px 8px 19px 8px;
            margin: 0 0 18px 0;
            border-bottom: 1px solid rgba(222, 187, 116, 0.24);
        }

        .haider-brand-title {
            background: linear-gradient(
                110deg,
                #B8873D 0%,
                #F8E6B2 28%,
                #D6AD61 52%,
                #FFF1C9 72%,
                #B8873D 100%
            );
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent !important;
            font-size: 21px;
            font-weight: 900;
            letter-spacing: 2.1px;
            margin-top: 7px;
            text-shadow: 0 2px 14px rgba(221, 183, 105, 0.12);
        }

        .haider-brand-subtitle {
            color: #CDB887 !important;
            font-size: 9px;
            font-weight: 700;
            letter-spacing: 2px;
            margin-top: 6px;
        }

        .haider-brand-line {
            width: 76px;
            height: 2px;
            border-radius: 10px;
            background: linear-gradient(
                90deg,
                transparent,
                #B8873D,
                #FFF0C2,
                #B8873D,
                transparent
            );
            margin: 13px auto 0 auto;
            box-shadow: 0 0 12px rgba(235, 199, 125, 0.38);
        }

        /* Logo placement */
        [data-testid="stSidebar"] [data-testid="stImage"] {
            display: flex;
            justify-content: center;
            margin: 2px auto 8px auto !important;
        }

        [data-testid="stSidebar"] [data-testid="stImage"] img {
            width: 100% !important;
            max-width: 154px !important;
            max-height: 118px !important;
            object-fit: contain !important;
            border-radius: 14px;
        }

        /* Captions / section labels */
        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
            color: #C6B27F !important;
            font-size: 10px !important;
            font-weight: 800 !important;
            letter-spacing: 1.7px !important;
            margin-top: 11px;
            margin-bottom: 9px;
        }

        /* Staff profile card */
        .haider-user {
            background: linear-gradient(
                135deg,
                rgba(255,255,255,0.085),
                rgba(255,255,255,0.025)
            );
            border: 1px solid rgba(222, 187, 116, 0.22);
            border-left: 3px solid #D6AD61;
            border-radius: 13px;
            padding: 14px 13px;
            margin: 9px 0 22px 0;
            box-shadow: 0 8px 22px rgba(0,0,0,0.16);
        }

        .haider-user-label {
            color: #B9C5D5;
            font-size: 9px;
            font-weight: 800;
            letter-spacing: 1.5px;
            margin-bottom: 7px;
        }

        .haider-user-name {
            color: #FFFFFF;
            font-size: 14px;
            font-weight: 800;
            line-height: 1.4;
            overflow-wrap: anywhere;
        }

        .haider-user-role {
            display: inline-block;
            color: #F1D99F;
            font-size: 10px;
            font-weight: 800;
            margin-top: 8px;
            padding: 5px 10px;
            background: rgba(214, 173, 97, 0.13);
            border: 1px solid rgba(214, 173, 97, 0.25);
            border-radius: 20px;
        }

        /* Navigation menu */
        [data-testid="stSidebar"] div[role="radiogroup"] {
            gap: 5px !important;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] label {
            display: flex !important;
            align-items: center !important;
            width: 100% !important;
            padding: 9px 11px !important;
            border-radius: 10px !important;
            background: transparent !important;
            border: 1px solid transparent !important;
            transition: all 0.18s ease !important;
            cursor: pointer !important;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] label p {
            color: #DCE5F0 !important;
            font-size: 13px !important;
            font-weight: 550 !important;
        }

        [data-testid="stSidebar"] div[role="radiogroup"] label:hover {
            background: rgba(255,255,255,0.075) !important;
            border-color: rgba(222, 187, 116, 0.16) !important;
        }

        /* Selected page - champagne gold */
        [data-testid="stSidebar"] div[role="radiogroup"]
        label:has(input:checked) {
            background: linear-gradient(
                105deg,
                #F3D99D 0%,
                #D6AD61 48%,
                #B8873D 100%
            ) !important;
            border: 1px solid rgba(255, 239, 196, 0.72) !important;
            box-shadow:
                0 5px 16px rgba(0,0,0,0.22),
                0 0 14px rgba(214, 173, 97, 0.16) !important;
        }

        [data-testid="stSidebar"] div[role="radiogroup"]
        label:has(input:checked) p {
            color: #172238 !important;
            font-weight: 850 !important;
        }

        [data-testid="stSidebar"] div[role="radiogroup"]
        label input {
            accent-color: #B8873D !important;
        }

        /* Footer */
        .haider-sidebar-footer {
            text-align: center;
            border-top: 1px solid rgba(222, 187, 116, 0.20);
            padding-top: 14px;
            margin-top: 22px;
            color: #AEBBCD;
            font-size: 9px;
            line-height: 1.9;
            letter-spacing: 0.7px;
        }

        .haider-sidebar-footer strong {
            background: linear-gradient(90deg, #B8873D, #F8E6B2, #C69A50);
            -webkit-background-clip: text;
            background-clip: text;
            color: transparent !important;
            font-size: 11px;
            font-weight: 900;
            letter-spacing: 1.8px;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )


# ==========================================
# RENDER SIDEBAR
# ==========================================

def render_sidebar(full_name: str, role: str) -> str:
    """Render Haider Stores sidebar and return selected page."""

    safe_name = html.escape(str(full_name))
    normalized_role = normalize_role(role)

    role_names = {
        "admin": "Administrator",
        "manager": "Store Manager",
        "cashier": "Cashier",
    }

    safe_role = html.escape(
        role_names.get(normalized_role, "Staff Member")
    )

    navigation = get_navigation(role)

    if not navigation:
        st.error("No navigation permissions found for this role.")
        return ""

    # Preserve role-based navigation permissions.
    st.session_state["allowed_navigation_pages"] = navigation

    # Preserve dashboard-card navigation.
    pending_page = st.session_state.pop(
        "pending_navigation_page",
        None,
    )

    if pending_page in navigation:
        st.session_state["navigation_page"] = pending_page

    # Reset invalid selection after role changes.
    if st.session_state.get("navigation_page") not in navigation:
        st.session_state["navigation_page"] = navigation[0]

    with st.sidebar:
        _apply_sidebar_styles()

        # Brand logo
        if LOGO_PATH.exists():
            st.image(str(LOGO_PATH), width=170)
        else:
            st.markdown(
                """
                <div style="
                    text-align:center;
                    color:#E7CC91;
                    font-size:38px;
                    font-weight:900;
                    letter-spacing:2px;
                    padding:12px 0 4px 0;
                ">HS</div>
                """,
                unsafe_allow_html=True,
            )

        st.html(
            """
            <div class="haider-brand">
                <div class="haider-brand-title">HAIDER STORES</div>
                <div class="haider-brand-subtitle">
                    QUALITY • TRUST • CONVENIENCE
                </div>
                <div class="haider-brand-line"></div>
            </div>
            """
        )

        # Staff profile
        st.caption("STAFF WORKSPACE")

        st.html(
            f"""
            <div class="haider-user">
                <div class="haider-user-label">SIGNED IN AS</div>
                <div class="haider-user-name">{safe_name}</div>
                <div class="haider-user-role">{safe_role}</div>
            </div>
            """
        )

        # Main navigation
        st.caption("MAIN MENU")

        selected = st.radio(
            "Navigation",
            navigation,
            format_func=lambda page: f"{NAVIGATION_ICONS.get(page, '•')}  {page}",
            label_visibility="collapsed",
            key="navigation_page",
        )

        # Footer
        st.html(
            """
            <div class="haider-sidebar-footer">
                <strong>HAIDER STORES</strong><br>
                Store Management System<br>
                QUALITY • TRUST • CONVENIENCE
            </div>
            """
        )

    return selected
