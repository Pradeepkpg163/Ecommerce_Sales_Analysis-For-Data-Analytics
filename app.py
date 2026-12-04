"""
Smart Data Analytics and Visualization Dashboard Using Python
Main Application Entry Point (Single-File Unified Streamlit Application)
Course: Data Analytics and Visualization (DAV) | MCA Mini Project
"""

import io
import os
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any

# Ensure project root is dynamically configured
PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Safe Matplotlib configuration on Windows
mpl_cache = Path(tempfile.gettempdir()) / "matplotlib_cache"
mpl_cache.mkdir(parents=True, exist_ok=True)
os.environ["MPLCONFIGDIR"] = str(mpl_cache)

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")  # Safe headless backend
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import seaborn as sns


# ==============================================================================
# 1. PAGE SETUP & THEME STYLING
# ==============================================================================
st.set_page_config(
    page_title="Smart Data Analytics Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Apply clean, light styling
st.markdown("""
<style>
    /* Clean Light Theme Styling */
    .metric-box {
        background-color: #F8F9FA;
        border: 1px solid #E9ECEF;
        border-radius: 8px;
        padding: 14px 12px;
        text-align: center;
        margin-bottom: 10px;
        box-shadow: 0 1px 2px rgba(0,0,0,0.04);
    }
    .metric-box-title {
        font-size: 0.78rem;
        text-transform: uppercase;
        color: #6C757D;
        font-weight: 600;
        margin-bottom: 4px;
        letter-spacing: 0.5px;
    }
    .metric-box-val {
        font-size: 1.55rem;
        font-weight: 700;
        color: #1E88E5;
        margin: 0;
    }
    .metric-box-sub {
        font-size: 0.75rem;
        color: #6C757D;
        margin-top: 2px;
    }
    .section-title {
        font-size: 1.15rem;
        font-weight: 700;
        color: #0D47A1;
        padding-bottom: 5px;
        border-bottom: 2px solid #E3F2FD;
        margin-top: 18px;
        margin-bottom: 14px;
    }
    .badge-info {
        background-color: #E3F2FD;
        color: #0D47A1;
        padding: 4px 10px;
        border-radius: 4px;
        font-size: 0.85rem;
        font-weight: 600;
        display: inline-block;
        margin-bottom: 10px;
    }
</style>
""", unsafe_allow_html=True)


def apply_plot_style():
    """Applies a consistent clean light theme to Matplotlib and Seaborn figures."""
    sns.set_theme(style="whitegrid", font="sans-serif")
    plt.rcParams.update({
        "figure.facecolor": "#FFFFFF",
        "axes.facecolor": "#FFFFFF",
        "axes.edgecolor": "#D0D7DE",
        "axes.grid": True,
        "grid.color": "#ECEFF1",
        "grid.linestyle": "--",
        "grid.alpha": 0.7,
        "text.color": "#212529",
        "axes.labelcolor": "#212529",
        "xtick.color": "#333333",
        "ytick.color": "#333333",
        "font.size": 10,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.labelsize": 10,
    })


def fig_to_png_bytes(fig: plt.Figure, dpi: int = 300) -> bytes:
    """Converts a matplotlib figure into high-resolution PNG byte stream."""
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, bbox_inches="tight")
    buf.seek(0)
    return buf.getvalue()


# ==============================================================================
# 2. DATA INGESTION & SESSION MANAGEMENT
# ==============================================================================
@st.cache_data(show_spinner=False)
def load_default_dataset(source_type: str = "cleaned") -> pd.DataFrame:
    """
    Loads default analytical dataset.
    - 'cleaned': Loads pre-cleaned retail CSV (524,878 rows, instant <1s load).
    - 'raw': Loads full raw dataset (541,909 rows with cancellations, duplicates, nulls).
    """
    raw_csv = PROJECT_ROOT / "Dataset" / "Raw" / "Online_Retail_Raw.csv"
    raw_excel = PROJECT_ROOT / "Dataset" / "Raw" / "Online_Retail.xlsx"
    processed_csv = PROJECT_ROOT / "Dataset" / "Processed" / "Cleaned_Online_Retail.csv"

    if source_type == "raw":
        if raw_csv.exists():
            return pd.read_csv(raw_csv, low_memory=False)
        elif raw_excel.exists():
            return pd.read_excel(raw_excel, engine="openpyxl")
    
    # Default to processed/cleaned
    if processed_csv.exists():
        return pd.read_csv(processed_csv, low_memory=False)
    elif raw_csv.exists():
        return pd.read_csv(raw_csv, low_memory=False)
    elif raw_excel.exists():
        return pd.read_excel(raw_excel, engine="openpyxl")
    else:
        return pd.DataFrame({
            "InvoiceNo": [536365, 536366, 536367],
            "StockCode": ["85123A", "71053", "84406B"],
            "Description": ["WHITE HANGING HEART T-LIGHT HOLDER", "WHITE METAL LANTERN", "CREAM CUPID COAT HANGER"],
            "Quantity": [6, 6, 8],
            "UnitPrice": [2.55, 3.39, 2.75],
            "Country": ["United Kingdom", "United Kingdom", "France"]
        })


def load_uploaded_file(uploaded_file) -> pd.DataFrame:
    """
    Reads user uploaded CSV or Excel file safely, handling multiple encodings.
    """
    fname = uploaded_file.name.lower()
    if fname.endswith(".csv"):
        encodings = ["utf-8", "latin1", "iso-8859-1", "cp1252"]
        for enc in encodings:
            try:
                uploaded_file.seek(0)
                return pd.read_csv(uploaded_file, encoding=enc, low_memory=False)
            except Exception:
                continue
        uploaded_file.seek(0)
        return pd.read_csv(uploaded_file, low_memory=False)
    elif fname.endswith((".xlsx", ".xls")):
        uploaded_file.seek(0)
        return pd.read_excel(uploaded_file, engine="openpyxl" if fname.endswith(".xlsx") else None)
    else:
        raise ValueError("Unsupported format. Please upload CSV or Excel (.xlsx/.xls) files.")


def init_session_state():
    """Initializes all necessary session state keys."""
    if "raw_df" not in st.session_state:
        st.session_state["raw_df"] = None
    if "working_df" not in st.session_state:
        st.session_state["working_df"] = None
    if "dataset_name" not in st.session_state:
        st.session_state["dataset_name"] = "Online Retail (Cleaned Benchmark - 5.2L records)"
    if "cleaning_history" not in st.session_state:
        st.session_state["cleaning_history"] = []
    if "current_chart_fig" not in st.session_state:
        st.session_state["current_chart_fig"] = None
    if "analysis_result_df" not in st.session_state:
        st.session_state["analysis_result_df"] = None


init_session_state()

# Auto-load default dataset if empty
if st.session_state["raw_df"] is None:
    df_init = load_default_dataset("cleaned")
    st.session_state["raw_df"] = df_init
    st.session_state["working_df"] = df_init.copy()
    st.session_state["dataset_name"] = "Online Retail (Cleaned Benchmark - 5.2L records)"


# Helper to identify column types dynamically
def get_col_types(data: pd.DataFrame):
    num_cols = data.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = [c for c in data.columns if c not in num_cols]
    return num_cols, cat_cols


# Helper to identify ID / Key columns (exclude from statistical mean/median)
def is_identifier_column(col_name: str) -> bool:
    name_lower = str(col_name).strip().lower()
    return (
        name_lower in ["customerid", "customer_id", "id", "employeeid", "invoiceno", "stockcode", "user_id"]
        or name_lower.endswith("id")
        or name_lower.endswith("_id")
        or name_lower.endswith("code")
    )


