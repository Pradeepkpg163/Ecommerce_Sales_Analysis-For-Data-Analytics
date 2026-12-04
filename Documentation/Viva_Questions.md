# Viva Examination Questions and Model Answers
## Smart Data Analytics and Visualization Dashboard Using Python
### Master of Computer Applications (MCA) Mini Project | Data Analytics and Visualization (DAV)

This document contains **35 comprehensive viva questions and precise model answers** categorized by domain: Project Concept, Data Engineering, Statistical Methods, Python Libraries, Streamlit Web Architecture, and Analytical Findings.

---

### CATEGORY 1: PROJECT CONCEPT & FOUNDATION

#### 1. What is Data Analytics, and what specific type of analytics did you implement in this project?
**Answer:** Data analytics is the systematic computational process of inspecting, cleaning, transforming, and modeling raw data to discover actionable insights and support evidence-based decisions. In this project, I implemented **Descriptive and Exploratory Data Analytics (EDA)**. Rather than introducing uncalibrated machine learning models, the application focuses on calculating true parametric and non-parametric statistics, multidimensional GroupBy aggregations, and visual pattern recognition across time, product, geography, and customer cohorts.

#### 2. What is the primary objective of your "Smart Data Analytics Dashboard"?
**Answer:** The objective is two-fold:
1. To develop a **schema-agnostic, interactive web application** using Streamlit where users can upload any structured dataset (CSV, XLSX, XLS) and perform automated data profiling, interactive data cleaning, multi-variable statistical aggregation, 300 DPI chart generation, and executive report export without writing code.
2. To validate and demonstrate the platform's robustness on a large-scale real-world benchmark using the **UCI Online Retail dataset** (`541,909` records).

#### 3. Why did you use the UCI Online Retail dataset instead of a clean toy dataset?
**Answer:** Toy datasets lack real-world messiness. The official UCI Online Retail dataset (ID 352) contains **541,909 genuine transactions** from a UK-based e-commerce store with authentic challenges: exact row duplicates, cancelled invoices, negative stock adjustments, zero and negative unit prices, and missing customer IDs. Handling these genuine anomalies allows me to demonstrate real-world data engineering and justified data cleaning.

---

### CATEGORY 2: DATA PREPROCESSING & CLEANING

#### 4. How many rows and columns were in the raw dataset vs. the cleaned dataset?
**Answer:** The raw dataset (`Online_Retail.xlsx`) contained **541,909 rows and 8 columns**. After rule-based preprocessing—removing 5,268 exact duplicates, 9,251 cancellations, and non-positive prices and quantities—the cleaned valid positive sales dataset (`Cleaned_Online_Retail.csv`) contains **524,878 rows and 8 columns** (a 96.86% retention rate) generating **£10,642,110.80** across **19,960 valid orders**.

#### 5. How did you identify cancelled orders in this dataset?
**Answer:** According to UCI metadata, cancellation invoices begin with the prefix `'C'` (e.g., `C536379`). Using string matching in Pandas (`df['InvoiceNo'].astype(str).str.startswith('C')`), we identified **9,288 raw cancellation lines** (**9,251** after deduplication across **3,836** unique cancelled invoices) and removed them from positive sales analysis.

#### 6. Did all negative quantities belong to cancelled invoices?
**Answer:** No. Out of **10,587** negative-quantity records (post-deduplication), **9,251** were cancellations prefixed with `'C'`. The remaining **1,336** rows had regular numeric invoice codes but negative quantities. Further inspection revealed that **100% of these 1,336 rows had a UnitPrice of £0.00**—they represented internal inventory write-offs such as `'damaged'`, `'lost'`, or `'thrown away'`.

#### 7. Were there any negative unit prices in the raw dataset?
**Answer:** Yes. There were exactly **2 rows** (`A563186` and `A563187`) with a unit price of **-£11,062.06** labeled `'Adjust bad debt'`. These accounting adjustment entries were excluded from sales figures.

