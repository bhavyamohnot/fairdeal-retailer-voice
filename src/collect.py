"""Step 1 - Collect: pull Google Play reviews of each app and save them raw.

    python src/collect.py

Kirana owners write in English, Hindi and Hinglish (Hindi in Latin letters), so reviews are pulled
in both the English and the Hindi listing and de-duplicated on the review id.
Window: from March 2024 (Fairdeal's first review) for both apps, so they are compared over the same period.
Output: data/raw_reviews.csv (one row per review, untouched text).
"""
from datetime import datetime
from pathlib import Path

import pandas as pd
from google_play_scraper import Sort, reviews

APPS = {"fairdeal.market.fairsight": "Fairdeal", "com.udaan.android": "udaan"}
SINCE = datetime(2024, 3, 1)
LANGS = ("en", "hi")
MAX_PER_APP = 8000
OUT = Path(__file__).resolve().parent.parent / "data" / "raw_reviews.csv"


def pull(app_id: str, lang: str) -> list[dict]:
    """Page through newest reviews until we pass the cutoff date or hit the cap."""
    rows, token = [], None
    while len(rows) < MAX_PER_APP:
        batch, token = reviews(app_id, lang=lang, country="in", sort=Sort.NEWEST,
                               count=200, continuation_token=token)
        if not batch:
            break
        rows += [r for r in batch if r["at"] >= SINCE]
        if batch[-1]["at"] < SINCE or token is None:
            break
    return rows


def main():
    frames = []
    for app_id, name in APPS.items():
        by_id = {}
        for lang in LANGS:
            rows = pull(app_id, lang)
            new = sum(r["reviewId"] not in by_id for r in rows)
            by_id.update({r["reviewId"]: r for r in rows})
            print(f"{name} [{lang}]: {len(rows)} reviews, {new} new")
        df = pd.DataFrame([{
            "review_id": r["reviewId"],
            "app": name,
            "date": r["at"].date().isoformat(),
            "rating": r["score"],
            "text": r["content"] or "",
            "thumbs_up": r["thumbsUpCount"],
            "app_version": r.get("reviewCreatedVersion") or "",
            "company_replied": bool(r.get("replyContent")),
        } for r in by_id.values()])
        print(f"{name}: {len(df)} unique reviews from {df['date'].min()} to {df['date'].max()}")
        frames.append(df)
    out = pd.concat(frames).drop_duplicates("review_id")
    OUT.parent.mkdir(exist_ok=True)
    out.to_csv(OUT, index=False, encoding="utf-8")
    print(f"saved {len(out)} rows -> {OUT}")


if __name__ == "__main__":
    main()
