# Localization Drift Demo

This repository documents and fixes a realistic, multi-layer localization drift between a Flask backend, Moment.js frontend formatting, SPA rendering, the Bootstrap datepicker, and HTTP caching headers.

## Legacy Buggy Demo (`legacy_buggy_demo/`)

- **Purpose**: preserves the intentionally broken example so you can observe the drift in-browser.
- **Key bugs**:
  - Moment.js reads `data-locale` once on load, so AJAX locale switches (`/set_locale/<lang>`) never call `moment.locale(...)`, leaving client timestamps stuck in the initial language.
  - SPA partial loads (`/explore?partial=1`) inject fragments containing raw ISO timestamps but never re-run `formatTimestamps()`, resulting in mixed locales inside the page.
  - The datepicker is hardcoded to English formatting (`mm/dd/yyyy`, language `en`) regardless of the Babel locale.
  - `after_request` adds `Cache-Control: public, max-age=60` but intentionally omits `Vary: Accept-Language`, allowing caches to serve the wrong locale.
- **Structure**:
  - `legacy_buggy_demo/app.py`: single flat Flask app.
  - `legacy_buggy_demo/templates/` and `legacy_buggy_demo/static/js/main.js`: original templates/scripts.
  - Run it via `python legacy_buggy_demo/app.py` to witness the issues.

## Fixed Modular App (`fixed_app/`)

- **Architecture**: package with `create_app()` entry point, Babel locale selector, and separate modules for config, i18n helpers, and routes.
- **Improvements**:
  - Locale precedence: session override > `Accept-Language` header, with `babel.localeselector` wired to the selector in `fixed_app/i18n.py`.
  - Moment.js locale updated after every `set_locale` call and after SPA fragments are inserted; `formatTimestamps()` re-runs as needed.
  - Partial fragments now carry `data-client-locale`, enabling JS to maintain consistent formatting within SPA content.
  - Datepicker configuration and placeholder text are derived from the locale and re-initialized whenever the locale changes.
  - HTTP responses add `Vary: Accept-Language` and use conservative (`private, max-age=0, no-cache, no-store, must-revalidate`) caching headers for localized HTML.
- **Structure**:
  - `fixed_app/__init__.py`: `create_app()` factory, caching headers, context processors.
  - `fixed_app/routes.py`: all routes (`/`, `/explore`, `/set_locale/<lang>`, `/debug_locale`).
  - `fixed_app/i18n.py`: locale selector plus moment/datepicker helpers.
  - `fixed_app/templates/` and `fixed_app/static/js/main.js`: updated markup and SPA scripting.

## Testing

- **Pytest suite** (`tests/`):
  - `tests/test_legacy_demo.py`: hits the legacy endpoints to surface the known drift (marked as `xfail` so the tests document the failure without breaking CI).
  - `tests/test_fixed_app.py`: validates the corrected behavior, locale metadata, cache headers, and localized payloads.
  - `tests/conftest.py`: provides `legacy_client` and `fixed_client` fixtures.
- **Run tests**:
  1. Linux/macOS:
     ```bash
     ./setup.sh
     ./run_test.sh
     ```
  2. Windows:
     ```cmd
     run_test.bat
     ```
  3. Docker:
     ```bash
     docker build -t locale-drift .
     docker run --rm locale-drift
     ```

## Tooling

- `requirements.txt`: Flask stack + pytest + BeautifulSoup.
- `Dockerfile`: installs dependencies and runs `pytest`.
- `setup.sh` / `run_test.sh`: create/activate `.venv`, install dependencies, execute pytest.
- `run_test.bat`: Windows equivalent that bootstraps a virtual environment if missing.

## Future work

- Add Playwright/Selenium E2E coverage to confirm Moment.js/datepickers update in a real browser.
- Cache busting for SPAs so CDN responses respect session updates more aggressively.
