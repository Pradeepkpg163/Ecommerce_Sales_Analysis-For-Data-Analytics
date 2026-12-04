"""
modules/data_loader.py
Dataset ingestion, caching, dynamic type detection, and data profiling.
"""

import os
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
import numpy as np
import pandas as pd
import streamlit as st


# Project root path
PROJECT_ROOT = Path("D:/Ecommerce_Sales_Analysis")
DEFAULT_RAW_DATASET = PROJECT_ROOT / "Dataset" / "Raw" / "Online_Retail.xlsx"
DEFAULT_PROCESSED_DATASET = PROJECT_ROOT / "Dataset" / "Processed" / "Cleaned_Online_Retail.csv"


@st.cache_data(show_spinner="Loading default dataset (Online Retail)...")
def load_default_dataset() -> pd.DataFrame:
    """
    Loads the official UCI Online Retail dataset from D:/Ecommerce_Sales_Analysis.
    Uses cached data to ensure fast reload across user sessions.
    """
    if DEFAULT_RAW_DATASET.exists():
        try:
            df = pd.read_excel(DEFAULT_RAW_DATASET, engine="openpyxl")
            return df
        except Exception as e:
            # Fallback to processed CSV if available
            if DEFAULT_PROCESSED_DATASET.exists():
                return pd.read_csv(DEFAULT_PROCESSED_DATASET)
            raise e
    elif DEFAULT_PROCESSED_DATASET.exists():
        return pd.read_csv(DEFAULT_PROCESSED_DATASET)
    else:
        raise FileNotFoundError(f"Neither {DEFAULT_RAW_DATASET} nor {DEFAULT_PROCESSED_DATASET} was found.")


def load_uploaded_file(uploaded_file, sheet_name: Optional[str] = None) -> Tuple[pd.DataFrame, Optional[List[str]]]:
    """
    Loads a user-uploaded file (CSV, XLSX, or XLS).
    Attempts multiple encodings for CSV files.
    Returns the DataFrame and, for Excel files, a list of available sheet names.
    """
    file_name = uploaded_file.name.lower()
    sheet_names = None

    if file_name.endswith(".csv"):
        encodings = ["utf-8", "latin1", "iso-8859-1", "cp1252"]
        last_error = None
        for enc in encodings:
            try:
                uploaded_file.seek(0)
                df = pd.read_csv(uploaded_file, encoding=enc)
                return df, None
            except Exception as e:
                last_error = e
                continue
        raise ValueError(f"Unable to read CSV file with standard encodings: {last_error}")

    elif file_name.endswith((".xlsx", ".xls")):
        uploaded_file.seek(0)
        excel_file = pd.ExcelFile(uploaded_file, engine="openpyxl" if file_name.endswith(".xlsx") else None)
        sheet_names = excel_file.sheet_names
        target_sheet = sheet_name if (sheet_name and sheet_name in sheet_names) else sheet_names[0]
        uploaded_file.seek(0)
        df = pd.read_excel(uploaded_file, sheet_name=target_sheet)
        return df, sheet_names

    else:
        raise ValueError(f"Unsupported file format: {uploaded_file.name}. Please upload CSV, XLSX, or XLS.")


def get_column_types(df: pd.DataFrame) -> Dict[str, List[str]]:
    """
    Dynamically identifies numeric, categorical, and datetime columns.
    """
    if df.empty:
        return {"numeric": [], "categorical": [], "datetime": []}

    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    datetime_cols = df.select_dtypes(include=["datetime64", "datetimetz"]).columns.tolist()
    categorical_cols = [c for c in df.columns if c not in numeric_cols and c not in datetime_cols]

    return {
        "numeric": numeric_cols,
        "categorical": categorical_cols,
        "datetime": datetime_cols,
    }


