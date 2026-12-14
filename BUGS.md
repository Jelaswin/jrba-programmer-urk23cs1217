# Billing Module Bugs (`billing.py`)

| # | Function | What goes wrong | Cause in the code | Fix | How I found it |
| --- | --- | --- | --- | --- | --- |
| 1 | `round_up_kg` | Fractional weights were rounded down (e.g., `2.3` returned `2`). | `int(weight_kg)` truncates the decimal part instead of rounding up. | Used `math.ceil(weight_kg)` with `max(kg, 1)`. | Wrote a failing pytest test for `round_up_kg(2.3) == 3`. |
| 2 | `chargeable_weight` | Lower actual weight was selected instead of higher volumetric weight. | `min(actual_kg, volumetric)` was used instead of `max(...)`. | Changed `min(actual_kg, volumetric)` to `max(actual_kg, volumetric)`. | Wrote a failing pytest test with actual weight `2` kg and volumetric weight `4.8` kg (`40 x 30 x 20 / 5000`). |
| 3 | `parse_amount` | Comma-separated amounts such as `"Rs 1,250"` raised `ValueError`. | Commas were not removed before calling `int(cleaned)`. | Added `.replace(",", "")` before `.strip()` and `int(cleaned)`. | Wrote a failing pytest test for `parse_amount("Rs 1,250") == 1250`. |
| 4 | `discount_percent` | Exact slab boundaries (`5000` and `20000`) did not receive discounts. | `monthly_amount > minimum` excluded the minimum threshold itself. | Changed `>` to `>=` (`monthly_amount >= minimum`). | Wrote failing pytest boundary tests for `5000` and `20000`. |
| 5 | `add_line` | Separate calls without a `lines` argument shared the same list. | Mutable default argument `lines=[]` is shared across function calls. | Changed default to `lines=None` and initialized `lines = []` inside the function when `lines is None`. | Wrote a failing pytest test calling `add_line` twice without passing a `lines` list. |
| 6 | `invoice_total` | The first invoice line was omitted from the subtotal. | Loop used `range(1, len(lines))`, skipping index `0`. | Changed the loop to `range(0, len(lines))` so index `0` is included. | Wrote a failing pytest test with two invoice lines (`3000` and `2500`). |
