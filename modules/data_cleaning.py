"""
modules/data_cleaning.py
Interactive data cleaning functions, missing value strategies,
duplicate handling, type conversion, and domain presets.
"""

from typing import Dict, List, Optional, Tuple, Any, Union
import numpy as np
import pandas as pd


def handle_missing_values(
    df: pd.DataFrame,
    strategy: str,
    columns: Optional[List[str]] = None,
    custom_value: Optional[Any] = None,
) -> Tuple[pd.DataFrame, int, str]:
    """
    Handles missing values based on user-selected strategy.
    
    Strategies:
    - 'Drop Rows with Missing Values'
    - 'Fill with Mean (Numeric only)'
    - 'Fill with Median (Numeric only)'
    - 'Fill with Mode (Most Frequent)'
    - 'Fill with Custom Constant'
    - 'Forward Fill (ffill)'
    - 'Backward Fill (bfill)'
    """
    df_clean = df.copy()
    initial_rows = len(df_clean)
    target_cols = columns if (columns and len(columns) > 0) else df_clean.columns.tolist()

    if strategy == "Drop Rows with Missing Values":
        df_clean = df_clean.dropna(subset=target_cols)
        rows_affected = initial_rows - len(df_clean)
        msg = f"Dropped {rows_affected:,} row(s) containing missing values in columns: {', '.join(target_cols[:3])}{'...' if len(target_cols) > 3 else ''}."
        return df_clean, rows_affected, msg

    elif strategy == "Fill with Mean (Numeric only)":
        num_cols = df_clean[target_cols].select_dtypes(include=[np.number]).columns.tolist()
        if not num_cols:
            return df_clean, 0, "No numeric columns selected for Mean imputation."
        
        cells_affected = 0
        for col in num_cols:
            missing_count = int(df_clean[col].isna().sum())
            if missing_count > 0:
                mean_val = df_clean[col].mean()
                df_clean[col] = df_clean[col].fillna(mean_val)
                cells_affected += missing_count
        msg = f"Imputed {cells_affected:,} missing cell(s) with column mean across {len(num_cols)} numeric column(s)."
        return df_clean, cells_affected, msg

    elif strategy == "Fill with Median (Numeric only)":
        num_cols = df_clean[target_cols].select_dtypes(include=[np.number]).columns.tolist()
        if not num_cols:
            return df_clean, 0, "No numeric columns selected for Median imputation."
        
        cells_affected = 0
        for col in num_cols:
            missing_count = int(df_clean[col].isna().sum())
            if missing_count > 0:
                med_val = df_clean[col].median()
                df_clean[col] = df_clean[col].fillna(med_val)
                cells_affected += missing_count
        msg = f"Imputed {cells_affected:,} missing cell(s) with column median across {len(num_cols)} numeric column(s)."
        return df_clean, cells_affected, msg

    elif strategy == "Fill with Mode (Most Frequent)":
        cells_affected = 0
        for col in target_cols:
            missing_count = int(df_clean[col].isna().sum())
            if missing_count > 0:
                modes = df_clean[col].mode(dropna=True)
                if not modes.empty:
                    mode_val = modes.iloc[0]
                    df_clean[col] = df_clean[col].fillna(mode_val)
                    cells_affected += missing_count
        msg = f"Imputed {cells_affected:,} missing cell(s) with most frequent value (Mode)."
        return df_clean, cells_affected, msg

    elif strategy == "Fill with Custom Constant":
        cells_affected = 0
        fill_val = custom_value if custom_value is not None else "Unknown"
        for col in target_cols:
            missing_count = int(df_clean[col].isna().sum())
            if missing_count > 0:
                df_clean[col] = df_clean[col].fillna(fill_val)
                cells_affected += missing_count
        msg = f"Filled {cells_affected:,} missing cell(s) with constant '{fill_val}'."
        return df_clean, cells_affected, msg

    elif strategy == "Forward Fill (ffill)":
        cells_before = int(df_clean[target_cols].isna().sum().sum())
        df_clean[target_cols] = df_clean[target_cols].ffill()
        cells_after = int(df_clean[target_cols].isna().sum().sum())
        cells_affected = cells_before - cells_after
        msg = f"Forward-filled {cells_affected:,} cell(s)."
        return df_clean, cells_affected, msg

    elif strategy == "Backward Fill (bfill)":
        cells_before = int(df_clean[target_cols].isna().sum().sum())
        df_clean[target_cols] = df_clean[target_cols].bfill()
        cells_after = int(df_clean[target_cols].isna().sum().sum())
        cells_affected = cells_before - cells_after
        msg = f"Backward-filled {cells_affected:,} cell(s)."
        return df_clean, cells_affected, msg

    else:
        return df_clean, 0, f"Unrecognized missing value strategy: {strategy}"


