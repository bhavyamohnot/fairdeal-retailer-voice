"""Step 6 - Turn the analysis into a prioritised product backlog (RICE), written to docs/backlog.csv.

    python src/backlog.py

RICE = Reach x Impact x Confidence / Effort
  Reach      % of Fairdeal reviews that complain about the problem this item fixes (from the tags)
  Impact     average severity of those complaints (low 1, medium 2, high 3)
  Confidence 0.8 = Fairdeal has 5+ complaints AND udaan shows the same problem at scale;
             0.5 = only one of the two; 0.3 = weak signal
  Effort     person-weeks - MY ESTIMATE, not data (to be replaced by engineering's estimate)
Each item is written as a user story so it can be imported into Notion / Jira as-is.
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from analyze import load  # noqa: E402

ITEMS = [  # (id, title, user story, topics it fixes, type filter, effort person-weeks, priority note)
    ("B1", "Report a problem on a delivered order",
     "As a kirana owner, I want to report a missing, wrong, damaged or expired item from the order screen with a photo, "
     "so that I don't have to chase customer care to get it fixed.",
     ["order_accuracy", "returns_refunds"], "negative", 3),
    ("B2", "Instant credit for verified missing / short items",
     "As a kirana owner, I want the value of a missing item credited to my Fairdeal wallet within a few hours, "
     "so that I am not out of pocket while a complaint is open.",
     ["order_accuracy"], "negative", 4),
    ("B3", "Live delivery ETA and proactive delay alerts",
     "As a kirana owner, I want to see when my order will arrive and get a WhatsApp alert if it is late, "
     "so that I can plan my shop's stock instead of waiting and calling.",
     ["delivery"], "negative", 4),
    ("B4", "Ticket status and callback promise in the app",
     "As a kirana owner, I want to see the status of my complaint and a promised callback time, "
     "so that I know someone is working on it.",
     ["support_sales"], "negative", 3),
    ("B5", "Return pickup on the next delivery",
     "As a kirana owner, I want damaged or expired goods picked up with my next order, "
     "so that returning stock costs me no extra trip or time.",
     ["returns_refunds"], "negative", 3),
    ("B6", "Count-and-check at handover",
     "As a kirana owner, I want to check the items with the delivery partner and confirm in the app at handover, "
     "so that shortages are caught before the driver leaves.",
     ["order_accuracy", "delivery"], "negative", 2),
    ("B7", "'Notify me when you reach my area' waitlist",
     "As a shop owner outside the delivery area, I want to leave my pincode and be told when Fairdeal starts serving "
     "it, so that I don't download, register and then find out I can't order.",
     ["serviceability"], "any", 1),
    ("B8", "Back-in-stock alerts and suggested substitutes",
     "As a kirana owner, I want a substitute suggestion or an alert when an out-of-stock item returns, "
     "so that I don't lose a sale or switch to another supplier.",
     ["availability"], "negative", 3),
    ("B9", "Reply to every negative Play Store review within 48 hours",
     "As a retailer who left a bad review, I want a reply and a way to get my problem solved, "
     "so that I give Fairdeal another chance.",
     ["*negative_review*"], "review", 1),
]


def main():
    reviews, points = load("gemini-3.5-flash-lite")
    n = reviews.groupby("app").size()
    rows = []
    for bid, title, story, topics, kind, effort in ITEMS:
        stats = {}
        for app in ["Fairdeal", "udaan"]:
            P, R = points[points.app == app], reviews[reviews.app == app]
            if kind == "review":
                hit = R[R.overall_sentiment == "negative"]
                ids, sev = set(hit.review_id), 1.0
            else:
                p = P[P.topic.isin(topics)]
                p = p if kind == "any" else p[p.type == "negative"]
                ids = set(p.review_id)
                sev = p[p.type == "negative"].sev_w.mean() if (p.type == "negative").any() else 1.0
            stats[app] = (len(ids), len(ids) / n[app], sev)
        f_n, f_reach, f_sev = stats["Fairdeal"]
        u_n, u_reach, u_sev = stats["udaan"]
        impact = round(f_sev if f_n >= 3 else u_sev, 1)
        conf = 0.8 if (f_n >= 5 and u_n >= 50) else 0.5 if (f_n >= 5 or u_n >= 50) else 0.3
        score = f_reach * 100 * impact * conf / effort
        rows.append({"id": bid, "item": title, "user_story": story,
                     "fairdeal_reviews": f_n, "reach_pct_fairdeal": round(f_reach * 100, 1),
                     "udaan_reviews": u_n, "reach_pct_udaan": round(u_reach * 100, 1),
                     "impact_1to3": impact, "confidence": conf, "effort_person_weeks_ESTIMATE": effort,
                     "rice_score": round(score, 1)})
    df = pd.DataFrame(rows).sort_values("rice_score", ascending=False)
    df.insert(1, "rank", range(1, len(df) + 1))
    out = ROOT / "docs" / "backlog.csv"
    df.to_csv(out, index=False, encoding="utf-8")
    pd.set_option("display.width", 220)
    print(df.drop(columns=["user_story"]).to_string(index=False))
    print(f"\nsaved {out}")


if __name__ == "__main__":
    main()
