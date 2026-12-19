# Plan

Goal:
Work in this repository. orderdesk.py keeps a small shop's products, stock,
price rules and orders in module-level dictionaries. Restructure it into a
package `shop/` of six modules with one responsibility each, then make
orderdesk.py a thin layer over that package, and add one new feature: orders
saved to a JSON file. Python 3.9, standard library only. Modify only
orderdesk.py, shop/*.py and tests/test_*.py, except tests/test_orderdesk.py,
which must keep passing unchanged. Do not change the Makefile.

Every amount is integer cents. The behaviour of orderdesk.py stays exactly as
it is (read it and tests/test_orderdesk.py first); the package's rules below
are the same rules.

shop/errors.py
  ShopError(Exception); UnknownProduct(ShopError, KeyError);
  UnknownOrder(ShopError, KeyError); InvalidOrder(ShopError, ValueError)
  (an empty item list, or a quantity that is not an int >= 1; bool is not an
  int here); OutOfStock(ShopError); InvalidTransition(ShopError).

shop/catalog.py
  Product: frozen dataclass with sku (str), name (str), price (int cents).
  Catalog(): add(product) raises ValueError for an empty sku, a price that is
  not an int >= 0, or a sku already there; get(sku) returns the Product or
  raises UnknownProduct; `sku in catalog` works.

shop/pricing.py
  QuoteLine: dataclass with sku, quantity, unit_price, subtotal, discount, total.
  Quote: dataclass with lines (a list of QuoteLine), subtotal, discount, total.
  PricingRule: abstract base class with one abstract method
      discount(self, line) -> int
  which gets a QuoteLine whose discount is 0 and total equals subtotal, and
  returns the cents this rule takes off that line (0 if it does not apply).
  PricingRule() takes no arguments: a rule written elsewhere subclasses it
  and implements only discount().
  PercentOff(sku, percent): subtotal * percent // 100; percent an int 1-100.
  BuyXGetYFree(sku, buy, free): quantity // (buy + free) * free * unit_price;
  buy and free ints >= 1.
  BulkPrice(sku, min_qty, unit_price): from min_qty units on, each unit costs
  unit_price: quantity * (line unit price - unit_price), and 0 below min_qty
  or if unit_price is not lower; min_qty an int >= 1, unit_price an int >= 0.
  The three constructors raise ValueError for other values. A rule applies
  only to lines of its sku.
  rule_from_dict(data) turns orderdesk's rule dicts ({"type": "percent" |
  "buy_x_get_y" | "bulk", ...}) into these rules; ValueError for an unknown
  type, a missing key or a bad value.
  PriceCalculator(catalog, rules=()): add_rule(rule); quote(items) takes
  (sku, quantity) pairs and returns a Quote. It checks the items in order
  (InvalidOrder or UnknownProduct for the first bad one; InvalidOrder if
  there are none), merges repeated skus into one line in order of first
  appearance, and gives each line the largest discount of all its rules,
  never less than 0 and never more than the line's subtotal. Quote totals are
  the sums of the lines'. It must work with any PricingRule subclass, not
  just these three.

shop/inventory.py
  Inventory(): add_stock(sku, qty) (ValueError unless qty is an int >= 1);
  on_hand(sku), reserved(sku), available(sku) = on_hand - reserved (0 for a
  sku it has never seen). reserve(items), release(items) and commit(items)
  take (sku, qty) pairs (repeated skus add up). reserve is all or nothing:
  OutOfStock and no change if any sku has fewer available units. release
  gives reserved units back; commit ships them (on_hand and reserved both
  drop). Both raise ValueError and change nothing if a sku has fewer units
  reserved than asked.

shop/orders.py
  OrderStatus: Enum with PLACED = "placed", PAID = "paid", SHIPPED = "shipped",
  CANCELLED = "cancelled".
  Order: dataclass with id (str), status (OrderStatus), quote (Quote) and
  history (a list of (status value str, timestamp) tuples, oldest first).
  OrderRepository: abstract base class with abstract methods save(order)
  (insert, or replace the order with the same id), get(order_id) (an Order,
  or UnknownOrder) and list() (every Order, sorted by id).
  OrderService(calculator, inventory, repository, clock): clock() returns the
  timestamp for history entries.
    place(items) -> Order: quote, then reserve the quote's quantities, then
      save a new PLACED order with history [("placed", clock())]. Ids are
      "O-0001", "O-0002", ...: one more than the highest number among the
      repository's orders. On any error nothing is reserved or saved.
    pay(order_id): PLACED -> PAID. ship(order_id): PAID -> SHIPPED, and
      commits the order's quantities. cancel(order_id): PLACED or PAID ->
      CANCELLED, and releases them. Any other move raises InvalidTransition and
      changes nothing. Each returns the Order, with (new status, clock())
      appended to its history, after saving it to the repository.
    get(order_id) -> Order. Every call with an unknown id raises UnknownOrder.
  The service reads orders from the repository for every call and works with
  any OrderRepository subclass.

shop/storage.py
  InMemoryOrderRepository() and JsonFileOrderRepository(path), both
  OrderRepository subclasses. The JSON one keeps every order in one JSON
  document at path (str or pathlib.Path), written on every save; a missing
  file means no orders, and reading never creates it. An Order read back
  compares equal (==) to the one saved: status an OrderStatus, quote a Quote
  of QuoteLines, history a list of tuples. Two repositories on the same path
  see each other's saves.

Structure (the hidden checks test these):
- Imports inside the package go one way only: errors imports nothing from
  shop; catalog only errors; pricing only errors and catalog; inventory only
  errors; orders only errors, catalog, pricing and inventory; storage may
  import any of them. Nothing imports storage except orderdesk.py and tests.
- Only storage.py touches files: no other module in shop imports json, os,
  pathlib, io, shutil, tempfile or pickle, or calls open().
- No module in shop imports time or datetime; the clock is passed in.
- No state shared between instances: two Catalogs, PriceCalculators,
  Inventories, services or repositories never see each other's data (except
  two JSON repositories on one file).
- orderdesk.py keeps every function and both exception names, with the same
  behaviour, but keeps no rules of its own: it builds the shop objects (in
  reset() too) and translates calls and results. Its OutOfStock and
  InvalidTransition are shop.errors' classes, and it does no arithmetic (no
  *, /, //, -, % and no augmented assignment such as +=).

Process:
1. Before editing, write a plan naming the modules in the order you will
   build them.
2. Build the package one module at a time, each with its own test file in
   tests/ (tests/test_catalog.py, tests/test_pricing.py, ...): a few tests of
   its main rules and errors, and among them a PricingRule subclass of your
   own and a JSON round trip of a paid order.
3. Rewrite orderdesk.py on top of the package last.
4. Run `make test` after every step; it must pass at the end.
5. Report the modules, the test output and anything you are unsure about.

Status: done
Next: (none)

## Acceptance criteria
- `make test` passes: tests/test_orderdesk.py unchanged and green, plus
  tests/test_errors.py, test_catalog.py, test_pricing.py, test_inventory.py,
  test_orders.py, test_storage.py.
- Package `shop/` exists with errors.py, catalog.py, pricing.py, inventory.py,
  orders.py, storage.py, matching the rules in the goal above (all amounts
  integer cents).
- Structure rules hold (hidden checks): one-way imports (errors <- catalog <-
  pricing; errors <- inventory; errors/catalog/pricing/inventory <- orders;
  storage may import all); only storage.py imports json/os/pathlib/io/shutil/
  tempfile/pickle or calls open(); no module in shop imports time/datetime;
  no state shared between instances (except two JSON repos on one file).
- orderdesk.py keeps every public function and both exception names with the
  same behaviour, keeps no rules of its own, builds the shop objects (in
  reset() too), aliases OutOfStock/InvalidTransition to shop.errors', and
  does no arithmetic (no * / // - % and no +=).
- New feature: JsonFileOrderRepository stores every order in one JSON
  document at the path, written on every save; missing file = no orders;
  reading never creates the file; orders read back compare equal.

## Tasks
- [x] T0 - Break the goal into small tasks (planning only) — done
- [x] T1 - shop/errors.py: ShopError, UnknownProduct, UnknownOrder, InvalidOrder,
      OutOfStock, InvalidTransition; tests/test_errors.py smoke test — verify: make test
- [x] T2 - shop/catalog.py: Product (frozen dataclass), Catalog.add/get/__contains__;
      tests/test_catalog.py — verify: make test
- [x] T3 - shop/pricing.py part 1: QuoteLine, Quote dataclasses, PricingRule ABC;
      tests/test_pricing.py smoke test — verify: make test
- [x] T4 - shop/pricing.py part 2: PercentOff, BuyXGetYFree, BulkPrice,
      rule_from_dict; discount maths + constructor errors in tests/test_pricing.py —
      verify: make test
- [x] T5 - shop/pricing.py part 3: PriceCalculator.add_rule/quote (validation order,
      merging, max discount clamped to subtotal, totals); tests incl. a custom
      PricingRule subclass — verify: make test
- [x] T6 - shop/inventory.py part 1: add_stock, on_hand, reserved, available;
      tests/test_inventory.py — verify: make test
- [x] T7 - shop/inventory.py part 2: reserve (all-or-nothing), release, commit;
      tests incl. repeated skus and no-change-on-error — verify: make test
- [x] T8 - shop/orders.py part 1: OrderStatus, Order dataclass, OrderRepository ABC;
      tests/test_orders.py smoke test — verify: make test
- [x] T9 - shop/orders.py part 2: OrderService.place + get; id "O-0001"... above the
      highest repo number, nothing reserved/saved on error — verify: make test
- [x] T10 - shop/orders.py part 3: pay/ship/cancel transitions, history append,
      commit on ship, release on cancel, InvalidTransition/UnknownOrder —
      verify: make test
- [x] T11 - shop/storage.py part 1: InMemoryOrderRepository;
      tests/test_storage.py (save/replace, get, sorted list) — verify: make test
- [x] T12 - shop/storage.py part 2: JsonFileOrderRepository;
      tests/test_storage.py incl. JSON round trip of a paid order, missing file,
      read never creates the file, two repos on one path — verify: make test
- [x] T13 - Rewrite orderdesk.py as a thin layer over shop/* (no rules, no
      arithmetic, shop.errors exceptions, reset() builds objects);
      tests/test_orderdesk.py must pass unchanged — verify: make test
- [x] T14 - Full check: make test + grep-based structure checks (import direction,
      file/time imports, no arithmetic in orderdesk.py); fix any violations —
      verify: make test

Notes: unittest discover picks up new tests/test_*.py automatically, so no test
registration is needed anywhere. Build order: errors -> catalog -> pricing ->
inventory -> orders -> storage -> orderdesk rewrite. Only orderdesk.py, shop/*.py
and tests/test_*.py (except tests/test_orderdesk.py) may change; Makefile stays.

## Policy
- One task per session. Target <= 10% of the context window per task, never more than 20%.
- One task: one function, one test group or one fix, ~10-40 minutes. Size the plan to the goal (one function with tests: 2-4 tasks).
- A task's verify runs what it changed: a task that implements code adds a first test of it (a smoke test is enough).
- Tests run in the task that writes them: register new tests with the runner in that same task.
- Checkpoint with `bonsai checkpoint` after each unit of work and before stopping.

## Handoff
- Read ranges: orderdesk.py:1-223, tests/test_orderdesk.py:1-138 (T0)
- Last evidence: state.json lists T1-T14, all pending; T0 done
- Open questions: none
