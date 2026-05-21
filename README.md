# 📊 FinFlow — Automated Financial Reporting Suite

> An end-to-end financial data automation system built with Python, SQLite, and Streamlit.
> Automates data extraction, transformation, anomaly detection, and live KPI dashboards —
> replicating a Power BI + Power Automate reporting pipeline entirely on localhost.

![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red?style=flat-square&logo=streamlit)
![SQLite](https://img.shields.io/badge/SQLite-Database-lightblue?style=flat-square&logo=sqlite)
![Pandas](https://img.shields.io/badge/Pandas-ETL-green?style=flat-square&logo=pandas)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat-square)

---

## 📸 Screenshots

### 📊 Executive Dashboard
<!-- Add screenshot here -->
<img width="1366" height="1348" alt="screencapture-localhost-8501-2026-05-21-18_52_37" src="https://github.com/user-attachments/assets/f78df561-e386-41c0-8358-55d6aa11ccec" />

---

### 📥 Accounts Payable
<!-- Add screenshot here -->
<img width="1366" height="764" alt="screencapture-localhost-8501-2026-05-21-18_53_25" src="https://github.com/user-attachments/assets/d1094cd3-fc02-4760-89c5-1c34f6c032a7" />

---

### 📤 Accounts Receivable
<!-- Add screenshot here -->
<img width="1366" height="1017" alt="screencapture-localhost-8501-2026-05-21-18_53_45" src="https://github.com/user-attachments/assets/55ed02c2-c4bc-48ce-a3f3-a6c072672245" />

---

### 📋 Budget vs Actual
<!-- Add screenshot here -->
<img width="1366" height="1128" alt="screencapture-localhost-8501-2026-05-21-19_07_54" src="https://github.com/user-attachments/assets/5b2c1f98-7715-42b6-a51a-d24f25e43bf4" />
---

## ✨ Features

- **Executive Dashboard** — 5 live KPIs, invoice status breakdown, AP by department, budget variance trends, overdue invoice alerts
- **Accounts Payable** — filterable invoice tracker by status, department, and vendor category with one-click Excel export
- **Accounts Receivable** — outstanding amount tracking, monthly AR trend line chart, status-based filters
- **Budget vs Actual** — variance flagging (`OVERSPEND` / `UNDERSPEND` / `ON_TRACK`) with colour-coded table and monthly trend chart
- **ETL Pipeline** — automated data extraction, transformation, and validation via `etl.py`, exports Power BI-ready `.xlsx` reports
- **Realistic Seed Data** — 200 invoices, 80 AR records, 72 budget entries across 6 departments generated via `seed_db.py`

---

## 🗂️ Project Structure

```
FinFlow/
├── app.py              # Streamlit dashboard (4 pages)
├── etl.py              # ETL pipeline → Excel report export
├── seed_db.py          # Seeds finflow.db with realistic financial data
├── requirements.txt    # Python dependencies
├── finflow.db          # SQLite database (auto-generated)
└── reports/            # Auto-created folder for Excel exports
    └── FinFlow_Report_YYYY-MM-DD.xlsx
```

---

## 🚀 Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/your-username/FinFlow.git
cd FinFlow
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Seed the database

```bash
python seed_db.py
```

### 5. (Optional) Run the ETL pipeline to generate Excel reports

```bash
python etl.py
```

### 6. Launch the dashboard

```bash
streamlit run app.py
```

Open your browser at **http://localhost:8501**

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Dashboard | Streamlit |
| ETL & Data Processing | Python, Pandas, NumPy |
| Database | SQLite (swap-ready for PostgreSQL / SQL Server) |
| Excel Export | XlsxWriter, OpenPyXL |
| Fake Data Generation | Faker |

---

## 📈 ETL Pipeline Overview

```
finflow.db (SQLite)
      │
      ▼
  etl.py
  ├── Accounts Payable query   (vendors JOIN invoices LEFT JOIN payments)
  ├── Accounts Receivable query
  ├── Budget vs Actual query   (variance %, OVERSPEND flags)
  └── KPI Summary
      │
      ▼
  FinFlow_Report_YYYY-MM-DD.xlsx
  ├── Sheet: KPI Summary
  ├── Sheet: Accounts Payable
  ├── Sheet: Accounts Receivable
  └── Sheet: Budget vs Actual
```

---

## 🔄 Swap to a Real Database

`finflow.db` uses SQLite for portability. To connect to PostgreSQL or SQL Server in production, replace the `sqlite3.connect()` calls in `app.py` and `etl.py` with a SQLAlchemy engine:

```python
from sqlalchemy import create_engine
engine = create_engine("postgresql://user:password@host:5432/dbname")
df = pd.read_sql_query(query, engine)
```

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">Built by <a href="https://github.com/educatedadi">Aditya Raj</a></p>
