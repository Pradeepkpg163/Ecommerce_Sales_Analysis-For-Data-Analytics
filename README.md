# Smart Data Analytics and Visualization Dashboard Using Python

**Project Title:** Smart Data Analytics and Visualization Dashboard Using Python  
**Course:** Data Analytics and Visualization (DAV) | Master of Computer Applications (MCA)  
**Deliverable:** Single-File Unified Streamlit Application (`app.py`)  

---

## 📌 Project Overview

The **Smart Data Analytics and Visualization Dashboard** is an interactive, web-based analytics platform developed for exploratory data analysis, transparent data cleaning, statistical modeling, domain sales intelligence, and publication-ready visual insights.

Designed to be **simple, robust, and universal**, the application works with any tabular dataset (CSV, XLSX, XLS) without hardcoded column requirements. It includes pre-loaded support for the benchmark **UCI Online Retail** dataset (`541,909` raw records or `524,878` cleaned records) and seamlessly supports custom datasets with automated column and type detection.

---

## 🛠️ Technologies Used

- **Python 3.13**: Core programming language.
- **Streamlit**: Web application framework for responsive UI and reactive widgets.
- **Pandas**: High-performance data manipulation, slicing, filtering, and multidimensional aggregation.
- **NumPy**: Vectorized numerical calculations and statistical quantiles.
- **Matplotlib**: Core plotting engine for customized data visualizations.
- **Seaborn**: Statistical visualizations with clean themes and color palettes.
- **Openpyxl**: High-fidelity reading and parsing of Excel spreadsheets (`.xlsx`).

---

## 🌟 Key Application Features

The application is structured into eight core modules accessible via an intuitive sidebar:

### 1. 📊 Executive Dashboard
- **Health Metrics:** Instant summary cards for Total Records, Total Columns, Missing Values Count & Percentage, Duplicate Rows Count & Percentage, Numeric Features, and Categorical Features.
- **Dynamic Retail Detection:** Automatically detects retail sales columns (`Quantity` and `UnitPrice`) when present to calculate Total Revenue, Units Sold, and Average Line Item Value without crashing on other datasets.
- **Data Preview:** First 5 records preview and comprehensive attribute classification table (Identifier / Numeric / Categorical).

### 2. 🔍 Dataset Explorer
- **Universal Ingestion:** Upload any CSV or Excel file, or explore the benchmark Online Retail dataset (Cleaned or Raw with duplicates).
- **Custom Pagination:** Switch between First N (Head), Last N (Tail), or Random Sampling with row count selector (5, 10, 20, 50, 100, or custom number).
- **Column Visibility Filter:** Multiselect tool to dynamically show/hide specific columns.
- **Keyword Search:** Instant full-text row filtering across all attributes with live matching record counter.
- **Dynamic Sorting:** Sort records by any selected column in Ascending or Descending order.
- **Statistical Profiling:** Automated `describe()` summary table.

### 3. 🧹 Data Cleaning Studio (with Actual Record Inspection)
- **Inspect Actual Missing Records:** View all rows with missing values or filter by specific column (e.g. `CustomerID` or `Description`) with original row indices displayed.
- **Download Missing Records:** Download all rows containing missing values as CSV.
- **Identifier Protection:** Automatically excludes identifier columns (like `CustomerID`) from mean/median numerical imputation.
- **Imputation Strategies:** Mean and Median for numerical columns, Mode for categorical columns.
- **Inspect Actual Duplicate Records:** Complete row matching by default (distinguishes multi-item invoices from real duplicates) with original indices.
- **Download Duplicate Records:** Download all duplicate rows as CSV.
- **Duplicate Removal:** One-click deduplication with before-and-after row count feedback.
- **Row Dropping:** Remove rows missing in all or selected columns.
- **Audit Trail & Reset:** Step-by-step cleaning history log and a one-click Reset button to restore raw data anytime.

### 4. 📈 Statistical Analysis Engine (13 Exact Measures)
- **13 Numerical Distribution Measures:**
  1. Count, 2. Sum, 3. Mean, 4. Median, 5. Mode, 6. Minimum, 7. Maximum, 8. Range, 9. Standard Deviation, 10. Variance, 11. 25% (Q1), 12. 50% (Q2), 13. 75% (Q3).
