"""Step 3 - Tag: an LLM splits each review into points (topic + type + evidence quote), then gives the
review an overall sentiment, churn signal, switching target and an English translation
(aspect-based sentiment analysis, Hindi/Hinglish aware).

    python src/tag.py                                   # all clean reviews, Gemini 3.5 Flash-Lite
    python src/tag.py --model gemini-3.8-flash          # another model

Reviews are sent 20 per request; the answer comes back as structured JSON validated by Pydantic, so the
code never parses free text. Results are appended to data/tags_<model>.jsonl, which makes the run
resumable: re-running skips reviews already tagged (useful when a free-tier limit stops a run halfway).
The key lives in the project's .env file: GEMINI_API_KEY (free tier, $0).
"""
import argparse
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Literal

import pandas as pd
from dotenv import load_dotenv
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).parent))
from taxonomy import OVERALL, POINT_TYPES, SEVERITY, TOPICS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
BATCH = 20
MODEL = "gemini-3.5-flash-lite"


class Point(BaseModel):
    # field order matters: the model writes the evidence BEFORE deciding topic and type
    quote: str  # exact words from the review (original language and spelling)
    quote_en: str  # the same words in plain English
    topic: Literal[tuple(TOPICS)]
    type: Literal[tuple(POINT_TYPES)]
    severity: Literal[tuple(SEVERITY)]  # "none" unless type is negative


class ReviewTag(BaseModel):
    id: int
    text_en: str  # the whole review in plain English (same as the original if already English)
    points: list[Point]  # as many as the review contains
    churn_signal: bool  # says they stopped ordering, uninstalled, or are switching
    switching_to: str  # app, distributor or market named as the replacement, or "" if none
    overall_sentiment: Literal[tuple(OVERALL)]  # judged last, from the whole text + stars
    summary: str  # the core point in under 15 English words


class TagBatch(BaseModel):
    tags: list[ReviewTag]


def _bullets(d):
    return "\n".join(f"- {k}: {v}" for k, v in d.items())


SYSTEM = f"""You analyse Google Play reviews of B2B ordering apps used by kirana (small grocery) shop owners in
India to buy stock for their shops (apps like Fairdeal and udaan). The reviewer is a retailer, not a
household shopper. Reviews may be in English, Hindi (Devanagari) or Hinglish (Hindi in Latin letters, often
with spelling mistakes): read all of them. Use aspect-based sentiment analysis: split every review into
separate points, and give each point a topic and a type.

Work through each review in this order:
1. Read the whole review. Note the app and the star rating, but the TEXT decides; stars are only context.
2. text_en: translate the whole review into plain, natural English (fix obvious spelling; keep the meaning;
   if it is already English, copy it with light spelling fixes).
3. Split the review into its separate points: every distinct opinion, complaint, request, question or
   statement about the app or the company. A review may have one point or many.
4. For each point, in this order:
   a. quote: copy the exact words it is based on, in the original language and spelling (up to ~12 words).
   b. quote_en: the same words in plain English.
   c. topic: the one topic it is about (list below). Use a specific topic when the point names one
      (delivery, rates, stock, payment...). General praise or criticism of the app or company ("best app for
      shop", "good service", "nice platform") is "overall". Use "other" only for spam, personal messages or
      unclear text.
   d. type: positive, negative, neutral or request.
   e. severity: for negative points, how much it hurts the shop; for every other type use "none".
   If the same topic comes up twice with the same type, keep only one point for it.
5. churn_signal: true only if the retailer says they stopped ordering, uninstalled, will not order again, or
   are switching. switching_to: the app, distributor or market they name as the replacement, else "".
6. overall_sentiment: judge the review as a whole from the text AND the stars (rules below).
7. summary: the core message in under 15 plain English words.

Topics:
{_bullets(TOPICS)}

Point types:
{_bullets(POINT_TYPES)}

Severity (negative points only):
{_bullets(SEVERITY)}

Overall sentiment:
{_bullets(OVERALL)}
If the text and the stars disagree (e.g. 5 stars but only complaints, or 1 star with "best app"), trust the text.

Tricky cases:
- "Rate is good" / "rates are cheaper than market" is pricing, positive.
- "All SKUs good" / "all items available" is availability, positive.
- "Delivery on time" / "stock on time" is delivery, positive.
- A retailer asking the company to call them, or asking for service in their area, is a request
  (serviceability or support_sales, whichever fits).
- Phone numbers, names or messages addressed to a person are "other" unless they contain a point.
- Sarcasm ("great service, 10 days and no delivery") is negative.

Return one tag per review id."""


