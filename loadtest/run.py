import sys, time, csv, json, collections, statistics
import urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

name, N, C = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
URL = "http://127.0.0.1:8080/check/{}"
SKUS = ["A100", "C300", "B200"]
CLIENT_TIMEOUT = 3

def one(i):
    t = time.perf_counter()
    status, ver = 0, "none"
    try:
        with urllib.request.urlopen(URL.format(SKUS[i % 3]), timeout=CLIENT_TIMEOUT) as r:
            status = r.status
            ver = json.loads(r.read()).get("inventory_version", "none")
    except urllib.error.HTTPError as e:
        status = e.code
    except Exception:
        status = 0
    ms = (time.perf_counter() - t) * 1000
    return i, status, ver, ms, status == 200

def p95(v):
    if len(v) > 1:
        return statistics.quantiles(v, n=100, method="inclusive")[94]
    return v[0] if v else float("nan")

for k in range(20):
    one(k)                      # дулаацуулалт, тооцоонд ороогүй

t0 = time.time()
with ThreadPoolExecutor(C) as ex:
    rows = list(ex.map(one, range(N)))
t1 = time.time()

with open("results/%s.csv" % name, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["i", "status", "version", "ms", "ok"])
    w.writerows(rows)

ok = sum(r[4] for r in rows)
print("%s: n=%d conc=%d time=%s..%s (%.1fs)" % (name, N, C,
      time.strftime("%H:%M:%S", time.localtime(t0)), time.strftime("%H:%M:%S", time.localtime(t1)), t1 - t0))
print("  by_version=%s" % dict(collections.Counter(r[2] for r in rows)))
print("  by_status=%s" % dict(collections.Counter(r[1] for r in rows)))
print("  success=%.1f%%  p95_all=%.0f ms" % (ok / N * 100, p95([r[3] for r in rows])))
for v in ("v1", "v2"):
    m = [r[3] for r in rows if r[2] == v and r[4]]
    if m:
        print("  p95_%s=%.0f ms (n=%d)" % (v, p95(m), len(m)))
