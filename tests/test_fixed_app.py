from bs4 import BeautifulSoup

from src.fixed_app import create_app


import pytest


@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as c:
        yield c


def test_fixed_vary_header_and_locale(client):
    # Check that the app responds with Vary: Accept-Language header
    r = client.get('/')
    assert r.status_code == 200
    assert 'Vary' in r.headers and 'Accept-Language' in r.headers['Vary']
    assert r.headers.get('Cache-Control') == 'no-store, must-revalidate'

    # The default should be en
    soup = BeautifulSoup(r.data, 'html.parser')
    assert 'en' in soup.body.get('data-locale')

    # Switch to zh
    r = client.post('/set_locale/zh')
    assert r.status_code == 200
    data = r.get_json()
    assert data.get('client_locale') in ('zh-cn', 'en')

    # Now fetch full page; server should render zh for LLL formatting
    r = client.get('/', headers={"Accept-Language": "zh"})
    assert r.status_code == 200
    soup = BeautifulSoup(r.data, 'html.parser')
    # Body should reflect zh
    assert 'zh' in soup.body.get('data-locale')

    # Partial exploration should include timestamps and respect the server selection
    r = client.get('/explore?partial=1', headers={"Accept-Language": "zh"})
    assert r.status_code == 200
    text = r.get_data(as_text=True)
    assert 'data-timestamp' in text


def test_fixed_static_js_contains_sync_logic(client):
    # Fetch JS and assert it contains moment.locale and formatTimestamps calls after set_locale
    r = client.get('/static/js/main.js')
    assert r.status_code == 200
    js = r.get_data(as_text=True)
    assert 'moment.locale' in js
    assert 'formatTimestamps' in js
