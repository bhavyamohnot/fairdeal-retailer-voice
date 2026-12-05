"""Kirana Voice - what kirana retailers say about Fairdeal vs udaan (public dashboard).

    streamlit run app.py

Reads only files already in the repo (tags + analysis CSVs), so it needs no API key and costs nothing.
The "Ask the reviews" tab is the only part that calls an AI model (see src/rag.py).
"""
import json
import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from analyze import load  # noqa: E402
from taxonomy import JOURNEY  # noqa: E402

DATA, AN = ROOT / "data", ROOT / "data" / "analysis"
MODEL = "gemini-3.5-flash-lite"
APPS = ["Fairdeal", "udaan"]

# reference palette (validated): apps = categorical slots 1-2; praise/complaint = diverging blue <-> red
APP_COLORS = {"Fairdeal": "#2a78d6", "udaan": "#eb6834"}
POS, NEG = "#2a78d6", "#e34948"
LABEL = {
    "delivery": "Delivery speed & reliability", "order_accuracy": "Wrong / missing / damaged items",
    "availability": "Stock & product range", "pricing": "Prices & margins", "offers": "Schemes & discounts",
    "payments_credit": "Payments & credit", "returns_refunds": "Returns & refunds",
    "serviceability": "Area served & onboarding", "app_experience": "App & ordering flow",
    "support_sales": "Support & sales team", "overall": "General opinion", "other": "Other",
}

st.set_page_config(page_title="Kirana Voice: Fairdeal vs udaan", page_icon="🛒", layout="wide")


@st.cache_data
def get_data():
    reviews, points = load(MODEL)
    csv = {n: pd.read_csv(AN / f"{n}.csv") for n in
           ["topic_map", "fix_first", "requests", "switching", "summary", "benchmark", "journey"]}
    return reviews, points, csv


reviews, points, CSV = get_data()
topic_map, fix_first, requests_df, switching = CSV["topic_map"], CSV["fix_first"], CSV["requests"], CSV["switching"]
summary, benchmark, journey = CSV["summary"].set_index("app"), CSV["benchmark"], CSV["journey"]
for df in (topic_map, fix_first, requests_df, benchmark):
    df["Topic"] = df.topic.map(LABEL)
points["Topic"] = points.topic.map(LABEL)


def ax(title=None, **kw):
    """Recessive axis: muted ticks and titles. Category labels pass labelColor=None to keep the theme's text ink."""
    style = {"grid": False, "domainColor": "#c3c2b7", "tickColor": "#c3c2b7", "labelColor": "#898781",
             "titleColor": "#898781", "tickCount": 6, "labelOverlap": True} | kw
    return alt.Axis(title=title, **{k: v for k, v in style.items() if v is not None})


def quote_md(x):
    """English quote, with the original underneath when the retailer wrote in Hindi/Hinglish."""
    orig = "" if x.quote.strip().lower() == x.quote_en.strip().lower() else f"  \n*Original: {x.quote}*"
    return f"> {x.quote_en}{orig}"


# ----------------------------------------------------------------- header
st.title("Kirana Voice: what retailers say about Fairdeal vs udaan")
st.markdown(
    f"**{len(reviews):,} Google Play reviews** written by kirana shop owners about **Fairdeal** and the market leader "
    f"**udaan** ({reviews.date.min():%b %Y} – {reviews.date.max():%b %Y}), in English, Hindi and Hinglish. An LLM "
    "splits each review into points (topic + praise / complaint / request + the exact quote, translated), then "
    "the points are ranked into what to fix first and mapped onto the retailer's ordering journey.")

app = st.segmented_control("App", APPS, default="Fairdeal", label_visibility="collapsed") or "Fairdeal"
other = [a for a in APPS if a != app][0]
R, P = reviews[reviews.app == app], points[points.app == app]
S = summary.loc[app]

tabs = st.tabs(["Overview", "Ordering journey", "What retailers love & hate", "Fix first", "Requests & switching",
                "Trends", "Ask the reviews", "Explore quotes", "How it was built"])

