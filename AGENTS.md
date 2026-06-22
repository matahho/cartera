# AGENTS.md

This file provides guidance to Agents for Coding when working with code in this repository.

## Project Overview

Cartera Core is a Django backend for portfolio management and financial reporting. It handles portfolio performance, NAV/AUM calculations, securities, trade/action processing, broker imports, accounting reports, and PDF/Excel exports.



## Commands

All commands must be run from `src/` (or with `PYTHONPATH` pointing there).

```bash
# Run all tests
cd src && pytest

# Run a single test file
cd src && pytest securities/tests/test_price.py

# Run a single test
cd src && pytest portfolios/tests/test_portfolio_analyzer.py::TestClassName::test_method_name

# Run tests with coverage
cd src && pytest --cov

# Lint
flake8 src/

# Format
black --skip-string-normalization src/

# Run Django dev server
cd src && python manage.py runserver --settings=core.settings.local

# Apply migrations
cd src && python manage.py migrate

# Django shell (with pre-imported context)
cd src && python manage.py shell_plus
```

Pre-commit hooks run `black`, `flake8`, and `double-quote-string-fixer` automatically on commit.

## String convention

Use **single quotes** everywhere. The `double-quote-string-fixer` pre-commit hook enforces this — it will reject commits with double-quoted strings.

## Code style

- `max-line-length = 120`
- Migrations, `settings/`, `__init__.py`, and `snapshots/` are excluded from flake8
- `black` is used with `--skip-string-normalization`

## Architecture

### Django apps

| App | Purpose |
|-----|---------|
| `core` | Settings, URL routing, Celery config, middlewares, Redis client |
| `accounts` | User model (`enigma_id` PK), JWT auth, portfolio manager statistics |
| `portfolios` | Portfolio CRUD, NAV/TWRR/MWRR calculations, statistics, exporters |
| `securities` | Securities master data, price tracking, performance, market logs |
| `actions` | Multi-table inheritance base for all financial actions |
| `actions.*` | Sub-apps: buys, sales, deposits, withdrawals, DPS, capital raises, etc. |
| `action_importers` | Excel importers for DDN and DARA broker formats |
| `balance` | Cash balance change log |
| `units` | Fund unit change log |
| `commissions` | Trade commission structures and cashbacks |
| `brokers` | Broker master data |
| `receivables` | Receivable tracking (DPS payouts, stock rights, etc.) |
| `notifications` | User notifications |
| `xtra` | External market data caching (coins, USD, market indices via Redis) |
| `accounting` | Full double-entry accounting (ledger, chart of accounts, invoices, etc.) |

### Authentication

JWT tokens are **not validated locally** in production. `CarteraJWTAuth` (in `accounts/auth.py`) calls out to `ENIGMA_AUTH_SERVICE_BASE_URL` (the enigma-core service) to validate tokens and check `has_cartera_access`. In tests, `CarteraJWTLocalAuth` is substituted (`core/settings/test.py`) to validate tokens locally without the external call.

Two Django admin sites exist: `superuser_admin_site` at `/admin/` and `pm_admin_site` at `/pm-admin/`.

### Actions (multi-table inheritance)

`BaseAction` (`actions/models.py`) is the parent of all financial events (buy, sale, deposit, withdrawal, DPS, capital raise, option settlement, stock right, underwrite, etc.). Each sub-app defines its own model inheriting from `BaseAction`. The `BaseAction.prefetch_subclasses()` helper resolves the concrete type at query time.

Saving or deleting any action automatically triggers statistics recalculation for the owning portfolio and portfolio manager (via signals in `actions/models.py`).

### Portfolio performance calculation

The central object is `PortfolioPerformanceAnalyzer` (`portfolios/portfolio_analyzer.py`). It uses:

- `CalculationContext` (`portfolios/portfolio_calculation_context.py`) — shared context holding all actions for a portfolio up to a target datetime
- `PortfolioNAVCalculator` (`portfolios/nav_calculator/`) — calculates NAV across all asset types
- TWRR, MWRR, daily/monthly/annual returns are computed on the analyzer after `calculate()` is called

`SecurityPerformance` (`securities/security_performance.py`) tracks per-security cost basis, volume, and PnL. It is mutated by **visitors** (`securities/visitors/`) implementing the visitor pattern for each action type (stock, option, stock right have separate visitors).

### Celery queues

Tasks are routed to named queues. Each has a dedicated worker process type (see `start.sh`):

| Queue | Worker | Content |
|-------|--------|---------|
| `default` | `worker` | General tasks |
| `securities` | `securities_worker` | Security list, prices, market logs |
| `portfolio` | `portfolio_worker` | Portfolio statistics snapshots |
| `accounts` | `accounts_worker` | Portfolio manager statistics |
| `importers` | `importers_worker` | Broker import tasks |

Kafka consumers handle DPS and capital raise events as separate processes (`dps_consumer`, `capital_raise_consumer`).

### External services (configured via env vars)

- `ENIGMA_AUTH_SERVICE_BASE_URL` - auth validation
- `ENIGMA_SECURITY_CORE_BASE_URL` — security option/fund details, security master data, DPS/capital raise lists
- `PRESTO_BASE_URL` — live market indices

### Settings

Settings split by environment under `core/settings/`:
- `base.py` — shared settings, all env var reads
- `test.py` — overrides auth to `CarteraJWTLocalAuth`, sets `IS_TEST_ENVIRONMENT=True`, `TIME_ZONE='UTC'`, `CELERY_TASK_ALWAYS_EAGER=True`
- `local.py`, `development.py`, `staging.py`, `production.py`

`pytest.ini` sets `DJANGO_SETTINGS_MODULE=core.settings.test`.

### Databases

- PostgreSQL (`default`) — all application data
- Redis — Django cache (db 3), price cache (db 9, `PRICE_REDIS_DB_DB_NUMBER`)
- MongoDB — portfolio snapshots (`SNAPSHOTS_MONGO_*`)

### API structure

REST API is versioned: `api/v1/`. Key namespaces: `portfolios`, `accounts`, `commissions`, `brokers`. Each app follows the pattern `api/v1/{serializers,views,urls}.py`. The `ledger/` prefix serves the accounting app's template-based views.

drf-spectacular provides OpenAPI schema at `/api/schema/` and Swagger UI at `/api/schema/swagger-ui/`.

### Test fixtures

Global fixtures are registered in `src/conftest.py` via `pytest_plugins`. Each app exposes fixtures under `{app}.tests.fixtures`. Use `model_bakery` for creating model instances in tests.

Snapshot tests use `syrupy` — run `pytest --snapshot-update` to regenerate snapshots.


## Engineering Rules

- Treat portfolio performance formulas as high-risk financial logic.
- Do not change TWRR, MWRR, NAV, AUM, or commission semantics without focused tests.
- Prefer existing analyzer, calculator, importer, exporter, and serializer patterns.
- Keep domain calculations separate from HTTP serializers/views and export formatting.
- When changing API response shapes, check snapshots intentionally.