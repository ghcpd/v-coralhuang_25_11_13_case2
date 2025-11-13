import pytest
from bs4 import BeautifulSoup

from legacy_buggy_demo import app as legacy_app


@pytest.fixture
def client():
    with legacy_app.test_client() as c:
        yield c


def test_legacy_shows_drift(client):
    # Fetch initial page: should be english by default
    r = client.get('/', headers={"Accept-Language": "en"})
    assert r.status_code == 200
    soup = BeautifulSoup(r.data, 'html.parser')
    body_locale = soup.body.get('data-locale')
    assert 'en' in body_locale

    # Switch server locale to zh
    r = client.post('/set_locale/zh')
    assert r.status_code == 200

    # Fetch partial explore; server should render using the updated server locale (session)
    r = client.get('/explore?partial=1')
    assert r.status_code == 200
    text = r.get_data(as_text=True)
    # Ensure there are timestamps and data attributes; server session locale is separate
    assert 'data-timestamp' in text

    # The server debug endpoint should report the server locale as 'zh'
    r = client.get('/debug_locale')
    assert r.get_json()['server_locale'].startswith('zh')

    # But the original page body would still have data-locale=en (client hasn't reloaded)
    # We simulate that checking the original body variable we fetched earlier
    assert 'en' in body_locale


@pytest.mark.xfail(reason="Legacy demo does not maintain client/server locale sync")
def test_legacy_should_be_consistent(client):
    # Expected correct behavior: after changing locale, the client knows about it
    r = client.get('/', headers={"Accept-Language": "en"})
    soup = BeautifulSoup(r.data, 'html.parser')
    assert 'en' in soup.body.get('data-locale')

    # Switch to zh
    r = client.post('/set_locale/zh')
    assert r.status_code == 200

    # If legacy behaved correctly, the client would either reload or update its data-locale
    # We expect updated data-locale to be zh in a consistent app
    r = client.get('/')
    soup = BeautifulSoup(r.data, 'html.parser')
    assert 'zh' in soup.body.get('data-locale')

    # Also, partial content should match and be in zh
    r = client.get('/explore?partial=1')
    assert '年' in r.get_data(as_text=True) or '月' in r.get_data(as_text=True)
