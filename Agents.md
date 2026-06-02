# AGENTS.md

## Project Overview

Cartera Core is a Django backend for portfolio management and financial reporting. It handles portfolio performance, NAV/AUM calculations, securities, trade/action processing, broker imports, accounting reports, and PDF/Excel exports.

## Architecture Map

- `src/portfolios/`: portfolio models, statistics, NAV/AUM, TWRR/MWRR, fiscal-year metrics, portfolio exports.
- `src/securities/`: securities, prices, security-level performance, analyzers, Kardex/PTD reports, security exports.
- `src/actions/`: portfolio events such as trades, deposits, withdrawals, DPS, capital raises, receivables, financial costs, and option settlements.
- `src/action_importers/`: broker/DDN Excel importers and trade import workflows.
- `src/accounts/`: portfolio-manager aggregation, statistics APIs, auth, manager-level performance views.
- `src/accounting/`: accounting models, reports, templates, and financial statements.

## Engineering Rules

- Treat portfolio performance formulas as high-risk financial logic.
- Do not change TWRR, MWRR, NAV, AUM, or commission semantics without focused tests.
- Prefer existing analyzer, calculator, importer, exporter, and serializer patterns.
- Keep domain calculations separate from HTTP serializers/views and export formatting.
- When changing API response shapes, check snapshots intentionally.