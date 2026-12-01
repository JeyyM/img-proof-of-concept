# Final report

Juan Miguel Miranda, Jean Khladyn Stefanie Abarquez, and Kimberly Klaire Gamboa.

Advanced Computer Architecture, Integrating Project. 1st Term, 2026-2027.

1 December 2026.

## 1. Introduction and project objectives

A screen recording may show a simple picture for most of its length and then a short dense page: a slide, a table, or a paragraph. When the compression setting is chosen from only a few frames, those frames can miss that page. A setting that passes on the sample can then be rough at the moment that matters.

The course work is the comparison that finds the page, written three ways and timed. Two image comparisons were built. Each one exists as ordinary C, the same C with the compiler allowed to speed it up, and AVX2. A time is kept only after the three builds agree. The cuts from the first comparison are then used in a compression experiment. x264 does the encoding. The speedups below are the image comparisons only. They are not encoding speedups.

## 2. From the proposal to this report

The proposal was the brightness comparison, three ways, and one strength for the whole file. Frames spread through the clip were the comparison. Frames taken after a detected change were the other choice. The clock would cover the comparison only, the runs would be repeated, and the reported time would be the middle one.

At the 9 November midpoint the three brightness builds were done and checked on 18 clips. Twelve pair a simple picture with the dense page. Six pair a busier picture with the page. The three builds agreed on every clip: 899 frame pairs, 0 mismatches, and the same cut frames. The mean of the eighteen median times was 1.265 s, 0.528 s, and 0.104 s. Optimized C was 2.40 times ordinary C. AVX2 was 12.35 times ordinary C and 5.15 times optimized C. A first round of compressed files existed. The file result was left for the next half. A second AVX2 comparison, and more than one strength in one file, were not yet commitments.

This report is that next half. The clip set is 36. The contrast grid is the second comparison. The result file is zoned: harsh on the easy picture, lighter only on the page, then harsh again.

| | Proposal | Midpoint, 9 November | This report |
|---|---|---|---|
| Clips | One clip for the Week 10 demo | 18 clips | 36 clips |
| Parallel work | The brightness sum, three ways | The brightness sum, measured | The brightness sum, and a contrast grid, each in three builds |
| What chooses the strength | Frames after the change, against frames spread through the clip | Left for the next half | Eight spread frames, and eight frames on the page |
| The file | One strength for all 900 frames | One strength, recorded early and not yet the result | A zoned file: harsh, then lighter on the page, then harsh again |
| The score | A score of the whole clip that can still see the page | Named, not yet the result table | The ninth-worst of 900 frames, and the shortfall below 90 |

## 3. Experimental design

### 3.1 The clips

Each clip is 1920 by 1080, 30 frames per second, and 900 frames. It opens on a still picture, cuts to a dense page for 20 frames, and cuts back. There is no fade, no scrolling, and no camera motion. The lossless clip is the reference for the scores. The start of the page was drawn from a fixed seed and written down before the eight even frames were numbered. The page finder is not given that start. It sees the frames.

Clips 01-12 and 19-30 open on a simple picture. Clips 13-18 and 31-36 open on a busier picture. The second group asks whether the result still holds when the opening is already harder.

### 3.2 Finding the page

The page finder adds the absolute difference in brightness for every pixel of one frame and the next. One frame is 2,073,600 pixels. One clip is 899 pairs. A quiet pair stays small. A cut jumps.

The same sum is three builds. Ordinary C is compiled with the vectorizer off, so the loop stays one pixel at a time. Optimized C is the same source with AVX2 and the vectorizer on. AVX2 uses `vpsadbw` and handles 32 pixels at a time, with a short ordinary tail when the width is not a multiple of 32. On these frames the width divides evenly, so the tail does not run. The three builds are checked against each other before a time is kept.

### 3.3 Two samples and the zoned file

