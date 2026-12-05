# FinTech Customer Churn & Root Cause Analysis (End-to-End)

## 📌 Project Overview
An end-to-end data analytics project investigating **Customer Churn** in a simulated FinTech environment covering **5,000 customers**, **45,000+ financial transactions**, and **8,000 support tickets**. The objective is to move beyond descriptive metrics, uncover the **Root Cause** driving customer attrition, quantify the financial impact in SAR, and deliver actionable recommendations for leadership.

---

## 🛠️ Tech Stack & Architecture
* **Python (Pandas, NumPy):** Generated realistic raw datasets injected with real-world data quality issues (duplicates, negative/null amounts, inconsistent city names) and hidden behavioral churn patterns.
* **SQL Server (SSMS):** Performed data cleaning, deduplication (`ROW_NUMBER`), standardization, and built a **Star Schema** (`Dim_Customers`, `Fact_Transactions`, `Fact_Support_Tickets`) alongside Root Cause Analysis (RCA) queries.
* **Power BI & DAX:** Modeled relationships with a dedicated `Dim_Date` table, built executive KPIs and `CROSSFILTER` measures, and designed a 2-page interactive dashboard.

---

## 📊 Key Findings (Root Cause Analysis)
* **Financial Impact:** Overall churn rate stands at **16.18%**, resulting in **1.75M SAR** in lost transaction volume.
* **The Core Driver:** Customers experiencing **2+ failed transactions** combined with **slow support resolution (>24h)** churn at **67.90%** — nearly **9x** the baseline churn rate (**7.76%**).
* **Support Impact:** Fast support (<24h) cuts churn in half (**32.56%**) even for customers who experienced multiple payment failures.
* **Operational Bottleneck:** `Payment Failed` tickets take an average of **42 hours** to resolve compared to **~15 hours** for other categories, dragging customer satisfaction (**CSAT**) down to **2.15 / 5.00**.

---

## 💡 Business Recommendations
1. **Strict SLA Enforcement:** Implement a **<12-hour SLA** specifically for `Payment Failed` tickets.
2. **Automated Priority Routing:** Automatically flag and escalate customers with 2+ failed transactions to senior support agents.
3. **Proactive Alerts:** Trigger in-app notifications or instant callbacks when a high-value transaction fails to prevent ticket buildup and churn.

---

## 🖼️ Dashboard Preview

### 1. Executive Overview
![Executive Overview](images/01_executive_overview.png)

### 2. Root Cause Analysis (RCA)
![Root Cause Analysis](images/02_root_cause_analysis.png)

---

## 📂 Repository Structure
* `scripts/01_data_generation.py` — Raw dataset generator.
* `scripts/02_cleaning_and_rca.sql` — Data cleaning, Star Schema DDL/DML, and RCA queries.
* `powerbi/FinTech_Churn_Dashboard.pbix` — Interactive Power BI report.
* `images/` — High-resolution dashboard screenshots.

---

## 📫 Contact
* **LinkedIn:** [Hamad Almohseen](https://www.linkedin.com/in/hamad-almohseen-784431346)
