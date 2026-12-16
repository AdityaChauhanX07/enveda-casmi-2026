"""G3R = a fork notebook + NPR: a natural-product re-rank of ranks 2-25 by v80np's change of opinion (v80 stays in its slot).

v80np (adityachauhanx/casmi26-s3np-train) is v80 fine-tuned 12 epochs with natural products drawn 4x as often. Offline it
ranks held-out natural products (+0.030 PubChem-isomer MRR) and the 250 timsTOF panel answers (+0.044) better than the
uniform control, but put in the scorer slot it lost 0.014 twice (G2N, G3N): the fork averages raw cosine / fingerprint
features of the two scorers and tunes downstream weights on v80's scale. Here nothing upstream changes:
  * the private-model swap is patched to skip v80np, so v80 keeps the slot (both bundles are attached);
  * a last cell scores the frozen candidate lists with v80np in its own stage (the notebook's neural_scores.py, separate
    output file) and re-orders ranks 2-25 of the final submission by -1.5 ln(rank) + LAM * clip(z(v80np) - z(v80), +-3),
    z within the list over candidates scored by both; others get 0; rank 1 never moves; fails closed.

usage: build_npr.py KERNEL_DIR OUT_DIR [--slug=casmi26-g3r-0505-npr] [--lam=0.5]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

V80, V80NP = "popwenman/casmi26-scorer-train-v80", "adityachauhanx/casmi26-s3np-train"
SKIP_OLD = "if 'casmi-spectrum-model-v1' in str(_p) or 'kit_staged' in str(_p):"
SKIP_NEW = "if 'casmi-spectrum-model-v1' in str(_p) or 'kit_staged' in str(_p) or 'v80np' in str(_p):"

NPR_CELL = r'''# ===== Ours: NPR - natural-product re-rank with v80np; v80 keeps the scorer slot =====
# v80np = v80 fine-tuned 12 epochs drawing natural products 4x as often (adityachauhanx/casmi26-s3np-train). Offline it ranks
# held-out natural products (+0.030 PubChem-isomer MRR) and the 250 timsTOF panel answers (+0.044) better, but in the scorer
# slot it lost 0.014 twice (its raw cosine / fingerprint scales feed weights tuned on v80). Here the pipeline is untouched:
# v80np scores the frozen candidate lists in a separate stage, and only its change of opinion d = z(v80np) - z(v80) within a
# list re-orders ranks 2-25: -1.5 ln(rank) + LAM * clip(d, -3, 3), stable. Rank 1 never moves; candidates without both
# scores get d = 0. Runs last, after E180X. Fails closed.
_NPR_ON = True
_NPR_LAM, _NPR_GAMMA, _NPR_CLIP = __LAM__, 1.5, 3.0
_NPR_VERSION = "1.0.0"


def npr_bundle(work):
    """The public kit's model.py / features.py / config.json + v80np's config_used.json and weights."""
    import shutil
    from pathlib import Path
    hits = [p for p in Path("/kaggle/input").rglob("final_model.pt")
            if "v80np" in str(p) and (p.parent / "config_used.json").is_file()]
    if not hits:
        raise FileNotFoundError("v80np bundle not attached")
    src = sorted(hits, key=lambda p: len(str(p)))[0].parent
    dst = Path(work) / "npr_bundle"; dst.mkdir(parents=True, exist_ok=True)
    pub = Path(str(globals()["PUB_BUNDLE"]))
    for f in ("model.py", "features.py", "config.json"):
        shutil.copy2(pub / f, dst / f)
    for f in ("config_used.json", "final_model.pt"):
        shutil.copy2(src / f, dst / f)
    return dst, src


def npr_z(v):
    import numpy as np
    v = np.asarray(v, float); s = v.std()
    return (v - v.mean()) / s if s > 1e-9 else np.zeros_like(v)


def npr_reorder(cands, d, lam=_NPR_LAM, gamma=_NPR_GAMMA, clip=_NPR_CLIP):
    """Rank 1 fixed; ranks 2.. by -gamma ln(rank) + lam clip(d); Python's sort keeps ties in order."""
    import math
    if len(cands) < 3:
        return list(cands)
    rest = list(range(1, len(cands)))
    key = {i: -gamma * math.log(i + 1) + lam * max(-clip, min(clip, float(d[i]))) for i in rest}
    rest.sort(key=lambda i: -key[i])
    return [cands[0]] + [cands[i] for i in rest]


def npr_keyer():
    from rdkit import Chem, RDLogger
    RDLogger.DisableLog("rdApp.*")
    cache = {}

    def key(smi):
        if smi not in cache:
            k = None
            try:
                m = Chem.MolFromSmiles(smi)
                if m is not None:
                    k = Chem.MolToInchiKey(m)[:14] or None
            except Exception:
                k = None
            cache[smi] = k
        return cache[smi]
    return key


