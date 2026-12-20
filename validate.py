#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Enrico Lorenzoni
"""Regression check of dump1030 against real 1030 MHz captures.

usage: validate.py [--dump PATH] [--update]
  --dump    dump1030 binary (default ../dump1030/build/dump1030)
  --update  accept the current output as the new baseline
Exit 1 if any expected decode is lost or changed. New decodes are reported, not failed.
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CLIPS = [("windows", "clips/windows_10M_s16.iq.zst"), ("cont250ms", "clips/cont250ms_10M_s16.iq.zst"),
         ("loopback_e200", "clips/loopback_e200_10M_s16.iq.zst"),
         ("fading_p6", "clips/fading_p6_10M_s16.iq.zst")]
# for the loopback the transmitted messages are known: any other decode is wrong
KNOWN = {"loopback_e200": "clips/loopback_e200_tx.txt"}


def run(dump, clip):
    zstd = subprocess.Popen(["zstd", "-dc", os.path.join(HERE, clip)], stdout=subprocess.PIPE)
    out = subprocess.run([dump, "--rate", "10e6", "--start-us", "0", "--all"], stdin=zstd.stdout,
                         capture_output=True, text=True, check=True).stdout
    zstd.wait()
    return out


def decodes(lines):
    return [(json.loads(l)["sample"], json.loads(l).get("hex", "-")) for l in lines
            if '"uplink"' in l and '"decoded":false' not in l]


def unmatched(a, b, tol=10):
    """Entries of a with no entry of b carrying the same hex within tol samples (1 us)."""
    by_hex = {}
    for s, h in b: by_hex.setdefault(h, []).append(s)
    return [(s, h) for s, h in a if not any(abs(s - t) <= tol for t in by_hex.get(h, []))]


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
        exp = decodes(open(exp_path))
        got = decodes(out.splitlines())
        lost, new = unmatched(exp, got), unmatched(got, exp)
        print(f"{name}: expected {len(exp)}, got {len(got)}, lost {len(lost)}, new {len(new)}")
        for k in lost[:20]: print("  LOST", *k)
        for k in new[:20]: print("  new ", *k)
        bad += len(lost)
        if name in KNOWN:
            ok = {l.split()[2] for l in open(os.path.join(HERE, KNOWN[name]))}
            wrong = [g for g in got if g[1] not in ok]
            print(f"  decodes not transmitted: {len(wrong)}")
            for k in wrong[:10]: print("  WRONG", *k)
            bad += len(wrong)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