#### 8. Why didn't you execute a global `df.dropna()` to remove missing values?
**Answer:** Running `dropna()` globally would have deleted **132,186 valid transactions** that lacked a `CustomerID`. These rows were not corrupt; they represent legitimate guest checkouts without user registration, accounting for **£1,754,901.91 (16.49% of total revenue)**! Deleting them would severely distort total sales, product performance, and geographic rankings. Therefore, we retained them for overall revenue analysis and filtered them out *only* for customer-specific rankings.

#### 9. What happened to the 1,454 rows with missing `Description`?
**Answer:** Inspecting those rows proved that **100% of them had `UnitPrice == 0`**. Filtering for `UnitPrice > 0` naturally eliminated every missing description row without dropping any valid revenue.

#### 10. What data cleaning strategies does your interactive "Data Cleaning Studio" provide?
**Answer:**
1. **Missing Value Imputation:** Drop rows, Fill with Mean (numeric), Fill with Median (numeric), Fill with Mode (categorical), Fill with Custom Constant, Forward Fill, and Backward Fill.
2. **Deduplication:** Identification and deletion of duplicate rows based on all or selected columns, keeping first or last occurrence.
3. **Data Type Casting:** Casting to Float, Int64 (nullable), Datetime, String, Category, or Boolean.
4. **Outlier / Range Filtering:** Trimming numeric attributes between user-defined min and max thresholds.
5. **Domain Cleaning Presets:** One-click execution of the full e-commerce cleaning pipeline.

---

### CATEGORY 3: FEATURE ENGINEERING & MATHEMATICAL MODELING

#### 11. What is Data Transformation, and what analytical features did you engineer?
**Answer:** Data transformation derives analytical variables from existing raw columns. We engineered:
- **`Revenue` / `TotalSales`:** `Quantity * UnitPrice` in British Pounds (£).
- **Temporal Features:** `Year`, `Month`, `Month_Name`, `Year_Month` (`YYYY-MM`), and `Day_of_Week` derived from `InvoiceDate`.

#### 12. Why did you create `Year_Month` instead of grouping simply by `Month` (1–12)?
**Answer:** The dataset spans 13 months, from **December 1, 2010** to **December 9, 2011**. Grouping simply by calendar month number `12` would erroneously combine December 2010 with December 2011. Using `Year_Month` (`2010-12` and `2011-12`) preserves strict chronological order.

#### 13. How did you verify that your line-item revenue calculation was mathematically accurate?
**Answer:** We computed the mathematical difference between `df['Revenue'].sum()` and `(df['Quantity'] * df['UnitPrice']).sum()`. The discrepancy was exactly **£0.000000**, confirming floating-point precision consistency across all 524,878 rows.

#### 14. What is the difference between Mean and Median, and why is this critical in transaction analysis?
**Answer:** The **Mean** is the arithmetic average, which is highly sensitive to extreme outliers. The **Median** is the 50th percentile (the middle value), which is robust against outliers. In our dataset, the median transaction line is **£9.92**, while the mean is **£20.28** due to large wholesale purchases (up to £168,469.60). This indicates a strong **right-skewed distribution**.

#### 15. What is the Pareto Principle (80/20 Rule), and how did you calculate it?
**Answer:** The Pareto Principle states that roughly 80% of consequences come from 20% of causes. In e-commerce, it means ~80% of revenue is driven by ~20% of customer accounts. In Page 3, we rank customers by total spend descending, calculate cumulative revenue share, and find that the top **20% of customer accounts account for 75% of identified customer revenue**, confirming high wholesale concentration.

---

### CATEGORY 4: STREAMLIT & WEB ARCHITECTURE

#### 16. What is Streamlit, and why did you choose it over Flask or Django?
**Answer:** Streamlit is an open-source Python framework designed specifically for data science and analytics web applications. Unlike Flask or Django, which require writing separate HTML, CSS, JavaScript, routing files, and REST endpoints, Streamlit creates reactive web apps directly from pure Python code with integrated data caching, session state management, and native chart rendering.

