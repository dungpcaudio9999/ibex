#!/usr/bin/env python3
"""Generate every figure: each tools/figs/*.py module exposes fig_<name>() -> Diagram.
Writes diagrams/<name>.drawio, then renders PNG with the draw.io viewer engine.
Usage: make_diagrams.py [name-substring ...]"""
import importlib.util
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "diagrams"
sys.path.insert(0, str(HERE))


def main(filters):
    OUT.mkdir(exist_ok=True)
    written = []
    for mod_path in sorted((HERE / "figs").glob("f*.py")):
        spec = importlib.util.spec_from_file_location(mod_path.stem, mod_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        for name in sorted(n for n in dir(mod) if n.startswith("fig_")):
            short = name[4:]
            if filters and not any(f in short for f in filters):
                continue
            d = getattr(mod, name)()
            f = OUT / f"{short}.drawio"
            f.write_text(d.to_drawio(), encoding="utf-8")
            written.append(str(f))
    if written:
        subprocess.run(["node", str(HERE / "render_drawio.js"),
                        str(HERE / "vendor" / "viewer-static.min.js"), *written], check=True)


if __name__ == "__main__":
    main(sys.argv[1:])
