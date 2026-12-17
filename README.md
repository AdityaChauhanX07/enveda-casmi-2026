# Enveda CASMI 2026: Molecule ID from Mass Spectra

My solo entry for the Kaggle competition
[Enveda CASMI 2026: Molecule ID From Mass Spectra](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra).

**Final result:** private MRR@25 **0.366**, rank **2,381 of 7,275** teams (top 33%). Public 0.531.

## What this project is

The task: given the MS/MS spectra of a molecule from a biological extract (Bruker timsTOF), name its 2D structure. Each
test molecule gets up to 25 ranked SMILES, and the score is MRR@25, where a correct answer at rank r is worth 1/r.
Structures are matched on the first block of a tautomer-canonical InChIKey with stereo removed. Most test molecules are
natural products, and most wrong answers are isomers of the right one.

The repository holds:

- **My own pipeline (C1):** candidates from my own PubChem index and COCONUT, scored with public fold-safe fingerprint
  models, library matching, fragment explanations and spectral networking. It runs on Kaggle's CPU and every input has
  public training code. Best public score 0.352.
- **Overlays and variants for public notebooks:** extra cells I added to forks of the strongest public notebooks
  (networking, library-consistency checks, structure generators, open-library reference spectra, a metric-key
  clean-up), plus a builder that applies a small spec to a pulled notebook. My finals came from this line.
- **Panel experiments:** 61 scripts that test ideas on a public set of 250 natural products with known structures.
- **All 50 submissions**, exactly as scored, with their public and private scores.

The full story, including what failed and why, is in [docs/experiments.md](docs/experiments.md).

## Repository layout

```
casmi/                pipeline package
  metric.py           exact copy of the official metric (tautomer-canonical InChIKey14, MRR@25)
  adducts.py, data.py, spectra.py, submission.py    adducts, loaders, spectral entropy, submission writer
  network.py, network_overlay.py                    molecular networking between test molecules
  library_overlay.py, edit_overlay.py, dreams_overlay.py   overlay cells added to forked notebooks
  c1_pipeline.py, fragments.py, fpscore.py, panel.py       the C1 pipeline and the panel harness
builders/             scripts that build each submitted notebook
  build_variant.py    apply a spec (line substitutions, appended cells) to a pulled public notebook
  cells/              the metric-key clean-up cell
  specs/              specs of the submitted variants (G9L, G9M, G11K, G12S, G12X)
  build_c1_notebook.py, add_overlay.py, build_*.py  C1 notebooks, fork overlays and earlier variants
kaggle_jobs/          jobs that ran on Kaggle: PubChem index, S2 scorer training (s2/), DreaMS and spec2mol checks
analysis/             panel experiments behind the numbers in docs/experiments.md
submissions/          the 50 submitted notebooks with kernel-metadata.json (index in submissions/README.md)
results/              kaggle_submissions.csv (every score) and a leaderboard snapshot without team names
docs/experiments.md   what I tried and what happened
tests/                metric tests on the official examples, spectra and network tests
```

## Setup

Python 3.13 and the packages in `requirements.txt` (RDKit is pinned to 2026.3.3, the version the official metric
uses). Some panel experiments also need PyTorch.

```bash
pip install -r requirements.txt
python -m pytest -q
```

Data lives next to the repository, never inside it:

```
../casmi_data/raw/    competition files: train.parquet, test.parquet, sample_submission.csv
../casmi_data/ext/    public Kaggle datasets used by the panel code (panel/, v4g/, foldsafe/, pubchem_prior/)
```

```bash
kaggle competitions download enveda-CASMI26-molecule-id-mass-spectra -p ../casmi_data/raw
```

The paths can be changed with the `CASMI_DATA`, `CASMI_PANEL`, `CASMI_V4G` and `CASMI_PCTIER` environment variables.

## Workflow

**Test.** `python -m pytest -q` checks the metric copy against the official examples and the spectra and network code.

**Run a panel experiment.** Each script in `analysis/` prints its numbers, for example:

