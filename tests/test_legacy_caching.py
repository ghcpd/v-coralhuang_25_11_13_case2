from legacy_buggy_demo import app as legacy_app
import pytest


@pytest.fixture
def client():
    with legacy_app.test_client() as c:
        yield c


def test_legacy_missing_vary_header(client):
    r = client.get('/')
    assert r.status_code == 200
    # legacy intentionally omits Vary: Accept-Language
    assert 'Vary' not in r.headers or 'Accept-Language' not in r.headers.get('Vary', '')
    assert r.headers.get('Cache-Control') == 'public, max-age=60'
