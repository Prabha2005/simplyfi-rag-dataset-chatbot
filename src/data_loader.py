"""Step 1: load the dataset and clean missing / duplicate records."""
from pathlib import Path

import pandas as pd

from src.config import ANSWER_COL, CATEGORY_COL, ID_COL, QUESTION_COL


def load_dataset(path) -> pd.DataFrame:
    """Read a CSV or JSON file into a DataFrame with normalised column names."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    if path.suffix.lower() == ".csv":
        df = pd.read_csv(path)
    elif path.suffix.lower() == ".json":
        df = pd.read_json(path)
    else:
        raise ValueError("Unsupported dataset format. Use .csv or .json")

    df.columns = [str(c).strip().lower() for c in df.columns]
    return df


def clean_dataset(df: pd.DataFrame, question_col: str = QUESTION_COL, answer_col: str = ANSWER_COL):
    """Remove empty and duplicate records. Returns (clean_df, stats)."""
    for col in (question_col, answer_col):
        if col not in df.columns:
            raise ValueError(f"Required column '{col}' not found. Columns: {list(df.columns)}")

    df = df.copy()
    stats = {"rows_loaded": len(df)}

    # Keep a stable reference to the original record.
    if ID_COL not in df.columns:
        df[ID_COL] = range(1, len(df) + 1)
    if CATEGORY_COL not in df.columns:
        df[CATEGORY_COL] = "General"
    df[CATEGORY_COL] = df[CATEGORY_COL].fillna("General").astype(str).str.strip()

    # Normalise whitespace, treat blanks as missing.
    for col in (question_col, answer_col):
        df[col] = df[col].astype("string").str.replace(r"\s+", " ", regex=True).str.strip()
        df[col] = df[col].replace("", pd.NA)

    before = len(df)
    df = df.dropna(subset=[question_col, answer_col])
    stats["missing_removed"] = before - len(df)

    for col in (question_col, answer_col):
        df[col] = df[col].astype(str)

    # Case-insensitive duplicate detection on question + answer.
    key = df[question_col].str.lower() + "||" + df[answer_col].str.lower()
    before = len(df)
    df = df[~key.duplicated(keep="first")]
    stats["duplicates_removed"] = before - len(df)

    df = df.reset_index(drop=True)
    stats["rows_final"] = len(df)
    return df, stats
