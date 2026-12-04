# Academic Project Report

## 1. Project Title
**Smart Data Analytics and Visualization Dashboard Using Python**

- **Subject / Course:** Data Analytics and Visualization (DAV)
- **Course Code:** MCA Mini Project
- **Primary Programming Language:** Python 3.13.3
- **Web Application Framework:** Streamlit (Multipage Web Architecture)
- **Core Analytics Libraries:** Pandas, NumPy, Matplotlib, Seaborn, Openpyxl
- **Development & Demonstration Environments:** Visual Studio Code, Streamlit Web Server, Jupyter Notebook, Google Colab

---

## 2. Abstract
Modern business organizations generate massive quantities of granular operational and transactional data. Raw tabular exports (CSV, XLSX, XLS) cannot be directly acted upon without robust profiling, schema-agnostic cleaning, multidimensional aggregation, and interactive visualization. This academic mini-project implements a complete, interactive, web-based **Smart Data Analytics and Visualization Dashboard** alongside a reproducible scientific Jupyter/Colab analytical workflow.

The application architecture is dataset-agnostic: users can upload arbitrary tabular datasets (e-commerce sales, retail stores, healthcare operations, payroll, student academic scores) and the dashboard automatically classifies column data types (numeric, categorical, datetime), audits data quality, provides flexible interactive cleaning mechanisms (missing value imputation, deduplication, type casting, domain presets), computes parametric and non-parametric summary measures, and renders publication-grade visualizations across 7 distinct chart types with 300 DPI export capabilities. 

To benchmark the platform on a large-scale real-world workload, the official **UCI Machine Learning Repository Online Retail** dataset (`541,909` transaction records spanning December 1, 2010 to December 9, 2011) is embedded as the default analytical benchmark. The platform transparently audits data quality—identifying `5,268` exact duplicates, `9,251` cancellations, non-positive quantities and prices, while preserving £1.75M in valid guest transactions—resulting in **`524,878` clean positive sales records** totaling **£10,642,110.80** in revenue across **19,960 orders**, **38 countries**, and **4,338 identifiable customers**. The project bridges academic rigor, practical software engineering, and intuitive visual storytelling.

---

## 3. Introduction
Data analytics is the science of examining raw data to draw meaningful conclusions, identify inefficiencies, and drive data-informed decisions. While traditional Python data analytics workflows are confined to linear Jupyter notebooks, business decision-makers and non-technical stakeholders require interactive, responsive web applications that allow real-time parameter tweaking, data slicing, dynamic filtering, and one-click reporting.

This project elevates foundational Python data science into a professional, modular web application using **Streamlit**. The system is built upon a modular architecture separating data ingestion (`modules/data_loader.py`), data preprocessing (`modules/data_cleaning.py`), statistical computation (`modules/data_analysis.py`), visual rendering (`modules/visualizations.py`), and data/report exportation (`modules/export.py`), exposed via a clean 6-page multipage interface.

---

## 4. Problem Statement & Motivation
Academic and industry data analysis frequently encounters significant bottlenecks:
1. **Schema Rigidity:** Many dashboards are hardcoded to specific column headers, failing when a user uploads a new dataset with alternative column names.
2. **Data Hygiene Issues:** Real-world data exports suffer from missing cells, exact duplicates, invalid negative values, and non-standard data types that distort calculations if left uncleaned.
3. **Complex Setup for Non-Programmers:** Running scripts or modifying notebook code cells creates friction for faculty, evaluators, and business users.
4. **Poor Visualization Standards:** Uncalibrated charts with clipped labels, low resolution, or inaccessible color palettes fail to communicate insights effectively.

This project addresses these challenges by developing a **Smart Data Analytics Dashboard** that dynamically inspects any uploaded dataset, provides interactive point-and-click data cleaning, executes rigorous statistical analyses, and generates publication-grade 300 DPI visualizations.

---

