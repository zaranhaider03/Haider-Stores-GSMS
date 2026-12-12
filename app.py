
"""Entry point for the General Store Management System."""

import streamlit as st

from config import get_settings
from auth.authentication import (
    get_staff_session,
    login_staff,
    logout_staff,
    refresh_staff_session,
    save_staff_session,
    should_refresh_session,
)
from components.sidebar import render_sidebar
from pages.dashboard import render_dashboard
from pages.protected_placeholder import render_protected_placeholder
from pages.categories import render_categories
from pages.products import render_products
from pages.suppliers import render_suppliers
from pages.customers import render_customers
from pages.pos import render_pos
from pages.purchases import render_purchases
from pages.sales_history import render_sales_history
from pages.inventory import render_inventory
from pages.reports import render_reports
from pages.user_management import render_user_management

st.set_page_config(
    page_title="General Store Management System",
    page_icon="🏪",
    layout="wide",
)

st.markdown(
    """
    <style>
    /* Main application background */
    .stApp {
        background: #f4f7fb;
    }

    /* Main content spacing */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #071a33 0%, #0d2b4e 100%);
        border-right: 1px solid #173a63;
    }

    [data-testid="stSidebar"] * {
        color: #eaf2fb;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        border-radius: 8px;
        padding: 6px 8px;
        margin: 2px 0;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label[data-selected="true"] {
        background: #1e5a8a;
    }

    /* Brand */
    .gsms-brand {
        display: flex;
        align-items: center;
        gap: 10px;
        margin: 8px 0 18px;
        color: #ffffff;
    }

    .gsms-brand-mark {
        width: 42px;
        height: 42px;
        border-radius: 12px;
        display: grid;
        place-items: center;
        background: #20b9d6;
        color: #071a33;
        font-weight: 800;
    }

    .gsms-brand span {
        color: #9bb8d2;
    }

    .gsms-user {
        background: rgba(255,255,255,0.07);
        border-radius: 10px;
        padding: 10px 12px;
        margin-bottom: 12px;
    }

    .gsms-user span {
        color: #9bb8d2;
    }

    /* Professional metric cards */
    .gsms-metric-card {
        min-height: 145px;
        background: #ffffff;
        border: 1px solid #e2eaf2;
        border-left: 4px solid #20b9d6;
        border-radius: 12px;
        padding: 20px 22px;
        box-shadow: 0 4px 16px rgba(15, 50, 84, 0.05);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }

    .gsms-metric-card:hover {
        transform: translateY(-3px);
        box-shadow: 0 9px 22px rgba(15, 50, 84, 0.10);
    }

    .gsms-metric-label {
        color: #64748b;
        font-size: 0.82rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.055em;
    }

    .gsms-metric-value {
        color: #102f50;
        font-size: 2.15rem;
        font-weight: 800;
        line-height: 1.25;
        margin: 12px 0 6px;
    }

    .gsms-metric-detail {
        color: #8493a5;
        font-size: 0.82rem;
        line-height: 1.5;
    }

    /* Section headings */
    h1, h2, h3 {
        color: #102f50;
        font-weight: 700;
    }

    /* Buttons */
    .stButton > button,
    .stFormSubmitButton > button {
        border-radius: 8px;
        font-weight: 600;
    }

    /* Data tables */
    [data-testid="stDataFrame"] {
        border: 1px solid #e2eaf2;
        border-radius: 10px;
        overflow: hidden;
    }

    </style>
    """,
    unsafe_allow_html=True,
)

try:
    get_settings()
except RuntimeError as exc:
    st.error(str(exc))
    st.stop()

session = get_staff_session()

if session is not None and should_refresh_session(session):
    session, refresh_error = refresh_staff_session(session)
    if refresh_error:
        st.error(refresh_error)

