"""Run the bill display app: python -m bill_display"""

from bill_display.app import app

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
