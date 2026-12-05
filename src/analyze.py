"""Step 4 - Analyse: turn the tagged kirana-retailer reviews into answers a product team can act on.

    python src/analyze.py                         # uses the Flash-Lite tags
    python src/analyze.py --model gemini-3.8-flash

Outputs (data/analysis/):
  summary.csv        per app: reviews, stars, sentiment, saying they're leaving, company reply rate
  benchmark.csv      Fairdeal vs udaan, topic by topic: % of reviews praising / complaining, net sentiment
  journey.csv        complaints and praise at each stage of the retailer's ordering journey
  topic_map.csv      every app x topic: how many reviews praise it, complain about it, ask for something
  fix_first.csv      complaints ranked by impact score (volume x severity), with churn share and top quotes
  requests.csv       what users ask for, by topic, with example quotes
  switching.csv      which competitors users say they are moving to
  monthly.csv        complaints per topic per month (to spot when a problem started)

Counting rule: a review counts once per topic+type, even if it mentions it twice.
"""
import argparse
import json
from pathlib import Path

import sys

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from taxonomy import JOURNEY  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = DATA / "analysis"
SEV_WEIGHT = {"low": 1, "medium": 2, "high": 3}  # how much a complaint hurts the shop
STAGE = {t: stage for stage, topics in JOURNEY.items() for t in topics}


def load(model):
    reviews = pd.read_csv(DATA / "clean_reviews.csv", parse_dates=["date"])
    tags = [json.loads(x) for x in (DATA / f"tags_{model}.jsonl").open(encoding="utf-8")]
    review_tags = pd.DataFrame([{k: v for k, v in t.items() if k != "points"} for t in tags])
    reviews = reviews.merge(review_tags, on="review_id", how="inner")
    points = pd.DataFrame([{"review_id": t["review_id"], **p} for t in tags for p in t["points"]])
    points = points.merge(reviews[["review_id", "app", "date", "rating", "thumbs_up", "churn_signal", "text", "text_en"]],
                          on="review_id")
    # one row per review x topic x type (dedupe repeats), keeping the most severe version
    points["sev_w"] = points.severity.map(SEV_WEIGHT).fillna(0)
    points = points.sort_values("sev_w", ascending=False).drop_duplicates(["review_id", "topic", "type"])
    return reviews, points


def topic_map(reviews, points):
    n = reviews.groupby("app").size()
    t = points.pivot_table(index=["app", "topic"], columns="type", values="review_id", aggfunc="count", fill_value=0)
    t = t.reindex(columns=["positive", "negative", "neutral", "request"], fill_value=0).reset_index()
    t["reviews_in_app"] = t.app.map(n)
    t["mention_pct"] = (t[["positive", "negative", "neutral", "request"]].sum(axis=1) / t.reviews_in_app).round(3)
    # net sentiment: +100 = everyone who has an opinion on this topic loves it, -100 = everyone hates it
    opin = t.positive + t.negative
    t["net_sentiment"] = ((t.positive - t.negative) / opin.where(opin > 0) * 100).round(0)
    return t.sort_values(["app", "negative"], ascending=[True, False])


def top_quotes(df, k=3):
    best = df.sort_values(["thumbs_up", "sev_w"], ascending=False).head(k)
    return " | ".join(f'"{q}" ({int(u)} likes)' for q, u in zip(best.quote_en, best.thumbs_up))


def fix_first(reviews, points):
    n = reviews.groupby("app").size()
    neg = points[(points.type == "negative") & (~points.topic.isin(["overall", "other"]))]
    rows = []
    for (app, topic), g in neg.groupby(["app", "topic"]):
        rows.append({
            "app": app, "topic": topic,
            "complaints": len(g),
            "pct_of_reviews": round(len(g) / n[app], 3),
            "high_severity_pct": round((g.severity == "high").mean(), 2),
            # impact = how many complain x how badly it hurts (low 1, medium 2, high 3)
            "impact_score": int(g.sev_w.sum()),
            "churn_pct": round(g.churn_signal.mean(), 2),  # of these complainers, how many say they're leaving
            "avg_stars": round(g.rating.mean(), 2),
            "likes_on_reviews": int(g.thumbs_up.sum()),  # other users agreeing
            "top_quotes": top_quotes(g),
        })
    f = pd.DataFrame(rows).sort_values(["app", "impact_score"], ascending=[True, False])
    f.insert(2, "rank", f.groupby("app").impact_score.rank(ascending=False, method="first").astype(int))
    return f


def requests(points):
    r = points[points.type == "request"]
    return (r.groupby(["app", "topic"])
             .apply(lambda g: pd.Series({"requests": len(g), "examples": top_quotes(g, 4)}), include_groups=False)
             .reset_index().sort_values(["app", "requests"], ascending=[True, False]))


SWITCH_NAMES = {"udaan": "udaan", "fairdeal": "Fairdeal", "fairdeal market": "Fairdeal", "jumbotail": "Jumbotail",
                "jiomart": "JioMart", "jio mart": "JioMart", "jiomart partner": "JioMart", "metro": "Metro",
                "flipkart wholesale": "Flipkart Wholesale", "best price": "Flipkart Wholesale",
                "kirana club": "Kirana Club", "dealshare": "DealShare", "blinkit": "Blinkit", "zepto": "Zepto",
                "local market": "Local market / distributor", "local distributor": "Local market / distributor",
                "distributor": "Local market / distributor", "wholesale market": "Local market / distributor",
                "market": "Local market / distributor", "offline market": "Local market / distributor",
                "offline store": "Local market / distributor", "local wholesalers": "Local market / distributor",
                "local wholesaler": "Local market / distributor", "wholesaler": "Local market / distributor",
                "jumbo tail": "Jumbotail", "deodap and india mart": "IndiaMART / DeoDap", "indiamart": "IndiaMART"}

