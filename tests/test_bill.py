from __future__ import annotations

from bill_display.bill import parse_bill

SAMPLE_BILL = {
    "bill": {
        "congress": 119,
        "type": "HR",
        "number": "1234",
        "title": "Clean Water Protection Act of 2026",
        "introducedDate": "2026-02-11",
        "latestAction": {
            "actionDate": "2026-06-15",
            "text": "Passed/agreed to in House by voice vote.",
        },
        "sponsors": [{"fullName": "Rep. Example, Jane [D-PA-12]", "party": "D", "state": "PA"}],
        "cosponsors": {"count": 47},
        "updateDate": "2026-06-16T09:12:00Z",
    }
}


def test_parse_uses_latest_action_as_status():
    bill = parse_bill(SAMPLE_BILL)

    assert bill.title == "Clean Water Protection Act of 2026"
    assert bill.status == "Passed/agreed to in House by voice vote."
    assert bill.status_date == "2026-06-15"
    assert bill.url is None
    assert bill.identifier == "H.R. 1234"
    assert bill.congress_label == "119th Congress"


def test_parse_includes_clickable_url_when_present():
    payload = {
        "bill": {
            "title": "Example Bill",
            "latestAction": {"text": "Introduced in House.", "actionDate": "2026-01-01"},
            "url": "https://www.congress.gov/bill/119th-congress/house-bill/1234",
        }
    }

    bill = parse_bill(payload)

    assert bill.url == "https://www.congress.gov/bill/119th-congress/house-bill/1234"


def test_parse_ignores_non_http_urls():
    payload = {"bill": {"title": "Example Bill", "url": "javascript:alert(1)"}}

    bill = parse_bill(payload)

    assert bill.url is None


def test_parse_escapes_are_left_to_template_but_title_is_preserved():
    payload = {"bill": {"title": "<script>alert(1)</script>", "latestAction": "Referred to committee."}}

    bill = parse_bill(payload)

    assert bill.title == "<script>alert(1)</script>"
    assert bill.status == "Referred to committee."


def test_parse_handles_missing_fields():
    bill = parse_bill({})

    assert bill.title == "Untitled bill"
    assert bill.status == "Status unavailable"
    assert bill.url is None
    assert bill.identifier is None
    assert bill.congress_label is None
