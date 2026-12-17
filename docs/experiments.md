# Experiments

This is the record of what I tried in the Enveda CASMI 2026 competition, in the order I tried it, and what each
idea did on my local benchmark and on the leaderboard. Every Kaggle submission is in `submissions/`, and its scores are in
`results/kaggle_submissions.csv`. The scripts behind the local numbers are in `analysis/` (panel experiments) and
`kaggle_jobs/` (jobs that ran on Kaggle).

## How I measured things

**The metric.** MRR@25 over the test molecules. Each molecule gets up to 25 ranked SMILES, and a hit at rank r scores 1/r.
Structures are compared on the first block of a tautomer-canonical InChIKey with stereo removed. `casmi/metric.py` is an
exact copy of the official scorer, and `tests/test_metric.py` checks it against the official examples.

**The panel.** Most local numbers come from a public set of 250 natural products with known structures and timsTOF spectra
(the Kaggle dataset `dmitriigluzdov/casmi26-natural-product-panel-benchmark`). `casmi/panel.py` scores candidate lists on
it with fold-safe fingerprint models that never saw these molecules. I used three situations:

- **class 1:** the answer's spectra are in a reference library, so a library search can find it;
- **class 2:** the answer is in a structure database (PubChem, COCONUT) but its own spectra are hidden, so it has to be
  ranked among its isomers;
- **class 3:** the answer is removed from every database, so only a generator that builds new structures can find it.

**The leaderboard.** The public leaderboard used 31% of the hidden test, about 124 molecules. One molecule moving from
rank 2 to rank 1 changes the public score by about 0.004, and differences under about 0.013 were within noise.
The private leaderboard used the other 69%.

## Phase 1: forks of public notebooks and overlays on top (Nov 5 to Nov 16)

I started from the two strongest public notebooks at the time and added my own steps as extra cells at the end.

| # | Submission | Idea | Panel | Public | Private |
|---|---|---|---|---|---|
| 1 | Fork A | ozertuu's notebook v21, unchanged | | error | |
| 2 | Fork B | alexchilton's 0.487 notebook, unchanged (control) | | 0.487 | 0.358 |
| 3 | a2 | Fork A fixed (its pinned image had no GPU driver and its model swap never wrote `config.json`) | | 0.486 | 0.355 |
| 4 | a3 | a2 + molecular networking overlay (`casmi/network_overlay.py`) | +0.006 to +0.011 | 0.486 | 0.356 |
| 5 | a7 | a3 + class-3 generators (neighbour edits and PubChem relatives, `casmi/edit_overlay.py`) | +0.020 to +0.060 | 0.412 | 0.265 |
| 6 | a8n | a3 + library-consistency overlay (`casmi/library_overlay.py`) | +0.030 on class 2 | 0.485 | 0.354 |
| 7 | a9 | a8n + the generator, guarded: never rank 1, one product per list | +0.039 | 0.481 | 0.348 |

What I learned here:

- **Networking** (linking test molecules whose spectra look alike) was safe but too small to see on the leaderboard.
- **The class-3 generators** looked good on the panel and lost 0.074 on the leaderboard. The insertion gate protected a
  correct rank-1 answer mainly through its documentation count, and the panel's answers are unusually well documented
  (median 13.9 references). When I capped the answer's documentation at 6 in the panel, the generator displaced
  29 correct leaders, which matched the leaderboard drop (`analysis/lowdoc_leader.py`). The guarded version (a9) still
  lost a little. The hidden class-3 molecules were clearly harder than the panel's well-known natural products.
- **The library overlay** was neutral on the public split.

Panel studies from the same days, which shaped what came next:

- 61 of the 65 wrong rank-1 answers had the same molecular formula as the truth (`analysis/formula_headroom.py`), and the
  answer was in the top 5 for 91% of misses (`analysis/failure_anatomy.py`). The problem is telling isomers apart, not
  finding the right formula.
- A precursor mass-error likelihood gave nothing (`analysis/mass_error_panel.py`): the competitors are isomers with the
  same mass.
- The fingerprint model on its own scored 0.208 on the panel, and documentation counts alone scored 0.773. That gap was the
  first warning that the panel rewards documentation much more than the hidden test does.