```bash
python analysis/failure_anatomy.py
```

**Build a variant of a public notebook.** Pull the notebook, then apply a spec:

```bash
kaggle kernels pull sanpier/casmi26-lb-0-531-neural-rank-1-swap -p base -m
python builders/build_variant.py base out builders/specs/g12x.json
```

The builder keeps every other cell, dataset and image setting as published and makes the kernel private. The builders
write kernels under my Kaggle username (`adityachauhanx`); change it in the builder or in `kernel-metadata.json` to
push under your own account.

**Build a C1 notebook.** `python builders/build_c1_notebook.py OUT_DIR [options]` packs the `casmi/` modules into one
CPU notebook. It needs the external datasets above and the outputs of the jobs in `kaggle_jobs/`.

**Push and submit.** The competition only accepts notebook submissions:

```bash
kaggle kernels push -p out
kaggle kernels status adityachauhanx/<slug>
kaggle competitions submit enveda-CASMI26-molecule-id-mass-spectra -k adityachauhanx/<slug> -v <version> -f submission.csv -m "<note>"
```

## Submissions

All 50 submissions in order. "Source C" is a set of open-library reference spectra for structures that are not in the
training data, which I added to the library-matching step of several forks. The two finals are in bold.

| # | Date | Idea | Public | Private |
|---|---|---|---|---|
| 1 | Nov 11 | Fork A: ozertuu's public notebook (v21), unchanged | error | - |
| 2 | Nov 11 | Fork B: alexchilton's public 0.487 notebook, unchanged | 0.487 | 0.358 |
| 3 | Nov 12 | Fork A with its Docker image and model loading fixed | 0.486 | 0.355 |
| 4 | Nov 12 | + molecular networking overlay | 0.486 | 0.356 |
| 5 | Nov 14 | + structure generators for molecules missing from every database | 0.412 | 0.265 |
| 6 | Nov 15 | + library-consistency overlay instead | 0.485 | 0.354 |
| 7 | Nov 16 | + a guarded generator that never takes rank 1 | 0.481 | 0.348 |
| 8 | Nov 16 | C1: my own compliant CPU pipeline | 0.238 | 0.230 |
| 9 | Nov 16 | C1 + a public spectrum model fused into the top 25 | 0.239 | 0.232 |
| 10 | Nov 16 | C1 + spec2mol over each whole shortlist | 0.278 | 0.270 |
| 11 | Nov 16 | C1 without the documentation weight, with a natural-product bonus | 0.320 | 0.299 |
| 12 | Nov 17 | Fork (no. 4) without documentation, natural-product bonus instead | 0.451 | 0.333 |
| 13 | Nov 17 | Fork with its documentation priors switched off | 0.451 | 0.333 |
| 14 | Nov 17 | Fork + spec2mol as a third neural opinion | 0.478 | 0.355 |
| 15 | Nov 17 | Probe: library hits only | 0.141 | 0.141 |
| 16 | Nov 17 | C1j: COCONUT candidates, stricter library hits, fragment explanations | 0.347 | 0.306 |
| 17 | Nov 18 | C1j + DreaMS analogue overlay | 0.332 | 0.307 |
| 18 | Nov 18 | same, documentation weight restored | 0.330 | 0.317 |
| 19 | Nov 18 | same as 17, with reverse DreaMS support added | 0.325 | 0.308 |
| 20 | Nov 18 | DreaMS overlay with milder settings | 0.329 | 0.319 |
| 21 | Nov 18 | C1j + larger shortlists only | 0.347 | 0.306 |
| 22 | Nov 19 | C1j + DreaMS network between test molecules (cosine >= 0.6) | 0.332 | 0.317 |
| 23 | Nov 19 | same at cosine >= 0.7 | 0.340 | 0.312 |
| 24 | Nov 19 | no. 21 + the public kit spectrum scorer fused in | 0.336 | 0.311 |
| 25 | Nov 19 | no. 21 + the v80 scorer fused in | 0.334 | 0.306 |
| 26 | Nov 19 | no. 21 + S2, my scorer trained with PubChem isomer negatives | 0.352 | 0.310 |
| 27 | Nov 21 | taeyangg4's 0.495 notebook with S2 in place of v80 | 0.482 | 0.366 |
| 28 | Nov 21 | taeyangg4's 0.495 notebook, unchanged | 0.495 | 0.367 |
| 29 | Nov 21 | no. 28 + source C | 0.495 | 0.367 |
| 30 | Nov 22 | goodpjw2008's 0.498 notebook + source C | 0.498 | 0.368 |
| 31 | Nov 22 | goodpjw2008's 0.501 notebook + source C | 0.501 | 0.367 |
| 32 | Nov 23 | kozykappa's 0.505 notebook + source C | 0.505 | 0.365 |
| 33 | Nov 23 | no. 31 with my natural-product scorer (v80np) in place of v80 | 0.487 | 0.366 |
| 34 | Nov 23 | no. 32 with v80np in place of v80 | 0.491 | 0.366 |
| 35 | Nov 23 | no. 32 + v80np re-ranking ranks 2 to 25 | 0.505 | 0.365 |
| 36 | Nov 25 | the 0.509 virtual natural-product tier notebook + source C | 0.509 | 0.357 |
| 37 | Nov 25 | no. 36 + v80np as a third tier scorer | 0.505 | 0.357 |
| 38 | Nov 29 | no. 36 + ExtLib2 reference spectra | 0.496 | 0.353 |
| 39 | Nov 30 | koushikrudra's 0.511 notebook + source C | 0.511 | 0.362 |
| 40 | Nov 30 | ishankarnick's 0.512 notebook, unchanged | 0.512 | 0.358 |
| 41 | Dec 1 | adityaraj0612's 0.514 notebook + source C | 0.514 | 0.366 |
| 42 | Dec 1 | no. 41 + the parent-spectrum cell from no. 40 | 0.514 | 0.365 |
| 43 | Dec 1 | no. 40 + the isomer re-rank cell from no. 41 | 0.512 | 0.362 |
| 44 | Dec 3 | kozykappa's 0.520 notebook, unchanged | 0.520 | 0.363 |
| 45 | Dec 3 | dennis6886's 0.517 reproduction of the V66AG notebook, unchanged | 0.517 | 0.365 |
| 46 | Dec 4 | the public 0.522 (isomer re-rank with rank 1 locked) + metric-key clean-up | 0.522 | 0.360 |
| 47 | Dec 4 | koushikrudra's 0.521 analog insert under the same rank-1 lock + metric-key clean-up | 0.521 | 0.359 |
| **48** | **Dec 8** | **sanpier's 0.531 (neural rank-1 swap) + metric-key clean-up** | **0.531** | **0.364** |
| 49 | Dec 8 | kozykappa's 0.527 (six-scorer fusion) + metric-key clean-up | 0.527 | 0.362 |
| **50** | **Dec 9** | **no. 48, where weak lists keep their earlier rank 1** | **0.529** | **0.366** |

