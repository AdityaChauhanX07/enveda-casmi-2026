"""Variant of a pulled public notebook: exact-once line substitutions and appended cells.

The source is a directory written by `kaggle kernels pull OWNER/SLUG -p DIR -m`. A JSON spec lists the changes:

    {"slug": "casmi26-<name>",
     "subs": [["OLD", "NEW"], ...],          # plain code cells: OLD must occur exactly once in the whole notebook
     "packed_subs": [["OLD", "NEW"], ...],   # inside the base85 + lzma packed cells (decoded, edited, re-packed,
                                             # sha256 updated): OLD must occur exactly once across all packed bodies
     "append": ["builders/cells/<cell>.py", ...]}  # code cells appended after the last code cell, in order

Every other cell, dataset, kernel source, accelerator and image setting is kept as published, so the variant differs from
its public base only by the listed changes. Outputs are cleared and the kernel is re-identified as a private kernel on
our account.

usage: build_variant.py KERNEL_DIR OUT_DIR SPEC.json
"""
from __future__ import annotations

import base64
import hashlib
import json
import lzma
import re
import sys
from pathlib import Path

PACKED = re.compile(r"b85decode\('([^']+)'\)")
DIGEST = re.compile(r"hexdigest\(\) == '([0-9a-f]{64})'")


def code_cells(nb: dict) -> list[dict]:
    return [c for c in nb["cells"] if c["cell_type"] == "code"]


def src(c: dict) -> str:
    return "".join(c["source"])


def set_src(c: dict, text: str) -> None:
    c["source"] = text.splitlines(keepends=True)


def unpack(text: str) -> bytes | None:
    m, h = PACKED.search(text), DIGEST.search(text)
    if not (m and h):
        return None
    body = lzma.decompress(base64.b85decode(m.group(1)))
    assert hashlib.sha256(body).hexdigest() == h.group(1), "packed cell fails its own sha256 check"
    return body


def repack(text: str, body: bytes) -> str:
    m, h = PACKED.search(text), DIGEST.search(text)
    blob = base64.b85encode(lzma.compress(body)).decode("ascii")
    assert "'" not in blob
    out = text[:m.start(1)] + blob + text[m.end(1):]
    h = DIGEST.search(out)
    out = out[:h.start(1)] + hashlib.sha256(body).hexdigest() + out[h.end(1):]
    assert lzma.decompress(base64.b85decode(PACKED.search(out).group(1))) == body
    return out


def main() -> None:
    src_dir, out = Path(sys.argv[1]), Path(sys.argv[2])
    spec = json.loads(Path(sys.argv[3]).read_text())
    slug = spec["slug"]
    md = json.loads((src_dir / "kernel-metadata.json").read_text())
    assert all(md["dataset_sources"]), "a dataset source has no name (not public): the variant could not run"
    nb = json.loads((src_dir / md["code_file"]).read_text())
    cells = code_cells(nb)
    for old, new in spec.get("subs", []):
        hits = [(i, src(c).count(old)) for i, c in enumerate(cells) if old in src(c)]
        assert len(hits) == 1 and hits[0][1] == 1, f"{old!r}: expected once in one plain cell, found {hits}"
        i = hits[0][0]
        assert unpack(src(cells[i])) is None or old not in PACKED.search(src(cells[i])).group(1)
        set_src(cells[i], src(cells[i]).replace(old, new))
        print(f"sub   cell {i:2d}: {old!r} -> {new!r}")
    for old, new in spec.get("packed_subs", []):
        bodies = [(i, unpack(src(c))) for i, c in enumerate(cells)]
        hits = [(i, b.decode("utf-8").count(old)) for i, b in bodies if b is not None and old in b.decode("utf-8")]
        assert len(hits) == 1 and hits[0][1] == 1, f"{old!r}: expected once in one packed cell, found {hits}"
        i = hits[0][0]
        body = dict(bodies)[i].decode("utf-8").replace(old, new).encode("utf-8")
        set_src(cells[i], repack(src(cells[i]), body))
        print(f"psub  cell {i:2d}: {old!r} -> {new!r}")
    for path in spec.get("append", []):
        text = Path(path).read_text()
        compile(text, path, "exec")
        nb["cells"].append(dict(cell_type="code", metadata={}, outputs=[], execution_count=None,
                                source=text.splitlines(keepends=True)))
        print(f"append {path} ({len(text.splitlines())} lines)")
    for c in nb["cells"]:
        if c["cell_type"] == "code":
            c["outputs"] = []
            c["execution_count"] = None
    out.mkdir(parents=True, exist_ok=True)
    code_file = f"{slug}.ipynb"
    (out / code_file).write_text(json.dumps(nb, indent=1))
    md2 = dict(md)
    md2.update(id=f"adityachauhanx/{slug}", title=slug.replace("-", " "), code_file=code_file, is_private=True)
    md2.pop("id_no", None)
    (out / "kernel-metadata.json").write_text(json.dumps(md2, indent=1))
    print("built", out / code_file, "| code cells", len(code_cells(nb)), "| sources", len(md2["dataset_sources"]),
          "| kernels", md2["kernel_sources"])


if __name__ == "__main__":
    main()