The strength is a CRF in x264. A higher CRF makes a smaller, rougher file. The search tries 28, 32, 36, 40, and 44 first. A setting passes when the worst of its eight frames is still at least 90 on VMAF. If one of those settings passes and the next one fails, the search tries the numbers in between. If 32 passes and 36 fails, it then tries 33, 34, and 35. The highest setting that still passes is the one that is kept.

One set of eight frames is spread through the 900 frames. A 20-frame page fits in the gaps, so those frames can miss the page and accept a harsh strength. The other set sits on the page found by the brightness sum, and it accepts a lighter strength.

Three files are built from those two choices. The strong file uses the harsh strength for all 900 frames. The lighter file uses the lighter strength for all 900 frames. The zoned file uses the lighter strength only on the page, and the harsh strength before it and after it. The three pieces are encoded separately and joined. The search is not run again inside the zone.

### 3.4 How a finished file is scored

The eight frames chose the strength. The finished file is scored apart from them. The 900 scores are sorted from worst to best, and the ninth-worst is the file's score. For a clip of this length that rank is about the first percentile, so a 20-frame dip can still appear. The shortfall is how far that score sits below 90, and it is zero when the score is 90 or higher. A shortfall of zero means the ninth-worst cleared the line. It does not mean every frame did. File size is read beside the shortfall. VMAF 90 is the rule's target. It is not a claim that a person can read the page.

For the strong file and the lighter file, VMAF is one pass over that whole encode. For the zoned file, each of the three pieces is scored against the matching original frames, and the three score lists are placed back in order before the ninth-worst is taken. A VMAF pass on the joined file is not the result. The join is a stream copy, and a copy can leave an extra frame at the boundary. That boundary then scores near 0 even when the pictures on either side are intact.

### 3.5 The contrast grid

The second comparison splits a frame into non-overlapping 16 by 16 squares. The bottom rows that do not fill a square are left out. Each square has an average, and a spread: the sum of absolute deviations from that average, across 256 pixels. The drop is the original spread minus the compressed spread. A drop near zero means the square kept its contrast. The drop does not choose the CRF, and it is not a reading score.

The same three builds compute the grids. The AVX2 loop is 16 pixels wide, because one row of a square is 16 pixels, and it uses 128-bit registers. A time is kept only after the three grids agree.

## 4. Testing

The machine is an AMD Ryzen 9 5900HS with 16 GB of memory, 64-bit Windows 10, and AVX2. The compiler is GCC. The assembly is NASM. Video work uses FFmpeg, with x264 for compression and VMAF for the frame scores.

On all 36 clips the brightness builds agree: 899 pairs, 2,073,600 pixels, 0 mismatches, and the same cut frames. The contrast clock returns before it times a clip if the three grids disagree. The saved contrast clock has a time for all 36 clips.

The clock starts after the frames are in memory. Each build is warmed up once and then run five times. The table keeps the middle run. The reported time is the mean of those medians. The reported speedup is the mean of the per-clip ratios, not the ratio of the two mean times. Decoding, encoding, and VMAF stay outside both clocks.

The two clocks are different workloads. The brightness clock sums 899 frame pairs. The contrast clock scores two frames per clip, the opening and the page.

## 5. Results

### 5.1 The brightness clock

| Build | Mean time | Against ordinary C | Against optimized C |
|---|---:|---:|---:|
| Ordinary C | 1.263 s | 1.00x | - |
| Optimized C | 0.528 s | 2.39x (2.34-2.41) | 1.00x |
| AVX2 | 0.107 s | 11.92x (9.40-13.46) | 4.98x (3.95-5.59) |

AVX2 is 11.92 times ordinary C and 4.98 times optimized C on this sum. The compiler already removes a large part of the time. The midpoint, on the first 18 clips, was 1.265 s, 0.528 s, and 0.104 s. The larger set does not change the order.

### 5.2 The contrast grid

