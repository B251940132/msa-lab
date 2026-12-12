import os, uuid, requests
from flask import Flask, jsonify, request

app = Flask(__name__)
INV_URL = os.getenv("INVENTORY_URL", "http://inventory")
TIMEOUT = float(os.getenv("INV_TIMEOUT_S", "1.0"))
ORDERS = {}

def ask_inventory(sku):
    try:
        r = requests.get(f"{INV_URL}/stock/{sku}", timeout=TIMEOUT)
    except requests.Timeout:
        return None, ("INVENTORY_TIMEOUT", 504)
    except requests.RequestException:
        return None, ("INVENTORY_UNAVAILABLE", 503)
    if r.status_code == 404:
        return None, ("UNKNOWN_SKU", 404)
    return r.json(), None

@app.get("/healthz")
def healthz():
    return "ok"

@app.get("/check/<sku>")
def check(sku):
    qty = int(request.args.get("qty", 1))
    data, err = ask_inventory(sku)
    if err:
        return jsonify(status=err[0]), err[1]
    return jsonify(sku=sku, available=data["quantity"] >= qty,
                   inventory_version=data["version"])

@app.post("/orders")
def create_order():
    body = request.get_json(force=True)
    sku, qty = body["sku"], int(body.get("qty", 1))
    data, err = ask_inventory(sku)
    oid = str(uuid.uuid4())[:8]
    if err:
        ORDERS[oid] = "FAILED_INVENTORY_UNAVAILABLE"
        return jsonify(order_id=oid, status=ORDERS[oid]), err[1]
    if data["quantity"] < qty:
        ORDERS[oid] = "REJECTED_OUT_OF_STOCK"
        return jsonify(order_id=oid, status=ORDERS[oid]), 409
    ORDERS[oid] = "CONFIRMED"
    return jsonify(order_id=oid, status="CONFIRMED",
                   inventory_version=data["version"]), 201