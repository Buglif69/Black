---
name: sab-debtor-chase
description: Collect Slug A Bug's overdue money. Use whenever Jason asks about debtors, aged receivables, unpaid invoices, "who owes me", cash collection, overdue accounts, or bad payers. Pulls aged receivables from Xero, matches them back to ServiceM8 jobs, ranks by age and value, writes the escalation ladder per debtor, and flags accounts to put on stop-credit or prepay.
---

# Debtor Chase — get paid for work already done

Cash in the bank beats revenue on paper. This skill runs the collection ladder
so Jason never has to feel awkward about it — the system asks, not him.

## Run order

### 1. Pull the debt
- `mcp__Xero__get_aged_receivables` — the master list.
- `mcp__Xero__get_invoices` for detail on anything over 30 days.
- `mcp__Xero__get_contacts_and_receivables` to see whether a debtor is a
  repeat offender or a one-off.
- `mcp__Xero__get_cash_position` for context in the summary.

### 2. Match back to the job
For anything disputed, unclear, or over $500, find the ServiceM8 job
(`mcp__servicem8__search` / `get_job_details`) so the chase message can name
the date, the property and the work done. Vague chases get ignored.

### 3. Escalation ladder

| Age | Step | Channel | Tone |
|---|---|---|---|
| Day 1 overdue | Friendly nudge + payment link | SMS | Assume oversight |
| Day 7 | Reminder + invoice reattached | Email | Helpful, factual |
| Day 14 | Direct ask, name a date | Phone call, then SMS | Firm, warm |
| Day 30 | Formal notice, stop further work | Email | Businesslike |
| Day 45 | Final notice before referral | Email + registered post | Clear consequence |
| Day 60+ | Refer to collections / QCAT decision | Jason's call | Decision required |

Commercial and strata accounts run one step slower (they genuinely have
approval cycles) but escalate harder at day 45 — chase the accounts email AND
the site contact.

### 4. Output — always all four

**A. Debtor table**

| Priority | Customer | $ owed | Oldest invoice | Days overdue | Job / property | Ladder step due | Repeat offender? |
|---|---|---|---|---|---|---|---|

**B. Cash headline** — total owed, split 0–30 / 31–60 / 61–90 / 90+, and the
realistic collectable number this week.

**C. Ready-to-send copy** per debtor at their ladder step. Reference the
invoice number, the job, the property and the amount every time.

SMS pattern:
> Hi {FirstName}, Slug A Bug. Invoice {InvoiceNo} for the {Service} at
> {StreetAddress} (${Amount}) is now {Days} days overdue. You can pay here:
> {PaymentLink}. If something's wrong with it, call me on {Phone} and I'll
> sort it. Thanks — {Name}

**D. Decisions Jason has to make** — a short list, each with a recommendation:
- Accounts to put on **prepay only**
- Accounts to **stop future work** on
- Debts to **write off** (cost of chasing exceeds the debt)
- Debts to **refer** to collections

Do not sit on the fence. Recommend one action per account.

### 5. Prevention check
Every run, report the two numbers that stop this recurring:
- % of jobs paid on-site vs invoiced
- Average days to payment, trending

If invoiced-and-unpaid is climbing, recommend the payment-terms change (card
on file, pay-on-completion, deposit on quotes over $X) rather than more chasing.

## Rules
- Never send a debtor message without the invoice number and the job in it.
- Never threaten anything Slug A Bug won't actually do.
- Flag any debtor where the work may be disputed — chase the dispute, not the
  invoice, or you lose the customer and the money.
- Jason approves the list before anything sends.
