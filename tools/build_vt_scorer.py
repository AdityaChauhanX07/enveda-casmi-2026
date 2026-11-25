"""G4V = a virtual-tier notebook (0.509 line) with v80np added as one more tier scorer; nothing else changes.

The virtual natural-product tier re-orders its first 40 candidates by s + sum_m w_m * z_m over kit-architecture scorers
(VT_CFG['NEURAL'], weights 0.125 and 0.375). v80np (adityachauhanx/casmi26-s3np-train, v80 fine-tuned with natural
products drawn 4x) is added at --w (default 0.125, the smaller existing weight). The main scorer slot keeps v80: the
notebook's private-model swap already prefers 'scorer-train-v80' when other scorer bundles are attached.

usage: build_vt_scorer.py KERNEL_DIR OUT_DIR [--slug=casmi26-g4v-0509-v80np] [--w=0.125]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

OLD = "'NEURAL': [['casmi26-scorer-v2-model/**/final_model.pt', 0.125], ['casmi-scorer-x1full/**/final_model.pt', 0.375]]"
V80NP = "adityachauhanx/casmi26-s3np-train"
PIN = "_own = [h for h in _hits if 'scorer-train-v80' in str(h)]"


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    args = dict(a[2:].split("=", 1) for a in sys.argv[3:] if a.startswith("--") and "=" in a)
    slug, w = args.get("slug", "casmi26-g4v-0509-v80np"), float(args.get("w", 0.125))
    md = json.loads((src / "kernel-metadata.json").read_text())
    nb = json.loads((src / md["code_file"]).read_text())
    texts = ["".join(c["source"]) for c in nb["cells"]]
    assert sum(t.count(PIN) for t in texts) == 1, "the private-model swap is not pinned to v80"
    hits = [i for i, t in enumerate(texts) if OLD in t]
    assert len(hits) == 1 and texts[hits[0]].count(OLD) == 1, f"tier scorer list not found once: {hits}"
    new = OLD[:-1] + f", ['casmi_spectrum_model_ours_v80np/final_model.pt', {w!r}]]"
    nb["cells"][hits[0]]["source"] = texts[hits[0]].replace(OLD, new).splitlines(keepends=True)
    for c in nb["cells"]:
        if c["cell_type"] == "code":
            c["outputs"] = []; c["execution_count"] = None
    out.mkdir(parents=True, exist_ok=True)
    code_file = f"{slug}.ipynb"
    (out / code_file).write_text(json.dumps(nb, indent=1))
    md2 = dict(md)
    md2.update(id=f"adityachauhanx/{slug}", title=slug.replace("-", " "), code_file=code_file, is_private=True)
    md2.pop("id_no", None)
    md2["kernel_sources"] = list(md["kernel_sources"]) + ([V80NP] if V80NP not in md["kernel_sources"] else [])
    (out / "kernel-metadata.json").write_text(json.dumps(md2, indent=1))
    print("built", out / code_file, "| tier cell", hits[0], "| v80np weight", w, "| kernel sources", md2["kernel_sources"])


if __name__ == "__main__":
    main()