## Phase 2: a compliant pipeline of my own, C1 (Nov 16 to Nov 19)

In mid-November the hosts ruled that every loaded weight or intermediate file needs public generation code and permitted
data. Several public notebooks loaded private model files, so I built a pipeline where every input has public code:
my own PubChem candidate index (`kaggle_jobs/build_pubchem_index.py`), the public fold-safe FPNets, COCONUT, and
`casmi/c1_pipeline.py`. It ran on CPU only. The notebooks were built with `builders/build_c1_notebook.py`.

| # | Submission | Change | Public | Private |
|---|---|---|---|---|
| 8 | C1 | PubChem index + fold-safe FPNets + documentation weight 0.25 + library-hit bonus + networking + library overlay | 0.238 | 0.230 |
| 9 | C1n | C1 + a public spectrum model fused into the top 25 by rank | 0.239 | 0.232 |
| 10 | C1s | C1 + spec2mol fused over each whole shortlist | 0.278 | 0.270 |
| 11 | C1d | no documentation weight, natural-product bonus, natural-product-aware window | 0.320 | 0.299 |
| 15 | probe | library hits only (train.parquet, cosine >= 0.5) | 0.141 | 0.141 |
| 16 | C1j | C1d + COCONUT candidates, stronger library-hit rule, fragment explanations | **0.347** | 0.306 |
| 17 to 20 | C1p, C1q, C1r, C1t | C1j + DreaMS analogue overlay (forward, reverse, with and without documentation) | 0.325 to 0.332 | 0.307 to 0.319 |
| 21 | C1u | C1j + larger shortlists (150 / 150) only | 0.347 | 0.306 |
| 22, 23 | C1v, C1w | C1j + a DreaMS network between test molecules | 0.332, 0.340 | 0.317, 0.312 |
| 24 | C1x | C1u + the public kit spectrum scorer (16 epochs) fused at 0.5 | 0.336 | 0.311 |
| 25 | C1z | C1u + the v80 scorer fused at 0.5 | 0.334 | 0.306 |
| 26 | C1y | C1u + **S2**, my own scorer trained with PubChem isomer negatives | **0.352** | 0.310 |

What I learned here:

- The panel badly overstated C1 (0.815 on class 2 against 0.238 public). With the answer's documentation set to zero,
  the panel gave 0.236 for C1s (0.811 as is), much closer to its leaderboard score of 0.278: the hidden answers behave
  as if they are barely documented, so PubChem's well-documented decoys rise to the top. Panel runs with capped
  documentation became my main check after this.
- The library-only probe scored 0.141, so about 12 to 14% of the public split can be found straight from the training
  libraries. C1 and the forks did about the same on those; the gap to the forks was all in ranking isomers.
- **Four ideas that helped on the panel lost on public:** the class-3 generators (phase 1), the DreaMS analogue
  overlay, the DreaMS network between test molecules, and fusing a kit-style spectrum scorer over C1's shortlists
  (C1x, C1z: +0.02 on the panel, -0.011 and -0.013 on public). Only the generators also lost on private (-0.091). The
  other three were level or slightly up there: overlay +0.001, network +0.011 and +0.006, kit-style scorer +0.005
  (v80: 0.000). Each public drop was only a few of about 124 molecules, so I probably dropped these ideas too quickly.
  The DreaMS overlay only helped panel answers that have a close public analogue (+0.09 when the nearest analogue had
  cosine >= 0.70, -0.03 below 0.55), which fits the public result if the hidden answers have few close analogues.
- **S2** looked like the one model of mine that helped: same pipeline, only the scorer changed, +0.016 over the public
  kit model and +0.018 over v80 on public. On private the gaps were -0.001 and +0.004, so the leaderboard evidence is
  thin; the clearer evidence is the novelty holdout (below), where training with PubChem isomers as negatives made the
  difference (`kaggle_jobs/s2/`).

On the same day I also tested the fork without documentation:

| # | Submission | Change to a3 (0.486) | Public | Private |
|---|---|---|---|---|
| 12 | F6 | documentation removed, natural-product membership bonus instead | 0.451 | 0.333 |
| 13 | F2 | documentation priors and the PubChem natural-product bonus off | 0.451 | 0.333 |
| 14 | F7 | spec2mol added as a third neural opinion | 0.478 | 0.355 |

