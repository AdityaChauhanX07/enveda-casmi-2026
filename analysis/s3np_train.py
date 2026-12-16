# S3np: natural-product-weighted fine-tune of the kit spectrum scorer (Kaggle CPU script)
#
# Why: the kit (sanpier/casmi-spectrum-model-v1, the recipe behind popwenman's v80 in the fork) draws its training batches
# uniformly over molecules. 71 % of the training molecules are enveda-180 synthetic compounds and 8 % are natural products,
# while every test molecule is a natural product. A fine-tune that draws natural products more often may rank
# natural-product isomers better.
#
# 1. Holdout comparison, both arms from S2's stage-A checkpoint (kit recipe, 64 epochs; the 250 panel molecules and the
#    1,000-structure novelty validation held out): arm C (uniform sampling) vs arm N4 (natural products drawn 4x as often),
#    same steps and learning rate. Metrics: PubChem-isomer MRR on the novelty validation, natural products and others
#    separately, and the panel (timsTOF natural products; C1 lists fused at several weights), with paired bootstrap CIs.
# 2. If N4 beats C on the natural-product validation by >= DEPLOY['min_np_gain'] without losing more than
#    DEPLOY['max_panel_loss'] on the panel: the same fine-tune from popwenman's v80 weights on every structure, written as
#    casmi_spectrum_model_ours_v80np/{final_model.pt, config_used.json}: the only such pair in this kernel's output, so the
#    fork's private-model swap (first final_model.pt with a config_used.json beside it) picks it up.
import glob, json, os, shutil, sys, time
from pathlib import Path
import numpy as np, pandas as pd, torch
from torch.nn import functional as F

T0 = time.time()


def log(*a):
    print(f"[{time.time() - T0:7.0f}s]", *a, flush=True)


SMOKE = False
RUN_ARMS = ["C", "N4"]      # holdout arms trained in this run (CPU: ~13.5 min an epoch, so arms can run as separate kernels)
RUN_DEPLOY = "gate"         # 'gate': v80np when N4 beats C in this run; 'always'; 'never'
ARMS = [dict(name="C", npw=1.0), dict(name="N4", npw=4.0)]
EPOCHS, VAL_EVERY, HOURS, PMAX, GAMMAS = 12, 4, 11.0, 32, (0.25, 0.5, 1.0, 2.0)
DEPLOY = dict(npw=4.0, epochs=12, min_np_gain=0.01, max_panel_loss=0.01)
if SMOKE:
    EPOCHS, VAL_EVERY, DEPLOY["epochs"] = 2, 1, 1
DEADLINE = T0 + HOURS * 3600


def find(pattern, what):
    hits = sorted(glob.glob("/kaggle/input/**/" + pattern, recursive=True), key=len)
    assert hits, f"{what} not attached ({pattern})"
    return Path(hits[0])


kit = find("casmi_spectrum_model_v1/train.py", "kit").parent
sys.path.insert(0, str(kit))
from model import SpectrumCandidateModel  # noqa: E402
import train as kt  # noqa: E402

cache = find("s2_cache/molecules.parquet", "S2 prep cache").parent
INIT_A = find("holdout_A_best.pt", "S2 stage-A checkpoint")
V80 = find("casmi_spectrum_model_ours_v80/final_model.pt", "v80 bundle")
cfg = json.loads((kit / "config.json").read_text())
cfg.update(work=str(cache), require_gpu=False)
if SMOKE:
    cfg.update(steps_per_epoch=12, max_validation_molecules=60)
OUT = Path("/kaggle/working")
HOLD = OUT / "holdout"; HOLD.mkdir(parents=True, exist_ok=True)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
torch.set_num_threads(os.cpu_count() or 1)
log("device", device, "| threads", torch.get_num_threads(), "| torch", torch.__version__, "| smoke", SMOKE)
data = kt.Data(cfg)
data.x = np.array(data.x); data.meta = np.array(data.meta); data.fp = np.load(cache / "fingerprints.npy")
mol, spec = data.mol, data.spec
N_MOL, B, H, T, W, BITS = len(mol), cfg["batch_size"], cfg["hard_negatives"], cfg["temperature"], cfg["fp_score_weight"], cfg["fp_bits"]
log("molecules", N_MOL, "| spectra", len(spec), "| split", mol.split.value_counts().to_dict())

