
"""Safe, read-only dashboard queries using the authenticated database client."""

from datetime import datetime, time, timedelta, timezone
from typing import Any
from zoneinfo import ZoneInfo


PAKISTAN_TZ = ZoneInfo("Asia/Karachi")
FEATURED_PRODUCT_LIMIT = 12


def _count(client: Any, table: str) -> int | None:
    """Return an exact table count when access is available."""
    try:
        response = (
            client.table(table)
            .select("*", count="exact")
            .limit(0)
            .execute()
        )
        return response.count
    except Exception:
        return None


def _fetch(
    client: Any,
    table: str,
    columns: str,
    limit: int = 100,
) -> list[dict] | None:
    """Fetch a limited number of rows safely."""
    try:
        response = (
            client.table(table)
            .select(columns)
            .limit(limit)
            .execute()
        )
        return response.data or []
    except Exception:
        return None


def _load_featured_products(client: Any) -> list[dict]:
    """Load the first 12 products with their corresponding image URLs."""

    try:
        products_response = (
            client.table("products")
            .select(
                "product_id, product_name, selling_price, current_stock"
            )
            .order("product_id")
            .limit(FEATURED_PRODUCT_LIMIT)
            .execute()
        )

        products = products_response.data or []

        if not products:
            return []

        product_ids = [
            product["product_id"]
            for product in products
        ]

        images_response = (
            client.table("product_images")
            .select("product_id, image_url, alt_text")
            .in_("product_id", product_ids)
            .execute()
        )

        image_rows = images_response.data or []

        image_lookup = {
            row["product_id"]: row
            for row in image_rows
        }

        for product in products:
            image = image_lookup.get(product["product_id"], {})

            product["image_url"] = image.get("image_url")
            product["image_alt"] = (
                image.get("alt_text")
                or product.get("product_name")
            )

        return products

    except Exception:
        return []



def _fetch_all(
    client: Any,
    table: str,
    columns: str,
) -> list[dict] | None:
    """Fetch all rows in batches to avoid the default row limit."""

    try:
        all_rows = []
        start = 0
        batch_size = 1000

        while True:
            response = (
                client.table(table)
                .select(columns)
                .range(start, start + batch_size - 1)
                .execute()
            )

            rows = response.data or []
            all_rows.extend(rows)

            if len(rows) < batch_size:
                break

            start += batch_size

        return all_rows

    except Exception:
        return None


def _load_analytics(client: Any) -> dict[str, Any]:
    """Prepare chart datasets from completed sales and purchases."""

    orders = _fetch_all(
        client,
        "orders",
        "order_id, order_date, status, total_amount",
    ) or []

    purchases = _fetch_all(
        client,
        "purchases",
        "purchase_id, status, total_amount",
    ) or []

    order_items = _fetch_all(
        client,
        "order_items",
        "order_id, product_id, quantity, line_total",
    ) or []

    products = _fetch_all(
        client,
        "products",
        "product_id, product_name, category_id",
    ) or []

    categories = _fetch_all(
        client,
        "categories",
        "category_id, category_name",
    ) or []

    # Only completed orders and purchases are included.
    completed_orders = [
        row for row in orders
        if row.get("status") == "completed"
    ]

    completed_purchases = [
        row for row in purchases
        if row.get("status") == "completed"
    ]

    completed_order_ids = {
        row["order_id"] for row in completed_orders
    }

    # 1. Daily sales trend.
    daily_sales = {}

    for order in completed_orders:
        order_date = str(order.get("order_date", ""))[:10]

        if not order_date:
            continue

        daily_sales.setdefault(order_date, 0.0)
        daily_sales[order_date] += float(
            order.get("total_amount") or 0
        )

    sales_trend = [
        {
            "date": sale_date,
            "sales": round(amount, 2),
        }
        for sale_date, amount in sorted(daily_sales.items())
    ]

    # Create product and category lookup dictionaries.
    product_lookup = {
        row["product_id"]: row
        for row in products
    }

    category_lookup = {
        row["category_id"]: row["category_name"]
        for row in categories
    }

    # 2. Top selling products.
    product_sales = {}

    # 3. Sales by category.
    category_sales = {}

    for item in order_items:

        if item.get("order_id") not in completed_order_ids:
            continue

        product = product_lookup.get(item.get("product_id"))

        if not product:
            continue

        product_id = product["product_id"]
        product_name = product["product_name"]

        quantity = float(item.get("quantity") or 0)
        revenue = float(item.get("line_total") or 0)

        if product_id not in product_sales:
            product_sales[product_id] = {
                "product": product_name,
                "quantity": 0.0,
                "revenue": 0.0,
            }

        product_sales[product_id]["quantity"] += quantity
        product_sales[product_id]["revenue"] += revenue

        category_id = product.get("category_id")
        category_name = category_lookup.get(category_id)

        if category_name:
            category_sales.setdefault(category_name, 0.0)
            category_sales[category_name] += revenue

    top_products = sorted(
        product_sales.values(),
        key=lambda item: item["quantity"],
        reverse=True,
    )[:10]

    sales_by_category = [
        {
            "category": name,
            "sales": round(amount, 2),
        }
        for name, amount in sorted(
            category_sales.items(),
            key=lambda item: item[1],
            reverse=True,
        )
    ]

    # 4. Purchase versus sales.
    total_sales = sum(
        float(row.get("total_amount") or 0)
        for row in completed_orders
    )

    total_purchases = sum(
        float(row.get("total_amount") or 0)
        for row in completed_purchases
    )

    purchase_vs_sales = [
        {"type": "Sales", "amount": round(total_sales, 2)},
        {"type": "Purchases", "amount": round(total_purchases, 2)},
    ]

    return {
        "sales_trend": sales_trend,
        "top_products": top_products,
        "sales_by_category": sales_by_category,
        "purchase_vs_sales": purchase_vs_sales,
    }




