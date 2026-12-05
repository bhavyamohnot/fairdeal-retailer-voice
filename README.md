# Kirana Voice: what kirana retailers say about Fairdeal vs udaan

An AI pipeline that reads the Play Store reviews kirana shop owners write about B2B ordering apps (in English, Hindi and
Hinglish), ranks what to fix first, maps complaints onto the retailer's ordering journey, and turns the top problem
into a PRD with user stories, acceptance criteria, a RICE backlog and wireframes.

**Live dashboard:** https://kirana-voice.streamlit.app/ (9 tabs, incl. ordering journey and "Ask the reviews")  
**PRD:** [Order Help: let a kirana owner fix a bad order in 2 minutes](https://spectacled-toad-d7b.notion.site/PRD_Fairdeal_Order_Help-42d17bc3a83780c6bf08c7b73ae5a39a) (Notion; [Markdown](docs/PRD_Fairdeal_Order_Help.md)) ·
**Backlog:** [docs/backlog.csv](docs/backlog.csv) · **Market-visit guide:** [docs/market_visit_guide.md](docs/market_visit_guide.md)

> Independent case study from public Google Play reviews. Not affiliated with Fairdeal.Market or udaan.

## Key findings

- **Fairdeal** (263 written reviews, 4.33★, 81% positive) is loved for **fast delivery** (the most-praised topic) and
  **good rates**. Its negative reviews concentrate **after the order is placed**: late or missing deliveries, wrong or
  damaged goods, no return, support not answering. These are **59% of all its negative reviews**, and those retailers say
  they'll stop ordering **17% of the time vs 1%** for everyone else. Fairdeal has replied to **0%** of its reviews.
- **udaan** (1,671 reviews, 2.82★, 55% negative) shows the same problems at scale (20% of reviews), plus app and
  serviceability complaints. Replying to ~100% of reviews didn't fix it, because a reply is not a resolution.
- Fairdeal's review volume went from 13 in 2025 to 223 in 2026: the time to build the resolution loop is now.

## Pipeline

| Step | File | What it does |
|---|---|---|
| 1. Collect | `src/collect.py` | Google Play reviews since Mar 2024, English **and** Hindi listings → 3,859 written reviews |
| 2. Clean | `src/clean.py` | removes duplicates and reviews under 3 words; **keeps Hindi/Hinglish** → 1,934 |
| 3. Topics | `src/taxonomy.py` | 10 neutral topics + general opinion, mapped to 5 ordering-journey stages |
| 4. Tag | `src/tag.py` | Gemini 3.5 Flash-Lite (free tier): translate → split into points (quote → topic → praise/complaint/request → severity) + sentiment + "leaving?" |
| 5. Spot-check | `data/spot_check.json` | 30 reviews checked by hand: translation 10/10, sentiment 30/30, topics 29/30 (after fixing one definition) |
| 6. Analyse | `src/analyze.py` | fix-first (volume × severity), Fairdeal vs udaan benchmark, journey map, requests, switching, reply rate |
| 7. Backlog | `src/backlog.py` | 9 user stories scored with RICE from the data → `docs/backlog.csv` |
| 8. Ask the reviews | `src/rag.py`, `src/rag_ui.py` | RAG: local BGE-small embeddings over English translations + Gemini answers with [n] citations |
| 9. Dashboard | `app.py` | Streamlit, 9 tabs incl. ordering journey and Hinglish quotes with translations |
| 10. PRD | `docs/PRD_Fairdeal_Order_Help.md` | problem, evidence, JTBD, metrics, user stories + Given/When/Then, RICE, wireframes (Figma), rollout, UAT |

## What's different from the [Notion vs Evernote version](https://github.com/bhavyamohnot/ai-feedback-analyst)

- **Multilingual:** retailers write Hinglish ("rate is good", "time se delivery nahin deta"), Hindi and even Marathi.
  Instead of dropping them, the LLM translates each review and keeps the original quote next to the English.
- **Small data, honest about it:** Fairdeal is young (263 reviews), so numbers are shown as % of each app's reviews
  and labelled directional. Trends are quarterly, not monthly.
- **B2B journey:** topics follow the kirana owner's ordering journey (onboard → order → pay → receive → after-sales)
  rather than app features.
- **Validation by spot-check:** no new hand-labelled set; 30 reviews checked by hand. The check caught a real error
  ("good service" filed as support), which was fixed in the definition and re-tagged.

## Run

```
pip install -r requirements.txt
python src/collect.py && python src/clean.py
python src/tag.py                       # GEMINI_API_KEY in .env (free tier)
python src/analyze.py && python src/backlog.py && python src/prd_charts.py
python src/rag.py build
streamlit run app.py
```
