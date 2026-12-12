from app import app

def test_stock_ok():
    r = app.test_client().get("/stock/A100")
    assert r.status_code == 200
    assert r.get_json()["quantity"] == 25

def test_unknown_sku():
    assert app.test_client().get("/stock/ZZZ").status_code == 404

def test_healthz():
    assert app.test_client().get("/healthz").status_code == 200