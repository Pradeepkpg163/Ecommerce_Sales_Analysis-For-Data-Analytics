# Faculty Explanation Guide & Viva Presentation Walkthrough

**Project Title:** Smart Data Analytics and Visualization Dashboard Using Python  
**Course:** Data Analytics and Visualization (DAV) | Master of Computer Applications (MCA)  
**Deliverable:** Interactive Streamlit Web Application (`app.py`)  

---

## 1. Quick Project Elevator Pitch (30-Second Introduction)

> *"Good morning Sir/Ma'am. My project is the **Smart Data Analytics and Visualization Dashboard Using Python**.*  
> *It is an interactive, web-based analytics system designed to automate the core phases of data science: **Dataset Ingestion, Exploration, Transparent Cleaning, 13-Measure Statistical Profiling, Dynamic Multi-Metric GroupBy, Domain Sales Analytics, and 7 Publication-Grade Visualizations**.*  
> *The application is completely **schema-agnostic**: it works with any CSV or Excel dataset, while including dedicated business intelligence for the benchmark **UCI Online Retail dataset** (over 5.4 lakh transactions). Unlike black-box cleaning tools, our platform lets users inspect actual missing cells and duplicate records with their original row indices, download dirty records as CSV, choose domain-appropriate imputation, and export 300 DPI high-resolution figures."*

---

## 2. Technical Stack & Architecture

| Component | Technology | Technical Purpose in Project |
| :--- | :--- | :--- |
| **Language** | Python 3.13 | Core backend language for vectorized operations and application logic. |
| **Web Framework** | Streamlit | Reactive frontend engine binding UI widgets directly to Python dataframes without HTML/JS boilerplate. |
| **Data Engine** | Pandas | Data wrangling, boolean masking, missing value imputation, row filtering, and multidimensional GroupBy. |
| **Numerical Engine** | NumPy | Array computation, statistical quantiles, and variance measures. |
| **Visualizations** | Matplotlib & Seaborn | Headless generation of 7 distinct chart types with 300 DPI PNG export. |
| **Excel Parser** | Openpyxl | Parsing multi-sheet `.xlsx` workbooks. |

---

## 3. Step-by-Step Viva Demonstration Walkthrough

When presenting to faculty, follow this structured 2-minute walkthrough:

### Step 1: Launch the Application
Run in terminal (or click the Run button in VS Code):
```powershell
cd D:\Ecommerce_Sales_Analysis
.\.venv\Scripts\Activate.ps1
python -m streamlit run app.py
```
*Point out:* The app launches immediately into your default browser at `http://localhost:8501`.

### Step 2: Show the Dashboard (`📊 Dashboard`)
* **Explain:** Show the 6 executive health cards: Total Records (`541,909` in Raw or `524,878` in Cleaned), Total Attributes (`8`), Missing Values %, Duplicate Rows %, Numeric Features, and Categorical Features.
* **Highlight:** Point out the **Auto-Detected Retail Revenue Box** (`£10.64 Million`). Explain:
  > *"When the system detects both `Quantity` and `UnitPrice` columns, it automatically calculates business KPIs like Total Revenue and Units Sold. On a non-retail dataset, it hides this section gracefully without crashing."*

### Step 3: Demonstrate Data Exploration (`🔍 Dataset Explorer`)
* **Explain:** Show pagination controls (5, 10, 20, 50, 100, custom rows), Head vs Tail slicing, and column filtering.
* **Demonstrate:** Use the search box to type a product keyword like `"HEART"` or sort records by `UnitPrice` in descending order. Point out the live filtered record counter: *"Showing X of Y filtered records (Total: Z)"*.

### Step 4: Demonstrate Transparent Data Cleaning (`🧹 Data Cleaning`)
* **Crucial Viva Feature — Show Actual Records:**
  1. Go to **Inspect & Handle Missing Values**. Show the column-by-column missing summary table (`CustomerID`: 135,080 missing, `Description`: 1,454 missing).
  2. Toggle to **"Rows missing in a specific column"** and pick `Description`. Show the actual records with their **Original Row Index**! Click **Download Missing Records as CSV**.
  3. Show the **Numerical Imputation** options. Point out that `CustomerID` is automatically recognized as an Identifier and safely excluded from mean/median imputation.
  4. Go to **Inspect & Remove Duplicates**. Explain the Online Retail duplicate rule: *"A single invoice has multiple items, so repeated InvoiceNo values alone are not duplicates. We perform complete row matching across all columns."* Show the 5,268 actual duplicate rows with original indices, then click **Remove Duplicate Rows** and observe the before-and-after count (`541,909 -> 536,641`).
  5. Show the **Cleaning Audit Log** recording each step, and demonstrate the **Reset Dataset** button to prove data safety.

