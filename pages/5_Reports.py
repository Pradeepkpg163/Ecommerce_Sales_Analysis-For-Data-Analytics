"""
pages/5_Reports.py
Executive Report Generator, Data Export Hub, and Visualization Gallery.
"""

from datetime import datetime
import sys
from pathlib import Path

PROJECT_ROOT = Path("D:/Ecommerce_Sales_Analysis")
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import pandas as pd

from modules.data_loader import (
    load_default_dataset,
    get_data_quality_summary,
    detect_ecommerce_dataset,
    init_session_state,
)
from modules.data_analysis import get_ecommerce_kpis
from modules.export import (
    dataframe_to_csv_bytes,
    dataframe_to_excel_bytes,
    generate_markdown_report,
    save_dataset_to_disk,
)

st.set_page_config(page_title="Reports & Export", page_icon="📑", layout="wide")
init_session_state()

if st.session_state["raw_df"] is None:
    st.session_state["raw_df"] = load_default_dataset()
    st.session_state["working_df"] = st.session_state["raw_df"].copy()

df = st.session_state["working_df"] if st.session_state["working_df"] is not None else st.session_state["raw_df"]
quality = get_data_quality_summary(df)
is_ecommerce, ecom_map = detect_ecommerce_dataset(df)

ecom_kpis = None
if is_ecommerce:
    try:
        ecom_kpis = get_ecommerce_kpis(df, ecom_map)
    except Exception:
        ecom_kpis = None

st.title("📑 Executive Reports & Data Export Hub")
st.markdown(
    f"**Active Dataset:** `{st.session_state['dataset_name']}` | "
    f"**Total Records:** `{len(df):,}` | "
    f"**Applied Transformations:** `{len(st.session_state['cleaning_history'])}`"
)
st.write("Generate academic project documentation, export transformed datasets, and view the visual analytics gallery.")
st.divider()

rep_tab1, rep_tab2, rep_tab3 = st.tabs([
    "📄 Executive Project Report",
    "💾 Data Export Hub",
    "🖼️ Visualizations Gallery",
])


# --- TAB 1: EXECUTIVE REPORT ---
with rep_tab1:
    st.subheader("Automated Executive Project Summary")
    
    report_md = generate_markdown_report(
        df=df,
        dataset_name=st.session_state["dataset_name"],
        quality_summary=quality,
        cleaning_history=st.session_state["cleaning_history"],
        ecommerce_kpis=ecom_kpis,
    )

    # Action buttons
    d_c1, d_c2, d_c3 = st.columns(3)
    with d_c1:
        st.download_button(
            label="📥 Download Report (Markdown .md)",
            data=report_md.encode("utf-8"),
            file_name=f"Project_Report_{datetime.now().strftime('%Y%m%d')}.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with d_c2:
        st.download_button(
            label="📥 Download Report (Plain Text .txt)",
            data=report_md.encode("utf-8"),
            file_name=f"Project_Report_{datetime.now().strftime('%Y%m%d')}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with d_c3:
        if st.button("💾 Save Report to Documentation Folder", use_container_width=True):
            doc_path = PROJECT_ROOT / "Documentation" / "Generated_Executive_Report.md"
            doc_path.write_text(report_md, encoding="utf-8")
            st.success(f"Report saved to `{doc_path}`")

    st.markdown("---")
    st.markdown(report_md)


# --- TAB 2: DATA EXPORT HUB ---
with rep_tab2:
    st.subheader("Dataset Export Formats")
    st.write("Download the current active dataset state (raw, filtered, or preprocessed) in industry-standard formats.")

    exp_col1, exp_col2 = st.columns(2)

    with exp_col1:
        st.markdown("#### 1. Comma-Separated Values (CSV)")
        st.caption("Universally compatible with Excel, R, Python, and SQL databases. Encoded in UTF-8 with BOM.")
        csv_data = dataframe_to_csv_bytes(df)
        st.download_button(
            label=f"📥 Download Dataset as CSV ({len(df):,} rows)",
            data=csv_data,
            file_name=f"Dataset_Export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True,
        )

    with exp_col2:
        st.markdown("#### 2. Microsoft Excel Workbook (.xlsx)")
        st.caption("Formatted workbook ready for business presentations and spreadsheets.")
        if len(df) > 1000000:
            st.warning("Dataset exceeds 1,000,000 rows. Excel export will safely truncate to first 1,000,000 rows.")
        excel_data = dataframe_to_excel_bytes(df)
        st.download_button(
            label=f"📥 Download Dataset as Excel (.xlsx)",
            data=excel_data,
            file_name=f"Dataset_Export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True,
        )

    st.divider()
    st.markdown("#### Direct Disk Persistence (Local Output)")
    if st.button("💾 Save Active Dataset into D:/Ecommerce_Sales_Analysis/Output/"):
        saved = save_dataset_to_disk(df, f"Active_Dataset_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv")
        st.success(f"Successfully written to: `{saved}`")


# --- TAB 3: VISUALIZATIONS GALLERY ---
with rep_tab3:
    st.subheader("Visual Analytics Gallery")
    st.write("Browse project charts generated during this session and pre-rendered analysis figures.")

    # 1. Session Generated Charts
    if st.session_state["generated_charts"]:
        st.markdown("#### 🌟 Session Generated Charts")
        cols = st.columns(2)
        for idx, chart_item in enumerate(st.session_state["generated_charts"]):
            with cols[idx % 2]:
                st.image(chart_item["png_bytes"], caption=f"{chart_item['title']} ({chart_item['timestamp']})", use_container_width=True)
                st.download_button(
                    label=f"📥 Download '{chart_item['title']}'",
                    data=chart_item["png_bytes"],
                    file_name=f"chart_{idx+1}.png",
                    mime="image/png",
                    key=f"dl_chart_{idx}",
                )
        st.divider()

    # 2. Existing Visualizations from Disk
    viz_dir = PROJECT_ROOT / "Visualizations"
    if viz_dir.exists():
        existing_pngs = sorted(list(viz_dir.glob("*.png")))
        if existing_pngs:
            st.markdown("#### 📁 Pre-Rendered Project Visualizations (from `Visualizations/`)")
            v_cols = st.columns(2)
            for idx, p in enumerate(existing_pngs):
                with v_cols[idx % 2]:
                    st.image(str(p), caption=p.stem.replace("_", " ").title(), use_container_width=True)
                    with open(p, "rb") as f:
                        btn_bytes = f.read()
                    st.download_button(
                        label=f"📥 Download {p.name}",
                        data=btn_bytes,
                        file_name=p.name,
                        mime="image/png",
                        key=f"dl_disk_chart_{idx}",
                    )
        else:
            st.info("No saved images found in `Visualizations/` directory.")
    else:
        st.info("Visualizations directory does not exist yet.")
