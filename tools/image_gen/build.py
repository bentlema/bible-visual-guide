"""Create a reproducible dependency-free deployment zip using the Lambda runtime SDK."""

import sys
from pathlib import Path
from zipfile import ZipFile, ZipInfo


def build(target):
    root = Path(__file__).resolve().parent
    path = Path(target).resolve()
    if not path.is_absolute() or path.suffix != ".zip" or path.is_relative_to(root.parents[1]):
        raise ValueError("choose a zip file outside the guide checkout")
    with ZipFile(path, "x") as archive:
        for name in ("worker.py", "pipeline.py"):
            entry = ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, (root / name).read_bytes())


if __name__ == "__main__":
    build(sys.argv[1])
