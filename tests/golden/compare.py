import json
import sys

a, b = (json.load(open(p)) for p in sys.argv[1:3])
bad = [k for k in sorted(set(a) | set(b)) if a.get(k) != b.get(k)]
print(f"{len(a)} vs {len(b)} pages, {len(bad)} differ")
for k in bad[:15]:
    x, y = a.get(k, ""), b.get(k, "")
    i = next((n for n, (c, d) in enumerate(zip(x, y)) if c != d), min(len(x), len(y)))
    print(f"  {k}: first diff at char {i}: {x[i-40:i+60]!r}  !=  {y[i-40:i+60]!r}")
sys.exit(1 if bad else 0)
