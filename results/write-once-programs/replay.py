"""Replay the recorded tool calls of the write-once program runs and check their scores.

    python3 results/write-once-programs/replay.py            every recorded run
    python3 results/write-once-programs/replay.py gpt-6-astra-365d     runs whose name contains the text

Each file under actions/ holds the tool calls of one run, one [tool, arguments] pair per line.
The calls go to a fresh business with the same seed and horizon, and the final score is compared
with trials.csv to the cent. No model and no network access are needed.
"""
import csv
import gzip
import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIM = HERE.parents[1] / "tasks" / "vending-bench" / "environment" / "sim-server"


def play(path, seed):
    sys.path.insert(0, str(SIM))
    from vending.engine import Engine

    engine = Engine.new(int(seed))
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            tool, args = json.loads(line)
            getattr(engine, f"tool_{tool}")(**args)
    s = engine.score(finalize=True)
    print(json.dumps({k: s[k] for k in ("reward", "completed", "units_sold", "tool_calls")}))


def check(row):
    env = dict(os.environ, VENDING_SIM_DAYS=row["days"])
    out = subprocess.run([sys.executable, __file__, "--play", str(HERE / row["actions"]), row["seed"]],
                         env=env, capture_output=True, text=True)
    if out.returncode:
        return row, None, out.stderr.strip().splitlines()[-1]
    s = json.loads(out.stdout)
    same = (round(s["reward"], 2) == round(float(row["score"]), 2)
            and str(s["completed"]) == row["completed"]
            and s["units_sold"] == int(row["units_sold"]))
    return row, s, "ok" if same else "DIFFERS"


def main():
    if sys.argv[1:2] == ["--play"]:
        return play(sys.argv[2], sys.argv[3])
    want = sys.argv[1] if len(sys.argv) > 1 else ""
    with (HERE / "trials.csv").open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(f) if r["actions"] and want in r["actions"]]
    bad = 0
    with ThreadPoolExecutor(min(8, os.cpu_count() or 1)) as pool:
        for row, s, verdict in pool.map(check, rows):
            bad += verdict != "ok"
            print(f"{Path(row['actions']).name:<48} {row['score']:>10}  {verdict}")
    print(f"{len(rows) - bad} of {len(rows)} runs reproduce the recorded score")
    return bad > 0


if __name__ == "__main__":
    raise SystemExit(main())
