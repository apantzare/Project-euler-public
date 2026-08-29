#!/usr/bin/env python
"""Time Project Euler notebooks cold (fresh kernel, top-to-bottom) and write a CSV.

Each notebook is executed in its own freshly-started kernel, from the first cell
to the last, so the recorded time is a true cold run (imports and kernel startup
included). Runs are SEQUENTIAL on purpose, since running notebooks in parallel
inflates the times via CPU contention.

Usage:
  # Re-time only the notebooks you changed (fast, do this before a commit):
  python tools/time_notebooks.py "problem 50-59/problem 51.ipynb" ...

  # Re-time EVERY notebook from scratch:
  python tools/time_notebooks.py

Writes euler_notebook_timings.csv at the repo root (columns: seconds,status,path),
sorted by path for stable git diffs. Then run tools/plot_times.py to regenerate
euler_execution_times.png.
"""
import sys
import csv
import time
import pathlib

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError, CellTimeoutError
from jupyter_client.manager import KernelManager

# jupyter_client waits for the kernel process to exit by polling at 100 ms
# intervals (KernelManager._async_wait, pollinterval=0.1), so a kernel that has
# already exited is only noticed at the next tick. That charged every recorded
# time up to 100 ms of pure sleep *after* the notebook had finished all its
# work: measured 0.113 s of "teardown" for a `pass` notebook and 0.214 s once
# anything was JIT-compiled, against 0.085 s and 0.129 s with a 1 ms poll. It is
# dead time in the harness, not notebook execution, so poll finely instead.
_ORIGINAL_WAIT = KernelManager._async_wait


async def _fine_grained_wait(self, pollinterval=0.001):
    return await _ORIGINAL_WAIT(self, pollinterval=0.001)


KernelManager._async_wait = _fine_grained_wait

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "euler_notebook_timings.csv"
TIMEOUT = 300  # per-cell seconds


def all_notebooks():
    return sorted(
        p for p in ROOT.rglob("*.ipynb")
        if ".ipynb_checkpoints" not in str(p)
        and ".claude/" not in str(p)  # skip duplicate copies in git worktrees
    )


def time_one(nb_path):
    rel = str(nb_path.relative_to(ROOT))
    try:
        nb = nbformat.read(nb_path, as_version=4)
    except Exception:
        return {"seconds": 0.0, "status": "read_error", "path": rel}
    client = NotebookClient(
        nb, timeout=TIMEOUT, kernel_name="python3",
        resources={"metadata": {"path": str(nb_path.parent)}},
    )
    status = "ok"
    start = time.perf_counter()
    try:
        client.execute()
    except CellTimeoutError:
        status = "timeout"
    except CellExecutionError:
        status = "error"
    except Exception:
        status = "error"
    return {"seconds": round(time.perf_counter() - start, 3), "status": status, "path": rel}


def load_csv():
    rows = {}
    if CSV_PATH.exists():
        with CSV_PATH.open() as f:
            for r in csv.DictReader(f):
                rows[r["path"]] = {"seconds": float(r["seconds"]),
                                   "status": r["status"], "path": r["path"]}
    return rows


def write_csv(rows):
    with CSV_PATH.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["seconds", "status", "path"])
        w.writeheader()
        for r in sorted(rows.values(), key=lambda x: x["path"]):
            w.writerow({"seconds": f'{r["seconds"]:.3f}',
                        "status": r["status"], "path": r["path"]})


def main(argv):
    if argv:  # targeted: update only these rows, keep the rest
        rows = load_csv()
        targets = [pathlib.Path(a).resolve() for a in argv]
        for i, p in enumerate(targets, 1):
            rec = time_one(p)
            rows[rec["path"]] = rec
            print(f"[{i}/{len(targets)}] {rec['seconds']:7.2f}s  {rec['path']}  {rec['status']}")
        write_csv(rows)
    else:  # full run
        nbs = all_notebooks()
        print(f"timing {len(nbs)} notebooks cold, sequentially...")
        rows = {}
        for i, p in enumerate(nbs, 1):
            rec = time_one(p)
            rows[rec["path"]] = rec
            write_csv(rows)  # incremental save so a crash keeps partial progress
            flag = "" if rec["status"] == "ok" else f"  <<< {rec['status'].upper()}"
            print(f"[{i}/{len(nbs)}] {rec['seconds']:7.2f}s  {rec['path']}{flag}")

    rows = load_csv()
    total = sum(r["seconds"] for r in rows.values())
    bad = [r for r in rows.values() if r["status"] != "ok"]
    over = [r for r in rows.values() if r["seconds"] > 1.0]
    print(f"total {total:.1f}s ({total/60:.2f} min) over {len(rows)} notebooks; "
          f"{len(bad)} failing, {len(over)} over the 1 s bar. wrote {CSV_PATH.name}")


if __name__ == "__main__":
    main(sys.argv[1:])