# ----------------------------------------------------------------- overview
with tabs[0]:
    c = st.columns(5)
    c[0].metric("Reviews analysed", f"{len(R):,}")
    c[1].metric("Average stars", f"{R.rating.mean():.2f} ★")
    c[2].metric("Positive overall", f"{(R.overall_sentiment == 'positive').mean():.0%}")
    c[3].metric("Say they stopped / are leaving", f"{R.churn_signal.mean():.0%}")
    c[4].metric("Company replies to reviews", f"{S.reply_rate:.0%}")
    if app == "Fairdeal":
        st.caption(f"Fairdeal is young: {len(R)} written reviews (3+ words) since {R.date.min():%b %Y}, "
                   "so its numbers are directional. udaan has far more reviews over the same period.")

    st.subheader("In one line")
    b = benchmark.set_index("topic")
    opin = topic_map[(topic_map.app == app) & ~topic_map.topic.isin(["overall", "other"])].copy()
    opin["opinions"] = opin.positive + opin.negative
    strong = opin[opin.positive > 0].sort_values("positive", ascending=False)
    best = strong.iloc[0] if len(strong) else None
    top = fix_first[fix_first.app == app].iloc[0]
    if best is not None and best.topic == top.topic:
        st.markdown(
            f"**{app}**: {(R.overall_sentiment == 'positive').mean():.0%} of reviews are positive overall. "
            f"**{top.Topic}** is both what retailers praise most ({int(best.positive)} reviews) **and** the #1 problem "
            f"by impact ({int(top.complaints)} complaints, {top.high_severity_pct:.0%} high severity): it is the promise "
            "they buy, so when it breaks it hurts most.")
    else:
        st.markdown(
            f"**{app}**: {(R.overall_sentiment == 'positive').mean():.0%} of reviews are positive overall"
            + (f"; retailers praise **{best.Topic.lower()}** most ({int(best.positive)} reviews)" if best is not None else "")
            + f". The #1 problem by impact is **{top.Topic.lower()}** ({int(top.complaints)} complaints, "
            f"{top.pct_of_reviews:.0%} of reviews, {top.high_severity_pct:.0%} high severity).")

    st.subheader("Overall sentiment, both apps")
    s = reviews.groupby("app").overall_sentiment.value_counts(normalize=True).rename("share").reset_index()
    order = ["positive", "mixed", "neutral", "negative"]
    s["Sentiment"] = s.overall_sentiment.str.capitalize()
    chart = alt.Chart(s).mark_bar().encode(
        x=alt.X("share:Q", stack="normalize", axis=ax(None, format="%")),
        y=alt.Y("app:N", axis=ax(None, labelColor=None), sort=APPS),
        color=alt.Color("Sentiment:N", sort=[o.capitalize() for o in order],
                        scale=alt.Scale(domain=["Positive", "Mixed", "Neutral", "Negative"],
                                        range=[POS, "#9ec5f4", "#d6d5cf", NEG]),
                        legend=alt.Legend(orient="top", title=None)),
        order=alt.Order("sort_key:Q"),
        tooltip=["app", "Sentiment", alt.Tooltip("share:Q", format=".0%")],
    ).transform_calculate(sort_key=f"indexof({[o.capitalize() for o in order]}, datum.Sentiment)").properties(
        height=alt.Step(40))
    st.altair_chart(chart, width="stretch")

    st.subheader("Fairdeal vs udaan, topic by topic")
    st.caption("Share of each app's reviews that complain about a topic (apps have very different review counts, "
               "so percentages, not counts). Lower is better.")
    bm = benchmark[~benchmark.topic.isin(["overall", "other"])].copy()
    long = pd.concat([bm.assign(app=a, pct=bm[f"{a}_complaint_pct"]) for a in APPS])
    dots = alt.Chart(long).mark_circle(size=140, opacity=1, stroke="white", strokeWidth=2).encode(
        x=alt.X("pct:Q", axis=ax("% of the app's reviews complaining", format="%")),
        y=alt.Y("Topic:N", sort=alt.EncodingSortField("pct", op="max", order="descending"),
                axis=ax(None, labelColor=None, labelLimit=220)),
        color=alt.Color("app:N", scale=alt.Scale(domain=APPS, range=list(APP_COLORS.values())),
                        legend=alt.Legend(orient="top", title=None)),
        tooltip=["app", "Topic", alt.Tooltip("pct:Q", format=".1%", title="% complaining")])
    st.altair_chart(dots.properties(height=alt.Step(32)), width="stretch")

