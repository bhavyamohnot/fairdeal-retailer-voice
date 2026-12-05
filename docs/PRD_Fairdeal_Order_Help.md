# PRD: Order Help — let a kirana owner fix a bad order in 2 minutes, inside the app

**Author:** Bhavya Mohnot · **Status:** Proposal (independent case study) · **Date:** Dec 2026
**Evidence base:** 1,934 Google Play reviews by kirana retailers (Mar 2024 – Dec 2026): 263 for Fairdeal and 1,671 for
udaan, in English, Hindi and Hinglish, AI-tagged with the [Kirana Voice](https://github.com/bhavyamohnot/fairdeal-retailer-voice) pipeline.

> Independent case study built only from public reviews. No internal Fairdeal data was used. Fairdeal's sample is small
> (a young app), so its numbers are directional; udaan's larger sample shows what the same problem looks like at scale.

---

## 1. TL;DR

Retailers love Fairdeal for the thing it promises: **fast delivery** (the most-praised topic, 84 reviews) and **good
rates** (51). 81% of its reviews are positive (udaan: 37%).

The damage comes **after the order is placed**. Late or missing deliveries, wrong or damaged goods, no way to return
them, and a support line nobody answers make up **59% of all Fairdeal's negative reviews**. Retailers who hit one of
these problems say they'll stop ordering **17% of the time, vs 1% for everyone else**. udaan shows where this goes at
scale: the same problems appear in 20% of its 1,671 reviews.

Fairdeal is now scaling fast (13 written reviews in all of 2025, 223 in 2026, after a $15M Series A), and it has
replied to **0%** of its reviews. **Proposal: "Order Help"**, an in-app flow to check the order at
handover, report a problem with a photo, and track it to a resolution with a promised callback time.

**Success = post-order complaints fall from 9.1% to under 5% of reviews**, and retailers who report a problem keep
ordering at the same rate as everyone else.

---

## 2. Problem and evidence

### 2.1 Where retailers complain, stage by stage

![Complaints by ordering stage](img/chart1_journey.png)

| Ordering stage | Topics | Fairdeal: % of reviews complaining | udaan |
|---|---|---|---|
| 1. Onboard | area served, KYC, minimum order | 1.1% | 9.0% |
| 2. Browse & order | stock, prices, schemes, app | 6.5% | 28.1% |
| 3. Pay | payments, credit | 0.4% | 2.6% |
| 4. Receive | delivery, wrong / missing / damaged items | 6.1% | 14.2% |
| 5. After-sales | returns, support | 5.3% | 13.5% |

Stages 4 and 5 are one experience for the retailer: *"my order went wrong and I can't get it fixed."* Counting each
review once, **24 Fairdeal reviews (9.1%)** have a complaint in this cluster. That's more than any single stage, and
it's **59% of Fairdeal's 41 negative reviews**.

### 2.2 These are the retailers who leave

![Churn after post-order problems](img/chart2_churn.png)

| Signal (Fairdeal) | Value |
|---|---|
| Reviews with a post-order complaint | **24 of 263 (9.1%)**, 59% of all negative reviews |
| Average stars of these reviewers | **1.25★** (Fairdeal overall in this sample: 4.33★) |
| Say they'll stop ordering | **17%** vs **1%** for all other reviewers |
| Rated high severity ("blocks ordering, loses money or drives me away") | **66%** |
| Hit 2 or more problems at once (e.g. wrong goods **and** no support) | **8 of 24** |
| Mention support being unreachable (calls, mails, "helpline") | 10 of 24 |
| Fairdeal replies to Play Store reviews | **0%** (udaan: ~100%) |

**In their words** (translated from Hinglish or Hindi where needed):
- *"The app is good, but when goods arrive damaged there is no option to raise a return. Customer care exists only in name."*
- *"They don't reply on calls, no reply on mails. If anything wrong is delivered, it's on you. No replacement, nothing."*
- *"Goods arrive short, and when you complain to help care they don't reply."*
- *"Earlier 2–3 orders used to happen daily, but now I will never order again… Promised 1-hour delivery but goods reached next day night."*
- *"Ordered first time, delivery delayed by 5 hrs. Ordered second time and order not yet delivered, and not even able to cancel a prepaid order."*

### 2.3 What exactly goes wrong (keyword split of the 24 reviews; a review can match several)

| Sub-problem | Fairdeal reviews | udaan reviews (same cluster) |
|---|---|---|
| Support unreachable / no response | 10 | 146 |
| Late or slow delivery | 8 | 56 |
| Not delivered / cancelled | 4 | 54 |
| No return or replacement | 4 | 87 |
| Damaged, expired or poor-quality goods | 3 | 60 |
| Missing, short or wrong items | 2 | 35 |

### 2.4 Why now: Fairdeal is scaling, and udaan shows what happens next

![Fairdeal growth](img/chart3_growth.png)

- Written reviews went from **13 in all of 2025** to **223 in 2026** (Q4 is partial, to 30 Nov). Public reports put
  Fairdeal at 20,000+ retailers, aiming for 1 lakh after its $15M Series A.
- At udaan's scale, the same cluster covers **20% of reviews (338)**. 142 of those hit 2+ problems at once, and 20% of
  them say they're leaving. Replying to almost every review (udaan replies to ~100%) didn't fix it, because a reply is
  not a resolution.
- **Lesson:** build the resolution loop *before* volume grows, not after.

---

## 3. Users and jobs to be done

| Segment | Job | Pain today |
|---|---|---|
| **Daily restocker** (kirana, 1–3 orders a day) | "Get today's stock on time so I don't miss sales" | A late or short order means empty shelves; no ETA, so they wait and call |
| **Value seeker** | "Buy at a better rate than my distributor" | A damaged or expired item wipes out the margin advantage |
| **First-time orderer** | "Try the app with a small order" | One bad first order and no one answering means they go back to the offline market |

**Primary persona:** a kirana owner in Delhi NCR running the shop alone, ordering on an Android phone between
customers, comfortable in Hinglish. They have no time to sit on hold.

---

## 4. Goals and non-goals

**Goals**
1. Catch problems **at handover**, before the delivery partner leaves.
2. Let the retailer report any problem in **under 2 minutes**, with a photo, from the order screen.
3. **Always** show what happens next: a ticket, its status, and a promised callback or resolution time.
4. Resolve verified problems fast enough that the retailer keeps ordering.

**Non-goals (this cycle)**
- Rebuilding the call centre or WhatsApp support (Order Help *reduces* calls; channel strategy is a separate decision).
- Delivery-speed improvements in operations (B3 live ETA is P1 here; the ops side is out of scope).
- Expanding the delivery area. Covered by the quick win "notify me when you reach my area" (backlog B7).

---

## 5. Success metrics

| Type | Metric | Baseline | Target (2 quarters after launch) |
|---|---|---|---|
| **North star** | % of Fairdeal Play reviews with a post-order complaint (measured by this pipeline) | 9.1% | **< 5%** |
| Outcome | 30-day reorder rate of retailers who reported a problem vs those who didn't | *needs internal data* | Within 5 pts of the non-reporters |
| Outcome | Reviewers saying they'll stop ordering | 2.3% of reviews | ≤ 1% |
| Product | Problems resolved within 24 h | *needs internal data* | ≥ 80% |
| Product | Median time from report to resolution | *needs internal data* | < 12 h |
| Product | Reports filed in-app (vs by phone) | 0% (no in-app flow) | ≥ 70% |
| **Guardrail** | Rejected claims (fraud/abuse), as % of reports | — | < 5% |
| **Guardrail** | Credits issued, as % of GMV | *needs internal data* | Agreed with finance before launch |
| **Guardrail** | Delivery handover time per drop | *needs internal data* | +≤ 60 seconds |

---

## 6. User stories and acceptance criteria (P0)

**US1: Count-and-check at handover (backlog B6)**
*As a kirana owner, I want to check the items with the delivery partner and confirm in the app at handover, so that
shortages are caught before the driver leaves.*
- **Given** an order is out for delivery, **when** the delivery partner marks it "arrived", **then** the retailer's app
  shows the item checklist with quantities and a single "All received" button.
- **Given** the checklist is open, **when** the retailer marks an item as short, wrong or damaged, **then** the app asks
  for a photo (optional for "short") and creates a ticket linked to that order and item before the delivery partner
  can close the drop.
- **Given** the retailer taps "All received", **then** the order is marked delivered and no ticket is created.
- **Given** the retailer doesn't respond within 3 minutes, **then** the delivery partner can close the drop, and the
  checklist stays available in Order Help for 24 hours.

**US2: Report a problem on a delivered order (B1)**
*As a kirana owner, I want to report a missing, wrong, damaged or expired item from the order screen with a photo,
so that I don't have to chase customer care to get it fixed.*
- **Given** an order was delivered in the last 48 hours, **when** the retailer opens it, **then** a "Report a problem"
  button is visible without scrolling.
- **Given** the retailer taps it, **then** they can pick the item(s), a reason (missing / short / wrong / damaged /
  expired / quality) and attach up to 3 photos, in Hindi or English, in ≤ 4 taps.
- **When** they submit, **then** a ticket ID and the promised resolution time are shown immediately and sent by WhatsApp.
- **Given** a report for an item was already filed, **then** a duplicate report is blocked and the existing ticket is shown.

**US3: Ticket status and callback promise (B4)**
*As a kirana owner, I want to see the status of my complaint and a promised callback time, so that I know someone is
working on it.*
- **Given** a ticket exists, **then** Order Help shows its status (Received → In review → Resolved) and the promised time.
- **Given** the promised time passes without resolution, **then** the ticket is escalated automatically, and the retailer
  sees "Escalated" with a new time.
- **When** a ticket is resolved, **then** the retailer sees what was done (credit, replacement, pickup) and can rate it
  👍 / 👎. A 👎 reopens it.

---

## 7. Requirements

| Priority | Requirement | Fixes |
|---|---|---|
| **P0** | Count-and-check at handover (US1) | Short, wrong or damaged items caught at the door |
| **P0** | Report a problem from the order screen, with photos, Hindi + English (US2) | No way to raise a return or complaint |
| **P0** | Ticket status, promised time and auto-escalation (US3) | "Customer care only in name", calls not answered |
| **P1** | Live delivery ETA and a proactive WhatsApp alert when an order is late (B3) | Late deliveries; retailers waiting and calling |
| **P1** | Instant wallet credit for verified short or missing items under a value cap (B2) | Retailer out of pocket while a ticket is open |
| **P1** | Return pickup on the next delivery (B5) | Damaged or expired goods with no return |
| **P2** | Ops dashboard: tickets by reason, hub and SKU, feeding supplier and picking fixes | Stops the same error recurring |

### 7.1 Prioritised backlog (RICE, from the review data)

Reach = % of Fairdeal reviews with the problem · Impact = average severity (1–3) · Confidence 0.3–0.8 ·
**Effort = my estimate in person-weeks, to be replaced by engineering's.** Full list with user stories: [`backlog.csv`](backlog.csv).

| Rank | Item | Reach | Impact | Conf. | Effort | RICE |
|---|---|---|---|---|---|---|
| 1 | B9 Reply to every negative review within 48 h (**quick win, ops**) | 15.6% | 1.0 | 0.8 | 1 | 12.5 |
| 2 | B7 "Notify me when you reach my area" waitlist (**quick win**) | 3.4% | 3.0 | 0.8 | 1 | 8.2 |
| 3 | **B6 Count-and-check at handover (P0)** | 6.1% | 2.6 | 0.8 | 2 | 6.3 |
| 4 | **B4 Ticket status + callback promise (P0)** | 4.2% | 2.5 | 0.8 | 3 | 2.8 |
| 5 | B8 Back-in-stock alerts + substitutes | 3.4% | 2.7 | 0.8 | 3 | 2.5 |
| 6 | **B1 Report a problem on a delivered order (P0)** | 3.0% | 2.9 | 0.8 | 3 | 2.4 |
| 7 | B3 Live ETA + delay alerts (P1) | 4.6% | 2.6 | 0.8 | 4 | 2.4 |
| 8 | B5 Return pickup on next delivery (P1) | 1.9% | 3.0 | 0.8 | 3 | 1.5 |
| 9 | B2 Instant credit for missing items (P1) | 1.5% | 2.8 | 0.5 | 4 | 0.5 |

**Reading it:** ship the two quick wins this sprint, since they're cheap and start the feedback loop. Then build Order
Help's P0s (B6, B4, B1). B1 ranks below B8 on RICE alone, but it's the entry point the other P0s depend on, so it
ships with them.

---

## 8. Wireframes

Low-fidelity flow: **order screen (live ETA) → handover check → report a problem → ticket status**. Built in Figma
from 5 reusable components (button, checklist row, reason chip, status step).

![Order Help wireframes](img/wireframes.png)

1. **Order screen:** live ETA with a WhatsApp delay alert (P1, B3); "Report a problem" is always visible for 48 hours (US2).
2. **Handover check:** the retailer ticks items with the delivery partner; a shortfall opens a ticket before the driver leaves (US1).
3. **Report a problem:** item → reason chip → optional photo → submit, in ≤ 4 taps, Hindi or English (US2).
4. **Ticket status:** promised time, auto-escalation, the resolution (wallet credit) and 👍/👎 to reopen (US3).

---

## 9. Options considered

| Option | Pros | Cons | Decision |
|---|---|---|---|
| A. Hire more support agents / add a WhatsApp number | Fast to start | Scales cost with volume; still reactive (udaan replies to every review and still has the problem) | Not alone |
| **B. In-app Order Help: catch at handover + self-serve report + tracked resolution** | Prevents disputes at the door, cuts calls, creates data on root causes | Needs app, delivery-partner app and ops changes | **Chosen** |
| C. Automatic refunds for any complaint | Delights retailers | Abuse risk; margin hit | Rejected; P1 instant credit only for verified items under a cap |

---

## 10. Rollout and experiment plan

1. **Week 0–1 (quick wins):** start replying to negative reviews (B9); launch the area waitlist (B7).
2. **Week 1–4:** build US1–US3 behind a feature flag. Delivery-partner app: add an "arrived → wait for check" step.
3. **Week 4–8:** pilot in 2 hubs with a **holdout**: half the retailers get Order Help, half don't. Compare 30-day
   reorder rate, calls per order and resolution time.
4. **Week 8+:** roll out to all hubs if the pilot meets targets without breaking the guardrails. Then P1 (ETA alerts,
   instant credit, return pickup).
5. **Every week:** the review pipeline re-scores new reviews, so the north star is visible without waiting a quarter.

---

## 11. UAT checklist (P0)

- [ ] Handover checklist appears when the delivery partner marks "arrived", with correct items and quantities
- [ ] "All received" closes the order with no ticket; marking an item short / damaged creates exactly one ticket
- [ ] Delivery partner can't close the drop while a report is in progress; can close after 3 minutes of no response
- [ ] "Report a problem" is visible on orders delivered in the last 48 h and hidden after
- [ ] Photo upload works on a low-end Android phone on a slow (2G/3G) connection; failed upload retries and isn't lost
- [ ] Flow works fully in Hindi and English; reasons and statuses are translated
- [ ] Ticket ID and promised time show in-app and arrive on WhatsApp within 1 minute
- [ ] Duplicate report on the same item is blocked and shows the existing ticket
- [ ] Ticket auto-escalates when the promised time passes; status updates in the app
- [ ] Resolved ticket shows the action taken; 👎 reopens it
- [ ] Events logged for every step (for the metrics in §5)

---

## 12. Risks and open questions

| Risk / question | Mitigation |
|---|---|
| Handover check slows delivery partners (more drops per hour matters) | Single-tap "All received"; 3-minute timeout; measure handover time as a guardrail |
| False claims for credits | Photos, item-level claims, per-retailer limits, pattern flags; credits only for verified items under a cap |
| Small Fairdeal sample (263 reviews) | Use reviews to decide *what* to fix; validate size with internal ticket and call data and market visits |
| Are calls going unanswered or just slow? | Needs call-centre data (answer rate, wait time) |
| Is the problem picking errors, supplier quality or transport damage? | The P2 ops dashboard answers this once tickets carry a reason + SKU + hub |

---

## Appendix: method

- **Data:** 3,859 written Play Store reviews since Mar 2024 (English + Hindi listings). Star-only ratings carry no text.
  Kept the ones with 3+ words and removed duplicates: 1,934 (Fairdeal 263, udaan 1,671).
- **Tagging:** Gemini 3.5 Flash-Lite translated each review and split it into points (quote → topic → praise / complaint
  / request → severity), plus overall sentiment and "says they're leaving".
- **Quality check:** 30 reviews checked by hand: translations 10/10, overall sentiment 30/30, topics 29/30. The check
  first found a "good service" → support mix-up; the definition was tightened and 252 reviews re-tagged.
- **Post-order cluster:** reviews with a complaint on delivery, order accuracy, returns or support. Sub-problem counts
  in §2.3 use keyword matching on the English translations.
