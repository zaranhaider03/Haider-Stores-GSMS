
"""Premium Point of Sale page for HAIDER STORES."""

import streamlit as st

from services.pos_service import POSService


def _apply_pos_styles():
    """Apply premium navy blue and champagne gold theme."""

    st.markdown(
        """
        <style>
        
.stApp {
    background:
        radial-gradient(
            ellipse at 88% 8%,
            rgba(229, 199, 125, 0.16),
            transparent 32%
        ),
        radial-gradient(
            ellipse at 5% 92%,
            rgba(196, 164, 94, 0.13),
            transparent 35%
        ),
        radial-gradient(
            ellipse at 50% 50%,
            rgba(196, 164, 94, 0.035),
            transparent 60%
        ),
        linear-gradient(
            135deg,
            #071426,
            #0B1B30 55%,
            #071426
        );
    background-attachment: fixed;
    color: #EAF0F8;
}
[data-testid="stMainBlockContainer"] {
            padding-top: 1.8rem;
            padding-bottom: 3rem;
            max-width: 1500px;
        }

        [data-testid="stSidebar"] {
            background: #0B1930;
        }

        h1, h2, h3 {
            color: #F4F0E6 !important;
        }

        .pos-hero {
            background: linear-gradient(
                120deg, #102440 0%, #0A172B 65%, #172B43 100%
            );
            border: 1px solid #B99A55;
            border-radius: 18px;
            padding: 27px 30px;
            margin-bottom: 25px;
            box-shadow: 0 8px 30px rgba(0,0,0,.28);
        }

        .pos-title {
            color: #E5C77D;
            font-size: 30px;
            font-weight: 800;
            letter-spacing: 1px;
        }

        .pos-subtitle {
            color: #B8C6D9;
            font-size: 14px;
            margin-top: 6px;
        }

        .pos-section {
            color: #E5C77D;
            font-size: 19px;
            font-weight: 750;
            margin: 12px 0 14px 0;
        }

        .pos-card {
            background: linear-gradient(145deg, #122640, #0C1B30);
            border: 1px solid #263D58;
            border-radius: 15px;
            padding: 18px;
            margin-bottom: 12px;
        }

        .pos-card-label {
            color: #AABBD0;
            font-size: 12px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .pos-card-value {
            color: #E8CB83;
            font-size: 25px;
            font-weight: 800;
            margin-top: 7px;
        }

        .pos-product {
            background: #10243C;
            border: 1px solid #344B65;
            border-radius: 13px;
            padding: 15px;
            margin-bottom: 10px;
        }

        .pos-product-name {
            color: #F2E8D2;
            font-size: 16px;
            font-weight: 700;
        }

        .pos-product-detail {
            color: #AFC0D4;
            font-size: 12px;
            margin-top: 7px;
        }

        .pos-total {
            background: linear-gradient(120deg, #172B43, #0C1B30);
            border: 1px solid #C4A45E;
            border-radius: 16px;
            padding: 22px;
            text-align: center;
            margin: 15px 0;
        }

        .pos-total-label {
            color: #C4B78F;
            font-size: 13px;
            letter-spacing: 2px;
        }

        .pos-total-value {
            color: #F1D58C;
            font-size: 34px;
            font-weight: 850;
            margin-top: 7px;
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
            box-shadow: 0 0 15px rgba(220,185,105,.25);
        }

        div[data-baseweb="select"] > div,
        div[data-baseweb="input"] > div {
            background: #10243C;
            border-color: #344B65;
            color: #F1F4F8;
            border-radius: 9px;
        }

        [data-testid="stDataFrame"] {
            border: 1px solid #344B65;
            border-radius: 12px;
        }

        hr {
            border-color: #31445C !important;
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

        /* Dark top toolbar */
        [data-testid="stHeader"] {
            background: #071426 !important;
        }

        /* Dark search and input fields */
        [data-testid="stTextInput"] input,
        [data-testid="stNumberInput"] input {
            background: #10243C !important;
            color: #F1F4F8 !important;
            border: 1px solid #B99A55 !important;
            border-radius: 9px !important;
        }

        /* Input labels */
        [data-testid="stWidgetLabel"] p {
            color: #D6C9A6 !important;
        }

        /* Success notification */
        [data-testid="stAlert"] {
            background: #102A32 !important;
            border: 1px solid #B99A55 !important;
            color: #E5C77D !important;
        }
         
/* Fix search placeholder visibility */
[data-testid="stTextInput"] input::placeholder {
    color: #AFC0D4 !important;
    opacity: 1 !important;
}

/* Premium dark product dropdown */
[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background-color: #10243C !important;
    border: 1px solid #B99A55 !important;
    color: #F1F4F8 !important;
}

/* Dropdown selected text */
[data-testid="stSelectbox"] [data-baseweb="select"] span {
    color: #F1F4F8 !important;
}

/* Dropdown options menu */
[data-baseweb="popover"] ul,
[data-baseweb="menu"] {
    background-color: #10243C !important;
}

/* Individual dropdown options */
[role="option"] {
    background-color: #10243C !important;
    color: #F1F4F8 !important;
}

/* Dropdown hover */
[role="option"]:hover {
    background-color: #1D3855 !important;
    color: #E5C77D !important;
}
     
/* Premium Champagne Product Dropdown */
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background: #D8C69A !important;
    background-color: #D8C69A !important;
    border: 2px solid #C4A45E !important;
    border-radius: 10px !important;
    box-shadow: 0 0 10px rgba(196,164,94,0.15) !important;
}

/* Selected product text */
div[data-testid="stSelectbox"] div[data-baseweb="select"] span {
    color: #10243C !important;
    font-weight: 700 !important;
}

/* Dropdown arrow */
div[data-testid="stSelectbox"] div[data-baseweb="select"] svg {
    fill: #10243C !important;
    color: #10243C !important;
}

/* Focus effect */
div[data-testid="stSelectbox"] div[data-baseweb="select"]:focus-within {
    border-color: #F1D58C !important;
}
</style>
        """,
        unsafe_allow_html=True,
    )