Documentation priors clearly helped the fork (-0.035 without them), so the "hidden answers are undocumented" reading only
held for my own pipeline's shortlists, not for the fork's.

## Phase 3: following the public frontier (Nov 21 to Dec 9)

By Nov 19 the best public notebooks were at 0.495 and my compliant pipeline at 0.352, with no sign of closing that gap in
the time left. From here on I ran private copies of the best public notebooks (each reproduced its public score on my
account) and tested one change of my own at a time.

| # | Submission | Base notebook | My change | Public | Private |
|---|---|---|---|---|---|
| 27 | T2 | taeyangg4 0.495 | S2 in place of v80 | 0.482 | 0.366 |
| 28 | T1 | taeyangg4 0.495 | none (control) | 0.495 | 0.367 |
| 29 | T1L | taeyangg4 0.495 | open-library spectra of structures outside train as a third reference source ("source C") | 0.495 | 0.367 |
| 30 | G1L | goodpjw2008 0.498 | source C | 0.498 | **0.368** |
| 31 | G2L | goodpjw2008 v2 0.501 | source C | 0.501 | 0.367 |
| 32 | G3L | kozykappa 0.505 | source C | 0.505 | 0.365 |
| 33 | G2N | G2L | v80 replaced by v80np (v80 fine-tuned with natural products drawn 4x) | 0.487 | 0.366 |
| 34 | G3N | G3L | v80 replaced by v80np | 0.491 | 0.366 |
| 35 | G3R | G3L | ranks 2 to 25 re-ordered where v80np disagrees with v80 (v80 kept) | 0.505 | 0.365 |
| 36 | G4L | goodpjw2008 0.509 (virtual natural-product tier) | source C | 0.509 | 0.357 |
| 37 | G4V | G4L | v80np as a third tier scorer | 0.505 | 0.357 |
| 38 | G4X | G4L | ExtLib2 (487k GNPS / MassBank / MSnLib spectra, NIST rows dropped) as a fourth source | 0.496 | 0.353 |
| 39 | G5L | koushikrudra 0.511 | source C | 0.511 | 0.362 |
| 40 | G6R | ishankarnick 0.512 | none | 0.512 | 0.358 |
| 41 | G7L | adityaraj0612 0.514 | source C | 0.514 | 0.366 |
| 42 | G7P | G7L | + the parent-spectrum cell from the 0.512 | 0.514 | 0.365 |
| 43 | G7R | G6R | + the 0.514's ICEBERG / GLACIER isomer re-rank | 0.512 | 0.362 |
| 44 | G8K | kozykappa 0.520 | none | 0.520 | 0.363 |
| 45 | G8D | dennis6886 0.517 | none | 0.517 | 0.365 |
| 46 | G9L | public 0.522 (ICEBERG / GLACIER re-rank with rank 1 locked) | metric-key clean-up | 0.522 | 0.360 |
| 47 | G9M | G9L | + koushikrudra's analog insert at rank 2 | 0.521 | 0.359 |
| 48 | G12S | sanpier 0.531 (neural rank-1 swap) | metric-key clean-up | **0.531** | 0.364 |
| 49 | G11K | kozykappa 0.527 (six-scorer fusion + 12 analog neighbours) | metric-key clean-up | 0.527 | 0.362 |
| 50 | G12X | G12S | the swap skips weak lists; weak lists keep their earlier rank 1 | 0.529 | 0.366 |

The metric-key clean-up (`builders/cells/metric_dedup.py`) removes duplicate entries that the official metric would count
as the same structure, so later candidates move up. By construction it can only keep or raise the score. In the commit
runs (G9L, G12S) it changed none of the 400 visible lists, but most of those lists are placeholders, so I have no
evidence that it gained anything on the hidden test.

What I learned here:

- **Swapping the fork's scorer never worked.** S2, then v80np twice, each lost 0.013 to 0.014 on public although each
  passed its offline check. Private moved by 0.001 at most. The fork averages the two neural scorers' raw outputs and its later steps were tuned around
  v80's scale, so any scorer with a different calibration shifts them. Re-ranking with v80np while keeping v80 in place
  (G3R) was neutral.
