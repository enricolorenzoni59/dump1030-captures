#!/usr/bin/env python3
"""Regression check of dump1030 against real 1030 MHz captures.

usage: validate.py [--dump PATH] [--update]
  --dump    dump1030 binary (default ../dump1030/build/dump1030)
  --update  accept the current output as the new baseline
Exit 1 if any expected decode is lost or changed. New decodes are reported, not failed.
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLIPS = [("windows", "clips/windows_10M_s16.iq.zst"), ("cont250ms", "clips/cont250ms_10M_s16.iq.zst")]


def run(dump, clip):
    zstd = subprocess.Popen(["zstd", "-dc", os.path.join(HERE, clip)], stdout=subprocess.PIPE)
    out = subprocess.run([dump, "--rate", "10e6", "--start-us", "0", "--all"], stdin=zstd.stdout,
                         capture_output=True, text=True, check=True).stdout
    zstd.wait()
    return out


def key(line):
    e = json.loads(line)
    return e["sample"] // 5, e.get("hex", "-")  # 0.5 us tolerance on timing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump", default=os.path.join(HERE, "..", "dump1030", "build", "dump1030"))
    ap.add_argument("--update", action="store_true")
    a = ap.parse_args()
    bad = 0
    for name, clip in CLIPS:
        out = run(a.dump, clip)
        exp_path = os.path.join(HERE, "expected", name + ".jsonl")
        if a.update:
            open(exp_path, "w").write(out)
            print(f"{name}: baseline updated, {out.count(chr(10))} lines")
            continue
        exp = {key(l) for l in open(exp_path) if '"uplink"' in l and '"decoded":false' not in l}
        got = {key(l) for l in out.splitlines() if '"uplink"' in l and '"decoded":false' not in l}
        lost, new = sorted(exp - got), sorted(got - exp)
        print(f"{name}: expected {len(exp)}, got {len(got)}, lost {len(lost)}, new {len(new)}")
        for k in lost[:20]: print("  LOST", k[0] * 5, k[1])
        for k in new[:20]: print("  new ", k[0] * 5, k[1])
        bad += len(lost)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