def npr_deltas(lists, a, b):
    """d per candidate of each list from two score tables (molecule_id, smiles, neural_score)."""
    import numpy as np
    key = npr_keyer()
    sa = {(m, s): v for m, s, v in zip(a.molecule_id.astype(str), a.smiles.astype(str), a.neural_score.astype(float))}
    sb = {(m, s): v for m, s, v in zip(b.molecule_id.astype(str), b.smiles.astype(str), b.neural_score.astype(float))}
    ka, kb = {}, {}                                   # molecule -> InChIKey-14 -> score, built only when needed
    def by_key(tab, cache, m):
        if m not in cache:
            cache[m] = {}
            for (mm, s), v in tab.items():
                if mm == m:
                    k = key(s)
                    if k and k not in cache[m]:
                        cache[m][k] = v
        return cache[m]
    out, stats = {}, dict(candidates=0, scored_both=0, by_key=0)
    for m, cands in lists.items():
        va, vb = [], []
        for s in cands:
            x, y = sa.get((m, s)), sb.get((m, s))
            if x is None or y is None:
                k = key(s)
                if k:
                    x = by_key(sa, ka, m).get(k) if x is None else x
                    y = by_key(sb, kb, m).get(k) if y is None else y
                    stats["by_key"] += int(x is not None and y is not None)
            va.append(x); vb.append(y)
        ok = np.array([x is not None and y is not None and np.isfinite(x) and np.isfinite(y) for x, y in zip(va, vb)])
        d = np.zeros(len(cands))
        if ok.sum() >= 3:
            d[ok] = npr_z([va[i] for i in np.flatnonzero(ok)]) - npr_z([vb[i] for i in np.flatnonzero(ok)])
        out[m] = d
        stats["candidates"] += len(cands); stats["scored_both"] += int(ok.sum())
    return out, stats


def npr_run(work, pipeline_done, enabled=True):
    import csv, io, json, os, sys, time, uuid
    from pathlib import Path
    import numpy as np, pandas as pd
    started = time.monotonic()
    audit = dict(version=_NPR_VERSION, status="started", lam=_NPR_LAM, gamma=_NPR_GAMMA)
    target = Path(work) / "submission.csv"
    try:
        if not enabled:
            audit["status"] = "disabled"
        elif not pipeline_done:
            audit["status"] = "fast commit: original bytes kept"
        else:
            before = target.read_bytes()
            rows = list(csv.reader(io.StringIO(before.decode("utf-8"), newline="")))
            if not rows or rows[0] != ["molecule_id", "smiles"]:
                raise ValueError("invalid submission header")
            lists = {r[0]: r[1].split(";") for r in rows[1:]}
            dst, src = npr_bundle(work); audit["bundle"] = str(src)
            out = Path(work) / "neural_v80np.parquet"
            t0 = time.monotonic()
            run_stage([sys.executable, CODE / "neural_scores.py", str(dst), "final_model.pt",
                       Path(work) / "frozen_candidate_evidence.parquet", Path(work) / "effective_query_spectra.parquet",
                       out, "cuda"], Path(work) / "npr_neural.log", "Neural scorer v80np (NPR)")
            audit["score_s"] = round(time.monotonic() - t0, 1)
            cols = ["molecule_id", "smiles", "neural_score"]
            a = pd.read_parquet(out, columns=cols)
            b = pd.read_parquet(Path(work) / "neural_ours.parquet", columns=cols)
            audit.update(rows_v80np=len(a), rows_v80=len(b),
                         corr=round(float(pd.Series(a.neural_score.to_numpy()).corr(pd.Series(b.neural_score.to_numpy())))
                                    if len(a) == len(b) else float("nan"), 3))
            deltas, stats = npr_deltas(lists, a, b)
            audit.update(stats)
            if stats["scored_both"] < 0.5 * stats["candidates"]:
                raise ValueError(f"too few candidates scored by both models: {stats}")
            output = {m: npr_reorder(c, deltas[m]) for m, c in lists.items()}
            changed = sum(output[m] != lists[m] for m in lists)
            rank2 = sum(len(lists[m]) > 1 and output[m][1] != lists[m][1] for m in lists)
            top1 = sum(output[m][0] != lists[m][0] for m in lists)
            dabs = np.concatenate([np.abs(v) for v in deltas.values()]) if deltas else np.zeros(1)
            audit.update(molecules=len(lists), changed_lists=changed, rank2_changed=rank2, top1_changed=top1,
                         mean_abs_d=round(float(dabs.mean()), 3))
            if top1:
                raise RuntimeError("rank 1 changed")
            if changed:
                stream = io.StringIO(newline="")
                writer = csv.writer(stream, lineterminator="\n")
                writer.writerow(["molecule_id", "smiles"])
                writer.writerows((m, ";".join(output[m])) for m in lists)
                after = stream.getvalue().encode("utf-8")
                check = {r[0]: r[1].split(";") for r in list(csv.reader(io.StringIO(after.decode("utf-8"), newline="")))[1:]}
                if list(check) != list(lists) or any(sorted(check[m]) != sorted(lists[m]) for m in lists):
                    raise ValueError("candidate permutation check failed")
                if target.read_bytes() != before:
                    raise RuntimeError("submission changed concurrently")
                (Path(work) / "submission_pre_npr.csv").write_bytes(before)
                tmp = target.with_name("submission.csv.npr_" + uuid.uuid4().hex)
                with tmp.open("xb") as handle:
                    handle.write(after); handle.flush(); os.fsync(handle.fileno())
                os.replace(tmp, target)
            audit["status"] = "applied"
    except Exception as error:
        audit.update(status="failed closed: original bytes kept", exception=repr(error)[:500])
    audit["elapsed_s"] = round(time.monotonic() - started, 1)
    try:
        (Path(work) / "npr_audit.json").write_text(json.dumps(audit, indent=2, default=str) + "\n")
    except Exception:
        pass
    return audit