- **More reference spectra can hurt.** Source C changed nothing on public. ExtLib2 cost 0.013: its extra spectra of
  training structures produced confident but wrong rank-1 promotions.
- **Most late public gains came from small re-rankers** (adduct prior, natural-product likeness, a virtual
  natural-product tier, isomer re-ranks from forward-predicted spectra, a neural rank-1 swap). Each moved one to three
  public molecules.

## Offline work on my own scorer

- **S2** (`kaggle_jobs/s2/`): the public spectrum-candidate kit retrained with PubChem isomers of each answer as hard
  negatives. Novelty holdout MRR 0.697 against 0.660 for the kit recipe. It helped C1 a little (+0.005 public, +0.004 private) and lost 0.013 on public in the fork (private -0.001).
- **v80np** (`analysis/s3np_train.py`, `analysis/s3np_gate.py`): about 8% of training molecules are natural products, while
  the test is all natural products, so I fine-tuned with natural products drawn four times as often. It passed its gate
  (natural products +0.030, panel +0.047) and still lost 0.014 on public twice (private -0.001 and +0.001; see above).
- **A learned isomer re-ranker** (`analysis/val_reranker.py`, LightGBM on a public leak-free validation table): +0.012
  over the frozen order, but the 95% interval included zero, so I did not ship it.
- **Other isomer signals** that did not pass: fragment explanations (+0.009 on class 2, inside noise), natural-product
  likeness in the real pipeline (-0.007), a fingerprint head on DreaMS embeddings (hurt at every weight), a precursor
  survival prior and an ion-type prior (flat at small weights, worse at larger ones: the remaining errors are positional
  isomers with the same groups).
- **What the remaining errors look like** (57 answers below rank 1): the rank-1 decoy shares the formula 91% of the time
  and the answer sits at rank 2 in 36 cases. Typical pairs are positional isomers in one natural-product class, such as
  scopoletin and isoscopoletin, vitexin and isovitexin, or diosmetin and chrysoeriol.

## Final results

Kaggle used my two best public submissions as finals: G12S (public 0.531) and G12X (public 0.529).

| | Public | Private |
|---|---|---|
| G12S | 0.531 | 0.364 |
| G12X | **0.529** | **0.366** (counted) |
| best private of all 50 (G1L) | 0.498 | 0.368 |

On Dec 16 the private leaderboard had me at rank 2,381 of 7,275 teams. The cutoffs were 0.374 for bronze
(rank 727), 0.381 for silver and 0.433 for gold. Public scores were tightly bunched at the end: 1,229 teams
shared a public score of 0.532, and 448 more had 0.531, my best. A snapshot without team names is in
`results/leaderboard_2026-12-16.csv`.

### Why public and private disagreed

Across all 49 scored submissions public and private move together (Pearson 0.92), because the big differences between my
pipelines are real. Among the 24 fork-based submissions from T1 onward, the correlation is negative (Pearson -0.22,
Spearman -0.40):

- From T1 to G12S the public score rose from 0.495 to 0.531, while the private score went from 0.367 to 0.364.
- The virtual natural-product tier line (G4L, G4V, G4X, G5L, G6R) scored 0.496 to 0.512 on public but only 0.353 to
  0.362 on private, below the Nov 21 to 23 copies (0.365 to 0.368).
- Most late public gains were one to three molecules out of about 124, which is within the public split's noise.
  Many teams, me included, picked changes by the public score, so the public frontier probably fitted the public split
  in part.
- My weak-list rule in G12X looked negative on public and was positive on private (-0.002 and +0.002 against G12S).
  The neural rank-1 swap from sanpier's notebook helped on both (G12S against G11K: +0.004 public, +0.002 private).

### What I would do differently

- Build a validation set that looks like the hidden test (sparsely documented natural products without close public
  analogues) before trusting any panel number. The panel's documentation-heavy answers misled me several times.
- Pick finals for robustness rather than the best public score. The submission with the best private score was from
  Nov 22, before most of the public-only gains.
- Spend less time copying the frontier and more on one independent signal that helps on isomers.
