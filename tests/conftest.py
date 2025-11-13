import pytest

from legacy_buggy_demo import legacy_app
from fixed_app import create_app


@pytest.fixture
def legacy_client():
    legacy_app.config["TESTING"] = True
    with legacy_app.test_client() as client:
        yield client


@pytest.fixture
def fixed_client():
    app = create_app({"TESTING": True})
    with app.test_client() as client:
        yield client
