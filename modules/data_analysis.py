"""
modules/data_analysis.py
Descriptive statistics, multi-dimensional GroupBy aggregations,
correlation calculations, categorical frequency tables, and e-commerce KPIs.
"""

from typing import Dict, List, Optional, Tuple, Any, Union
import numpy as np
import pandas as pd


def get_descriptive_stats(df: pd.DataFrame) -> Tuple[pd.DataFrame, Optional[pd.DataFrame]]:
    """
    Computes comprehensive statistical summary for numeric and categorical columns.
    Returns (numeric_summary_df, categorical_summary_df).
    """
    num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    cat_cols = df.select_dtypes(include=["object", "category", "string", "bool"]).columns.tolist()

    # Numeric summary
    if num_cols:
        desc = df[num_cols].describe().T
        # Add additional statistical indicators
        desc["variance"] = df[num_cols].var()
        desc["skewness"] = df[num_cols].skew()
        desc["kurtosis"] = df[num_cols].kurt()
        desc["median"] = df[num_cols].median()
        
        # Reorder columns logically
        col_order = ["count", "mean", "median", "std", "variance", "min", "25%", "50%", "75%", "max", "skewness", "kurtosis"]
        available_order = [c for c in col_order if c in desc.columns]
        num_summary = desc[available_order].round(2)
        num_summary.index.name = "Numeric Column"
    else:
        num_summary = pd.DataFrame()

    # Categorical summary
    if cat_cols:
        cat_summary = df[cat_cols].describe().T
        cat_summary.index.name = "Categorical Column"
    else:
        cat_summary = None

    return num_summary, cat_summary


def get_grouped_aggregation(
    df: pd.DataFrame,
    group_col: str,
    target_col: str,
    agg_func: str = "sum",
    top_n: Optional[int] = 10,
    sort_descending: bool = True,
) -> pd.DataFrame:
    """
    Performs GroupBy aggregation on group_col aggregating target_col.
    agg_func can be 'sum', 'mean', 'median', 'count', 'min', 'max', 'std'.
    """
    if group_col not in df.columns or target_col not in df.columns:
        raise ValueError(f"Columns '{group_col}' or '{target_col}' not found in DataFrame.")

    agg_map = {
        "sum": "sum",
        "mean": "mean",
        "median": "median",
        "count": "count",
        "min": "min",
        "max": "max",
        "std": "std",
    }
    func = agg_map.get(agg_func.lower(), "sum")

    # Aggregate
    agg_series = df.groupby(group_col)[target_col].agg(func)
    
    col_name = f"{agg_func.capitalize()} of {target_col}"
    res_df = agg_series.reset_index(name=col_name)
    
    if sort_descending:
        res_df = res_df.sort_values(by=col_name, ascending=False)
    else:
        res_df = res_df.sort_values(by=col_name, ascending=True)

    if top_n and top_n > 0:
        res_df = res_df.head(top_n)

    return res_df.reset_index(drop=True)


def get_correlation_matrix(df: pd.DataFrame, method: str = "pearson") -> pd.DataFrame:
    """
    Computes pairwise correlation between all numeric columns.
    Returns empty DataFrame if fewer than 2 numeric columns exist.
    """
    num_df = df.select_dtypes(include=[np.number])
    if num_df.shape[1] < 2:
        return pd.DataFrame()
    
    corr = num_df.corr(method=method)
    return corr.round(3)


def get_value_counts(df: pd.DataFrame, column: str, top_n: int = 10) -> pd.DataFrame:
    """
    Computes frequency distribution and percentage for a column.
    """
    if column not in df.columns:
        raise ValueError(f"Column '{column}' not in DataFrame.")

    counts = df[column].value_counts(dropna=False)
    total = len(df)
    
    res = pd.DataFrame({
        "Category / Value": counts.index.astype(str),
        "Count": counts.values,
        "Percentage (%)": ((counts.values / total) * 100).round(2),
    })

    if top_n and top_n > 0:
        res = res.head(top_n)

    return res


def get_ecommerce_kpis(df: pd.DataFrame, mapping: Dict[str, str]) -> Dict[str, Any]:
    """
    Computes comprehensive business and retail KPIs for e-commerce datasets.
    """
    inv_col = mapping.get("invoice")
    qty_col = mapping.get("quantity")
    price_col = mapping.get("unitprice")
    date_col = mapping.get("date")
    desc_col = mapping.get("description")
    cust_col = mapping.get("customer")
    country_col = mapping.get("country")

    # Ensure TotalSales exists or calculate on the fly
    if "TotalSales" in df.columns:
        sales_series = df["TotalSales"]
    elif qty_col and price_col and qty_col in df.columns and price_col in df.columns:
        sales_series = df[qty_col] * df[price_col]
    else:
        sales_series = pd.Series([0] * len(df))

    total_revenue = float(sales_series.sum())
    total_units = int(df[qty_col].sum()) if (qty_col and qty_col in df.columns) else 0
    total_orders = int(df[inv_col].nunique()) if (inv_col and inv_col in df.columns) else len(df)
    aov = (total_revenue / total_orders) if total_orders > 0 else 0.0
    
    total_customers = int(df[cust_col].nunique()) if (cust_col and cust_col in df.columns) else 0
    total_countries = int(df[country_col].nunique()) if (country_col and country_col in df.columns) else 0

    # Top products by revenue
    top_products_rev = pd.DataFrame()
    if desc_col and desc_col in df.columns:
        top_prod = df.groupby(desc_col)[sales_series.name if hasattr(sales_series, 'name') and sales_series.name else 'TotalSales'].sum() if "TotalSales" in df.columns else df.assign(TempSales=sales_series).groupby(desc_col)["TempSales"].sum()
        top_products_rev = top_prod.sort_values(ascending=False).head(10).reset_index()
        top_products_rev.columns = ["Product Description", "Total Revenue (£)"]

    # Top countries by revenue
    top_countries_rev = pd.DataFrame()
    if country_col and country_col in df.columns:
        top_c = df.groupby(country_col)[sales_series.name if hasattr(sales_series, 'name') and sales_series.name else 'TotalSales'].sum() if "TotalSales" in df.columns else df.assign(TempSales=sales_series).groupby(country_col)["TempSales"].sum()
        top_countries_rev = top_c.sort_values(ascending=False).head(10).reset_index()
        top_countries_rev.columns = ["Country", "Total Revenue (£)"]

    # Monthly sales trend
    monthly_sales = pd.DataFrame()
    if date_col and date_col in df.columns:
        try:
            dates = pd.to_datetime(df[date_col], errors="coerce")
            month_yr = dates.dt.to_period("M").astype(str)
            m_agg = df.assign(YearMonth=month_yr, SalesAmt=sales_series).groupby("YearMonth")["SalesAmt"].sum().reset_index()
            m_agg = m_agg.sort_values("YearMonth")
            m_agg.columns = ["Month", "Revenue (£)"]
            monthly_sales = m_agg
        except Exception:
            pass

    return {
        "total_revenue": total_revenue,
        "total_units": total_units,
        "total_orders": total_orders,
        "aov": aov,
        "total_customers": total_customers,
        "total_countries": total_countries,
        "top_products_rev": top_products_rev,
        "top_countries_rev": top_countries_rev,
        "monthly_sales": monthly_sales,
    }
