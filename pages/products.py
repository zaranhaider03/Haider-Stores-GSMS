
"""Premium product management page."""

import pandas as pd
import streamlit as st

from auth.authentication import StaffSession, get_authenticated_database_client
from services.master_data_service import (
    CategoryService,
    DataAccessError,
    ProductService,
)


def _inject_product_styles() -> None:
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

        /* Heading */
        .product-heading {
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

        .product-subtitle {
            color: #b9c9d9;
            font-size: 14px;
            margin-bottom: 24px;
        }

        .product-section {
            color: #f4d987;
            font-size: 21px;
            font-weight: 800;
            margin: 12px 0 5px 0;
            text-shadow: 0 0 12px rgba(229, 199, 125, .20);
        }

        .product-caption {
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
        .stSelectbox label,
        .stNumberInput label,
        .stCheckbox label {
            color: #ead69e !important;
            font-weight: 600 !important;
        }

        /* Inputs */
        .stTextInput input,
        .stNumberInput input {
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

        /* Product table */
        [data-testid="stDataFrame"] {
            border: 1px solid rgba(229, 199, 125, .35);
            border-radius: 12px;
            overflow: hidden;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_products(session: StaffSession) -> None:
    _inject_product_styles()

    st.markdown(
        '<div class="product-heading">✦ PRODUCT MANAGEMENT</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="product-subtitle">'
        'Manage your store products, pricing, categories and stock levels.'
        '</div>',
        unsafe_allow_html=True,
    )

    client = get_authenticated_database_client(session)

    product_service = ProductService(client, session.role)
    category_service = CategoryService(client, session.role)

    # Load categories for authorized roles
    category_rows: list[dict] = []
    category_by_id: dict[int, str] = {}

    if session.role in {"admin", "manager"}:
        try:
            category_rows = category_service.list_categories()
            category_by_id = {
                int(row["category_id"]): row["category_name"]
                for row in category_rows
            }

        except (PermissionError, DataAccessError) as exc:
            st.error(str(exc))

    # Search
    search = st.text_input(
        "Search Products",
        placeholder="Search by product name or barcode...",
        key="product_search",
    )

    # Category filter
    category_filter = None

    if category_rows:
        filter_labels = ["All categories"] + [
            f"{name} ({category_id})"
            for category_id, name in category_by_id.items()
        ]

        selected_filter = st.selectbox(
            "Filter by Category",
            filter_labels,
        )

        if selected_filter != "All categories":
            category_filter = int(
                selected_filter.rsplit("(", 1)[1].rstrip(")")
            )

    # Fetch products
    try:
        rows = product_service.list_products(search, category_filter)

    except (PermissionError, DataAccessError) as exc:
        st.error(str(exc))
        return

    if rows is None:
        rows = []

    frame = pd.DataFrame(rows)

    # Calculate stock indicators
    if not frame.empty:
        frame["category_name"] = frame["category_id"].map(
            category_by_id
        )

        frame["low_stock"] = (
            frame["current_stock"].fillna(0)
            < frame["min_stock_level"].fillna(0)
        )

        total_products = len(frame)

        active_products = int(
            frame["is_active"].fillna(False).astype(bool).sum()
        )

        low_stock_products = int(frame["low_stock"].sum())

    else:
        total_products = 0
        active_products = 0
        low_stock_products = 0

    # Product overview
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("TOTAL PRODUCTS", total_products)

    with col2:
        st.metric("ACTIVE PRODUCTS", active_products)

    with col3:
        st.metric("LOW STOCK PRODUCTS", low_stock_products)

    st.write("")

    # Product directory
    st.markdown(
        '<div class="product-section">Product Directory</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="product-caption">'
        'Browse product information, prices and available stock.'
        '</div>',
        unsafe_allow_html=True,
    )

    if frame.empty:
        st.info("No products are available.")

    else:
        display = frame[
            [
                "product_id",
                "product_name",
                "category_name",
                "barcode",
                "purchase_price",
                "selling_price",
                "current_stock",
                "min_stock_level",
                "is_active",
                "low_stock",
            ]
        ].copy()

        # Dark-compatible low-stock highlighting
        def highlight_low_stock(row):
            if row["low_stock"]:
                return [
                    "background-color: #482d32; color: #ffe2b8;"
                    for _ in row
                ]

            return [""] * len(row)

        styler = display.style.apply(
            highlight_low_stock,
            axis=1,
        )

        st.dataframe(
            styler,
            use_container_width=True,
            hide_index=True,
        )

        st.caption(
            "Low-stock rows are highlighted. "
            "Low stock means current stock is below the minimum level."
        )

    # Cashier read-only access
    if session.role not in {"admin", "manager"}:
        st.caption("Cashiers have read-only product access.")
        return

    st.write("")

    # Management tabs
    tab_add, tab_edit = st.tabs(
        ["✦  ADD PRODUCT", "✦  EDIT PRODUCT"]
    )

    # -------------------------------------------------
    # ADD PRODUCT
    # -------------------------------------------------
    with tab_add:
        st.markdown(
            '<div class="product-section">Add New Product</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="product-caption">'
            'Register a new product and configure its pricing and stock level.'
            '</div>',
            unsafe_allow_html=True,
        )

        if not category_rows:
            st.warning(
                "At least one readable category is required."
            )

        else:
            with st.container(border=True):
                with st.form("add_product"):

                    category_label = st.selectbox(
                        "Category",
                        [
                            f"{name} ({category_id})"
                            for category_id, name
                            in category_by_id.items()
                        ],
                    )

                    category_id = int(
                        category_label.rsplit("(", 1)[1].rstrip(")")
                    )

                    col1, col2 = st.columns(2)

                    with col1:
                        name = st.text_input(
                            "Product Name",
                            placeholder="Enter product name",
                        )

                        barcode = st.text_input(
                            "Barcode",
                            placeholder="Enter product barcode",
                        )

                        purchase_price = st.text_input(
                            "Purchase Price",
                            placeholder="Enter purchase price",
                        )

                    with col2:
                        selling_price = st.text_input(
                            "Selling Price",
                            placeholder="Enter selling price",
                        )

                        min_stock_level = st.number_input(
                            "Minimum Stock Level",
                            min_value=0,
                            step=1,
                        )

                        is_active = st.checkbox(
                            "Active Product",
                            value=True,
                        )

                    submitted = st.form_submit_button(
                        "✦  ADD PRODUCT",
                        use_container_width=True,
                        type="primary",
                    )

            if submitted:
                try:
                    product_service.create(
                        category_id,
                        name,
                        barcode,
                        purchase_price,
                        selling_price,
                        int(min_stock_level),
                        is_active,
                    )

                    st.success("Product added successfully.")
                    st.rerun()

                except (ValueError, DataAccessError) as exc:
                    st.error(str(exc))

    # -------------------------------------------------
    # EDIT PRODUCT
    # -------------------------------------------------
    with tab_edit:
        st.markdown(
            '<div class="product-section">Update Product Details</div>',
            unsafe_allow_html=True,
        )

        st.markdown(
            '<div class="product-caption">'
            'Select a product to update its category, pricing and status.'
            '</div>',
            unsafe_allow_html=True,
        )

        if not rows:
            st.info("No product is available to edit.")

        elif not category_rows:
            st.warning(
                "A readable category list is required to edit products."
            )

        else:
            choices = {
                f"{row['product_name']} ({row['product_id']})":
                    int(row["product_id"])
                for row in rows
            }

            with st.container(border=True):
                selected_label = st.selectbox(
                    "Select Product",
                    list(choices),
                    key="edit_product",
                )

                selected_id = choices[selected_label]

                selected = next(
                    row for row in rows
                    if int(row["product_id"]) == selected_id
                )

                category_options = [
                    f"{name} ({category_id})"
                    for category_id, name in category_by_id.items()
                ]

                selected_category_label = next(
                    (
                        label for label in category_options
                        if int(
                            label.rsplit("(", 1)[1].rstrip(")")
                        ) == int(selected["category_id"])
                    ),
                    category_options[0],
                )

                with st.form("edit_product"):

                    category_label = st.selectbox(
                        "Category",
                        category_options,
                        index=category_options.index(
                            selected_category_label
                        ),
                    )

                    category_id = int(
                        category_label.rsplit("(", 1)[1].rstrip(")")
                    )

                    col1, col2 = st.columns(2)

                    with col1:
                        name = st.text_input(
                            "Product Name",
                            value=selected["product_name"],
                        )

                        barcode = st.text_input(
                            "Barcode",
                            value=selected.get("barcode") or "",
                        )

                        purchase_price = st.text_input(
                            "Purchase Price",
                            value=str(selected["purchase_price"]),
                        )

                    with col2:
                        selling_price = st.text_input(
                            "Selling Price",
                            value=str(selected["selling_price"]),
                        )

                        min_stock_level = st.number_input(
                            "Minimum Stock Level",
                            min_value=0,
                            value=int(selected["min_stock_level"]),
                            step=1,
                        )

                        is_active = st.checkbox(
                            "Active Product",
                            value=bool(selected["is_active"]),
                        )

                    submitted = st.form_submit_button(
                        "✦  SAVE CHANGES",
                        use_container_width=True,
                        type="primary",
                    )

                if submitted:
                    try:
                        product_service.update(
                            selected_id,
                            category_id,
                            name,
                            barcode,
                            purchase_price,
                            selling_price,
                            int(min_stock_level),
                            is_active,
                        )

                        st.success(
                            "Product updated. "
                            "Current stock was not modified."
                        )
                        st.rerun()

                    except (ValueError, DataAccessError) as exc:
                        st.error(str(exc))