#### 17. How does Streamlit's Multipage App architecture function?
**Answer:** Streamlit natively scans the `pages/` directory alongside `app.py`. Each file in `pages/` (such as `1_Dataset_Explorer.py`, `2_Data_Cleaning.py`, etc.) automatically becomes an item in the sidebar navigation menu, sorted by its filename prefix.

#### 18. What is `st.session_state` and why is it essential across pages?
**Answer:** In Streamlit, each page switch or widget interaction normally reruns the Python script from top to bottom. `st.session_state` provides a persistent dictionary across reruns and page navigations, preserving the loaded DataFrame (`raw_df`), active working data (`working_df`), cleaning audit history (`cleaning_history`), and generated figures (`generated_charts`).

#### 19. How does `@st.cache_data` optimize performance in your application?
**Answer:** Loading `Online_Retail.xlsx` (23.7 MB, 541k rows) takes ~12–15 seconds via OpenPyXL. By wrapping `load_default_dataset()` with `@st.cache_data`, Streamlit executes the parsing step once and serializes the resulting DataFrame in memory. Subsequent page switches and re-renders load instantaneously from cache in milliseconds.

#### 20. How does the dashboard achieve dynamic schema detection for arbitrary datasets?
**Answer:** In `modules/data_loader.py`, the `get_column_types(df)` function inspects column data types dynamically using Pandas:
- Continuous numeric: `df.select_dtypes(include=[np.number])`
- Temporal: `df.select_dtypes(include=['datetime64', 'datetimetz'])`
- Qualitative/Categorical: remaining string, object, and boolean columns.
This allows all charts, descriptive statistics, and GroupBy selectors to populate dynamically based on whatever file the user uploads.

#### 21. How did you structure your project into modular Python packages?
**Answer:** The project follows separation of concerns:
- `modules/data_loader.py`: Ingestion, caching, dynamic type detection, quality profiling.
- `modules/data_cleaning.py`: Imputation, deduplication, type casting, outlier filtering, presets.
- `modules/data_analysis.py`: Descriptive statistics, GroupBy aggregator, correlation matrices, retail KPIs.
- `modules/visualizations.py`: 7 publication-grade chart builders with light-theme styling.
- `modules/export.py`: In-memory CSV/Excel byte streams and automated Markdown report generator.

---

### CATEGORY 5: VISUAL ANALYTICS & LIBRARIES

#### 22. What is the difference between Pandas, NumPy, Matplotlib, and Seaborn?
**Answer:**
- **Pandas:** Tabular data structures (`DataFrame`, `Series`), data ingestion, filtering, and GroupBy aggregations.
- **NumPy:** Vectorized array math, statistical computations (`mean`, `median`, `std`, `var`).
- **Matplotlib:** Core plotting engine, figure canvases, tick formatters, axis limits, 300 DPI image generation.
- **Seaborn:** High-level statistical visualization library built on top of Matplotlib, providing elegant defaults for distributions, heatmaps, and categorical charts.

#### 23. What role does `openpyxl` play?
**Answer:** Pandas does not natively parse Microsoft Excel `.xlsx` binary XML structures. It delegates `.xlsx` reading and writing to `openpyxl`, enabling seamless ingestion of `Online_Retail.xlsx` and exportation of multi-sheet workbooks.

#### 24. How do you export charts at 300 DPI, and why is this important for academic projects?
**Answer:** In `modules/visualizations.py`, `fig.savefig(buf, format='png', dpi=300, bbox_inches='tight')` converts the figure into a high-resolution 300 DPI (Dots Per Inch) byte stream. 300 DPI is the academic and print-publishing standard for razor-sharp text, labels, and graphics without pixelation.