# ==============================================================================
# 3. SIDEBAR NAVIGATION & DATASET SELECTION
# ==============================================================================
with st.sidebar:
    st.title("📊 Data Navigator")
    st.caption("Smart Data Analytics & Visualization")
    st.divider()

    # Step 1: Main navigation
    app_mode = st.radio(
        "Select Operation:",
        options=[
            "📊 Dashboard",
            "🔍 Dataset Explorer",
            "🧹 Data Cleaning",
            "📈 Statistical Analysis",
            "🧩 Grouping & Aggregation",
            "🛒 E-Commerce Sales Analysis",
            "🎨 Data Visualization",
            "📥 Download Results",
        ],
        index=0,
    )

    st.divider()

    # Dataset Source Selector
    st.subheader("📁 Dataset Source")
    data_source = st.radio(
        "Choose Data Source:",
        options=[
            "Online Retail (Cleaned Benchmark)",
            "Online Retail (Raw with Duplicates/Nulls)",
            "Upload Custom File (CSV/Excel)",
        ],
        index=0 if "Cleaned" in st.session_state["dataset_name"] else (1 if "Raw" in st.session_state["dataset_name"] else 2),
    )

    if data_source == "Online Retail (Cleaned Benchmark)":
        if "Cleaned" not in st.session_state["dataset_name"]:
            with st.spinner("Loading Cleaned Benchmark Dataset..."):
                df_def = load_default_dataset("cleaned")
                st.session_state["raw_df"] = df_def
                st.session_state["working_df"] = df_def.copy()
                st.session_state["dataset_name"] = "Online Retail (Cleaned Benchmark - 5.2L records)"
                st.session_state["cleaning_history"] = []
                st.success("Cleaned benchmark loaded!")
                st.rerun()

    elif data_source == "Online Retail (Raw with Duplicates/Nulls)":
        if "Raw" not in st.session_state["dataset_name"]:
            with st.spinner("Loading Raw Dataset (541,909 records)..."):
                df_raw_loaded = load_default_dataset("raw")
                st.session_state["raw_df"] = df_raw_loaded
                st.session_state["working_df"] = df_raw_loaded.copy()
                st.session_state["dataset_name"] = "Online Retail (Raw Dataset - 5.4L records)"
                st.session_state["cleaning_history"] = []
                st.success("Raw dataset loaded with duplicates & missing values!")
                st.rerun()

    else:
        uploaded_file = st.file_uploader(
            "Upload CSV or Excel file",
            type=["csv", "xlsx", "xls"],
            help="Supports CSV and Excel (.xlsx/.xls) formats.",
        )
        if uploaded_file is not None:
            if st.session_state.get("last_uploaded_name") != uploaded_file.name:
                try:
                    with st.spinner("Reading uploaded dataset..."):
                        df_up = load_uploaded_file(uploaded_file)
                        st.session_state["raw_df"] = df_up
                        st.session_state["working_df"] = df_up.copy()
                        st.session_state["dataset_name"] = uploaded_file.name
                        st.session_state["last_uploaded_name"] = uploaded_file.name
                        st.session_state["cleaning_history"] = []
                        st.success(f"Loaded '{uploaded_file.name}' ({len(df_up):,} rows)!")
                        st.rerun()
                except Exception as e:
                    st.error(f"Error reading file: {e}")

    st.divider()

    # Quick Reset Button
    if st.button("🔄 Reset Working Data to Raw", use_container_width=True):
        if st.session_state["raw_df"] is not None:
            st.session_state["working_df"] = st.session_state["raw_df"].copy()
            st.session_state["cleaning_history"] = []
            st.toast("Working dataset restored to original state.")
            st.rerun()

    st.caption("**MCA Mini Project** | DAV")
    st.caption("Stack: Python, Streamlit, Pandas, Matplotlib, Seaborn")


# Active dataset reference
df = st.session_state["working_df"] if st.session_state["working_df"] is not None else st.session_state["raw_df"]
num_cols, cat_cols = get_col_types(df)


