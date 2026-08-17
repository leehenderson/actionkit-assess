# Bill display

A small Flask app that reads legislative bill JSON and renders it as HTML.

It shows:

- the bill title
- the bill status, taken from the bill's latest action
- a clickable bill URL, only when URL data is present

Default data source: [https://staging.cdn.actionkit.com/tech/1234.json](https://staging.cdn.actionkit.com/tech/1234.json)

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python -m bill_display
```

Then open [http://127.0.0.1:5000](http://127.0.0.1:5000).

To point at a different JSON file:

```bash
BILL_DATA_URL=https://example.com/bill.json python -m bill_display
```

## Tests

```bash
python -m pytest
```
