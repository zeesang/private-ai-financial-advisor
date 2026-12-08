import pandas as pd
import requests
import json
import time

# ── CONFIG ──────────────────────────────────────────────────────────────
CSV_PATH = r"C:\projects\code-agent\transactions_categorized_discretionary.csv"
DATE_COL = "DATE"
AMT_COL = "AMT_DOLLARS"
CAT_COL = "CATEGORY"

DATE_START = "2025-11-01"
DATE_END = "2026-10-31"
MONTHS = 12

MORTGAGE_MONTHLY = 2500
DAYCARE_MONTHLY = 1600
SAVINGS = 80000

NON_NEGOTIABLES = ["Groceries", "Utilities"]

#MODEL = "qwen3:8b"
#MODEL = "llama3.1:8b"
#MODEL = "gemma3:4b" 
MODEL = "deepseek-r1:8b"

# ────────────────────────────────────────────────────────────────────────

# 1. Load and filter CSV
df = pd.read_csv(CSV_PATH, sep=",")
#print(df.columns.tolist())  # add this
df[DATE_COL] = pd.to_datetime(df[DATE_COL])
df = df[(df[DATE_COL] >= DATE_START) & (df[DATE_COL] <= DATE_END)]

# 2. Aggregate by category → monthly average
cat_totals = df.groupby(CAT_COL)[AMT_COL].sum()
cat_monthly = (cat_totals / MONTHS).round(2).sort_values(ascending=False)

discretionary_monthly = round(cat_monthly.sum(), 2)
fixed_monthly = round(MORTGAGE_MONTHLY + DAYCARE_MONTHLY, 2)
burn_rate = round(fixed_monthly + discretionary_monthly, 2)
runway = round(SAVINGS / burn_rate, 2)

# 3. Compute Scenario A (cut cuttable discretionary only)
non_neg_monthly = round(sum(cat_monthly.get(c, 0) for c in NON_NEGOTIABLES), 2)
cuttable_monthly = round(discretionary_monthly - non_neg_monthly, 2)

scenario_a = {}
for pct in [25, 50, 75, 100]:
    saved = round(cuttable_monthly * (pct / 100), 2)
    new_burn = round(burn_rate - saved, 2)
    scenario_a[pct] = (saved, round(SAVINGS / new_burn, 2))

# 4. Build facts block
category_lines = "\n".join(
    f"  - {cat}: ${amt}/month{'  ← non-negotiable' if cat in NON_NEGOTIABLES else ''}"
    for cat, amt in cat_monthly.items()
)

facts = f"""
Current financial snapshot:
- Savings: ${SAVINGS:,.2f}
- Monthly burn rate: ${burn_rate:,.2f}
- Current runway: {runway} months

Fixed costs (cannot be cut):
- Mortgage: ${MORTGAGE_MONTHLY:,.2f}/month
- Daycare: ${DAYCARE_MONTHLY:,.2f}/month
- Fixed total: ${fixed_monthly:,.2f}/month

Discretionary spending by category (monthly average):
{category_lines}
- Discretionary total: ${discretionary_monthly:,.2f}/month
- Non-negotiables within discretionary: ${non_neg_monthly:,.2f}/month
- Cuttable discretionary: ${cuttable_monthly:,.2f}/month

Scenario A (cut cuttable discretionary only):
- 25% cut: save ${scenario_a[25][0]}/month → {scenario_a[25][1]} months runway
- 50% cut: save ${scenario_a[50][0]}/month → {scenario_a[50][1]} months runway
- 75% cut: save ${scenario_a[75][0]}/month → {scenario_a[75][1]} months runway
- 100% cut: save ${scenario_a[100][0]}/month → {scenario_a[100][1]} months runway
"""

# 5. Build prompt
prompt = f"""You are a financial advisor reviewing this client's situation.
Think briefly and reason concisely before answering.

{facts}

The numbers above are final and correct. Do not perform any calculations.
Groceries, utilities, mortgage, and daycare are non-negotiable and cannot be cut.
When recommending discretionary cuts, exclude groceries and utilities.

Answer these three questions in separate paragraphs:
1. Given these specific runway numbers, which cut percentage should this client prioritize and why?
2. What does having only {runway} months of runway mean practically for someone with no income?
3. What is the single most impactful action this week?

End with 2-4 bullet-point action steps. Use only dollar amounts from the facts above. Be concise.
"""

# 6. Call Ollama
print("Calling Ollama...")
start = time.time()
response = requests.post(
    "http://localhost:11434/api/chat",
    json={
        "model": MODEL,
        "messages": [{"role": "user", "content": "/no_think\n" + prompt}],
        "stream": False,
        "think": False,
        "options": {
            "num_ctx": 4096,
            "temperature": 0.1,
            "num_predict": 3500
        }
    },
    timeout=300
)
elapsed = time.time() - start

data = response.json()
result = data["message"]["content"]

print(f"\nTime: {elapsed:.1f}s")
print(f"Eval: {data.get('eval_count')} tokens | done_reason: {data.get('done_reason')}")
print(f"Thinking active: {bool(data['message'].get('thinking'))}")
print(f"\n{'='*60}\n{result}\n{'='*60}")