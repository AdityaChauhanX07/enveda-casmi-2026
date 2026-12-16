"""S3np gate across separate runs: arm C's and arm N4's s3np_report.json (same validation and panel order in both).

N4 is adopted for the fork (v80np) when it beats C on the natural-product novelty validation by >= 0.01 PubChem-isomer MRR
and loses no more than 0.01 on the panel (best fusion weight). Paired bootstrap intervals over molecules are printed too.

usage: python3 -I s3np_gate.py REPORT_C.json REPORT_N4.json
"""
import json
import sys

import numpy as np

GAMMAS = ("0.25", "0.5", "1", "2")


def paired(a, b, mask=None, n=4000, seed=0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if mask is not None:
        a, b = a[mask], b[mask]
    d = b - a
    boots = d[np.random.default_rng(seed).integers(0, len(d), (n, len(d)))].mean(1)
    return f"{d.mean():+.4f} [{np.quantile(boots, 0.025):+.4f}, {np.quantile(boots, 0.975):+.4f}] (n={len(d)})"


def main() -> None:
    rc, rn = (json.load(open(p)) for p in sys.argv[1:3])
    c, n4, init = rc["final_C"], rn["final_N4"], rc.get("init")
    assert c["_pc_np"] == n4["_pc_np"] and len(c["_panel_g1"]) == len(n4["_panel_g1"]), "runs are not paired"
    keys = ["pc_mrr", "pc_mrr_np", "pc_mrr_other", "kit_mrr25", "panel_model"] + [f"panel_g{g}" for g in GAMMAS]
    print(f"{'metric':14s} {'init':>8s} {'C':>8s} {'N4':>8s}")
    for k in keys:
        print(f"{k:14s} {init.get(k, float('nan')) if init else float('nan'):8.4f} {c[k]:8.4f} {n4[k]:8.4f}")
    best = lambda r: max(r[f"panel_g{g}"] for g in GAMMAS)
    np_mask = np.asarray(c["_pc_np"], bool)
    np_gain, panel_gain = n4["pc_mrr_np"] - c["pc_mrr_np"], best(n4) - best(c)
    print("\nN4 - C, paired bootstrap 95 % intervals:")
    print("  PubChem MRR, natural products:", paired(c["_pc_rr"], n4["_pc_rr"], np_mask))
    print("  PubChem MRR, others          :", paired(c["_pc_rr"], n4["_pc_rr"], ~np_mask))
    print("  PubChem MRR, all             :", paired(c["_pc_rr"], n4["_pc_rr"]))
    print("  panel, model alone           :", paired(c["_panel_model"], n4["_panel_model"]))
    for g in GAMMAS:
        print(f"  panel, fused g{g:4s}          :", paired(c[f"_panel_g{g}"], n4[f"_panel_g{g}"]))
    ok = np_gain >= 0.01 and panel_gain >= -0.01
    print(f"\ngate: natural-product gain {np_gain:+.4f} (>= +0.01), panel best-weight change {panel_gain:+.4f} (>= -0.01) -> "
          f"{'PASS: v80np goes to a fork variant' if ok else 'FAIL: keep v80'}")


if __name__ == "__main__":
    main()
