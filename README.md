# dump1030-captures

These are real 1030 MHz captures used to check [dump1030](https://github.com/enricolorenzoni59/dump1030) for regressions. See [License](#license) below.

All clips come from rpi248 (Ferrara, 44.83N 11.66E) on 2026-12-20, recorded with an unfiltered Airspy R2 on a 1090 MHz antenna. Format: 10 Msps interleaved int16 IQ, compressed with zstd.

The clips:
- `clips/windows_10M_s16.iq.zst`: every P6 pulse from a 120 s capture, cut as windows from −200 µs to +P6+100 µs and concatenated. `windows_index.json` gives the original sample position of each window. The interrogators are Poggio Renatico (SI 35), Linate (II 3), Mont Agel (SI 19) and others.
- `clips/cont250ms_10M_s16.iq.zst`: 250 ms of continuous signal, for false positives on real noise.

- `clips/loopback_e200_10M_s16.iq.zst`: an AntSDR E200 TX→RX cable loop with a 30 dB pad, recorded on 2026-12-20. Both LOs are at 1297 MHz (not 1030, so as not to interrogate real transponders). The TX loops a 2 ms iqgen cycle of 8 interrogations, listed in `loopback_e200_tx.txt`. In this hardware every P6 is followed by about 8 µs of carrier at −13 dB. The clip has 23 windows that once decoded as wrong 112-bit messages, and `validate.py` fails on any decode that was not transmitted.

- `clips/fading_p6_10M_s16.iq.zst`: 5 hand-picked windows from the same off-air capture. Three are real UF0 interrogations whose P6 loses about 6.6 dB in its last third, which a too-strict level check once rejected. Two are UF4 whose P2 runs into the P6, so the time must be the P6 edge. `expected/fading_p6.jsonl` was written by hand.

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

## License

**Captures and expected outputs** (`clips/`, `expected/`): Copyright (C) 2026 Enrico Lorenzoni, licensed under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The full legal code is in [LICENSE](LICENSE). In short:
- you may share and adapt them with attribution;
- you may not use them commercially without permission;
- derived works must use the same license.

For commercial use, contact the author.

**Code** (`validate.py`): GPL-3.0-or-later, like dump1030. See [LICENSE-GPL-3.0](LICENSE-GPL-3.0).
