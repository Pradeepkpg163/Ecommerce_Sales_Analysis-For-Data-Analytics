"""
pages/2_Data_Cleaning.py
Interactive Data Cleaning, Missing Value Imputation, Deduplication, and Domain Presets.
"""

from datetime import datetime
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
    detect_ecommerce_dataset,
    init_session_state,
)
from modules.data_cleaning import (
    handle_missing_values,
    handle_duplicates,
    convert_column_datatype,
    filter_numeric_range,
    apply_ecommerce_preset,
)
from modules.export import dataframe_to_csv_bytes, dataframe_to_excel_bytes

st.set_page_config(page_title="Data Cleaning Studio", page_icon="🧹", layout="wide")
init_session_state()

if st.session_state["raw_df"] is None:
    st.session_state["raw_df"] = load_default_dataset()
    st.session_state["working_df"] = st.session_state["raw_df"].copy()

df = st.session_state["working_df"]
is_ecommerce, ecom_map = detect_ecommerce_dataset(df)

st.title("🧹 Data Cleaning & Preprocessing Studio")
st.markdown(
    f"**Active Dataset:** `{st.session_state['dataset_name']}` | "
    f"**Active Records:** `{len(df):,}` | "
    f"**Applied Transformations:** `{len(st.session_state['cleaning_history'])}`"
)
st.write("Diagnose data quality issues, impute missing values, eliminate duplicates, cast data types, and run automated cleaning pipelines.")
st.divider()

# Quality Summary Before Actions
quality = get_data_quality_summary(df)
q1, q2, q3, q4 = st.columns(4)
q1.metric("Active Records", f"{quality['total_rows']:,}")
q2.metric("Missing Cells", f"{quality['total_missing']:,}", f"{quality['missing_pct']}% of data")
q3.metric("Duplicate Rows", f"{quality['total_duplicates']:,}", f"{quality['duplicates_pct']}% of data")
q4.metric("Memory Usage", f"{quality['memory_mb']} MB")

st.divider()

# TABBED CLEANING WORKFLOWS
clean_tab1, clean_tab2, clean_tab3, clean_tab4, clean_tab5 = st.tabs([
    "🚀 E-Commerce Preset",
    "🩹 Missing Values",
    "👯 Duplicate Records",
    "🔄 Data Type Cast",
    "✂️ Range / Outlier Filter",
])


# --- TAB 1: E-COMMERCE PRESET ---
with clean_tab1:
    st.subheader("Automated E-Commerce Cleaning Pipeline")
    if is_ecommerce:
        st.write(
            "This preset executes standard retail data engineering rules: "
            "removes cancellation invoices ('C' prefix), purges negative/zero quantities and prices, "
            "strips product description whitespace, cleans customer IDs, and creates `TotalSales`."
        )
        drop_unreg = st.checkbox(
            "Also drop transactions with unregistered / missing Customer ID (Standard for Customer Lifetime Analysis)",
            value=False,
            help="Uncheck to retain guest checkout transactions and convert CustomerID to nullable integer.",
        )
        if st.button("⚡ Execute E-Commerce Cleaning Preset", type="primary"):
            with st.spinner("Executing E-Commerce cleaning rules..."):
                cleaned_df, stats, msg = apply_ecommerce_preset(df, ecom_map, drop_unregistered_customers=drop_unreg)
                st.session_state["working_df"] = cleaned_df
                st.session_state["cleaning_df"] = cleaned_df.copy()
                st.session_state["cleaning_history"].append(
                    f"[{datetime.now().strftime('%H:%M:%S')}] {msg} (Removed: {stats['total_removed']:,} records)"
                )
                st.success(msg)
                st.rerun()
    else:
        st.info("E-Commerce preset is inactive because this dataset does not contain standard retail columns (Invoice, Quantity, UnitPrice).")


# --- TAB 2: MISSING VALUES ---
with clean_tab2:
    st.subheader("Missing Value Remediation")
    
    col_missing = df.isna().sum()
    cols_with_nulls = col_missing[col_missing > 0].index.tolist()

    if not cols_with_nulls:
        st.success("🎉 No missing values detected in the current working dataset!")
    else:
        st.write(f"The following **{len(cols_with_nulls)}** columns contain missing values:")
        null_df = pd.DataFrame({
            "Column": cols_with_nulls,
            "Missing Count": [int(col_missing[c]) for c in cols_with_nulls],
            "Missing %": [round(float(col_missing[c] / len(df) * 100), 2) for c in cols_with_nulls],
            "Data Type": [str(df[c].dtype) for c in cols_with_nulls],
        })
        st.dataframe(null_df, use_container_width=True)

        m_col1, m_col2 = st.columns([1, 1])
        with m_col1:
            target_null_cols = st.multiselect(
                "Select columns to apply strategy to:",
                options=cols_with_nulls,
                default=cols_with_nulls,
            )
            strategy = st.selectbox(
                "Select Remediation Strategy:",
                options=[
                    "Drop Rows with Missing Values",
                    "Fill with Mean (Numeric only)",
                    "Fill with Median (Numeric only)",
                    "Fill with Mode (Most Frequent)",
                    "Fill with Custom Constant",
                    "Forward Fill (ffill)",
                    "Backward Fill (bfill)",
                ],
            )
            custom_const = None
            if strategy == "Fill with Custom Constant":
                custom_const = st.text_input("Enter custom constant value:", value="Unknown")

        with m_col2:
            st.write(" ")
            st.write(" ")
            if st.button("Apply Missing Value Strategy", type="primary", use_container_width=True):
                if not target_null_cols:
                    st.warning("Please select at least one column.")
                else:
                    cleaned_df, affected, msg = handle_missing_values(
                        df, strategy=strategy, columns=target_null_cols, custom_value=custom_const
                    )
                    st.session_state["working_df"] = cleaned_df
                    st.session_state["cleaning_history"].append(
                        f"[{datetime.now().strftime('%H:%M:%S')}] Missing Values: {msg}"
                    )
                    st.success(msg)
                    st.rerun()


