"""
modules/export.py
Data export utilities for CSV, Excel (.xlsx), and automated Markdown/Text reports.
"""

from datetime import datetime
import io
from pathlib import Path
from typing import Dict, List, Optional, Any
import pandas as pd


OUTPUT_DIR = Path("D:/Ecommerce_Sales_Analysis/Output")
PROCESSED_DIR = Path("D:/Ecommerce_Sales_Analysis/Dataset/Processed")


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """
    Converts DataFrame to UTF-8-SIG encoded CSV bytes (compatible with MS Excel).
    """
    return df.to_csv(index=False).encode("utf-8-sig")


def dataframe_to_excel_bytes(df: pd.DataFrame, sheet_name: str = "Cleaned_Data") -> bytes:
    """
    Converts DataFrame to Excel (.xlsx) bytes in-memory using openpyxl.
    """
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        # If DataFrame exceeds Excel's 1,048,576 row limit, slice it safely
        if len(df) > 1000000:
            df.iloc[:1000000].to_excel(writer, sheet_name=sheet_name, index=False)
        else:
            df.to_excel(writer, sheet_name=sheet_name, index=False)
    output.seek(0)
    return output.getvalue()


def generate_markdown_report(
    df: pd.DataFrame,
    dataset_name: str,
    quality_summary: Dict[str, Any],
    cleaning_history: List[str],
    ecommerce_kpis: Optional[Dict[str, Any]] = None,
) -> str:
    """
    Generates a structured, professional project report in Markdown format.
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    report = f"""# Smart Data Analytics and Visualization Dashboard
## Automated Project Report & Executive Summary

- **Generated Date & Time:** {timestamp}
- **Active Dataset:** `{dataset_name}`
- **Course / Subject:** Data Analytics and Visualization (DAV)
- **Project Type:** MCA Mini Project
- **Application Environment:** Streamlit Web Dashboard

---

### 1. Dataset Overview & Profile

| Metric | Value |
|---|---|
| **Total Records (Rows)** | {quality_summary.get('total_rows', 0):,} |
| **Total Attributes (Columns)** | {quality_summary.get('total_cols', 0)} |
| **Memory Consumption** | {quality_summary.get('memory_mb', 0)} MB |
| **Missing Values Count** | {quality_summary.get('total_missing', 0):,} ({quality_summary.get('missing_pct', 0)}%) |
| **Duplicate Records Count** | {quality_summary.get('total_duplicates', 0):,} ({quality_summary.get('duplicates_pct', 0)}%) |

---

### 2. Column Profiling & Data Types

| Column Name | Data Type | Non-Null Count | Missing Count | Missing % | Unique Count |
|---|---|---|---|---|---|
"""
    col_df = quality_summary.get("col_stats_df")
    if col_df is not None and not col_df.empty:
        for _, r in col_df.iterrows():
            report += f"| `{r['Column']}` | `{r['Type']}` | {r['Non-Null Count']:,} | {r['Missing Count']:,} | {r['Missing %']}% | {r['Unique Count']:,} |\n"

    report += """
---

### 3. Data Cleaning Pipeline Audit Log

"""
    if cleaning_history:
        for idx, item in enumerate(cleaning_history, 1):
            report += f"{idx}. {item}\n"
    else:
        report += "_No data cleaning transformations applied yet. Dataset is currently in raw state._\n"

    # E-Commerce Section if applicable
    if ecommerce_kpis:
        report += f"""
---

### 4. E-Commerce Business Intelligence & Sales KPIs

| KPI Metric | Value |
|---|---|
| **Total Revenue** | £{ecommerce_kpis.get('total_revenue', 0):,.2f} |
| **Total Units Sold** | {ecommerce_kpis.get('total_units', 0):,} |
| **Total Completed Orders** | {ecommerce_kpis.get('total_orders', 0):,} |
| **Average Order Value (AOV)** | £{ecommerce_kpis.get('aov', 0):,.2f} |
| **Unique Customers** | {ecommerce_kpis.get('total_customers', 0):,} |
| **Customer Countries** | {ecommerce_kpis.get('total_countries', 0)} |

#### Top 5 Products by Revenue:
"""
        top_p = ecommerce_kpis.get("top_products_rev")
        if top_p is not None and not top_p.empty:
            for idx, r in top_p.head(5).iterrows():
                report += f"- **{r.iloc[0]}**: £{r.iloc[1]:,.2f}\n"

        report += "\n#### Top 5 Countries by Revenue:\n"
        top_c = ecommerce_kpis.get("top_countries_rev")
        if top_c is not None and not top_c.empty:
            for idx, r in top_c.head(5).iterrows():
                report += f"- **{r.iloc[0]}**: £{r.iloc[1]:,.2f}\n"

    report += """
---

### 5. Technical Stack & Implementation

- **Language:** Python 3.13
- **Framework:** Streamlit (Multipage Web Architecture)
- **Data Engineering:** Pandas & NumPy
- **Visual Analytics:** Matplotlib & Seaborn
- **Excel Processing:** OpenPyXL
- **Architecture:** Modular, dynamic dataset agnostic design

---
*Report generated automatically by Smart Data Analytics and Visualization Dashboard.*
"""
    return report


def save_dataset_to_disk(df: pd.DataFrame, filename: str, folder: str = "output") -> str:
    """
    Saves DataFrame to CSV on disk in Output or Dataset/Processed folder.
    """
    target_dir = PROCESSED_DIR if folder == "processed" else OUTPUT_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / filename
    df.to_csv(target_path, index=False, encoding="utf-8-sig")
    return str(target_path)
