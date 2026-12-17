# Submissions

One folder per Kaggle submission, numbered in the order I submitted them. Each folder holds the notebook and its
`kernel-metadata.json` as stored on Kaggle, downloaded after the competition. These are the exact versions that were
scored, with one exception noted below. Scores and full descriptions are in `../results/kaggle_submissions.csv`, and
`../docs/experiments.md` explains what each one tested.

Folders 01 to 07, 12 to 14 and 27 to 50 are built on other participants' public notebooks (Kaggle publishes public
notebooks under the Apache 2.0 license), with my changes added as extra cells or marked with an `ours` comment. Folders
08 to 11 and 15 to 26 are my own pipeline (C1), built by `builders/build_c1_notebook.py`. The
original authors are credited in `../ATTRIBUTIONS.md`. Their text is left exactly as it was, so it is not edited to this
repository's style. The notebooks load public Kaggle datasets and models, listed in each `kernel-metadata.json`; nothing
here runs outside Kaggle as is.

Notes:

- **01 (Fork A)** failed in Kaggle's hidden-test rerun and has no score. Kaggle only serves the latest version of a
  notebook, so the folder holds version 2, while version 1 (ozertuu's public notebook v21, unchanged) was submitted.
  Version 2 already has the fix: its cells are identical to submission 03, which ran it on a different Docker image.
- **05, 08, 09, 17 and 18** also have a version 2 on Kaggle. My notes confirm version 2 was the submitted one for 05, 08,
  17 and 18, and the version numbers make it very likely for 09.
- Submissions 48 (G12S) and 50 (G12X) were the two finals.
- "Source C" is a set of open-library reference spectra for structures that are not in the training data (my
  Kaggle dataset casmi26-xlib3), which I added to the library-matching step of several forks.

| # | Folder | Submitted (UTC) | Idea | Public | Private |
|---|---|---|---|---|---|
| 1 | [01_fork-ozertuu-v21](01_fork-ozertuu-v21/) | 2026-11-11 23:40 | Fork A: ozertuu's public notebook (v21), unchanged | error | - |
| 2 | [02_fork-alexchilton-0487](02_fork-alexchilton-0487/) | 2026-11-11 23:40 | Fork B: alexchilton's public 0.487 notebook, unchanged | 0.487 | 0.358 |
| 3 | [03_a2-ozertuu-fixed](03_a2-ozertuu-fixed/) | 2026-11-12 02:26 | Fork A with its Docker image and model loading fixed | 0.486 | 0.355 |
| 4 | [04_a3-ozertuu-net](04_a3-ozertuu-net/) | 2026-11-12 02:49 | + molecular networking overlay | 0.486 | 0.356 |
| 5 | [05_a7-ozertuu-k4](05_a7-ozertuu-k4/) | 2026-11-14 03:23 | + structure generators for molecules missing from every database | 0.412 | 0.265 |
| 6 | [06_a8n-ozertuu-net-lib](06_a8n-ozertuu-net-lib/) | 2026-11-15 01:04 | + library-consistency overlay instead | 0.485 | 0.354 |
| 7 | [07_a9-ozertuu-lib-safe](07_a9-ozertuu-lib-safe/) | 2026-11-16 00:45 | + a guarded generator that never takes rank 1 | 0.481 | 0.348 |
| 8 | [08_c1-compliant](08_c1-compliant/) | 2026-11-16 07:18 | C1: my own compliant CPU pipeline | 0.238 | 0.230 |
| 9 | [09_c1n-compliant-neural](09_c1n-compliant-neural/) | 2026-11-16 07:23 | C1 + a public spectrum model fused into the top 25 | 0.239 | 0.232 |
| 10 | [10_c1s-compliant-spec2mol](10_c1s-compliant-spec2mol/) | 2026-11-16 08:15 | C1 + spec2mol over each whole shortlist | 0.278 | 0.270 |
| 11 | [11_c1d-compliant-docfree](11_c1d-compliant-docfree/) | 2026-11-16 17:03 | C1 without the documentation weight, with a natural-product bonus | 0.320 | 0.299 |
| 12 | [12_f6-np-docfree](12_f6-np-docfree/) | 2026-11-17 00:02 | Fork (no. 4) without documentation, natural-product bonus instead | 0.451 | 0.333 |
| 13 | [13_f2-docfree](13_f2-docfree/) | 2026-11-17 00:02 | Fork with its documentation priors switched off | 0.451 | 0.333 |
| 14 | [14_f7-s2m](14_f7-s2m/) | 2026-11-17 00:03 | Fork + spec2mol as a third neural opinion | 0.478 | 0.355 |
| 15 | [15_c1lib-probe](15_c1lib-probe/) | 2026-11-17 00:03 | Probe: library hits only | 0.141 | 0.141 |
| 16 | [16_c1j-compliant](16_c1j-compliant/) | 2026-11-17 00:03 | C1j: COCONUT candidates, stricter library hits, fragment explanations | 0.347 | 0.306 |
| 17 | [17_c1p-compliant](17_c1p-compliant/) | 2026-11-18 00:03 | C1j + DreaMS analogue overlay | 0.332 | 0.307 |
| 18 | [18_c1q-compliant](18_c1q-compliant/) | 2026-11-18 00:03 | same, documentation weight restored | 0.330 | 0.317 |
| 19 | [19_c1r-compliant](19_c1r-compliant/) | 2026-11-18 00:03 | same as 17, with reverse DreaMS support added | 0.325 | 0.308 |
| 20 | [20_c1t-compliant](20_c1t-compliant/) | 2026-11-18 00:03 | DreaMS overlay with milder settings | 0.329 | 0.319 |
| 21 | [21_c1u-compliant](21_c1u-compliant/) | 2026-11-18 02:33 | C1j + larger shortlists only | 0.347 | 0.306 |
| 22 | [22_c1v-compliant](22_c1v-compliant/) | 2026-11-19 00:03 | C1j + DreaMS network between test molecules (cosine >= 0.6) | 0.332 | 0.317 |
| 23 | [23_c1w-compliant](23_c1w-compliant/) | 2026-11-19 00:03 | same at cosine >= 0.7 | 0.340 | 0.312 |
| 24 | [24_c1x-compliant](24_c1x-compliant/) | 2026-11-19 06:05 | no. 21 + the public kit spectrum scorer fused in | 0.336 | 0.311 |
| 25 | [25_c1z-compliant](25_c1z-compliant/) | 2026-11-19 06:05 | no. 21 + the v80 scorer fused in | 0.334 | 0.306 |
| 26 | [26_c1y-compliant](26_c1y-compliant/) | 2026-11-19 08:06 | no. 21 + S2, my scorer trained with PubChem isomer negatives | 0.352 | 0.310 |
| 27 | [27_t2-tae495-s2](27_t2-tae495-s2/) | 2026-11-21 00:16 | taeyangg4's 0.495 notebook with S2 in place of v80 | 0.482 | 0.366 |
| 28 | [28_t1-tae495](28_t1-tae495/) | 2026-11-21 11:41 | taeyangg4's 0.495 notebook, unchanged | 0.495 | 0.367 |
| 29 | [29_t1l-xlib3](29_t1l-xlib3/) | 2026-11-21 20:15 | no. 28 + source C | 0.495 | 0.367 |
| 30 | [30_g1l-0498-xlib3](30_g1l-0498-xlib3/) | 2026-11-22 21:36 | goodpjw2008's 0.498 notebook + source C | 0.498 | 0.368 |
| 31 | [31_g2l-0501-xlib3](31_g2l-0501-xlib3/) | 2026-11-22 22:41 | goodpjw2008's 0.501 notebook + source C | 0.501 | 0.367 |
| 32 | [32_g3l-0505-xlib3](32_g3l-0505-xlib3/) | 2026-11-23 05:32 | kozykappa's 0.505 notebook + source C | 0.505 | 0.365 |
| 33 | [33_g2n-0501-v80np](33_g2n-0501-v80np/) | 2026-11-23 06:52 | no. 31 with my natural-product scorer (v80np) in place of v80 | 0.487 | 0.366 |
| 34 | [34_g3n-0505-v80np](34_g3n-0505-v80np/) | 2026-11-23 07:01 | no. 32 with v80np in place of v80 | 0.491 | 0.366 |
| 35 | [35_g3r-0505-npr](35_g3r-0505-npr/) | 2026-11-23 19:29 | no. 32 + v80np re-ranking ranks 2 to 25 | 0.505 | 0.365 |
| 36 | [36_g4l-0509-xlib3](36_g4l-0509-xlib3/) | 2026-11-25 00:04 | the 0.509 virtual natural-product tier notebook + source C | 0.509 | 0.357 |
| 37 | [37_g4v-0509-v80np](37_g4v-0509-v80np/) | 2026-11-25 02:37 | no. 36 + v80np as a third tier scorer | 0.505 | 0.357 |
| 38 | [38_g4x-0509-extlib2](38_g4x-0509-extlib2/) | 2026-11-29 08:40 | no. 36 + ExtLib2 reference spectra | 0.496 | 0.353 |
| 39 | [39_g5l-0511-xlib3](39_g5l-0511-xlib3/) | 2026-11-30 02:28 | koushikrudra's 0.511 notebook + source C | 0.511 | 0.362 |
| 40 | [40_g6r-0512-ps](40_g6r-0512-ps/) | 2026-11-30 19:53 | ishankarnick's 0.512 notebook, unchanged | 0.512 | 0.358 |
| 41 | [41_g7l-0514-xlib3](41_g7l-0514-xlib3/) | 2026-12-01 20:52 | adityaraj0612's 0.514 notebook + source C | 0.514 | 0.366 |
| 42 | [42_g7p-0514-ps-xlib3](42_g7p-0514-ps-xlib3/) | 2026-12-01 21:03 | no. 41 + the parent-spectrum cell from no. 40 | 0.514 | 0.365 |
| 43 | [43_g7r-0512-ps-icegl](43_g7r-0512-ps-icegl/) | 2026-12-01 21:42 | no. 40 + the isomer re-rank cell from no. 41 | 0.512 | 0.362 |
| 44 | [44_g8k-0520-v66ag-fc](44_g8k-0520-v66ag-fc/) | 2026-12-03 08:54 | kozykappa's 0.520 notebook, unchanged | 0.520 | 0.363 |
| 45 | [45_g8d-0517-v66ag](45_g8d-0517-v66ag/) | 2026-12-03 09:40 | dennis6886's 0.517 reproduction of the V66AG notebook, unchanged | 0.517 | 0.365 |
| 46 | [46_g9l-0522-leader-lock](46_g9l-0522-leader-lock/) | 2026-12-04 22:26 | the public 0.522 (isomer re-rank with rank 1 locked) + metric-key clean-up | 0.522 | 0.360 |
| 47 | [47_g9m-0522-lock-an2](47_g9m-0522-lock-an2/) | 2026-12-04 23:15 | koushikrudra's 0.521 analog insert under the same rank-1 lock + metric-key clean-up | 0.521 | 0.359 |
| 48 | [48_g12s-0531-neural-r1-swap](48_g12s-0531-neural-r1-swap/) | 2026-12-08 20:16 | sanpier's 0.531 (neural rank-1 swap) + metric-key clean-up | **0.531** | **0.364** |
| 49 | [49_g11k-0527-6p-keep1-n12](49_g11k-0527-6p-keep1-n12/) | 2026-12-08 23:06 | kozykappa's 0.527 (six-scorer fusion) + metric-key clean-up | 0.527 | 0.362 |
| 50 | [50_g12x-0531-nonweak-strat-r1](50_g12x-0531-nonweak-strat-r1/) | 2026-12-09 01:14 | no. 48, where weak lists keep their earlier rank 1 | **0.529** | **0.366** |