def load_dashboard_summary(client: Any) -> dict[str, Any]:
    """Load dashboard information using the authenticated client."""

    # Calculate today's date using Pakistan local time.
    now = datetime.now(PAKISTAN_TZ)
    today = now.date()

    local_start = datetime.combine(
        today,
        time.min,
        tzinfo=PAKISTAN_TZ,
    )
    local_end = local_start + timedelta(days=1)

    # Convert Pakistan local boundaries to UTC.
    start_utc = local_start.astimezone(timezone.utc).isoformat()
    end_utc = local_end.astimezone(timezone.utc).isoformat()

    # Store overview counts.
    product_count = _count(client, "products")
    category_count = _count(client, "categories")
    customer_count = _count(client, "customers")
    supplier_count = _count(client, "suppliers")
    purchase_count = _count(client, "purchases")

    # Low-stock products.
    low_stock_rows = _fetch(
        client,
        "products",
        "product_id, product_name, current_stock, min_stock_level",
        1000,
    )

    low_stock_items = []

    if low_stock_rows is None:
        low_stock_count = None
    else:
        for row in low_stock_rows:
            current_stock = row.get("current_stock")
            minimum_stock = row.get("min_stock_level")

            if current_stock is None or minimum_stock is None:
                continue

            if float(current_stock) < float(minimum_stock):
                low_stock_items.append(row)

        low_stock_count = len(low_stock_items)

    # Product showcase with images.
    featured_products = _load_featured_products(client)

    # Today's sales and order count.
    today_sales = None
    today_orders = None

    try:
        sales_response = (
            client.table("orders")
            .select("total_amount", count="exact")
            .eq("status", "completed")
            .gte("order_date", start_utc)
            .lt("order_date", end_utc)
            .execute()
        )

        sales_rows = sales_response.data or []

        today_sales = sum(
            float(row.get("total_amount") or 0)
            for row in sales_rows
        )

        today_orders = sales_response.count

    except Exception:
        today_sales = None
        today_orders = None

    # Recent sales.
    recent_sales = None

    try:
        recent_response = (
            client.table("orders")
            .select(
                "order_id, customer_id, user_id, "
                "order_date, status, total_amount"
            )
            .order("order_date", desc=True)
            .limit(10)
            .execute()
        )

        recent_sales = recent_response.data or []

    except Exception:
        recent_sales = None

    # Load dashboard chart analytics.
    analytics = _load_analytics(client)

    return {
        "products": product_count,
        "categories": category_count,
        "customers": customer_count,
        "suppliers": supplier_count,
        "purchases": purchase_count,
        "today_sales": today_sales,
        "today_orders": today_orders,
        "low_stock_count": low_stock_count,
        "low_stock_items": low_stock_items,
        "featured_products": featured_products,
        "recent_sales": recent_sales,
        "analytics": analytics,
    }
