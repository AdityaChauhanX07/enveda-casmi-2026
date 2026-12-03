"""Public-notebook watch: report public notebooks whose best public score beats ours by >= MARGIN (default 0.001).

Our best = the highest publicScore among our submissions. Public scores come from the search API helper (KSCORES:
prints "score  date  slug  url  title" per notebook); owners from `kernels list --sort-by scoreDescending`. Our own
kernels and notebooks known to be unreproducible (models not public) are skipped. SEEN_JSON remembers what was
reported, so a notebook is reported again only if its score rose by >= MARGIN. The public frontier now moves in
0.001 steps (one molecule moving about one rank), so the default margin is 0.001.

usage: python3 tools/watch_public.py KSCORES_SCRIPT SEEN_JSON [--margin=0.001]
prints: BEST <ours>; then ALERT <score> <owner/slug> | <title> for new ones; exit code 0 either way.
"""
from __future__ import annotations

import csv
import io
import json
import re
import subprocess
import sys
from pathlib import Path

COMP = "enveda-CASMI26-molecule-id-mass-spectra"
SKIP_OWNERS = {"adityachauhanx"}
SKIP_SLUGS = {"public-inference-pipeline-v4-final"}          # heliosli: six dataset sources not public


def run(args: list[str], timeout: int = 200) -> str:
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout).stdout


def ours_best() -> float:
    out = run([sys.executable, "tools/kaggle_www.py", "competitions", "submissions", "-c", COMP, "--csv"])
    best = 0.0
    for r in csv.DictReader(io.StringIO(out)):
        try:
            best = max(best, float(r.get("publicScore") or 0))
        except ValueError:
            pass
    return best


def public_scores(kscores: str) -> dict[str, tuple[float, str]]:
    scores = {}
    for line in run([sys.executable, kscores, "casmi26", "6"]).splitlines():
        m = re.match(r"^(\d+\.\d+)\s+\S+ \S+\s+(\S+)\s+(.*)$", line)
        if m:
            sc, slug, rest = float(m.group(1)), m.group(2), m.group(3).strip()
            if 0 < sc < 1 and sc > scores.get(slug, (0.0, ""))[0]:
                scores[slug] = (sc, rest)
    return scores


def owners() -> dict[str, str]:
    out = run([sys.executable, "tools/kaggle_www.py", "kernels", "list", "--competition", COMP,
               "--sort-by", "scoreDescending", "--page-size", "60"])
    refs = {}
    for line in out.splitlines()[2:]:
        ref = line.split()[0] if line.strip() else ""
        if "/" in ref:
            refs.setdefault(ref.split("/", 1)[1], ref)
    return refs


def main() -> None:
    kscores, seen_path = sys.argv[1], Path(sys.argv[2])
    args = dict(a[2:].split("=", 1) for a in sys.argv[3:] if a.startswith("--") and "=" in a)
    margin = float(args.get("margin", 0.001))
    seen = json.loads(seen_path.read_text()) if seen_path.is_file() else {}
    best = ours_best()
    print(f"BEST {best:.3f}")
    scores, refs = public_scores(kscores), owners()
    for slug, (sc, title) in sorted(scores.items(), key=lambda kv: -kv[1][0]):
        ref = refs.get(slug)
        if ref is None:                                       # not in this competition's listing (search noise)
            continue
        if slug in SKIP_SLUGS or ref.split("/")[0] in SKIP_OWNERS or sc < best + margin - 1e-9:
            continue
        if sc < seen.get(ref, -1) + margin - 1e-9:
            print(f"SEEN {sc:.3f} {ref}")
            continue
        print(f"ALERT {sc:.3f} {ref} | {title[:120]}")
        seen[ref] = sc
    seen_path.write_text(json.dumps(seen, indent=1))


if __name__ == "__main__":
    main()
