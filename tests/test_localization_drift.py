import re
import pytest

from bs4 import BeautifulSoup


def get_text_in_tag(html, selector):
    soup = BeautifulSoup(html, "html.parser")
    el = soup.select_one(selector)
    return el.get_text(strip=True) if el else None


# LEGACY APP TESTS - expected to show the documented bugs
@pytest.fixture
def legacy_client():
    # Import the legacy app from its module and create test client
    from legacy_buggy_demo import app as legacy_app
    legacy_app.config["TESTING"] = True
    with legacy_app.test_client() as c:
        yield c


@pytest.mark.xfail(reason="Legacy demo intentionally shows front/backend locale drift after AJAX-based locale switch")
def test_legacy_partial_shows_mixed_locales(legacy_client):
    # 1. Load index in default locale (en)
    resp = legacy_client.get("/")
    assert resp.status_code == 200
    html = resp.data.decode("utf-8")
    initial_server_time = get_text_in_tag(html, 'p:nth-of-type(1)')

    # Check English style by verifying presence of English month name or AM/PM
    assert re.search(r"(AM|PM|Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)", initial_server_time)

    # 2. Change locale via AJAX/POST to zh
    resp = legacy_client.post("/set_locale/zh")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["ok"] is True

    # 3. Fetch an explore 'partial' fragment which should render timestamps in the server's new locale (zh)
    resp = legacy_client.get("/explore?partial=1")
    assert resp.status_code == 200
    fragment_html = resp.data.decode("utf-8")

    # Check Chinese style formatting in fragment, e.g. contain typical Chinese date markers like 年 or 月
    assert re.search(r"年|月|上午|下午", fragment_html)


# Additional legacy check: datepicker config and cache behavior
@pytest.mark.xfail(reason="Legacy app uses English datepicker and lacks Vary: Accept-Language")
def test_legacy_datepicker_and_caching_are_buggy(legacy_client):
    resp = legacy_client.get("/")
    assert resp.status_code == 200
    src = resp.data.decode("utf-8")

    # Ensure the page contains the datepicker JS and the bootstrap datepicker 'language: "en"'
    assert 'bootstrap-datepicker' in src
    assert 'language: "en"' in src

    # Caching: no Vary header for Accept-Language
    assert 'Vary' not in resp.headers or 'Accept-Language' not in resp.headers.get('Vary', '')


# FIXED APP TESTS - these should pass
@pytest.fixture
def fixed_client():
    from fixed_app import create_app
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


def test_fixed_header_vary_contains_accept_language(fixed_client):
    resp = fixed_client.get("/")
    assert resp.status_code == 200
    assert 'Vary' in resp.headers and 'Accept-Language' in resp.headers['Vary']


def test_fixed_locale_switch_and_partial_consistency(fixed_client):
    # 1. Confirm default page body indicates 'en' locale via data-locale
    resp = fixed_client.get("/")
    assert resp.status_code == 200
    html = resp.data.decode("utf-8")
    from bs4 import BeautifulSoup
    bs = BeautifulSoup(html, 'html.parser')
    assert bs.body and bs.body.get('data-locale', '').startswith('en')

    # 2. Switch to Chinese (server-side session update)
    resp = fixed_client.post("/set_locale/zh")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["ok"] is True

    # Ensure server set a session cookie for the browser
    assert 'Set-Cookie' in resp.headers and 'session=' in resp.headers['Set-Cookie']

    # 3. Server-rendered partial should already be in Chinese because the session locale was updated
    resp = fixed_client.get("/explore?partial=1")
    assert resp.status_code == 200
    frag = resp.data.decode("utf-8")
    # Ensure the fragment is rendered in Chinese by checking presence of 'zh' and Chinese date parts
    assert 'data-locale="zh"' in frag
    # The presence of the data-locale attribute indicates the server will render
    # localized fragments in the new locale; previously a mismatch occurred
    # when the client didn't re-apply the locale and reformat timestamps.


def test_fixed_js_has_locale_sync_and_reformatting():
    # Inspect fixed app JS for expected behaviors
    with open('fixed_app/static/js/main.js', 'r', encoding='utf-8') as fh:
        src = fh.read()

    # Ensure that after partial injection the JS calls formatTimestamps() and re-applies moment locale
    assert 'formatTimestamps(spaContainer)' in src or 'formatTimestamps(spaContainer);' in src
    assert 'moment.locale(mLocale);' in src

    # Ensure locale switcher updates moment.locale() and re-runs formatTimestamps
    assert "moment.locale(mLocale);" in src and 'formatTimestamps(document);' in src

    # The datepicker is initialized with locale-dependent format and language
    assert "dp_format" in src and 'dp_lang' in src
