# Snowball: turn product phrases found in the last run into new seeds (max 10 per run).
import json, os, re, sys
from collections import Counter
D = os.path.dirname(os.path.abspath(__file__)); P = lambda f: os.path.join(D, f)
seeds = [l.strip() for l in open(P("seeds.txt")) if l.strip()]
have = set(seeds)
seen = json.load(open(P("seen.json")))
N = json.load(open(P("state.json")))["run"]
rows = json.load(open(P(f"run{N}.json")))["rows"]
STOP = set("for with and the to of a in on near me amazon walmart target best cheap ideas diy reddit uk 2025 2026 christmas birthday gift gifts what how why is are that this kids men women him her girl boy".split())
JUNK = re.compile(r"\b(india|pakistan|ireland|dubai|australia|kmart|bunnings|lowes|ikea|temu|costco|meesho|zepto|halfords|canada|spanish)\b")
c = Counter()
for r in rows:
    for s in seen.get(r["seed"], []):
        if JUNK.search(s): continue
        w = [x for x in re.sub(r"[^a-z ]", " ", s).split() if x not in STOP]
        for i in range(len(w) - 1):
            bg = " ".join(w[i:i + 2])
            if not any(bg in h for h in have): c[bg] += 1
new = [k for k, v in c.most_common(60) if v >= 4][:10]
open(P("seeds.txt"), "a").write("".join(n + "\n" for n in new))
print("ADDED", new)
