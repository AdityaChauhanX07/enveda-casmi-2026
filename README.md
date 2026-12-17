# Enveda CASMI 2026: Molecule ID from Mass Spectra

My solo entry for the Kaggle competition
[Enveda CASMI 2026: Molecule ID From Mass Spectra](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra).

**Final result:** rank **2,381 of 7,275** teams (top 33%) on the private leaderboard.

- Final submission: 0.529 public, **0.366 private** (the score that counted).
- Best public score: **0.531**, from my other final (0.364 private).
- Best private score across all 50 submissions: 0.368, from Nov 22 (not one of my finals).

**Writeup:** [Rank 2,381: my own pipeline, then the public frontier](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/writeups/rank-2381-my-own-pipeline-then-the-public-front) on Kaggle
(DOI [10.34740/kaggle/w/133513](https://doi.org/10.34740/kaggle/w/133513)). See [Citation](#citation) below.

## Overview

The task: given the MS/MS spectra of a molecule from a biological extract (Bruker timsTOF), name its 2D structure. Each
test molecule gets up to 25 ranked SMILES, and the score is MRR@25, where a correct answer at rank r is worth 1/r.
Structures are matched on the first block of a tautomer-canonical InChIKey with stereo removed. Most test molecules are
natural products, and most wrong answers are isomers of the right one.

I worked on two lines. First I built my own pipeline (C1), where every input has public code. When the best public
notebooks stayed well ahead of it, I switched to running copies of them and testing one change of my own at a time.
My finals came from that second line. This README keeps the two apart.

## Original contributions

- **C1, my own identification pipeline** (`casmi/c1_pipeline.py`). It runs on CPU and every input has public
  generation code, a rule the hosts added mid-competition. It took public MRR@25 from 0.238 to 0.352 (+48%) and private
  from 0.230 to 0.310 (+35%).
- **A PubChem candidate index** built from PubChem's primary files (`kaggle_jobs/build_pubchem_index.py`), to replace
  a shared index that had no public build code.
- **S2, a spectrum scorer trained with hard negatives** (`kaggle_jobs/s2/`). I retrained the public spectrum-candidate
  kit with PubChem isomers of each answer as negatives. It reached MRR 0.697 on a held-out set of new structures,
  against 0.660 for the original recipe, and gained 0.016 on public over the public model in the same pipeline.
- **A local benchmark and 61 experiments** (`casmi/panel.py`, `analysis/`) on 250 natural products with known
  structures. They include the test that showed why the benchmark overstated my results: with the answer's
  documentation capped, panel scores fell close to the leaderboard's level.
- **Overlays for public notebooks** (`casmi/*_overlay.py`): molecular networking between test molecules, library
  consistency checks, guarded structure generators and a DreaMS analogue overlay. Most were neutral or negative on
  the leaderboard; [docs/experiments.md](docs/experiments.md) says which and why.
- **A spec-driven notebook builder** (`builders/build_variant.py`). Each variant is a public notebook plus a short JSON
  list of changes, so a submission differs from its base only by what the spec says. It includes a clean-up cell that
  removes entries the metric would count as duplicates.
- **"Source C"**, my Kaggle dataset of open-library reference spectra for structures outside the training data, which I
  added to the library matching of several forks.

## Approach

C1 ranks candidate structures for each test molecule like this:

```mermaid
flowchart TD
    S["MS/MS spectra<br/>of one test molecule"] --> C["Candidates<br/>near its neutral mass<br/>PubChem and COCONUT"]
    S --> L["Library search<br/>in training spectra<br/>same adduct"]
    C --> R["Score each candidate<br/>fingerprint models<br/>S2 and spec2mol<br/>natural-product bonus<br/>fragment matches"]
    L --> R
    R --> O["Overlays<br/>molecular networking<br/>library consistency"]
    O --> T["Top 25<br/>one per metric key"]
```

From Nov 21 I ran private copies of the strongest public notebooks and tested one change of my own at a time: source C,
my own scorers in place of theirs, the clean-up cell, or a rule for the lists a notebook flags as weak. [docs/experiments.md](docs/experiments.md) has every step with its numbers.

## Results

![Public and private MRR@25 of my own pipeline at each milestone](docs/images/c1_progress.png)

**My own pipeline (C1).** Each step builds on the one before.

| No. | Step | Public | Private |
|---|---|---|---|
| 8 | C1: PubChem index, fold-safe fingerprint models, library hits, documentation weight | 0.238 | 0.230 |
| 10 | + spec2mol over each shortlist | 0.278 | 0.270 |
| 11 | documentation weight removed, natural-product bonus added | 0.320 | 0.299 |
| 16 | + COCONUT candidates, stronger library hits, fragment explanations | 0.347 | 0.306 |
| 26 | + larger shortlists and my S2 scorer | 0.352 | 0.310 |

**Copies of public notebooks.**

| No. | Submission | Public | Private |
|---|---|---|---|
| 28 | taeyangg4's 0.495 notebook, unchanged (control) | 0.495 | 0.367 |
| 30 | goodpjw2008's 0.498 notebook + source C (my best private) | 0.498 | 0.368 |
| 48 | sanpier's 0.531 notebook + clean-up cell (final) | 0.531 | 0.364 |
| 50 | no. 48, but lists the notebook flags as weak keep their earlier rank 1 (final, counted) | 0.529 | 0.366 |

The final notebooks are [submissions/48](submissions/48_g12s-0531-neural-r1-swap/) and
[submissions/50](submissions/50_g12x-0531-nonweak-strat-r1/), and my last C1 notebook is
[submissions/26](submissions/26_c1y-compliant/). All 50 submissions, with ideas and scores, are listed in
[submissions/README.md](submissions/README.md).

## Key findings

- **My local benchmark was easier than the test.** The panel's answers are well documented and have close public
  analogues, and the results suggest the hidden answers mostly do not. Four ideas that helped on the panel lost on the
  public leaderboard (structure generators, a DreaMS analogue overlay, a DreaMS network, fusing a kit-style scorer).
  Only the generators also lost on private; the other three were level or slightly up there. Once I
  re-ran the panel with the answer's documentation capped, it tracked the leaderboard much better. I should have built
  that harder validation set first.
- **The hard part is isomers.** 61 of 65 wrong rank-1 answers on the panel had the right formula. Typical misses are
  positional isomers in one natural-product class, such as vitexin and isovitexin.
- **The public leaderboard was too small to steer by.** It held about 124 molecules, so one molecule moving from rank 2
  to rank 1 changed the public score by about 0.004. Across my 24 late-stage fork-based submissions (no. 27 to 50),
  public and private scores were negatively correlated (Pearson -0.22): public rose from 0.495 to 0.531 while private
  went from 0.367 to 0.364.
- **Hard negatives helped; swapping models did not.** Training my scorer with PubChem isomers as negatives (S2) was the
  one model change that improved my own pipeline on both splits, if only slightly (+0.005 public, +0.004 private).
  Dropping it, or my natural-product fine-tune, into a tuned public pipeline lost 0.013 to 0.014 on public every time,
  while private stayed within 0.001. The likely reason for the public drop is that the pipeline's later steps were
  tuned to the original model's score scale, but I did not test that directly.
- **Copying the frontier gives a baseline, not an edge.** It kept me in the public top third, but by the end more than
  a thousand teams had the same public score, and private ranks inside that group came down to small differences.

## Repository structure

```
casmi/          core pipeline: metric copy, spectra, candidate scoring, networking, overlays
builders/       scripts that build each submitted notebook, and the variant specs
kaggle_jobs/    jobs that ran on Kaggle: PubChem index, S2 training, DreaMS and spec2mol checks
analysis/       benchmark and ablation experiments, and the chart above
submissions/    the 50 submitted notebooks, numbered in order
results/        every submission's scores and a leaderboard snapshot
docs/           experiment log and reproduction guide
tests/          metric, spectra and network tests
```

## Getting started

Python 3.13:

```bash
pip install -r requirements.txt
python -m pytest -q
```

The tests check the metric copy against the official examples, plus the spectra and network code. RDKit is pinned to
the version the official metric uses.

The data lives next to the repository, not inside it. With the [Kaggle CLI](https://github.com/Kaggle/kaggle-api) set
up and the competition rules accepted:

```bash
kaggle competitions download enveda-CASMI26-molecule-id-mass-spectra -p ../casmi_data/raw
unzip ../casmi_data/raw/enveda-CASMI26-molecule-id-mass-spectra.zip -d ../casmi_data/raw
```

The panel experiments also need four public datasets in `../casmi_data/ext/`, listed in
[docs/reproducing.md](docs/reproducing.md). Then each script in `analysis/` prints its numbers, for example:

```bash
python analysis/failure_anatomy.py
```

To build a variant of a public notebook from a spec:

```bash
kaggle kernels pull sanpier/casmi26-lb-0-531-neural-rank-1-swap -p base -m
python builders/build_variant.py base out builders/specs/g12x.json
```

`kaggle kernels pull` always fetches the latest version, which may have changed since I used it; the exact notebooks I
submitted are in `submissions/`. The reproduction guide also covers the C1 notebooks, the Kaggle jobs and submitting.

## Further documentation

- [The Kaggle writeup](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra/writeups/rank-2381-my-own-pipeline-then-the-public-front): the short version of this project, with charts.
- [docs/experiments.md](docs/experiments.md): everything I tried, in order, with panel and leaderboard numbers, and why
  public and private disagreed.
- [submissions/README.md](submissions/README.md): all 50 submissions with dates, ideas and scores. One folder holds a
  later version of its notebook than the one scored, and one version is inferred; the notes there explain both.
- [results/kaggle_submissions.csv](results/kaggle_submissions.csv): kernel names, versions and Kaggle's full
  descriptions.
- [docs/reproducing.md](docs/reproducing.md): data, external datasets, building notebooks and submitting.
- [ATTRIBUTIONS.md](ATTRIBUTIONS.md): every public notebook, model, dataset and paper this work used, with links and
  licenses.

## Acknowledgements

My finals and most fork-based submissions are copies of public notebooks by sanpier, kozykappa, goodpjw2008,
taeyangg4, ishankarnick, koushikrudra, adityaraj0612, dennis6886, mizeroluckygall, ozertuu and alexchilton, who in
turn built on others. My own pipeline uses public models and data by dmitriigluzdov (fold-safe fingerprint models and
the natural-product panel), sanpier (spectrum model and training kit), popwenman (v80 scorer), hengck23 (DreaMS) and
pri2si17 (COCONUT), plus PubChem. [ATTRIBUTIONS.md](ATTRIBUTIONS.md) has the full list. The competition data belongs to
Enveda and is used under the competition rules.

**References**

- Li et al. (2021), spectral entropy similarity. *Nature Methods*. [doi:10.1038/s41592-021-01331-z](https://doi.org/10.1038/s41592-021-01331-z)
- Wang et al. (2016), GNPS molecular networking. *Nature Biotechnology*. [doi:10.1038/nbt.3597](https://doi.org/10.1038/nbt.3597)
- Ertl et al. (2008), natural-product likeness. *J. Chem. Inf. Model.* [doi:10.1021/ci700286x](https://doi.org/10.1021/ci700286x)
- Ruttkies et al. (2016), MetFrag relaunched. *J. Cheminform.* [doi:10.1186/s13321-016-0115-9](https://doi.org/10.1186/s13321-016-0115-9)
- Bushuiev et al. (2025), DreaMS. *Nature Biotechnology*. [doi:10.1038/s41587-025-02663-3](https://doi.org/10.1038/s41587-025-02663-3)
- Bushuiev et al. (2024), MassSpecGym. NeurIPS Datasets and Benchmarks. [arXiv:2410.23326](https://arxiv.org/abs/2410.23326)
- Goldman et al. (2024), ICEBERG. *Analytical Chemistry*. [doi:10.1021/acs.analchem.3c04654](https://doi.org/10.1021/acs.analchem.3c04654)

## Citation

If you use this work, please cite the Kaggle writeup:

> Aditya Chauhan. *Rank 2,381: my own pipeline, then the public frontier.* Kaggle, 2026.
> [doi:10.34740/kaggle/w/133513](https://doi.org/10.34740/kaggle/w/133513)

```bibtex
@article{aditya_chauhan_2026,
	title={Rank 2,381: my own pipeline, then the public frontier},
	url={https://www.kaggle.com/w/133513},
	DOI={10.34740/KAGGLE/W/133513},
	journal={Kaggle},
	publisher={Kaggle},
	author={Aditya Chauhan},
	year={2026}
}
```

## License

My code is released under the Apache License 2.0 (see [LICENSE](LICENSE)). The notebooks in `submissions/` that are
copies of other participants' public notebooks keep their authors' Apache 2.0 license and credits. Datasets and models
keep their own licenses and are not included here.