## 5. Project Objectives
1. **Universal Dataset Ingestion:** Ingest CSV, XLSX, and XLS datasets with automatic character encoding detection and caching (`@st.cache_data`).
2. **Dynamic Column Profiling:** Automatically categorize columns into continuous numeric, discrete categorical, and temporal datetime types.
3. **Data Quality & Hygiene Audit:** Quantify missing values, duplicate records, and memory consumption before and after transformations.
4. **Interactive Data Cleaning Studio:** Implement user-directed missing value remediation (mean, median, mode, constant, drop), deduplication, type casting, outlier filtering, and one-click domain presets.
5. **Statistical Analytics Engine:** Calculate complete parametric and non-parametric descriptive statistics (Mean, Median, Std, Variance, Skewness, Kurtosis, Quartiles), multidimensional GroupBy aggregations, and Pearson/Spearman correlation matrices.
6. **Visualization Studio:** Provide 7 customizable chart types (Vertical Bar, Horizontal Bar, Line, Pie/Donut, Histogram/KDE, Scatter, Box Plot, Heatmap) with dynamic axis pickers and 300 DPI export.
7. **Executive Reporting & Data Export:** Generate downloadable Markdown/Text executive summaries, export cleaned CSV/Excel files, and maintain a visual analytics gallery.
8. **Academic Benchmark Demonstration:** Fully explore and validate findings against the UCI Online Retail dataset (`541,909` records).

---

## 6. Software Architecture & Design

### Modular Component Hierarchy
```text
D:\Ecommerce_Sales_Analysis\
│
├── app.py                      [Main Dashboard & Executive Health Cards]
├── pages/
│   ├── 1_Dataset_Explorer.py   [Dynamic Search, Pagination & Metadata Profiler]
│   ├── 2_Data_Cleaning.py      [Interactive Imputation, Deduplication & Presets]
│   ├── 3_Data_Analysis.py      [Descriptive Stats, GroupBy, Correlation & KPIs]
│   ├── 4_Visualization_Studio.py [7 Chart Types, Palettes & 300 DPI Rendering]
│   └── 5_Reports.py            [Executive Summary, Data Export Hub & Gallery]
│
├── modules/
│   ├── data_loader.py          [Cached Ingestion, Dynamic Typing, Profiler]
│   ├── data_cleaning.py        [Cleaning Strategies, Outlier Filters, Presets]
│   ├── data_analysis.py        [Statistical Modeling, GroupBy, Correlation]
│   ├── visualizations.py       [Matplotlib & Seaborn Light-Themed Chart Builders]
│   └── export.py               [CSV/XLSX Byte Streams & Markdown Report Builder]
│
├── Notebooks/
│   ├── Ecommerce_Sales_Analysis.ipynb [Full 10-Stage Academic Jupyter Notebook]
│   └── Colab_Exploration.ipynb        [Portable Cloud Notebook for Google Colab]
│
├── Dataset/ (Raw & Processed)
├── Visualizations/ (300 DPI PNGs)
├── Output/ (Data & Analysis Summaries)
└── Documentation/
```

### Session State Architecture
The application maintains data state across page transitions using `st.session_state`:
- `raw_df`: Immutable baseline DataFrame loaded from disk or upload.
- `working_df`: Active DataFrame reflecting user filters, transformations, and cleaning.
- `dataset_name`: Active dataset label.
- `cleaning_history`: Append-only audit log tracking every transformation and affected row count.
- `generated_charts`: In-memory gallery staging user-created figures for unified reporting.

---

## 7. Technologies & Tools Used

| Component | Technology | Version | Purpose |
| :--- | :--- | :--- | :--- |
| **Language** | Python | 3.13.3 | Core programming language |
| **Web Framework** | Streamlit | 1.67.0 | Multipage web application UI, session state, caching |
| **Data Processing** | Pandas | 3.1.1 | Vectorized DataFrame operations, GroupBy, data cleaning |
| **Numerical Engine** | NumPy | 2.5.4 | Statistical calculations (variance, skewness, kurtosis) |
| **Visual Analytics** | Matplotlib | 3.11.2 | Figure canvas management, 300 DPI export, tick formatters |
| **Statistical Plots**| Seaborn | 0.13.2 | High-level statistical charts, heatmaps, distribution plots |
| **Spreadsheet Engine**| OpenPyXL | 3.1.5 | Excel `.xlsx` multi-sheet reading and writing |
| **Notebook Systems** | Jupyter & Colab | 1.1.1 | Linear exploratory analysis and cloud reproducibility |

---

## 8. Dataset Profiling & Preprocessing (Benchmark: UCI Online Retail)