class Gemini:
    def __init__(self, model):
        from google import genai
        self.model = model
        self.client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

    def call(self, prompt):
        from google.genai import types
        resp = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM,
                response_mime_type="application/json",
                response_schema=TagBatch,
                thinking_config=types.ThinkingConfig(thinking_level="LOW") if self.model.startswith("gemini-3") else None,
            ),
        )
        u = resp.usage_metadata
        return resp.parsed, u.prompt_token_count or 0, (u.candidates_token_count or 0) + (u.thoughts_token_count or 0)

    def wait_seconds(self, err):
        """How long to wait before retrying, or None if retrying won't help.
        429 = free-tier speed limit; 503 = Google's servers are busy (temporary)."""
        code = getattr(err, "code", None)
        if code == 503:
            return 30
        if code != 429:
            return None
        m = re.search(r"retry in ([\d.]+)s|retryDelay['\"]?:\s*['\"]?(\d+)", str(err))
        return float(next(g for g in m.groups() if g)) + 2 if m else 30


def tag_batch(provider, rows, max_waits=6):
    body = "\n".join(
        f'<review id="{r.row_id}" app="{r.app}" stars="{r.rating}">{r.text}</review>' for r in rows.itertuples()
    )
    prompt = f"Tag these {len(rows)} reviews.\n\n{body}"
    for _ in range(max_waits):
        try:
            parsed, tin, tout = provider.call(prompt)
            break
        except Exception as e:
            wait = provider.wait_seconds(e)
            if wait is None:
                raise
            print(f"  free tier busy or limited, waiting {wait:.0f}s...")
            time.sleep(wait)
    else:
        raise RuntimeError("still rate-limited (daily cap?) - re-run later to continue")
    if parsed is None:
        raise RuntimeError("model returned no parsable JSON")
    wanted = set(rows.row_id)
    return [t for t in parsed.tags if t.id in wanted], tin, tout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=MODEL)
    ap.add_argument("--workers", type=int, default=3, help="parallel requests")
    ap.add_argument("--limit", type=int, default=0, help="tag only the first N reviews (for a test run)")
    args = ap.parse_args()

    load_dotenv(ROOT / ".env")
    provider = Gemini(args.model)
    df = pd.read_csv(DATA / "clean_reviews.csv").reset_index(drop=True).assign(row_id=lambda d: d.index)
    out = DATA / f"tags_{args.model}.jsonl"
    done = set()
    if out.exists():
        done = {json.loads(line)["review_id"] for line in out.read_text(encoding="utf-8").splitlines()}
    todo = df[~df.review_id.isin(done)]
    if args.limit:
        todo = todo.head(args.limit)
    chunks = [todo.iloc[i:i + BATCH] for i in range(0, len(todo), BATCH)]
    print(f"{args.model}: {len(todo)} reviews to tag in {len(chunks)} requests ({len(done)} already done)")

    tok_in = tok_out = tagged = failed = 0
    with ThreadPoolExecutor(args.workers) as pool, out.open("a", encoding="utf-8") as f:
        futures = {pool.submit(tag_batch, provider, c): c for c in chunks}
        for fut in as_completed(futures):
            rows = futures[fut].set_index("row_id")
            try:
                tags, i, o = fut.result()
            except Exception as e:  # one failed request shouldn't kill the run; re-run picks it up
                failed += 1
                print(f"  request failed ({type(e).__name__}: {str(e)[:200]})")
                continue
            tok_in, tok_out = tok_in + i, tok_out + o
            for t in tags:
                rec = {"review_id": rows.loc[t.id, "review_id"], **t.model_dump(exclude={"id"})}
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            f.flush()
            tagged += len(tags)
            print(f"  tagged {tagged}/{len(todo)}")

    print(f"done: {tagged} tagged, {failed} failed requests | tokens in {tok_in:,} out {tok_out:,} | cost $0 (free tier)")
    if failed or tagged < len(todo):
        print("some reviews are not tagged yet - just run the same command again to finish them")


if __name__ == "__main__":
    main()
