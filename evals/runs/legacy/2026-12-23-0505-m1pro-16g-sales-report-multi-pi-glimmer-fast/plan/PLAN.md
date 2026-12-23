# Plan

Goal: from `data/orders.csv` (1138 data rows, see README.md for the known
export problems), produce in the repository root `answers.json` (exactly the
17 keys in the goal, money to cents, percentages to 1 decimal, round half up,
completed lines only for revenue) and `report.md` (headings in the specified
order, figures identical to answers.json). Scripts go in `analysis/`, data
unchanged. Stdlib-only Python 3.9.

## Design decisions (fixed here so later tasks do not redesign)

- One module `analysis/analyze.py`, stdlib only (`csv`, `json`, `datetime`,
  `decimal`, `collections`). Tests: `analysis/test_analyze.py` using `unittest`,
  run with `python3 -m unittest discover -s analysis -v`.
- Cleaning (`load_rows` / `clean_rows`): dedup on the raw row tuple (all fields,
  before normalisation) so exactly-identical lines count once; strip and
  title-case `region` (East/North/South/West); `parse_price` strips a leading
  `€`; blank `discount_pct` -> `Decimal('0')`. Cleaned rows: dicts with
  `unit_price` and `discount_pct` as `Decimal`, `quantity` as `int`.
- Money is `Decimal` end to end; `line_revenue = quantity * unit_price *
  (100 - discount_pct) / 100`. Rounding only at the final figure:
  `round_money` quantises to `0.01`, `round_pct` to `0.1`, both
  `ROUND_HALF_UP`; JSON values are `float()` of the rounded Decimal.
- Each metric function takes the cleaned rows and returns its final rounded
  value (money/pct) except `best_month`/`busiest_weekday` (str) and
  `order_values` (raw `Decimal` per order_id). "With revenue" = order with at
  least one completed line. `orders` counts distinct order_ids of any status.
- Tie-breaks: `best_month` earliest month on a tie; `busiest_weekday` earliest
  in Monday..Sunday order; `highest_return_category` highest rate, then
  alphabetical category. Order date for an order = its first line's
  `order_date` (all lines of an order share it).
- `build_answers(rows)` assembles the 17 keys in the exact spec order, always
  emitting all 12 months (`2025-01`..`2025-12`) and all four regions.
  `main()` reads `data/orders.csv` relative to the repo root (resolve from
  the script's parent's parent), writes `answers.json`; T7 extends `main()` to
  also write `report.md`.
- `render_report(answers)` builds the Markdown from the answers dict only, so
  report figures cannot drift: headings in spec order; month table 12 rows in
  order; region table sorted by revenue descending; top five products highest
  first; money as `€X,XXX.XX`, percentages `X.X%`; at least three full-sentence
  recommendation bullets derived from the figures.

## Acceptance criteria
- [x] T1 Cleaning: duplicates removed, regions normalised, `€` prices and blank discounts parsed; line revenue formula correct; tests pass.
- [x] T2 `orders`, `revenue`, `revenue_by_month` (12 keys), `best_month`, `revenue_by_region` (4 keys), `top_products` (5, highest first) correct on fixture data; tests pass.
- [x] T3 `return_rate_pct`, `highest_return_category`, `discounted_revenue_share_pct`, `average_discount_pct` correct (completed/returned only where specified); tests pass.
- [x] T4 `average_order_value`, `median_order_value` (even count = mean of middle two), `q4_vs_q3_growth_pct` correct; tests pass.
- [x] T5 `customers`, `repeat_customers`, `repeat_customer_pct`, `busiest_weekday` correct on orders with revenue; tests pass.
- [x] T6 `answers.json` generated: exactly the 17 keys, numbers not strings, half-up rounding, all months/regions present; `python3 -m json.tool answers.json` succeeds.
- [x] T7 `report.md` generated with the 8 headings in order, month table (12 rows), region table highest first, top 5 products, returns and customer figures matching answers.json, >=3 full-sentence recommendation bullets.
- [x] T8 Full suite passes, script runs clean, `git diff -- data/` empty (data unchanged), `answers.json` and `report.md` present and consistent.

## Tasks
- [x] T0 - Break the goal into small tasks (planning only)
- [x] T1 - Cleaning helpers: dedup, region normalisation, price/discount parsing, line_revenue; first tests. verify: `python3 -m unittest discover -s analysis -v`
- [x] T2 - Revenue aggregations: orders, revenue, by month, best month, by region, top products; tests. verify: same
- [x] T3 - Returns and discounts: return rate, highest-return category, discounted share, average discount; tests. verify: same
- [x] T4 - Order-level values: order_values, average, median, Q4 vs Q3 growth; tests. verify: same
- [x] T5 - Customers and weekday: customers, repeat customers, repeat pct, busiest weekday; tests. verify: same
- [x] T6 - Assemble answers.json: build_answers (17 keys, half-up), main() writes answers.json. verify: tests + run script + json.tool
- [x] T7 - Generate report.md: render_report, headings/tables/bullets; main() writes report.md. verify: tests + run script + heading check
- [x] T8 - Final end-to-end check: full suite, script, consistency, data unchanged. verify: suite + run + `git diff --exit-code -- data/`

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: README.md:1-30, data/orders.csv:1-20 (1138 data rows)
- Last evidence: (none)
- Open questions: (none)