def handle_duplicates(
    df: pd.DataFrame,
    subset: Optional[List[str]] = None,
    keep: str = "first",
) -> Tuple[pd.DataFrame, int, str]:
    """
    Identifies and removes duplicate records.
    keep: 'first', 'last', or False.
    """
    df_clean = df.copy()
    initial_rows = len(df_clean)
    target_subset = subset if (subset and len(subset) > 0) else None

    duplicates_count = int(df_clean.duplicated(subset=target_subset, keep=keep).sum())
    
    if duplicates_count == 0:
        return df_clean, 0, "No duplicate records found."

    df_clean = df_clean.drop_duplicates(subset=target_subset, keep=keep)
    rows_dropped = initial_rows - len(df_clean)
    msg = f"Successfully removed {rows_dropped:,} duplicate record(s) (keeping '{keep}')."
    return df_clean, rows_dropped, msg


def convert_column_datatype(
    df: pd.DataFrame,
    column: str,
    target_type: str,
    datetime_format: Optional[str] = None,
) -> Tuple[pd.DataFrame, bool, str]:
    """
    Converts a column's data type with robust error handling.
    """
    df_clean = df.copy()
    if column not in df_clean.columns:
        return df_clean, False, f"Column '{column}' not found."

    try:
        if target_type == "Numeric (Float)":
            df_clean[column] = pd.to_numeric(df_clean[column], errors="coerce")
            msg = f"Converted '{column}' to float numeric."
        elif target_type == "Numeric (Integer)":
            df_clean[column] = pd.to_numeric(df_clean[column], errors="coerce").round().astype("Int64")
            msg = f"Converted '{column}' to nullable Int64 integer."
        elif target_type == "Datetime":
            if datetime_format:
                df_clean[column] = pd.to_datetime(df_clean[column], format=datetime_format, errors="coerce")
            else:
                df_clean[column] = pd.to_datetime(df_clean[column], errors="coerce")
            msg = f"Converted '{column}' to datetime."
        elif target_type == "String / Text":
            df_clean[column] = df_clean[column].astype(str)
            msg = f"Converted '{column}' to string text."
        elif target_type == "Category":
            df_clean[column] = df_clean[column].astype("category")
            msg = f"Converted '{column}' to categorical type."
        elif target_type == "Boolean":
            df_clean[column] = df_clean[column].astype(bool)
            msg = f"Converted '{column}' to boolean."
        else:
            return df_clean, False, f"Unsupported target type '{target_type}'."

        return df_clean, True, msg

    except Exception as e:
        return df_clean, False, f"Type conversion failed for '{column}': {str(e)}"


def filter_numeric_range(
    df: pd.DataFrame,
    column: str,
    min_val: float,
    max_val: float,
) -> Tuple[pd.DataFrame, int, str]:
    """
    Filters rows where column values fall within [min_val, max_val].
    """
    df_clean = df.copy()
    if column not in df_clean.columns:
        return df_clean, 0, f"Column '{column}' not found."

    initial_rows = len(df_clean)
    mask = (df_clean[column] >= min_val) & (df_clean[column] <= max_val)
    df_clean = df_clean[mask]
    dropped = initial_rows - len(df_clean)
    msg = f"Filtered '{column}' to range [{min_val}, {max_val}]. Removed {dropped:,} row(s) outside bounds."
    return df_clean, dropped, msg


