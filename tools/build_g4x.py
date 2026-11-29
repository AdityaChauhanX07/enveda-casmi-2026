"""G4X = a fork notebook with ExtLib2 added as a fourth reference source (Source D) of its external-library rank-1 step.

nakhun/casmi26-extlib2 (490,840 spectra of 62,782 structures: GNPS2 all libraries, MassBank 2026.11, MSnLib) is loaded
from its offsets + flat peak arrays; rows whose sub-library name contains NIST (the permitted GNPS-NIST14-MATCHES records)
are dropped, as the notebook already does for source A. 98.7 % of its structures are in train.parquet, so its value is
more reference spectra of known structures (for lists whose own library match stays below the 0.9 protection) rather
than new structures. The step's match rules are unchanged. A loading error only skips source D.

usage: build_g4x.py KERNEL_DIR OUT_DIR [--slug=casmi26-g4x-0509-extlib2]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

DATASET = "nakhun/casmi26-extlib2"
ANCHOR = ("    if not refs:\n"
          "        print('[apex-extlib] No external reference spectra available; keeping submission untouched.')\n")
SOURCE_D = '''    # Source D (G4X): nakhun/casmi26-extlib2 (GNPS2 + MassBank 2026.11 + MSnLib); NIST-named sub-libraries dropped
    d_meta = sorted(glob.glob(inp + '/**/ext2_meta.parquet', recursive=True), key=len)
    d_off = sorted(glob.glob(inp + '/**/ext2_offsets.npy', recursive=True), key=len)
    d_mz = sorted(glob.glob(inp + '/**/ext2_mz_flat.npy', recursive=True), key=len)
    d_in = sorted(glob.glob(inp + '/**/ext2_in_flat.npy', recursive=True), key=len)
    if d_meta and d_off and d_mz and d_in:
        try:
            d_df = pd.read_parquet(d_meta[0], columns=['source', 'precursor_mz', 'ionization_mode', 'normalized_smiles',
                                                       'inchikey14', 'exact_mass'])
            d_offs = np.load(d_off[0])
            d_mz_all, d_in_all = np.load(d_mz[0], mmap_mode='r'), np.load(d_in[0], mmap_mode='r')
            assert len(d_offs) == len(d_df) + 1 and int(d_offs[-1]) == len(d_mz_all) == len(d_in_all), 'source D files disagree'
            d_nist = d_df['source'].astype(str).str.contains('NIST', case=False).to_numpy()
            d_modes = d_df['ionization_mode'].astype(str).str.lower().to_numpy()
            d_prec = d_df['precursor_mz'].to_numpy(dtype=np.float64)
            d_keys = d_df['inchikey14'].astype(str).to_numpy()
            d_smis = d_df['normalized_smiles'].astype(str).to_numpy()
            d_mass = d_df['exact_mass'].to_numpy(dtype=np.float64)
            n_before = len(refs)
            d_refs = []
            for i in range(len(d_df)):
                if d_nist[i] or not np.isfinite(d_prec[i]) or len(d_keys[i]) != 14:
                    continue
                st, en = int(d_offs[i]), int(d_offs[i + 1])
                mz_p = np.asarray(d_mz_all[st:en], dtype=np.float64)
                it_p = np.asarray(d_in_all[st:en], dtype=np.float64)
                mask = (mz_p > 0) & (it_p > 0)
                mz_p, it_p = mz_p[mask], it_p[mask]
                if len(mz_p) < 3:
                    continue
                o = np.argsort(mz_p)
                d_refs.append((1 if 'pos' in d_modes[i] else -1, float(d_prec[i]), mz_p[o], it_p[o], d_keys[i], d_smis[i],
                               float(d_mass[i])))
            refs.extend(d_refs)
            print(f'[apex-extlib] Source D (extlib2: GNPS2 / MassBank / MSnLib): {len(refs) - n_before} spectra '
                  f'({int(d_nist.sum())} NIST-named rows dropped); total {len(refs)}.')
        except Exception as e:
            print(f'[apex-extlib] Source D loading error: {e}; continuing without it')
    else:
        print('[apex-extlib] Source D not attached')

'''


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    args = dict(a[2:].split("=", 1) for a in sys.argv[3:] if a.startswith("--") and "=" in a)
    slug = args.get("slug", "casmi26-g4x-0509-extlib2")
    md = json.loads((src / "kernel-metadata.json").read_text())
    nb = json.loads((src / md["code_file"]).read_text())
    hits = [i for i, c in enumerate(nb["cells"]) if c["cell_type"] == "code" and "APEX OVERLAY" in "".join(c["source"])]
    assert len(hits) == 1, f"APEX cell not unique: {hits}"
    cell = nb["cells"][hits[0]]
    text = "".join(cell["source"])
    assert text.count(ANCHOR) == 1, "anchor not unique in the APEX cell"
    assert "Source D" not in text, "source D already present"
    cell["source"] = text.replace(ANCHOR, SOURCE_D + ANCHOR).splitlines(keepends=True)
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
    print("built", out / code_file, "| APEX cell", hits[0], "| sources", len(md2["dataset_sources"]))


if __name__ == "__main__":
    main()
