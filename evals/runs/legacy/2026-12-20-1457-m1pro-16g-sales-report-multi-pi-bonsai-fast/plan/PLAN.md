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

Status: done
Next: (none)

## Acceptance criteria
- T1: `load_clean_rows` reads data/orders.csv; no duplicate lines remain; every region is exactly one of East/North/South/West; no unit_price starts with "€"; no blank discounts (blank = 0). `python3 -m unittest discover -s tests` passes.
- T2: line revenue = quantity * unit_price * (100 - discount_pct) / 100, completed lines only, no rounding until the final figure. `revenue_by_month` has all 12 months "2025-01".."2025-12", `revenue_by_region` the four regions, `top_products` five pairs highest first. Unit tests pass.
- T3: `orders` = distinct order_ids (any status); average/median order value computed over orders with revenue; even count uses the mean of the middle two; `busiest_weekday` is a full weekday name. Unit tests pass.
- T4: `customers` = customers with >=1 order with revenue; `repeat_customers` = of those, >=2 orders with revenue; `repeat_customer_pct` = ratio * 100, one decimal, round half up. Unit tests pass.
- T5: `return_rate_pct` = returned / (completed + returned) * 100; `highest_return_category` same formula per category; `q4_vs_q3_growth_pct` = (Oct-Dec - Jul-Sep) / Jul-Sep * 100; `discounted_revenue_share_pct` = discounted completed revenue / total revenue * 100; `average_discount_pct` = mean discount_pct of completed lines with discount > 0. Unit tests pass.
- T6: answers.json has exactly the 16 required keys; money rounded to cents, percentages to one decimal, round half up; report.md has the 8 headings in order, month/region/product tables, at least three recommendation bullets, figures matching answers.json. Unit tests pass; both files written to repo root.
- T7 (final): full test suite passes; answers.json and report.md exist in the repo root; data/orders.csv unchanged (git diff clean; md5 c7bfde946d18f7bfe320079753203704).

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [x] T1 - clean the export: load_clean_rows in analysis/clean.py (dedupe identical lines, normalise region, strip € , blank discount = 0); first test in tests/test_clean.py
- [x] T2 - line revenue and core aggregations: line_revenue + aggregate (total revenue, revenue_by_month, best_month, revenue_by_region, top_products) in analysis/metrics.py; first test in tests/test_metrics.py
- [x] T3 - order-level figures: distinct orders, orders with revenue, average_order_value, median_order_value, busiest_weekday in analysis/metrics.py; first test in tests/test_orders.py
- [x] T4 - customer figures: customers, repeat_customers, repeat_customer_pct in analysis/metrics.py; first test in tests/test_customers.py
- [x] T5 - returns and discounts: return_rate_pct, highest_return_category, q4_vs_q3_growth_pct, discounted_revenue_share_pct, average_discount_pct in analysis/metrics.py; first test in tests/test_returns.py
- [x] T6 - produce answers.json and report.md: analysis/run.py orchestrates clean + metrics, round half up, write both deliverables; first test in tests/test_outputs.py
- [x] T7 - final check: full test suite, deliverables present, data/orders.csv unchanged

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

## Notes
- Python 3.9, no pytest: tests use stdlib `unittest`, run with `python3 -m unittest discover -s tests`.
- Repo is a git checkout: `git diff --quiet -- data` verifies the data was not modified.
- data/orders.csv: 1138 data rows; 25 exact duplicate lines; statuses: 953 completed, 113 returned, 72 cancelled; all dates in 2025; quantities 1-4; regions appear in many cases/whitespace variants ("north", " North", "NORTH "); some unit prices have a leading "€"; blank discount_pct is common.