Kernel names, versions and Kaggle's full descriptions are in [results/kaggle_submissions.csv](results/kaggle_submissions.csv).

## What I learned

- **My local benchmark was easier than the test.** The panel's answers are well documented and have close public
  analogues; the hidden answers mostly do not. Four ideas that helped on the panel lost on the leaderboard
  (structure generators, a DreaMS analogue overlay, a DreaMS network, fusing a kit-style scorer). Once I re-ran the panel
  with the answer's documentation capped, it predicted the leaderboard much better. I should have built that harder
  validation set first.
- **The hard part is isomers.** 61 of 65 wrong rank-1 answers on the panel had the right formula. Typical misses are
  positional isomers of one natural-product class, such as vitexin and isovitexin.
- **The public leaderboard was too small to steer by.** It held about 124 molecules, so one molecule moving up one rank
  is about 0.004. Among my 24 fork-based submissions, public and private scores were negatively correlated: public rose
  from 0.495 to 0.531 while private went from 0.367 to 0.364. My best private score (0.368) came from Nov 22.
- **Hard negatives helped; swapping models did not.** Training my scorer with PubChem isomers as negatives (S2) was the
  one model change that improved my own pipeline on the leaderboard. Dropping it, or my natural-product fine-tune, into
  a tuned public pipeline lost 0.013 to 0.014 every time, because the pipeline's later steps were tuned to the original
  model's score scale.
