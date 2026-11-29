# Defense questions

Answer out loud. Name the file before the number. If the number lives in a sheet, open the sheet.

## The project

1. What can eight evenly spaced frames do to a 20-frame page, and why is that possible on a 900-frame clip?
2. What does one CRF mean in this repository? Which function refuses to give the page a second CRF?
3. Why is VMAF 90 not evidence that a person can read the page?

## The brightness sum

4. Walk one pixel through `brightness_c.c`. Why is the subtraction done in `int`?
5. What do the three build names mean, and which compiler flags separate Ordinary C from Optimized C?
6. In `brightness_avx2.asm`, what does `and r9, -32` drop, and what finishes those pixels?
7. Why does a 1920 by 1080 frame not use the tail?
8. What does `vpsadbw` return: 32 differences, or partial sums of groups of eight?
9. Why is `vzeroupper` in the function if it does not change `rax`?

## Finding the page

10. Write the cut line for 1920 by 1080. Which variable in `list_cuts.c` holds it?
11. Why does `mark_cut` store only the first frame of a run?
12. What is printed, and what is returned, when the three sums disagree?

## The clock

13. What work is inside `QueryPerformanceCounter`, and what work is deliberately outside it?
14. Why five passes and a median, and why a warmup before them?
15. Why must a speedup be the mean of per-clip ratios?

## Local contrast

16. How many squares does a 1920 by 1080 frame produce, and which pixels are left out?
17. Why does the C function walk each square twice?
18. What happens to contrast drop if every pixel in the square increases by the same amount?
19. Why does `damage_block_avx2` load XMM registers rather than YMM registers?
20. After five pushes, where is the pointer for `contrast_drop`?
21. State the self-test values for square 0 and square 1, and why square 0's drop is zero.

## The CRF rule

22. What is the difference between the eight-frame vote and the 9th-worst frame?
23. CRF 36 passes and CRF 37 fails. Which file is kept, and which line of `choose` says so?
24. Which three encoder flags does the scene-cut-off encode add, and which function omits them?
25. What does a blank `spread_crf` mean for clips 22 and 28?

## Limits

26. Why will a new AVX2 loop in `src/` not make `build_clips.py` faster?
27. The header of `run_system.py` says the CRF maximizes VMAF. What does the code do instead?
28. What would you open if a panel asked for today's mean kernel time?

## The findings

29. Which column of `clips/decisions.csv` is the even-frame shortfall, and which two comparison clips are blank there?
30. State the scene-cut-off comparison shortfall, then the mean that sets aside the three pages an even frame landed inside. Name those three clips.
31. What did the settled files show about the page, and what did their size show about the even-frame sample?
32. Scene-cut on lowers the even-frame shortfall. How many of the 22 files are still below 90?
33. Which comparison clip has a lower page contrast drop than its opening, and which sheet holds that pair?
