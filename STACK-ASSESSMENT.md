# Slug A Bug — Claude stack assessment
Date: 2026-09-06

## Verdict
The build layer (documents, maps, quotes, landing pages, brand) is strong.
The **money layer is missing**: nothing chases recurring revenue, unsold
quotes, or overdue cash. Three skills added here close that. Then fix the
broken connectors, then add the four connectors that give real visibility.

## 1. Fix first — broken or switched off (zero cost, 15 min)

| Connector | State | Action |
|---|---|---|
| Stripe | needs_reconnect | Reconnect — payments/subscriptions |
| PayPal | needs_reconnect | Reconnect or drop if unused |
| Google Cloud BigQuery | needs_reconnect | Reconnect or drop if unused |
| Indeed | fails to connect | Retry — hiring techs |
| ClickUp | connected, off in chat | Turn on — task/job tracking |
| Circleback | connected, off in chat | Turn on — meeting capture |
| Mailchimp | connected, off in chat | Turn on or replace with ActiveCampaign |
| Docusign | connected, off in chat | Turn on — commercial contracts |
| Microsoft 365 | connected, off in chat | Turn on or drop |

## 2. Add — connectors (ranked by commercial return)

| Rank | Connector | Why for a Brisbane pest business |
|---|---|---|
| 1 | **Local Falcon** | Grid-scans Google Map Pack rank by suburb. Tells you which suburbs you actually rank in, where to buy ads instead. Semrush can't do local grid. |
| 2 | **Supermetrics** or **Windsor.ai** | Google Ads + Meta Ads spend into Claude. Joins to Xero revenue and ServiceM8 jobs = true cost per booked job. |
| 3 | **Slack** | Ops alert channel — tech dispatch, missed leads, overdue quotes, debtor flags pushed automatically. |
| 4 | **Twilio** | Programmatic SMS for recall/chase sequences without hand-sending from ServiceM8. |
| 5 | **Notion** | Home for SOPs, tech onboarding, checklists. Currently nowhere. |

Skip: ZoomInfo, Apollo, Clay, monday, Airtable — B2B SaaS tooling, wrong shape
for a local trade business already running ServiceM8.

## 3. Add — plugins

| Plugin | Verdict |
|---|---|
| **Small Business** | Install. Invoice chase, lead triage, margin analyser, month-end close, cash-flow snapshot — the exact ops layer that's missing. |
| **Marketing** | Install. Campaign plan, email sequence, performance report, SEO audit. |
| **SearchFit SEO** | Install. Schema markup, internal linking, keyword clustering — feeds the suburb landing pages. |
| Sales | Skip. Built for B2B SaaS pipelines. `slug-a-bug-lead-hunter` already covers commercial prospecting. |
| ActiveCampaign | Only if replacing Mailchimp. |

## 4. Added — skills (in this repo)

| Skill | Closes |
|---|---|
| `sab-recall-engine` | Annual termite inspections, warranty checks, lapsed customers. Biggest single pool of unclaimed revenue. |
| `sab-quote-chase` | Unsold quotes, follow-up ladder, conversion reporting. |
| `sab-debtor-chase` | Aged receivables, escalation ladder, stop-credit decisions. |

## 5. Still open — build next

1. **Speed-to-lead** — Gmail/web enquiry → ServiceM8 job + reply inside 5 min.
2. **Tech day pack** — morning dispatch brief per tech, EOD reconciliation.
3. **Review request engine** — post-job ask, feeding `slug-a-bug-review-ugc-engine`.
4. **New customer onboarding** — welcome, what to expect, warranty terms.
5. **Tech onboarding SOP pack** — hire to productive in 2 weeks.
6. **Ad spend → booked job attribution** — needs Supermetrics/Windsor.ai first.
