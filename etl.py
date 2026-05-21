"""
etl.py — Extracts, transforms, and validates financial data from finflow.db.
Exports clean reports as Excel files (Power BI compatible).
Run: python etl.py
"""
import sqlite3
import pandas as pd
from datetime import date
import os

DB      = "finflow.db"
OUT_DIR = "reports"
os.makedirs(OUT_DIR, exist_ok=True)

conn = sqlite3.connect(DB)

# ── 1. Accounts Payable Summary ─────────────────────────────────────────────
ap_query = """
    SELECT
        i.invoice_id,
        v.name          AS vendor_name,
        v.category      AS vendor_category,
        v.country,
        i.department,
        i.invoice_date,
        i.due_date,
        i.amount,
        i.currency,
        i.status,
        p.payment_date,
        p.amount_paid,
        p.method        AS payment_method,
        CASE
            WHEN i.status = 'OVERDUE'
            THEN julianday('now') - julianday(i.due_date)
            ELSE 0
        END AS days_overdue
    FROM invoices i
    JOIN vendors v ON i.vendor_id = v.vendor_id
    LEFT JOIN payments p ON i.invoice_id = p.invoice_id
    ORDER BY i.invoice_date DESC
"""
ap_df = pd.read_sql_query(ap_query, conn)

# ── 2. Accounts Receivable Summary ──────────────────────────────────────────
ar_query = """
    SELECT *,
        ROUND(amount - received, 2) AS outstanding_amount,
        CASE
            WHEN status = 'OUTSTANDING'
            THEN julianday('now') - julianday(due_date)
            ELSE 0
        END AS days_overdue
    FROM accounts_receivable
    ORDER BY invoice_date DESC
"""
ar_df = pd.read_sql_query(ar_query, conn)

# ── 3. Budget vs Actual (with variance flags) ───────────────────────────────
budget_query = """
    SELECT *,
        ROUND(spent - allocated, 2)                         AS variance,
        ROUND((spent - allocated) / allocated * 100, 1)    AS variance_pct,
        CASE
            WHEN spent > allocated * 1.10 THEN 'OVERSPEND'
            WHEN spent < allocated * 0.80 THEN 'UNDERSPEND'
            ELSE 'ON_TRACK'
        END AS flag
    FROM budget
    ORDER BY department, month
"""
budget_df = pd.read_sql_query(budget_query, conn)

# ── 4. KPI Summary ──────────────────────────────────────────────────────────
total_invoices      = len(ap_df)
total_paid          = len(ap_df[ap_df["status"] == "PAID"])
total_overdue       = len(ap_df[ap_df["status"] == "OVERDUE"])
total_pending       = len(ap_df[ap_df["status"] == "PENDING"])
total_ap_value      = ap_df["amount"].sum()
total_ar_outstanding = ar_df["outstanding_amount"].sum()
overspend_depts     = budget_df[budget_df["flag"] == "OVERSPEND"]["department"].nunique()

kpi_df = pd.DataFrame([{
    "Total Invoices":           total_invoices,
    "Paid Invoices":            total_paid,
    "Overdue Invoices":         total_overdue,
    "Pending Invoices":         total_pending,
    "Total AP Value (INR)":     round(total_ap_value, 2),
    "AR Outstanding (INR)":     round(total_ar_outstanding, 2),
    "Departments Overspending": overspend_depts,
    "Report Generated":         str(date.today()),
}])

# ── 5. Export to Excel ──────────────────────────────────────────────────────
out_path = os.path.join(OUT_DIR, f"FinFlow_Report_{date.today()}.xlsx")
with pd.ExcelWriter(out_path, engine="xlsxwriter") as writer:
    kpi_df.to_excel(writer,    sheet_name="KPI Summary",       index=False)
    ap_df.to_excel(writer,     sheet_name="Accounts Payable",  index=False)
    ar_df.to_excel(writer,     sheet_name="Accounts Receivable", index=False)
    budget_df.to_excel(writer, sheet_name="Budget vs Actual",  index=False)

conn.close()
print(f"✅  ETL complete. Report saved to: {out_path}")
print(f"    Invoices processed : {total_invoices}")
print(f"    Overdue            : {total_overdue}")
print(f"    AR Outstanding     : ₹{total_ar_outstanding:,.2f}")
print(f"    Overspending depts : {overspend_depts}")
