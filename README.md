# dump1030-captures (private)

These are real 1030 MHz captures used to check dump1030 for regressions.

All clips come from rpi248 (Ferrara, 44.83N 11.66E) on 2026-12-20, recorded with an unfiltered Airspy R2 on a 1090 MHz antenna. Format: 10 Msps interleaved int16 IQ, compressed with zstd.

The clips:
- `clips/windows_10M_s16.iq.zst`: every P6 pulse from a 120 s capture, cut as windows from −200 µs to +P6+100 µs and concatenated. `windows_index.json` gives the original sample position of each window. The interrogators are Poggio Renatico (SI 35), Linate (II 3), Mont Agel (SI 19) and others.
- `clips/cont250ms_10M_s16.iq.zst`: 250 ms of continuous signal, for false positives on real noise.

The expected output is in `expected/*.jsonl` (dump1030 `--start-us 0 --all`).

## Running the check

```sh
./validate.py --dump ../dump1030/build/dump1030   # exit 1 if an expected decode is lost or changed
./validate.py --update                            # accept the current output as the new baseline
```

Before running `--update`, check that the new decodes are real. For example, the address should reappear in other interrogations, or be seen at 1090 MHz.

## Notes

The 2026-12-20 baseline was checked against the earlier Python decoder:
- 154 decodes agree;
- dump1030 finds about 100 more, with consistent, repeated addresses;
- Python had 10 discrepancies, which were its own errors: one-chip slips UF11→UF5, and a TCAS broadcast it read as an addressed UF16.
