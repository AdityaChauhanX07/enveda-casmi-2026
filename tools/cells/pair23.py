# ===== Pair23 (jaxa623, "CASMI26 LB 0.522 | When should R3 overtake R2"): catalogue evidence for ranks 2 and 3 =====
# Candidates 2 and 3 swap only when candidate 3 has more LOTUS references and a logistic margin on the log PubMed,
# log substance and log(1 + LOTUS) differences (fitted by jaxa623 on the public natural-product panel benchmark) is
# positive. Rank 1 and the candidate set never change. The catalogue fields come from the documentation re-rank cell
# (`_pair_priors`). The functions are jaxa623's, unchanged; ours is only the guard below: without priors, or on any
# error, the scoring rerun keeps submission.csv as it is, while a commit run raises so a wiring fault shows up there.
"""Apply one independent V6 pair experiment to the final ICE+GL ordering."""
import json
import math
import os
from collections import Counter
from pathlib import Path
import pandas as pd


def catalogue_decision(rows, position, priors, weights):
    if len(rows) < position + 2:
        return "too_short"
    incumbent, challenger = rows[position:position + 2]
    first = priors.get(incumbent)
    second = priors.get(challenger)
    if first is None or second is None:
        return "missing_annotation"
    if not first[0] or not second[0] or first[0] == second[0]:
        return "invalid_pair"
    a, b = first[1:], second[1:]
    if not all(math.isfinite(x) and x >= 0 for x in (*a, *b)):
        return "missing_annotation"
    if b[2] <= a[2]:
        return "lotus_protected"
    margin = math.fsum((weights[0], weights[1]*(b[0]-a[0]), weights[2]*(b[1]-a[1]),
                        weights[3]*(math.log1p(b[2])-math.log1p(a[2]))))
    return "swapped" if margin > 0 else "model_protected"


def update_pairs(path, priors, position, weights):
    if position not in (0, 1) or len(weights) != 4 or not all(map(math.isfinite, weights)):
        raise ValueError("Invalid pair specification")
    source = pd.read_csv(path, dtype=str, keep_default_na=False)
    col = "smiles" if "smiles" in source else "predicted_smiles"
    assert len(source) and source.molecule_id.is_unique
    target = source.copy()
    counts = Counter()
    for idx, raw in source[col].items():
        sep = ";" if ";" in raw else " "
        rows = raw.split(sep)
        decision = catalogue_decision(rows, position, priors, weights)
        counts[decision] += 1
        if decision == "swapped":
            before = rows.copy()
            rows[position], rows[position+1] = rows[position+1], rows[position]
            assert sorted(rows) == sorted(before) and (position == 0 or rows[0] == before[0])
            target.at[idx,col] = sep.join(rows)
    tag = "pair23" if position == 1 else "pair12"
    audit = dict(tag=tag, rows=len(source), decisions=dict(counts),
                 rank1_swaps=counts["swapped"] if position == 0 else 0)
    assert (source[col] != target[col]).sum() == counts["swapped"]
    temp = path.with_name(tag + ".tmp.csv")
    target.to_csv(temp, index=False)
    assert pd.read_csv(temp, dtype=str, keep_default_na=False).equals(target)
    source.to_csv(path.with_name("submission_before_" + tag + ".csv"), index=False)
    path.with_name(tag + "_audit.json").write_text(json.dumps(audit, indent=2))
    os.replace(temp, path)
    return audit

try:
    _p23_priors = globals().get('_pair_priors') or {}
    if not _p23_priors:
        if not globals().get('IS_RERUN'):
            raise RuntimeError('pair23: no catalogue priors from the documentation re-rank cell')
        print('[pair23] skipped: no catalogue priors, submission.csv kept', flush=True)
    else:
        print('[pair23]', update_pairs(Path('/kaggle/working/submission.csv'), _p23_priors, 1,
                                       [-0.36039125672225636, 0.1515662142576508, 0.4381035270846337, 0.48526805351324986]), flush=True)
except Exception:
    import traceback
    traceback.print_exc()
    if not globals().get('IS_RERUN'):
        raise
    print('[pair23] failed in the scoring rerun: submission.csv kept', flush=True)
