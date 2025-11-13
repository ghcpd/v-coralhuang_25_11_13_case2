# Locale Drift Demo (Legacy + Fixed)

This repository contains a small Flask-based demo that illustrates multi-layer localization drift issues between the backend and the frontend (Moment.js and bootstrap datepicker), and a fixed app demonstrating how to remedy them.

- `legacy_buggy_demo/` — The original intentionally buggy version kept intact for reference.
- `fixed_app/` — A fixed, modular rework that synchronizes locale state and corrects caching and UI behavior.

Why this is useful: The demo explains how small inconsistencies — lack of client-side locale updates, SPA fragments not reformatting timestamps, datepicker language hardcoded, and missing `Vary: Accept-Language` — can cause confusing mixed-locale UIs.

Running tests
------------

Linux/macOS:

1. Setup environment: `./setup.sh`
2. Run tests: `./run_test.sh`

Windows:

1. Launch PowerShell and run: `run_test.bat`

Running the demo apps
---------------------

You can run the legacy buggy demo or the fixed app independently:

- Legacy app (original buggy behavior):
  - `python run_legacy.py` (or `python app.py` if you run from the root where the original `app.py` exists)

- Fixed app: (implements consistent locale handling, SPA reformatting, and Vary headers):
  - `python run_fixed.py`

Open a browser and visit `http://127.0.0.1:5000/` after starting either app to explore the UI.

Docker
------

Build and run the container (runs pytest as part of container start):

  docker build -t locale-drift-demo .
  # Container runs tests and exits

Project layout
--------------

- `legacy_buggy_demo/`
  - `app.py`, `templates/`, `static/` — original buggy demo
- `fixed_app/`
  - `__init__.py`, `views.py`, `templates/`, `static/` — fixed version
- `tests/` — pytest test suite covering both legacy and fixed behavior
- `requirements.txt`, `Dockerfile`, `run_test.*`, `setup.sh`

Notes
-----

- Legacy tests are `xfail` to show the known, intentionally present bugs; they must execute and demonstrate the issue.
- Fixed app tests verify correct behavior including `Vary` header presence, JS code that resets Moment.js locale and re-runs formatting on locale change and partial injection, and datepicker locale-sensitive initialization.

Future improvements
-------------------
- Add end-to-end browser tests with Playwright/Selenium to validate client-side reformatting behavior in a real browser.
- Improve datepicker integration beyond placeholder format to support localized parsing and input validation.
