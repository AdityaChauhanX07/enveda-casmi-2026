# CASMI 2026: facts, landscape, strategy, schedule

Last updated: 2026-11-12. Final deadline 2026-12-14 23:59 UTC (entry/merge 2026-12-07).

## 0. Status (2026-11-12, 08:30 UTC)

**Leaderboard.** #1 0.540, #2 0.539, #3 0.534, #4 0.527, #5 0.510, #10 ~0.503, #20 0.497. Public notebooks top out at
~0.500. Ours: Fork B 0.487 (58253022), fixed Fork A 0.486 (58257995), fixed Fork A + networking 0.486 (58258520).

**Budget.** Scoring reruns count against the weekly 30 GPU h (API `GetAcceleratorQuotaStatistics`, reset Saturday
00:00 UTC; 26 h used this week). A rerun takes ~4.5 h, a smoke commit ~0.5-1 h, so ~5-6 submissions per week. The LB
(~125 molecules, 31 % of the test) cannot resolve gains below ~0.005: it is a crash check and a coarse sanity check,
never a tuning tool. Only 2 batch-GPU sessions run at once. CPU-only Kaggle jobs are free and used for model runs
on the panel (`casmi26-fs-panel-logits`, `casmi26-fs-panel-spectra`, `casmi26-rel-cpu-check`).

**Rules.** Host (thread 752297): automated, unsupervised processing across test spectra at inference is allowed
(networking, neighbour edits). Open NC data allowed, NIST not. Class shares stay hidden; class 3 may be concentrated
in the private 69 % (speculation, thread 755039), so class-3 gains matter more than the public LB shows.

**Panel findings (250 np-examples, fold-safe models only, `docs/log.md` has every number).**
- Misses are close calls between same-formula isomers (61 of 65); formula or mass-error priors add nothing.
- Five fold-safe FPNets averaged: 0.243 alone / 0.840-0.845 with documentation vs 0.208 / 0.826 for fold 0.
  Shipping them inside the fork's PubChem channel is pointless (A+B logits are ~11x larger); used in our overlay.
- Second-opinion re-ranking of fork-like lists: <= +0.003. Spectrum weighting / pooling variants: no gain.
- Networking overlay: +0.006-0.011 on the panel, LB-neutral (0.486 vs 0.486). Kept.
- Neighbour-edit generator, products scored z + 0.2 x source doc + 0.5 x log(routes): +0.018 / +0.009 at 25 % class 3
  (class-2 -0.001), twice the gain of the first version (z + 3).
