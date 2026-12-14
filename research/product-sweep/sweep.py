# Product sweep: Amazon + Google autocomplete for rotating desire seeds.
# New suggestions (not seen in earlier sweeps) are the "rising" signal.
# Run: python3 -I sweep.py   (12 seeds per run, rotates through seeds.txt)
import json, os, time, urllib.request, urllib.parse, datetime as dt
D = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(D, f)
seeds = [l.strip() for l in open(P("seeds.txt")) if l.strip()]
st = json.load(open(P("state.json"))) if os.path.exists(P("state.json")) else {"run": 0, "i": 0}
seen = json.load(open(P("seen.json"))) if os.path.exists(P("seen.json")) else {}
st["run"] += 1; N = st["run"]
fresh = [x for x in seeds if x not in seen][:12]
batch = fresh + [seeds[(st["i"] + k) % len(seeds)] for k in range(12 - len(fresh))]
st["i"] = (st["i"] + 12 - len(fresh)) % len(seeds)
def get(u):
    return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=20))
def amz(q):
    return [s["value"] for s in get("https://completion.amazon.com/api/2017/suggestions?mid=ATVPDKIKX0DER&alias=aps&prefix=" + urllib.parse.quote(q)).get("suggestions", [])]
def goo(q):
    return get("https://suggestqueries.google.com/complete/search?client=firefox&q=" + urllib.parse.quote(q))[1]
rows = []
for s in batch:
    out = set()
    for q in [s] + [s + " " + x for x in "abcdefghijklmnoprstw"]:
        for f in (amz, goo):
            try: out |= {v.lower() for v in f(q)}
            except Exception: pass
        time.sleep(0.4)
    prev = set(seen.get(s, []))
    new = sorted(out - prev) if prev else []
    seen[s] = sorted(prev | out)
    rows.append((s, len(out), new))
json.dump(seen, open(P("seen.json"), "w"))
json.dump(st, open(P("state.json"), "w"))
json.dump({"run": N, "rows": [{"seed": s, "count": c, "new": n} for s, c, n in rows]}, open(P(f"run{N}.json"), "w"), indent=1)
md = [f"\n## Sweep {N} ({dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M} UTC)", "", "| Seed | Suggestions | New since last time |", "|---|---|---|"]
for s, c, n in rows:
    md.append(f"| {s} | {c} | {', '.join(n[:12]) if n else ('first pass' if c and len(seen[s]) == c else '—')} |")
open(os.path.join(D, "..", "PRODUCT-SWEEPS.md"), "a").write("\n".join(md) + "\n")
print("SWEEPDONE", N)
