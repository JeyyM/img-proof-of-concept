# Start here

This folder is a course for the AVX2 screen-clip repository beside it.
It explains the source that finds a page, the source that describes a compressed square, and the source that chooses one CRF.
Module 15 states what the comparison sheets show, what the words mean, and why those results matter.
It does not replace `clips/decisions.csv`, `clips/timing.csv`, or the paper.

Study the presentations in the order below. Read module 15 after module 13 and before the oral in module 14.
Each one names the module that should come first.
A later module is understandable on its own only after that prerequisite.

## Order

1. `01_Project_Overview.pptx`
   - Teaches: The question, the three builds, and what AVX2 does not speed up.
   - Difficulty: Beginner.
   - Prerequisite: None. This is the first module.
   - Source map: The course map. No single loop yet.

2. `02_Repository_Map.pptx`
   - Teaches: Which folder owns pictures, kernels, experiments, and charts.
   - Difficulty: Beginner.
   - Prerequisite: 01_Project_Overview.pptx
   - Source map: `src/*.c`, `src/*.asm`, `clips/*.py`, `images/`, `reports/`.

3. `03_How_a_Clip_Is_Built.pptx`
   - Teaches: How two stills become a 900-frame lossless clip, and why that encode is slow.
   - Difficulty: Intermediate.
   - Prerequisite: 02_Repository_Map.pptx
   - Source map: `clips/build_clips.py`.

4. `04_Finding_the_Page.pptx`
   - Teaches: The cut line, a run, and the pipe from FFmpeg into list_cuts.exe.
   - Difficulty: Intermediate.
   - Prerequisite: 03_How_a_Clip_Is_Built.pptx
   - Source map: `src/list_cuts.c`, `src/publish_cuts.py`.

5. `05_Sequential_Brightness_Sum.pptx`
   - Teaches: The one-pixel absolute-difference loop and the two compile names.
   - Difficulty: Intermediate.
   - Prerequisite: 04_Finding_the_Page.pptx
   - Source map: `src/brightness_c.c`, compile lines in `src/time_table.py`.

6. `06_AVX2_Fundamentals.pptx`
   - Teaches: YMM and XMM registers, Windows x64 arguments, and vpsadbw.
   - Difficulty: Intermediate.
   - Prerequisite: 05_Sequential_Brightness_Sum.pptx
   - Source map: Concepts used by both assembly files.

7. `07_AVX2_Frame_Difference.pptx`
   - Teaches: brightness_avx2.asm from the 32-pixel loop through the tail.
   - Difficulty: Advanced.
   - Prerequisite: 06_AVX2_Fundamentals.pptx
   - Source map: `src/brightness_avx2.asm`.

8. `08_Three_Builds_and_the_Clock.pptx`
   - Teaches: Compile flags, the agreement check, and the median clock.
   - Difficulty: Advanced.
   - Prerequisite: 07_AVX2_Frame_Difference.pptx
   - Source map: `src/time_kernel.c`, `src/time_table.py`.

9. `09_Sequential_Local_Contrast.pptx`
   - Teaches: 16 by 16 squares, the truncated mean, and contrast drop.
   - Difficulty: Intermediate.
   - Prerequisite: 08_Three_Builds_and_the_Clock.pptx
   - Source map: `src/damage_c.c`.

10. `10_AVX2_Local_Contrast.pptx`
   - Teaches: damage_block_avx2, including the fifth stack argument.
   - Difficulty: Advanced.
   - Prerequisite: 09_Sequential_Local_Contrast.pptx
   - Source map: `src/damage_avx2.asm`, the wrapper in `src/damage_driver.c`.

11. `11_Agreement_Selftest_and_Damage_Clock.pptx`
   - Teaches: The known-answer square, memcmp, and the damage clock.
   - Difficulty: Advanced.
   - Prerequisite: 10_AVX2_Local_Contrast.pptx
   - Source map: `src/damage_driver.c`, `src/time_damage.c`, `clips/damage_map.py`.

12. `12_Choosing_One_CRF.pptx`
   - Teaches: The five eight-frame votes, choose(), and scene-cut on versus off.
   - Difficulty: Advanced.
   - Prerequisite: 11_Agreement_Selftest_and_Damage_Clock.pptx
   - Source map: `clips/run_system.py`, `clips/run_scenecut_on.py`.

13. `13_Readings_Charts_and_Limits.pptx`
   - Teaches: What the later sheets and charts may say, and the limits of the measurement.
   - Difficulty: Intermediate.
   - Prerequisite: 12_Choosing_One_CRF.pptx
   - Source map: `clips/analyze_qoe.py`, `clips/present_pages.py`, `clips/make_charts.py`.

14. `15_Findings_and_Why_They_Matter.pptx`
   - Teaches: The comparison-clip findings, the words those numbers use, and why each result matters.
   - Difficulty: Intermediate.
   - Prerequisite: 13_Readings_Charts_and_Limits.pptx
   - Source map: `clips/decisions.csv`, `clips/decisions_scenecut.csv`, `clips/damage/contrast.csv`, `clips/damage/summary.csv`, `clips/analysis/below90.csv`.

15. `14_Technical_Defense.pptx`
   - Teaches: A one-minute account and the lines a panel can ask you to open.
   - Difficulty: Advanced.
   - Prerequisite: 15_Findings_and_Why_They_Matter.pptx
   - Source map: The files already cited. Plus `DEFENSE_QUESTIONS.md`.

## Also in this folder

- `CODE_COVERAGE_CHECKLIST.md` maps source sections to slides.
- `TECHNICAL_AUDIT.md` records places where a comment is looser than the code.
- `DEFENSE_QUESTIONS.md` is the oral practice list.

## Live timing sheet

As of the timing.csv read while building this course: 36 clips. Mean of medians: Ordinary C 1.263 s, Optimized C 0.528 s, Handwritten AVX2 0.107 s. Mean of per-clip speedups against Ordinary C: Optimized C 2.39×, Handwritten AVX2 11.92×. Recompute from the sheet if the sheet changes. Do not replace the sheet with this sentence.