# ----------------------------------------------------------------- journey
with tabs[1]:
    st.markdown("Every topic is placed on the kirana owner's **ordering journey**. Each bar = share of the app's "
                "reviews that complain about that stage, so you can see *where* the experience breaks.")
    jr = journey.copy()
    st.altair_chart(alt.Chart(jr).mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4).encode(
        x=alt.X("complaint_pct:Q", axis=ax("% of reviews complaining", format="%")),
        y=alt.Y("stage:N", axis=ax(None, labelColor=None), sort=list(JOURNEY)),
        yOffset=alt.YOffset("app:N", sort=APPS),
        color=alt.Color("app:N", scale=alt.Scale(domain=APPS, range=list(APP_COLORS.values())),
                        legend=alt.Legend(orient="top", title=None)),
        tooltip=["app", "stage", "complaints", alt.Tooltip("complaint_pct:Q", format=".1%"), "praise",
                 "high_severity"]).properties(height=alt.Step(18)), width="stretch")
    st.subheader(f"{app}: the loudest voice at each stage")
    for stage, topics in JOURNEY.items():
        row = journey[(journey.app == app) & (journey.stage == stage)]
        if row.empty:
            st.markdown(f"**{stage}** ({', '.join(LABEL[t] for t in topics)}): no mentions.")
            continue
        r = row.iloc[0]
        st.markdown(f"**{stage}** ({', '.join(LABEL[t] for t in topics)}): "
                    f"{int(r.complaints)} complaints, {int(r.praise)} praise")
        if isinstance(r.top_complaint, str) and r.top_complaint:
            st.markdown(f"&nbsp;&nbsp;🔴 {r.top_complaint}")
        if isinstance(r.top_praise, str) and r.top_praise:
            st.markdown(f"&nbsp;&nbsp;🔵 {r.top_praise}")

# ----------------------------------------------------------------- love & hate
with tabs[2]:
    st.markdown("Each bar counts **reviews**: praise to the right, complaints to the left. "
                "General opinions ('best app for shop') are left out so specific topics are readable.")
    t = topic_map[(topic_map.app == app) & ~topic_map.topic.isin(["overall", "other"])].copy()
    t["total"] = t.positive + t.negative
    long = pd.concat([t.assign(kind="Praise", value=t.positive), t.assign(kind="Complaints", value=-t.negative)])
    sort = t.sort_values("total", ascending=False).Topic.tolist()
    base = alt.Chart(long).encode(
        y=alt.Y("Topic:N", sort=sort, axis=ax(None, labelColor=None, labelLimit=220)),
        x=alt.X("value:Q", axis=ax("← complaints   |   praise →", labelExpr="abs(datum.value)")),
        color=alt.Color("kind:N", scale=alt.Scale(domain=["Praise", "Complaints"], range=[POS, NEG]),
                        legend=alt.Legend(orient="top", title=None)),
        tooltip=["Topic", alt.Tooltip("positive:Q", title="praise"), alt.Tooltip("negative:Q", title="complaints"),
                 alt.Tooltip("net_sentiment:Q", title="net sentiment (-100..+100)")],
    )
    bars = (base.transform_filter("datum.value < 0").mark_bar(cornerRadiusTopLeft=4, cornerRadiusBottomLeft=4)
            + base.transform_filter("datum.value >= 0").mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4))
    st.altair_chart(bars.properties(height=alt.Step(30)), width="stretch")
    gen = topic_map[(topic_map.app == app) & (topic_map.topic == "overall")]
    if len(gen):
        g = gen.iloc[0]
        st.caption(f"General opinion (not shown): {int(g.positive)} praise, {int(g.negative)} complaints.")

