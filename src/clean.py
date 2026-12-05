"""Step 2 - Clean: keep reviews with enough signal to analyse.

    python src/clean.py

Rules (each one is printed with how many rows it removed):
  1. drop exact duplicate texts per app (copy-paste spam)
  2. drop reviews under 3 words ("good", "nice app") - no topic to extract
Unlike the Notion project, Hindi and Hinglish reviews are KEPT: the LLM tagger reads them and adds an
English translation. A `script` column records latin / devanagari / mixed for the dashboard.
Output: data/clean_reviews.csv
"""
from pathlib import Path

import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
MIN_WORDS = 3


def script(text: str) -> str:
    """Which alphabet the review is written in (Hinglish counts as latin)."""
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return "latin"
    deva = sum("ऀ" <= c <= "ॿ" for c in letters) / len(letters)
    return "devanagari" if deva > 0.8 else "mixed" if deva > 0.1 else "latin"


def main():
    df = pd.read_csv(DATA / "raw_reviews.csv").fillna({"text": "", "app_version": ""})
    df["text"] = df["text"].str.strip()
    print(f"start: {len(df)}  ->  {df.groupby('app').size().to_dict()}")

    steps = [
        ("duplicate text", lambda d: ~d.duplicated(["app", "text"])),
        (f"under {MIN_WORDS} words", lambda d: d["text"].str.split().str.len() >= MIN_WORDS),
    ]
    for label, keep in steps:
        before = len(df)
        df = df[keep(df)]
        print(f"  - {label}: removed {before - len(df)}")

    df = df.assign(words=df["text"].str.split().str.len(), script=df["text"].map(script)).sort_values(["app", "date"])
    df.to_csv(DATA / "clean_reviews.csv", index=False, encoding="utf-8")
    print(f"kept: {len(df)}  ->  {df.groupby('app').size().to_dict()}")
    print("script:", df.groupby(["app", "script"]).size().to_dict())


if __name__ == "__main__":
    main()
