# Clips for img-proof-of-concept

These 36 files are the lossless reference clips. They are `01.mkv` through `36.mkv`.

The GitHub repository does not contain them. Its `.gitignore` skips every `.mkv` and `.mp4`.

Repository: https://github.com/JeyyM/img-proof-of-concept

## Where they go

Clone the repository, then copy these 36 files into its `clips` folder, beside `log.csv` and `build_clips.py`.

Leave the names as they are. These scripts open them by that name:

- `clips/build_clips.py`
- `clips/run_system.py`
- `clips/run_scenecut_on.py`
- `clips/damage_map.py`
- `clips/analyze_qoe.py`
- `clips/present_pages.py`

`log.csv` in the repository already marks each clip as built. When the matching `.mkv` is present, `build_clips.py` keeps that clip and does not encode it again.

## The other video files

The compressed CRF files are also absent from the repository. They live under `clips/work/`:

- `clips/work/01/encodes/crf28.mp4` and the other scene-cut-off encodes
- `clips/work/01/encodes_b/crf28.mp4` and the other scene-cut-on encodes

The same layout repeats for clips `02` through `36`. The score sheets in those folders are already in the repository, so the decision tables can be read without the `.mp4` files. A script that opens a compressed frame, including `damage_map.py`, needs the matching `.mp4`.

Raw frames (`*.raw`) and `src/build/damage_pairs.bin` are ignored as well. The scripts rebuild those.
