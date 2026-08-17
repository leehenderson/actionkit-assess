from __future__ import annotations

from bill_display.app import create_app
from bill_display.bill import Bill, BillFetchError


def test_home_renders_title_status_and_url(monkeypatch):
    bill = Bill(
        title="Clean Water Protection Act of 2026",
        status="Passed/agreed to in House by voice vote.",
        status_date="2026-06-15",
        url="https://www.congress.gov/bill/119th-congress/house-bill/1234",
        identifier="H.R. 1234",
        congress_label="119th Congress",
    )
    monkeypatch.setattr("bill_display.app.load_bill", lambda _url: bill)

    client = create_app().test_client()
    response = client.get("/")

    assert response.status_code == 200
    html = response.get_data(as_text=True)
    assert "Clean Water Protection Act of 2026" in html
    assert "Passed/agreed to in House by voice vote." in html
    assert "Latest action on" in html
    assert 'href="https://www.congress.gov/bill/119th-congress/house-bill/1234"' in html
    assert "View this bill" in html


def test_home_omits_url_when_unavailable(monkeypatch):
    bill = Bill(
        title="Example Bill",
        status="Introduced in House.",
        status_date=None,
        url=None,
        identifier=None,
        congress_label=None,
    )
    monkeypatch.setattr("bill_display.app.load_bill", lambda _url: bill)

    response = create_app().test_client().get("/")
    html = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Example Bill" in html
    assert "Introduced in House." in html
    assert "View this bill" not in html


def test_home_escapes_html_from_bill_fields(monkeypatch):
    bill = Bill(
        title="<script>alert('title')</script>",
        status="<b>bad status</b>",
        status_date=None,
        url=None,
        identifier=None,
        congress_label=None,
    )
    monkeypatch.setattr("bill_display.app.load_bill", lambda _url: bill)

    html = create_app().test_client().get("/").get_data(as_text=True)

    assert "<script>alert('title')</script>" not in html
    assert "&lt;script&gt;alert(&#39;title&#39;)&lt;/script&gt;" in html
    assert "<b>bad status</b>" not in html
    assert "&lt;b&gt;bad status&lt;/b&gt;" in html


def test_home_shows_error_when_fetch_fails(monkeypatch):
    def fail(_url):
        raise BillFetchError("Bill data could not be retrieved.")

    monkeypatch.setattr("bill_display.app.load_bill", fail)

    response = create_app().test_client().get("/")

    assert response.status_code == 502
    assert "Bill data could not be retrieved." in response.get_data(as_text=True)
