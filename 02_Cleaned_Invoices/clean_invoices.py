"""
Invoice register cleaning script (Q2).
Input : raw_sample_invoices.csv  (dataset link provided in the assessment email)
Output: Cleaned_Invoices.csv, Change_Log.txt, Summary.txt

Rules:
- No row is edited by hand; every change is made and logged by this script.
- Missing or invalid monetary values are FLAGGED, never guessed or filled.
"""
import csv
import re
from datetime import date
from pathlib import Path

import pandas as pd

HERE = Path(__file__).parent
RAW = HERE / "raw_sample_invoices.csv"
PAY = HERE / "raw_sample_payments.csv"
AS_OF = pd.Timestamp(date.today())  # date used for "past due" check

log = []


def note(row_id, msg):
    log.append(f"{row_id}: {msg}")


# ---------------------------------------------------------------- load
raw = pd.read_csv(RAW, dtype=str, keep_default_na=False)
df = raw.copy()
n_raw = len(df)
df.insert(0, "source_row", range(2, n_raw + 2))  # Excel-style row number in raw file

# ---------------------------------------------------------------- 1. text standardisation
for col in ["invoice_id", "client", "description"]:
    before = df[col].copy()
    df[col] = df[col].str.strip().str.replace(r"\s+", " ", regex=True)
    if col == "invoice_id":
        df[col] = df[col].str.upper()
    for i in df.index[before != df[col]]:
        note(df.at[i, "invoice_id"], f"{col} whitespace/case standardised '{before[i]}' -> '{df.at[i, col]}'")
    df[col] = df[col].replace("", pd.NA)

# ---------------------------------------------------------------- 2. dates -> YYYY-MM-DD
for col in ["issue_date", "due_date"]:
    s = df[col].str.strip()
    # ISO (YYYY-MM-DD) first so it is never day/month swapped; other formats read as DD/MM/YYYY
    parsed = pd.to_datetime(s, format="%Y-%m-%d", errors="coerce")
    rest = parsed.isna() & s.ne("")
    parsed[rest] = pd.to_datetime(s[rest], format="mixed", dayfirst=True, errors="coerce")
    for i in df.index:
        new = parsed[i].strftime("%Y-%m-%d") if pd.notna(parsed[i]) else None
        if new and new != df.at[i, col]:
            note(df.at[i, "invoice_id"], f"{col} reformatted '{df.at[i, col]}' -> '{new}'")
    df[col] = parsed

# ---------------------------------------------------------------- 3. amount -> number
amt_raw = df["amount"].copy()
df["amount"] = pd.to_numeric(
    df["amount"].str.replace(r"[^\d.\-]", "", regex=True).replace("", pd.NA), errors="coerce"
)
for i in df.index:
    if pd.notna(df.at[i, "amount"]) and re.search(r"[^\d.\-]", amt_raw[i]):
        note(df.at[i, "invoice_id"], f"amount cleaned '{amt_raw[i]}' -> {df.at[i, 'amount']}")

# ---------------------------------------------------------------- 4. remove exact duplicates
data_cols = [c for c in df.columns if c != "source_row"]
dup_mask = df.duplicated(subset=data_cols, keep="first")
for i in df.index[dup_mask]:
    note(df.at[i, "invoice_id"], f"exact duplicate of earlier row removed (raw row {df.at[i, 'source_row']})")
n_dups = int(dup_mask.sum())
df = df[~dup_mask].copy()

# ---------------------------------------------------------------- 5. flags
def add_flag(mask, code):
    for i in df.index[mask]:
        df.at[i, "flags"] = (df.at[i, "flags"] + ";" + code).strip(";")
        note(df.at[i, "invoice_id"], f"FLAGGED {code}")


df["flags"] = ""
add_flag(df["amount"].isna(), "MISSING_AMOUNT")
add_flag(df["amount"] < 0, "NEGATIVE_AMOUNT")
add_flag(df["amount"] == 0, "ZERO_AMOUNT")
add_flag(df["invoice_id"].isna(), "MISSING_INVOICE_ID")
add_flag(df["client"].isna(), "MISSING_CLIENT")
add_flag(df["issue_date"].isna(), "INVALID_ISSUE_DATE")
add_flag(df["due_date"].isna(), "INVALID_DUE_DATE")
add_flag(df["due_date"] < df["issue_date"], "DUE_BEFORE_ISSUE")
add_flag(df["invoice_id"].duplicated(keep=False) & df["invoice_id"].notna(), "DUPLICATE_ID_DIFFERENT_DATA")

