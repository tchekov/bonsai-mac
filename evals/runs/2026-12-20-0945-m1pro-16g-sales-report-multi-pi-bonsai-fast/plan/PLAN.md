# Plan

Goal:
Work in this repository: last year's sales export of a small online shop,
data/orders.csv, described in README.md (read its list of known problems with
the export). The owner wants a sales report for 2025. Deliver two files in
the repository root: answers.json with the figures below, and report.md, the
report itself. Any scripts you write for the analysis go in analysis/. Don't
change the data.

Rules for every figure:
- Clean the data as README.md says: identical lines count once, region names
  are trimmed and capitalised (East, North, South, West), a leading "€" is
  not part of the price, a blank discount is 0.
- A line's revenue is quantity * unit_price * (100 - discount_pct) / 100.
  Revenue means the revenue of completed lines only; returned and cancelled
  lines bring none. Don't round lines: round only the final figure.
- Money: euros rounded to cents (a number like 1234.57). Percentages: rounded
  to one decimal (a number like 12.3, not a string, no % sign). Round half up.
- An order "with revenue" is an order with at least one completed line.

answers.json is one JSON object with exactly these keys:
  orders                      number of distinct order_ids, any status
  revenue                     total revenue
  revenue_by_month            object: "2025-01" ... "2025-12" (all twelve) to
                              the revenue of lines ordered in that month
  best_month                  the "YYYY-MM" with the highest revenue
  revenue_by_region           object: region to revenue, for the four regions
  top_products                the five products with the highest revenue, as
                              [[product, revenue], ...], highest first
  return_rate_pct             returned lines / (completed + returned lines) * 100
  highest_return_category     {"category": ..., "return_rate_pct": ...}: the
                              category with the highest return rate (same formula)
  average_order_value         revenue / number of orders with revenue
  median_order_value          the median of the orders with revenue, each
                              order's value being the revenue of its lines (with
                              an even count, the mean of the middle two)
  customers                   customers with at least one order with revenue
  repeat_customers            of those, customers with two or more orders with revenue
  repeat_customer_pct         repeat_customers / customers * 100
  q4_vs_q3_growth_pct         (revenue of Oct-Dec - revenue of Jul-Sep) / revenue
                              of Jul-Sep * 100
  discounted_revenue_share_pct  revenue of lines with a discount above 0 /
                              revenue * 100
  average_discount_pct        the mean discount_pct of completed lines with a
                              discount above 0
  busiest_weekday             the weekday ("Monday" ... "Sunday") on which the
                              most orders with revenue were placed

report.md is for the owner, in Markdown, and has these headings, in this
order: "# Sales report 2025", then "## Summary", "## Revenue by month",
"## Regions", "## Products", "## Returns", "## Customers",
"## Recommendations". Its figures must be the true ones (the same as in
answers.json), written as plain numbers with a decimal point (thousands
separators "," and a "€" or "EUR" are fine; percentages with a "%"):
- Summary: total revenue, the number of orders and the average order value.
- Revenue by month: a Markdown table with columns Month and Revenue, one row
  per month, 2025-01 to 2025-12 in that order, months written as YYYY-MM.
- Regions: a Markdown table with columns Region and Revenue, highest first.
- Products: the top five products, highest first.
- Returns: the return rate, and the category that is returned most with its
  rate.
- Customers: the number of customers and the share of repeat customers.
- Recommendations: at least three bullet points, each a full sentence, based
  on the figures.

Status: in_progress
Next: T1 - clean.py: load + clean the export (dedup, region, price, discount) with first test

## Context notes
- Environment: python3.9.6, stdlib only. No existing test runner; use
  `python3 -m unittest discover -s analysis -p "test_*.py"` (verified working).
- Data: 1138 rows + header, 10 fields each, 24 exact duplicate rows,
  regions appear in mixed case/spacing (north, " North", NORTH ...),
  223 prices with leading "€", 695 blank discounts, 4 categories,
  statuses: completed 953 / returned 113 / cancelled 72.
