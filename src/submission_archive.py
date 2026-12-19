"""Organize only the recorded historical submissions. Never replace an existing file."""
import csv
from hashlib import sha256
from pathlib import Path

from src.paths import RESULTS_DIR, RUNS

INDEX = RUNS / "KHO_KHONG_NOP/danh_muc.csv"
BEST = Path("NOP_BAI/01_TOT_NHAT")
V4_PATH = BEST / "Task1_V4_0.8991/predictions.json"
V4_SHA = "0599058723dacda81217dc4fbc1f591f3d3b3458bf2afb46f25eed8bb9911434"
V6_PATH = BEST / "Task3_V6_0.4802/predictions.json"
V7_LOW = RUNS / "KHO_KHONG_NOP/DIEM_THAP/Task3_V7_0.4611.json"
V7_LOW_SHA = "b454487a884a359d0aa67b97bd228ac42407b1fddbe0a6197c55c9e9efc23ee9"
V9_PATH = BEST / "Task2_V9_0.3631/predictions.json"
V9_SHA = "43c5af99c66d41ac593f9cb2fcd5c25168aa5439bd1e6de515b47645ddf64408"
EXPECTED = (
    "94fb00e601960d75c41e28371b86af7efde78e00cfde221085c50a32725eecf6",
    "a9e64cef96f912fc726e6cadec934b2b133185b44b6358ddd364dea5a50deed6",
    "1910aca66d2a306a7ddaf676f34f4082f89683596dd3541ed4037b843896c59d",
)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def entries():
    with INDEX.open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    # The old Windows manifest uses paths relative to the parent of runs/ and NOP_BAI/.
    for row in rows:
        for field in ("original", "current"):
            row[field] = row[field].replace("\\", "/")
    return rows


def checked(name, parent):
    path = RESULTS_DIR / name
    if not path.resolve().is_relative_to(parent) or path.is_symlink() or path.suffix != ".json":
        raise ValueError(f"Unexpected path {name}")
    return path


def historical(path):
    """Resolve a missing historical output for reads only. Prefer newly generated files."""
    if path.exists() or path.name != "predictions.json" or not INDEX.exists():
        return path
    for row in entries():
        if RESULTS_DIR / row["original"] == path.absolute() and row["group"] != "BEST":
            copy = checked(row["current"], INDEX.parent)
            if digest(copy) != row["sha256"]:
                raise ValueError(f"Changed archive {copy}")
            return copy
    return path


def organize():
    plan = []
    for row in entries():
        keep = row["group"] in ("BEST", "REFERENCE")
        src = checked(row["original"], RESULTS_DIR / "runs")
        dst = checked(row["current"], RESULTS_DIR / BEST if row["group"] == "BEST" else INDEX.parent)
        if src.is_relative_to(INDEX.parent) or src.name not in (
                "predictions.json", "short_draft.json", "initial_draft.json"):
            raise ValueError(src)
        if keep and not src.exists() or not (src.exists() or dst.exists()):
            raise FileNotFoundError(src)
        for p in (src, dst):
            if p.exists() and digest(p) != row["sha256"]:
                raise ValueError(f"Hash mismatch {p}")
        plan.append((src, dst, keep, row["sha256"]))
    if len({dst for _, dst, _, _ in plan}) != len(plan) or len({src for src, *_ in plan}) != len(plan):
        raise ValueError("Duplicate manifest path")
    for src, dst, keep, expected in plan:
        if not dst.exists():
            dst.parent.mkdir(parents=True, exist_ok=True)
            if keep:
                with dst.open("xb") as f:
                    f.write(src.read_bytes())
            else:
                src.rename(dst)
        elif not keep and src.exists():
            print("Regenerated file retained alongside archive:", src)
        if digest(dst) != expected:
            raise ValueError(dst)
    print("Verified files:", len(plan))


if __name__ == "__main__":
    organize()
