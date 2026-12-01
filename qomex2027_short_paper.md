# A Twenty-Frame Screen Page Between Eight Samples

## Abstract

A thirty-second screen clip can hide a twenty-frame page between eight frames taken at an even interval. This paper measures what that miss does to one x264 constant-rate-factor (CRF) setting, and what it costs to repair only the page. On 22 clips with a simple opening, the CRF accepted by the eight even frames leaves the ninth-worst frame of the file at a mean VMAF of 83.42, which is 6.75 below a target of 90. A CRF chosen from eight frames on the page clears the target on every one of those clips, at a larger size. Using the page CRF only on the detected page, and the harsher CRF on the rest, also clears the target on all 22 clips. That zoned file is 4.8 percent smaller than staying at the page CRF for all 900 frames. A 95 percent bootstrap interval for the saving is 2.5 to 7.5 percent. On 12 clips whose opening is already busier, the zoned file still clears the target, and the size difference from the gentler file is not distinguishable from zero. The claim stops at these clips. They are scripted stills with hard cuts, and no other screen recordings were scored. VMAF 90 is the rule used here. It is not a reading test. The zoned scores are three segment scores placed back in order, not a VMAF pass on the joined file.

## 1. Introduction

Screen material is often easy to compress, until a short page appears: a slide, a table, or a paragraph. In the clips studied here that page lasts 20 frames, two-thirds of a second, inside a clip of 900 frames. A single CRF is then chosen for the whole file. The cheap way to choose it is to score a few frames spread through the clip and keep the strongest compression whose sample still meets a quality target.

Eight frames placed at an even interval through 900 frames leave gaps wider than 20 frames, so a page of that length can sit entirely between them. On 32 of these 36 clips it does. The sample then describes the opening. Where that sample accepts a harsher CRF than the page does, the strong file is the one that pays for the miss. Scoring the file by its average hides the same page, because 20 bad frames are a small share of 900.

This paper keeps both facts in the measurement. The sample that chooses the CRF is separate from the score of the finished file. The file score is the ninth-worst of all 900 frames, so a 20-frame dip can still appear in the result. Two single-CRF files are compared with a third file that uses the gentler CRF only on the page the even sample missed.

### 1.1 Questions and hypotheses

Three statements were fixed before the means were read. Section 4 answers each one.

H1. Where the even sample and the page sample accept different CRFs, the strong file's ninth-worst VMAF is below 90.

H2. On every clip that has both CRFs, the zoned file's ninth-worst VMAF is at least 90, as is the lighter file's.

H3. On simple openings the zoned file is smaller than the lighter file, and a 95 percent interval for that saving excludes zero. On busier openings the saving is smaller, and that interval is not expected to exclude zero.

## 2. Related work

VMAF compares a compressed frame with the original and returns one full-reference score per frame [1]. A mean of those scores can sit on the easy frames while a short interval is already poor. The file score used here is a low rank of the same per-frame scores, not a second model.

Choosing a CRF so that a video meets a quality target is an existing problem. Micó-Enguídanos et al. estimate a CRF per title and per segment with a neural network, so that each piece meets a chosen quality [2]. The present study does not train a model and does not search for a new CRF inside each zone. It reuses two CRFs that a fixed eight-frame rule has already accepted, and it asks what those two numbers do to one short page.

Li, Yu, and Wang change the compressor so that sharp text and a sudden page are treated more carefully than the rest of a screen video [3]. The compressor here is left as released. x264 is used at preset medium. The only change is which CRF is applied on the page and which CRF is applied off it.

Finding a hard cut from the brightness difference between one frame and the next is a standard first step [4], [5]. A fade is harder, and these clips have no fade. The cut finder is used only to locate the page. It is not offered as a new detector.

## 3. Method

### 3.1 Clips

Each clip is 1920 by 1080, 30 frames per second, and 900 frames. It holds one still screen picture, cuts to one dense page for exactly 20 frames, and cuts back. There is no fade and no motion inside either picture. Thirty-six clips were built. Twenty-four pair a simple opening with a dense page. Twelve pair a busier opening with a dense page. The start of the page was drawn once from a fixed seed, between 20 and 80 percent of the clip, and written down before the eight even frames were numbered. Two of the simple-opening clips have no CRF that the even sample will accept. They are left out of the simple-opening means, which therefore use 22 clips. All 12 busier openings have both CRFs.

### 3.2 Two ways to choose one CRF

A CRF may be kept only when the worst of its own eight frames scores at least 90 on VMAF. The rule keeps the highest CRF that passes. The eight frames are used in two sets.