| Build | Mean time | Against ordinary C | Against optimized C |
|---|---:|---:|---:|
| Ordinary C | 8.66 ms | 1.00x | - |
| Optimized C | 2.42 ms | 3.59x (2.94-3.85) | 1.00x |
| AVX2 | 1.49 ms | 5.84x (4.65-6.58) | 1.63x (1.33-1.93) |

AVX2 is 5.84 times ordinary C on this grid. The speedup is smaller than the brightness speedup because each square also builds the average and the spread, and the loop is 16 pixels wide rather than 32. The two clocks are not divided into each other.

On the harsher file, the mean drop is:

| Picture | Clips | Mean drop |
|---|---:|---:|
| Simple openings | 22 | 15.06 |
| Medium openings | 12 | 51.71 |
| Dense pages | 34 | 113.68 |

The page loses more of its contrast than the opening does. A busier opening loses more than a simple one. The unit is the summed absolute deviation across one 16 by 16 square.

### 5.3 Simple openings

The means use 22 simple openings.

| File | Ninth-worst | Shortfall below 90 | Size |
|---|---:|---:|---:|
| Strong | 83.42 | 6.75 | 164 KB |
| Lighter | 90.62 | 0 | 200 KB |
| Zoned | 90.73 | 0 | 190 KB |

The strong file is the smallest, and its score sits below 90. The lighter file clears 90 by staying light for every frame. The zoned file also clears 90, and it is 4.8 percent smaller than the lighter file. That percentage is the mean of the per-clip size ratios. It is not the ratio of the 190 KB and 200 KB labels. The zoned file is larger than the strong file. The smaller strong file is the one that misses the page.

### 5.4 Medium openings

The means use all 12 busier openings.

| File | Ninth-worst | Shortfall below 90 | Size |
|---|---:|---:|---:|
| Strong | 86.88 | 3.15 | 229 KB |
| Lighter | 90.55 | 0 | 257 KB |
| Zoned | 90.66 | 0 | 248 KB |

The zoned file still clears 90. It is 8.2 percent larger than the strong file and 3.6 percent smaller than the lighter file. Those percentages are means of the per-clip ratios. The saving is smaller because the opening itself is already harder.

### 5.5 Clip 01

The page is frames 538 to 557. None of the eight spread frames land on it. They accept CRF 36, and that strength is kept for all 900 frames. The ninth-worst of that file is 81.89, and it lies on the page. The eight frames that chose the strength had cleared 90.

## 6. What the results support, and where they stop

AVX2 is faster than ordinary C on both comparisons, and faster than the compiler build as well, after the three builds have been shown to agree. The brightness sum is 11.92 times ordinary C. The contrast grid is 5.84 times ordinary C. Those are separate clocks.

On these clips, eight spread frames can accept a harsh strength and miss the page. One strength then has to live with that choice for all 900 frames. The lighter file saves the page by staying light the whole time. The zoned file spends the gentler strength only on the page, then goes harsh again. On both openings it clears 90. On the simple openings it is 4.8 percent smaller than staying light. On the medium openings the saving is 3.6 percent, because the opening is already harder.

The clips are still pictures and hard cuts, with a page held for 20 frames. They are not ordinary screen recordings, and they do not say how often this miss happens outside this set. The page sample is aimed at the page, so it is the comparison that shows the cost of the even sample. It is not a survey of every way to choose a strength. No one was asked to read the page. VMAF 90 and the contrast drop are not reading scores. The speedups are the image comparisons after the frames are in memory. They are not the time to encode the file.

## 7. Conclusion

The course comparison is done twice. AVX2 agrees with ordinary C and with optimized C, and it is 11.92 times ordinary C on the brightness sum and 5.84 times ordinary C on the contrast grid. The compiler build sits between them on both clocks.

The file the cuts are used for is the zoned one. Spread frames can miss the short page and keep a harsh strength for all 900 frames. The zoned file keeps the gentler strength on that page only. On the simple openings and on the medium openings, its ninth-worst clears 90, and it is smaller than staying light for the whole file.

Source: https://github.com/JeyyM/CSC612M-Paper