def _money(value):
    return f"Rs. {float(value):,.2f}"


def render_pos(session):
    """Render the premium Point of Sale interface."""

    _apply_pos_styles()

    # Initialize session state
    if "pos_cart" not in st.session_state:
        st.session_state.pos_cart = []

    if "pos_last_sale" not in st.session_state:
        st.session_state.pos_last_sale = None

    # Page heading
    st.markdown(
        """
        <div class="pos-hero">
            <div class="pos-title">HAIDER STORES | POINT OF SALE</div>
            <div class="pos-subtitle">
                Premium checkout workspace · Sales & Transactions
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Load backend data
    try:
        service = POSService(session)
        products = service.list_products()
        customers = service.list_customers()

    except Exception as exc:
        st.error(f"Unable to load POS data: {exc}")
        return

    products_by_id = {
        int(product["product_id"]): product
        for product in products
    }

    customers_by_id = {
        int(customer["customer_id"]): customer
        for customer in customers
    }

    cart = st.session_state.pos_cart

    # Previous successful sale
    last_sale = st.session_state.pos_last_sale

    if last_sale:
        st.success(
            f"Last sale completed successfully! "
            f"Invoice #{last_sale.get('order_id', 'N/A')} "
            f"| Total: {_money(last_sale.get('total_amount', 0))}"
        )

    # Top summary
    cart_quantity = sum(
        float(item["quantity"]) for item in cart
    )

    st.markdown(
        '<div class="pos-section">Sales Overview</div>',
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Available Products", len(products))

    with col2:
        st.metric("Cart Items", len(cart))

    with col3:
        st.metric("Total Quantity", f"{cart_quantity:g}")

    st.divider()

    # Product section
    st.markdown(
        '<div class="pos-section">01 / Select Products</div>',
        unsafe_allow_html=True,
    )

    search = st.text_input(
        "Search product",
        placeholder="Search by product name or barcode...",
        key="pos_product_search",
    )

    filtered_products = [
        product
        for product in products
        if (
            search.strip().lower() in str(
                product.get("product_name", "")
            ).lower()
            or search.strip().lower() in str(
                product.get("barcode") or ""
            ).lower()
        )
    ]

    if not products:
        st.warning("No active products are available.")
        return

    if not customers:
        st.warning("No active customers are available.")
        return

    if not filtered_products:
        st.info("No matching products found.")
    else:
        filtered_ids = [
            int(product["product_id"])
            for product in filtered_products
        ]

        selected_product_id = st.selectbox(
            "Choose a product",
            options=filtered_ids,
            format_func=lambda pid: (
                f'{products_by_id[pid]["product_name"]}  |  '
                f'{_money(products_by_id[pid]["selling_price"])}  |  '
                f'Stock: {products_by_id[pid]["current_stock"]}'
            ),
            key="pos_selected_product",
        )

        selected_product = products_by_id[selected_product_id]

        product_col, quantity_col, button_col = st.columns(
            [2.2, 1, 1.1]
        )

        with product_col:
            st.markdown(
                f"""
                <div class="pos-product">
                    <div class="pos-product-name">
                        {selected_product["product_name"]}
                    </div>
                    <div class="pos-product-detail">
                        Price: {_money(selected_product["selling_price"])}
                        &nbsp; | &nbsp;
                        Available Stock: {selected_product["current_stock"]}
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with quantity_col:
            quantity = st.number_input(
                "Quantity",
                min_value=0.01,
                value=1.0,
                step=1.0,
                key="pos_add_quantity",
            )

        with button_col:
            st.write("")
            st.write("")
            add_clicked = st.button(
                "＋ Add to Cart",
                use_container_width=True,
            )

        if add_clicked:
            available_stock = float(
                selected_product["current_stock"]
            )

            existing_item = next(
                (
                    item for item in cart
                    if int(item["product_id"]) == selected_product_id
                ),
                None,
            )

            existing_quantity = (
                float(existing_item["quantity"])
                if existing_item else 0
            )

            if existing_quantity + quantity > available_stock:
                st.error("Insufficient stock available.")
            elif available_stock <= 0:
                st.error("This product is out of stock.")
            else:
                if existing_item:
                    existing_item["quantity"] = (
                        existing_quantity + quantity
                    )
                else:
                    cart.append({
                        "product_id": selected_product_id,
                        "quantity": quantity,
                    })

                st.session_state.pos_cart = cart
                st.success("Product added to cart.")
                st.rerun()

    st.divider()

    # Shopping cart
    st.markdown(
        '<div class="pos-section">02 / Shopping Cart</div>',
        unsafe_allow_html=True,
    )

    if not cart:
        st.info("Your shopping cart is empty. Add products to begin.")
        return

    total = 0.0
    updated_cart = []

    for index, item in enumerate(cart):
        product_id = int(item["product_id"])
        product = products_by_id.get(product_id)

        if product is None:
            continue

        unit_price = float(product["selling_price"])
        current_quantity = float(item["quantity"])
        stock = float(product["current_stock"])

        line_total = unit_price * current_quantity
        total += line_total

        with st.container(border=True):
            name_col, qty_col, price_col, remove_col = st.columns(
                [2.2, 1.2, 1.5, 0.8]
            )

            with name_col:
                st.markdown(f"**{product['product_name']}**")
                st.caption(f"Product ID: {product_id}")

            with qty_col:
                new_quantity = st.number_input(
                    "Quantity",
                    min_value=0.01,
                    max_value=max(stock, current_quantity),
                    value=current_quantity,
                    step=1.0,
                    key=f"pos_qty_{product_id}",
                )

            with price_col:
                st.caption("LINE TOTAL")
                st.markdown(
                    f"**{_money(unit_price * new_quantity)}**"
                )

            with remove_col:
                st.write("")
                remove_clicked = st.button(
                    "✕",
                    key=f"pos_remove_{product_id}",
                    help="Remove product",
                )

        if remove_clicked:
            st.session_state.pos_cart = [
                cart_item for cart_item in cart
                if int(cart_item["product_id"]) != product_id
            ]
            st.rerun()

        if new_quantity > stock:
            st.error(
                f"Insufficient stock for {product['product_name']}."
            )

        updated_cart.append({
            "product_id": product_id,
            "quantity": new_quantity,
        })

    st.session_state.pos_cart = updated_cart

    # Recalculate total after quantity edits
    total = sum(
        float(item["quantity"])
        * float(products_by_id[int(item["product_id"])]["selling_price"])
        for item in updated_cart
        if int(item["product_id"]) in products_by_id
    )

    st.markdown(
        f"""
        <div class="pos-total">
            <div class="pos-total-label">GRAND TOTAL</div>
            <div class="pos-total-value">{_money(total)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.divider()

    # Checkout section
    st.markdown(
        '<div class="pos-section">03 / Checkout</div>',
        unsafe_allow_html=True,
    )

    customer_ids = list(customers_by_id.keys())

    selected_customer_id = st.selectbox(
        "Select Customer",
        options=customer_ids,
        format_func=lambda cid: (
            customers_by_id[cid]["customer_name"]
        ),
        key="pos_selected_customer",
    )

    st.markdown(
        f"""
        <div class="pos-card">
            <div class="pos-card-label">Amount to Pay</div>
            <div class="pos-card-value">{_money(total)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    checkout_col, clear_col = st.columns([2, 1])

    with checkout_col:
        complete_clicked = st.button(
            "✓  COMPLETE SALE",
            type="primary",
            use_container_width=True,
        )

    with clear_col:
        clear_clicked = st.button(
            "Clear Cart",
            use_container_width=True,
        )

    if clear_clicked:
        st.session_state.pos_cart = []
        st.rerun()

    if complete_clicked:
        if not updated_cart:
            st.error("Your cart is empty.")
        elif any(
            float(item["quantity"])
            > float(
                products_by_id[int(item["product_id"])]["current_stock"]
            )
            for item in updated_cart
        ):
            st.error("Please correct product quantities before checkout.")
        else:
            try:
                result = service.complete_sale(
                    selected_customer_id,
                    updated_cart,
                )

                st.session_state.pos_last_sale = result
                st.session_state.pos_cart = []

                st.success("Sale completed successfully!")
                st.rerun()

            except Exception as exc:
                st.error(f"Sale could not be completed: {exc}")

    # Last invoice information
    last_sale = st.session_state.pos_last_sale

    if last_sale:
        st.divider()
        st.markdown(
            '<div class="pos-section">Latest Transaction</div>',
            unsafe_allow_html=True,
        )

        invoice_col, amount_col, items_col = st.columns(3)

        with invoice_col:
            st.metric(
                "Invoice ID",
                last_sale.get("order_id", "N/A"),
            )

        with amount_col:
            st.metric(
                "Sale Amount",
                _money(last_sale.get("total_amount", 0)),
            )

        with items_col:
            st.metric(
                "Products Sold",
                last_sale.get("items_count", 0),
            )
