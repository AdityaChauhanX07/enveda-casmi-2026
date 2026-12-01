"""G7P = a virtual-tier notebook of the koushikrudra / G5L code line with the tier cell of ishankarnick's 0.512.

ishankarnick's 0.512 changed one cell of the 0.511 starter-notebook rewrite: the virtual natural-product tier gained
parent-spectrum evidence (cfg PS {'w': 1.0, 'minm': 4, 'gate': False}): a tier row is a one-step derivative of a pool
structure, so the test spectrum is compared with that parent's train spectra (modified cosine; parent ids from the
public dataset ishankarnick/casmi26-vtpid, CC BY-NC-SA 4.0, built from the pool, no NIST). Apart from PS, that tier cell
is the same code as the tier cell of the koushikrudra line (same four embedded files once decoded, same VT_RULE, same
scorers and weights); the builder checks this before replacing the target's tier cell with the donor's verbatim and
adding the vtpid dataset. Nothing else changes.

usage: build_ps_port.py KERNEL_DIR DONOR_DIR OUT_DIR [--slug=casmi26-g7p-0514-ps-xlib3]
"""
from __future__ import annotations

import ast
import base64
import json
import sys
from pathlib import Path

HEADER = "# ===== VIRTUAL NATURAL-PRODUCT TIER (casmi26-vt0) ====="
DATASET = "ishankarnick/casmi26-vtpid"
PS_CFG = ", 'PS': {'w': 1.0, 'minm': 4, 'gate': False}}"
SAME_FILES = ("vt_kit_features.py", "vt_kit_model.py")


def load(d: Path) -> tuple[dict, dict]:
    md = json.loads((d / "kernel-metadata.json").read_text())
    return md, json.loads((d / md["code_file"]).read_text())


def tier_cell(nb: dict) -> int:
    hits = [i for i, c in enumerate(nb["cells"]) if c["cell_type"] == "code" and "".join(c["source"]).startswith(HEADER)]
    assert len(hits) == 1, f"tier cell not unique: {hits}"
    return hits[0]


def line(text: str, prefix: str) -> str:
    hits = [l for l in text.splitlines() if l.startswith(prefix)]
    assert len(hits) == 1, f"{prefix!r} found {len(hits)} times"
    return hits[0]


def vt_files(text: str) -> dict[str, str]:
    files = ast.literal_eval(line(text, "_VT_FILES = ")[len("_VT_FILES = "):])
    out = {}
    for k, v in files.items():
        try:
            out[k] = base64.b64decode(v, validate=True).decode("utf-8")
        except ValueError:
            out[k] = v
    return out


def main() -> None:
    src, donor, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    args = dict(a[2:].split("=", 1) for a in sys.argv[4:] if a.startswith("--") and "=" in a)
    slug = args.get("slug", "casmi26-g7p-0514-ps-xlib3")
    md, nb = load(src)
    _, dnb = load(donor)
    i, j = tier_cell(nb), tier_cell(dnb)
    t, d = "".join(nb["cells"][i]["source"]), "".join(dnb["cells"][j]["source"])
    assert "'PS'" not in line(t, "VT_CFG = "), "target tier already has PS"
    strip = lambda s: s.split("   #")[0].rstrip()
    assert strip(line(t, "VT_RULE = ")) == strip(line(d, "VT_RULE = ")), "VT_RULE differs"
    assert strip(line(t, "VT_CFG = "))[:-1] + PS_CFG == strip(line(d, "VT_CFG = ")), "VT_CFG differs beyond PS"
    ft, fd = vt_files(t), vt_files(d)
    assert set(ft) == set(fd), f"embedded files differ: {sorted(ft)} vs {sorted(fd)}"
    for k in SAME_FILES:
        assert ft[k] == fd[k], f"{k} differs"
    assert "_PS = None" in fd["vt_core.py"] and "_PS = None" not in ft["vt_core.py"], "PS code not where expected"
    nb["cells"][i]["source"] = dnb["cells"][j]["source"]
    for c in nb["cells"]:
        if c["cell_type"] == "code":
            c["outputs"] = []; c["execution_count"] = None
    out.mkdir(parents=True, exist_ok=True)
    code_file = f"{slug}.ipynb"
    (out / code_file).write_text(json.dumps(nb, indent=1))
    md2 = dict(md)
    md2.update(id=f"adityachauhanx/{slug}", title=slug.replace("-", " "), code_file=code_file, is_private=True)
    md2.pop("id_no", None)
    md2["dataset_sources"] = list(md["dataset_sources"]) + ([DATASET] if DATASET not in md["dataset_sources"] else [])
    (out / "kernel-metadata.json").write_text(json.dumps(md2, indent=1))
    print("built", out / code_file, "| tier cell", i, "<- donor cell", j, "| sources", len(md2["dataset_sources"]))


if __name__ == "__main__":
    main()
