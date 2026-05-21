"""
app.py — FinFlow Streamlit Dashboard
Replicates a Power BI financial reporting experience locally.
Run: streamlit run app.py
"""
import sqlite3
import pandas as pd
import streamlit as st
import datetime

DB = "finflow.db"

st.set_page_config(page_title="FinFlow", page_icon="📊", layout="wide")

# ── Helpers ──────────────────────────────────────────────────────────────────
@st.cache_data(ttl=60)
def load_data():
    conn = sqlite3.connect(DB)
    ap = pd.read_sql_query("""
        SELECT i.*, v.name AS vendor_name, v.category, v.country,
               p.payment_date, p.amount_paid, p.method,
               CASE WHEN i.status='OVERDUE'
                    THEN CAST(julianday('now')-julianday(i.due_date) AS INT)
                    ELSE 0 END AS days_overdue
        FROM invoices i
        JOIN vendors v ON i.vendor_id=v.vendor_id
        LEFT JOIN payments p ON i.invoice_id=p.invoice_id
    """, conn)
    ar = pd.read_sql_query("""
        SELECT *, ROUND(amount-received,2) AS outstanding_amount,
               CASE WHEN status='OUTSTANDING'
                    THEN CAST(julianday('now')-julianday(due_date) AS INT)
                    ELSE 0 END AS days_overdue
        FROM accounts_receivable
    """, conn)
    budget = pd.read_sql_query("""
        SELECT *,
            ROUND(spent-allocated,2) AS variance,
            ROUND((spent-allocated)/allocated*100,1) AS variance_pct,
            CASE WHEN spent>allocated*1.10 THEN 'OVERSPEND'
                 WHEN spent<allocated*0.80 THEN 'UNDERSPEND'
                 ELSE 'ON_TRACK' END AS flag
        FROM budget
    """, conn)
    conn.close()
    return ap, ar, budget

ap, ar, budget = load_data()

# ── Sidebar ───────────────────────────────────────────────────────────────────
st.sidebar.title("FinFlow")
st.sidebar.caption("Automated Financial Reporting Suite")
page = st.sidebar.radio("Navigate", [
    "📊 Executive Dashboard",
    "📥 Accounts Payable",
    "📤 Accounts Receivable",
    "📋 Budget vs Actual",
])
st.sidebar.markdown("---")
st.sidebar.info(f"Data as of: {datetime.date.today()}")

