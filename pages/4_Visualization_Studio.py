"""
pages/4_Visualization_Studio.py
Interactive Visualization Studio supporting 7 chart types, dynamic validation, and 300 DPI exports.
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
    init_session_state,
)
from modules.visualizations import (
    plot_bar_chart,
    plot_line_chart,
    plot_pie_chart,
    plot_histogram,
    plot_scatter,
    plot_boxplot,
    plot_correlation_heatmap,
    fig_to_bytes,
    save_figure_to_disk,
)
from modules.data_analysis import get_correlation_matrix

st.set_page_config(page_title="Visualization Studio", page_icon="🎨", layout="wide")
init_session_state()

if st.session_state["raw_df"] is None:
    st.session_state["raw_df"] = load_default_dataset()
    st.session_state["working_df"] = st.session_state["raw_df"].copy()

df = st.session_state["working_df"] if st.session_state["working_df"] is not None else st.session_state["raw_df"]
col_types = get_column_types(df)

st.title("🎨 Interactive Visualization Studio")
st.markdown(
    f"**Active Dataset:** `{st.session_state['dataset_name']}` | "
    f"**Available Records:** `{len(df):,}` | "
    f"**Visual Gallery Items:** `{len(st.session_state['generated_charts'])}`"
)
st.write("Construct publication-grade statistical charts with dynamic axis assignment, live customization, and high-resolution exports.")
st.divider()

# Studio Layout: Sidebar Controls + Main Display
chart_types = [
    "Vertical Bar Chart",
    "Horizontal Bar Chart",
    "Line Trend Chart",
    "Composition Pie / Donut Chart",
    "Histogram & Density (KDE)",
    "Bivariate Scatter Plot",
    "Box & Whisker Plot",
    "Correlation Heatmap",
]

ctrl_col, preview_col = st.columns([1, 2])

with ctrl_col:
    st.subheader("🛠️ Chart Configuration")
    selected_chart = st.selectbox("1. Select Chart Type:", options=chart_types)

    st.markdown("---")
    st.markdown("**2. Axis & Column Mapping**")

    fig = None
    fig_title = f"{selected_chart}"

    # Controls conditional on chart type
    if selected_chart in ["Vertical Bar Chart", "Horizontal Bar Chart"]:
        cat_col = st.selectbox("Categorical / Group Dimension:", options=df.columns.tolist())
        has_val = st.checkbox("Aggregate a specific numeric metric?", value=True if col_types["numeric"] else False)
        
        val_col = None
        agg_func = "sum"
        if has_val and col_types["numeric"]:
            val_col = st.selectbox("Numeric Metric:", options=col_types["numeric"])
            agg_func = st.selectbox("Aggregation Function:", options=["sum", "mean", "count"])
        
        top_n = st.slider("Top N Categories:", min_value=3, max_value=25, value=10)
        palette = st.selectbox("Color Palette:", options=["Blues_r", "viridis", "crest", "magma", "mako"])
        custom_title = st.text_input("Chart Title:", value=f"Top {top_n} {cat_col} by {val_col if val_col else 'Frequency'}")

    elif selected_chart == "Line Trend Chart":
        x_col = st.selectbox("X-Axis (Date or Sequence):", options=df.columns.tolist())
        if not col_types["numeric"]:
            st.warning("Line charts require at least one numeric metric for Y-axis.")
            st.stop()
        y_col = st.selectbox("Y-Axis (Numeric Metric):", options=col_types["numeric"])
        agg_func = st.selectbox("Aggregation Function:", options=["sum", "mean", "count"])
        line_color = st.color_picker("Line Color:", value="#1E88E5")
        custom_title = st.text_input("Chart Title:", value=f"{agg_func.capitalize()} of {y_col} across {x_col}")

    elif selected_chart == "Composition Pie / Donut Chart":
        cat_col = st.selectbox("Category Dimension:", options=df.columns.tolist())
        has_val = st.checkbox("Weight by numeric column?", value=False)
        val_col = None
        if has_val and col_types["numeric"]:
            val_col = st.selectbox("Weight Column:", options=col_types["numeric"])
        top_n = st.slider("Max Slices (Remainder grouped to 'Other'):", min_value=3, max_value=12, value=6)
        custom_title = st.text_input("Chart Title:", value=f"Composition Distribution of {cat_col}")

    elif selected_chart == "Histogram & Density (KDE)":
        if not col_types["numeric"]:
            st.warning("Histograms require a numeric column.")
            st.stop()
        num_col = st.selectbox("Continuous Numeric Column:", options=col_types["numeric"])
        bins = st.slider("Number of Bins:", min_value=10, max_value=100, value=30)
        kde = st.checkbox("Overlay Kernel Density Estimate (KDE)", value=True)
        show_stats = st.checkbox("Display Mean & Median Lines", value=True)
        hist_color = st.color_picker("Bar Color:", value="#29B6F6")
        custom_title = st.text_input("Chart Title:", value=f"Distribution Analysis of {num_col}")

    elif selected_chart == "Bivariate Scatter Plot":
        if len(col_types["numeric"]) < 2:
            st.warning("Scatter plot requires at least two numeric columns.")
            st.stop()
        x_col = st.selectbox("X-Axis (Numeric):", options=col_types["numeric"], index=0)
        y_col = st.selectbox("Y-Axis (Numeric):", options=col_types["numeric"], index=min(1, len(col_types["numeric"])-1))
        
        has_hue = st.checkbox("Group by categorical attribute (Hue)?", value=False)
        hue_col = None
        if has_hue and col_types["categorical"]:
            hue_col = st.selectbox("Hue Attribute:", options=col_types["categorical"])
        
        alpha = st.slider("Point Transparency (Alpha):", min_value=0.1, max_value=1.0, value=0.6, step=0.05)
        custom_title = st.text_input("Chart Title:", value=f"Bivariate Relationship: {x_col} vs {y_col}")

    elif selected_chart == "Box & Whisker Plot":
        if not col_types["numeric"]:
            st.warning("Box plots require at least one numeric feature.")
            st.stop()
        num_col = st.selectbox("Continuous Numeric Column:", options=col_types["numeric"])
        has_group = st.checkbox("Group by Categorical Feature?", value=False)
        cat_col = None
        if has_group and col_types["categorical"]:
            cat_col = st.selectbox("Grouping Feature:", options=col_types["categorical"])
        top_n = st.slider("Max Groups:", min_value=3, max_value=15, value=8)
        custom_title = st.text_input("Chart Title:", value=f"Box Plot Distribution of {num_col}")

    elif selected_chart == "Correlation Heatmap":
        if len(col_types["numeric"]) < 2:
            st.warning("Correlation heatmap requires at least 2 numeric attributes.")
            st.stop()
        selected_num_cols = st.multiselect(
            "Select Numeric Columns:",
            options=col_types["numeric"],
            default=col_types["numeric"][:8],
        )
        if len(selected_num_cols) < 2:
            st.warning("Select at least 2 columns.")
            st.stop()
        method = st.selectbox("Correlation Metric:", options=["pearson", "spearman"])
        cmap = st.selectbox("Colormap:", options=["Blues", "coolwarm", "viridis", "crest", "magma"])
        annot = st.checkbox("Annotate Numerical Values", value=True)
        custom_title = st.text_input("Chart Title:", value=f"{method.capitalize()} Correlation Heatmap")

    st.markdown("---")
    st.markdown("**3. Figure Dimensions**")
    fig_w = st.slider("Figure Width (Inches):", min_value=6, max_value=14, value=9)
    fig_h = st.slider("Figure Height (Inches):", min_value=4, max_value=10, value=5)


# --- MAIN PREVIEW & ACTIONS ---
with preview_col:
    st.subheader("👁️ Live Chart Canvas")

    try:
        if selected_chart == "Vertical Bar Chart":
            fig = plot_bar_chart(
                df, cat_col=cat_col, val_col=val_col, agg_func=agg_func,
                title=custom_title, orientation="vertical", top_n=top_n,
                palette=palette, figsize=(fig_w, fig_h),
            )
        elif selected_chart == "Horizontal Bar Chart":
            fig = plot_bar_chart(
                df, cat_col=cat_col, val_col=val_col, agg_func=agg_func,
                title=custom_title, orientation="horizontal", top_n=top_n,
                palette=palette, figsize=(fig_w, fig_h),
            )
        elif selected_chart == "Line Trend Chart":
            fig = plot_line_chart(
                df, x_col=x_col, y_col=y_col, agg_func=agg_func,
                title=custom_title, line_color=line_color, figsize=(fig_w, fig_h),
            )
        elif selected_chart == "Composition Pie / Donut Chart":
            fig = plot_pie_chart(
                df, cat_col=cat_col, val_col=val_col,
                title=custom_title, top_n=top_n, figsize=(fig_w, fig_h),
            )
        elif selected_chart == "Histogram & Density (KDE)":
            fig = plot_histogram(
                df, col=num_col, bins=bins, kde=kde,
                show_mean_median=show_stats, title=custom_title,
                color=hist_color, figsize=(fig_w, fig_h),
            )
        elif selected_chart == "Bivariate Scatter Plot":
            fig = plot_scatter(
                df, x_col=x_col, y_col=y_col, hue_col=hue_col,
                title=custom_title, alpha=alpha, figsize=(fig_w, fig_h),
            )
        elif selected_chart == "Box & Whisker Plot":
            fig = plot_boxplot(
                df, num_col=num_col, cat_col=cat_col,
                top_n=top_n, title=custom_title, figsize=(fig_w, fig_h),
            )
        elif selected_chart == "Correlation Heatmap":
            sub_corr = df[selected_num_cols].corr(method=method)
            fig = plot_correlation_heatmap(
                sub_corr, title=custom_title, cmap=cmap, annot=annot, figsize=(fig_w, fig_h)
            )

        if fig is not None:
            st.pyplot(fig)

            st.divider()
            st.markdown("##### 📥 Export & Preservation Controls")
            act_c1, act_c2, act_c3 = st.columns(3)

            with act_c1:
                png_bytes = fig_to_bytes(fig, dpi=300)
                clean_filename = f"{selected_chart.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
                st.download_button(
                    label="📥 Download PNG (300 DPI)",
                    data=png_bytes,
                    file_name=clean_filename,
                    mime="image/png",
                    use_container_width=True,
                )

            with act_c2:
                if st.button("💾 Save to Visualizations Folder", use_container_width=True):
                    saved_path = save_figure_to_disk(
                        fig, PROJECT_ROOT / "Visualizations" / clean_filename, dpi=300
                    )
                    st.success(f"Saved to: `{saved_path}`")

            with act_c3:
                if st.button("⭐ Add to Session Gallery", use_container_width=True):
                    st.session_state["generated_charts"].append({
                        "title": custom_title,
                        "type": selected_chart,
                        "timestamp": datetime.now().strftime("%H:%M:%S"),
                        "png_bytes": fig_to_bytes(fig, dpi=150),
                    })
                    st.toast(f"Added '{custom_title}' to session gallery!")

    except Exception as e:
        st.error(f"Error rendering chart: {e}")
