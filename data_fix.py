# -*- coding: utf-8 -*-
"""
Created on Wed Nov 18 15:55:40 2026

@author: zeren
"""

import pandas as pd
import re
import glob

# checking and savings account
# input_path_sav = r"C:\projects\\code-agent\\savings_account.csv"
# output_path_sav = r"C:\projects\\code-agent\\savings_account_clean.csv"

# input_path_chk = r"C:\projects\\code-agent\\checking_account.csv"
# output_path_chk = r"C:\projects\\code-agent\\checking_account_clean.csv"

# df_sav = pd.read_csv(input_path_sav)
# df_chk = pd.read_csv(input_path_chk)

# # preview
# #print(df.head())
# #print(df.columns.tolist())

# # function to fix format
# def fix_amount(val):
#     val = str(val).strip()
#     # remove $, commas, spaces
#     val = re.sub(r'[$,\s]', '', val)
#     # handle prefixes (-ve) and (+ve)
#     # Parenthesis format: (21.65) → -21.65
#     if val.startswith('(') and val.endswith(')'):
#         return -float(val[1:-1])
    
#     if val.startswith('+'):
#         return float(val[1:])
#     elif val.startswith('-'):
#         return -float(val[1:])
#     try:
#         return float(val)
#     except:
#         return None
    
# df_sav['AMOUNT']=df_sav['AMOUNT'].apply(fix_amount)
# df_chk['AMOUNT']=df_chk['AMOUNT'].apply(fix_amount)

# # Remove credit card payment transfers (not real expenses)
# df_sav = df_sav[~df_sav['DESCRIPTION'].str.contains('CAPITAL ONE MOBILE PMT', case=False, na=False)]
# # Remove credit card payment transfers (not real expenses)
# df_chk = df_chk[~df_chk['DESCRIPTION'].str.contains('CAPITAL ONE MOBILE PMT', case=False, na=False)]


# #print(df.head())
# #print(df.dtypes)

# df_sav.to_csv(output_path_sav, index=False)
# df_chk.to_csv(output_path_chk, index=False)

# print(f"\nSaved to {output_path_sav}")
# print(f"\nSaved to {output_path_chk}")

# load debit chekcing and savings transactions.
df_bank = pd.read_csv(r"C:/projects/code-agent/bank_statements_all_clean.csv")

##########
# credit cards
df_raw_cc1 = pd.read_csv(r"C:/projects/code-agent/cc_1.csv")
df_raw_cc2 = pd.read_csv(r"C:/projects/code-agent/cc_2.csv")
#print(df_cc1.head())

def clean_credit_card(df):
    df = df.copy()
    
    # remove rows where Credit column is blank, Nan or None
    df = df.dropna(subset=["Debit"])

    # drop the credit column since we only care about spending.
    df = df.drop(columns=['Credit'])

    # drop the transactions posted column
    df = df.drop(columns=['Posted Date'])
      
    # Standardize column names to match other files
    # Column names from debit accounts file. Account Type, DATE, DESCRIPTION, CATEGORY, AMOUNT

    df = df.rename(columns={
    'Transaction Date': 'DATE',
    'Card No.' : 'Account Type',
    'Description': 'DESCRIPTION',
    'Category': 'CATEGORY',
    'Debit': 'AMOUNT'
    })
    
    # Standardize column order
    df = df[['Account Type', 'DATE', 'DESCRIPTION', 'CATEGORY', 'AMOUNT']]

    # Force all the values in Amount column to negative to represent spending (negative)
    df["AMOUNT"] = -df["AMOUNT"].abs()

        
    return df


# Call once per card
df_cc1 = clean_credit_card(df_raw_cc1)
df_cc2 = clean_credit_card(df_raw_cc2)

# combine transactions into one

transactions = pd.concat([df_bank, df_cc1, df_cc2], ignore_index=True)

# clean
transactions = transactions.dropna(subset=['AMOUNT'])
#transactions['DATE'] = pd.to_datetime(transactions['DATE'])
transactions['DATE'] = pd.to_datetime(transactions['DATE'], format='mixed')
# sort the transactions by date
transactions = transactions.sort_values('DATE').reset_index(drop=True)
print(transactions.head())
print(f"\nTotal transactions: {len(transactions)}")
print(f"Date range: {transactions['DATE'].min()} to {transactions['DATE'].max()}")

transactions.to_csv(r"C:\projects\\code-agent\\transactions_combined.csv", index=False)
print("\nSaved to transactions_combined.csv")


