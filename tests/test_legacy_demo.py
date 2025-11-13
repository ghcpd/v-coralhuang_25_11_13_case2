import pytest

from bs4 import BeautifulSoup


@pytest.mark.xfail(
    reason="Legacy partial HTML never re-formats timestamps after locale switch."
)
def test_legacy_partial_injected_timestamps_remain_iso(legacy_client):
    legacy_client.post("/set_locale/zh")
    response = legacy_client.get("/explore?partial=1")
    soup = BeautifulSoup(response.get_data(as_text=True), "html.parser")
    timestamp_span = soup.select_one(".js-timestamp")
    assert timestamp_span is not None
    assert "年" in timestamp_span.text


@pytest.mark.xfail(
    reason="Legacy cache headers forget `Vary: Accept-Language`."
)
def test_legacy_dom_locale_is_not_propagated_through_cache(legacy_client):
    response = legacy_client.get("/")
    vary = response.headers.get("Vary", "")
    assert "Accept-Language" in vary


@pytest.mark.xfail(
    reason="Legacy datepicker placeholder remains hard-coded to English."
)
def test_legacy_datepicker_placeholder_does_not_follow_locale(legacy_client):
    legacy_client.post("/set_locale/zh")
    response = legacy_client.get("/")
    soup = BeautifulSoup(response.get_data(as_text=True), "html.parser")
    picker = soup.select_one(".datepicker")
    assert picker is not None
    assert picker.get("placeholder") == "选择日期"
