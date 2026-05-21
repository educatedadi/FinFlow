"""
seed_db.py — Generates a realistic SQLite financial database for FinFlow.
Run once before launching the app: python seed_db.py
"""
import sqlite3
import random
from datetime import date, timedelta
from faker import Faker

fake = Faker("en_IN")
random.seed(42)

DB = "finflow.db"
conn = sqlite3.connect(DB)
cur = conn.cursor()

# ── Schema ─────────────────────────────────────────────────────────────────
cur.executescript("""
DROP TABLE IF EXISTS vendors;
DROP TABLE IF EXISTS invoices;
DROP TABLE IF EXISTS payments;
DROP TABLE IF EXISTS accounts_receivable;
DROP TABLE IF EXISTS budget;

CREATE TABLE vendors (
    vendor_id   INTEGER PRIMARY KEY,
    name        TEXT,
    category    TEXT,
    country     TEXT
);

CREATE TABLE invoices (
    invoice_id      INTEGER PRIMARY KEY,
    vendor_id       INTEGER,
    invoice_date    TEXT,
    due_date        TEXT,
    amount          REAL,
    currency        TEXT,
    status          TEXT,   -- PAID / PENDING / OVERDUE
    department      TEXT,
    FOREIGN KEY (vendor_id) REFERENCES vendors(vendor_id)
);

CREATE TABLE payments (
    payment_id      INTEGER PRIMARY KEY,
    invoice_id      INTEGER,
    payment_date    TEXT,
    amount_paid     REAL,
    method          TEXT,
    FOREIGN KEY (invoice_id) REFERENCES invoices(invoice_id)
);

CREATE TABLE accounts_receivable (
    ar_id           INTEGER PRIMARY KEY,
    client_name     TEXT,
    invoice_date    TEXT,
    due_date        TEXT,
    amount          REAL,
    received        REAL,
    status          TEXT    -- SETTLED / PARTIAL / OUTSTANDING
);

CREATE TABLE budget (
    budget_id       INTEGER PRIMARY KEY,
    department      TEXT,
    month           TEXT,
    allocated       REAL,
    spent           REAL
);
""")

# ── Vendors ────────────────────────────────────────────────────────────────
categories  = ["IT", "Facilities", "Marketing", "Legal", "HR", "Finance"]
countries   = ["India", "USA", "UK", "Singapore", "UAE"]
vendors = [(i, fake.company(), random.choice(categories), random.choice(countries))
           for i in range(1, 31)]
cur.executemany("INSERT INTO vendors VALUES (?,?,?,?)", vendors)

# ── Invoices ───────────────────────────────────────────────────────────────
departments = ["Finance", "Operations", "Technology", "Risk", "Compliance", "HR"]
statuses    = ["PAID", "PAID", "PAID", "PENDING", "OVERDUE"]
invoices = []
for i in range(1, 201):
    v_id    = random.randint(1, 30)
    inv_dt  = date(2024, 1, 1) + timedelta(days=random.randint(0, 364))
    due_dt  = inv_dt + timedelta(days=random.choice([30, 45, 60]))
    amt     = round(random.uniform(5000, 500000), 2)
    status  = random.choice(statuses)
    if due_dt < date.today() and status == "PENDING":
        status = "OVERDUE"
    invoices.append((i, v_id, str(inv_dt), str(due_dt), amt, "INR",
                     status, random.choice(departments)))
cur.executemany("INSERT INTO invoices VALUES (?,?,?,?,?,?,?,?)", invoices)

# ── Payments ───────────────────────────────────────────────────────────────
payments = []
pid = 1
for inv in invoices:
    if inv[6] == "PAID":
        pay_dt = date.fromisoformat(inv[2]) + timedelta(days=random.randint(1, 25))
        payments.append((pid, inv[0], str(pay_dt), inv[4],
                         random.choice(["NEFT", "RTGS", "IMPS", "Cheque"])))
        pid += 1
cur.executemany("INSERT INTO payments VALUES (?,?,?,?,?)", payments)

# ── Accounts Receivable ────────────────────────────────────────────────────
ar_statuses = ["SETTLED", "SETTLED", "PARTIAL", "OUTSTANDING"]
ar = []
for i in range(1, 81):
    inv_dt  = date(2024, 1, 1) + timedelta(days=random.randint(0, 364))
    due_dt  = inv_dt + timedelta(days=random.choice([30, 45]))
    amt     = round(random.uniform(20000, 800000), 2)
    status  = random.choice(ar_statuses)
    received = amt if status == "SETTLED" else (
        round(amt * random.uniform(0.3, 0.7), 2) if status == "PARTIAL" else 0)
    ar.append((i, fake.company(), str(inv_dt), str(due_dt), amt, received, status))
cur.executemany("INSERT INTO accounts_receivable VALUES (?,?,?,?,?,?,?)", ar)

# ── Budget ─────────────────────────────────────────────────────────────────
budget = []
bid = 1
for dept in departments:
    for month in range(1, 13):
        m_str   = f"2024-{month:02d}"
        alloc   = round(random.uniform(500000, 2000000), 2)
        # introduce intentional overspend in some months
        factor  = random.uniform(0.70, 1.25)
        spent   = round(alloc * factor, 2)
        budget.append((bid, dept, m_str, alloc, spent))
        bid += 1
cur.executemany("INSERT INTO budget VALUES (?,?,?,?,?)", budget)

conn.commit()
conn.close()
print("✅  finflow.db seeded successfully.")
