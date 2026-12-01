"""G7R = G6R (the 0.512 starter-notebook rewrite with parent-spectrum evidence) + the 0.514 line's final ICE / GL cell.

The 0.514 notebooks (adityaraj0612 exp355 and its copies) end with one self-contained cell: the top 25 of every list are
re-ordered inside same-formula groups by 1/rank + 0.5 z(ICEBERG 2.1) + 0.5 z(GLACIER), the entropy similarity of each
candidate's forward-predicted MS/MS with the test spectra (public datasets ahmedberatozer/casmi26-iceberg and
casmi26-glacier: ms-pred MIT code, the ms-pred authors' MassSpecGym-trained weights, no NIST). The cell reads and writes
ROOT/submission.csv and needs only torch, RDKit and those two datasets; any failure keeps the input order. It is copied
verbatim after the target's last cell, which must be the virtual tier (as in the 0.514 notebooks, where it runs after
the tier). Nothing else changes.

usage: build_icegl_port.py KERNEL_DIR DONOR_DIR OUT_DIR [--slug=casmi26-g7r-0512-ps-icegl]
"""
from __future__ import annotations

import copy
import json
import sys
from pathlib import Path

FUSION = "# ===== Forward MS/MS Isomer Fusion: ICEBERG 2.1 + GLACIER"
TIER = "# ===== VIRTUAL NATURAL-PRODUCT TIER (casmi26-vt0) ====="
ROOT_LINE = "ROOT = Path('/kaggle/working')"
DATASETS = ("ahmedberatozer/casmi26-iceberg", "ahmedberatozer/casmi26-glacier")


def load(d: Path) -> tuple[dict, dict]:
    md = json.loads((d / "kernel-metadata.json").read_text())
    return md, json.loads((d / md["code_file"]).read_text())


def main() -> None:
    src, donor, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    args = dict(a[2:].split("=", 1) for a in sys.argv[4:] if a.startswith("--") and "=" in a)
    slug = args.get("slug", "casmi26-g7r-0512-ps-icegl")
    md, nb = load(src)
    dmd, dnb = load(donor)
    text = lambda c: "".join(c["source"])
    code = [c for c in nb["cells"] if c["cell_type"] == "code"]
    assert not any("rerank_multi" in text(c) for c in code), "target already has an ICE / GL cell"
    assert text(code[-1]).startswith(TIER), "the target's last code cell is not the virtual tier"
    assert any(l.startswith(ROOT_LINE) for c in code for l in text(c).splitlines()), "ROOT is not /kaggle/working"
    hits = [c for c in dnb["cells"] if c["cell_type"] == "code" and text(c).startswith(FUSION)]
    assert len(hits) == 1, f"donor fusion cell found {len(hits)} times"
    for d in DATASETS:
        assert d in dmd["dataset_sources"], f"{d} not attached to the donor"
    cell = copy.deepcopy(hits[0])
    cell.pop("id", None)
    nb["cells"].append(cell)
    for c in nb["cells"]:
        if c["cell_type"] == "code":
            c["outputs"] = []; c["execution_count"] = None
    out.mkdir(parents=True, exist_ok=True)
    code_file = f"{slug}.ipynb"
    (out / code_file).write_text(json.dumps(nb, indent=1))
    md2 = dict(md)
    md2.update(id=f"adityachauhanx/{slug}", title=slug.replace("-", " "), code_file=code_file, is_private=True)
    md2.pop("id_no", None)
    md2["dataset_sources"] = list(md["dataset_sources"]) + [d for d in DATASETS if d not in md["dataset_sources"]]
    (out / "kernel-metadata.json").write_text(json.dumps(md2, indent=1))
    print("built", out / code_file, "| cells", len(nb["cells"]), "| sources", len(md2["dataset_sources"]))


if __name__ == "__main__":
    main()
