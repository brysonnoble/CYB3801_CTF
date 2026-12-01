"""
Panther Order Tracker - CYB3801 CTF web challenge.

The public form lets a customer look up an order. The browser calls a JSON API.
Players intercept that call with Burp Suite, modify it to reach a hidden admin
endpoint, and receive an encoded flag that has to be decoded with CyberChef.

Intentionally insecure: the API trusts a client-supplied "role" field.
Run locally only.
"""
import base64
import codecs
import os

from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

FLAG = os.environ.get("FLAG", "FIT{burp_r3p34t3r_m33ts_cyb3rch3f}")

ORDERS = {
    "1001": {"item": "Panther Hoodie", "status": "Shipped", "eta": "2 days"},
    "1002": {"item": "FIT Water Bottle", "status": "Processing", "eta": "5 days"},
    "1003": {"item": "Cyber Lab Sticker Pack", "status": "Delivered", "eta": "-"},
}


def encode_flag(flag: str) -> str:
    """ROT13 -> Base64 -> Hex. Reverse it in CyberChef: From Hex, From Base64, ROT13."""
    rot = codecs.encode(flag, "rot_13")
    b64 = base64.b64encode(rot.encode()).decode()
    return b64.encode().hex()


def read_body():
    data = request.get_json(silent=True) or {}
    order_id = str(data.get("order_id", "")).strip()
    role = str(data.get("role", "customer")).strip().lower()
    return order_id, role


@app.after_request
def add_headers(resp):
    resp.headers["X-Powered-By"] = "PantherAPI/1.0"
    return resp


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/robots.txt")
def robots():
    return app.response_class(
        "User-agent: *\nDisallow: /api/v2/\n", mimetype="text/plain"
    )


@app.route("/api/v1/order", methods=["POST"])
def order_v1():
    order_id, role = read_body()

    if role == "admin":
        return jsonify(
            error="Admin requests are not served by v1. Use the v2 API.",
        ), 403

    if role != "customer":
        return jsonify(error=f"Unknown role '{role}'."), 400

    order = ORDERS.get(order_id)
    if not order:
        return jsonify(error=f"Order {order_id or '(blank)'} not found."), 404

    return jsonify(order_id=order_id, **order)


@app.route("/api/v2/order", methods=["POST"])
def order_v2():
    order_id, role = read_body()

    if role != "admin":
        return jsonify(error="v2 is restricted to role=admin."), 403

    if order_id in ORDERS:
        return jsonify(
            order_id=order_id,
            **ORDERS[order_id],
            admin_note="Internal orders start at 0000.",
        )

    if order_id == "0000":
        return jsonify(
            order_id="0000",
            item="INTERNAL - vault",
            status="Restricted",
            secret=encode_flag(FLAG),
            hint="Layered encoding. CyberChef knows what to do.",
        )

    return jsonify(error=f"Order {order_id or '(blank)'} not found."), 404


@app.route("/health")
def health():
    return {"ok": True}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
