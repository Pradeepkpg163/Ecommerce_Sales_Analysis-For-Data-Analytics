"""
pages/1_Dataset_Explorer.py
Interactive Dataset Explorer, Pagination, Search, and Schema Inspector.
"""

import sys
from pathlib import Path

PROJECT_ROOT = Path("D:/Ecommerce_Sales_Analysis")
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import pandas as pd
import numpy as np

from modules.data_loader import (
    load_default_dataset,
    get_column_types,
    get_data_quality_summary,
    init_session_state,
)

st.set_page_config(page_title="Dataset Explorer", page_icon="🔍", layout="wide")
init_session_state()

# Verify data availability
if st.session_state["raw_df"] is None:
    st.session_state["raw_df"] = load_default_dataset()
    st.session_state["working_df"] = st.session_state["raw_df"].copy()

df = st.session_state["working_df"] if st.session_state["working_df"] is not None else st.session_state["raw_df"]

st.title("🔍 Interactive Dataset Explorer")
st.markdown(f"**Current Dataset:** `{st.session_state['dataset_name']}` | **Total Records:** `{len(df):,}` | **Total Columns:** `{len(df.columns)}`")
st.write("Inspect raw records, filter columns, search values, and analyze attribute distributions.")
st.divider()

# Controls row
ctrl_c1, ctrl_c2, ctrl_c3 = st.columns([1, 1, 2])

with ctrl_c1:
    view_mode = st.selectbox(
        "View Mode:",
        options=["First N Rows (Head)", "Last N Rows (Tail)", "Random Sample", "All Records (Caution for large data)"],
        index=0,
    )

with ctrl_c2:
    if view_mode != "All Records (Caution for large data)":
        num_rows = st.select_slider(
            "Rows to Display:",
            options=[5, 10, 25, 50, 100, 250, 500, 1000],
            value=25,
        )
    else:
        num_rows = len(df)

with ctrl_c3:
    search_query = st.text_input("🔎 Search text in data:", placeholder="Type to search across any text column...")

# Column selection
all_cols = df.columns.tolist()
selected_cols = st.multiselect("Select Columns to Display:", options=all_cols, default=all_cols)

if not selected_cols:
    st.warning("Please select at least one column to display.")
    st.stop()

# Subset columns
display_df = df[selected_cols]

# Apply search query if present
if search_query.strip():
    query_str = search_query.strip().lower()
    # Search across text-convertible columns
    mask = pd.Series([False] * len(display_df), index=display_df.index)
    for col in selected_cols:
        col_series = display_df[col].astype(str).str.lower()
        mask = mask | col_series.str.contains(query_str, na=False)
    display_df = display_df[mask]
    st.info(f"Search results for **'{search_query}'**: Found **{len(display_df):,}** matching rows.")

# Slice according to view mode
if view_mode == "First N Rows (Head)":
    final_view = display_df.head(num_rows)
elif view_mode == "Last N Rows (Tail)":
    final_view = display_df.tail(num_rows)
elif view_mode == "Random Sample":
    sample_size = min(num_rows, len(display_df))
    final_view = display_df.sample(n=sample_size, random_state=42)
else:
    final_view = display_df

st.subheader(f"Displaying {len(final_view):,} Rows")
st.dataframe(final_view, use_container_width=True, height=450)

st.divider()

# Column Schema & Deep Inspection
st.subheader("📋 Attribute Schema & Statistical Profile")
quality = get_data_quality_summary(df)
st.dataframe(quality["col_stats_df"], use_container_width=True)

# Single Column Value Inspector
st.subheader("🔬 Single Column Distribution Inspector")
inspect_col = st.selectbox("Select a column to inspect distinct values:", options=all_cols)

if inspect_col:
    col_c1, col_c2 = st.columns([1, 2])
    with col_c1:
        st.markdown(f"**Data Type:** `{df[inspect_col].dtype}`")
        st.markdown(f"**Unique Values:** `{df[inspect_col].nunique():,}`")
        st.markdown(f"**Missing Count:** `{df[inspect_col].isna().sum():,}` ({df[inspect_col].isna().mean() * 100:.2f}%)")
    with col_c2:
        top_vals = df[inspect_col].value_counts(dropna=False).head(10).reset_index()
        top_vals.columns = [inspect_col, "Frequency"]
        top_vals["Share (%)"] = ((top_vals["Frequency"] / len(df)) * 100).round(2)
        st.dataframe(top_vals, use_container_width=True)