# natural-product keys: COCONUT pool entries (pool_meta src >= 2) and the natural-product knowledge table
nat = set()
for p in sorted(glob.glob("/kaggle/input/**/pool_meta.parquet", recursive=True), key=len)[:1]:
    t = pd.read_parquet(p, columns=["key", "src"]); nat |= set(t.loc[t.src >= 2, "key"].astype(str))
for p in sorted(glob.glob("/kaggle/input/**/natural_products.parquet", recursive=True), key=len)[:1]:
    t = pd.read_parquet(p)
    for c in ("ik14", "scorer_key"):
        if c in t.columns:
            nat |= set(t[c].dropna().astype(str))
assert len(nat) > 100000, f"natural-product keys missing: {len(nat)}"
IS_NP = mol.key.astype(str).isin(nat).to_numpy()
np_counts = {s: int(IS_NP[(mol.split == s).to_numpy()].sum()) for s in mol.split.unique()}
log("natural-product keys", len(nat), "| natural products by split", np_counts)

# PubChem pools: formula -> up to PMAX entries (unique canonical keys), entry -> training molecule (or -1)
parts = [np.load(f) for f in sorted(glob.glob("/kaggle/input/**/pools_*.npz", recursive=True))]
assert parts, "PubChem pools not attached"
pkey = np.concatenate([p["key"] for p in parts]); pfp = np.concatenate([p["fp"] for p in parts])
pkind = np.concatenate([p["kind"] for p in parts]); prange, base = {}, 0
for p in parts:
    for f, a, b in zip(p["formula"], p["off"][:-1], p["off"][1:]):
        prange[str(f)] = (base + int(a), base + int(b))
    base += len(p["key"])
key_to_mol = pd.Series(np.arange(N_MOL), index=mol.key.to_numpy())
emol = key_to_mol.reindex(pd.Index(pkey.astype(str))).fillna(-1).astype(np.int64).to_numpy()
pc_idx = np.full((N_MOL, PMAX), -1, np.int64)
for f, rows in mol.groupby("formula").indices.items():
    if f not in prange:
        continue
    a, b = prange[f]; ent = np.arange(a, b)
    _, first = np.unique(pkey[ent], return_index=True); ent = ent[np.sort(first)][:PMAX]
    pc_idx[rows, :len(ent)] = ent
PFP = torch.from_numpy(pfp).to(device)
SHIFTS = torch.arange(7, -1, -1, device=device, dtype=torch.uint8)


def unpack(b):                                  # packed (..., 256) uint8 -> (..., 2048) float, numpy bit order
    return ((b.unsqueeze(-1) >> SHIFTS) & 1).flatten(-2).float()


def unpack_np(b):
    return torch.from_numpy(np.unpackbits(b, axis=-1).astype(np.float32)).to(device)


# evaluation sets (as in S2)
val_ids = data.val[:cfg["max_validation_molecules"]]
kit_cands = kt.candidate_sets(data, cfg)
val_pc = {}
for i in val_ids:
    ent = pc_idx[i][pc_idx[i] >= 0]
    ent = ent[emol[ent] != i]
    if len(ent):
        val_pc[int(i)] = ent
pdir = find("panel_cands.parquet", "panel candidates").parent
pc_ = pd.read_parquet(pdir / "panel_cands.parquet"); pcfp = np.load(pdir / "panel_cand_fp.npy")
lib = spec.original_molecule_id.astype(str).to_numpy()
panel_rows = {}
for m in pc_.m.unique():
    i = key_to_mol.get(m)
    if i is None:
        continue
    r = data.by_mol[int(i)]; r = r[lib[r] == "enveda-np-examples"]
    if len(r):
        panel_rows[m] = r
panel_lists = {m: g.index.to_numpy() for m, g in pc_[pc_.ok].groupby("m") if m in panel_rows}
log("evaluation: novelty validation", len(val_ids), "| with a PubChem pool", len(val_pc),
    "| natural products among them", int(sum(IS_NP[i] for i in val_pc)), "| panel molecules", len(panel_lists))