if session is None:

    # Premium sign-in screen styling
    st.markdown(
        """
        <style>
        /* Login background */
        .stApp,
        [data-testid="stAppViewContainer"] {
            background-color: #071426 !important;
            background-image:
                radial-gradient(
                    ellipse at 50% 5%,
                    rgba(197, 158, 75, 0.19),
                    transparent 42%
                ),
                radial-gradient(
                    ellipse at 5% 90%,
                    rgba(35, 76, 112, 0.24),
                    transparent 42%
                ),
                radial-gradient(
                    ellipse 85% 65% at 100% 0%,
                    transparent 69%,
                    rgba(229, 199, 125, 0.20) 70%,
                    transparent 70.5%
                ),
                radial-gradient(
                    ellipse 75% 60% at 100% 0%,
                    transparent 76%,
                    rgba(229, 199, 125, 0.12) 77%,
                    transparent 77.5%
                ) !important;
        }

        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"],
        .main,
        .block-container {
            background: transparent !important;
        }

        .block-container {
            padding-top: 5rem !important;
            padding-bottom: 3rem !important;
        }

        /* Logo */
        .login-logo {
            text-align: center;
            margin-bottom: 12px;
        }

        .login-logo svg {
            width: 82px;
            height: 82px;
            filter: drop-shadow(0 0 12px rgba(229, 199, 125, 0.30));
        }

        /* Store branding */
        .login-brand {
            text-align: center;
            color: #F5D98D;
            font-size: 2rem;
            font-weight: 800;
            letter-spacing: 4px;
            margin-top: 8px;
            text-shadow:
                0 0 8px rgba(229, 199, 125, 0.65),
                0 0 20px rgba(229, 199, 125, 0.25);
        }

        .login-subtitle {
            text-align: center;
            color: #AFC0D2;
            font-size: 0.76rem;
            letter-spacing: 3px;
            margin-top: 5px;
            margin-bottom: 32px;
        }

        .login-heading {
            color: #F5D98D;
            text-align: center;
            font-size: 1.45rem;
            font-weight: 700;
            margin-bottom: 5px;
            text-shadow: 0 0 12px rgba(229, 199, 125, 0.28);
        }

        .login-description {
            color: #AFC0D2;
            text-align: center;
            font-size: 0.88rem;
            margin-bottom: 24px;
        }

        /* Compact login form */
        [data-testid="stForm"] {
            background: rgba(13, 32, 55, 0.92) !important;
            border: 1px solid rgba(229, 199, 125, 0.38) !important;
            border-radius: 16px !important;
            padding: 25px 27px 22px !important;
            box-shadow:
                0 12px 40px rgba(0, 0, 0, 0.30),
                0 0 18px rgba(229, 199, 125, 0.08) !important;
        }

        [data-testid="stForm"] label {
            color: #E8D9B7 !important;
            font-size: 0.84rem !important;
            font-weight: 600 !important;
        }

        [data-testid="stForm"] input {
            background: #091A2E !important;
            color: #F5F0E5 !important;
            border: 1px solid #38506A !important;
            border-radius: 8px !important;
            min-height: 38px !important;
            font-size: 0.88rem !important;
        }

        [data-testid="stForm"] input:focus {
            border-color: #E5C77D !important;
            box-shadow: 0 0 0 1px #E5C77D !important;
        }

        /* Gold sign-in button */
        [data-testid="stFormSubmitButton"] button {
            background: linear-gradient(
                135deg,
                #F5D98D,
                #C49A45
            ) !important;
            color: #102238 !important;
            border: none !important;
            border-radius: 8px !important;
            min-height: 40px !important;
            font-size: 0.92rem !important;
            font-weight: 800 !important;
            letter-spacing: 0.5px !important;
            transition: all 0.2s ease;
        }

        [data-testid="stFormSubmitButton"] button:hover {
            background: linear-gradient(
                135deg,
                #FFE9A8,
                #D9B45E
            ) !important;
            box-shadow: 0 0 18px rgba(229, 199, 125, 0.30);
            transform: translateY(-1px);
        }

        /* Login error messages */
        [data-testid="stAlert"] {
            border-radius: 9px;
        }

        /* Footer */
        .login-footer {
            text-align: center;
            color: #71869D;
            font-size: 0.73rem;
            margin-top: 24px;
            letter-spacing: 0.5px;
        }

        </style>
        """,
        unsafe_allow_html=True,
    )

    # Centered login layout
    login_left, login_center, login_right = st.columns(
        [1, 1.15, 1]
    )

    with login_center:

        
        # Store logo
        st.markdown(
            """
            <div style="
                display: flex;
                justify-content: center;
                margin-bottom: 12px;
            ">
                <div style="
                    width: 76px;
                    height: 76px;
                    border: 2px solid #E5C77D;
                    border-radius: 20px;
                    background: linear-gradient(145deg, #173653, #091A2E);
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 42px;
                    box-shadow: 0 0 22px rgba(229, 199, 125, 0.25);
                ">
                    🏪
                </div>
            </div>

            <div class="login-brand">HAIDER STORES</div>

            <div class="login-subtitle">
                GENERAL STORE MANAGEMENT SYSTEM
            </div>

            <div class="login-heading">
                Staff Sign In
            </div>

            <div class="login-description">
                Sign in to access your store management dashboard.
            </div>
            """,
            unsafe_allow_html=True,
        )
# Store logo
        

        with st.form("staff_login"):
            email = st.text_input("Staff email")
            password = st.text_input(
                "Password",
                type="password",
            )

            submitted = st.form_submit_button(
                "Sign in",
                use_container_width=True,
            )

        if submitted:
            authenticated, error = login_staff(email, password)

            if error:
                st.error(error)
            elif authenticated is not None:
                save_staff_session(authenticated)
                st.rerun()

        st.markdown(
            """
            <div class="login-footer">
                SECURE STAFF ACCESS &nbsp; • &nbsp; HAIDER STORES
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.stop()

selected_page = render_sidebar(session.full_name, session.role)

with st.sidebar:
    if st.button("Logout", use_container_width=True):
        logout_staff()
        st.rerun()

if selected_page == "Dashboard":
    render_dashboard(session)

elif selected_page == "Categories":
    render_categories(session)

elif selected_page == "Products":
    render_products(session)

elif selected_page == "Suppliers":
    render_suppliers(session)

elif selected_page == "Customers":
    render_customers(session)

elif selected_page == "Purchases":
    render_purchases(session)

elif selected_page == "Point of Sale":
    render_pos(session)

elif selected_page == "Sales History":
    render_sales_history(session)

elif selected_page == "Inventory":
    render_inventory(session)

elif selected_page == "Reports":
    render_reports(session)

elif selected_page == "User Management":
    render_user_management(session)

else:
    render_protected_placeholder(session, selected_page)