- Rounding: use Decimal with ROUND_HALF_UP (Python round() is banker's).
  Money → 2 decimals, percentages → 1 decimal. Never round line-level values.
- Ties (e.g. busiest_weekday, top_products order, best_month): deterministic
  alphabetically by name as tie-breaker (not specified in the goal).

## Acceptance criteria
- (T0: done — tasks written to state.json and this plan; 9 tasks T1–T9)

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [ ] T1 - clean.py: load + clean the export (dedup, region, price, discount) with first test
  - Acceptance: `load_rows(path)` returns cleaned rows where identical lines
    count once, region is one of East/North/South/West, unit_price is a
    float without "€", discount_pct is float (blank → 0.0). Test covers the
    four known data problems with synthetic data.
- [ ] T2 - revenue.py: line revenue, rounding helpers, total/month/region/products/best_month with first test
  - Acceptance: `line_revenue` = qty * price * (100 - discount) / 100 for
    completed lines only; `round_money`/`round_pct` round half up (Decimal);
    total_revenue, revenue_by_month (all 12 keys 2025-01..2025-12),
    best_month, revenue_by_region (4 regions), top_products (5, highest first).
  - Test: synthetic data with exact expected values incl. half-up rounding.
- [ ] T3 - returns.py: return_rate_pct and highest_return_category with first test
  - Acceptance: return_rate_pct = returned / (completed + returned) * 100;
    highest_return_category = {"category", "return_rate_pct"} with same formula
    per category; categories with no returned lines have rate 0.
  - Test: synthetic data, incl. category with zero returns.
- [ ] T4 - orders.py: order counts, average/median order value, busiest_weekday with first test
  - Acceptance: `orders` = distinct order_ids (any status); orders with
    revenue = orders with ≥1 completed line; average_order_value = revenue /
    orders with revenue; median_order_value = median of per-order revenue
    (mean of middle two for even count); busiest_weekday = weekday name of
    the day with most orders with revenue (alphabetical tie-break).
  - Test: synthetic data incl. even-count median and weekday mapping.
- [ ] T5 - customers.py: customers, repeat_customers, repeat_customer_pct with first test
  - Acceptance: customers = customers with ≥1 order with revenue;
    repeat_customers = of those, ≥2 orders with revenue; repeat_customer_pct
    = repeat_customers / customers * 100.
  - Test: synthetic data.
- [ ] T6 - growth.py: q4_vs_q3_growth_pct, discounted_revenue_share_pct, average_discount_pct with first test
  - Acceptance: q4_vs_q3_growth_pct = (Oct-Dec revenue − Jul-Sep revenue) /
    Jul-Sep revenue * 100; discounted_revenue_share_pct = revenue of completed
    lines with discount > 0 / total revenue * 100; average_discount_pct = mean
    discount_pct of completed lines with discount > 0.
  - Test: synthetic data.
- [ ] T7 - main.py: assemble answers.json (exactly 17 keys, rounded, numeric types) with first test
  - Acceptance: running `python3 analysis/main.py` writes answers.json in the
    repo root with exactly the 17 keys from the goal, money values as numbers
    with 2 decimals, percentages as numbers with 1 decimal, top_products as
    [[product, revenue], ...], revenue_by_month with all 12 keys.
  - Test: key set, JSON types, values finite.
- [ ] T8 - report.py: generate report.md (heading order, tables, recommendations) with first test
  - Acceptance: running `python3 analysis/report.py` writes report.md with the
    7 headings in the exact order, month table with 12 rows in order
    2025-01..2025-12, regions table highest first, top-5 products highest
    first, returns + customers figures, ≥3 recommendation bullets (full
    sentences). All figures in report.md equal the answers.json values.
  - Test: heading order, table row counts, figures match answers.json.
- [ ] T9 - final check: rerun pipeline, full test suite, validate answers.json and report.md, data unchanged
  - Acceptance: full pipeline runs clean, all tests pass, answers.json has
    exactly 17 keys, report.md exists with the required headings, `git status`
    shows data/orders.csv unchanged.

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: (none)
- Last evidence: (none)
- Open questions: (none)