- **Copying the frontier gives a baseline, not an edge.** It kept me near the public top third, but by the end 1,229 teams
  shared a public score of 0.532 and 448 more had my 0.531, so private ranks inside that group came down to small
  differences.

## Credits

This entry stands on a lot of public work. Kaggle publishes public notebooks under the Apache 2.0 license. The
notebooks below are the ones I copied, or took cells from, in the submissions. Each one credits earlier authors in turn
(see their first cells).

| Author | Notebook | Used in |
|---|---|---|
| ozertuu | [0-500-casmi26-dual-neural-physical-isomer](https://www.kaggle.com/code/ozertuu/0-500-casmi26-dual-neural-physical-isomer) (version 21) | 1, 3 to 7, 12 to 14 |
| alexchilton | "CASMI26 LB 0.487, Peaks to Structures + Scorer" (running guhongbin's [casmi26-v589-alex0484-extlib](https://www.kaggle.com/code/guhongbin/casmi26-v589-alex0484-extlib)) | 2 |
| taeyangg4 | [casmi26-lb-0-495-network-fr-p5-tail](https://www.kaggle.com/code/taeyangg4/casmi26-lb-0-495-network-fr-p5-tail) | 27 to 29 |
| goodpjw2008 | [enveda-casmi-stack-aprior-uniq-lb-0-498](https://www.kaggle.com/code/goodpjw2008/enveda-casmi-stack-aprior-uniq-lb-0-498) (versions 1 and 2) | 30, 31, 33 |
| kozykappa | [casmi26-lb-0-505](https://www.kaggle.com/code/kozykappa/casmi26-lb-0-505) | 32, 34, 35 |
| ishankarnick, goodpjw2008 | [casmi26-lb-0-509-47-7m-virtual-natural-products](https://www.kaggle.com/code/ishankarnick/casmi26-lb-0-509-47-7m-virtual-natural-products) (the virtual tier) and goodpjw2008's copy [enveda-casmi-virtual-np-e180x-1-1-lb-0-509](https://www.kaggle.com/code/goodpjw2008/enveda-casmi-virtual-np-e180x-1-1-lb-0-509) | 36 to 38 |
| koushikrudra | [lb-0-511-casmi-v80](https://www.kaggle.com/code/koushikrudra/lb-0-511-casmi-v80) | 39 |
| ishankarnick, junlaii | [casmi26-lb-0-512-parent-spectrum-evidence](https://www.kaggle.com/code/ishankarnick/casmi26-lb-0-512-parent-spectrum-evidence), on junlaii's starter-notebook rewrite | 40, 42, 43 |
| adityaraj0612 | [casmi26-exp355-0511-icegl-only](https://www.kaggle.com/code/adityaraj0612/casmi26-exp355-0511-icegl-only) | 41 to 43 |
| kozykappa | [casmi26-lb-0-520-v66ag-overlay-ice-gl](https://www.kaggle.com/code/kozykappa/casmi26-lb-0-520-v66ag-overlay-ice-gl) | 44 |
| dennis6886, josepedrosolano | [casmi26-parent-spectrum-reranking](https://www.kaggle.com/code/dennis6886/casmi26-parent-spectrum-reranking), a reproduction of [casmi26-v66ag](https://www.kaggle.com/code/josepedrosolano/casmi26-v66ag) | 45 |
| mizeroluckygall, jiyuhao1213 | [casmi26-safe-isomer-fusion-leader-locked](https://www.kaggle.com/code/mizeroluckygall/casmi26-safe-isomer-fusion-leader-locked) (same code as [casmi26-v214](https://www.kaggle.com/code/jiyuhao1213/casmi26-v214)) | 46, 47 |
| koushikrudra | [lb-0-521-casmi-overlay-gli](https://www.kaggle.com/code/koushikrudra/lb-0-521-casmi-overlay-gli) | 47 |
| kozykappa, jnliang | [casmi26-lb-0-527-6-scorer-fusion-analog-n12](https://www.kaggle.com/code/kozykappa/casmi26-lb-0-527-6-scorer-fusion-analog-n12), on jnliang's [casmi-e160-0524-strat-keep1-6p-h1n1](https://www.kaggle.com/code/jnliang/casmi-e160-0524-strat-keep1-6p-h1n1) | 49 |
| sanpier, dennis6886 | [casmi26-lb-0-531-neural-rank-1-swap](https://www.kaggle.com/code/sanpier/casmi26-lb-0-531-neural-rank-1-swap), on dennis6886's [casmi26-candidate-rank-stability](https://www.kaggle.com/code/dennis6886/casmi26-candidate-rank-stability) | 48, 50 |

**Models and data my own code used** (license as listed on Kaggle; "other" means see the dataset page):

| Source | What I used it for | License |
|---|---|---|
| dmitriigluzdov: [fold-safe FPNet](https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-fold-safe-fpnet), [natural-product panel benchmark](https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-panel-benchmark), [natural-product knowledge table](https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-knowledge-table), [PubChem popularity prior](https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-pubchem-popularity-prior) | C1's fingerprint models, the panel, natural-product flags | other |
| dmitriigluzdov: [v4g reproduction assets](https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets) | spec2mol (submissions 10, 11, 14) | CC BY-NC-SA 4.0 |
| sanpier: [casmi-spectrum-model-v1](https://www.kaggle.com/datasets/sanpier/casmi-spectrum-model-v1) | the model in submission 9 and the training kit S2 builds on | Apache 2.0 |
| popwenman: [casmi26-scorer-train-v80](https://www.kaggle.com/code/popwenman/casmi26-scorer-train-v80) | the v80 scorer, starting point of v80np | Apache 2.0 |
| hengck23: [hengck23-dreams-enveda-casmi26](https://www.kaggle.com/datasets/hengck23/hengck23-dreams-enveda-casmi26) | the DreaMS model and MassSpecGym embeddings | MIT |
| pri2si17: [coconut-natural-products-2026-09](https://www.kaggle.com/datasets/pri2si17/coconut-natural-products-2026-09) | COCONUT candidates | CC0 |
| aryanawasthiteykik: casmi26-gnps-community-cc0; sergiomalv: casmi-open-msms-spectra | the open-library spectra in my dataset casmi26-xlib3 ("source C") | GNPS CC0, MassBank CC BY 4.0 / CC BY-SA 4.0, MultiMS2 CC0 |
| PubChem (NCBI) | my own PubChem candidate index, built from its FTP files | NCBI data policy |

The forked notebooks also load datasets by bgunshui, ishankarnick, jnliang, ahmedberatozer (ICEBERG and GLACIER, from
ms-pred), samartalwar, sanpier, taeyangg4, takumuhata and nakhun. Each submission's `kernel-metadata.json` lists them,
and their licenses are on their Kaggle pages. No data from any dataset is stored in this repository.

**Methods I built on:** spectral entropy similarity (Li et al., Nature Methods, 2021); modified cosine and molecular
networking (GNPS); the natural-product likeness score (Ertl et al., 2008, from RDKit Contrib); MetFrag-style fragment
explanation; DreaMS and MassSpecGym (Bushuiev et al.); ICEBERG and GLACIER (ms-pred). The competition data belongs to
Enveda and is used under the competition rules.

## License

My code is released under the Apache License 2.0 (see [LICENSE](LICENSE)). The notebooks in `submissions/` that are
copies of other participants' work keep their authors' Apache 2.0 license and credits. Datasets and models keep their own
licenses and are not included here.
