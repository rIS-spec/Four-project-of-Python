"""
matcher.py
Functions to load medicines DB and fuzzy-match medicine names using rapidfuzz.
"""

import pandas as pd
from rapidfuzz import fuzz, process

def load_medicine_db(csv_path="medicines.csv"):
    df = pd.read_csv(csv_path)
    # ensure a 'name' column
    if 'name' not in df.columns:
        raise ValueError("medicines.csv must contain a 'name' column")
    df['name'] = df['name'].astype(str)
    return df

def match_medicines(query_line: str, meds_df: pd.DataFrame, top_n: int = 3):
    """
    Matches a query line against the medicines DB, returns list of dicts {name, score, id (if present)}
    """
    # Use rapidfuzz process.extract
    choices = meds_df['name'].tolist()
    # process.extract returns tuples (choice, score, idx)
    # We use token_set_ratio for more robust matching
    matches = process.extract(
        query_line, choices,
        scorer=fuzz.token_set_ratio,
        limit=top_n
    )
    results = []
    for name, score, idx in matches:
        row = meds_df.iloc[idx].to_dict()
        results.append({
            "name": name,
            "score": int(score),
            "id": row.get('id', '')
        })
    return results
