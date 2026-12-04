"""
pages/3_Data_Analysis.py
Multi-dimensional Statistical Analysis, GroupBy Engine, Correlation, and Business Intelligence.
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
    detect_ecommerce_dataset,
    init_session_state,
)
from modules.data_analysis import (
    get_descriptive_stats,
    get_grouped_aggregation,
    get_correlation_matrix,
    get_value_counts,
    get_ecommerce_kpis,
)
from modules.visualizations import (
    plot_bar_chart,
    plot_line_chart,
    plot_correlation_heatmap,
    plot_pie_chart,
)
from modules.export import dataframe_to_csv_bytes

st.set_page_config(page_title="Data Analysis Engine", page_icon="📈", layout="wide")
init_session_state()

if st.session_state["raw_df"] is None:
    st.session_state["raw_df"] = load_default_dataset()
    st.session_state["working_df"] = st.session_state["raw_df"].copy()

df = st.session_state["working_df"] if st.session_state["working_df"] is not None else st.session_state["raw_df"]
col_types = get_column_types(df)
is_ecommerce, ecom_map = detect_ecommerce_dataset(df)

st.title("📈 Data Analysis & Statistical Modeling Engine")
st.markdown(
    f"**Active Dataset:** `{st.session_state['dataset_name']}` | "
    f"**Total Observations:** `{len(df):,}` | "
    f"**Numeric Features:** `{len(col_types['numeric'])}` | "
    f"**Categorical Features:** `{len(col_types['categorical'])}`"
)
st.write("Perform rigorous statistical modeling, slice-and-dice aggregations, correlation tests, and domain business metrics.")
st.divider()

# Create tabs
tab_titles = ["📊 Descriptive Statistics", "🧩 GroupBy Aggregator", "🔥 Correlation Analysis", "🏷️ Categorical Frequencies"]
if is_ecommerce:
    tab_titles.append("🛒 E-Commerce Deep Dive")

tabs = st.tabs(tab_titles)


# --- TAB 1: DESCRIPTIVE STATISTICS ---
with tabs[0]:
    st.subheader("Parametric & Non-Parametric Summary Statistics")
    num_summary, cat_summary = get_descriptive_stats(df)

    if not num_summary.empty:
        st.markdown("#### Numeric Variables Distribution Measures")
        st.dataframe(num_summary, use_container_width=True)
        
        # Statistical commentary
        st.info(
            "💡 **Statistical Interpretations:** "
            "High skewness indicates asymmetric data distribution. "
            "When the Mean substantially deviates from the Median (50%), the distribution is influenced by extreme outliers."
        )
    else:
        st.info("No numeric columns present in this dataset.")

    if cat_summary is not None and not cat_summary.empty:
        st.markdown("#### Categorical Variables Summary")
        st.dataframe(cat_summary, use_container_width=True)


# --- TAB 2: GROUPBY AGGREGATOR ---
with tabs[1]:
    st.subheader("Multi-Dimensional GroupBy Aggregation")
    st.write("Group records by categorical dimensions and calculate summary measures on numeric metrics.")

    cat_options = col_types["categorical"] + [c for c in df.columns if df[c].nunique() < 100 and c not in col_types["categorical"]]
    num_options = col_types["numeric"]

    if not cat_options or not num_options:
        st.warning("GroupBy aggregation requires at least one categorical/discrete column and one numeric column.")
    else:
        g_c1, g_c2, g_c3, g_c4 = st.columns(4)
        with g_c1:
            group_col = st.selectbox("Group By (Dimension):", options=cat_options, index=0)
        with g_c2:
            metric_col = st.selectbox("Aggregate (Metric):", options=num_options, index=0)
        with g_c3:
            agg_func = st.selectbox("Aggregation Function:", options=["sum", "mean", "median", "count", "min", "max", "std"], index=0)
        with g_c4:
            top_n = st.selectbox("Top N Records:", options=[5, 10, 20, 50, 100], index=1)

        try:
            agg_result = get_grouped_aggregation(
                df, group_col=group_col, target_col=metric_col, agg_func=agg_func, top_n=top_n
            )
            
            res_col, plot_col = st.columns([1, 1])
            with res_col:
                st.markdown(f"##### Aggregation Table (Top {top_n})")
                st.dataframe(agg_result, use_container_width=True)
                
                # Download CSV
                agg_csv = dataframe_to_csv_bytes(agg_result)
                st.download_button(
                    label=f"📥 Download Aggregated Data (CSV)",
                    data=agg_csv,
                    file_name=f"groupby_{group_col}_{metric_col}_{agg_func}.csv",
                    mime="text/csv",
                )

            with plot_col:
                st.markdown("##### Visual Representation")
                val_col_name = agg_result.columns[1]
                fig_agg = plot_bar_chart(
                    agg_result,
                    cat_col=group_col,
                    val_col=val_col_name,
                    title=f"{agg_func.capitalize()} of {metric_col} by {group_col}",
                    orientation="vertical" if top_n <= 10 else "horizontal",
                    figsize=(7, 4.5),
                )
                st.pyplot(fig_agg)

        except Exception as e:
            st.error(f"Error computing GroupBy: {e}")


# --- TAB 3: CORRELATION ANALYSIS ---
with tabs[2]:
    st.subheader("Bivariate Correlation Analysis")
    st.write("Evaluate linear relationships between continuous attributes using Pearson correlation coefficient ($r$).")

    if len(col_types["numeric"]) < 2:
        st.info("Correlation analysis requires at least 2 numeric features.")
    else:
        method = st.radio("Correlation Method:", options=["pearson", "spearman"], horizontal=True)
        corr_matrix = get_correlation_matrix(df, method=method)

        c_col1, c_col2 = st.columns([1, 1])
        with c_col1:
            st.markdown(f"##### Correlation Heatmap ({method.capitalize()})")
            fig_corr = plot_correlation_heatmap(corr_matrix, title=f"{method.capitalize()} Correlation Heatmap", figsize=(6.5, 5))
            st.pyplot(fig_corr)

        with c_col2:
            st.markdown("##### Correlation Matrix Values")
            st.dataframe(corr_matrix, use_container_width=True)
            st.caption("Values range from -1.0 (perfect negative) to +1.0 (perfect positive). 0 denotes no linear association.")


# --- TAB 4: CATEGORICAL FREQUENCIES ---
with tabs[3]:
    st.subheader("Categorical Frequency Distribution")
    
    if not col_types["categorical"]:
        st.info("No categorical features found in current dataset.")
    else:
        f_col1, f_col2 = st.columns([1, 1])
        with f_col1:
            cat_choice = st.selectbox("Select Categorical Attribute:", options=col_types["categorical"])
            freq_n = st.slider("Top N Categories:", min_value=3, max_value=25, value=10)
            
            freq_df = get_value_counts(df, cat_choice, top_n=freq_n)
            st.dataframe(freq_df, use_container_width=True)

        with f_col2:
            st.markdown(f"##### Category Share: `{cat_choice}`")
            fig_pie = plot_pie_chart(
                df, cat_col=cat_choice, top_n=min(freq_n, 7), title=f"Distribution of {cat_choice}", figsize=(6.5, 5)
            )
            st.pyplot(fig_pie)


# --- TAB 5: E-COMMERCE DEEP DIVE ---
if is_ecommerce:
    with tabs[4]:
        st.subheader("🛒 E-Commerce Business Intelligence Deep Dive")
        st.write("Detailed revenue, order, customer, and geographical performance metrics.")

        try:
            ecom = get_ecommerce_kpis(df, ecom_map)

            # High-level KPIs
            ek1, ek2, ek3, ek4, ek5, ek6 = st.columns(6)
            ek1.metric("Total Revenue", f"£{ecom['total_revenue']:,.2f}")
            ek2.metric("Total Units", f"{ecom['total_units']:,}")
            ek3.metric("Total Orders", f"{ecom['total_orders']:,}")
            ek4.metric("Avg Order Value", f"£{ecom['aov']:,.2f}")
            ek5.metric("Customers", f"{ecom['total_customers']:,}")
            ek6.metric("Countries", f"{ecom['total_countries']}")

            st.divider()

            # Monthly Trend & Country Performance
            m_col, c_col = st.columns(2)
            with m_col:
                st.markdown("##### Monthly Sales Trajectory")
                if not ecom["monthly_sales"].empty:
                    st.dataframe(ecom["monthly_sales"], use_container_width=True, height=220)
                    fig_m = plot_line_chart(ecom["monthly_sales"], "Month", "Revenue (£)", figsize=(7, 3.8))
                    st.pyplot(fig_m)
                else:
                    st.info("Date column not recognized for monthly breakdown.")

            with c_col:
                st.markdown("##### Top 10 Revenue-Generating Countries")
                if not ecom["top_countries_rev"].empty:
                    st.dataframe(ecom["top_countries_rev"], use_container_width=True, height=220)
                    fig_c = plot_bar_chart(
                        ecom["top_countries_rev"],
                        cat_col="Country",
                        val_col="Total Revenue (£)",
                        title="Top Countries by Revenue",
                        orientation="horizontal",
                        figsize=(7, 3.8),
                    )
                    st.pyplot(fig_c)
                else:
                    st.info("Country column not available.")

            st.divider()

            # Product & Customer Insights
            p_col, cust_col = st.columns(2)
            with p_col:
                st.markdown("##### Top 10 Revenue-Generating Products")
                if not ecom["top_products_rev"].empty:
                    st.dataframe(ecom["top_products_rev"], use_container_width=True)

            with cust_col:
                st.markdown("##### Customer Concentration (Pareto Principle / 80-20 Rule)")
                cust_attr = ecom_map.get("customer")
                if cust_attr and cust_attr in df.columns:
                    c_sales = df.groupby(cust_attr)["TotalSales" if "TotalSales" in df.columns else df.columns[0]].sum().sort_values(ascending=False)
                    total_c_rev = c_sales.sum()
                    cum_rev = c_sales.cumsum() / total_c_rev
                    top_20_pct_count = int(len(c_sales) * 0.20)
                    top_20_pct_rev_share = (c_sales.head(top_20_pct_count).sum() / total_c_rev) * 100 if total_c_rev > 0 else 0
                    
                    st.write(
                        f"- Total Unique Purchasing Customers: **{len(c_sales):,}**\n"
                        f"- Top 20% Customers: **{top_20_pct_count:,} accounts**\n"
                        f"- Revenue Contribution of Top 20%: **{top_20_pct_rev_share:.1f}%**"
                    )
                    st.progress(min(float(top_20_pct_rev_share / 100), 1.0))
                    st.caption("Demonstrates the Pareto principle in retail: majority of revenue stems from top customer cohort.")

        except Exception as e:
            st.error(f"Error computing E-Commerce KPIs: {e}")