@torch.inference_mode()
def queries(model, rows_list):
    model.eval()
    allr = np.concatenate(rows_list)
    seg = torch.from_numpy(np.repeat(np.arange(len(rows_list)), [len(r) for r in rows_list])).to(device)
    Z, P = [], []
    for a in range(0, len(allr), 512):
        z, p = model.encode_spectra(*data.batch(allr[a:a + 512], device)); Z.append(z.float()); P.append(p.float())
    Z, P = torch.cat(Z), torch.cat(P)
    n = torch.bincount(seg, minlength=len(rows_list)).float()[:, None]
    zs = torch.zeros(len(rows_list), Z.shape[1], device=device).index_add_(0, seg, Z) / n
    ps = torch.zeros(len(rows_list), P.shape[1], device=device).index_add_(0, seg, P) / n
    return zs, ps


@torch.inference_mode()
def score(model, fp, z, p):                     # the kit's inference score (inference.Scorer)
    return ((model.encode_molecules(fp) @ z) / T + W * (fp @ p) / BITS).cpu().numpy()


def rr_keys(order_keys, ans, cut=25):
    seen, k = set(), 0
    for x in order_keys:
        if x in seen:
            continue
        seen.add(x); k += 1
        if x == ans:
            return 1.0 / k if k <= cut else 0.0
    return 0.0


def zz(v):
    return (v - v.mean()) / (v.std() + 1e-9)


@torch.inference_mode()
def evaluate(model):
    ids = list(val_ids)
    zs, ps = queries(model, [data.by_mol[int(i)] for i in ids])
    kit_rr, pc_rr, pc_np = [], [], []
    for n, i in enumerate(ids):
        cand = kit_cands.get(int(i))
        if cand is not None:
            s = score(model, torch.as_tensor(np.asarray(data.fp[cand]), device=device, dtype=torch.float32), zs[n], ps[n])
            r = 1 + int(np.sum(s[1:] >= s[0])); kit_rr.append(1 / r if r <= 25 else 0.0)
        ent = val_pc.get(int(i))
        if ent is not None:
            fp = torch.cat([torch.as_tensor(np.asarray(data.fp[[i]]), device=device, dtype=torch.float32),
                            unpack(PFP[torch.from_numpy(ent).to(device)])])
            s = score(model, fp, zs[n], ps[n])
            r = 1 + int(np.sum(s[1:] >= s[0])); pc_rr.append(1 / r); pc_np.append(bool(IS_NP[i]))
    pc_rr, pc_np = np.asarray(pc_rr), np.asarray(pc_np)
    res = dict(kit_mrr25=float(np.mean(kit_rr)), pc_mrr=float(pc_rr.mean()), pc_mrr_np=float(pc_rr[pc_np].mean()),
               pc_mrr_other=float(pc_rr[~pc_np].mean()), n_pc=len(pc_rr), n_pc_np=int(pc_np.sum()))
    ms = list(panel_lists)
    zs, ps = queries(model, [panel_rows[m] for m in ms])
    acc = {"base": [], "model": [], **{f"g{g:g}": [] for g in GAMMAS}}
    for n, m in enumerate(ms):
        idx = panel_lists[m]; keys = pc_.key.to_numpy()[idx]; b = pc_.base.to_numpy()[idx]
        s = score(model, unpack_np(pcfp[idx]), zs[n], ps[n])
        for name, v in (("base", b), ("model", s), *((f"g{g:g}", zz(b) + g * zz(s)) for g in GAMMAS)):
            acc[name].append(rr_keys(keys[np.argsort(-v, kind="stable")], m))
    res.update({f"panel_{k}": float(np.mean(v)) for k, v in acc.items()}); res["n_panel"] = len(ms)
    res["_pc_rr"] = pc_rr.round(5).tolist(); res["_pc_np"] = pc_np.tolist()
    res.update({f"_panel_{k}": np.round(v, 5).tolist() for k, v in acc.items() if k != "base"})
    return res


def public(rec):
    return {k: v for k, v in rec.items() if not k.startswith("_")}