if "ROOT" in globals():
    import time as _npr_t, json as _npr_json
    _npr_left = 8.7 * 3600 - (_npr_t.time() - float(globals().get("NB_T0", _npr_t.time())))
    if bool(globals().get("PIPELINE_DONE")):
        if _npr_left < 1800:
            print("[npr] skipped: session time guard, %.0f s left" % _npr_left, flush=True)
        else:
            print("[npr]", _npr_json.dumps(npr_run(str(ROOT), True, enabled=_NPR_ON)), flush=True)
    else:
        try:   # commit: self-test of the re-order and the delta, and the bundle assembly (submission.csv untouched)
            import numpy as _npr_np, pandas as _npr_pd
            assert npr_reorder(list("abcd"), [0, 0, 0, 0]) == list("abcd")
            assert npr_reorder(list("abcd"), [0, 0, 3, 0])[:2] == ["a", "c"]
            assert npr_reorder(list("abcd"), [9, -3, 0, 0])[0] == "a"
            assert npr_reorder(list("ab"), [0, 5]) == ["a", "b"]
            _a = _npr_pd.DataFrame(dict(molecule_id=["m"] * 4, smiles=["CCO", "CCN", "CCC", "CCCl"], neural_score=[1.0, 2.0, 3.0, 4.0]))
            _b = _a.assign(neural_score=[4.0, 3.0, 2.0, 1.0])
            _d, _st = npr_deltas({"m": ["CCO", "CCN", "CCC", "CCCl"]}, _a, _b)
            assert _st["scored_both"] == 4 and _d["m"][3] > 0 > _d["m"][0], (_d, _st)
            _dst, _src = npr_bundle(ROOT)
            _cu = _npr_json.loads((_dst / "config_used.json").read_text())
            assert "s3np" in _cu and (_dst / "final_model.pt").stat().st_size > 1e6, _cu.keys()
            print("[npr] commit dry run ok: bundle from", _src, "| lam", _NPR_LAM, "| ours slot:", globals().get("OURS_BUNDLE"),
                  flush=True)
        except Exception as _npr_e:
            print("[npr] commit dry run FAILED:", repr(_npr_e)[:400], flush=True)
'''


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    args = dict(a[2:].split("=", 1) for a in sys.argv[3:] if a.startswith("--") and "=" in a)
    slug, lam = args.get("slug", "casmi26-g3r-0505-npr"), float(args.get("lam", 0.5))
    md = json.loads((src / "kernel-metadata.json").read_text())
    nb = json.loads((src / md["code_file"]).read_text())
    hits = [i for i, c in enumerate(nb["cells"]) if c["cell_type"] == "code" and SKIP_OLD in "".join(c["source"])]
    assert len(hits) == 1, f"private-model swap not unique: {hits}"
    cell = nb["cells"][hits[0]]
    text = "".join(cell["source"]); assert text.count(SKIP_OLD) == 1
    cell["source"] = text.replace(SKIP_OLD, SKIP_NEW).splitlines(keepends=True)
    body = NPR_CELL.replace("__LAM__", repr(lam))
    compile(body, "npr_cell", "exec")
    nb["cells"].append(dict(cell_type="code", execution_count=None, metadata={}, outputs=[],
                            source=body.splitlines(keepends=True)))
    for c in nb["cells"]:
        if c["cell_type"] == "code":
            c["outputs"] = []; c["execution_count"] = None
    out.mkdir(parents=True, exist_ok=True)
    code_file = f"{slug}.ipynb"
    (out / code_file).write_text(json.dumps(nb, indent=1))
    md2 = dict(md)
    md2.update(id=f"adityachauhanx/{slug}", title=slug.replace("-", " "), code_file=code_file, is_private=True)
    md2.pop("id_no", None)
    assert V80 in md["kernel_sources"], md["kernel_sources"]
    md2["kernel_sources"] = list(md["kernel_sources"]) + ([V80NP] if V80NP not in md["kernel_sources"] else [])
    (out / "kernel-metadata.json").write_text(json.dumps(md2, indent=1))
    print("built", out / code_file, "| swap cell", hits[0], "| NPR cell", len(nb["cells"]) - 1, "| lam", lam,
          "| kernel sources", md2["kernel_sources"])


if __name__ == "__main__":
    main()
