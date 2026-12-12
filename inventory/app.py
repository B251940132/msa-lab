import os, time, logging
from flask import Flask, jsonify

app = Flask(__name__)
VERSION  = os.getenv("VERSION", "v1")
DELAY_MS = int(os.getenv("DELAY_MS", "0"))
GIT_SHA  = os.getenv("GIT_SHA", "dev")
STOCK = {"A100": 25, "B200": 0, "C300": 7}
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")

@app.get("/stock/<sku>")
def stock(sku):
    app.logger.info("REQ /stock/%s version=%s", sku, VERSION)
    if DELAY_MS:
        time.sleep(DELAY_MS / 1000)
    if sku not in STOCK:
        return jsonify(error="SKU_NOT_FOUND", version=VERSION), 404
    resp = dict(sku=sku, quantity=STOCK[sku], version=VERSION)
    if VERSION == "v2":
        resp["warehouse"] = "UB-1"
    return jsonify(resp)

@app.get("/healthz")
def healthz():
    return "ok"

@app.get("/version")
def version():
    return jsonify(version=VERSION, git_sha=GIT_SHA, delay_ms=DELAY_MS)