- PubChem-relative generator (new): 99 % of panel answers have a one-edit relative in PubChem. Per edit window
  (13 edits each way) the 150 best-documented rows, ECFP4 pass, 40 fully scored, top 3 relatives; products scored
  z + 0.15 x relative doc + 0.5 x log(routes): 138-141/250 answers rebuilt, class-2 lists -0.0002, class-3 lists
  +0.19 (cache grid, `experiments/relatives_cache.py`). Undocumented class-2 answers: net +0.048 (rebuilt from
  documented relatives). In `casmi/edit_overlay.py` (`relatives=1`), pooled over 4 processes with an in-process
  fallback and a deadline, weakest lists first, 40 min budget (~150-200 of 400 molecules on Kaggle's vCPUs).
- **Both generators end to end** (`edit_overlay_panel.py --relatives=1`): **+0.039 / +0.042 at 25 % class 3**
  (class-3 lists 0.175 / 0.186, class-2 lists -0.005); break-even class-3 share ~3 %.

**Notebooks.** a6 = Fork A + networking + both generators with the a6 setting (20 ECFP4 + 20 best-documented rows
fully scored per window; panel net +0.0182 / +0.0549 at 10 / 25 % class 3, class-3 lists 0.238, class-2 -0.0062) and
b6 = Fork B + the same; hardened against odd inputs (per-molecule isolation, edge-case harness clean locally and on
Kaggle with the real models). Relative search budget 60 min in the scoring run (~75 % coverage). a7 / b7 = a6 / b6 +
four relatives kept per window (panel: class-3 lists 0.258, net +0.0198 / +0.0596 at 10 / 25 % class 3, same time).
**a7 scored 0.412** (Fork A + networking 0.486): the edit overlay inserts generated products above correct leaders
that are less documented than the panel's answers (`experiments/lowdoc_leader.py`: doc <= 6 reproduces the -0.074).
Edit overlay dropped; b7 and a8 not run. **a8n** = Fork A + networking + library-consistency overlay (no added
candidates, no documentation term; panel class-2 lists +0.030, 0.8 % of class-1 answers flagged) is the next A/B
against a3. One CASMI GPU job at a time (another competition on the account needs the second slot).

**Next.** Goal: top ranks (0.487 is ~rank 948; gold line ~0.503, top 10 0.510-0.549). Public frontier 0.495; the common public 0.492 = Fork B + the in-test network rerank N-1c at LAM 0.35. A public 59-arm study found no single knob above +0.006: the gap needs a new signal. Ours: **DreaMS analogue support**, now with (i) own-spectrum exclusion (a class-2 answer has no public spectra; wrong library compounds matched their own spectra), exempting the query's spectral-library matches (class 1), and (ii) a damped within-list z (eps 0.01, lambda 1.5). Panel gains at lambda 1.5: documentation-free class 2 +0.05-0.06, documentation-misleading +0.074, documentation-heavy +0.025, class 1 +0.008 / -0.012 (answer visible / hidden in the references); MassSpecGym references only (the train-library references, 96k spectra, are neutral on the panel). Nov 18: **C1p** (compliant, CPU, commit run done) and **N2D** (Fork B + N-1c 0.35 + overlay, GPU) - N2D only if the GPU quota left after the three Nov 17 fork reruns covers a ~4.5 h rerun without starving the account's other work; otherwise after the Sat Nov 21 reset. F6 / F2 / F7 tell whether documentation helps the fork on hidden answers (also decides whether C1 should bring documentation back). Later: stack heliosli's public overlays on the 0.492 base; newer public library releases for class 1 (host-allowed); keep a guarded class-3 option for the finals (the private split may hold more class 3). Finals: #1 = best fork variant whose gain is consistent across related variants, #2 = a second fork bet (e.g. + guarded class-3 generator); the compliant C1 track stays only as a free CPU testbed for signals. Compute: full Kaggle GPU quota from the Sat Nov 21 reset (~6 fork reruns / week); Colab, Azure for Students (~$96) and my RTX 4060 laptop for offline work (not attached yet).

## 1. Verified facts

**Rules (Kaggle API + rules tab).** Featured code competition, notebook-only submissions, internet off,
CPU or GPU notebook <= 9 h, output `/kaggle/working/submission.csv`. 5 submissions/day, 2 finals,
max team 5, $50k (1st $16k, top 5 paid). External data and pretrained models allowed if free and
public. Data license CC BY-NC 4.0. Winners must release code (MIT listed). No private sharing,
no hand-labelling. Host allows newer releases of train.parquet's source libraries (discussion #750684, Oct 28).

**Metric (official notebook `metric/casmi-mean-reciprocal-rank`, replicated in `casmi/metric.py`).**
MRR@25. Key = RDKit 2026.03.3: RemoveStereochemistry -> TautomerEnumerator.Canonicalize -> InChIKey[:14].
Duplicates and unparseable SMILES still consume a rank position -> dedupe on the key before writing.
>= 1 guess per molecule, <= 25. Answer cell may list several acceptable isomers (comma-separated).
Install RDKit from the official wheel dataset `metric/rdkit-2026-3-3-wheel` (not in the Kaggle image).

**Data.** train.parquet: 2,539,608 spectra, 275,810 structures, 11 libraries, 121 adduct strings.
Visible test.parquet is a dummy (400 molecules, 1,213 spectra copied from enveda-180); the hidden set
(~400 molecules, ~1,500 spectra, 157–1,159 Da, 10 adducts) replaces it at scoring time.

- enveda-np-examples (the test-like set): 1,184 spectra, 250 structures, all 10 test adducts
  ([M+H]+ 569, [M-H]- 276, [M+CH2O2-H]- 105, [M+NH4]+ 98, [M+Na]+ 80, [M-H2O+H]+ 24, [M+K]+ 16,
  [M-2H2O+H]+ 8, [M+Cl]- 7, [M-H2O-H]- 1); CE 20/35/40/60/80 and merged [20,50], [20,40,60], [20,40,60,80];
  precursor m/z 132–1154 (median 388); all 250 structures also have spectra in other libraries.
- timsTOF precursor |ppm| error: np-examples p50 1.65, p90 3.19, p99 6.62, p99.9 11.0, max 21.1;
  enveda-180 p50 0.98, p99 4.4, max 7.1.
- Bruker-like spectra outside Enveda libraries: only 8,125 spectra / 3,808 structures (MoNA, RIKEN, GNPS).
- Dummy test noise: median 230 peaks/spectrum (max 3,259); half of all peaks < 0.02 % of base peak.

## 2. Landscape (2026-11-05)

Leaderboard: #1 0.536, #2 0.521, #3 0.519, #5 0.504, #10 0.490, #20 0.486; 4,775 teams.
Public LB ~ 1/3 of molecules (~125–133); private ~ 2/3.
Best public notebooks: heliosli `casmi26-0-482` (0.482; two inputs look private),
alexchilton `casmi26-lb-0-480-neural-ensemble` (0.480; all inputs public -> fork target),
zz3t3rn41 `casmi26-peaks-to-structures-v2`, flexonafft `casmi26-closing-the-evidence-gap`.

All are one shared stack:
- Candidates: train + COCONUT (0.71 M) within 10 ppm + analogue generation (engine 1);
  ChEBI, LIPID MAPS, PubChemLite (engine 2); PubChem tier of 105.9 M screened by fingerprint models.
- Scorers: FPNets, LightGBM rankers, ICEBERG + GLACIER forward models, MetFrag-lite, neural
  spectrum<->structure model (sanpier), same-formula isomer reranker, PubChem documentation prior,
  newer library releases (MSnLib 2026-07, GNPS 2026-10, MassBank 2026.03).
- Final order: hand-set RRF weights / promotion thresholds, many tuned on the public split (fragile).
- Runtime: time guard at 7 h -> little headroom inside the 9 h limit.

Public datasets they use (all reusable): `dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets`
(20 GB, whole stack), `casmi26-pubchem-popularity-prior` (80 GB), `casmi26-natural-product-knowledge-table`,
`casmi26-natural-product-panel-benchmark` (250 np-examples with every candidate + score),
`casmi26-fold-safe-fpnet` (5 identity-disjoint folds, models never saw their fold or np-examples),
`sanpier/casmi-spectrum-model-v1`, `sanpier/catalogue-experiment-saner`,
`qwertykeypadapple/casmi26-lotus-candidates`, `hengck23/hengck23-dreams-enveda-casmi26` (DreaMS),
`metric/rdkit-2026-3-3-wheel`.

Lessons from competitors' public logs:
- Forks that drop the author's pinned Docker image silently lose ~0.04.
- Validation on random enveda-180 structures ranked ideas in the wrong order; np-examples under class masks
  predicted the LB. Leakage is huge: FPNet top-1 97 % on seen vs 68 % on unseen molecules.
- Ranker training rows (how test-like) mattered more than a better fingerprint model.
- Candidate pruning silently dropped true answers; a fragment channel was dead above 34 bonds.
- Library-only pipelines: ~0.93 on class-1 validation but 0.12–0.15 on the LB -> class 1 is ~15–25 % of test.

## 3. Strategy

Borrow the engines, own the measurement and the final decision, add evidence nobody public has.
1. Learned final ranker (LambdaMART) trained on leak-free, test-like simulations, replacing LB-tuned fusion.
2. New evidence: more public libraries, test-set networking, class-3 generator.
3. Better isomer discrimination only where the benchmark shows it is the bottleneck.

## 4. Schedule (revised 2026-11-11, compressed after a 6-day slip)

| Phase | Dates | Goal | Gate |
|---|---|---|---|
| 0 | Nov 11-13 | On the board: Fork B score, patched Fork A (smoke-tested) | a fork reproduces ~0.49-0.50 |
| 1 | Nov 12-18 | Networking overlay on the best fork (first LB A/B), neighbour-edit generator, re-ranker prototype on leak-free panel features | each beats the base on the panel |
| 2 | Nov 19-28 | Differentiators: test-set networking, class-3 generator, leak-free re-ranker rows | each shows a gain on the benchmark |
| 3 | Nov 29-Dec 9 | One hardened notebook, stage time guards, fallback chain; <= 3 LB checks/day | <= 7.5 h, no failed reruns |
| 4 | Dec 10-14 | Freeze Dec 10, clean-fork rerun, pick 2 finals | best validated + one higher-upside variant |

Additions are overlays on the forked stack's final candidate lists (as the public overlays do), so the stack's
runtime and candidate set stay intact and every overlay can fall back to the stack's own answer.

**NP-Bench (phase 1).** Queries: 250 np-examples (fold-safe models only) + newly released public spectra of
structures absent from train.parquet (leak-free for every public model, natural class-2 behaviour).
Masks: C1 (hide own spectra), C1-sparse (keep 1–2 references from other instruments), C2 (hide all
spectra, keep in pools), C2-low-doc (poorly documented structures; np-examples inflate the documentation
prior: 0.51 -> 0.95), C3 (remove from every pool incl. PubChem). Run expensive engines once per
query x mask, cache per-candidate evidence, iterate rankers on CPU in seconds.

**Ranker features (phase 2).** Engine scores/ranks, FP likelihoods (several models), neural scores,
ICEBERG/GLACIER similarity, fragment explanation, library similarity per adduct, timsTOF mass-error
likelihood, formula plausibility, documentation/NP priors, within-list margins, best-library-hit strength
(learned class gating). Grouped CV by structure, class-mixture rows.

**New evidence (phase 3, by gain per effort).**
1. External libraries: newest MSnLib, GNPS, MassBank, MoNA, MS-DIAL, RIKEN; dedupe vs train; match
   thresholds from timsTOF false-hit rates. CPU.
2. Test-set networking: compare the ~400 test molecules with each other, propagate confident IDs to
   relatives (aglycone + sugar, +/- CH2, +/- O ...), pseudo-labels within the run. CPU.
3. Class-3 generator: biotransformation edits of top candidates to hit the exact formula (hexose,
   deoxyhexose, pentose, glucuronide, acetyl, malonyl, coumaroyl, caffeoyl, feruloyl, galloyl, methyl,
   hydroxyl, prenyl, sulfate, +/- H2), pruned by fragment consistency, gated by a class-3 detector.
4. Formula inference from fragment subformulas with the timsTOF error model (ranker features).
5. Own neural scorers (contrastive, isomer hard negatives, fold-safe) only if NP-Bench shows headroom.

Parked: full de novo generators (DiffMS/MSNovelist-style, ~0–2 % exact match); retraining ICEBERG on timsTOF (stretch).

## 5. Compute (no budget)

Kaggle CPU sessions (no weekly quota, 12 h, several in parallel) for bulk evidence generation;
Kaggle GPU 30 h/week and TPU 20 h/week (confirmed on the account) for submissions and training;
any dev box for ranker training. Big artifacts go to private Kaggle datasets, code to this repo.

## 6. Operating rules

- Every change gets an NP-Bench number per class before any LB submission; one idea per submission.
- Log every run (date, config, NP-Bench, LB) in `docs/log.md`.
- Pin Docker image + RDKit 2026.03.3; dedupe with `casmi.metric.ik14`; always 1–25 guesses; fallbacks.
- Choose finals by NP-Bench + LB agreement, never by public LB alone.

## 6b. Final selection rule (decide Dec 10, select on Kaggle by Dec 12; deadline Dec 14)

The private board (~70 % of the test, ~290 molecules) decides; the public board (~125 molecules, one molecule = 0.004,
same-code reruns +-0.002-0.004) only screens. Two finals:
1. **Final 1 = the safe frontier pick:** our highest public score built on the strongest public lineage with only small,
   reviewed changes (source C, NPR-type cells). Ties: the one closest to the public notebook with the most independent
   reproductions.
2. **Final 2 = a different bet:** the best submission whose candidate order differs materially from final 1 (another
   component set, e.g. an NPR / tier-scorer variant or an independently reproduced public line), with a public score within
   0.004 of final 1. Principled differences over knob tweaks; never two near-copies.
3. **Never selected:** scorer-slot swaps (-0.014 three times), unreviewed large rewrites, anything with a compliance doubt
   (NIST data or its derivatives are banned; GNPS-NIST14-MATCHES and historical CASMI records are allowed), notebooks
   whose datasets are not public.
4. Before selecting: re-check each final's commit log and data sources, and that both scored without errors.

## 7. Immediate next steps

**2026-11-19: S2, a stronger second scorer for the fork.** Data on Kaggle CPU (free):
`casmi26-s2-prep` (kit cache + novelty holdout + panel lists) and `casmi26-s2-pools-0..3` (PubChem isomer pools).
Then `casmi26-s2-train`: a CPU smoke run, then one GPU run (~1-1.75 h: kit recipe vs kit + PubChem negatives on the
same split, refit of the better one). Adopt only if the novelty-holdout PubChem MRR and the panel's fused MRR both
beat the kit-recipe baseline; LB test as N2 with `--ours=adityachauhanx/casmi26-s2-train` after N2 itself is scored.

**Result (GPU run, 1.14 h):** at 64 epochs each, PubChem negatives raise the novelty-holdout PubChem MRR 0.660 ->
**0.697** (top-1 0.545 -> 0.590; ahead at every evaluation), panel model alone 0.132 -> 0.140, panel fused 0.286 ->
0.284 (within the 0.01 guard); the kit's own diagnostic (training-structure decoys) drops 0.515 -> 0.479. Refit:
kit + PubChem, 80 epochs, all structures -> `casmi26-s2-train` `s2_model/`. Next: C1y (C1u + S2) vs C1z (C1u + v80)
vs C1x (C1u + public 16-epoch model) on the LB (free); if S2 >= v80 there, N2-S2 (`casmi26-n2s-net035-s2`, built:
N2's code with S2 in the second-scorer slot) after N2 next week.

**LB (2026-11-19):** C1x 0.336, C1z 0.334, **C1y 0.352** against their base C1u 0.347: the kit-style scorers hurt C1
(-0.011 / -0.013) and S2 helps (+0.005; +0.018 over v80). First LB-positive idea of ours since C1j.

**2026-11-19: the public frontier moved to 0.495 / 0.496** (303 teams >= 0.495, 20 >= 0.507; we are at 0.487).
taeyangg4's 0.495 is our own 0.487 base + three cells (N-1c D-L1 network, FR 3-25 learned fragment re-ranker, P5 tail)
+ a GNPS extlib rebuild; heliosli's 0.496 is the 0.477 base + their isomer reranker, joint ranker with RT, M5 isomer
judgement and FRIGID de novo candidates (~8.5 h a run). N2 (0.492) is superseded. GPU this week: 30.73 of 30 h used.
Order after the Sat Nov 21 reset (~6-7 GPU h a scoring run):
1. **T1** `casmi26-t1-tae495` = taeyangg4's 0.495 verbatim on our account (built): the frontier + the control.
2. **T2** `casmi26-t2-tae495-s2` = T1 with S2 in place of v80 (built; notebook byte-identical to T1).
3. S2 copies (seed 2, ...) for an all-S2 neural blend (T3), trained on GPU (~27 min each). The TPU-VM host-CPU
   smoke never left the queue (10:31-13:31 UTC on Nov 19) and was deleted, so S2 copies use the GPU.
4. ~~U1 union~~ dropped (Nov 21): heliosli's public datasets (the 0.496 notebook's layers) hold untrained demo weights
   ("original competition weights excluded"; Kaggle also refuses the submission while they are attached unpinned).
Results so far: T2 0.482 (S2 hurts the 0.495 notebook, -0.013), so the S2 fork bets (seed 2, T3, U1s) are dropped too.
**T1 0.495** (Nov 21, ref 58664622): taeyangg4's notebook unchanged, our best and the control for every T1 variant.
Isomer work: ion-type and precursor-survival priors negative on the panel (the remaining errors are positional
isomers of one natural-product class); next = a learned re-ranker on kozykappa's leak-free validation table (the chain's own
features on held-out molecules, `experiments/val_reranker.py`); their v1 crashed at the last pipeline step, v2 started 15:06 UTC;
our fixed copy `casmi26-val-heldout` is ready if theirs fails again (GPU ~4.5 h).
Nov 22: their table arrived and fails the LB calibration (the chain's neural step -0.008 locally vs +0.012 on the LB:
Orbitrap held-out spectra vs the timsTOF test); the re-ranker is not significant beyond the frozen order -> T1R not built.
**T1L 0.495** (T1 + 4,051 open-library spectra outside train as a third library source): equal to T1 on the public split.
GPU: the quota stayed at 10.19 h for 24 h after T1's scoring run, so scoring reruns are read as uncharged (the Nov 21
jump was most likely another project's GPU job); ~19.8 h left until the Nov 28 reset.
**G1L 0.498 / G2L 0.501** (Nov 23): goodpjw2008's public 0.498 and 0.501 notebooks + source C, each equal to its public
base; **G2L 0.501 is our best** (#191 of 5,818; gold cut 0.511, silver 0.500). Scoring reruns are confirmed uncharged
(quota 10.41 h after both), so each fork variant costs only its ~7 min commit.
Next: S3np (natural-product-weighted fine-tune of the v80 scorer; the scorers train on 71 % synthetic enveda-180
molecules and 8 % natural products) on Kaggle CPU; if its holdout gate passes, G2N = G2L with v80 -> v80np.
Keep forking new structural public additions; no knob-tuning arms.
**Nov 23:** G3L (kozykappa's public 0.505 = goodpjw2008 v2 + NPX, + source C) **0.505, our best** (#206 of 5,845;
gold cut 0.513, silver 0.502). S3np passed its offline gate (held-out NP +0.030, panel +0.047), but **G2N (v80np in
the scorer slot) scored 0.487 vs G2L 0.501**: like S2 (-0.013), a different scorer in the fork's 'ours' slot loses
~0.014 (raw cos / fp features averaged unscaled, outside candidates scored by ours alone, downstream weights tuned on
v80). G3N (G3L + v80np) 0.491 vs G3L 0.505 confirms it (-0.014 twice): scorer-slot swaps are closed for good.
G3R (G3L + NPR: v80np's change of opinion re-orders ranks 2-25, v80 kept in the slot) 0.505 = G3L: neutral on the
public split; kept as a candidate second final. pablodiegoo's 0.506 is a > 2,500-line rewrite: on watch, not forked.
**Nov 25: G4L 0.509** (goodpjw2008's virtual natural-product tier line + source C) reproduces the public 0.509: our
best, #497 of 5,960 (bronze; silver cut 0.509 is held by earlier ties, gold 0.520). G4V (v80np as a third tier scorer)
0.505 (-0.004): v80np closed for good. Public-notebook watch runs at 05:40 / 18:40 UTC.
Nov 29: G4X (G4L + ExtLib2 as a fourth APEX source) 0.496 (-0.013): extra library spectra of known structures promote
wrong structures; dropped. External-library additions closed.
Nov 30: G5L (koushikrudra's 0.511: tier kmax 1 + v80 as a tier scorer) 0.511, our best (#853; 690 teams tied at 0.511).
Public 0.512 (ishankarnick: the 0.511 rewrite + parent-spectrum evidence in the tier) reviewed clean; G6R (a private
copy) commit run clean (queued ~2 h), submitted 19:53 UTC (59172973).
**Dec 1: G6R 0.512, our best** (#493 of 6,398; 327 teams tied at 0.512, so the silver cut ~#319 falls inside that
tie; gold cut 0.529). Finals per 6b: G6R final 1 (the public notebook unchanged: junlaii's rewrite, reproduced 3 times,
+ parent spectra), G5L final 2 (0.511: the goodpjw2008 / koushikrudra code line + source C, within 0.004).
Dec 1 05:40 watch: **public 0.514 x2** (adityaraj0612): exp355 = koushikrudra's 0.511 (our G5L base) + NPF + a final
ICEBERG 2.1 + GLACIER re-rank of same-formula isomers in the top 25 (ms-pred MIT code, the ms-pred authors'
MassSpecGym-trained weights, no NIST); exp356 = the same + NPX 0.38 + NLC (neutral-loss consistency), rank 1 locked.
Reviewed clean. Built, not pushed: G7L (exp355 + source C), G7P (G7L + the 0.512's parent-spectrum tier cell: our
combination of the two newest public gains), G7M (exp356 + source C). Not pushed yet.
Dec 1 18:40 watch: public 0.517 (josepedrosolano: the 0.512 notebook + an analog channel whose code and ranker sit in
a non-public dataset: not reproducible as is), 0.515 (dennis6886: exp356 + a documentation re-rank, +0.001; G7D =
it + source C, built), and five more 0.514 notebooks reproducing the ICE/GL line. Plan unchanged: G7L, then G7P.
G7L then G7P: G7L pushed 20:40 UTC (queued); G7P follows once G7L's commit run is done.
G7L commit clean (fast mode), submitted 20:52 UTC (59223024); G7P pushed 20:52. G7R (G6R + the final ICE / GL cell)
built and queued after G7P; its full commit run tests whether that cell really re-ranks.
G7P commit clean, submitted 21:03 UTC (59223368); G7R pushed 21:03. Score checks 04:25 (G7L) / 04:35 (G7P) UTC Dec 2.
G7R's full commit run shows the final ICE / GL cell really re-ranks (11 of 12 smoke lists, no rank-1 swaps) once the
base stage has installed its site; submitted 21:42 UTC (59224237), score check 05:15 UTC Dec 2.
**Dec 2: G7L 0.514 and G7P 0.514, our best** (#548 of 6,484; 345 teams tied at 0.514, the silver cut ~#324 falls
inside that tie; gold 0.531). Parent spectra add nothing on the exp355 line's public split (G7P = G7L). Finals per
6b: G7L final 1; final 2 = the better of G6R (0.512) / G7R (pending) on the rewrite line.
G7R 0.512 = G6R: the final ICE / GL re-rank runs but is neutral on the public split; the exp355 line's +0.003 came
from NPF. Final 2 = G6R or G7R (both 0.512, rewrite line); decide Dec 10.
Dec 2 18:40 watch: public 0.517 now reproducible (dennis6886 = V66AG with the analog files embedded, verified
identical) and 0.516 (shalukumari456 = G6R's base + NPX 0.38 + NLC + documentation re-rank + guarded ICE / GL).
G8D / G8S (plain private copies) built.
Dec 3 05:40 watch: **public 0.520** (kozykappa) = the verified 0.517 copy + the formula_consensus documentation
re-rank + guarded ICE / GL v2 (all reviewed cells). G8K (plain copy) built. Plan: G8K, then G8D as the
finals hedge (same base without the rank-1 documentation re-rank, within 0.004).
G8K then G8D: G8K pushed 06:07 UTC Dec 3; queued 2 h on Kaggle's T4 backlog (as G6R was), running from 08:08 UTC. Commit run done 08:53: every stage ran, no errors; its stage lines and its submission.csv (sha256) are identical to the public 0.520 run's. G8K submitted 08:54 UTC (59294819); G8D pushed 08:54 UTC (queued). Score check 16:25 UTC. G8D commit run 08:55-09:39: identical stage lines, proof JSON and submission.csv (sha256) to the public 0.517 run; submitted 09:40 UTC (59296363); score check 17:10 UTC.
**Dec 3: G8K 0.520, our best** (#475 of 6,669; 130 teams above 0.520 and 361 tied at it, so the silver cut #333 falls inside that tie; gold cut #23 0.534; bronze #666 0.517). Finals per 6b: G8K final 1 (kozykappa's public notebook unchanged; its commit output is byte-identical to the public run's); final 2 = G8D if it scores within 0.004 (pending).
G8D 0.517 (59296363) = dennis6886's public 0.517: the same V66AG base without the rank-1 documentation re-rank and ICE / GL v2, so those two cells are worth +0.003 on the public split (about one molecule). Finals per 6b: G8K final 1, G8D final 2 (within 0.004); decide Dec 10.
Dec 3 evening: public 0.521 x2 (kozykappa: GLACIER input policy AS355; koushikrudra: AN2 analog rank-2 insert), each one change on kozy520 and +0.001 (noise level). Private-board logic: identical notebooks score identically on the private split and ties go to the earlier submission, so a plain copy finishes at the end of its copy block (G8K is 345th of the 361 teams inside the public 0.520 block); a final passes the block only by differing from it, and only if the difference is right more often than wrong. 6b refined: one plain reproduction as the floor, the other final our best principled variant. G9A (AN2 + AS355 + metric-key clean-up) and G9T (G9A + AGREE_TOWER) built; not pushed yet.

Dec 4: ozertuu ran G9A's recipe publicly (AN2 + AS355): 0.521, so the two +0.001 steps do not add. Public 0.522 x3 (jiyuhao1213 v214, mizeroluckygall 'safe isomer fusion, leader locked', identical code; jiyuhao1213 v215 adds AS355 and weights 0.65): kozy520 with one change in the last cell, ICE / GL re-ranks ranks 2-25 only and rank 1 stays. It agrees with banany338's ICE / GL x2 test (0.504: its rank-1 swaps are mostly wrong) and koushikrudra's 0.519 (ranks 2-25 only). Built, not pushed: **G9L** = the 0.522 + metric-key clean-up (the new floor), **G9M** = koushikrudra's 0.521 (AN2 + overlay guard) with the leader lock + clean-up (the principled variant; under the lock AN2 only adds recall at rank 2). G9L / G9M replace G9A / G9T in the queue.

Dec 5: G9L 59364378 and G9M 59365470 submitted Dec 4. Frontier still 0.522; the one new public signal is jaxa623's Pair23 (catalogue evidence swaps ranks 2 / 3 after ICE / GL; NP-panel +0.004 out of fold, public +0.001). Built, not pushed: G9P = G9L + Pair23, G9Q = G9M + Pair23 (fail-closed guard added). Finals logic: G9L as the floor; the second final is the stack with the best chance of beating the 0.522 copy block (G9Q if G9M holds 0.521+, else G9P).

Dec 5 06:06 UTC: G9L scored 0.522 (#382 of 6,838; silver cut #341 at 0.522 inside a 263-team tie ordered by submission time). Final 1 = G9L (floor). Final 2 = the variant with the best chance of beating the copy block on the private split (G9M scoring; G9Q / G9P next).

Dec 5 06:56 UTC: G9M scored 0.521 (AN2 under the lock: -0.001 vs G9L). Second-final candidate is now G9P (lock + Pair23, ranks 2-3 only); G9Q dropped with AN2.

Dec 5 18:49 UTC: public 0.524 = STRAT (weak molecules keep their list from before the overlay, AN2 and ICE / GL). Finals plan: G10S (STRAT copy + clean-up) as the floor, G10P (G10S + Pair23 after STRAT) as the second final, G9L (0.522) as the fallback. Both built from tools/specs/g10s.json and g10p.json; pushed only after a final check, one GPU commit at a time.

Dec 6 18:40 UTC: public 0.526 = the STRAT notebook + six-scorer isomer fusion with rank 1 locked (jnliang e160; four CC0 scorer datasets, said to be trained on the competition's train.parquet). We are #1074 at 0.522; bronze and silver cuts are both 0.524. The floor is now G11J (e160 copy + clean-up, tools/specs/g11j.json); a Pair23 variant on it needs a new build path (the overlay sits inside a zlib-packed cell).

Dec 7 05:40 UTC: public 0.527 = the 0.526 notebook + analog neighbours 8 -> 12 (kozykappa, dennis6886). We are #1217; silver cut 0.526, bronze cut 0.524. The floor is now G11K (kozykappa 0.527 copy + clean-up, tools/specs/g11k.json).

Dec 7 18:40 UTC: public 0.531 = the 0.527 notebook + a neural rank-1 swap on at most 15 ICE-blind lists (sanpier). We are #1426; silver cut 0.527, bronze cut 0.526. Finals plan: G12S (sanpier 0.531 copy + clean-up, tools/specs/g12s.json) and G11K (0.527 copy, no swap) as the hedge.

Dec 8 19:45 UTC: 923 teams tie at public 0.531 and both medal cuts fall inside the tie; an exact copy submitted now ranks about #1117 and stays at the back of the same tie on the private board. Main final plan: G12W (the 0.531 notebook with the rank-1 swap skipped on weak lists, tools/specs/g12w.json), which equals the copy unless a weak list fires and can then only lose where a weak list's challenger is the answer. Second final open: G11K (no-swap hedge) or a second variant.
Dec 8 22:15 UTC: G12W's change almost never applies (the swap's ICE-blind pool is in practice the negative-only molecules, never weak), so the main final is now G12X (tools/specs/g12x.json: G12W + weak lists keep the snapshot's leader with ranks 2-25 as the e160 cell left them). Only the better of the two finals counts, and any private gain over the copies, however small, lifts a team above the whole tie (the board shows 3 decimals but ranks by the full score), so the two finals should be two independent bets: G12X (weak lists' ranks 2-25) and, unless a better one turns up, G11K (bets that the rank-1 swap loses on the private molecules). T4 x2 commits can sit QUEUED for 1-12+ hours (topic 765862), and a queued notebook holds one of the account's 2 GPU slots, so each remaining commit counts.

Earlier (2026-11-12):

1. Pull alexchilton `casmi26-lb-0-480-neural-ensemble` (`kaggle kernels pull -m`), re-id to own account,
   keep docker image + inputs, push private, commit run, submit; record hidden-run time.
2. Download `casmi26-natural-product-panel-benchmark`, `casmi26-fold-safe-fpnet` and the identity-disjoint
   folds; reproduce the panel numbers locally; start NP-Bench builder (`casmi/bench.py`).
3. Library-only probe submission to measure the class-1 share of the public split.
