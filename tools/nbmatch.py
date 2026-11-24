"""usage: nbmatch.py BASE.ipynb NEW.ipynb  -- for each NEW code cell: best-matching BASE cell (comments stripped) and changed lines."""
import difflib, json, sys
def code(p):
    out = []
    for i, c in enumerate(json.load(open(p))["cells"]):
        if c["cell_type"] != "code":
            continue
        lines = [l.rstrip() for l in "".join(c["source"]).splitlines()]
        body = [l for l in lines if l.strip() and not l.strip().startswith("#")]
        out.append((i, lines[0][:80] if lines else "", body))
    return out
A, B = code(sys.argv[1]), code(sys.argv[2])
for j, head, body in B:
    best = max(A, key=lambda a: difflib.SequenceMatcher(None, a[2], body, autojunk=False).ratio()) if body else None
    r = difflib.SequenceMatcher(None, best[2], body, autojunk=False).ratio() if best else 0
    d = [l for l in difflib.unified_diff(best[2], body, lineterm="", n=0) if l[:1] in "+-" and l[:3] not in ("+++", "---")] if best else []
    print(f"new {j:2d} ~ base {best[0] if best else '-':>2} ratio {r:.2f} | +{sum(l[0]=='+' for l in d)} -{sum(l[0]=='-' for l in d)} | {head}")
