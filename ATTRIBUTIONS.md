# Attributions

This entry stands on a lot of public work. This file lists every public notebook, model, dataset and paper that my
submissions and my own code used.

Kaggle releases public notebooks under the Apache 2.0 license, and each notebook page states this. Dataset licenses
below are as listed on each dataset's Kaggle page, where "other" means the page gives its own terms. No data from any
dataset is stored in this repository. The competition data belongs to Enveda and is used under the competition rules.

## Public notebooks

These are the notebooks I copied, or took cells from, in my submissions. Each one credits earlier authors in turn (see
their first cells). The submission numbers match `submissions/`.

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

alexchilton's notebook was renamed during the competition, so it is named here by its title, with a link to the copy I
actually ran.

## Models and data my own code used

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

## Datasets loaded by the forked notebooks

The forked notebooks also load datasets by bgunshui, ishankarnick, jnliang, ahmedberatozer (ICEBERG and GLACIER, from
ms-pred), samartalwar, sanpier, taeyangg4, takumuhata and nakhun. Each submission's `kernel-metadata.json` lists them,
and their licenses are on their Kaggle pages.

## Methods and papers

- **Spectral entropy similarity.** Li, Y. et al. Spectral entropy outperforms MS/MS dot product similarity for
  small-molecule compound identification. *Nature Methods* 18, 1524-1531 (2021).
  [doi:10.1038/s41592-021-01331-z](https://doi.org/10.1038/s41592-021-01331-z)
- **Molecular networking and modified cosine.** Watrous, J. et al. Mass spectral molecular networking of living
  microbial colonies. *PNAS* 109, E1743-E1752 (2012). [doi:10.1073/pnas.1203689109](https://doi.org/10.1073/pnas.1203689109).
  Wang, M. et al. Sharing and community curation of mass spectrometry data with Global Natural Products Social
  Molecular Networking. *Nature Biotechnology* 34, 828-837 (2016). [doi:10.1038/nbt.3597](https://doi.org/10.1038/nbt.3597)
- **Natural-product likeness** (the RDKit Contrib implementation). Ertl, P., Roggo, S. and Schuffenhauer, A. Natural
  product-likeness score and its application for prioritization of compound libraries. *Journal of Chemical
  Information and Modeling* 48, 68-74 (2008). [doi:10.1021/ci700286x](https://doi.org/10.1021/ci700286x)
- **Fragment explanation in the style of MetFrag.** Ruttkies, C. et al. MetFrag relaunched: incorporating strategies
  beyond in silico fragmentation. *Journal of Cheminformatics* 8, 3 (2016).
  [doi:10.1186/s13321-016-0115-9](https://doi.org/10.1186/s13321-016-0115-9)
- **DreaMS.** Bushuiev, R. et al. Self-supervised learning of molecular representations from millions of tandem mass
  spectra using DreaMS. *Nature Biotechnology* (2025).
  [doi:10.1038/s41587-025-02663-3](https://doi.org/10.1038/s41587-025-02663-3)
- **MassSpecGym.** Bushuiev, R. et al. MassSpecGym: a benchmark for the discovery and identification of molecules.
  NeurIPS 2024 Datasets and Benchmarks. [arXiv:2410.23326](https://arxiv.org/abs/2410.23326)
- **ICEBERG** (forward spectrum prediction, used by the forks' isomer re-ranks). Goldman, S., Li, J. and Coley, C. W.
  Generating molecular fragmentation graphs with autoregressive neural networks. *Analytical Chemistry* 96, 3419-3428
  (2024). [doi:10.1021/acs.analchem.3c04654](https://doi.org/10.1021/acs.analchem.3c04654). Code:
  [ms-pred](https://github.com/samgoldman97/ms-pred).
