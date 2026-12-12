
"""Premium supplier management page."""

import pandas as pd
import streamlit as st

from auth.authentication import StaffSession, get_authenticated_database_client
from services.master_data_service import DataAccessError, SupplierService


def _inject_supplier_styles() -> None:
    st.markdown(
        """
        <style>
        .stApp,
        [data-testid="stAppViewContainer"] {
            background-color: #071426 !important;
            background-image:
                radial-gradient(ellipse at 90% 5%,
                    rgba(197, 158, 75, 0.18), transparent 38%),
                radial-gradient(ellipse at 5% 90%,
                    rgba(35, 76, 112, 0.25), transparent 40%),
                radial-gradient(ellipse 80% 65% at 100% 0%,
                    transparent 69%, rgba(229, 199, 125, 0.20) 70%,
                    transparent 70.5%),
                radial-gradient(ellipse 75% 60% at 100% 0%,
                    transparent 76%, rgba(229, 199, 125, 0.12) 77%,
                    transparent 77.5%) !important;
        }

        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"],
        .main,
        .block-container {
            background: transparent !important;
        }

        .supplier-heading {
            font-size: 33px;
            font-weight: 850;
            letter-spacing: 1px;
            background: linear-gradient(
                100deg, #fff4c7, #f2d477, #d9aa42, #fff0b0
            );
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            filter: drop-shadow(0 0 10px rgba(229, 199, 125, .30));
            margin-bottom: 4px;
        }

        .supplier-subtitle {
            color: #b9c9d9;
            font-size: 14px;
            margin-bottom: 24px;
        }

        .supplier-section {
            color: #f4d987;
            font-size: 21px;
            font-weight: 800;
            margin: 12px 0 5px 0;
            text-shadow: 0 0 12px rgba(229, 199, 125, .20);
        }

        .supplier-caption {
            color: #aebfd0;
            font-size: 13px;
            margin-bottom: 18px;
        }

        [data-testid="stMetric"] {
            background: linear-gradient(135deg, #122b43, #0b1b30);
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

        .stTabs [data-baseweb="tab-list"] {
            gap: 12px;
            border-bottom: 1px solid rgba(229, 199, 125, .35);
            padding: 8px 4px 13px 4px;
        }

        .stTabs [data-baseweb="tab"] {
            background: linear-gradient(145deg, #10243b, #0a192c);
            border: 1px solid rgba(229, 199, 125, .45);
            border-radius: 11px;
            padding: 12px 23px;
            color: #f4dfaa;
            font-weight: 700;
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

        .stTextInput label,
        .stTextArea label,
        .stCheckbox label {
            color: #ead69e !important;
            font-weight: 600 !important;
        }

        .stTextInput input,
        .stTextArea textarea {
            background-color: #10243b !important;
            color: #f1ead8 !important;
            border: 1px solid rgba(229, 199, 125, .42) !important;
            border-radius: 9px !important;
        }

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

        [data-testid="stDataFrame"] {
            border: 1px solid rgba(229, 199, 125, .35);
            border-radius: 12px;
            overflow: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_suppliers(session: StaffSession) -> None:
    _inject_supplier_styles()

    st.markdown(
        '<div class="supplier-heading">✦ SUPPLIER MANAGEMENT</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="supplier-subtitle">'
        'Manage supplier profiles, contact details and business records.'
        '</div>',
        unsafe_allow_html=True,
    )

    service = SupplierService(
        get_authenticated_database_client(session),
        session.role,
    )

    search = st.text_input(
        "Search Suppliers",
        placeholder="Search by supplier name...",
        key="supplier_search",
    )

    try:
        rows = service.list_suppliers(search)

    except (PermissionError, DataAccessError) as exc:
        st.error(str(exc))
        return

    if rows is None:
        rows = []

    frame = pd.DataFrame(rows)

    # Supplier overview
    total_suppliers = len(rows)

    active_suppliers = sum(
        1 for row in rows if bool(row.get("is_active"))
    )

    inactive_suppliers = total_suppliers - active_suppliers

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("TOTAL SUPPLIERS", total_suppliers)

    with col2:
        st.metric("ACTIVE SUPPLIERS", active_suppliers)

    with col3:
        st.metric("INACTIVE SUPPLIERS", inactive_suppliers)

    st.write("")

    # Supplier directory
    st.markdown(
        '<div class="supplier-section">Supplier Directory</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="supplier-caption">'
        'Browse supplier records and their contact information.'
        '</div>',
        unsafe_allow_html=True,
    )

    if frame.empty:
        st.info("No suppliers are available.")

    else:
        st.dataframe(
            frame[
                [
                    "supplier_id",
                    "supplier_name",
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
        st.caption("Cashiers have read-only access to supplier records.")
        return

    st.write("")

    tab_add, tab_edit = st.tabs(
        ["✦  ADD SUPPLIER", "✦  EDIT SUPPLIER"]
    )

    # ADD SUPPLIER
    with tab_add:
        st.markdown(
            '<div class="supplier-section">Register New Supplier</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="supplier-caption">'
            'Add a new supplier to your store records.'
            '</div>',
            unsafe_allow_html=True,
        )

        with st.container(border=True):
            with st.form("add_supplier"):

                col1, col2 = st.columns(2)

                with col1:
                    name = st.text_input(
                        "Supplier Name",
                        placeholder="Enter supplier name",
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
                        "Active Supplier",
                        value=True,
                    )

                address = st.text_area(
                    "Supplier Address",
                    placeholder="Enter complete address...",
                    height=110,
                )

                submitted = st.form_submit_button(
                    "✦  ADD SUPPLIER",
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

                    st.success("Supplier added successfully.")
                    st.rerun()

                except (ValueError, DataAccessError) as exc:
                    st.error(str(exc))

    # EDIT SUPPLIER
    with tab_edit:
        st.markdown(
            '<div class="supplier-section">Update Supplier Profile</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="supplier-caption">'
            'Select an existing supplier to update their information.'
            '</div>',
            unsafe_allow_html=True,
        )

        if not rows:
            st.info("No supplier is available to edit.")

        else:
            choices = {
                f"{row['supplier_name']} ({row['supplier_id']})":
                    int(row["supplier_id"])
                for row in rows
            }

            with st.container(border=True):
                label = st.selectbox(
                    "Select Supplier",
                    list(choices),
                    key="edit_supplier",
                )

                supplier_id = choices[label]

                selected = next(
                    row for row in rows
                    if int(row["supplier_id"]) == supplier_id
                )

                with st.form("edit_supplier"):

                    col1, col2 = st.columns(2)

                    with col1:
                        name = st.text_input(
                            "Supplier Name",
                            value=selected["supplier_name"],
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
                            "Active Supplier",
                            value=bool(selected["is_active"]),
                        )

                    address = st.text_area(
                        "Supplier Address",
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
                            supplier_id,
                            name,
                            phone,
                            email,
                            address,
                            is_active,
                        )

                        st.success("Supplier updated successfully.")
                        st.rerun()

                    except (ValueError, DataAccessError) as exc:
                        st.error(str(exc))
