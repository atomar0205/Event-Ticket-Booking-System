# Test Report

Run date: 2026-12-13

## Backend

- Command: `python -m pytest -v --cov=app --cov-report=term-missing -p no:cacheprovider`
- Runtime: Python 3.13.3, pytest 8.3.4, pytest-cov 6.0.0
- Result: **18 passed**
- Total statement coverage: **81%**
- Warning: Starlette's `BlockingPortal` alias emits a deprecation warning through the installed TestClient dependency.

The suite covers registration and login, admin invite enforcement, event creation and search, booking validation, cancellations, seat restoration, price snapshots, concurrent bookings without overselling, and admin-only Community group-plan deletion. The concurrent booking test exposed a seat-list truncation bug during this run; the implementation was corrected and the full suite passed afterward.

## Frontend

- Command: `npm test`
- Runtime: Node.js 22.15.1, Vitest 2.1.9
- Result: **6 passed across 3 test files**

## Production build

- Command: `npm run build`
- Result: **passed** (Vite 6.4.6)