# ══════════════════════════════════════════════════════════════════════════════
if page == "📊 Executive Dashboard":
    st.title("📊 Executive Dashboard")
    st.caption("Key financial KPIs across Accounts Payable, Receivable & Budget")

    # KPI row
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Invoices",     len(ap))
    c2.metric("Paid",               len(ap[ap["status"]=="PAID"]),
              delta=None)
    c3.metric("Overdue",            len(ap[ap["status"]=="OVERDUE"]),
              delta=f'-{len(ap[ap["status"]=="OVERDUE"])} need action', delta_color="inverse")
    c4.metric("AR Outstanding",     f'₹{ar["outstanding_amount"].sum():,.0f}')
    overspend = len(budget[budget["flag"]=="OVERSPEND"])
    c5.metric("Overspend Alerts",   overspend, delta_color="inverse")

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Invoice Status Breakdown")
        status_counts = ap["status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        st.bar_chart(status_counts.set_index("Status"))

    with col2:
        st.subheader("AP Amount by Department")
        dept_amt = ap.groupby("department")["amount"].sum().reset_index()
        dept_amt.columns = ["Department", "Total Amount (INR)"]
        st.bar_chart(dept_amt.set_index("Department"))

    st.markdown("---")
    col3, col4 = st.columns(2)

    with col3:
        st.subheader("Budget Variance by Department")
        bv = budget.groupby("department")["variance_pct"].mean().reset_index()
        bv.columns = ["Department", "Avg Variance %"]
        st.bar_chart(bv.set_index("Department"))

    with col4:
        st.subheader("AR by Status")
        ar_status = ar.groupby("status")["outstanding_amount"].sum().reset_index()
        ar_status.columns = ["Status", "Outstanding (INR)"]
        st.bar_chart(ar_status.set_index("Status"))

    st.markdown("---")
    st.subheader("⚠️ Overdue Invoices Requiring Action")
    overdue = ap[ap["status"]=="OVERDUE"][
        ["invoice_id","vendor_name","department","amount","due_date","days_overdue"]
    ].sort_values("days_overdue", ascending=False)
    st.dataframe(overdue, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
elif page == "📥 Accounts Payable":
    st.title("📥 Accounts Payable")

    col1, col2, col3 = st.columns(3)
    status_filter = col1.multiselect("Status", ap["status"].unique(),
                                     default=list(ap["status"].unique()))
    dept_filter   = col2.multiselect("Department", ap["department"].unique(),
                                     default=list(ap["department"].unique()))
    cat_filter    = col3.multiselect("Vendor Category", ap["category"].unique(),
                                     default=list(ap["category"].unique()))

    filtered = ap[
        ap["status"].isin(status_filter) &
        ap["department"].isin(dept_filter) &
        ap["category"].isin(cat_filter)
    ]

    c1, c2, c3 = st.columns(3)
    c1.metric("Filtered Invoices", len(filtered))
    c2.metric("Total Value",       f'₹{filtered["amount"].sum():,.0f}')
    c3.metric("Avg Days Overdue",  f'{filtered["days_overdue"].mean():.1f}')

    st.dataframe(filtered[[
        "invoice_id","vendor_name","category","department",
        "invoice_date","due_date","amount","status",
        "payment_date","amount_paid","method","days_overdue"
    ]], use_container_width=True)

    if st.button("📥 Export to Excel"):
        filtered.to_excel("reports/AP_Export.xlsx", index=False)
        st.success("Exported to reports/AP_Export.xlsx")

# ══════════════════════════════════════════════════════════════════════════════
elif page == "📤 Accounts Receivable":
    st.title("📤 Accounts Receivable")

    status_filter = st.multiselect("Status", ar["status"].unique(),
                                   default=list(ar["status"].unique()))
    filtered_ar = ar[ar["status"].isin(status_filter)]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Clients",      len(filtered_ar))
    c2.metric("Total Billed",       f'₹{filtered_ar["amount"].sum():,.0f}')
    c3.metric("Total Received",     f'₹{filtered_ar["received"].sum():,.0f}')
    c4.metric("Outstanding",        f'₹{filtered_ar["outstanding_amount"].sum():,.0f}')

    st.dataframe(filtered_ar[[
        "ar_id","client_name","invoice_date","due_date",
        "amount","received","outstanding_amount","status","days_overdue"
    ]], use_container_width=True)

    st.subheader("Monthly AR Outstanding Trend")
    ar["invoice_month"] = ar["invoice_date"].str[:7]
    monthly = ar.groupby("invoice_month")["outstanding_amount"].sum().reset_index()
    st.line_chart(monthly.set_index("invoice_month"))

# ══════════════════════════════════════════════════════════════════════════════
elif page == "📋 Budget vs Actual":
    st.title("📋 Budget vs Actual")

    dept_filter = st.multiselect("Department", budget["department"].unique(),
                                 default=list(budget["department"].unique()))
    flag_filter = st.multiselect("Flag", budget["flag"].unique(),
                                 default=list(budget["flag"].unique()))

    filtered_b = budget[
        budget["department"].isin(dept_filter) &
        budget["flag"].isin(flag_filter)
    ]

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Allocated", f'₹{filtered_b["allocated"].sum():,.0f}')
    c2.metric("Total Spent",     f'₹{filtered_b["spent"].sum():,.0f}')
    overspend_rows = filtered_b[filtered_b["flag"]=="OVERSPEND"]
    c3.metric("Overspend Rows",  len(overspend_rows),
              delta_color="inverse")

    st.subheader("Variance % by Department & Month")
    pivot = filtered_b.pivot_table(
        index="month", columns="department", values="variance_pct"
    )
    st.line_chart(pivot)

    st.subheader("Detailed Budget Table")
    st.dataframe(
        filtered_b.style.map(
            lambda v: "background-color: #ffcccc" if v == "OVERSPEND"
                 else ("background-color: #fff3cd" if v == "UNDERSPEND" else ""),
            subset=["flag"]
        ),
        use_container_width=True
    )