### Data Hygiene Breakdown
| Preprocessing Phase | Raw Count | Rows Dropped | Clean Remaining | Rationale & Academic Justification |
| :--- | :---: | :---: | :---: | :--- |
| **1. Raw File Loading** | 541,909 | 0 | 541,909 | Official UCI `Online_Retail.xlsx` loaded via openpyxl. |
| **2. Deduplication** | 541,909 | 5,268 | 536,641 | Exact identical rows represent duplicate logging and double-count orders. |
| **3. Cancellation Removal** | 536,641 | 9,251 | 527,390 | Invoices prefixed with `'C'` represent cancelled or returned transactions. |
| **4. Positive Quantity & Price** | 527,390 | 2,512 | 524,878 | Filters damaged-stock write-offs, zero-price entries, and bad-debt lines. |
| **5. Description Cleaning** | 524,878 | 0 | 524,878 | Strips whitespace; 0 null descriptions remain after price filtering. |
| **6. Missing Customer ID Handling**| 524,878 | 0 | 524,878 | **132,186** guest transactions retained representing **£1.75M** in valid revenue. |
| **Final Valid Sales** | — | — | **524,878** | **96.86% data retention rate** totaling **£10,642,110.80**. |

---

## 9. Exploratory Data Analysis & Findings

### Executive Business KPIs
- **Total Gross Revenue:** **£10,642,110.80**
- **Total Valid Orders:** **19,960**
- **Total Units Sold:** **5,572,420**
- **Unique Products (Catalog Depth):** **3,922** items
- **Average Order Value (AOV):** **£533.17**
- **Distinct Geographic Markets:** **38** countries

### Core Analytical Insights
1. **November Holiday Surge:** Monthly sales analysis reveals a massive seasonal peak in November 2011 (**£1,503,866.78**), accounting for **14.13%** of annual revenue, driven by wholesale restocking for Christmas.
2. **Catalog Backbone:** While `DOTCOM POSTAGE` represents the largest service charge line item (£206,248.77), physical gift items like `REGENCY CAKESTAND 3 TIER` (£174,156.54) and `PAPER CRAFT , LITTLE BIRDIE` (80,995 units sold, £168,469.60) lead retail sales.
3. **Geographic Concentration:** The domestic UK market dominates at **84.59%** (£9.00M), while international sales are spearheaded by the Netherlands (£285.4K), EIRE (£283.1K), and Germany (£228.7K).
4. **Pareto 80/20 Customer Concentration:** The top 20% of customer accounts contribute approximately **75%** of identified customer revenue, confirming that high-value wholesale accounts drive business stability.

---

## 10. Verification and Testing
- **Cross-Platform Execution:** Tested in VS Code on Windows 11 with Python 3.13.3 and in Google Colab (Linux cloud).
- **Format Verification:** Validated on CSV, XLSX, and XLS formats with varying schemas (retail, scores, payroll).
- **Performance Optimization:** Ingestion of 541,909 rows cached in memory using `@st.cache_data`, ensuring sub-second page transitions.
- **Export Verification:** High-DPI PNG charts, UTF-8 CSVs, and Excel spreadsheets successfully generated and downloaded without corruption.

---

## 11. Conclusion
The **Smart Data Analytics and Visualization Dashboard** demonstrates how modern Python technologies transform traditional static analysis into a scalable, interactive, and academically rigorous software product. It provides non-technical users and evaluators with immediate data insights, reliable automated cleaning, flexible statistical grouping, and professional visual reporting.

---

## 12. References
1. Chen, D. (2015). *Online Retail* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5BW33
2. Chen, D., Sain, S. L., & Guo, K. (2012). *Data mining for the online retail industry: A case study of RFM model-based customer segmentation using data mining*. Journal of Database Marketing & Customer Strategy Management, 19(3), 197–208.
3. McKinney, W. (2010). *Data Structures for Statistical Computing in Python*. Proceedings of the 9th Python in Science Conference.
4. Streamlit Inc. (2024). *Streamlit Multipage Apps Documentation*. https://docs.streamlit.io/
5. Hunter, J. D. (2007). *Matplotlib: A 2D Graphics Environment*. Computing in Science & Engineering, 9(3), 90–95.
6. Waskom, M. (2021). *Seaborn: statistical data visualization*. Journal of Open Source Software, 6(60), 3021.
