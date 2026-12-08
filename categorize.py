import pandas as pd
import ast

# Load rules
with open('C:/projects/code-agent/rules_trimmed.txt', 'r', encoding='utf-8') as f:
    content = f.read()

start = content.index('{')
rules = ast.literal_eval(content[start:])

# Load transactions
df = pd.read_csv('C:/projects/code-agent/transactions_combined.csv')

# Categorize
def categorize(description):
    if pd.isna(description):
        return 'Other'
    desc = str(description).upper()
    for category, keywords in rules.items():
        for keyword in keywords:
            if str(keyword).upper() in desc:
                return category
    return 'Other'

df['CAT'] = df['DESCRIPTION'].apply(categorize)

# Output
print(df['CAT'].value_counts().to_string())
print(f"\nTotal rows: {len(df)}")
print(f"Categorized: {len(df[df['CAT'] != 'Other'])}")
print(f"Other: {len(df[df['CAT'] == 'Other'])}")

df.to_csv('C:/projects/code-agent/transactions_categorized.csv', index=False)
print("\nSaved to transactions_categorized.csv")