def get_data_quality_summary(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Generates high-level and per-column data quality statistics.
    """
    total_rows = len(df)
    total_cols = len(df.columns)
    total_cells = total_rows * total_cols
    memory_mb = round(df.memory_usage(deep=True).sum() / (1024 * 1024), 2)
    
    total_missing = int(df.isna().sum().sum())
    missing_pct = round((total_missing / total_cells * 100), 2) if total_cells > 0 else 0.0

    total_duplicates = int(df.duplicated().sum())
    duplicates_pct = round((total_duplicates / total_rows * 100), 2) if total_rows > 0 else 0.0

    col_stats = []
    for col in df.columns:
        s = df[col]
        dtype_str = str(s.dtype)
        null_count = int(s.isna().sum())
        null_pct = round((null_count / total_rows * 100), 2) if total_rows > 0 else 0.0
        unique_count = int(s.nunique(dropna=True))
        
        # Sample non-null value
        valid_sample = s.dropna().iloc[0] if s.notna().any() else "N/A"
        if isinstance(valid_sample, (pd.Timestamp, np.datetime64)):
            sample_str = str(valid_sample)[:19]
        elif isinstance(valid_sample, float):
            sample_str = f"{valid_sample:.2f}"
        else:
            sample_str = str(valid_sample)[:30]

        col_stats.append({
            "Column": col,
            "Type": dtype_str,
            "Non-Null Count": total_rows - null_count,
            "Missing Count": null_count,
            "Missing %": null_pct,
            "Unique Count": unique_count,
            "Sample Value": sample_str,
        })

    col_stats_df = pd.DataFrame(col_stats)

    return {
        "total_rows": total_rows,
        "total_cols": total_cols,
        "memory_mb": memory_mb,
        "total_missing": total_missing,
        "missing_pct": missing_pct,
        "total_duplicates": total_duplicates,
        "duplicates_pct": duplicates_pct,
        "col_stats_df": col_stats_df,
    }


def detect_ecommerce_dataset(df: pd.DataFrame) -> Tuple[bool, Dict[str, str]]:
    """
    Checks if DataFrame contains standard e-commerce transaction columns.
    Matches case-insensitively.
    Returns (is_ecommerce, column_mapping).
    """
    col_lookup = {c.lower().replace(" ", "").replace("_", ""): c for c in df.columns}
    
    mapping = {}
    
    # Check for Invoice / Order identifier
    for key in ["invoiceno", "invoice", "orderid", "orderno", "transactionid"]:
        if key in col_lookup:
            mapping["invoice"] = col_lookup[key]
            break

    # Check for Quantity
    for key in ["quantity", "qty", "units", "quantityordered"]:
        if key in col_lookup:
            mapping["quantity"] = col_lookup[key]
            break

    # Check for Price
    for key in ["unitprice", "price", "itemprice", "salesprice", "amount"]:
        if key in col_lookup:
            mapping["unitprice"] = col_lookup[key]
            break

    # Optional columns
    for key in ["invoicedate", "orderdate", "date", "timestamp"]:
        if key in col_lookup:
            mapping["date"] = col_lookup[key]
            break

    for key in ["customerid", "customer", "customerno", "clientid"]:
        if key in col_lookup:
            mapping["customer"] = col_lookup[key]
            break

    for key in ["description", "productname", "itemdescription", "product", "item"]:
        if key in col_lookup:
            mapping["description"] = col_lookup[key]
            break

    for key in ["country", "region", "market", "state"]:
        if key in col_lookup:
            mapping["country"] = col_lookup[key]
            break

    # Dataset is qualified as e-commerce if it has invoice/order, quantity, and price
    is_ecommerce = ("invoice" in mapping and "quantity" in mapping and "unitprice" in mapping)
    
    return is_ecommerce, mapping


def init_session_state():
    """
    Ensures that all standard Streamlit session state keys exist.
    """
    if "raw_df" not in st.session_state:
        st.session_state["raw_df"] = None
    if "dataset_name" not in st.session_state:
        st.session_state["dataset_name"] = "Online Retail (Default Sample)"
    if "working_df" not in st.session_state:
        st.session_state["working_df"] = None
    if "cleaned_df" not in st.session_state:
        st.session_state["cleaned_df"] = None
    if "cleaning_history" not in st.session_state:
        st.session_state["cleaning_history"] = []
    if "generated_charts" not in st.session_state:
        st.session_state["generated_charts"] = []
    if "selected_source" not in st.session_state:
        st.session_state["selected_source"] = "sample"
