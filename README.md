# Enveda CASMI 2026: Molecule ID from Mass Spectra

Solo entry for the Kaggle competition
[Enveda CASMI 2026](https://www.kaggle.com/competitions/enveda-CASMI26-molecule-id-mass-spectra):
identify the 2D structure of natural-product-like molecules from Bruker timsTOF MS/MS spectra.
Each molecule gets up to 25 ranked SMILES; the score is MRR@25 on the tautomer-canonical
InChIKey14 (stereo stripped first).

## Layout

```
casmi/          pipeline package: official metric replica, adducts, data loaders, spectra, networking,
                the overlays added to forked notebooks, and the compliant C1 pipeline
builders/       scripts that turned a public notebook (or casmi/) into each submitted notebook
  cells/        the metric-key clean-up cell appended to the late forks
  specs/        variant specs for G9L, G9M, G11K, G12S and G12X (used by builders/build_variant.py)
  templates/
kaggle_jobs/    jobs that ran on Kaggle: PubChem index, S2 scorer training (s2/), DreaMS and spec2mol checks
analysis/       panel experiments behind the numbers in docs/experiments.md
submissions/    every submitted notebook, exactly as scored on Kaggle (see submissions/README.md)
results/        Kaggle scores of all 50 submissions and a leaderboard snapshot
docs/experiments.md   what I tried and what happened
tests/          metric regression tests (official examples), spectra and network tests
```

Data lives outside the repo (`../casmi_data/raw/`: train.parquet, test.parquet,
sample_submission.csv) and is never committed.

## Setup

```bash
pip install -r requirements.txt
python -m pytest -q
```
