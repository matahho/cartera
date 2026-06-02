---
name: portfolio-performance-auditor
description: Use when changing, reviewing, debugging, or testing portfolio performance calculations, including TWRR, MWRR, NAV, AUM, gains, fiscal-year metrics, performance charts, and statistics recalculation.
---

# Portfolio Performance Auditor

Use this skill to protect the correctness of portfolio performance reporting. Treat changes here as high-risk financial logic, even when the code diff looks small.

## Start Here

- Inspect the relevant calculation path before editing:
  - `src/portfolios/portfolio_analyzer.py`
  - `src/accounts/analyzer.py`
  - `src/portfolios/nav_calculator/`
  - `src/portfolios/cash_flow_interval.py`
  - `src/portfolios/models/portfolio_statistics.py`
  - `src/portfolios/statistics_management.py`
- Check related API/reporting surfaces when changing calculated fields:
  - `src/portfolios/api/`
  - `src/accounts/api/v1/views/statistics.py`
  - `src/portfolios/exporters/`
- Prefer existing analyzer, NAV calculator, and model patterns over introducing a parallel formula path.

## Review Checklist

- Confirm whether the metric is portfolio-level or portfolio-manager-level; these flows are similar but not interchangeable.
- Preserve the distinction between `total_nav`, `total_nav_minus_commission`, `aum`, and `aum_minus_commission`.
- Preserve the distinction between TWRR and MWRR, including daily, monthly, annual, and fiscal-year variants.
- Verify cash-flow treatment at interval boundaries before changing return formulas.
- Check how commissions affect values, realized PnL, unrealized PnL, and "minus commission" fields.
- Consider empty portfolios, zero NAV, negative balance, missing prices, same-day actions, and fiscal-year boundaries.
- Avoid rounding early unless the surrounding code already does so; financial rounding should be explicit and tested.

## Testing

- Add or update focused tests for any formula or edge-case change.
- Prefer existing tests and fixtures in:
  - `src/portfolios/tests/test_twrr.py`
  - `src/portfolios/tests/test_portfolio_statistics_model.py`
  - `src/portfolios/tests/test_portfolio_statistics_API.py`
  - `src/portfolios/tests/test_portfolio_performance_chart.py`
  - `src/accounts/tests/test_portfolio_manager_statistics.py`
  - `src/accounts/tests/test_portfolio_manager_performance_chart.py`
- If API response snapshots change, explain why the financial output changed before updating snapshots.
- Run the narrowest relevant pytest target first; broaden to portfolio/account statistics tests when calculation behavior changes.

## Output Expectations

- State which financial invariant or formula is being preserved.
- Call out any changed metric semantics explicitly.
- Do not present a calculation change as a refactor if output values can change.
