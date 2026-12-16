# ===== Metric-key clean-up (ours): one entry per metric key, no unreadable SMILES =====
# The metric reads each list in order and scores the first entry whose key (tautomer-canonical InChIKey first block,
# RDKit 2026.03.3) equals the answer's key. A later entry with a key already listed, or a SMILES RDKit cannot read, can
# never be scored but still pushes every entry below it down one rank. Removing such entries keeps the order of all
# others, so MRR@25 can only stay the same or rise. Upstream stages key some lists on the plain InChIKey first block
# (the analog channel, its rank-2 insert), so a tautomer of a listed structure can slip in. Every list keeps at least
# one entry; any failure keeps submission.csv as it is.
def _metric_dedup(work='/kaggle/working'):
    import json
    import os
    import time
    import pandas as pd
    from rdkit import Chem, RDLogger
    from rdkit.Chem.MolStandardize import rdMolStandardize
    RDLogger.DisableLog('rdApp.*')
    taut = rdMolStandardize.TautomerEnumerator()
    cache = {}

    def key(s):                      # (readable, metric key or None when the key itself fails)
        if s not in cache:
            m = Chem.MolFromSmiles(s)
            k = None
            if m is not None:
                try:
                    ik = Chem.MolToInchiKey(taut.Canonicalize(m))
                    k = ik[:14] if ik else None
                except Exception:
                    k = None
            cache[s] = (m is not None, k)
        return cache[s]

    t0 = time.time()
    path = os.path.join(work, 'submission.csv')
    sub = pd.read_csv(path, dtype=str, keep_default_na=False)
    audit = dict(lists=len(sub), changed=0, duplicates=0, unreadable=0)
    out = []
    for smis in sub.smiles:
        lst = [t for t in smis.split(';') if t]
        seen, keep = set(), []
        for t in lst:
            ok, k = key(t)
            if not ok:
                audit['unreadable'] += 1
                continue
            if k is not None:
                if k in seen:
                    audit['duplicates'] += 1
                    continue
                seen.add(k)
            keep.append(t)
        if not keep:                 # nothing readable: leave the list exactly as it was
            keep = lst
        audit['changed'] += keep != lst
        out.append(';'.join(keep))
    res = sub.assign(smiles=out)
    assert len(res) == len(sub) and (res.molecule_id == sub.molecule_id).all()
    assert all(1 <= len(x.split(';')) <= 25 for x in res.smiles)
    audit['seconds'] = round(time.time() - t0, 1)
    if audit['changed']:
        sub.to_csv(os.path.join(work, 'submission_pre_dedup.csv'), index=False)
        res.to_csv(path + '.dedup_tmp', index=False)
        os.replace(path + '.dedup_tmp', path)
    print('[dedup]', json.dumps(audit), flush=True)


try:
    _metric_dedup()
except Exception:
    import traceback
    traceback.print_exc()
    if not globals().get('IS_RERUN'):
        raise
    print('[dedup] failed in the scoring rerun: submission.csv kept', flush=True)
