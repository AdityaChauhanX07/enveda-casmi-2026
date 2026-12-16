"""Private copy of a public notebook: same cells (outputs cleared), kernel-metadata re-identified to our account.

Data and kernel sources, GPU / internet settings and the docker image are kept as published, so the copy runs exactly
the code that earned the public score. The commit log then shows whether it reproduces (G6R, G8D, G8S).

usage: build_plain_copy.py KERNEL_DIR OUT_DIR --slug=casmi26-<name>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    args = dict(a[2:].split("=", 1) for a in sys.argv[3:] if a.startswith("--") and "=" in a)
    slug = args["slug"]
    md = json.loads((src / "kernel-metadata.json").read_text())
    assert all(md["dataset_sources"]), "a dataset source has no name (not public): the copy could not run"
    nb = json.loads((src / md["code_file"]).read_text())
    for c in nb["cells"]:
        if c["cell_type"] == "code":
            c["outputs"] = []; c["execution_count"] = None
    out.mkdir(parents=True, exist_ok=True)
    code_file = f"{slug}.ipynb"
    (out / code_file).write_text(json.dumps(nb, indent=1))
    md2 = dict(md)
    md2.update(id=f"adityachauhanx/{slug}", title=slug.replace("-", " "), code_file=code_file, is_private=True)
    md2.pop("id_no", None)
    (out / "kernel-metadata.json").write_text(json.dumps(md2, indent=1))
    print("built", out / code_file, "| cells", len(nb["cells"]), "| sources", len(md2["dataset_sources"]),
          "| kernels", md2["kernel_sources"])


if __name__ == "__main__":
    main()