def paired(a, b, mask=None, n=2000, seed=0):
    """Mean of b - a over paired molecules with a 95 % bootstrap interval."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if mask is not None:
        a, b = a[mask], b[mask]
    d = b - a; rng = np.random.default_rng(seed)
    boots = d[rng.integers(0, len(d), (n, len(d)))].mean(1)
    return dict(mean=round(float(d.mean()), 4), lo=round(float(np.quantile(boots, 0.025)), 4),
                hi=round(float(np.quantile(boots, 0.975)), 4), n=int(len(d)))


POOLS = {}


def finetune(name, init, npw, epochs, refit=False):
    seed = cfg["seed"] + 7
    kt.seed_all(seed); rng = np.random.default_rng(seed)
    ids = np.arange(N_MOL) if refit else data.train
    if refit not in POOLS:
        tp = time.time(); POOLS[refit] = kt.hard_pools(mol, ids, cfg["negative_pool"])
        log("kit pools", len(POOLS[refit]), f"{time.time() - tp:.0f}s")
    pools = POOLS[refit]
    model = SpectrumCandidateModel(cfg).to(device)
    ck = torch.load(init, map_location="cpu", weights_only=True)
    model.load_state_dict(ck["state_dict"])
    opt = torch.optim.AdamW(model.parameters(), lr=cfg["lr"], weight_decay=cfg["weight_decay"])
    counts = np.zeros(BITS)
    for a in range(0, len(ids), 4096):
        counts += np.asarray(data.fp[ids[a:a + 4096]]).sum(0)
    pos_weight = torch.tensor(np.clip((len(ids) - counts) / (counts + 1), 1, 20), device=device, dtype=torch.float32)
    w = np.where(IS_NP[ids], npw, 1.0); p = w / w.sum()
    hist, stopped = [], False
    for ep in range(1, epochs + 1):
        model.train(); losses, t, n_np = [], time.time(), 0
        for step in range(cfg["steps_per_epoch"]):
            if time.time() > DEADLINE:
                stopped = True; break
            bi = rng.choice(ids, min(B, len(ids)), replace=False, p=p)
            n_np += int(IS_NP[bi].sum())
            sr = np.array([rng.choice(data.by_mol[int(i)]) for i in bi])
            negi = np.stack([rng.choice(pools[int(i)], H, replace=len(pools[int(i)]) < H) for i in bi])
            dup = np.isin(negi, bi)
            for r in range(len(negi)):
                seen = set()
                for j, k in enumerate(negi[r]):
                    if int(k) in seen:
                        dup[r, j] = True
                    seen.add(int(k))
            fp = torch.tensor(np.asarray(data.fp[bi]), device=device, dtype=torch.float32)
            negfp = torch.tensor(np.asarray(data.fp[negi.reshape(-1)]), device=device, dtype=torch.float32)
            opt.zero_grad(set_to_none=True)
            z, pred = model.encode_spectra(*data.batch(sr, device, augment=True))
            m = model.encode_molecules(fp)
            nm = model.encode_molecules(negfp).reshape(len(bi), H, -1)
            logits = torch.cat([z @ m.T / T, torch.einsum("bd,bkd->bk", z, nm).div(T).masked_fill(
                torch.from_numpy(dup).to(device), float("-inf"))], 1)
            retrieval = F.cross_entropy(logits.float(), torch.arange(len(bi), device=device))
            auxiliary = F.binary_cross_entropy_with_logits(pred.float(), fp, pos_weight=pos_weight)
            loss = retrieval + cfg["aux_weight"] * auxiliary
            if not torch.isfinite(loss):
                raise RuntimeError("Nonfinite loss")
            loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step()
            losses.append(float(loss.detach()))
        if not losses:
            break
        rec = dict(epoch=ep, loss=round(float(np.mean(losses)), 4), steps=len(losses), seconds=round(time.time() - t, 1),
                   np_share=round(n_np / (len(losses) * B), 3), partial=stopped)
        if not refit and (ep % VAL_EVERY == 0 or ep == epochs or stopped):
            te = time.time(); rec.update(evaluate(model)); rec["eval_seconds"] = round(time.time() - te, 1)
        hist.append(rec); log(name, "REFIT" if refit else "HOLDOUT", json.dumps(public(rec)))
        if stopped:
            break
    return model, hist, stopped


def save_report():
    (OUT / "s3np_report.json").write_text(json.dumps(report, indent=1, default=str))


report = dict(cfg=cfg, arms=ARMS, run_arms=RUN_ARMS, run_deploy=RUN_DEPLOY, epochs=EPOCHS, deploy=DEPLOY,
              natural_products=np_counts, smoke=SMOKE)
if RUN_ARMS:
    init = SpectrumCandidateModel(cfg).to(device)
    init.load_state_dict(torch.load(INIT_A, map_location="cpu", weights_only=True)["state_dict"])
    te = time.time(); report["init"] = evaluate(init); report["init"]["eval_seconds"] = round(time.time() - te, 1)
    log("init (stage A)", json.dumps(public(report["init"]))); del init
    save_report()
final = {}
for arm in ARMS:
    if arm["name"] not in RUN_ARMS:
        continue
    model, hist, stopped = finetune(arm["name"], INIT_A, arm["npw"], EPOCHS)
    torch.save(dict(state_dict={k: v.detach().cpu() for k, v in model.state_dict().items()}, arm=arm),
               HOLD / f"s3np_{arm['name']}_last.pt")
    report[f"arm_{arm['name']}"] = [public(r) for r in hist]
    final[arm["name"]] = next((r for r in reversed(hist) if "pc_mrr" in r), None)
    report[f"final_{arm['name']}"] = final[arm["name"]]          # per-molecule vectors, for gating across separate runs
    del model; save_report()

c, n4 = final.get("C"), final.get("N4")
gate = dict(ok=False)
if c and n4:
    best = lambda r: max(r[f"panel_g{g:g}"] for g in GAMMAS)
    gate.update(np_gain=round(n4["pc_mrr_np"] - c["pc_mrr_np"], 4), other_gain=round(n4["pc_mrr_other"] - c["pc_mrr_other"], 4),
                panel_best_gain=round(best(n4) - best(c), 4),
                ci_np=paired(c["_pc_rr"], n4["_pc_rr"], np.asarray(c["_pc_np"])),
                ci_all=paired(c["_pc_rr"], n4["_pc_rr"]),
                ci_panel_g1=paired(c["_panel_g1"], n4["_panel_g1"]),
                ci_panel_model=paired(c["_panel_model"], n4["_panel_model"]))
    gate["ok"] = gate["np_gain"] >= DEPLOY["min_np_gain"] and gate["panel_best_gain"] >= -DEPLOY["max_panel_loss"]
report["gate"] = gate; save_report()
log("gate", json.dumps(gate))

if RUN_DEPLOY == "always" or (RUN_DEPLOY == "gate" and gate["ok"]) or SMOKE:
    secs = [r["seconds"] for k in ("arm_C", "arm_N4") for r in report.get(k, []) if not r.get("partial")]
    ep_s = float(np.mean(secs)) * 1.15 if secs else 600.0
    ep = int(min(DEPLOY["epochs"], max(0, (DEADLINE - time.time() - 900) // ep_s)))
    log("v80np: fine-tune of v80 on every structure,", ep, "epochs at", DEPLOY["npw"], "x natural products")
    if ep >= 1:
        model, hist, stopped = finetune("v80np", V80, DEPLOY["npw"], ep, refit=True)
        dst = OUT / "casmi_spectrum_model_ours_v80np"; dst.mkdir(parents=True, exist_ok=True)
        torch.save(dict(state_dict={k: v.detach().cpu() for k, v in model.state_dict().items()}, epoch=ep, stage="s3np_v80np"),
                   dst / "final_model.pt")
        v80cfg = V80.parent / "config_used.json"
        cu = json.loads(v80cfg.read_text()) if v80cfg.is_file() else dict(cfg)
        cu["s3np"] = dict(init="popwenman/casmi26-scorer-train-v80", npw=DEPLOY["npw"], epochs=ep, steps_per_epoch=cfg["steps_per_epoch"],
                          natural_product_keys=len(nat), stopped=stopped)
        (dst / "config_used.json").write_text(json.dumps(cu, indent=1))
        for f in ("config.json", "model.py", "features.py", "inference.py"):
            if (kit / f).is_file():
                shutil.copy2(kit / f, dst / f)
        report["v80np"] = dict(epochs=ep, history=hist, stopped=stopped)
report["seconds"] = round(time.time() - T0); save_report()
log("done", json.dumps(dict(gate=gate.get("ok"), np_gain=gate.get("np_gain"), panel_best_gain=gate.get("panel_best_gain"),
                            v80np="v80np" in report)))