- Even frames. The centers are frames 56, 168, 281, 393, 506, 618, 731, and 843. A 20-frame page can fit between two centers. On these 36 clips, 32 pages contain none of the eight. Four contain one: clip 19 contains frame 393, clips 24 and 26 contain frame 281, and clip 28 contains frame 506, which is the first frame of that page.
- Page frames. Eight frames starting eight frames after the detected cut onto the page, so the sample sits on the new picture rather than on the cut itself.

The search encodes CRF 28, 32, 36, 40, and 44 first. If 32 still passes and 36 misses, the integers 33, 34, and 35 are encoded, and the same fill is done for both samples. The kept CRF is the highest encoded value whose worst sample frame is still at least 90. Each whole-file encode is libx264, preset medium, 4:2:0, with `-g 999 -keyint_min 999 -sc_threshold 0`.

The even sample produces the harsher CRF. The page sample produces the gentler CRF. On five of the 22 simple openings, and on one of the 12 busier openings, the two rules accept the same CRF.

### 3.3 Three files

The strong file uses the harsher CRF for all 900 frames. The lighter file uses the gentler CRF for all 900 frames. The zoned file uses the gentler CRF on the detected page and the harsher CRF before the page and after it. The three pieces are encoded separately and joined. The CRF search is not repeated inside the zone. Where the two CRFs are equal, the zoned file is that one file.

### 3.4 How a finished file is scored

Every frame of a file is scored with VMAF against the original clip. The 900 scores are sorted from worst to best. The ninth-worst is the file score. For a clip of this length that rank is the first percentile, which a 20-frame page can reach and an average cannot. The shortfall is the amount by which the ninth-worst sits below 90, and it is zero when the score is 90 or higher. File size is reported beside the shortfall.

For the strong file and the lighter file, VMAF is one pass over the whole encode. For the zoned file, each piece is scored against the same frames of the lossless clip, and the three score lists are placed back in time order before the ninth-worst is taken. That joined list is the reported zone score. A VMAF pass on the joined bitstream is not the result. The join is a stream copy, and a copy can leave an extra frame or a shared timestamp at the boundary. Libvmaf then scores that boundary near 0 even when the pictures on either side are intact. Eight joined-file logs were written as a check. Four of them contain a score below 1, and two of those contain 901 scores rather than 900, so those logs are not a substitute for the segment scores.

The size interval is a paired bootstrap of the clips in the row. Each draw resamples those clips with replacement, takes the mean of their zone-to-lighter size ratios, and the saving is one minus that ratio. There are 10,000 draws. The generator is Python's random.Random with seed 20261010. After the draws are sorted, the interval is draw 251 and draw 9750, counting from 1. The same procedure is used for the busier openings, with their own 12 ratios.

The cut used to place the zone is the first frame at which the mean absolute difference of luma exceeds 2, on 8-bit pixels. On these clips that detector returns the planted page boundaries.

## 4. Results

Table I gives the means. On the simple openings the strong file averages 83.42, a shortfall of 6.75, at 164 KB. The lighter file averages 90.62, shortfall 0, at 200 KB. The zoned file averages 90.73, shortfall 0, at 190 KB.

The strong file is below 90 on all 17 simple openings where the two CRFs differ. The five clips where the CRFs already match are at or above 90, and the zone does not change them. The lighter file and the zoned file are at or above 90 on all 22 clips. The lowest zoned ninth-worst in this set is 90.06.

The zoned file is smaller than the lighter file on 15 of the 22 clips, the same size on the 5 clips that share a CRF, and larger on 2 clips, by 2.0 and 3.5 percent. The mean of the per-clip size ratios is 0.952, which is a 4.8 percent saving against the lighter file. A 95 percent interval from 10,000 bootstrap resamples of those 22 ratios is 2.5 to 7.5 percent. The interval lies above zero. Against the strong file the zoned file is 16.9 percent larger, with an interval of 11.3 to 23.1 percent. The mean gain in ninth-worst VMAF from the strong file to the zoned file is 7.31, with an interval of 5.01 to 9.71.

On the busier openings the strong file averages 86.88, a shortfall of 3.15, at 229 KB. It is below 90 on 11 of the 12 clips. The lighter file averages 90.55 at 257 KB, and the zoned file averages 90.66 at 248 KB. Both clear 90 on all 12 clips. The mean size ratio of zoned to lighter is a 3.6 percent saving, but the bootstrap interval is -1.0 to 8.4 percent and includes zero. The quality gap from the strong file does not: the shortfall shrinks by 3.15 on average, with an interval of 1.7 to 4.8.

Clip 01 is one simple opening in the table, not a special case in the rule. Its page is frames 538 to 557, and none of the eight centers fall inside it. The even frames accept CRF 36. The ninth-worst frame of that file scores 81.89 and lies on the page. The eight frames that accepted CRF 36 were at or above 90.

