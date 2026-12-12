"""Small read helpers for schema-validated Supabase tables."""

from typing import Any

from database.connection import get_supabase_client


def fetch_rows(table_name: str, columns: str = "*", limit: int = 100) -> list[dict[str, Any]]:
    """Fetch rows from an existing public table with an authenticated client."""

    if not table_name.isidentifier():
        raise ValueError("Invalid table name")
    if limit < 1 or limit > 1000:
        raise ValueError("limit must be between 1 and 1000")

    response = (
        get_supabase_client()
        .table(table_name)
        .select(columns)
        .limit(limit)
        .execute()
    )
    return response.data or []
