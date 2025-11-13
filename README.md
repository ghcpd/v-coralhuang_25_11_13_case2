# Locale Drift Demo

This repository demonstrates a multi-layer localization drift problem and provides both a legacy buggy demo and a fixed app implementation with tests and tooling.

Structure
- `legacy_buggy_demo/` — The original intentionally buggy demo (preserved as-is). Run with `python run_legacy.py`.
- `src/fixed_app/` — A refactored, fixed app that addresses SPA, locale synchronization, datepicker locale, and cache headers. Run with `python run_fixed.py`.
- `tests/` — Pytest tests for both legacy and fixed apps.
- `requirements.txt`, `Dockerfile`, `setup.sh`, `run_test.sh`, `run_test.bat` for environment and reproducible testing.

How to run
- Linux/macOS:
  - ./setup.sh
  - ./run_test.sh
- Windows:
  - run_test.bat

What this repo demonstrates
- Backend/frontend locale desynchronization (legacy)
- SPA partial rendering that doesn't reformat timestamps (legacy)
- Datepicker always configured for English (legacy)
- Missing `Vary: Accept-Language` causing caching leaks (legacy)

What the fixed app does
- Consistent locale selection (session > Accept-Language)
- `Vary: Accept-Language` header for HTML responses
- JS updates moment.locale and reformat timestamps on locale change
- SPA partial injections re-run formatting and datepicker initialization
- Datepicker formats and language driven by `data-` attributes and current locale

Notes
- Legacy tests are included and the test suite marks expected failing tests for the legacy demo so they do not break the overall pass criteria. Fixed app tests are designed to pass.
- Future work: Add Playwright end-to-end tests to validate client-side behavior.