VAGUE = {"another app", "alternative", "other apps", "another", "other", "competitor", "other app",
         "something else", "competitors", "another one", "elsewhere", "another platform", "other platform", "other platforms"}


def switching(reviews):
    s = reviews[reviews.switching_to.fillna("").str.strip() != ""].copy()
    s["to"] = s.switching_to.str.strip().str.lower()
    s = s[~s.to.isin(VAGUE)]
    s["to"] = s.to.map(lambda x: SWITCH_NAMES.get(x, x.title()))
    return s.groupby(["app", "to"]).size().rename("reviews").reset_index().sort_values(
        ["app", "reviews"], ascending=[True, False])


def summary(reviews):
    g = reviews.groupby("app")
    return pd.DataFrame({
        "reviews": g.size(),
        "avg_stars": g.rating.mean().round(2),
        "positive_pct": g.overall_sentiment.apply(lambda x: (x == "positive").mean()).round(3),
        "negative_pct": g.overall_sentiment.apply(lambda x: (x == "negative").mean()).round(3),
        "leaving_pct": g.churn_signal.mean().round(3),
        "reply_rate": g.company_replied.mean().round(3),  # how often the company answers a review
        "first_review": g.date.min().dt.date, "last_review": g.date.max().dt.date,
    }).reset_index()


def benchmark(reviews, points):
    """Fairdeal vs udaan per topic, as % of each app's reviews (apps have very different review counts)."""
    n = reviews.groupby("app").size()
    p = points[~points.topic.isin(["other"])]
    t = p.pivot_table(index="topic", columns=["app", "type"], values="review_id", aggfunc="count", fill_value=0)
    rows = []
    for topic in t.index:
        row = {"topic": topic, "stage": STAGE.get(topic, "-")}
        for app in n.index:
            pos = t.get((app, "positive"), pd.Series(0, index=t.index))[topic]
            neg = t.get((app, "negative"), pd.Series(0, index=t.index))[topic]
            row[f"{app}_praise_pct"] = round(pos / n[app], 3)
            row[f"{app}_complaint_pct"] = round(neg / n[app], 3)
            row[f"{app}_net"] = round((pos - neg) / (pos + neg) * 100) if pos + neg else None
        rows.append(row)
    return pd.DataFrame(rows)


def journey(reviews, points):
    n = reviews.groupby("app").size()
    p = points[points.topic.isin(STAGE)].assign(stage=lambda d: d.topic.map(STAGE))
    rows = []
    for (app, stage), g in p.groupby(["app", "stage"]):
        neg = g[g.type == "negative"]
        rows.append({"app": app, "stage": stage,
                     "complaints": neg.review_id.nunique(), "complaint_pct": round(neg.review_id.nunique() / n[app], 3),
                     "praise": g[g.type == "positive"].review_id.nunique(),
                     "high_severity": int((neg.severity == "high").sum()),
                     "top_complaint": top_quotes(neg, 1), "top_praise": top_quotes(g[g.type == "positive"], 1)})
    return pd.DataFrame(rows).sort_values(["app", "stage"])


def monthly(points):
    neg = points[points.type == "negative"].copy()
    neg["month"] = neg.date.dt.to_period("M").astype(str)
    return neg.pivot_table(index=["app", "month"], columns="topic", values="review_id", aggfunc="count",
                           fill_value=0).reset_index()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gemini-3.5-flash-lite")
    args = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    reviews, points = load(args.model)

    tm, ff, rq, sw, mo = topic_map(reviews, points), fix_first(reviews, points), requests(points), \
        switching(reviews), monthly(points)
    sm, bm, jr = summary(reviews), benchmark(reviews, points), journey(reviews, points)
    for name, df in [("topic_map", tm), ("fix_first", ff), ("requests", rq), ("switching", sw), ("monthly", mo),
                     ("summary", sm), ("benchmark", bm), ("journey", jr)]:
        df.to_csv(OUT / f"{name}.csv", index=False)

    pd.set_option("display.width", 200, "display.max_colwidth", 90)
    print(sm.to_string(index=False))
    print("\nJourney (complaints as % of reviews):")
    print(jr.pivot(index="stage", columns="app", values="complaint_pct").to_string())
    for app, g in reviews.groupby("app"):
        print(f"\n=== {app}: {len(g):,} reviews | avg {g.rating.mean():.2f} stars | "
              f"saying they're leaving: {g.churn_signal.mean():.0%}")
        print("overall sentiment:", (g.overall_sentiment.value_counts(normalize=True).round(2) * 100)
              .astype(int).astype(str).add("%").to_dict())
        print("\nHow users feel about each topic (reviews):")
        print(tm[tm.app == app][["topic", "positive", "negative", "request", "mention_pct", "net_sentiment"]]
              .to_string(index=False))
        print("\nFix first (impact = complaints x severity):")
        print(ff[ff.app == app].head(6)[["rank", "topic", "complaints", "pct_of_reviews", "high_severity_pct",
                                         "impact_score", "churn_pct", "avg_stars"]].to_string(index=False))
        print("\nTop requests:")
        print(rq[rq.app == app].head(5)[["topic", "requests", "examples"]].to_string(index=False))
        print("\nSwitching to:", dict(zip(*sw[sw.app == app].head(8)[["to", "reviews"]].T.values)))
    print(f"\nCSVs written to {OUT}")


if __name__ == "__main__":
    main()
