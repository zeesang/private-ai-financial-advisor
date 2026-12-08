# Private AI Financial Advisor

A local LLM pipeline for personal financial analysis — runs entirely on your machine. No data leaves your device.

Built with Ollama + smolagents + Qwen3:8b on a Lenovo Yoga 7 (AMD Radeon 840M iGPU). Companion to the Medium article: [Here's How to Build Your Personal Private AI Financial Advisor with Your PC](#).

---

## How It Works

```
data_fix.py
  → transactions_combined.csv
      → categorize.py  (+ rules_trimmed.txt  ← not included, see below)
          → transactions_categorized.csv
              → manual filter  (remove mortgage, daycare, income)
                  → transactions_categorized_discretionary.csv
                      → financial_advisor_discretionary.py → Ollama (local) → financial advice
```

The code agent (`data_agent.py`) can be used at any step to generate and run analysis code from a plain-English prompt.

---

## Scripts

### `data_fix.py`
Merges bank debit statements and credit card CSVs into a single clean transactions file.

- Input: `bank_statements_all_clean.csv`, `cc_1.csv`, `cc_2.csv`
- Output: `transactions_combined.csv`
- Standardizes column names, forces spending amounts to negative, parses mixed date formats, sorts chronologically.

### `categorize.py`
Maps raw transaction descriptions to spending categories using keyword matching.

- Input: `transactions_combined.csv`, `rules_trimmed.txt`
- Output: `transactions_categorized.csv`
- Uses a rules dictionary (`rules_trimmed.txt`) — see note below on the categorization dictionary.

### `financial_advisor_discretionary.py`
Loads categorized discretionary transactions, computes the financial snapshot, builds a structured prompt, and calls Ollama locally for advice.

- Input: `transactions_categorized_discretionary.csv`
- Output: printed LLM response with category-level spending cuts and runway scenarios
- Configure the `CONFIG` block at the top before running (see Configuration below).

### `data_agent.py`
A smolagents `CodeAgent` backed by a local Qwen3:8b model. Takes a plain-English prompt and generates, executes, and saves Python analysis code — all on-device.

- Sandboxed to `C:\projects\code-agent` — cannot read or write outside this folder
- Runs a safety check on startup: verifies Ollama resolves to `127.x.x.x`
- Loads prompt from `prompt.txt` if present (deletes after reading), otherwise prompts interactively

**Example prompt** (`prompt.txt`):

```
IMPORTANT: The folder is C:/projects/code-agent (hyphen, not underscore).
Input file: C:/projects/code-agent/transactions_categorized.csv

Input file schema:
- Columns: ACCOUNT_TYPE (str), DATE (str), DESCRIPTION (str), AMOUNT (float64), CATEGORY (str)
- DATE format: MM/DD/YYYY
- AMOUNT: negative = expense, positive = income
- Parse with: import io, pandas as pd; df = pd.read_csv(io.StringIO(content))
- Use freq='ME' for all resample and Grouper calls (pandas 2.2+)

Task:
1. Read transactions_categorized.csv using read_file.
2. Parse DATE as datetime.
3. Round amount to 2 decimal places using .round(2).
4. Get the first and last date of transactions and write to a report string.
5. Calculate monthly expenses by category for each month and append to the report string. Expenses in absolute value.
6. Write the report string to monthly_expense_report.txt using write_file in a single call. Output in CSV-like format.
7. Save the Python code used for this analysis to monthly_expense.py using write_file.
8. Stop.
```

---

## Configuration

Before running `financial_advisor_discretionary.py`, update the `CONFIG` block at the top:

```python
CSV_PATH   = r"C:\projects\code-agent\transactions_categorized_discretionary.csv"
DATE_START = "2025-11-01"   # start of your analysis window
DATE_END   = "2026-10-31"   # end of your analysis window
MONTHS     = 12             # number of months in the window

MORTGAGE_MONTHLY = 0        # your monthly mortgage payment
DAYCARE_MONTHLY  = 0        # your monthly daycare or fixed childcare cost
SAVINGS          = 0        # your current savings balance

NON_NEGOTIABLES  = ["Groceries", "Utilities"]  # categories excluded from cuts

MODEL = "qwen3:8b"          # Ollama model to use
```

---

## Privacy

All data stays on your machine.

`data_agent.py` and `financial_advisor_discretionary.py` both verify at startup that Ollama resolves to `127.x.x.x`:

```python
import socket
host = socket.gethostbyname("localhost")
assert host.startswith("127."), f"Ollama not local: {host}"
```

If the check fails, the script exits before any financial data is loaded.

---

## What's Not Included

**`rules_trimmed.txt`** — the transaction categorization dictionary. This file maps spending categories to keyword lists derived from your own transaction history. It reflects personal spending structure and is intentionally excluded. You will need to build your own. The structure is a Python dict — category name to a list of keywords matched against the transaction description (case-insensitive, first match wins):

```python
rules = {
    'Charity':             ['GOFUNDME', 'UNITED WAY', 'DONATION'],
    'Dining':              ['CHIPOTLE', 'CHICK-FIL-A', 'RESTAURANT', 'KITCHEN', 'FOOD', 'CRUMBL'],
    'Education/Daycare':   ['DAYCARE', 'TUITION', 'SCHOOL'],
    'Entertainment':       ['MUSEUM', 'PRIME VIDEO', 'AMC', 'TICKETS'],
    'Fee/Interest':        ['MEMBER FEE', 'INTEREST CHARGE', 'ANNUAL FEE'],
    'Gas/Automotive':      ['SHELL', 'CIRCLE K', 'AUTOZONE', 'VALVOLINE'],
    'Groceries':           ['FRY\'S', 'WALMART', 'COSTCO', 'WHOLE FOODS', 'TRADER JOE'],
    'Merchandise':         ['AMAZON', 'TARGET', 'BEST BUY', 'EBAY'],
    'Personal Care':       ['SALON', 'SPA', 'GREAT CLIPS', 'ULTA'],
    'Pet':                 ['PETCO', 'PETSMART', 'CHEWY', 'BANFIELD', 'VET'],
    'Professional Svcs':   ['CLEANING', 'LANDSCAPING', 'HANDYMAN'],
    'Subscriptions':       ['NETFLIX', 'SPOTIFY', 'APPLE.COM', 'GOOGLE ONE'],
    'Travel/Lodging':      ['MARRIOTT', 'HILTON', 'AIRBNB', 'DELTA', 'UNITED', 'SOUTHWEST'],
    'Utilities':           ['APS', 'SRP', 'WATER', 'COX', 'T-MOBILE'],
}
```

Start with the categories that matter to your budget and add keywords as you review transactions landing in `'Other'`.

---

## Requirements

- Python 3.10+
- [Ollama](https://ollama.com) running locally with `qwen3:8b` pulled
- `pip install pandas smolagents litellm requests`

---

## Related

- Medium article: [Here's How to Build Your Personal Private AI Financial Advisor with Your PC](#)
- GitHub: [zeesang/private-ai-financial-advisor](https://github.com/zeesang/private-ai-financial-advisor)
- Built with AI assistance (smolagents + Claude)
