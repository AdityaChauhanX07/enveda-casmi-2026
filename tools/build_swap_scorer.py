"""Copy of a fork notebook with its private scorer source swapped (notebook unchanged, metadata only).

The fork's private-model swap takes the first final_model.pt under /kaggle/input that has a config_used.json beside it.
This builder replaces popwenman's v80 kernel source with another kernel whose output holds exactly one such pair
(e.g. adityachauhanx/casmi26-s3np-train: casmi_spectrum_model_ours_v80np/). The commit log's "OURS BUNDLE READY ... from"
line must then name the new source.

usage: build_swap_scorer.py KERNEL_DIR OUT_DIR --slug=casmi26-g2n-0501-v80np --scorer=adityachauhanx/casmi26-s3np-train
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

OLD = "popwenman/casmi26-scorer-train-v80"


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    args = dict(a[2:].split("=", 1) for a in sys.argv[3:] if a.startswith("--") and "=" in a)
    slug, scorer = args["slug"], args["scorer"]
    md = json.loads((src / "kernel-metadata.json").read_text())
    assert OLD in md["kernel_sources"], f"{OLD} not among the kernel sources: {md['kernel_sources']}"
    out.mkdir(parents=True, exist_ok=True)
    code_file = f"{slug}.ipynb"
    shutil.copy2(src / md["code_file"], out / code_file)
    md2 = dict(md)
    md2.update(id=f"adityachauhanx/{slug}", title=slug.replace("-", " "), code_file=code_file, is_private=True)
    md2.pop("id_no", None)
    md2["kernel_sources"] = [scorer if k == OLD else k for k in md["kernel_sources"]]
    (out / "kernel-metadata.json").write_text(json.dumps(md2, indent=1))
    print("built", out / code_file, "| kernel sources", md2["kernel_sources"])


if __name__ == "__main__":
    main()
