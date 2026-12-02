"""Review history saved to a local CSV file (data/reviews.csv)."""
import os
import pandas as pd

PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "reviews.csv")
COLUMNS = ["timestamp", "reviewer", "patient_name", "diagnosis", "prescription_medicines",
           "discharge_medicines", "flags_total", "flags_high", "missing_items", "flags_summary",
           "missing_summary", "status", "notes", "understanding_score"]


def save_review(record):
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    row = pd.DataFrame([{c: record.get(c, "") for c in COLUMNS}])
    row.to_csv(PATH, mode="a", header=not os.path.exists(PATH), index=False)


def load_reviews():
    if not os.path.exists(PATH):
        return pd.DataFrame(columns=COLUMNS)
    return pd.read_csv(PATH).fillna("")
