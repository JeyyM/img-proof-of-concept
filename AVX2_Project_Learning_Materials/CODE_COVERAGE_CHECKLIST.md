# Code coverage

A section is covered when a slide in this folder explains that line range.
Splitting the course across decks is not an excuse to skip a kernel.
Generated sheets, video files, and `src/build/` are not source and are not listed.

| Source | Section | Lines | Presentation | Slide | Covered |
|---|---|---|---|---|---|
| `src/brightness_c.c` | whole file | 1–19 | `02_Repository_Map.pptx` | 4 | yes |
| `src/brightness_avx2.asm` | whole file | 1–62 | `02_Repository_Map.pptx` | 4 | yes |
| `src/damage_c.c` | whole file | 1–66 | `02_Repository_Map.pptx` | 4 | yes |
| `src/damage_avx2.asm` | whole file | 1–122 | `02_Repository_Map.pptx` | 4 | yes |
| `clips/build_clips.py` | constants and starts | 26–30, 116–119 | `03_How_a_Clip_Is_Built.pptx` | 3 | yes |
| `clips/build_clips.py` | encode | 139–165 | `03_How_a_Clip_Is_Built.pptx` | 4 | yes |
| `clips/build_clips.py` | restore_finished | 254–266 | `03_How_a_Clip_Is_Built.pptx` | 5 | yes |
| `clips/build_clips.py` | rotation and pairs | 99–113 | `03_How_a_Clip_Is_Built.pptx` | 6 | yes |
| `src/list_cuts.c` | main comparison loop | 97–136 | `04_Finding_the_Page.pptx` | 3 | yes |
| `src/list_cuts.c` | mark_cut | 16–37 | `04_Finding_the_Page.pptx` | 4 | yes |
| `src/list_cuts.c` | quiet count | 138–152 | `04_Finding_the_Page.pptx` | 4 | yes |
| `src/publish_cuts.py` | compile_cut_finder | 24–68 | `04_Finding_the_Page.pptx` | 5 | yes |
| `src/brightness_c.c` | BRIGHTNESS_FUNCTION | 11–18 | `05_Sequential_Brightness_Sum.pptx` | 3 | yes |
| `src/brightness_c.c` | name macro | 6–9 | `05_Sequential_Brightness_Sum.pptx` | 5 | yes |
| `src/time_table.py` | compile_clock flags | 32–74 | `05_Sequential_Brightness_Sum.pptx` | 5 | yes |
| `src/brightness_avx2.asm` | prologue and loop | 11–34 | `07_AVX2_Frame_Difference.pptx` | 3 | yes |
| `src/brightness_avx2.asm` | combine | 36–42 | `07_AVX2_Frame_Difference.pptx` | 4 | yes |
| `src/brightness_avx2.asm` | tail | 44–59 | `07_AVX2_Frame_Difference.pptx` | 5 | yes |
| `src/time_table.py` | compile_clock | 32–88 | `08_Three_Builds_and_the_Clock.pptx` | 3 | yes |
| `src/publish_cuts.py` | compile_cut_finder | 24–68 | `08_Three_Builds_and_the_Clock.pptx` | 3 | yes |
| `src/time_kernel.c` | sum_every_pair | 21–32 | `08_Three_Builds_and_the_Clock.pptx` | 4 | yes |
| `src/time_kernel.c` | run_once | 35–46 | `08_Three_Builds_and_the_Clock.pptx` | 4 | yes |
| `src/time_kernel.c` | agreement loop | 122–134 | `08_Three_Builds_and_the_Clock.pptx` | 5 | yes |
| `src/time_kernel.c` | report_kernel | 61–81 | `08_Three_Builds_and_the_Clock.pptx` | 5 | yes |
| `src/time_table.py` | rows_for_clip | 216–240 | `08_Three_Builds_and_the_Clock.pptx` | 6 | yes |
| `src/damage_c.c` | block counts and loops | 18–27 | `09_Sequential_Local_Contrast.pptx` | 3 | yes |
| `src/damage_c.c` | first square pass | 33–42 | `09_Sequential_Local_Contrast.pptx` | 4 | yes |
| `src/damage_c.c` | second square pass | 44–63 | `09_Sequential_Local_Contrast.pptx` | 5 | yes |
| `src/damage_avx2.asm` | prologue | 17–34 | `10_AVX2_Local_Contrast.pptx` | 3 | yes |
| `src/damage_avx2.asm` | pass 1 | 36–63 | `10_AVX2_Local_Contrast.pptx` | 4 | yes |
| `src/damage_avx2.asm` | means | 65–73 | `10_AVX2_Local_Contrast.pptx` | 5 | yes |
| `src/damage_avx2.asm` | pass 2 | 81–108 | `10_AVX2_Local_Contrast.pptx` | 5 | yes |
| `src/damage_avx2.asm` | epilogue | 110–122 | `10_AVX2_Local_Contrast.pptx` | 6 | yes |
| `src/damage_driver.c` | damage_avx2 wrapper | 24–38 | `10_AVX2_Local_Contrast.pptx` | 7 | yes |
| `src/damage_driver.c` | selftest | 112–149 | `11_Agreement_Selftest_and_Damage_Clock.pptx` | 3 | yes |
| `src/damage_driver.c` | run_pair | 48–98 | `11_Agreement_Selftest_and_Damage_Clock.pptx` | 4 | yes |
| `clips/damage_map.py` | run_pair cache and check | 91–115 | `11_Agreement_Selftest_and_Damage_Clock.pptx` | 4 | yes |
| `src/time_damage.c` | walk and run_once | 56–82 | `11_Agreement_Selftest_and_Damage_Clock.pptx` | 5 | yes |
| `src/time_damage.c` | agreement and median | 137–183 | `11_Agreement_Selftest_and_Damage_Clock.pptx` | 5 | yes |
| `clips/damage_map.py` | compile_damage | 38–69 | `11_Agreement_Selftest_and_Damage_Clock.pptx` | 6 | yes |
| `clips/run_system.py` | REGULAR_INTERVAL and RULES | 31–35 | `12_Choosing_One_CRF.pptx` | 3 | yes |
| `clips/run_system.py` | settled_frames and cut_frames | 178–185 | `12_Choosing_One_CRF.pptx` | 3 | yes |
| `clips/run_system.py` | votes_for | 359–369 | `12_Choosing_One_CRF.pptx` | 3 | yes |
| `clips/run_system.py` | choose | 330–335 | `12_Choosing_One_CRF.pptx` | 4 | yes |
| `clips/run_system.py` | nth_worst and measure | 235–303 | `12_Choosing_One_CRF.pptx` | 4 | yes |
| `clips/run_system.py` | decision_row shortfall | 404–418 | `12_Choosing_One_CRF.pptx` | 4 | yes |
| `clips/run_system.py` | bracket | 338–350 | `12_Choosing_One_CRF.pptx` | 5 | yes |
| `clips/run_system.py` | fill_ladder | 372–384 | `12_Choosing_One_CRF.pptx` | 5 | yes |
| `clips/run_system.py` | encode_file scene-cut off | 241–257 | `12_Choosing_One_CRF.pptx` | 5 | yes |
| `clips/run_scenecut_on.py` | encode_default | 25–43 | `12_Choosing_One_CRF.pptx` | 6 | yes |
| `clips/analyze_qoe.py` | below_runs | 53–65 | `13_Readings_Charts_and_Limits.pptx` | 3 | yes |
| `clips/analyze_qoe.py` | block_contrast | 74–81 | `13_Readings_Charts_and_Limits.pptx` | 3 | yes |
| `clips/make_charts.py` | chart functions | 65–223 | `13_Readings_Charts_and_Limits.pptx` | 3 | yes |
| `clips/present_pages.py` | one_clip | 111–184 | `13_Readings_Charts_and_Limits.pptx` | 3 | yes |

