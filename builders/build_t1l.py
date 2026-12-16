"""T1L = T1 (taeyangg4's 0.495 notebook, unchanged) + a third reference source in its external-library rank-1 step.

The step (the notebook's APEX OVERLAY cell) promotes a library structure to rank 1 when a test spectrum matches one of
its reference spectra (same ion mode, precursor within 10 ppm + 2 mDa, sqrt-intensity cosine >= 0.80 with >= 4 matched
peaks), except in lists where the pipeline's own library already matched (library_max >= 0.9). Its sources are the
extlib GNPS rebuild (A) and MassBank harmonised (B). This builder adds source C, our private dataset
`adityachauhanx/casmi26-xlib3`: open-library spectra (GNPS community CC0, open MS/MS) of structures outside
train.parquet. Files are found by their own names (xlib3_*), so the loaders of A and B are untouched; a loading error
in C only skips C. Nothing else in the notebook changes.

usage: build_t1l.py KERNEL_DIR OUT_DIR [--slug=casmi26-t1l-xlib3]   (any notebook with the APEX OVERLAY cell, e.g. the 0.498 stack)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

DATASET = "adityachauhanx/casmi26-xlib3"
ANCHOR = ("    if not refs:\n"
          "        print('[apex-extlib] No external reference spectra available; keeping submission untouched.')\n")
SOURCE_C = '''    # Source C (T1L): open-library spectra of structures outside train.parquet (adityachauhanx/casmi26-xlib3)
    c_meta = sorted(glob.glob(inp + '/**/xlib3_meta.parquet', recursive=True), key=len)
    c_mz = sorted(glob.glob(inp + '/**/xlib3_mz.npy', recursive=True), key=len)
    c_in = sorted(glob.glob(inp + '/**/xlib3_in.npy', recursive=True), key=len)
    if c_meta and c_mz and c_in:
        try:
            c_df = pd.read_parquet(c_meta[0])
            c_mz_all, c_in_all = np.load(c_mz[0]), np.load(c_in[0])
            assert len(c_df) == len(c_mz_all) == len(c_in_all), 'source C files disagree'
            n_before = len(refs)
            c_refs = []
            for i, row in enumerate(c_df.itertuples(index=False)):
                mode = 1 if 'pos' in str(row.ionization_mode).lower() else -1
                mz_p = np.asarray(c_mz_all[i], dtype=np.float64)
                it_p = np.asarray(c_in_all[i], dtype=np.float64)
                mask = (mz_p > 0) & (it_p > 0)
                mz_p, it_p = mz_p[mask], it_p[mask]
                if len(mz_p) < 3 or not np.isfinite(float(row.precursor_mz)):
                    continue
                o = np.argsort(mz_p)
                c_refs.append((mode, float(row.precursor_mz), mz_p[o], it_p[o], str(row.inchikey14),
                               str(row.normalized_smiles), float(row.exact_mass)))
            refs.extend(c_refs)
            print(f'[apex-extlib] Source C (open libraries, structures outside train): {len(refs) - n_before} spectra; '
                  f'total {len(refs)}.')
        except Exception as e:
            print(f'[apex-extlib] Source C loading error: {e}; continuing with sources A and B')
    else:
        print('[apex-extlib] Source C not attached; sources A and B only')

'''


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    args = dict(a[2:].split("=", 1) for a in sys.argv[3:] if a.startswith("--") and "=" in a)
    slug = args.get("slug", "casmi26-t1l-xlib3")
    md = json.loads((src / "kernel-metadata.json").read_text())
    nb = json.loads((src / md["code_file"]).read_text())
    hits = [i for i, c in enumerate(nb["cells"]) if c["cell_type"] == "code" and "APEX OVERLAY" in "".join(c["source"])]
    assert len(hits) == 1, f"APEX cell not unique: {hits}"
    cell = nb["cells"][hits[0]]
    text = "".join(cell["source"])
    assert text.count(ANCHOR) == 1, "anchor not unique in the APEX cell"
    text = text.replace(ANCHOR, SOURCE_C + ANCHOR)
    cell["source"] = text.splitlines(keepends=True)
    for c in nb["cells"]:
        if c["cell_type"] == "code":
            c["outputs"] = []; c["execution_count"] = None
    out.mkdir(parents=True, exist_ok=True)
    code_file = f"{slug}.ipynb"
    (out / code_file).write_text(json.dumps(nb, indent=1))
    md2 = dict(md)
    md2.update(id=f"adityachauhanx/{slug}", title=slug.replace("-", " "), code_file=code_file, is_private=True)
    for k in ("id_no",):                              # a public source notebook's own fields
        md2.pop(k, None)
    md2["dataset_sources"] = list(md["dataset_sources"]) + ([DATASET] if DATASET not in md["dataset_sources"] else [])
    (out / "kernel-metadata.json").write_text(json.dumps(md2, indent=1))
    print("built", out / code_file, "| APEX cell", hits[0], "| sources", len(md2["dataset_sources"]))


if __name__ == "__main__":
    main()
