"""Fetch and parse legislative bill JSON."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

DEFAULT_BILL_URL = "https://staging.cdn.actionkit.com/tech/1234.json"
USER_AGENT = "bill-display/1.0"
FETCH_TIMEOUT_SECONDS = 10

BILL_TYPE_LABELS = {
    "HR": "H.R.",
    "S": "S.",
    "HJRES": "H.J.Res.",
    "SJRES": "S.J.Res.",
    "HCONRES": "H.Con.Res.",
    "SCONRES": "S.Con.Res.",
    "HRES": "H.Res.",
    "SRES": "S.Res.",
}


class BillFetchError(Exception):
    """Raised when bill JSON cannot be downloaded or decoded."""


@dataclass(frozen=True)
class Bill:
    title: str
    status: str
    status_date: str | None
    url: str | None
    identifier: str | None
    congress_label: str | None


def fetch_bill_payload(source_url: str = DEFAULT_BILL_URL) -> dict[str, Any]:
    request = Request(source_url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urlopen(request, timeout=FETCH_TIMEOUT_SECONDS) as response:
            raw = response.read()
    except HTTPError as exc:
        raise BillFetchError(f"Bill data request failed with HTTP {exc.code}.") from exc
    except URLError as exc:
        raise BillFetchError("Bill data could not be retrieved.") from exc

    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise BillFetchError("Bill data was not valid JSON.") from exc

    if not isinstance(payload, dict):
        raise BillFetchError("Bill data must be a JSON object.")
    return payload


def parse_bill(payload: dict[str, Any]) -> Bill:
    data = payload.get("bill") if isinstance(payload.get("bill"), dict) else payload
    if not isinstance(data, dict):
        data = {}

    title = _clean_text(data.get("title")) or "Untitled bill"
    status, status_date = _status_from_latest_action(data)
    url = _first_http_url(
        data.get("url"),
        data.get("billUrl"),
        data.get("congressUrl"),
        payload.get("url"),
    )

    bill_type = _clean_text(data.get("type") or data.get("billType"))
    number = _clean_text(data.get("number"))
    identifier = _format_identifier(bill_type, number)
    congress_label = _format_congress(data.get("congress"))

    return Bill(
        title=title,
        status=status,
        status_date=status_date,
        url=url,
        identifier=identifier,
        congress_label=congress_label,
    )


def load_bill(source_url: str = DEFAULT_BILL_URL) -> Bill:
    return parse_bill(fetch_bill_payload(source_url))


def _status_from_latest_action(data: dict[str, Any]) -> tuple[str, str | None]:
    """Use the bill's latest action as its displayed status."""
    latest_action = data.get("latestAction")
    if isinstance(latest_action, str):
        text = _clean_text(latest_action)
        return (text or "Status unavailable", None)
    if isinstance(latest_action, dict):
        text = _clean_text(latest_action.get("text") or latest_action.get("action"))
        date = _clean_text(latest_action.get("actionDate") or latest_action.get("date"))
        if text:
            return text, date

    fallback = _clean_text(data.get("status"))
    return (fallback or "Status unavailable", None)


def _format_identifier(bill_type: str | None, number: str | None) -> str | None:
    if not bill_type and not number:
        return None
    label = BILL_TYPE_LABELS.get((bill_type or "").upper(), bill_type or "Bill")
    if number:
        return f"{label} {number}"
    return label


def _format_congress(congress: Any) -> str | None:
    try:
        congress_number = int(congress)
    except (TypeError, ValueError):
        return None
    return f"{congress_number}{_ordinal_suffix(congress_number)} Congress"


def _ordinal_suffix(value: int) -> str:
    if 10 <= (value % 100) <= 20:
        return "th"
    return {1: "st", 2: "nd", 3: "rd"}.get(value % 10, "th")


def _first_http_url(*candidates: Any) -> str | None:
    for candidate in candidates:
        text = _clean_text(candidate)
        if text and text.lower().startswith(("http://", "https://")):
            return text
    return None


def _clean_text(value: Any) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    return text or None