### Step 5: Demonstrate 13-Measure Statistical Analysis (`📈 Statistical Analysis`)
* **Explain:** Show the complete 13-measure statistical table for all numeric features:
  1. Count, 2. Sum, 3. Mean, 4. Median, 5. Mode, 6. Minimum, 7. Maximum, 8. Range, 9. Standard Deviation, 10. Variance, 11. 25% (Q1), 12. 50% (Q2), 13. 75% (Q3).
* **Demonstrate:** Select `UnitPrice` for the single-column deep dive to display its distribution shape, mean vs median vertical lines, and skewness indicators.

### Step 6: Dynamic GroupBy & Aggregations (`🧩 Grouping & Aggregation`)
* **Explain:** Demonstrate selecting a grouping dimension (`Country`), multiselecting analysis metrics (`Quantity` and `UnitPrice`), choosing an aggregation function (`Sum` or `Mean`), and viewing the sorted table with its live chart. Click **Download Aggregation Table (CSV)**.

### Step 7: Dedicated E-Commerce Sales Analysis (`🛒 E-Commerce Sales Analysis`)
* **Explain:**
  - Revenue formula: `Revenue = Quantity * UnitPrice`.
  - Cancellation & Returns Handling: Explain why cancelled orders (starting with 'C' in `InvoiceNo`) and negative quantities must be filtered out for gross sales analysis, and show the toggle.
  - Show the 5 core KPIs: Total Sales Revenue (£10.64M), Total Units (5.66M), Unique Orders/Invoices (20,728), Unique Customers (4,339), and AOV (£513.54).
  - Show Top 10 Products by Quantity, Top 10 Products by Revenue, Country-wise Revenue (with UK exclusion toggle), and Monthly Sales Progression (13 months).

### Step 8: Visualization Studio (`🎨 Data Visualization`)
* **Demonstrate:** Show that selecting each of the 7 chart types displays its exact intended visualization:
  - **Bar Chart:** Top N categories with vertical/horizontal toggle.
  - **Line Chart:** Chronological trend analysis.
  - **Pie Chart:** Percentage composition with top slices + 'Other'.
  - **Histogram:** Distribution frequency with KDE and mean line.
  - **Scatter Plot:** Bivariate relationship with optional categorical hue.
  - **Box Plot:** Outlier detection and quartile spread.
  - **Correlation Heatmap:** Annotated Pearson correlation matrix.
* Click **Download Chart as PNG (300 DPI)** for publication-grade export.

### Step 9: Universal Schema Independence (Custom Dataset)
* In the sidebar, select **Upload Custom File (CSV/Excel)** and choose `Dataset/Sample_Employees.csv`.
* Show how the entire application dynamically recalculates for employee attributes (`EmployeeID, Name, Department, City, Salary, Experience_Years`), with no retail-specific errors!

---

## 4. Key Viva Questions & High-Scoring Model Answers

**Q1: Why did you not treat repeated InvoiceNo values as duplicate records?**
> *"In e-commerce transactional data, a customer purchases multiple items in a single shopping session. Each item appears as a separate line item with the same InvoiceNo. Treating identical invoice numbers as duplicates would delete genuine product purchases. True duplicates only occur when every column—InvoiceNo, StockCode, Quantity, and UnitPrice—is completely identical."*

**Q2: Why is CustomerID excluded from mean or median imputation?**
> *"CustomerID is a categorical identifier/key represented as a numeric data type. Calculating a mean customer ID like 15287.42 is mathematically nonsensical and distorts the categorical distribution. Identifiers should either be retained with missing indicators, dropped, or imputed with specific placeholder codes like 'Guest'."*

**Q3: How do you calculate Average Order Value (AOV) accurately?**
> *"A common mistake is dividing total revenue by the total number of line items. In this project, we calculate AOV at the invoice level: total sales revenue divided by the count of distinct InvoiceNo values (`df['InvoiceNo'].nunique()`). This reflects the true average basket size per transaction."*

**Q4: How does the app maintain responsiveness with half a million records?**
> *"Streamlit provides `@st.cache_data`. We cached the benchmark dataset in memory, allowing instant reload in under 1 second. For scatter plots, we sample up to 5,000 points to keep frontend DOM rendering snappy, while full-dataset calculations run via vectorized Pandas and NumPy operations in C-speed."*

**Q5: How does the application support running in VS Code directly?**
> *"At the bottom of `app.py`, we added a direct execution guard: `if __name__ == '__main__': if not runtime.exists(): stcli.main()`. If a user runs the file using standard Python (like the green play button in VS Code), it detects bare Python execution and automatically launches the Streamlit runtime."*
