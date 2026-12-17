# Reproducing the work

This guide covers what the main README leaves out: the external data, building notebooks, the jobs that ran on Kaggle,
and submitting. The competition has ended, so the submission steps are kept as a record of how the work was run.

## Environment

Python 3.13 and the pinned packages:

```bash
pip install -r requirements.txt
python -m pytest -q
```

RDKit is pinned to 2026.3.3, the version the official metric uses, because it decides which structures the metric
counts as the same. The scripts that load neural models also need PyTorch (`analysis/edge_cases.py`,
`analysis/s3np_train.py`). PyTorch is not in `requirements.txt`, since most of that code ran on Kaggle, where it is
preinstalled.

## Kaggle CLI

Install the [Kaggle CLI](https://github.com/Kaggle/kaggle-api) with `pip install kaggle` and set it up with an API token
from your Kaggle account settings, as its documentation describes. To download the competition data you must also
accept the competition rules on the competition page.

## Competition data

Data lives next to the repository, never inside it:

```bash
kaggle competitions download enveda-CASMI26-molecule-id-mass-spectra -p ../casmi_data/raw
unzip ../casmi_data/raw/enveda-CASMI26-molecule-id-mass-spectra.zip -d ../casmi_data/raw
```

The code reads `train.parquet` and `test.parquet` from `../casmi_data/raw/` (or from `CASMI_DATA` if set).

## External datasets

The panel experiments and the C1 pipeline use four public datasets by dmitriigluzdov, each in its own folder under
`../casmi_data/ext/`:

| Folder | Kaggle dataset | Override |
|---|---|---|
| `panel/` | [casmi26-natural-product-panel-benchmark](https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-natural-product-panel-benchmark) | `CASMI_PANEL` |
| `foldsafe/` | [casmi26-fold-safe-fpnet](https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-fold-safe-fpnet) | |
| `pubchem_prior/` | [casmi26-pubchem-popularity-prior](https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-pubchem-popularity-prior) | `CASMI_PCTIER` |
| `v4g/` | [casmi26-attributed-v4g-reproduction-assets](https://www.kaggle.com/datasets/dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets) | `CASMI_V4G` |

For example:

```bash
kaggle datasets download dmitriigluzdov/casmi26-natural-product-panel-benchmark -p ../casmi_data/ext/panel --unzip
```

The exact file paths each module expects are at the top of `casmi/panel.py` and `casmi/fpscore.py`. Some scripts in
`analysis/` also read intermediate files that other scripts write to `artifacts/` (not committed).

## Panel experiments

Each script in `analysis/` prints its numbers, and `docs/experiments.md` names the script behind each result:

```bash
python analysis/failure_anatomy.py
```

## Building a variant of a public notebook

Pull the public notebook, then apply a spec from `builders/specs/`:

```bash
kaggle kernels pull sanpier/casmi26-lb-0-531-neural-rank-1-swap -p base -m
python builders/build_variant.py base out builders/specs/g12x.json
```

`kaggle kernels pull` always fetches a notebook's latest version, which may have changed since I used it, so a spec may
no longer apply cleanly. The exact notebooks I submitted are archived in `submissions/`.

The builder keeps every other cell, dataset and image setting as published and makes the kernel private. The builders
write kernels under my Kaggle username (`adityachauhanx`); change it in the builder or in `kernel-metadata.json` to
push under your own account.

## Building a C1 notebook

```bash
python builders/build_c1_notebook.py OUT_DIR [options]
```

This packs the `casmi/` modules into one CPU notebook. The options are listed at the top of the script, and each C1
submission's description in `results/kaggle_submissions.csv` says which were used. The notebook loads the external
datasets above and the outputs of the jobs in `kaggle_jobs/` (my PubChem index and the S2 scorer).

## Jobs that ran on Kaggle

`kaggle_jobs/build_pubchem_index.py` is itself a Kaggle script: it builds the PubChem candidate index from PubChem's FTP
files and runs as a CPU notebook with internet on. The other scripts each write a kernel folder for one job
(`python kaggle_jobs/<script>.py OUT_DIR ...`, with the usage at the top of each): `s2/` prepares the data, builds the
candidate pools and trains the S2 scorer, and the `build_dreams_*` and spec2mol scripts ran the DreaMS and spec2mol
checks. Push a kernel folder with `kaggle kernels push -p OUT_DIR`.

## Rerunning a submission

Each folder in `submissions/` is a complete kernel folder. Change the `id` in its `kernel-metadata.json` to your own
username and push it:

```bash
kaggle kernels push -p submissions/50_g12x-0531-nonweak-strat-r1
```

The notebooks load public Kaggle datasets and models, listed in each `kernel-metadata.json`. Some of them may have
changed or been removed since December 2026.

## Submitting

The competition only accepted notebook submissions:

```bash
kaggle kernels push -p out
kaggle kernels status adityachauhanx/<slug>
kaggle competitions submit enveda-CASMI26-molecule-id-mass-spectra -k adityachauhanx/<slug> -v <version> -f submission.csv -m "<note>"
```