## Required sections

The build fails if any of these is missing from the table above.

- `src/brightness_c.c` — BRIGHTNESS_FUNCTION
- `src/brightness_avx2.asm` — prologue and loop
- `src/brightness_avx2.asm` — combine
- `src/brightness_avx2.asm` — tail
- `src/damage_c.c` — first square pass
- `src/damage_c.c` — second square pass
- `src/damage_avx2.asm` — prologue
- `src/damage_avx2.asm` — pass 1
- `src/damage_avx2.asm` — pass 2
- `src/damage_avx2.asm` — epilogue
- `src/damage_driver.c` — damage_avx2 wrapper
- `src/damage_driver.c` — selftest
- `src/damage_driver.c` — run_pair
- `src/time_damage.c` — walk and run_once
- `src/time_kernel.c` — sum_every_pair
- `src/time_kernel.c` — report_kernel
- `src/list_cuts.c` — mark_cut
- `src/list_cuts.c` — main comparison loop
- `clips/build_clips.py` — encode
- `clips/run_system.py` — choose
- `clips/run_scenecut_on.py` — encode_default
- `clips/damage_map.py` — compile_damage
- `clips/analyze_qoe.py` — below_runs

## Findings

The video result is not a source function. `15_Findings_and_Why_They_Matter.pptx` reads it from `clips/decisions.csv`, `clips/decisions_scenecut.csv`, `clips/damage/contrast.csv`, `clips/damage/summary.csv`, and `clips/analysis/below90.csv`. A slide names the sheet the number came from.
