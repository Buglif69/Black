---
name: sab-quote-chase
description: Chase Slug A Bug's unsold quotes and unconverted leads to close. Use whenever Jason asks about open quotes, unsold work, follow-ups, "what hasn't been chased", conversion rate, win rate, dead leads, or "where's my money going". Pulls quoted-but-not-won jobs from ServiceM8, ranks them by value and age, writes the follow-up ladder (SMS + email + call script) for each, and reports conversion by service type.
---

# Quote Chase — close the work already quoted

Quoting is the expensive part. Not following up is where the margin dies.
This skill makes sure no quote goes into the vortex.

## Run order

### 1. Pull open quotes
- `mcp__servicem8__list_job_filters` → find the Quote / Unsuccessful filters.
- `mcp__servicem8__get_jobs_in_filter` for status **Quote** (and Unsuccessful
  when running a revival pass).
- `mcp__servicem8__get_job_details` for value, date, service type, contact.

### 2. Age each quote and assign the ladder step

| Age | Step | Channel | Intent |
|---|---|---|---|
| Day 1 | Confirm receipt | SMS | "Did it land? Any questions?" |
| Day 3 | Value + reassure | Call, then SMS if no answer | Handle the unasked objection |
| Day 7 | Scarcity / scheduling | SMS | "I've got {Day} free in your area" |
| Day 14 | Risk reframe | Email | What happens if it's left |
| Day 30 | Last call + option | SMS | Smaller scope or staged option |
| Day 60+ | Revival | Email | New season / new pressure angle |

Anything past its ladder step is **overdue** — that is the list Jason actions
today.

### 3. Rank
Sort by `value x recency x likelihood`. Push to the top:
- Commercial and strata quotes (repeat revenue behind them)
- Termite barrier and Trelona quotes (high value, high urgency)
- Any quote where the customer replied and was never answered — these are the
  fastest wins and the most embarrassing misses. Call them out separately.

### 4. Output — always all four

**A. The chase list**

| Priority | Customer | Suburb | Service | Quote $ | Quoted | Days old | Ladder step due | Last contact |
|---|---|---|---|---|---|---|---|---|

**B. Totals** — open quote value, overdue value, value by service type, and
the one-line headline: *"$X sitting unchased, $Y of it more than 14 days old."*

**C. Ready-to-send copy** for every quote on the list, written to its ladder
step, referencing the actual property and the actual scope. Read
`slug-a-bug-brand` for guarantee wording and pricing anchors, and
`slug-a-bug-quote-builder` if a quote needs rebuilding rather than chasing.

SMS pattern:
> Hi {FirstName}, {TechName} from Slug A Bug. Just checking you got the quote
> for the {Service} at {StreetAddress} — ${Value}. Happy to walk you through
> it. I've got {Day} morning free in {Suburb} if you want it done. {Phone}

**D. Call script** for the day-3 calls — opener, two discovery questions, the
three objections that actually come up (price, "getting other quotes",
"need to talk to partner"), and the close.

### 5. Action it
On Jason's go:
- `mcp__servicem8__compose_sms_message` / `compose_email_message` per job.
- `mcp__servicem8__create_job_activity` or `add_job_note` to log the touch and
  the next ladder date.
- Move dead quotes to Unsuccessful with a reason so the conversion number is
  honest.

### 6. Report conversion
Every run, close with:
- Quotes sent vs won, last 30/90 days, by service type
- Average days to close
- Win rate on chased vs unchased quotes — this is the number that proves the
  system pays for itself.

## Rules
- Never chase without a reason to be calling. Every message carries new
  information, a date, or an option.
- Never more than one touch per customer per run.
- If a customer has replied and gone unanswered, that is a red flag item —
  surface it at the top, not buried in the table.