# ----------------------------------------------------------------- fix first
with tabs[3]:
    st.markdown("**Impact score** = every complaint weighted by how much it hurts the shop (low 1, medium 2, high 3). "
                "100 'a bit slow' complaints matter less than 100 'order never came, money stuck'.")
    f = fix_first[fix_first.app == app].head(8)
    chart = alt.Chart(f).mark_bar(color=NEG, cornerRadiusTopRight=4, cornerRadiusBottomRight=4).encode(
        x=alt.X("impact_score:Q", axis=ax("impact score")),
        y=alt.Y("Topic:N", sort="-x", axis=ax(None, labelColor=None, labelLimit=220)),
        tooltip=["Topic", "complaints", alt.Tooltip("pct_of_reviews:Q", format=".0%", title="% of reviews"),
                 alt.Tooltip("high_severity_pct:Q", format=".0%", title="high severity"),
                 alt.Tooltip("churn_pct:Q", format=".0%", title="say they're leaving"), "avg_stars"],
    ).properties(height=alt.Step(30))
    st.altair_chart(chart, width="stretch")
    pc = ["pct_of_reviews", "high_severity_pct", "churn_pct"]
    st.dataframe(
        f[["rank", "Topic", "complaints", *pc, "avg_stars", "likes_on_reviews"]].assign(**{c: f[c] * 100 for c in pc}),
        hide_index=True, width="stretch",
        column_config={"pct_of_reviews": st.column_config.NumberColumn("% of reviews", format="%.0f%%"),
                       "high_severity_pct": st.column_config.NumberColumn("high severity", format="%.0f%%"),
                       "churn_pct": st.column_config.NumberColumn("say they're leaving", format="%.0f%%"),
                       "avg_stars": st.column_config.NumberColumn("avg ★", format="%.2f"),
                       "likes_on_reviews": st.column_config.NumberColumn("'helpful' likes")})
    st.subheader("What retailers actually say (most-liked first)")
    for row in f.head(4).itertuples():
        with st.expander(f"#{row.rank} {row.Topic}: {row.complaints} complaints"):
            q = P[(P.topic == row.topic) & (P.type == "negative")].sort_values(["thumbs_up", "sev_w"],
                                                                                 ascending=False).head(6)
            for x in q.itertuples():
                st.markdown(quote_md(x))
                st.caption(f"{int(x.rating)}★ · {x.severity} severity · {int(x.thumbs_up)} found this helpful · {x.date:%b %Y}")

# ----------------------------------------------------------------- requests & switching
with tabs[4]:
    left, right = st.columns(2)
    with left:
        st.subheader("What retailers ask for")
        r = requests_df[requests_df.app == app].head(6)
        if r.empty:
            st.caption("No requests found.")
        else:
            st.altair_chart(alt.Chart(r).mark_bar(color=APP_COLORS[app], cornerRadiusTopRight=4,
                                                  cornerRadiusBottomRight=4).encode(
                x=alt.X("requests:Q", axis=ax("requests")),
                y=alt.Y("Topic:N", sort="-x", axis=ax(None, labelColor=None, labelLimit=220)),
                tooltip=["Topic", "requests"]).properties(height=alt.Step(30)), width="stretch")
        for x in P[P.type == "request"].sort_values("thumbs_up", ascending=False).head(8).itertuples():
            st.markdown(f"💡 **{x.Topic}:** “{x.quote_en}” ({int(x.thumbs_up)} likes)")
    with right:
        st.subheader("Where leaving retailers say they're going")
        sw = switching[switching.app == app].head(8)
        if sw.empty:
            st.caption("No retailer named a replacement.")
        else:
            st.altair_chart(alt.Chart(sw).mark_bar(color=APP_COLORS[app], cornerRadiusTopRight=4,
                                                   cornerRadiusBottomRight=4).encode(
                x=alt.X("reviews:Q", axis=ax("reviews naming it")),
                y=alt.Y("to:N", sort="-x", axis=ax(None, labelColor=None)),
                tooltip=[alt.Tooltip("to:N", title="switching to"), "reviews"]).properties(height=alt.Step(30)),
                width="stretch")
        named = int(switching[switching.app == app].reviews.sum())
        st.caption(f"{int(R.churn_signal.sum())} {app} reviewers say they stopped or are leaving; "
                   f"{named} name where they're going.")

