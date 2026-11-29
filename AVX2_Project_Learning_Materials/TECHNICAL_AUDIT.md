# Technical audit

Read this beside the source. It records what the code does when a comment is easier than the code.

## Kernels

- `src/brightness_c.c` is one loop. Ordinary C and Optimized C are two compiles of that loop. The names come from `BRIGHTNESS_FUNCTION`.
- Ordinary C is built with `-fno-tree-vectorize` and `-fno-tree-slp-vectorize`. Optimized C is built with `-O2 -mavx2 -ftree-vectorize`. See `compile_clock` in `src/time_table.py` and `compile_cut_finder` in `src/publish_cuts.py`.
- `src/brightness_avx2.asm` returns the same absolute-difference sum. A 1920 by 1080 frame is a multiple of 32, so the tail does not run on a full frame.
- `vzeroupper` is required before `ret` in both assembly files. It is not part of the arithmetic.
- `src/damage_avx2.asm` uses XMM loads because a square row is 16 bytes. A YMM load would cross into the next square.
- The fifth argument is at `[rsp+40]` on entry and `[rsp+40+40]` after five callee-saved pushes. That adjustment is load-bearing.
- The contrast mean is `sum >> 8`. It truncates. A square has 256 pixels, so the shift is the division.
- `src/damage_c.c` calls the value stroke contrast. The statements compute the sum of absolute deviations from the square mean. That is not a stroke count and not a reading score.
- Height 1080 yields 67 rows of squares. The bottom 8 rows are not read.

## Clocks

- `src/time_kernel.c` and `src/time_damage.c` read frames before `QueryPerformanceCounter`.
- Both refuse to treat a timing as valid when the three builds disagree. `time_kernel.c` still prints the mismatch count and returns 1. `time_damage.c` returns 1 before the timed passes.
- The reported time is the median of five passes after one warmup, `runs[2]` after sorting.
- A speedup in `src/time_table.py` is stored per clip. A summary must average those ratios. Averaging the times first, then dividing, is a different number.
- The damage clock is a separate program from the brightness clock. Do not quote one as the other.

## Clip building and CRF

- `clips/build_clips.py` `encode` calls libx264rgb at QP 0, preset medium. The assembly kernels are not in that process. That is why AVX2 in `src/` does not shorten clip building.
- Scene-cut off, in `encode_file`, sets `-g 999 -keyint_min 999 -sc_threshold 0`.
- Scene-cut on, in `clips/run_scenecut_on.py` `encode_default`, omits those three flags. The docstring still says 18 clips. `main` reads every row of `decisions.csv`.
- `clips/run_system.py` opens by saying the CRF maximizes VMAF. `choose` keeps the highest CRF whose eight-frame minimum is still at least 90. Those are not the same rule.
- The 9th-worst frame is computed after the choice. Shortfall is `max(0, 90 - ninth)`. It can be zero while up to eight frames sit below 90.
- A blank CRF cell means no rung passed. It is not CRF 0.
- `damage_map.py` skips a blank CRF and reuses a bin pair only when both files already have the expected size. A replaced clip needs those bins deleted first, or the old grid will be treated as current.

## What the measurement is not

- It is not a viewer study. VMAF 90 is the rule's target.
- It is not an OCR or stroke-reading result.
- It does not give the page its own CRF.
- The boundary clips are a different opening class and stay out of the comparison means.

## Build tools the source names

- GCC: `C:\winlibs\mingw64\bin\gcc.exe`
- NASM: `C:\winlibs\mingw64\bin\nasm.exe`
- FFmpeg: the imageio-ffmpeg 7.1 binary named in the Python files.