# ==============================================================================
# 4. MODULE 1: DASHBOARD
# ==============================================================================
if app_mode == "📊 Dashboard":
    st.title("📊 Smart Data Analytics & Visualization Dashboard")
    st.write(
        f"**Active Dataset:** `{st.session_state['dataset_name']}` | "
        f"**Status:** {'Cleaned / Transformed' if st.session_state['cleaning_history'] else 'Raw Data in Memory'}"
    )

    st.markdown("<div class='section-title'>1. Dataset Health Profile</div>", unsafe_allow_html=True)

    # Health metrics
    total_records = len(df)
    total_columns = len(df.columns)
    total_missing = int(df.isna().sum().sum())
    total_cells = total_records * total_columns if total_columns > 0 else 1
    missing_pct = round((total_missing / total_cells) * 100, 2)
    duplicate_count = int(df.duplicated().sum())
    duplicate_pct = round((duplicate_count / total_records) * 100, 2) if total_records > 0 else 0

    c1, c2, c3, c4, c5, c6 = st.columns(6)
    with c1:
        st.markdown(f"""
        <div class='metric-box'>
            <div class='metric-box-title'>Total Records</div>
            <div class='metric-box-val'>{total_records:,}</div>
            <div class='metric-box-sub'>Rows</div>
        </div>
        """, unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class='metric-box'>
            <div class='metric-box-title'>Total Columns</div>
            <div class='metric-box-val'>{total_columns}</div>
            <div class='metric-box-sub'>Attributes</div>
        </div>
        """, unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class='metric-box'>
            <div class='metric-box-title'>Missing Cells</div>
            <div class='metric-box-val'>{missing_pct}%</div>
            <div class='metric-box-sub'>{total_missing:,} empty cells</div>
        </div>
        """, unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class='metric-box'>
            <div class='metric-box-title'>Duplicate Rows</div>
            <div class='metric-box-val'>{duplicate_pct}%</div>
            <div class='metric-box-sub'>{duplicate_count:,} duplicates</div>
        </div>
        """, unsafe_allow_html=True)
    with c5:
        st.markdown(f"""
        <div class='metric-box'>
            <div class='metric-box-title'>Numeric Features</div>
            <div class='metric-box-val'>{len(num_cols)}</div>
            <div class='metric-box-sub'>Columns</div>
        </div>
        """, unsafe_allow_html=True)
    with c6:
        st.markdown(f"""
        <div class='metric-box'>
            <div class='metric-box-title'>Categorical</div>
            <div class='metric-box-val'>{len(cat_cols)}</div>
            <div class='metric-box-sub'>Columns</div>
        </div>
        """, unsafe_allow_html=True)

    # Optional Sales Revenue calculation ONLY when Quantity and UnitPrice exist
    col_map = {c.lower(): c for c in df.columns}
    qty_col = col_map.get("quantity")
    price_col = col_map.get("unitprice") or col_map.get("price")

    if qty_col and price_col and pd.api.types.is_numeric_dtype(df[qty_col]) and pd.api.types.is_numeric_dtype(df[price_col]):
        st.markdown("<div class='section-title'>2. E-Commerce Retail Quick Metrics (Auto-Detected)</div>", unsafe_allow_html=True)
        try:
            valid_mask = (df[qty_col] > 0) & (df[price_col] > 0)
            rev_series = df.loc[valid_mask, qty_col] * df.loc[valid_mask, price_col]
            tot_rev = float(rev_series.sum())
            tot_units = int(df.loc[valid_mask, qty_col].sum())
            
            # Unique invoices (not line items)
            inv_col = col_map.get("invoiceno") or col_map.get("invoice")
            n_invoices = df[inv_col].nunique() if inv_col else len(df)
            aov = tot_rev / n_invoices if n_invoices > 0 else 0.0

            r1, r2, r3, r4 = st.columns(4)
            r1.metric("Calculated Revenue", f"£{tot_rev:,.2f}")
            r2.metric("Total Units Sold", f"{tot_units:,}")
            r3.metric("Unique Orders / Invoices", f"{n_invoices:,}")
            r4.metric("Average Order Value (AOV)", f"£{aov:,.2f}")
            st.caption(f"Detected columns: `{qty_col}` and `{price_col}`. Navigate to **🛒 E-Commerce Sales Analysis** for in-depth breakdowns.")
        except Exception as e:
            st.warning(f"Could not compute sales calculation: {e}")

    # Data Preview
    st.markdown("<div class='section-title'>3. Data Preview (First 5 Records)</div>", unsafe_allow_html=True)
    st.dataframe(df.head(5), use_container_width=True)

    # Column Schema Table
    st.markdown("<div class='section-title'>4. Column Profiling & Types</div>", unsafe_allow_html=True)
    type_df = pd.DataFrame({
        "Column Name": df.columns,
        "Data Type": [str(t) for t in df.dtypes],
        "Non-Null Count": [df[c].notna().sum() for c in df.columns],
        "Missing Count": [df[c].isna().sum() for c in df.columns],
        "Missing %": [round((df[c].isna().sum() / total_records) * 100, 2) if total_records > 0 else 0 for c in df.columns],
        "Unique Values": [df[c].nunique() for c in df.columns],
        "Category": ["Identifier / Key" if is_identifier_column(c) else ("Numeric" if c in num_cols else "Categorical") for c in df.columns]
    })
    st.dataframe(type_df, use_container_width=True)


# ==============================================================================
# 5. MODULE 2: DATASET EXPLORER
# ==============================================================================
elif app_mode == "🔍 Dataset Explorer":
    st.title("🔍 Dataset Explorer")
    st.write("Inspect records, filter attributes, perform keyword searches, and sort columns dynamically.")
    st.divider()

    # Metrics banner
    total_rows = len(df)
    total_cols = len(df.columns)
    dup_rows = int(df.duplicated().sum())
    missing_sum = int(df.isna().sum().sum())

    em1, em2, em3, em4 = st.columns(4)
    em1.metric("Total Records", f"{total_rows:,}")
    em2.metric("Total Columns", f"{total_cols}")
    em3.metric("Missing Cells", f"{missing_sum:,}")
    em4.metric("Duplicate Rows", f"{dup_rows:,}")

    st.markdown("<div class='section-title'>1. Record Inspection & Pagination</div>", unsafe_allow_html=True)

    # Controls Row
    c_rows, c_mode, c_sort_col, c_sort_ord = st.columns([1, 1, 1, 1])
    with c_rows:
        rows_choice = st.selectbox(
            "Rows to Display:",
            options=["5", "10", "20", "50", "100", "Custom Number"],
            index=1,
        )
        if rows_choice == "Custom Number":
            n_rows = st.number_input("Enter Row Count:", min_value=1, max_value=total_rows, value=min(25, total_rows))
        else:
            n_rows = int(rows_choice)

    with c_mode:
        slice_mode = st.selectbox("Display Slice:", ["First N Rows (Head)", "Last N Rows (Tail)", "Random Sample"])

    with c_sort_col:
        sort_column = st.selectbox("Sort By Column:", options=["(None)"] + df.columns.tolist())

    with c_sort_ord:
        sort_order = st.radio("Sort Order:", ["Ascending", "Descending"], horizontal=True)

    # Search & Column Filter Row
    c_search, c_filter = st.columns([1, 1])
    with c_search:
        search_query = st.text_input("🔎 Search Text Across Data:", placeholder="Type any search query...")
    with c_filter:
        selected_columns = st.multiselect(
            "Filter Columns to Display:",
            options=df.columns.tolist(),
            default=df.columns.tolist(),
        )

    if not selected_columns:
        st.warning("Please select at least one column to display.")
    else:
        # Create non-destructive view
        working_view = df[selected_columns].copy()

        # Apply search if specified
        if search_query.strip():
            term = search_query.strip().lower()
            mask = pd.Series([False] * len(working_view), index=working_view.index)
            for col in selected_columns:
                mask = mask | working_view[col].astype(str).str.lower().str.contains(term, na=False)
            working_view = working_view[mask]

        # Apply sorting if specified
        if sort_column != "(None)" and sort_column in working_view.columns:
            working_view = working_view.sort_values(by=sort_column, ascending=(sort_order == "Ascending"))

        filtered_count = len(working_view)
        st.caption(f"Showing **{min(n_rows, filtered_count):,}** of **{filtered_count:,}** filtered records (Dataset total: {total_rows:,}).")

        # Slice records
        if slice_mode == "First N Rows (Head)":
            final_display = working_view.head(n_rows)
        elif slice_mode == "Last N Rows (Tail)":
            final_display = working_view.tail(n_rows)
        else:
            sample_size = min(n_rows, filtered_count)
            final_display = working_view.sample(n=sample_size, random_state=42) if filtered_count > 0 else working_view

        st.dataframe(final_display, use_container_width=True)

    st.markdown("<div class='section-title'>2. Summary Statistics (describe)</div>", unsafe_allow_html=True)
    st.dataframe(df.describe(include="all").T, use_container_width=True)


# ==============================================================================
# 6. MODULE 3: DATA CLEANING
# ==============================================================================
elif app_mode == "🧹 Data Cleaning":
    st.title("🧹 Data Cleaning & Preprocessing Studio")
    st.write("Inspect actual missing values and duplicate rows with original row indices before taking action.")
    st.divider()

    curr_rows = len(df)
    missing_total = int(df.isna().sum().sum())
    dup_total = int(df.duplicated().sum())

    c1, c2, c3 = st.columns(3)
    c1.metric("Active Records", f"{curr_rows:,}")
    c2.metric("Missing Cells", f"{missing_total:,}", f"{round((missing_total / (curr_rows * len(df.columns))) * 100, 2)}% of data")
    c3.metric("Duplicate Rows", f"{dup_total:,}", f"{round((dup_total / curr_rows) * 100, 2)}% of records")

    clean_tab1, clean_tab2, clean_tab3 = st.tabs([
        "🔍 Inspect & Handle Missing Values",
        "👯 Inspect & Remove Duplicates",
        "📋 Cleaning Audit Trail & Reset",
    ])

    # --------------------------------------------------------------------------
    # TAB 1: MISSING VALUES
    # --------------------------------------------------------------------------
    with clean_tab1:
        st.subheader("1. Missing Values Overview & Record Inspection")
        null_counts = df.isna().sum()
        
        col_null_df = pd.DataFrame({
            "Column Name": df.columns,
            "Missing Count": null_counts.values,
            "Missing %": [round((v / curr_rows) * 100, 2) if curr_rows > 0 else 0 for v in null_counts.values],
            "Data Type": [str(t) for t in df.dtypes],
            "Column Category": ["Identifier / Key" if is_identifier_column(c) else ("Numeric" if c in num_cols else "Categorical") for c in df.columns]
        })
        st.dataframe(col_null_df, use_container_width=True)

        if missing_total == 0:
            st.success("✅ No missing values detected in the active dataset!")
        else:
            st.markdown("#### Inspect Actual Rows Containing Missing Values")
            
            inspect_mode = st.radio(
                "Filter Missing Records:",
                options=["All rows with at least one missing value", "Rows missing in a specific column"],
                horizontal=True,
            )

            if inspect_mode == "All rows with at least one missing value":
                missing_mask = df.isna().any(axis=1)
                missing_subset = df[missing_mask].copy()
                st.info(f"Found **{len(missing_subset):,}** rows containing at least one missing cell.")
            else:
                cols_with_nulls = [c for c in df.columns if df[c].isna().sum() > 0]
                target_null_col = st.selectbox("Select Column to Inspect:", options=cols_with_nulls)
                missing_mask = df[target_null_col].isna()
                missing_subset = df[missing_mask].copy()
                st.info(f"Found **{len(missing_subset):,}** rows missing in column `{target_null_col}`.")

            # Show actual records with original row indices
            preview_limit = st.slider("Preview Rows:", min_value=5, max_value=min(100, len(missing_subset)), value=min(20, len(missing_subset)))
            
            # Add explicit column for original row index for transparency
            missing_display = missing_subset.head(preview_limit).copy()
            missing_display.insert(0, "Original_Row_Index", missing_display.index)
            st.dataframe(missing_display, use_container_width=True)

            # Download missing records as CSV
            csv_missing = missing_subset.to_csv(index=True).encode("utf-8-sig")
            st.download_button(
                label=f"📥 Download All {len(missing_subset):,} Missing-Value Records as CSV",
                data=csv_missing,
                file_name="Missing_Value_Records.csv",
                mime="text/csv",
            )

            st.markdown("---")
            st.subheader("2. Imputation & Handling Strategies")

            impute_c1, impute_c2, impute_c3 = st.columns(3)

            # --- Numerical Imputation ---
            with impute_c1:
                st.markdown("**🔢 Impute Numerical Values**")
                # Exclude identifier columns from mean/median imputation
                valid_num_cols = [c for c in num_cols if not is_identifier_column(c) and df[c].isna().sum() > 0]
                if not valid_num_cols:
                    st.caption("No valid continuous numerical columns have missing values (identifiers like CustomerID are safely excluded).")
                else:
                    sel_num = st.selectbox("Numeric Column:", options=valid_num_cols, key="sel_num_imp")
                    strategy_num = st.radio("Strategy:", ["Mean (Average)", "Median (Middle Value)"], key="rad_num_strat")
                    if st.button("Apply Numerical Imputation"):
                        val = df[sel_num].mean() if "Mean" in strategy_num else df[sel_num].median()
                        n_affected = int(df[sel_num].isna().sum())
                        df_temp = df.copy()
                        df_temp[sel_num] = df_temp[sel_num].fillna(val)
                        st.session_state["working_df"] = df_temp
                        msg = f"Imputed {n_affected:,} missing values in `{sel_num}` using {strategy_num.split()[0]} ({val:.2f})."
                        st.session_state["cleaning_history"].append(msg)
                        st.success(msg)
                        st.rerun()

            # --- Categorical Imputation ---
            with impute_c2:
                st.markdown("**🔤 Impute Categorical Values**")
                valid_cat_cols = [c for c in cat_cols if df[c].isna().sum() > 0]
                if not valid_cat_cols:
                    st.caption("No categorical columns currently have missing values.")
                else:
                    sel_cat = st.selectbox("Categorical Column:", options=valid_cat_cols, key="sel_cat_imp")
                    modes = df[sel_cat].mode(dropna=True)
                    mode_v = modes.iloc[0] if not modes.empty else "Unknown"
                    st.caption(f"Most frequent value (Mode): `{mode_v}`")
                    if st.button("Apply Mode Imputation"):
                        n_affected = int(df[sel_cat].isna().sum())
                        df_temp = df.copy()
                        df_temp[sel_cat] = df_temp[sel_cat].fillna(mode_v)
                        st.session_state["working_df"] = df_temp
                        msg = f"Imputed {n_affected:,} missing values in `{sel_cat}` using Mode ('{mode_v}')."
                        st.session_state["cleaning_history"].append(msg)
                        st.success(msg)
                        st.rerun()

            # --- Row Removal ---
            with impute_c3:
                st.markdown("**❌ Remove Rows with Missing Values**")
                drop_mode = st.radio("Drop Scope:", ["Drop if ANY column is missing", "Drop if SELECTED columns missing"])
                drop_cols = df.columns.tolist()
                if drop_mode == "Drop if SELECTED columns missing":
                    drop_cols = st.multiselect("Columns:", options=df.columns.tolist(), default=[c for c in df.columns if df[c].isna().sum() > 0])
                if st.button("Drop Rows with Missing Values", type="primary"):
                    if drop_cols:
                        b_rows = len(df)
                        df_drop = df.dropna(subset=drop_cols)
                        a_rows = len(df_drop)
                        st.session_state["working_df"] = df_drop
                        msg = f"Dropped {b_rows - a_rows:,} rows with missing values. Count changed: {b_rows:,} -> {a_rows:,}."
                        st.session_state["cleaning_history"].append(msg)
                        st.success(msg)
                        st.rerun()
                    else:
                        st.warning("Please select at least one column.")

    # --------------------------------------------------------------------------
    # TAB 2: DUPLICATE RECORDS
    # --------------------------------------------------------------------------
    with clean_tab2:
        st.subheader("1. Duplicate Records Inspection")
        st.info(
            "ℹ️ **Online Retail Duplicate Rule:** A single order (`InvoiceNo`) regularly contains multiple different products, "
            "so repeated invoice numbers are completely normal. By default, duplicate detection checks for **complete identical rows across all columns**."
        )

        dup_check_cols = st.multiselect(
            "Select Columns for Duplicate Detection (Default: All Columns):",
            options=df.columns.tolist(),
            default=df.columns.tolist(),
        )

        if not dup_check_cols:
            st.warning("Please select at least one column for duplicate checking.")
        else:
            # Find duplicate rows
            dup_mask = df.duplicated(subset=dup_check_cols, keep="first")
            total_dups = int(dup_mask.sum())

            if total_dups == 0:
                st.success("✅ No duplicate records detected based on selected columns!")
            else:
                st.warning(f"⚠️ Found **{total_dups:,}** duplicate row(s) ({(total_dups / curr_rows) * 100:.2f}% of data).")

                # Show all duplicate rows (both first occurrence and copies)
                all_dup_mask = df.duplicated(subset=dup_check_cols, keep=False)
                dup_records = df[all_dup_mask].sort_values(by=dup_check_cols[:2]).copy()
                dup_records.insert(0, "Original_Row_Index", dup_records.index)

                st.markdown("#### Actual Duplicate Records (with Original Indices)")
                show_k = st.slider("Display Records:", min_value=5, max_value=min(100, len(dup_records)), value=min(20, len(dup_records)), key="sl_dup")
                st.dataframe(dup_records.head(show_k), use_container_width=True)

                # Download duplicate records as CSV
                csv_dups = dup_records.to_csv(index=False).encode("utf-8-sig")
                st.download_button(
                    label=f"📥 Download All {len(dup_records):,} Duplicate Rows as CSV",
                    data=csv_dups,
                    file_name="Duplicate_Records.csv",
                    mime="text/csv",
                )

                st.markdown("---")
                st.subheader("2. Remove Duplicates")
                if st.button("🧹 Remove Duplicate Rows", type="primary"):
                    before_d = len(df)
                    df_dedup = df.drop_duplicates(subset=dup_check_cols, keep="first")
                    after_d = len(df_dedup)
                    st.session_state["working_df"] = df_dedup
                    msg = f"Removed {before_d - after_d:,} duplicate rows. Total records changed: {before_d:,} -> {after_d:,}."
                    st.session_state["cleaning_history"].append(msg)
                    st.success(msg)
                    st.rerun()

    # --------------------------------------------------------------------------
    # TAB 3: AUDIT TRAIL & RESET
    # --------------------------------------------------------------------------
    with clean_tab3:
        st.subheader("📋 Data Cleaning Audit Log")
        if st.session_state["cleaning_history"]:
            for i, step in enumerate(st.session_state["cleaning_history"], 1):
                st.write(f"**Step {i}:** {step}")
        else:
            st.info("No cleaning operations applied yet. Dataset is currently in its original uploaded state.")

        st.markdown("---")
        st.subheader("🔄 Revert Dataset to Original State")
        st.write("Click below to discard all active cleaning operations and restore the raw uploaded dataset.")
        if st.button("🔄 Reset Working Dataset to Original Raw"):
            st.session_state["working_df"] = st.session_state["raw_df"].copy()
            st.session_state["cleaning_history"] = []
            st.success("Dataset successfully restored to original state.")
            st.rerun()


# ==============================================================================
# 7. MODULE 4: STATISTICAL ANALYSIS
# ==============================================================================
elif app_mode == "📈 Statistical Analysis":
    st.title("📈 Statistical Analysis Engine")
    st.write("Rigorous numerical distribution profiling (13 exact measures) and categorical frequency distributions.")
    st.divider()

    stat_tab1, stat_tab2 = st.tabs([
        "🔢 Numerical Columns (13 Statistical Measures)",
        "🔤 Categorical Columns (Frequencies & Distributions)",
    ])

    # --- TAB 1: NUMERICAL STATS ---
    with stat_tab1:
        st.subheader("1. All Numerical Features — 13 Distribution Measures")
        if not num_cols:
            st.info("No numerical columns found in the active dataset.")
        else:
            # Build 13 metrics table
            stats_rows = []
            for col in num_cols:
                series = df[col].dropna()
                if len(series) == 0:
                    continue
                c_count = len(series)
                c_sum = float(series.sum())
                c_mean = float(series.mean())
                c_median = float(series.median())
                modes = series.mode()
                c_mode = float(modes.iloc[0]) if not modes.empty else np.nan
                c_min = float(series.min())
                c_max = float(series.max())
                c_range = c_max - c_min
                c_std = float(series.std()) if c_count > 1 else 0.0
                c_var = float(series.var()) if c_count > 1 else 0.0
                c_q25 = float(series.quantile(0.25))
                c_q50 = float(series.quantile(0.50))
                c_q75 = float(series.quantile(0.75))

                stats_rows.append({
                    "Feature": col,
                    "Count": c_count,
                    "Sum": round(c_sum, 2),
                    "Mean": round(c_mean, 2),
                    "Median": round(c_median, 2),
                    "Mode": round(c_mode, 2),
                    "Minimum": round(c_min, 2),
                    "Maximum": round(c_max, 2),
                    "Range": round(c_range, 2),
                    "Std Dev": round(c_std, 2),
                    "Variance": round(c_var, 2),
                    "25% (Q1)": round(c_q25, 2),
                    "50% (Q2)": round(c_q50, 2),
                    "75% (Q3)": round(c_q75, 2),
                })

            stat_df = pd.DataFrame(stats_rows).set_index("Feature")
            st.dataframe(stat_df, use_container_width=True)

            # Download stats as CSV
            csv_stats = stat_df.to_csv().encode("utf-8")
            st.download_button(
                label="📥 Download 13-Measure Statistics Table as CSV",
                data=csv_stats,
                file_name="Numerical_Statistics_13_Measures.csv",
                mime="text/csv",
            )

            st.markdown("---")
            st.subheader("2. Detailed Single-Column Statistical Deep Dive")
            sel_feature = st.selectbox("Select Numerical Column for Deep Dive:", options=num_cols)
            f_series = df[sel_feature].dropna()

            if len(f_series) > 0:
                s1, s2, s3, s4 = st.columns(4)
                s1.metric("Mean", f"{f_series.mean():,.2f}")
                s2.metric("Median", f"{f_series.median():,.2f}")
                s3.metric("Std Dev", f"{f_series.std():,.2f}")
                s4.metric("Range", f"{(f_series.max() - f_series.min()):,.2f}")

                # Distribution chart
                apply_plot_style()
                fig_s, ax_s = plt.subplots(figsize=(9, 4))
                sns.histplot(f_series, bins=30, kde=True, color="#1E88E5", ax=ax_s, edgecolor="#FFFFFF")
                ax_s.axvline(f_series.mean(), color="#D32F2F", linestyle="--", label=f"Mean: {f_series.mean():,.2f}")
                ax_s.axvline(f_series.median(), color="#388E3C", linestyle="-.", label=f"Median: {f_series.median():,.2f}")
                ax_s.set_title(f"Distribution & Spread: {sel_feature}")
                ax_s.set_xlabel(sel_feature)
                ax_s.set_ylabel("Frequency")
                ax_s.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"{y:,.0f}"))
                ax_s.legend()
                fig_s.tight_layout()
                st.pyplot(fig_s)
                plt.close(fig_s)

    # --- TAB 2: CATEGORICAL STATS ---
    with stat_tab2:
        st.subheader("Categorical Features Summary")
        if not cat_cols:
            st.info("No categorical columns available.")
        else:
            cat_summary_list = []
            for col in cat_cols:
                s = df[col].dropna()
                modes = s.mode()
                top_val = modes.iloc[0] if not modes.empty else "N/A"
                top_freq = int((s == top_val).sum()) if not modes.empty else 0
                cat_summary_list.append({
                    "Column Name": col,
                    "Total Observations": len(s),
                    "Unique Values": s.nunique(),
                    "Mode (Most Frequent)": str(top_val),
                    "Mode Frequency": top_freq,
                    "Mode %": round((top_freq / len(s)) * 100, 2) if len(s) > 0 else 0,
                })
            st.dataframe(pd.DataFrame(cat_summary_list).set_index("Column Name"), use_container_width=True)

            st.markdown("---")
            st.subheader("Inspect Value Counts for a Categorical Attribute")
            sel_cat_col = st.selectbox("Select Categorical Column:", options=cat_cols)
            val_counts = df[sel_cat_col].value_counts(dropna=False).reset_index()
            val_counts.columns = [sel_cat_col, "Count"]
            val_counts["Percentage"] = (val_counts["Count"] / len(df) * 100).round(2).astype(str) + "%"
            st.dataframe(val_counts.head(25), use_container_width=True)


# ==============================================================================
# 8. MODULE 5: GROUPING & AGGREGATION WORKSPACE
# ==============================================================================
elif app_mode == "🧩 Grouping & Aggregation":
    st.title("🧩 Dynamic GroupBy & Aggregation Workspace")
    st.write("Group records by categorical dimensions and calculate multi-metric aggregations dynamically.")
    st.divider()

    # Pre-set suggestions
    st.markdown("#### 💡 Quick Analytical Presets (Optional)")
    col_map = {c.lower(): c for c in df.columns}
    has_retail = "quantity" in col_map and ("unitprice" in col_map or "price" in col_map)

    preset_choice = st.selectbox(
        "Choose a Preset or Custom Setup:",
        options=[
            "Custom User Configuration",
            "🌍 Total Revenue by Country" if has_retail and "country" in col_map else None,
            "📦 Total Quantity by Product" if has_retail and "description" in col_map else None,
            "🏷️ Average UnitPrice by Country" if "country" in col_map and ("unitprice" in col_map or "price" in col_map) else None,
            "🧾 Number of Transactions by Country" if "country" in col_map else None,
        ],
    )

    # Determine default columns based on preset
    def_grp = cat_cols[0] if cat_cols else df.columns[0]
    def_metrics = [num_cols[0]] if num_cols else []
    def_fn = "sum"

    if preset_choice == "🌍 Total Revenue by Country":
        def_grp = col_map.get("country", def_grp)
        def_metrics = [col_map.get("unitprice", num_cols[0])]
        def_fn = "sum"
    elif preset_choice == "📦 Total Quantity by Product":
        def_grp = col_map.get("description", def_grp)
        def_metrics = [col_map.get("quantity", num_cols[0])]
        def_fn = "sum"
    elif preset_choice == "🏷️ Average UnitPrice by Country":
        def_grp = col_map.get("country", def_grp)
        def_metrics = [col_map.get("unitprice", num_cols[0])]
        def_fn = "mean"
    elif preset_choice == "🧾 Number of Transactions by Country":
        def_grp = col_map.get("country", def_grp)
        def_metrics = [num_cols[0]] if num_cols else []
        def_fn = "count"

    # Workspace Configuration Row
    st.markdown("#### Configure GroupBy Parameters")
    g_col1, g_col2, g_col3 = st.columns([1, 2, 1])

    with g_col1:
        group_dimension = st.selectbox("1. Grouping Column (Dimension):", options=df.columns.tolist(), index=df.columns.tolist().index(def_grp) if def_grp in df.columns else 0)

    with g_col2:
        analysis_metrics = st.multiselect("2. Metric Columns to Analyse:", options=num_cols if num_cols else df.columns.tolist(), default=def_metrics)

    with g_col3:
        agg_function = st.selectbox(
            "3. Aggregation Function:",
            options=["Sum", "Mean / Average", "Median", "Count", "Minimum", "Maximum", "Standard Deviation", "Variance"],
            index=0 if def_fn == "sum" else (1 if def_fn == "mean" else 3),
        )

    # Function mapping
    fn_map = {
        "Sum": "sum",
        "Mean / Average": "mean",
        "Median": "median",
        "Count": "count",
        "Minimum": "min",
        "Maximum": "max",
        "Standard Deviation": "std",
        "Variance": "var",
    }
    actual_fn = fn_map[agg_function]

    if not analysis_metrics:
        st.warning("Please select at least one metric column to aggregate.")
    else:
        # Sort & limit controls
        c_sort, c_limit = st.columns(2)
        with c_sort:
            sort_dir = st.radio("Sort Aggregated Table:", ["Highest to Lowest (Descending)", "Lowest to Highest (Ascending)"], horizontal=True)
        with c_limit:
            top_k = st.slider("Display Top N Records:", min_value=5, max_value=100, value=15)

        try:
            # Perform GroupBy
            agg_dict = {col: actual_fn for col in analysis_metrics}
            res_grouped = df.groupby(group_dimension).agg(agg_dict).reset_index()

            # Rename columns
            rename_map = {col: f"{agg_function.split()[0]}_{col}" for col in analysis_metrics}
            res_grouped.rename(columns=rename_map, inplace=True)
            sort_target = list(rename_map.values())[0]

            res_grouped = res_grouped.sort_values(by=sort_target, ascending=(sort_dir == "Lowest to Highest (Ascending)")).head(top_k).reset_index(drop=True)

            st.session_state["analysis_result_df"] = res_grouped

            st.markdown(f"### Results: Top {top_k} {group_dimension} by {agg_function}")
            st.dataframe(res_grouped, use_container_width=True)

            # Mini Bar chart of the aggregation
            apply_plot_style()
            fig_g, ax_g = plt.subplots(figsize=(9, 4))
            ax_g.bar(res_grouped[group_dimension].astype(str), res_grouped[sort_target], color="#1E88E5", edgecolor="#B0BEC5")
            ax_g.set_title(f"Top {top_k} {group_dimension} by {sort_target}")
            ax_g.set_xlabel(group_dimension)
            ax_g.set_ylabel(sort_target)
            ax_g.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"{y:,.0f}"))
            plt.setp(ax_g.get_xticklabels(), rotation=30, ha="right")
            fig_g.tight_layout()
            st.pyplot(fig_g)
            plt.close(fig_g)

            # Download CSV
            csv_grp = res_grouped.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Download Aggregation Table (CSV)",
                data=csv_grp,
                file_name=f"GroupBy_{group_dimension}_{actual_fn}.csv",
                mime="text/csv",
            )
        except Exception as e:
            st.error(f"Error executing GroupBy aggregation: {e}")


# ==============================================================================
# 9. MODULE 6: E-COMMERCE SALES ANALYSIS
# ==============================================================================
elif app_mode == "🛒 E-Commerce Sales Analysis":
    st.title("🛒 E-Commerce Sales Analysis Workspace")
    st.write("Detailed retail business intelligence: revenue totals, customer orders, top products, and monthly trends.")
    st.divider()

    col_map = {c.lower(): c for c in df.columns}
    qty_c = col_map.get("quantity")
    price_c = col_map.get("unitprice") or col_map.get("price")
    inv_c = col_map.get("invoiceno") or col_map.get("invoice")
    cust_c = col_map.get("customerid") or col_map.get("customer_id")
    date_c = col_map.get("invoicedate") or col_map.get("date")
    desc_c = col_map.get("description") or col_map.get("product")
    country_c = col_map.get("country")

    if not qty_c or not price_c:
        st.warning("E-Commerce Sales Analysis requires `Quantity` and `UnitPrice` columns. This active dataset does not contain them.")
    else:
        # --- Cancellation & Returns Treatment ---
        st.markdown("#### 1. Cancelled Invoices & Returns Treatment")
        st.info(
            "ℹ️ In Online Retail datasets, cancelled orders typically have an `InvoiceNo` starting with 'C' and negative quantities. "
            "To accurately calculate gross sales revenue, positive sales should be isolated, while returns can be analyzed separately."
        )

        filter_cancels = st.checkbox(
            "Exclude cancellations ('C' prefix in InvoiceNo) and non-positive quantities/prices for sales analysis",
            value=True,
            help="Uncheck to view net sales including negative transaction offsets.",
        )

        # Apply filtering safely
        calc_df = df.copy()
        if filter_cancels:
            valid_mask = (calc_df[qty_c] > 0) & (calc_df[price_c] > 0)
            if inv_c:
                valid_mask = valid_mask & (~calc_df[inv_c].astype(str).str.startswith("C"))
            sales_df = calc_df[valid_mask].copy()
            excluded_count = len(calc_df) - len(sales_df)
            st.caption(f"Filtered out **{excluded_count:,}** cancellation/return records. Analyzing **{len(sales_df):,}** positive sales records.")
        else:
            sales_df = calc_df.copy()
            st.caption(f"Analyzing all **{len(sales_df):,}** transactions (including returns).")

        # Revenue computation: Revenue = Quantity * UnitPrice
        sales_df["Revenue"] = sales_df[qty_c] * sales_df[price_c]

        # Key Metrics
        tot_rev = float(sales_df["Revenue"].sum())
        tot_qty = int(sales_df[qty_c].sum())
        n_inv = sales_df[inv_c].nunique() if inv_c else len(sales_df)
        n_cust = sales_df[cust_c].dropna().nunique() if cust_c else 0
        aov = tot_rev / n_inv if n_inv > 0 else 0.0

        st.markdown("<div class='section-title'>2. Executive Sales Performance KPIs</div>", unsafe_allow_html=True)
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Total Sales Revenue", f"£{tot_rev:,.2f}")
        m2.metric("Total Units Sold", f"{tot_qty:,}")
        m3.metric("Unique Invoices / Orders", f"{n_inv:,}")
        m4.metric("Unique Customers", f"{n_cust:,}" if n_cust > 0 else "N/A")
        m5.metric("Average Order Value (AOV)", f"£{aov:,.2f}")

        st.markdown("<div class='section-title'>3. Product Performance Breakdowns</div>", unsafe_allow_html=True)
        pr_c1, pr_c2 = st.columns(2)

        # Top 10 by Quantity
        with pr_c1:
            st.subheader("Top 10 Products by Quantity Sold")
            group_product = desc_c if desc_c else (col_map.get("stockcode") if "stockcode" in col_map else df.columns[0])
            top_qty_prod = sales_df.groupby(group_product)[qty_c].sum().sort_values(ascending=False).head(10).reset_index()
            top_qty_prod.columns = [group_product, "Units Sold"]
            st.dataframe(top_qty_prod, use_container_width=True)

            apply_plot_style()
            fig_pq, ax_pq = plt.subplots(figsize=(7, 4))
            ax_pq.barh(top_qty_prod[group_product].astype(str)[::-1], top_qty_prod["Units Sold"][::-1], color="#1E88E5")
            ax_pq.set_xlabel("Units Sold")
            ax_pq.set_title("Top 10 Products by Units Sold")
            ax_pq.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f"{x:,.0f}"))
            fig_pq.tight_layout()
            st.pyplot(fig_pq)
            plt.close(fig_pq)

        # Top 10 by Revenue
        with pr_c2:
            st.subheader("Top 10 Products by Revenue")
            top_rev_prod = sales_df.groupby(group_product)["Revenue"].sum().sort_values(ascending=False).head(10).reset_index()
            top_rev_prod.columns = [group_product, "Total Revenue (£)"]
            st.dataframe(top_rev_prod, use_container_width=True)

            apply_plot_style()
            fig_pr, ax_pr = plt.subplots(figsize=(7, 4))
            ax_pr.barh(top_rev_prod[group_product].astype(str)[::-1], top_rev_prod["Total Revenue (£)"][::-1], color="#2E7D32")
            ax_pr.set_xlabel("Total Revenue (£)")
            ax_pr.set_title("Top 10 Products by Revenue")
            ax_pr.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f"£{x:,.0f}"))
            fig_pr.tight_layout()
            st.pyplot(fig_pr)
            plt.close(fig_pr)

        st.markdown("<div class='section-title'>4. Geographic & Temporal Trends</div>", unsafe_allow_html=True)
        gt_c1, gt_c2 = st.columns(2)

        # Country-wise Revenue
        with gt_c1:
            st.subheader("Country-wise Revenue")
            if country_c:
                country_rev = sales_df.groupby(country_c)["Revenue"].sum().sort_values(ascending=False).reset_index()
                country_rev.columns = [country_c, "Revenue (£)"]
                
                ex_uk = st.checkbox("Exclude UK to inspect international distribution", value=False)
                plot_country = country_rev[country_rev[country_c] != "United Kingdom"] if ex_uk else country_rev
                plot_country = plot_country.head(10)

                st.dataframe(country_rev.head(10), use_container_width=True)

                apply_plot_style()
                fig_c, ax_c = plt.subplots(figsize=(7, 4))
                ax_c.bar(plot_country[country_c].astype(str), plot_country["Revenue (£)"], color="#1565C0")
                ax_c.set_ylabel("Revenue (£)")
                ax_c.set_title(f"Top 10 Countries by Revenue {'(Excl. UK)' if ex_uk else ''}")
                ax_c.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"£{y:,.0f}"))
                plt.setp(ax_c.get_xticklabels(), rotation=35, ha="right")
                fig_c.tight_layout()
                st.pyplot(fig_c)
                plt.close(fig_c)
            else:
                st.info("Country column not available.")

        # Monthly Sales Trend
        with gt_c2:
            st.subheader("Monthly Sales Trend")
            if date_c:
                try:
                    sales_df["_DT_"] = pd.to_datetime(sales_df[date_c], errors="coerce")
                    valid_dates = sales_df.dropna(subset=["_DT_"]).copy()
                    valid_dates["YearMonth"] = valid_dates["_DT_"].dt.to_period("M").astype(str)
                    monthly_rev = valid_dates.groupby("YearMonth")["Revenue"].sum().reset_index()
                    monthly_rev.columns = ["Month", "Revenue (£)"]
                    monthly_rev = monthly_rev.sort_values(by="Month").reset_index(drop=True)

                    st.dataframe(monthly_rev, use_container_width=True)

                    apply_plot_style()
                    fig_m, ax_m = plt.subplots(figsize=(7, 4))
                    ax_m.plot(monthly_rev["Month"], monthly_rev["Revenue (£)"], marker="o", color="#1E88E5", linewidth=2.2)
                    ax_m.fill_between(range(len(monthly_rev)), monthly_rev["Revenue (£)"], alpha=0.15, color="#1E88E5")
                    ax_m.set_ylabel("Revenue (£)")
                    ax_m.set_title("Monthly Revenue Progression")
                    ax_m.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"£{y:,.0f}"))
                    plt.setp(ax_m.get_xticklabels(), rotation=35, ha="right")
                    fig_m.tight_layout()
                    st.pyplot(fig_m)
                    plt.close(fig_m)
                except Exception as e:
                    st.warning(f"Could not compute monthly trend: {e}")
            else:
                st.info("Date column not available.")


# ==============================================================================
# 10. MODULE 7: DATA VISUALIZATION
# ==============================================================================
elif app_mode == "🎨 Data Visualization":
    st.title("🎨 Data Visualization Studio")
    st.write("Generate, customize, and export 7 distinct statistical chart types.")
    st.divider()

    chart_type = st.selectbox(
        "Select Chart Type to Render:",
        options=[
            "1. Bar Chart",
            "2. Line Chart",
            "3. Pie Chart",
            "4. Histogram",
            "5. Scatter Plot",
            "6. Box Plot",
            "7. Correlation Heatmap",
        ],
    )

    fig = None
    apply_plot_style()

    # --- 1. BAR CHART ---
    if chart_type == "1. Bar Chart":
        st.subheader("📊 Bar Chart")
        b1, b2, b3, b4 = st.columns(4)
        x_col = b1.selectbox("Category Dimension (X-Axis):", options=df.columns.tolist())
        has_metric = b2.checkbox("Aggregate a numeric metric?", value=bool(num_cols))
        y_col = b3.selectbox("Numeric Metric (Y-Axis):", options=num_cols) if has_metric and num_cols else None
        b_agg = b4.selectbox("Function:", ["sum", "mean", "count"]) if has_metric and num_cols else "count"
        b_orient = st.radio("Orientation:", ["Vertical", "Horizontal"], horizontal=True)
        top_n = st.slider("Top N Categories:", 3, 25, 10)

        # Prepare data
        if y_col and has_metric:
            chart_data = df.groupby(x_col)[y_col].agg(b_agg).sort_values(ascending=False).head(top_n)
            y_label_str = f"{b_agg.capitalize()} of {y_col}"
        else:
            chart_data = df[x_col].value_counts().head(top_n)
            y_label_str = "Count / Frequency"

        fig, ax = plt.subplots(figsize=(9, 4.5))
        cats = [str(c) for c in chart_data.index]
        vals = chart_data.values
        colors = sns.color_palette("Blues_r", len(cats))

        if b_orient == "Horizontal":
            cats = cats[::-1]
            vals = vals[::-1]
            colors = colors[::-1]
            ax.barh(cats, vals, color=colors, edgecolor="#B0BEC5")
            ax.set_xlabel(y_label_str)
            ax.set_ylabel(x_col)
            ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f"{x:,.0f}"))
        else:
            ax.bar(cats, vals, color=colors, edgecolor="#B0BEC5")
            ax.set_ylabel(y_label_str)
            ax.set_xlabel(x_col)
            ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"{y:,.0f}"))
            plt.setp(ax.get_xticklabels(), rotation=30, ha="right")

        ax.set_title(f"Bar Chart: Top {top_n} {x_col} by {y_label_str}")
        fig.tight_layout()

    # --- 2. LINE CHART ---
    elif chart_type == "2. Line Chart":
        st.subheader("📈 Line Chart (Trend Analysis)")
        if not num_cols:
            st.warning("Line charts require at least one numerical column for the Y-Axis.")
        else:
            l1, l2, l3 = st.columns(3)
            x_col = l1.selectbox("X-Axis (Date, Sequence, or Category):", options=df.columns.tolist())
            y_col = l2.selectbox("Y-Axis (Numerical Metric):", options=num_cols)
            l_agg = l3.selectbox("Aggregation Function:", ["sum", "mean", "count"])

            # Compute aggregated points
            try:
                # If date-like, attempt chronological sorting
                if "date" in x_col.lower():
                    temp_df = df.copy()
                    temp_df["_TEMP_DATE_"] = pd.to_datetime(temp_df[x_col], errors="coerce")
                    line_data = temp_df.dropna(subset=["_TEMP_DATE_"]).groupby("_TEMP_DATE_")[y_col].agg(l_agg).sort_index()
                    line_data.index = [d.strftime("%Y-%m-%d") for d in line_data.index]
                else:
                    line_data = df.groupby(x_col)[y_col].agg(l_agg)
                    if len(line_data) > 30:
                        line_data = line_data.head(30)

                fig, ax = plt.subplots(figsize=(9, 4.5))
                x_vals = [str(x) for x in line_data.index]
                y_vals = line_data.values
                ax.plot(x_vals, y_vals, marker="o", color="#1E88E5", linewidth=2.2, label=f"{l_agg.capitalize()} of {y_col}")
                ax.fill_between(range(len(x_vals)), y_vals, alpha=0.15, color="#1E88E5")
                ax.set_title(f"Line Chart: {l_agg.capitalize()} of {y_col} across {x_col}")
                ax.set_xlabel(x_col)
                ax.set_ylabel(f"{l_agg.capitalize()} of {y_col}")
                ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"{y:,.0f}"))
                plt.setp(ax.get_xticklabels(), rotation=35, ha="right")
                ax.legend()
                fig.tight_layout()
            except Exception as e:
                st.error(f"Error rendering line chart: {e}")

    # --- 3. PIE CHART ---
    elif chart_type == "3. Pie Chart":
        st.subheader("🥧 Pie Chart (Composition Breakdown)")
        if not cat_cols:
            st.warning("Pie chart requires at least one categorical column.")
        else:
            p1, p2 = st.columns(2)
            pie_col = p1.selectbox("Categorical Column:", options=cat_cols)
            top_slices = p2.slider("Maximum Slices to Display:", 3, 10, 6)

            pie_series = df[pie_col].value_counts()
            if len(pie_series) > top_slices:
                top_data = pie_series.head(top_slices).copy()
                top_data["Other"] = pie_series.iloc[top_slices:].sum()
                pie_series = top_data

            fig, ax = plt.subplots(figsize=(7, 5))
            colors = sns.color_palette("Blues_r", len(pie_series))
            ax.pie(
                pie_series.values,
                labels=[str(l) for l in pie_series.index],
                autopct="%1.1f%%",
                startangle=140,
                colors=colors,
                wedgeprops=dict(width=0.6, edgecolor="#FFFFFF", linewidth=2),
            )
            ax.set_title(f"Pie Composition: {pie_col}")
            fig.tight_layout()

    # --- 4. HISTOGRAM ---
    elif chart_type == "4. Histogram":
        st.subheader("📊 Histogram (Distribution & Spread)")
        if not num_cols:
            st.warning("Histogram requires a numerical column.")
        else:
            h1, h2, h3 = st.columns(3)
            h_col = h1.selectbox("Numerical Column:", options=num_cols)
            bins = h2.slider("Number of Bins:", 5, 80, 25)
            kde = h3.checkbox("Show Density Curve (KDE)?", value=True)

            data_h = df[h_col].dropna()
            fig, ax = plt.subplots(figsize=(9, 4.5))
            sns.histplot(data_h, bins=bins, kde=kde, color="#29B6F6", ax=ax, edgecolor="#FFFFFF")
            mean_v = float(data_h.mean()) if len(data_h) > 0 else 0
            ax.axvline(mean_v, color="#D32F2F", linestyle="--", linewidth=1.8, label=f"Mean: {mean_v:,.2f}")
            ax.set_title(f"Histogram: Distribution of {h_col}")
            ax.set_xlabel(h_col)
            ax.set_ylabel("Frequency")
            ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"{y:,.0f}"))
            ax.legend()
            fig.tight_layout()

    # --- 5. SCATTER PLOT ---
    elif chart_type == "5. Scatter Plot":
        st.subheader("📍 Scatter Plot (Bivariate Relationship)")
        if len(num_cols) < 2:
            st.warning("Scatter plot requires at least two numerical columns.")
        else:
            s1, s2, s3 = st.columns(3)
            sc_x = s1.selectbox("X-Axis (Numerical):", options=num_cols, index=0)
            sc_y = s2.selectbox("Y-Axis (Numerical):", options=num_cols, index=min(1, len(num_cols)-1))
            sc_hue_on = s3.checkbox("Color by Category (Hue)?", value=False)
            sc_hue = s3.selectbox("Category Column:", options=cat_cols) if sc_hue_on and cat_cols else None

            sample_sc = df[[sc_x, sc_y] + ([sc_hue] if sc_hue else [])].dropna()
            if len(sample_sc) > 5000:
                sample_sc = sample_sc.sample(n=5000, random_state=42)

            fig, ax = plt.subplots(figsize=(9, 4.5))
            sns.scatterplot(data=sample_sc, x=sc_x, y=sc_y, hue=sc_hue, alpha=0.6, ax=ax, palette="tab10" if sc_hue else None)
            ax.set_title(f"Scatter Plot: {sc_x} vs {sc_y}")
            ax.set_xlabel(sc_x)
            ax.set_ylabel(sc_y)
            ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, p: f"{x:,.0f}"))
            ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"{y:,.0f}"))
            fig.tight_layout()

    # --- 6. BOX PLOT ---
    elif chart_type == "6. Box Plot":
        st.subheader("📦 Box Plot (Quartiles & Outlier Detection)")
        if not num_cols:
            st.warning("Box plot requires a numerical column.")
        else:
            bx1, bx2 = st.columns(2)
            bx_num = bx1.selectbox("Numerical Column:", options=num_cols)
            has_bx_cat = bx2.checkbox("Group by Categorical Feature?", value=False)
            bx_cat = bx2.selectbox("Categorical Feature:", options=cat_cols) if has_bx_cat and cat_cols else None

            fig, ax = plt.subplots(figsize=(9, 4.5))
            if bx_cat:
                top_cats = df[bx_cat].value_counts().head(8).index
                bx_data = df[df[bx_cat].isin(top_cats)]
                sns.boxplot(data=bx_data, x=bx_cat, y=bx_num, palette="Blues_r", ax=ax)
                plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
                ax.set_title(f"Box Plot: {bx_num} grouped by {bx_cat}")
            else:
                sns.boxplot(y=df[bx_num].dropna(), color="#42A5F5", ax=ax)
                ax.set_title(f"Box Plot: {bx_num}")

            ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda y, p: f"{y:,.0f}"))
            fig.tight_layout()

    # --- 7. CORRELATION HEATMAP ---
    elif chart_type == "7. Correlation Heatmap":
        st.subheader("🔥 Correlation Heatmap")
        if len(num_cols) < 2:
            st.warning("Correlation heatmap requires at least two numerical columns.")
        else:
            corr_mat = df[num_cols].corr(method="pearson").round(2)
            fig, ax = plt.subplots(figsize=(7, 5))
            sns.heatmap(corr_mat, annot=True, cmap="Blues", fmt=".2f", vmin=-1, vmax=1, square=True, ax=ax)
            ax.set_title("Pairwise Pearson Correlation Heatmap")
            fig.tight_layout()

    # Render figure & Download Button
    if fig is not None:
        st.pyplot(fig)
        st.session_state["current_chart_fig"] = fig

        # Download PNG Button
        png_bytes = fig_to_png_bytes(fig, dpi=300)
        chart_slug = chart_type.split(". ")[-1].replace(" ", "_").lower()
        st.download_button(
            label=f"📥 Download {chart_type} as PNG (300 DPI)",
            data=png_bytes,
            file_name=f"{chart_slug}.png",
            mime="image/png",
        )
        plt.close(fig)


# ==============================================================================
# 11. MODULE 8: DOWNLOAD RESULTS
# ==============================================================================
elif app_mode == "📥 Download Results":
    st.title("📥 Download Results & Reports Hub")
    st.write("Export your transformed dataset, analysis tables, and publication-ready charts.")
    st.divider()

    st.subheader("1. Download Cleaned Working Dataset")
    st.write(f"Active dataset in memory contains **{len(df):,}** records and **{len(df.columns)}** columns.")
    cleaned_csv = df.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        label="📥 Download Cleaned Dataset (CSV)",
        data=cleaned_csv,
        file_name="Cleaned_Dataset.csv",
        mime="text/csv",
        type="primary",
    )

    st.divider()

    st.subheader("2. Download Analysis & GroupBy Results")
    if st.session_state["analysis_result_df"] is not None:
        res_df = st.session_state["analysis_result_df"]
        st.dataframe(res_df.head(5), use_container_width=True)
        res_csv = res_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="📥 Download Analysis Table (CSV)",
            data=res_csv,
            file_name="Analysis_Results.csv",
            mime="text/csv",
        )
    else:
        st.caption("Generate an aggregation in **'🧩 Grouping & Aggregation'** to enable table download here.")

    st.divider()

    st.subheader("3. Download Active Chart")
    if st.session_state["current_chart_fig"] is not None:
        p_bytes = fig_to_png_bytes(st.session_state["current_chart_fig"], dpi=300)
        st.download_button(
            label="📥 Download Active Chart (300 DPI PNG)",
            data=p_bytes,
            file_name="Dashboard_Chart.png",
            mime="image/png",
        )
    else:
        st.caption("Generate a chart in **'🎨 Data Visualization'** to enable chart download here.")

    st.divider()

    st.subheader("4. Applied Cleaning Operations Audit Trail")
    if st.session_state["cleaning_history"]:
        for i, step in enumerate(st.session_state["cleaning_history"], 1):
            st.write(f"{i}. {step}")
    else:
        st.write("Dataset is currently unaltered (no cleaning transformations applied).")


st.divider()
st.caption("Smart Data Analytics and Visualization Dashboard Using Python | Master of Computer Applications (MCA)")

# Direct execution fallback for VS Code play button
if __name__ == "__main__":
    from streamlit import runtime
    if not runtime.exists():
        import sys
        from streamlit.web import cli as stcli
        sys.argv = ["streamlit", "run", str(Path(__file__).resolve())]
        sys.exit(stcli.main())