# ----------------------------------------------------------------- trends
with tabs[5]:
    topics = [t for t in LABEL if t not in ("overall", "other")]
    default = fix_first[fix_first.app == app].iloc[0].topic
    pick = st.selectbox("Complaint topic", topics, format_func=LABEL.get, index=topics.index(default))
    neg = points[(points.type == "negative") & (points.topic == pick)].copy()
    neg["q"] = neg.date.dt.to_period("Q").dt.to_timestamp()
    rv = reviews.assign(q=reviews.date.dt.to_period("Q").dt.to_timestamp())
    m = rv.groupby(["app", "q"]).size().rename("reviews").to_frame().join(
        neg.groupby(["app", "q"]).size().rename("complaints")).fillna(0).reset_index()
    m = m[m.reviews >= 10]  # a quarter with a handful of reviews is noise
    m["share"] = m.complaints / m.reviews
    hover = alt.selection_point(fields=["q"], nearest=True, on="pointerover", empty=False)
    base = alt.Chart(m).encode(
        x=alt.X("q:T", axis=ax(None, format="Q%q %Y")),
        y=alt.Y("share:Q", axis=ax("% of that quarter's reviews", format="%")),
        color=alt.Color("app:N", scale=alt.Scale(domain=APPS, range=list(APP_COLORS.values())),
                        legend=alt.Legend(orient="top", title=None)))
    lines = base.mark_line(strokeWidth=2)
    pts = base.mark_circle(size=70).encode(
        opacity=alt.condition(hover, alt.value(1), alt.value(0)),
        tooltip=["app", alt.Tooltip("q:T", format="Q%q %Y", title="quarter"), alt.Tooltip("share:Q", format=".0%"),
                 alt.Tooltip("complaints:Q", format=".0f"), "reviews"]).add_params(hover)
    rule = alt.Chart(m).mark_rule(color="#c3c2b7").encode(x="q:T").transform_filter(hover)
    st.altair_chart((lines + pts + rule).properties(height=340), width="stretch")
    st.caption("Quarterly, and only quarters with 10+ reviews, because Fairdeal's monthly volume is small.")

# ----------------------------------------------------------------- RAG
with tabs[6]:
    from rag_ui import render  # noqa: E402
    render(app)

# ----------------------------------------------------------------- explore
with tabs[7]:
    a, b, c = st.columns(3)
    tp = a.selectbox("Topic", ["(all)"] + list(LABEL), format_func=lambda x: LABEL.get(x, x))
    ty = b.selectbox("Type", ["(all)", "negative", "positive", "request", "neutral"])
    word = c.text_input("Contains word (English or original)")
    q = P
    if tp != "(all)":
        q = q[q.topic == tp]
    if ty != "(all)":
        q = q[q.type == ty]
    if word:
        q = q[q.text.str.contains(word, case=False, regex=False) | q.text_en.str.contains(word, case=False, regex=False)]
    st.caption(f"{len(q):,} points")
    st.dataframe(q.sort_values("thumbs_up", ascending=False)[["Topic", "type", "severity", "quote_en", "quote",
                                                             "rating", "thumbs_up", "date", "text"]].head(500),
                 hide_index=True, width="stretch",
                 column_config={"quote_en": "quote (English)", "quote": "original words", "rating": "★",
                                "thumbs_up": "likes", "text": "full review",
                                "date": st.column_config.DateColumn(format="MMM YYYY")})

# ----------------------------------------------------------------- how it was built
with tabs[8]:
    raw = pd.read_csv(DATA / "raw_reviews.csv")
    st.markdown(f"""
**Pipeline:** collect (Google Play, English + Hindi listings) → clean → AI tagging with translation → quality spot-check →
ranking + journey map → Q&A (RAG) → PRD

| Step | What happened |
|---|---|
| Collect | {len(raw):,} written reviews since Mar 2024 ({', '.join(f'{a}: {n:,}' for a, n in raw.groupby('app').size().items())}). Star-only ratings carry no text and can't be analysed. |
| Clean | duplicate texts and reviews under 3 words removed → **{len(reviews):,}**. Hindi and Hinglish kept (unlike most tools). |
| Topic list | 10 neutral topics + general opinion, built around the kirana owner's ordering journey |
| AI tagging | Gemini 3.5 Flash-Lite: each review translated to English and split into points: exact quote → topic → praise / complaint / neutral / request → severity; plus overall sentiment and "is this retailer leaving?" |
| Q&A | local BGE-small embeddings over the English translations + Gemini answers that cite reviews |
| Cost | **$0** (free tiers) |
""")
    spot = DATA / "spot_check.json"
    if spot.exists():
        s = json.loads(spot.read_text(encoding="utf-8"))
        st.subheader("How accurate is the tagging?")
        st.markdown(s["summary_md"])
    st.subheader("Limitations")
    st.markdown("""
- **Small sample for Fairdeal**: a young app with few written reviews; treat its percentages as directional.
- **Reviews are not all retailers**: unhappy and very happy users write more; Play Store only.
- **Method validated earlier**: the same tagging approach was checked against 100 hand-labelled reviews in the
  [Notion vs Evernote project](https://github.com/bhavyamohnot/ai-feedback-analyst) (84% sentiment accuracy, 100% churn recall).
""")
    st.caption("Independent analysis of public Google Play reviews. Not affiliated with Fairdeal.Market or udaan.")
