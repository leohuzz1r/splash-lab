"""Paired numerical experiments, in millimetres and milliseconds. Python 3.10+."""

import csv, subprocess, os, sys, re, itertools, statistics
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor

SIZES = (17, 20, 23, 26, 29, 32)
OFFSETS = (2, 7, 14, 20)
GRID = list(itertools.product(SIZES, OFFSETS))
SETTINGS = {"main": (2.5, 1 / 3), "time": (2.5, 1 / 5), "mesh": (2, 1 / 3)}


def compile_solver():
    Path("work").mkdir(exist_ok=True)
    subprocess.run(
        [
            os.getenv("CXX", "g++"),
            "-std=c++17",
            "-O3",
            "-ffp-contract=off",
            "bowl.cpp",
            "-o",
            "work/bowl",
        ],
        check=True,
    )


def run(job):
    mode, i, n, dump = job
    h, dt = SETTINGS[mode]
    r, x = GRID[i]
    name = f"{mode}-{i:02}-{n}"
    prefix = "work/" + name
    a = subprocess.run(
        ["work/bowl", prefix, str(n), str(dt), str(h), str(x), str(r), dump],
        text=True,
        stderr=subprocess.PIPE,
        check=True,
    )
    Path(prefix + ".log").write_text(a.stderr)
    print(name, flush=True)


def batch(jobs):
    with ThreadPoolExecutor(max_workers=int(os.getenv("JOBS", "7"))) as pool:
        list(pool.map(run, jobs))


def collect(mode, ids):
    rows = []
    for i in ids:
        r, x = GRID[i]
        for n in range(3):
            base = f"work/{mode}-{i:02}-{n}"
            with open(base + ".csv") as f:
                a = [list(map(float, row)) for row in list(csv.reader(f))[1:]]
            assert len(a) == 291 and a[30][0] == 0
            a = a[30:]
            peak = max(a, key=lambda row: row[2])
            diag = dict(
                re.findall(r"(\w+)=([\d.e+-]+)", Path(base + ".log").read_text())
            )
            rows.append(
                dict(
                    case=i,
                    radius_mm=r,
                    offset_mm=x,
                    sheets=n,
                    peak3_mm=peak[2],
                    t3_ms=int(peak[0]),
                    peak1_mm=max(z[1] for z in a),
                    area16_mm=max(z[3] for z in a),
                    max_count_97=max(int(z[4]) for z in a),
                    **diag,
                )
            )
    with open(mode + ".csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
    for k in range(0, len(rows), 3):
        print(mode, rows[k]["case"], [round(z["peak3_mm"], 1) for z in rows[k : k + 3]])


def summary(mode):
    with open(mode + ".csv") as f:
        a = list(csv.DictReader(f))
    assert len(a) == 72
    print(mode, "configuration", SETTINGS[mode])
    print(
        "Top contacts:", [(r["case"], r["sheets"]) for r in a if int(r["topHits"]) > 0]
    )
    for metric in ("peak3_mm", "peak1_mm", "area16_mm"):
        y = [float(r[metric]) for r in a]
        delta = [b - u for b, u in zip(y[1::3], y[::3])]
        print(
            metric,
            "one versus bare, higher / lower / equal:",
            sum(x > 0 for x in delta),
            sum(x < 0 for x in delta),
            sum(x == 0 for x in delta),
            "median difference (mm)",
            round(statistics.median(delta), 3),
            "means 0/1/2 (mm)",
            [round(statistics.mean(y[j::3]), 3) for j in range(3)],
        )
    for i in (2, 0):
        print("illustrated case", i, [r["peak3_mm"] for r in a[i * 3 : i * 3 + 3]])
    return a


def controls():
    for flag, n in [("still", 0), ("passive", 1)]:
        subprocess.run(
            ["work/bowl", "work/" + flag, str(n), str(1 / 3), "2.5", "14", "17", flag],
            check=True,
        )

    def extract(name):
        with open("work/" + name + ".csv") as f:
            return [[float(x) for x in row[1:5]] for row in list(csv.reader(f))[1:]]

    a = extract("still")
    print(
        "Static pool: largest surface drift / mm", max(abs(z[0] - a[0][0]) for z in a)
    )
    assert extract("main-02-0") == extract("passive")
    print("Disabling feedback reproduced all four no-paper water series")


def trace_check():
    # Independent peak calculation from the six rendered particle dumps.
    import numpy as np

    with open("main.csv") as f:
        ref = list(csv.DictReader(f))
    for i in (0, 2):
        prior = None
        for n in range(3):
            key = f"work/main-{i:02}-{n}"
            N, K = map(int, np.fromfile(key + ".bin", dtype="<i4", count=2))
            pts = np.memmap(
                key + ".bin", dtype="<f4", offset=8, mode="r", shape=(291, 1 + K + N, 2)
            )
            assert np.isfinite(pts).all()
            assert prior is None or np.array_equal(prior, pts[:, 0])
            prior = pts[:, 0]
            w = pts[:, 1 + K :]
            level = np.where(abs(w[:, :, 0] - 200) <= 80, w[:, :, 1] - 100, -1e6)
            top = np.partition(level, -3, axis=1)[:, -3]
            expected = np.loadtxt(key + ".csv", delimiter=",", skiprows=1)[:, 2]
            assert np.max(abs(top - expected)) < 0.001
            peak = float(top[30:].max())
            assert abs(peak - float(ref[i * 3 + n]["peak3_mm"])) < 0.001
            print("Verified", key, round(peak, 3))


def tables():
    with open("experiments.csv", "w", newline="") as out:
        writer = csv.writer(out)
        for k, mode in enumerate(SETTINGS):
            with open(mode + ".csv") as f:
                table = list(csv.reader(f))
            if k == 0:
                writer.writerow(["setting", "grid_mm", "step_ms"] + table[0])
            h, dt = SETTINGS[mode]
            for row in table[1:]:
                writer.writerow([mode, h, round(dt, 9)] + row)


def main():
    action = sys.argv[1] if len(sys.argv) > 1 else "full"
    if action not in ("full", "demo", "summarize"):
        sys.exit("use full, demo or summarize")
    ids = list(range(len(GRID)))
    if action != "summarize":
        compile_solver()
        settings = list(SETTINGS) if action == "full" else ["main"]
        batch(
            [
                (mode, i, n, "save" if mode == "main" and i in (0, 2) else "")
                for mode in settings
                for i in ids
                for n in range(3)
            ]
        )
        for mode in settings:
            collect(mode, ids)
        controls()
        trace_check()
        if action == "demo":
            summary("main")
            return
        tables()
    else:
        with open("experiments.csv") as f:
            data = list(csv.reader(f))
        for mode in SETTINGS:
            with open(mode + ".csv", "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(data[0][3:])
                w.writerows(row[3:] for row in data[1:] if row[0] == mode)
    for mode in SETTINGS:
        summary(mode)


if __name__ == "__main__":
    main()