- **Single-Column Deep Dive:** Inspect individual feature distributions with Mean and Median vertical lines, Skewness indicators, and histogram/KDE plots.
- **Categorical Profiling:** Unique value counts, most frequent value (Mode), and complete value counts table with percentage share.

### 5. 🧩 Grouping & Aggregation Workspace
- **Dynamic GroupBy:** Select any grouping dimension, multiselect one or more numerical metrics, and apply any aggregation function (Sum, Mean/Average, Median, Count, Minimum, Maximum, Standard Deviation, Variance).
- **Quick E-Commerce Presets:** Instant templates for Country revenue, Product quantities, Average prices, and transaction counts.
- **Sorting & Filtering:** Sort by aggregated metrics (Ascending/Descending) with Top N slider.
- **Instant Export:** Download any aggregation result table directly as CSV.

### 6. 🛒 E-Commerce Sales Analysis Workspace
- **Revenue Calculation:** `Revenue = Quantity × UnitPrice`.
- **Cancellation & Returns Handling:** Dedicated toggle to filter out cancellations (`InvoiceNo` starting with 'C') and returns (`Quantity <= 0`) for accurate sales figures.
- **5 Core Business KPIs:** Total Sales Revenue, Total Units Sold, Unique Invoices (distinct orders, not line items), Unique Customers, and Average Order Value (AOV).
- **Product Performance:** Top 10 products by units sold and top 10 products by revenue (tables + bar charts).
- **Geographic & Monthly Trends:** Country-wise revenue (with option to exclude UK) and chronological monthly revenue progression (table + line chart).

### 7. 🎨 Data Visualization Studio
Dynamic generation of **7 publication-grade chart types**:
1. **Bar Chart:** Vertical or horizontal orientation with numeric aggregations or value counts.
2. **Line Chart:** Chronological trend analysis across sequence/dates with shaded fill.
3. **Pie Chart:** Percentage composition breakdown with top categories + 'Other' slice.
4. **Histogram:** Frequency distribution with Kernel Density Estimation (KDE) and Mean marker.
5. **Scatter Plot:** Bivariate relationships with optional categorical color hue.
6. **Box Plot:** Quartiles, medians, and outlier detection with optional categorical grouping.
7. **Correlation Heatmap:** Annotated heatmaps of pairwise numeric correlations.
- **High-Resolution Export:** Download any generated chart as a publication-ready **300 DPI PNG** image.

### 8. 📥 Download Results Hub
- Download Cleaned Working Dataset as CSV (`UTF-8 with BOM`).
- Download GroupBy & Analysis Results as CSV.
- Download Active Visualizations as 300 DPI PNG images.
- Review complete cleaning audit log.

---

## 📁 Dataset Information

1. **Benchmark Dataset (`Dataset/Raw/Online_Retail.xlsx` & `Dataset/Processed/Cleaned_Online_Retail.csv`):**
   - Source: UCI Machine Learning Repository (Online Retail).
   - Size: 541,909 raw transactional records (524,878 cleaned).
   - Attributes: `InvoiceNo`, `StockCode`, `Description`, `Quantity`, `InvoiceDate`, `UnitPrice`, `CustomerID`, `Country`.
2. **Sample Test Dataset (`Dataset/Sample_Employees.csv`):**
   - Demonstrates schema independence on non-retail data.
   - Attributes: `EmployeeID`, `Name`, `Department`, `City`, `Experience_Years`, `Salary`, `Performance_Score`.

---

## 🚀 How to Run the Project (Windows & VS Code)

### Option 1: Terminal Execution (PowerShell)
```powershell
cd D:\Ecommerce_Sales_Analysis
.\.venv\Scripts\Activate.ps1
python -m streamlit run app.py
```

### Option 2: Run in VS Code Directly
1. Open the folder `D:\Ecommerce_Sales_Analysis` in VS Code.
2. Select the Python interpreter: `.venv\Scripts\python.exe`.
3. Open `app.py` and click the green **▶ Run Python File** button in the top-right corner.  
*(The application includes a built-in launcher that automatically starts the Streamlit server if executed with standard Python!)*

The application opens automatically in your default browser at:  
👉 **`http://localhost:8501`**