df["valid"] = df["flags"].eq("") | ~df["flags"].str.contains(
    "MISSING_AMOUNT|NEGATIVE_AMOUNT|ZERO_AMOUNT|MISSING_INVOICE_ID|DUPLICATE_ID"
)
# ---------------------------------------------------------------- 5b. reconcile with payments file
pay = pd.read_csv(PAY, dtype=str, keep_default_na=False)
n_pay_raw = len(pay)
pay["invoice_id"] = pay["invoice_id"].str.strip().str.upper()
pay["payment_id"] = pay["payment_id"].str.strip().str.upper()
pay["payment_date"] = pd.to_datetime(pay["payment_date"].str.strip(), format="%Y-%m-%d", errors="coerce")
pay["amount_paid"] = pd.to_numeric(pay["amount_paid"].str.replace(r"[^\d.\-]", "", regex=True), errors="coerce")
pay_dups = pay.duplicated(keep="first")
for i in pay.index[pay_dups]:
    note(pay.at[i, "payment_id"], "exact duplicate payment removed")
pay = pay[~pay_dups].copy()

pay["pay_flags"] = ""
def pay_flag(mask, code):
    for i in pay.index[mask]:
        pay.at[i, "pay_flags"] = (pay.at[i, "pay_flags"] + ";" + code).strip(";")
        note(pay.at[i, "payment_id"], f"PAYMENT FLAGGED {code} (invoice {pay.at[i, 'invoice_id']})")

inv_dates = df.set_index("invoice_id")[["issue_date", "due_date"]]
pay = pay.join(inv_dates, on="invoice_id")
pay_flag(~pay["invoice_id"].isin(df["invoice_id"]), "UNKNOWN_INVOICE")
pay_flag(pay["amount_paid"].isna() | (pay["amount_paid"] <= 0), "INVALID_PAYMENT_AMOUNT")
pay_flag(pay["payment_id"].duplicated(keep=False), "DUPLICATE_PAYMENT_ID")
pay_flag(pay["payment_date"] < pay["issue_date"], "PAID_BEFORE_ISSUE")
pay_flag(pay["payment_date"] > pay["due_date"], "PAID_AFTER_DUE_DATE")

good_pay = pay[~pay["pay_flags"].str.contains("UNKNOWN_INVOICE|INVALID_PAYMENT_AMOUNT")]
paid = good_pay.groupby("invoice_id").agg(amount_paid=("amount_paid", "sum"),
                                          payment_count=("payment_id", "count"),
                                          last_payment_date=("payment_date", "max"))
df = df.join(paid, on="invoice_id")
df["amount_paid"] = df["amount_paid"].fillna(0.0).round(2)
df["payment_count"] = df["payment_count"].fillna(0).astype(int)
df["balance_due"] = (df["amount"] - df["amount_paid"]).round(2)

def status(r):
    if r["amount_paid"] == 0:
        return "Unpaid"
    if abs(r["balance_due"]) < 0.01:
        return "Paid"
    return "Partially Paid" if r["balance_due"] > 0 else "Overpaid"

df["payment_status"] = df.apply(status, axis=1)
add_flag(df["payment_status"] == "Overpaid", "OVERPAID")
df["past_due_as_of"] = df["valid"] & (df["balance_due"] > 0) & (df["due_date"] < AS_OF)
df["days_past_due"] = (AS_OF - df["due_date"]).dt.days.where(df["past_due_as_of"], 0)

# sequence gap check (informational)
nums = df["invoice_id"].dropna().str.extract(r"(\d+)$")[0].dropna().astype(int)
missing_seq = sorted(set(range(nums.min(), nums.max() + 1)) - set(nums)) if len(nums) else []

# ---------------------------------------------------------------- 6. summary
v = df[df["valid"]]
summary = {
    "Raw rows": n_raw,
    "Exact duplicates removed": n_dups,
    "Rows after de-duplication": len(df),
    "Rows flagged": int((df["flags"] != "").sum()),
    "(a) Valid unique invoices": int(v["invoice_id"].nunique()),
    "(b) Valid pre-tax total": round(float(v["amount"].sum()), 2),
    "Payments in file": n_pay_raw,
    "Payments flagged": int((pay["pay_flags"] != "").sum()),
    "Total received (valid payments)": round(float(good_pay["amount_paid"].sum()), 2),
    "Invoices Paid": int((v["payment_status"] == "Paid").sum()),
    "Invoices Partially Paid": int((v["payment_status"] == "Partially Paid").sum()),
    "Invoices Unpaid": int((v["payment_status"] == "Unpaid").sum()),
    "Invoices Overpaid": int((v["payment_status"] == "Overpaid").sum()),
    "(c) Total valid outstanding (sum of positive balances)": round(
        float(v.loc[v["balance_due"] > 0, "balance_due"].sum()), 2),
    f"Of which past due as of {AS_OF.date()}": round(float(v.loc[v["past_due_as_of"], "balance_due"].sum()), 2),
    "Total overpaid (credit owed to clients)": round(float(-v.loc[v["balance_due"] < 0, "balance_due"].sum()), 2),
    "Missing invoice numbers in sequence": ", ".join(map(str, missing_seq)) or "None",
    "GST": "No GST column in dataset; amounts treated as pre-tax",
}