Every clip is in `qomex2027_per_clip.csv`: the page interval, which even centers fall inside it, the two CRFs, and the ninth-worst, shortfall, and size of each file. Of the 34 zoned files, the ninth-worst frame lies on the page in 22 and outside it in 12. Those 12 still clear 90. The sheet is the per-clip record. Table I is only the means.

**Table I. Mean ninth-worst VMAF, shortfall below 90, and file size.**

| Opening | n | File | Ninth-worst | Shortfall | Size (KB) |
|---|---:|---|---:|---:|---:|
| Simple | 22 | Strong | 83.42 | 6.75 | 164 |
| Simple | 22 | Lighter | 90.62 | 0 | 200 |
| Simple | 22 | Zoned | 90.73 | 0 | 190 |
| Busier | 12 | Strong | 86.88 | 3.15 | 229 |
| Busier | 12 | Lighter | 90.55 | 0 | 257 |
| Busier | 12 | Zoned | 90.66 | 0 | 248 |

Sizes are means of the files, rounded to the nearest KB. The 4.8 and 3.6 percent figures in the text are means of the per-clip ratios, not the ratio of these two rounded means.

H1 holds where it can be tested. All 17 simple openings with two different CRFs, and all 11 busier openings with two different CRFs, have a strong file below 90. The five simple openings and the one busier opening that share a CRF are not tests of H1. Those strong files are already at or above 90.

H2 holds. The lighter file and the zoned file are at or above 90 on all 22 simple openings and all 12 busier openings. The lowest zoned score is 90.06 on the simple set and 90.09 on the busier set.

H3 holds on the simple openings and not as a size result on the busier ones. The simple-opening interval, 2.5 to 7.5 percent, excludes zero. The busier interval, -1.0 to 8.4 percent, includes zero. The busier set still meets H2.

## 5. Discussion

The even sample and the file score answer different questions, and on these clips they disagree. The sample can pass a target of 90 while the ninth-worst frame of the same file does not, because the page fits between the samples. Using the page CRF for every frame removes that shortfall and spends the gentler setting on the opening as well. Restricting it to the page removes the shortfall at a smaller size when the opening is simple. When the opening is already busier, the same zone still clears the target, and the size saving is too small, on 12 clips, to separate from zero.

Several limits bound that statement. The findings are about these 36 constructed clips and no others. They are still pictures and hard cuts, built so that a 20-frame page can fall between eight fixed centers. Ordinary screen recordings, motion, and fades were not scored, so the results do not say what those recordings would do. One encoder and one preset were used, with scene-cut detection off, so the result is not a comparison against x264 left at its defaults. The zoned score joins three segment passes. It does not include a VMAF pass on the joined bitstream, and a join can add its own boundary. No viewer was asked whether the page can be read. VMAF 90 is the acceptance line of the CRF rule. A frame at 90, and a ninth-worst at 90, can still be a poor page.

The size intervals are paired bootstraps of the clips in hand. They are not a sample of screen video at large. Five simple openings and one busier opening never ask the zone to do anything, because both rules already agree. Two simple openings come out slightly larger when zoned, and they still clear 90.

What the measurements support is narrow. On this constructed miss, eight even frames choose a CRF the finished file does not live up to, a single gentler CRF repairs the ninth-worst score by staying gentle everywhere, and a zone that spends the gentler CRF only on the detected page repairs it too. The byte saving is reliable here for the simple openings. It is not reliable here for the busier ones.

## References

[1] Z. Li, A. Aaron, I. Katsavounidis, A. Moorthy, and M. Manoharan, "Toward a practical perceptual video quality metric," Netflix Technology Blog, Jun. 2016.

[2] F. Micó-Enguídanos, W. Moina-Rivera, J. Gutiérrez-Aguado, and M. Garcia-Pineda, "Per-title and per-segment CRF estimation using DNNs for quality-based video coding," Expert Systems with Applications, vol. 227, art. 120289, 2023.

[3] J. Li, L. Yu, and H. Wang, "Perceptual redundancy model for compression of screen content videos," IET Image Processing, vol. 16, pp. 1724-1741, 2022.

[4] S.-C. Chen, M.-L. Shyu, W. Liao, and C. Zhang, "Scene change detection by audio and video clues," in Proc. IEEE Int. Conf. Multimedia and Expo, 2002.

[5] A. F. Smeaton, P. Over, and A. R. Doherty, "Video shot boundary detection: Seven years of TRECVid activity," Computer Vision and Image Understanding, vol. 114, no. 4, pp. 411-418, 2010.