#### 25. What is the difference between Pearson and Spearman correlation?
**Answer:**
- **Pearson correlation ($r$):** Measures the strength of a **linear relationship** between two continuous variables. It assumes normal distribution and is sensitive to outliers.
- **Spearman rank correlation ($\rho$):** Measures the strength of a **monotonic relationship** based on ranked values. It is non-parametric and robust against non-normal distributions and outliers. Our app supports both.

#### 26. Why did you use horizontal bar charts for Top Products and Countries?
**Answer:** Product descriptions (e.g., `'REGENCY CAKESTAND 3 TIER'`) and country names are long text strings. Displaying them on a vertical bar chart causes x-axis labels to overlap or require severe rotation. Horizontal bar charts display long text labels legibly on the y-axis while preserving readable value annotations.

---

### CATEGORY 6: BUSINESS FINDINGS & BENCHMARK INSIGHTS

#### 27. What were the top revenue-generating items in the dataset?
**Answer:**
1. **Catalog Fee Leader:** **`DOTCOM POSTAGE`** at **£206,248.77** (online delivery/shipping charge).
2. **Physical Retail Product Leader:** **`REGENCY CAKESTAND 3 TIER`** at **£174,156.54** (`13,851` units across `1,988` orders).
3. **Volume Leader:** **`PAPER CRAFT , LITTLE BIRDIE`** with **80,995 units** sold (**£168,469.60**).

#### 28. What was the geographic breakdown of sales?
**Answer:** The **United Kingdom** generated **£9,001,744.09 (84.59%)** across `18,019` orders. The top international markets were the **Netherlands (£285,446.34)**, **EIRE / Ireland (£283,140.52)**, **Germany (£228,678.40)**, and **France (£209,625.37)**.

#### 29. What seasonality did the monthly sales trend reveal?
**Answer:** Monthly sales grew steadily through Q1–Q3 2011 and surged dramatically in Q4, reaching a massive peak in **November 2011 at £1,503,866.78** (14.13% of annual sales) as wholesale customers stocked inventory for the Christmas retail season.

#### 30. Why did December 2011 show a sharp drop in sales?
**Answer:** December 2011 was not a slump; the dataset collection concluded on **December 9, 2011**. It recorded **£637,790.33 in just 9 days**, which prorates to over £2.1M for a full month.

#### 31. What weekday ordering patterns were discovered?
**Answer:** **Thursday** was the highest revenue weekday (**£2,199,292.57**), followed by **Tuesday** (**£2,175,700.51**). **Sunday** had the lowest volume (**£806,790.78**), and **Saturday recorded zero orders**. This confirms that the online business caters primarily to commercial B2B retailers operating on standard business days.

#### 32. Who was the top customer, and what was their revenue share?
**Answer:** The top buyer was **Customer ID 14646** (a wholesale buyer in the Netherlands) with **£280,206.02** in purchases across 73 orders (`196,915` units). The top 10 identifiable customer accounts alone generated **£1.54 million** (17.30% of identified customer sales).

---

### CATEGORY 7: CODE QUALITY & EXECUTION

#### 33. How do you launch the Streamlit dashboard on your machine?
**Answer:**
```powershell
cd D:\Ecommerce_Sales_Analysis
.\.venv\Scripts\Activate.ps1
python -m streamlit run app.py
```
This starts the local web server and opens the dashboard in the browser at `http://localhost:8501`.

#### 34. How did you ensure the project runs seamlessly in Google Colab?
**Answer:** I created `Notebooks/Colab_Exploration.ipynb` with zero Windows `D:\` path dependencies. It features automated cloud dataset download directly from the UCI repository, optional file upload via `google.colab.files.upload()`, and automatic chart rendering inline.

#### 35. What are the key takeaways from your MCA mini-project?
**Answer:**
1. Real-world data analysis requires disciplined, justified data cleaning before any chart or summary metric can be trusted.
2. Building modular software components (`data_loader`, `data_cleaning`, `visualizations`) creates reusable code that works across arbitrary datasets.
3. Streamlit effectively bridges technical data engineering with executive business intelligence by delivering a responsive, interactive, accessible web dashboard.