def apply_ecommerce_preset(
    df: pd.DataFrame,
    mapping: Dict[str, str],
    drop_unregistered_customers: bool = False,
) -> Tuple[pd.DataFrame, Dict[str, Any], str]:
    """
    One-click cleaning preset tailored for E-Commerce Retail transaction datasets:
    1. Removes cancellations (InvoiceNo starting with 'C' or negative Quantity).
    2. Filters out Quantity <= 0 and UnitPrice <= 0.
    3. Strips whitespace on product descriptions.
    4. Handles missing customer IDs (optional drop or keep as Int64).
    5. Computes TotalSales = Quantity * UnitPrice.
    6. Converts InvoiceDate to datetime.
    """
    df_clean = df.copy()
    initial_rows = len(df_clean)

    inv_col = mapping.get("invoice")
    qty_col = mapping.get("quantity")
    price_col = mapping.get("unitprice")
    date_col = mapping.get("date")
    desc_col = mapping.get("description")
    cust_col = mapping.get("customer")

    cancellations_removed = 0
    invalid_qty_removed = 0
    invalid_price_removed = 0
    missing_cust_removed = 0

    # 1. Cancellations
    if inv_col and inv_col in df_clean.columns:
        inv_str = df_clean[inv_col].astype(str)
        c_mask = inv_str.str.startswith("C", na=False)
        cancellations_removed = int(c_mask.sum())
        df_clean = df_clean[~c_mask]

    # 2. Positive Quantity
    if qty_col and qty_col in df_clean.columns:
        df_clean[qty_col] = pd.to_numeric(df_clean[qty_col], errors="coerce")
        qty_mask = df_clean[qty_col] > 0
        invalid_qty_removed = int((~qty_mask).sum())
        df_clean = df_clean[qty_mask]

    # 3. Positive UnitPrice
    if price_col and price_col in df_clean.columns:
        df_clean[price_col] = pd.to_numeric(df_clean[price_col], errors="coerce")
        price_mask = df_clean[price_col] > 0
        invalid_price_removed = int((~price_mask).sum())
        df_clean = df_clean[price_mask]

    # 4. Strip text descriptions
    if desc_col and desc_col in df_clean.columns:
        df_clean[desc_col] = df_clean[desc_col].astype(str).str.strip()

    # 5. Customer IDs
    if cust_col and cust_col in df_clean.columns:
        if drop_unregistered_customers:
            missing_cust_removed = int(df_clean[cust_col].isna().sum())
            df_clean = df_clean.dropna(subset=[cust_col])
            df_clean[cust_col] = df_clean[cust_col].astype(int)
        else:
            df_clean[cust_col] = pd.to_numeric(df_clean[cust_col], errors="coerce").astype("Int64")

    # 6. Parse date
    if date_col and date_col in df_clean.columns:
        df_clean[date_col] = pd.to_datetime(df_clean[date_col], errors="coerce")

    # 7. TotalSales feature engineering
    if qty_col in df_clean.columns and price_col in df_clean.columns:
        df_clean["TotalSales"] = df_clean[qty_col] * df_clean[price_col]

    final_rows = len(df_clean)
    total_removed = initial_rows - final_rows

    stats = {
        "initial_rows": initial_rows,
        "final_rows": final_rows,
        "total_removed": total_removed,
        "cancellations_removed": cancellations_removed,
        "invalid_qty_removed": invalid_qty_removed,
        "invalid_price_removed": invalid_price_removed,
        "missing_cust_removed": missing_cust_removed,
    }

    msg = (
        f"E-Commerce Preset Applied: Cleaned {total_removed:,} invalid records. "
        f"Remaining active valid records: {final_rows:,}."
    )
    return df_clean, stats, msg
