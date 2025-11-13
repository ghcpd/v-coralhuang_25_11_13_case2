from bs4 import BeautifulSoup


def test_fixed_locale_switch_updates_metadata(fixed_client):
    fixed_client.post("/set_locale/zh")
    response = fixed_client.get("/")
    soup = BeautifulSoup(response.get_data(as_text=True), "html.parser")
    assert soup.body is not None
    assert soup.body["data-locale"] == "zh"
    assert soup.body["data-datepicker-placeholder"] == "选择日期"
    picker = soup.select_one(".datepicker")
    assert picker is not None
    assert picker["placeholder"] == "选择日期"


def test_fixed_partial_includes_client_locale(fixed_client):
    fixed_client.post("/set_locale/zh")
    response = fixed_client.get("/explore?partial=1")
    soup = BeautifulSoup(response.get_data(as_text=True), "html.parser")
    explore_list = soup.select_one("#explore-list")
    assert explore_list is not None
    assert explore_list["data-client-locale"] == "zh"


def test_fixed_set_locale_response_contains_locale_payload(fixed_client):
    response = fixed_client.post("/set_locale/zh")
    payload = response.get_json()
    assert payload["ok"] is True
    assert payload["locale"] == "zh"
    assert payload["moment_locale"] == "zh-cn"
    assert payload["datepicker"]["language"] == "zh-CN"


def test_fixed_cache_headers_add_vary(fixed_client):
    response = fixed_client.get("/")
    vary = response.headers.get("Vary", "")
    assert "Accept-Language" in vary