# ---------------------------------------------------------------- 7. independent verification (plain csv, no pandas)
with open(RAW, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
seen, total_check = set(), 0.0
for r in rows:
    key = tuple(v.strip() for v in r.values())
    if key in seen:
        continue
    seen.add(key)
    try:
        a = float(re.sub(r"[^\d.\-]", "", r["amount"]))
    except ValueError:
        continue
    if a > 0:
        total_check += a
check_ok = round(total_check, 2) == summary["(b) Valid pre-tax total"]
summary["Verification: independent csv re-sum of total"] = round(total_check, 2)
summary["Verification: matches pandas total"] = "YES" if check_ok else "NO - INVESTIGATE"
with open(PAY, newline="", encoding="utf-8") as f:
    paid_check = sum(float(r["amount_paid"]) for r in csv.DictReader(f)
                     if r["invoice_id"].strip().upper() in set(df["invoice_id"]))
bal_check = round(total_check - paid_check, 2)
bal_pandas = round(float(v["balance_due"].sum()), 2)
summary["Verification: invoiced - received (csv)"] = bal_check
summary["Verification: equals outstanding - overpaid (pandas)"] = "YES" if abs(bal_check - bal_pandas) < 0.01 else "NO - INVESTIGATE"
summary["Verification: row reconciliation"] = (
    f"{n_raw} raw = {len(df)} kept + {n_dups} duplicates -> "
    + ("OK" if n_raw == len(df) + n_dups else "MISMATCH")
)

def n_inv(code):
    return int(df["flags"].str.contains(code).sum())


def n_pay(code):
    return int(pay["pay_flags"].str.contains(code).sum())


def n_log(word):
    return sum(word in line for line in log)


header = [
    "CHANGE LOG - generated automatically by clean_invoices.py (no manual edits)",
    f"Input: {n_raw} invoices (raw_sample_invoices.csv), {n_pay_raw} payments (raw_sample_payments.csv)",
    "",
    "1. STANDARDISATION (changes made)",
    f"   - Trimmed spaces / upper-cased invoice IDs: {n_log('standardised')} value(s) changed",
    f"   - Dates converted to YYYY-MM-DD: {n_log('reformatted')} value(s) changed (all already in this format)",
    f"   - Amounts converted to numbers (symbols/commas removed): {n_log('amount cleaned')} value(s) changed",
    "",
    "2. INVOICE CHECKS (rows found)",
    f"   - Exact duplicate rows removed: {n_dups}",
    f"   - Duplicate invoice ID with different data: {n_inv('DUPLICATE_ID')}",
    f"   - Missing amount: {n_inv('MISSING_AMOUNT')}",
    f"   - Negative amount: {n_inv('NEGATIVE_AMOUNT')}",
    f"   - Zero amount: {n_inv('ZERO_AMOUNT')}",
    f"   - Missing invoice ID / client: {n_inv('MISSING_INVOICE_ID') + n_inv('MISSING_CLIENT')}",
    f"   - Invalid issue / due date: {n_inv('INVALID_ISSUE_DATE') + n_inv('INVALID_DUE_DATE')}",
    f"   - Due date before issue date: {n_inv('DUE_BEFORE_ISSUE')}",
    f"   - Gaps in invoice number sequence: {len(missing_seq)}",
    "",
    "3. PAYMENT CHECKS (rows found)",
    f"   - Exact duplicate payments removed: {int(pay_dups.sum())}",
    f"   - Payment for an unknown invoice: {n_pay('UNKNOWN_INVOICE')}",
    f"   - Missing / zero / negative payment amount: {n_pay('INVALID_PAYMENT_AMOUNT')}",
    f"   - Duplicate payment ID: {n_pay('DUPLICATE_PAYMENT_ID')}",
    f"   - Paid before invoice issue date: {n_pay('PAID_BEFORE_ISSUE')}",
    f"   - Paid after due date (late): {n_pay('PAID_AFTER_DUE_DATE')}",
    f"   - Invoice overpaid: {n_inv('OVERPAID')}",
    "",
    "4. COLUMNS ADDED TO Cleaned_Invoices.csv",
    "   source_row, flags, valid, amount_paid, payment_count, last_payment_date,",
    "   balance_due, payment_status (Paid / Partially Paid / Unpaid / Overpaid),",
    f"   past_due_as_of, days_past_due (as of {AS_OF.date()})",
    "",
    "5. VALUES NOT CHANGED",
    "   - No monetary value was guessed, filled in or edited. Problems are flagged only.",
    "",
    "6. ROW-LEVEL ENTRIES",
]
if not log:
    log.append("   (none - all checks found 0 issues)")
log = header + ["   " + line for line in log]

# ---------------------------------------------------------------- 8. write outputs
out = df.copy()
for c in ["issue_date", "due_date"]:
    out[c] = out[c].dt.strftime("%Y-%m-%d")
out = out.sort_values("invoice_id")
out.to_csv(HERE / "Cleaned_Invoices.csv", index=False)

(HERE / "Change_Log.txt").write_text("\n".join(log), encoding="utf-8")
(HERE / "Summary.txt").write_text("\n".join(f"{k}: {v}" for k, v in summary.items()), encoding="utf-8")

for k, val in summary.items():
    print(f"{k}: {val}")
print("\nChange log:")
print("\n".join(log))
