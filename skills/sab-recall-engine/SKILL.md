---
name: sab-recall-engine
description: Build Slug A Bug's recurring-revenue recall list — annual termite inspections, warranty re-treats, expiring general pest warranties, quarterly commercial services and rodent programs that are due or overdue. Use whenever Jason asks about recalls, due inspections, "who's due", annual termite inspections, warranty expiries, recurring revenue, re-books, retention, or "what work should already be booked". Produces a ranked recall list, ready-to-send SMS and email copy per customer, and a booking plan.
---

# Recall Engine — recurring revenue Slug A Bug already owns

Every job done 11–12 months ago is money sitting on the table. AS 3660.2 says
termite inspections are annual (or 6-monthly in high-risk). Warranties lapse
silently. This skill turns history into next month's booked diary.

## Run order

### 1. Pull the source data
- `mcp__servicem8__list_job_filters` then `mcp__servicem8__get_jobs_in_filter`
  for completed jobs. If no useful filter exists, use `mcp__servicem8__list_jobs`
  and filter locally.
- Target window: jobs **completed 10–14 months ago** (the recall band), plus
  anything already flagged overdue from a previous run.
- Also pull the last 3 months of completed jobs so you never recall a customer
  who has already re-booked.

### 2. Classify each job into a recall type

| Recall type | Trigger | Interval | Default recall value |
|---|---|---|---|
| Annual termite inspection | Any termite inspection or barrier job | 12 months | Inspection fee |
| Termidor HE barrier warranty check | Barrier install | 12 months, every year of warranty | Inspection fee |
| Trelona ATBS station service | Station install | Per service agreement | Service fee |
| General pest warranty expiry | General pest treatment | 6 or 12 months | Retreat / new treatment |
| Rodent program | Rodent baiting | Monthly / quarterly | Program fee |
| Commercial contract service | Commercial job | Contract frequency | Contract value |

Read `slug-a-bug-brand` for guarantee wording, pricing anchors and licence
details before writing any customer-facing copy.

### 3. Score and rank
Rank by **recoverable dollars first, risk second**:
1. Commercial contracts and food-premises (compliance risk, highest LTV)
2. Termite barriers under warranty (warranty void risk — urgent)
3. Annual termite inspections
4. Rodent / recurring programs
5. General pest warranty expiries

Flag anything **more than 13 months** overdue as `LAPSED` — different copy,
different offer.

### 4. Output — always all three

**A. Recall table** (chat + `xlsx` workbook if more than 25 rows):

| Priority | Customer | Suburb | Last job | Type | Months since | Recall type | $ value | Status |
|---|---|---|---|---|---|---|---|---|

Close with totals: number of recalls, total recoverable value, split by type.

**B. Ready-to-send copy** per recall type — SMS (under 320 chars, includes a
booking link or phone number) and email (subject + body). Never generic.
Reference the actual last job and the actual property.

SMS pattern that works:
> Hi {FirstName}, Slug A Bug here. Your annual termite inspection at
> {StreetAddress} is due this month ({MonthYear}) — it keeps your warranty
> valid. We've got spots {Day} and {Day}. Reply YES and I'll lock one in.
> — {TechName}, Slug A Bug {Phone}

For `LAPSED`, lead with the risk and make re-entry easy, not shameful.

**C. Booking plan** — how many recalls to send per week so the diary fills
without overloading it. Assume a tech does 5–6 jobs/day. Cap sends at
(available slots x 3) per week, since roughly 1 in 3 books.

### 5. Action it
Only when Jason says go:
- `mcp__servicem8__compose_sms_message` / `compose_email_message` to queue
  the message against the job or client record.
- `mcp__servicem8__add_job_note` on the original job recording the recall
  attempt and date, so the next run doesn't double-send.

## Rules
- Never send anything without Jason's explicit approval on the list first.
- One customer, one message per run — never stack recall types.
- Always state the value at risk in the summary. That is the point of the run.
- If ServiceM8 data is thin or a date is missing, say so and exclude the row
  rather than guessing a due date.
