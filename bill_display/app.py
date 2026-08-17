"""Flask app that renders legislative bill data as HTML."""

from __future__ import annotations

import os

from flask import Flask, render_template

from bill_display.bill import DEFAULT_BILL_URL, BillFetchError, load_bill


def create_app(bill_url: str | None = None) -> Flask:
    app = Flask(__name__)
    app.config["BILL_DATA_URL"] = bill_url or os.environ.get("BILL_DATA_URL", DEFAULT_BILL_URL)

    @app.get("/")
    def show_bill():
        try:
            bill = load_bill(app.config["BILL_DATA_URL"])
        except BillFetchError as exc:
            return render_template("error.html", message=str(exc)), 502
        return render_template("bill.html", bill=bill)

    return app


app = create_app()
