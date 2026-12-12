
"""Premium customer management page."""

import pandas as pd
import streamlit as st

from auth.authentication import StaffSession, get_authenticated_database_client
from services.master_data_service import CustomerService, DataAccessError


def _inject_customer_styles() -> None:
    st.markdown(
        """
        <style>
        /* Premium navy background and golden curves */
        .stApp,
        [data-testid="stAppViewContainer"] {
            background-color: #071426 !important;
            background-image:
                radial-gradient(
                    ellipse at 90% 5%,
                    rgba(197, 158, 75, 0.18),
                    transparent 38%
                ),
                radial-gradient(
                    ellipse at 5% 90%,
                    rgba(35, 76, 112, 0.25),
                    transparent 40%
                ),
                radial-gradient(
                    ellipse 80% 65% at 100% 0%,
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

        [data-testid="stMainBlockContainer"] {
            position: relative;
            z-index: 1;
        }

        /* Main heading */
        .customer-heading {
            font-size: 33px;
            font-weight: 850;
            letter-spacing: 1px;
            background: linear-gradient(
                100deg,
                #fff4c7,
                #f2d477,
                #d9aa42,
                #fff0b0
            );
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            filter: drop-shadow(
                0 0 10px rgba(229, 199, 125, .30)
            );
            margin-bottom: 4px;
        }

        .customer-subtitle {
            color: #b9c9d9;
            font-size: 14px;
            margin-bottom: 24px;
        }

        .customer-section {
            color: #f4d987;
            font-size: 21px;
            font-weight: 800;
            margin: 12px 0 5px 0;
            text-shadow: 0 0 12px rgba(229, 199, 125, .20);
        }

        .customer-caption {
            color: #aebfd0;
            font-size: 13px;
            margin-bottom: 18px;
        }

        /* Metric cards */
        [data-testid="stMetric"] {
            background: linear-gradient(
                135deg, #122b43, #0b1b30
            );
            border: 1px solid rgba(229, 199, 125, .42);
            border-radius: 14px;
            padding: 17px;
            box-shadow: 0 5px 18px rgba(0, 0, 0, .15);
        }

        [data-testid="stMetricLabel"] {
            color: #e4cf96 !important;
            font-weight: 600;
        }

        [data-testid="stMetricValue"] {
            color: #ffe7a1 !important;
            font-weight: 800;
        }

        /* Shining gold tabs */
        .stTabs [data-baseweb="tab-list"] {
            gap: 12px;
            border-bottom: 1px solid rgba(229, 199, 125, .35);
            padding: 8px 4px 13px 4px;
        }

        .stTabs [data-baseweb="tab"] {
            background: linear-gradient(
                145deg, #10243b, #0a192c
            );
            border: 1px solid rgba(229, 199, 125, .45);
            border-radius: 11px;
            padding: 12px 23px;
            color: #f4dfaa;
            font-weight: 700;
            transition: all .25s ease;
        }

        .stTabs [data-baseweb="tab"] p {
            color: #f4dfaa !important;
            font-weight: 700 !important;
        }

        .stTabs [data-baseweb="tab"]:hover {
            border-color: #ffe49a;
            box-shadow: 0 0 13px rgba(229, 199, 125, .22);
        }

        .stTabs [aria-selected="true"] {
            background: linear-gradient(
                110deg, #f7e5a5, #d9b45d, #ffe9a7
            ) !important;
            border: 1px solid #fff0b8 !important;
            box-shadow:
                0 0 8px rgba(255, 220, 130, .65),
                0 0 20px rgba(229, 199, 125, .25);
        }

        .stTabs [aria-selected="true"] p {
            color: #102039 !important;
            font-weight: 800 !important;
        }

        .stTabs [data-baseweb="tab-highlight"] {
            background-color: #f5d77f;
            height: 3px;
        }

        /* Form labels */
        .stTextInput label,
        .stTextArea label,
        .stCheckbox label {
            color: #ead69e !important;
            font-weight: 600 !important;
        }

        /* Input fields */
        .stTextInput input,
        .stTextArea textarea {
            background-color: #10243b !important;
            color: #f1ead8 !important;
            border: 1px solid rgba(229, 199, 125, .42) !important;
            border-radius: 9px !important;
        }

        /* Buttons */
        .stButton > button,
        .stFormSubmitButton > button {
            border: 1px solid #d9b96e;
            border-radius: 9px;
            font-weight: 750;
            transition: all .2s ease;
        }

        .stButton > button:hover,
        .stFormSubmitButton > button:hover {
            border-color: #fff0b8;
            box-shadow: 0 0 13px rgba(229, 199, 125, .35);
            transform: translateY(-1px);
        }

        /* Table */
        [data-testid="stDataFrame"] {
            border: 1px solid rgba(229, 199, 125, .35);
            border-radius: 12px;
            overflow: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_customers(session: StaffSession) -> None:
    _inject_customer_styles()

    st.markdown(
        '<div class="customer-heading">✦ CUSTOMER MANAGEMENT</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="customer-subtitle">'
        'Manage customer profiles, contact information and account status.'
        '</div>',
        unsafe_allow_html=True,
    )

    service = CustomerService(
        get_authenticated_database_client(session),
        session.role,
    )

    # Customer search
    search = st.text_input(
        "Search Customers",
        placeholder="Search by customer name...",
        key="customer_search",
    )

    try:
        rows = service.list_customers(search)

    except (PermissionError, DataAccessError) as exc:
        st.error(str(exc))
        return

    if rows is None:
        rows = []

    frame = pd.DataFrame(rows)

    # Customer overview
    total_customers = len(rows)

    active_customers = sum(
        1 for row in rows if bool(row.get("is_active"))
    )

    inactive_customers = total_customers - active_customers

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("TOTAL CUSTOMERS", total_customers)

    with col2:
        st.metric("ACTIVE CUSTOMERS", active_customers)

    with col3:
        st.metric("INACTIVE CUSTOMERS", inactive_customers)

    st.write("")

    # Customer directory
    st.markdown(
        '<div class="customer-section">Customer Directory</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="customer-caption">'
        'Browse customer records and their contact information.'
        '</div>',
        unsafe_allow_html=True,
    )

    if frame.empty:
        st.info("No customers are available.")

    else:
        st.dataframe(
            frame[
                [
                    "customer_id",
                    "customer_name",
                    "phone",
                    "email",
                    "address",
                    "is_active",
                    "created_at",
                ]
            ],
            use_container_width=True,
            hide_index=True,
        )

    # Cashier read-only access
    if session.role not in {"admin", "manager"}:
        st.caption(
            "Cashiers have read-only access to active customer records."
        )
        return

    st.write("")

    # Management tabs
    tab_add, tab_edit = st.tabs(
        ["✦  ADD CUSTOMER", "✦  EDIT CUSTOMER"]
    )

    # -------------------------------------------------
    # ADD CUSTOMER
    # -------------------------------------------------
    with tab_add:
        st.markdown(
            '<div class="customer-section">Register New Customer</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="customer-caption">'
            'Add a new customer profile to your store records.'
            '</div>',
            unsafe_allow_html=True,
        )

        with st.container(border=True):
            with st.form("add_customer"):

                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input(
                        "Customer Name",
                        placeholder="Enter customer full name",
                    )

                    phone = st.text_input(
                        "Phone Number",
                        placeholder="Enter phone number",
                    )

                with col2:
                    email = st.text_input(
                        "Email Address",
                        placeholder="Enter email address",
                    )

                    is_active = st.checkbox(
                        "Active Customer",
                        value=True,
                    )

                address = st.text_area(
                    "Customer Address",
                    placeholder="Enter complete address...",
                    height=110,
                )

                submitted = st.form_submit_button(
                    "✦  ADD CUSTOMER",
                    use_container_width=True,
                    type="primary",
                )

            if submitted:
                try:
                    service.create(
                        name,
                        phone,
                        email,
                        address,
                        is_active,
                    )

                    st.success("Customer added successfully.")
                    st.rerun()

                except (ValueError, DataAccessError) as exc:
                    st.error(str(exc))

    # -------------------------------------------------
    # EDIT CUSTOMER
    # -------------------------------------------------
    with tab_edit:
        st.markdown(
            '<div class="customer-section">Update Customer Profile</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="customer-caption">'
            'Select an existing customer to update their information.'
            '</div>',
            unsafe_allow_html=True,
        )

        if not rows:
            st.info("No customer is available to edit.")

        else:
            choices = {
                f"{row['customer_name']} ({row['customer_id']})":
                    int(row["customer_id"])
                for row in rows
            }

            with st.container(border=True):
                label = st.selectbox(
                    "Select Customer",
                    list(choices),
                    key="edit_customer",
                )

                customer_id = choices[label]

                selected = next(
                    row for row in rows
                    if int(row["customer_id"]) == customer_id
                )

                with st.form("edit_customer"):

                    col1, col2 = st.columns(2)

                    with col1:
                        name = st.text_input(
                            "Customer Name",
                            value=selected["customer_name"],
                        )

                        phone = st.text_input(
                            "Phone Number",
                            value=selected.get("phone") or "",
                        )

                    with col2:
                        email = st.text_input(
                            "Email Address",
                            value=selected.get("email") or "",
                        )

                        is_active = st.checkbox(
                            "Active Customer",
                            value=bool(selected["is_active"]),
                        )

                    address = st.text_area(
                        "Customer Address",
                        value=selected.get("address") or "",
                        height=110,
                    )

                    submitted = st.form_submit_button(
                        "✦  SAVE CHANGES",
                        use_container_width=True,
                        type="primary",
                    )

                if submitted:
                    try:
                        service.update(
                            customer_id,
                            name,
                            phone,
                            email,
                            address,
                            is_active,
                        )

                        st.success("Customer updated successfully.")
                        st.rerun()

                    except (ValueError, DataAccessError) as exc:
                        st.error(str(exc))