# --- TAB 3: DUPLICATE RECORDS ---
with clean_tab3:
    st.subheader("Duplicate Record Detection & Removal")
    dup_count = int(df.duplicated().sum())

    st.write(f"Identified **{dup_count:,}** exact duplicate rows across all columns.")

    d_col1, d_col2 = st.columns([1, 1])
    with d_col1:
        subset_cols = st.multiselect(
            "Columns to evaluate for duplicates (leave blank for all columns):",
            options=df.columns.tolist(),
            default=[],
        )
        keep_option = st.selectbox(
            "Which duplicate occurrence to keep:",
            options=["first", "last"],
            format_func=lambda x: f"Keep {x.capitalize()} occurrence (drop others)",
        )

    with d_col2:
        st.write(" ")
        st.write(" ")
        if st.button("Remove Duplicate Records", type="primary", use_container_width=True):
            cleaned_df, removed, msg = handle_duplicates(
                df, subset=subset_cols if subset_cols else None, keep=keep_option
            )
            st.session_state["working_df"] = cleaned_df
            st.session_state["cleaning_history"].append(
                f"[{datetime.now().strftime('%H:%M:%S')}] Deduplication: {msg}"
            )
            st.success(msg)
            st.rerun()


# --- TAB 4: DATA TYPE CONVERSION ---
with clean_tab4:
    st.subheader("Attribute Type Casting & Standardization")
    tc1, tc2, tc3 = st.columns(3)
    with tc1:
        cast_col = st.selectbox("Select column to cast:", options=df.columns.tolist())
    with tc2:
        target_t = st.selectbox(
            "Select target data type:",
            options=["Numeric (Float)", "Numeric (Integer)", "Datetime", "String / Text", "Category", "Boolean"],
        )
    with tc3:
        st.write(" ")
        st.write(" ")
        if st.button("Convert Data Type", type="primary", use_container_width=True):
            cleaned_df, success, msg = convert_column_datatype(df, cast_col, target_t)
            if success:
                st.session_state["working_df"] = cleaned_df
                st.session_state["cleaning_history"].append(
                    f"[{datetime.now().strftime('%H:%M:%S')}] Type Cast: {msg}"
                )
                st.success(msg)
                st.rerun()
            else:
                st.error(msg)


# --- TAB 5: RANGE / OUTLIER FILTER ---
with clean_tab5:
    st.subheader("Filter Numeric Range & Outliers")
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not num_cols:
        st.info("No numeric columns available in current dataset.")
    else:
        fc1, fc2, fc3 = st.columns(3)
        with fc1:
            filter_col = st.selectbox("Select numeric column:", options=num_cols)
        
        col_min = float(df[filter_col].min())
        col_max = float(df[filter_col].max())

        with fc2:
            min_input = st.number_input("Minimum Threshold:", value=col_min)
        with fc3:
            max_input = st.number_input("Maximum Threshold:", value=col_max)

        if st.button("Apply Range Filter", type="primary"):
            cleaned_df, dropped, msg = filter_numeric_range(df, filter_col, min_input, max_input)
            st.session_state["working_df"] = cleaned_df
            st.session_state["cleaning_history"].append(
                f"[{datetime.now().strftime('%H:%M:%S')}] Outlier Filter: {msg}"
            )
            st.success(msg)
            st.rerun()


# --- CLEANING AUDIT TRAIL & EXPORT ---
st.divider()
st.subheader("📋 Cleaning Transformation Audit Trail")

if st.session_state["cleaning_history"]:
    for entry in st.session_state["cleaning_history"]:
        st.markdown(f"- {entry}")
else:
    st.info("No cleaning transformations applied yet. Dataset is currently in original state.")

st.divider()
st.subheader("💾 Export Cleaned Dataset")
exp_c1, exp_c2, exp_c3 = st.columns(3)

with exp_c1:
    csv_bytes = dataframe_to_csv_bytes(st.session_state["working_df"])
    st.download_button(
        label="📥 Download Cleaned CSV",
        data=csv_bytes,
        file_name="Cleaned_Dataset.csv",
        mime="text/csv",
        use_container_width=True,
    )

with exp_c2:
    excel_bytes = dataframe_to_excel_bytes(st.session_state["working_df"])
    st.download_button(
        label="📥 Download Cleaned Excel (.xlsx)",
        data=excel_bytes,
        file_name="Cleaned_Dataset.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )

with exp_c3:
    if st.button("🔄 Revert to Original Raw Data", use_container_width=True):
        st.session_state["working_df"] = st.session_state["raw_df"].copy()
        st.session_state["cleaning_history"] = []
        st.success("Reverted working dataset back to original raw state.")
        st.rerun()
