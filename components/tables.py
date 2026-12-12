
"""Reusable professional table rendering for dashboard data."""

import pandas as pd
import streamlit as st


def render_table(
    title: str,
    rows: list[dict],
    columns: list[str],
    empty_message: str,
) -> None:
    """Render a clean and professional dashboard table."""

    st.subheader(title)

    # Handle empty data
    if rows is None:
        st.warning("Data is currently unavailable.")
        return

    if not rows:
        st.info(empty_message)
        return

    # Convert records into a DataFrame
    frame = pd.DataFrame(rows)

    # Display only requested columns that exist
    available = [column for column in columns if column in frame.columns]

    if not available:
        st.warning("No matching table columns are available.")
        return

    frame = frame[available]

    # Improve column headings
    frame.columns = [
        column.replace("_", " ").title()
        for column in frame.columns
    ]

    # Display table
    st.dataframe(
        frame,
        use_container_width=True,
        hide_index=True,
        height=min(400, 45 + (len(frame) * 35)),
    )
