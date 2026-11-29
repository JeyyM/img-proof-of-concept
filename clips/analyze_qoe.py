"""Four readings of the files already encoded.

Opening-driven CRF and the below-90 run use the decision sheets and the
per-frame VMAF logs. Busy squares use the scene-cut-off contrast grids.
Scene-cut-on local contrast is the same square measure on encodes_b.

A square is busy when its original local contrast is at least 1024.
That is an average absolute deviation of 4 gray levels, fixed before the means.
"""

import csv
import json
from collections import defaultdict
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

import damage_map as dm

OUT = dm.CLIPS / "analysis"
BUSY = 1024
PAGE = 20


def load_csv(path):
    with Path(path).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def stem(path):
    return Path(path).stem


def page_of(row):
    start = int(row["cuts"].split()[0])
    return start, start + PAGE


def scores_of(clip, folder, crf):
    path = dm.CLIPS / "work" / clip / folder / f"crf{crf}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    scores = {int(row["frameNum"]): float(row["metrics"]["vmaf"]) for row in data["frames"]}
    missing = [frame for frame in range(900) if frame not in scores]
    if missing:
        raise SystemExit(f"{path} is missing frame {missing[0]}")
    return [scores[frame] for frame in range(900)]


def below_runs(scores):
    runs = []
    start = None
    for frame, score in enumerate(scores):
        if score < 90:
            if start is None:
                start = frame
        elif start is not None:
            runs.append((start, frame - 1))
            start = None
    if start is not None:
        runs.append((start, len(scores) - 1))
    return runs


def longest(runs):
    if not runs:
        return None
    return max(runs, key=lambda run: run[1] - run[0])


def block_contrast(gray):
    height = dm.BLOCKS_Y * 16
    width = dm.BLOCKS_X * 16
    view = gray[:height, :width].reshape(dm.BLOCKS_Y, 16, dm.BLOCKS_X, 16).swapaxes(1, 2)
    total = view.astype(np.int32).sum(axis=(2, 3))
    mean = total >> 8
    deviation = np.abs(view.astype(np.int16) - mean[:, :, None, None])
    return deviation.sum(axis=(2, 3)).astype(np.int32)


def mean_where(drop, mask):
    if not np.any(mask):
        return None, 0
    return float(drop[mask].mean()), int(mask.sum())


def load_gray(path):
    data = np.fromfile(path, dtype=np.uint8)
    if data.size != dm.WIDTH * dm.HEIGHT:
        raise SystemExit(f"{path} has {data.size} bytes")
    return data.reshape(dm.HEIGHT, dm.WIDTH)


def style(axis):
    axis.spines["top"].set_visible(False)
    axis.spines["right"].set_visible(False)
    axis.tick_params(labelsize=8)


def chart_openings(rows):
    comparison = [row for row in rows if row["group"] == "comparison"]
    order = []
    for row in comparison:
        if row["opening"] not in order:
            order.append(row["opening"])
    colors = [
        "#1f4b73", "#8c2f2f", "#5c6570", "#2f6b4f", "#8a6a2f", "#5b3d73",
        "#3d6f8a", "#a15c3a", "#6e6a4e", "#3f5c4a", "#7a4e62", "#4d5a73",
    ]
    fig, axis = plt.subplots(figsize=(10.4, 4.8))
    positions = []
    labels = []
    cursor = 0
    for opening, color in zip(order, colors):
        members = [
            row for row in comparison
            if row["opening"] == opening and row["spread_shortfall"] != ""
        ]
        if not members:
            continue
        for member in members:
            height = float(member["spread_shortfall"])
            axis.bar(cursor, height, color=color, width=0.8)
            axis.text(cursor, height + 0.25, f"CRF {member['spread_crf']}", ha="center", va="bottom", fontsize=7)
            positions.append(cursor)
            labels.append(f"{member['clip']}  {member['page']}")
            cursor += 1
        cursor += 0.85
    axis.set_xticks(positions)
    axis.set_xticklabels(labels, fontsize=7, rotation=40, ha="right")
    axis.set_ylabel("Shortfall below 90")
    scored = [row for row in comparison if row["spread_shortfall"] != ""]
    axis.set_ylim(0, max(float(row["spread_shortfall"]) for row in scored) + 3.2)
    style(axis)
    handles = [
        plt.Rectangle((0, 0), 1, 1, color=color, label=opening)
        for opening, color in zip(order, colors)
    ]
    axis.legend(handles=handles, frameon=False, fontsize=7, ncol=2, loc="upper left")
    fig.tight_layout()
    dest = OUT / "opening_shortfall.png"
    fig.savefig(dest, dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(dest)


def chart_runs(rows):
    off = sorted(
        [row for row in rows if row["group"] == "comparison" and row["rule"] == "spread" and row["setting"] == "off"],
        key=lambda row: int(row["clip"]),
    )
    on = {
        row["clip"]: row
        for row in rows
        if row["group"] == "comparison" and row["rule"] == "spread" and row["setting"] == "on"
    }
    labels = [row["clip"] for row in off]
    x = np.arange(len(labels))
    width = 0.38
    fig, axis = plt.subplots(figsize=(9.2, 3.9))
    def run_length(row):
        if row is None or row["longest"] == "":
            return 0
        return int(row["longest"])

    axis.bar(x - width / 2, [run_length(row) for row in off], width, color="#1f4b73", label="Scene-cut off")
    axis.bar(x + width / 2, [run_length(on.get(row["clip"])) for row in off], width, color="#8a6a2f", label="Scene-cut on")
    axis.axhline(20, color="#8c2f2f", linewidth=0.9)
    axis.set_xticks(x)
    axis.set_xticklabels(labels)
    axis.set_ylabel("Longest run of frames below 90")
    axis.set_xlabel("Comparison clip, even-frame file")
    axis.legend(frameon=False, fontsize=8)
    style(axis)
    fig.tight_layout()
    dest = OUT / "below90.png"
    fig.savefig(dest, dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(dest)


def chart_pairs(rows, key_open, key_page, ylabel, dest, title_note):
    rows = sorted(rows, key=lambda row: int(row["clip"]))
    labels = [row["clip"] for row in rows]
    x = np.arange(len(labels))
    width = 0.38
    fig, axis = plt.subplots(figsize=(9.4, 3.8))
    axis.bar(x - width / 2, [row[key_open] for row in rows], width, color="#b7bcc3", label="Opening")
    axis.bar(x + width / 2, [row[key_page] for row in rows], width, color="#1f4b73", label="Page")
    axis.set_xticks(x)
    axis.set_xticklabels(labels)
    axis.set_ylabel(ylabel)
    axis.set_xlabel(title_note)
    axis.legend(frameon=False, fontsize=8)
    style(axis)
    fig.tight_layout()
    fig.savefig(dest, dpi=140, bbox_inches="tight")
    plt.close(fig)
    print(dest)


def opening_rows(log, decisions):
    rows = []
    for decision in decisions:
        clip = decision["clip"]
        meta = log[clip]
        rows.append(
            {
                "clip": clip,
                "group": decision["group"],
                "opening": stem(meta["easy"]),
                "page": stem(meta["dense"]),
                "spread_crf": decision["spread_crf"],
                "spread_shortfall": decision["spread_shortfall"],
                "settled_crf": decision["settled_crf"],
                "settled_shortfall": decision["settled_shortfall"],
            }
        )
    return rows


def run_rows(log, decisions, setting, folder):
    found = []
    for decision in decisions:
        clip = decision["clip"]
        page_start, page_end = page_of(decision)
        for rule in ("spread", "settled"):
            crf = decision[f"{rule}_crf"]
            if crf == "":
                continue
            scores = scores_of(clip, folder, int(crf))
            runs = below_runs(scores)
            run = longest(runs)
            if run is None:
                start = end = length = ""
                inside = "none"
            else:
                start, end = run
                length = end - start + 1
                inside = "inside" if start >= page_start and end < page_end else "overlaps" if not (end < page_start or start >= page_end) else "outside"
            found.append(
                {
                    "clip": clip,
                    "group": decision["group"],
                    "setting": setting,
                    "rule": rule,
                    "crf": crf,
                    "page_start": page_start,
                    "page_end": page_end - 1,
                    "frames_below": sum(score < 90 for score in scores),
                    "runs": len(runs),
                    "longest": length,
                    "run_start": start,
                    "run_end": end,
                    "where": inside,
                }
            )
    return found


def busy_rows(decisions):
    rows = []
    frames = dm.OUT / "frames"
    grids = dm.OUT / "grids"
    for decision in decisions:
        clip = decision["clip"]
        record = {"clip": clip, "group": decision["group"]}
        for place in ("opening", "page"):
            raw_path = frames / f"{clip}_{place}.raw"
            drop_path = grids / f"{clip}_spaced_{place}_drop.bin"
            if not raw_path.exists() or not drop_path.exists():
                record[f"{place}_busy"] = ""
                record[f"{place}_count"] = ""
                record[f"{place}_all"] = ""
                continue
            contrast = block_contrast(load_gray(raw_path))
            drop = np.fromfile(drop_path, dtype="<i4").reshape(dm.BLOCKS_Y, dm.BLOCKS_X)
            value, count = mean_where(drop, contrast >= BUSY)
            record[f"{place}_busy"] = "" if value is None else f"{value:.2f}"
            record[f"{place}_count"] = count
            record[f"{place}_all"] = f"{float(drop.mean()):.2f}"
        rows.append(record)
    return rows


def scenecut_rows(decisions):
    dm.compile_damage()
    frames = OUT / "frames"
    grids = OUT / "grids"
    frames.mkdir(parents=True, exist_ok=True)
    grids.mkdir(parents=True, exist_ok=True)
    rows = []
    for decision in decisions:
        clip = decision["clip"]
        page = int(decision["settled_frames"].split()[0])
        record = {"clip": clip, "group": decision["group"], "spread_crf": decision["spread_crf"], "settled_crf": decision["settled_crf"]}
        for place, frame in (("opening", 0), ("page", page)):
            original = dm.OUT / "frames" / f"{clip}_{place}.raw"
            dm.gray_frame(dm.CLIPS / f"{clip}.mkv", frame, original)
        for rule, crf_key in (("spread", "spread_crf"), ("settled", "settled_crf")):
            if not decision[crf_key].strip():
                record[f"{rule}_opening"] = ""
                record[f"{rule}_page"] = ""
                continue
            crf = int(decision[crf_key])
            video = dm.CLIPS / "work" / clip / "encodes_b" / f"crf{crf}.mp4"
            for place, frame in (("opening", 0), ("page", page)):
                raw = frames / f"{clip}_{rule}_{place}.raw"
                dm.gray_frame(video, frame, raw)
                change, drop = dm.run_pair(dm.OUT / "frames" / f"{clip}_{place}.raw", raw, grids / f"{clip}_{rule}_{place}")
                record[f"{rule}_{place}"] = f"{float(drop.mean()):.2f}"
                del change
        rows.append(record)
        print(
            f"{clip} on opening {record['spread_opening'] or 'none'} page {record['spread_page'] or 'none'}",
            flush=True,
        )
    return rows


def write_table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(path)


def mean(values):
    values = list(values)
    return sum(values) / len(values)


def write_reading(openings, runs, busy, scenecut):
    comparison = [row for row in openings if row["group"] == "comparison"]
    by_opening = defaultdict(list)
    for row in comparison:
        by_opening[row["opening"]].append(row)
    lines = ["Opening-driven CRF. Even-frame file, scene-cut off, comparison clips."]
    for opening, members in by_opening.items():
        bits = []
        for row in members:
            if row["spread_shortfall"] == "":
                bits.append(f"clip {row['clip']} {row['page']} no file")
            else:
                bits.append(
                    f"clip {row['clip']} {row['page']} CRF {row['spread_crf']} "
                    f"shortfall {float(row['spread_shortfall']):.2f}"
                )
        lines.append(f"  {opening}: {', '.join(bits)}")
    lines.append("")
    lines.append("Longest run of frames below 90. Even-frame file, comparison clips.")
    for setting in ("off", "on"):
        chosen = [row for row in runs if row["group"] == "comparison" and row["rule"] == "spread" and row["setting"] == setting]
        inside = sum(row["where"] == "inside" for row in chosen)
        overlaps = sum(row["where"] == "overlaps" for row in chosen)
        lengths = [int(row["longest"]) for row in chosen if row["longest"] != ""]
        if lengths:
            lines.append(
                f"  scene-cut {setting}: mean length {mean(lengths):.2f}, "
                f"inside the page on {inside} of {len(chosen)}, overlaps the page on {overlaps}"
            )
        else:
            lines.append(f"  scene-cut {setting}: no even-frame file")
        for row in chosen:
            if row["longest"] == "" or row["frames_below"] == "":
                continue
            extra = int(row["frames_below"]) - int(row["longest"])
            if extra or row["where"] != "inside" or int(row["longest"]) != PAGE:
                n_frames = int(row["frames_below"])
                n_runs = int(row["runs"])
                lines.append(
                    f"    clip {row['clip']}: {n_frames} {'frame' if n_frames == 1 else 'frames'} "
                    f"in {n_runs} {'run' if n_runs == 1 else 'runs'}, "
                    f"longest {row['longest']} at {row['run_start']}-{row['run_end']} ({row['where']})"
                )
        settled = [row for row in runs if row["group"] == "comparison" and row["rule"] == "settled" and row["setting"] == setting]
        settled_frames = [int(row["frames_below"]) for row in settled]
        if settled_frames:
            lines.append(
                f"  settled file, scene-cut {setting}: frames below 90 from {min(settled_frames)} to {max(settled_frames)}"
            )
    lines.append("")
    lines.append(f"Busy squares, original local contrast at least {BUSY}. Even-frame file, scene-cut off.")
    for group in ("comparison", "boundary"):
        chosen = [row for row in busy if row["group"] == group]
        higher = sum(
            row["page_busy"] != "" and row["opening_busy"] != "" and float(row["page_busy"]) > float(row["opening_busy"])
            for row in chosen
        )
        lines.append(f"  {group}: page higher on {higher} of {len(chosen)}")
        for row in chosen:
            if row["page_busy"] == "" or row["opening_busy"] == "":
                continue
            if float(row["page_busy"]) <= float(row["opening_busy"]):
                lines.append(
                    f"    clip {row['clip']}: opening {row['opening_busy']} ({row['opening_count']} squares), "
                    f"page {row['page_busy']} ({row['page_count']} squares), "
                    f"all-square means {row['opening_all']} and {row['page_all']}"
                )
    lines.append("")
    lines.append("Scene-cut on, mean local-contrast drop, even-frame file.")
    for group in ("comparison", "boundary"):
        chosen = [
            row for row in scenecut
            if row["group"] == group and row["spread_opening"] and row["spread_page"]
        ]
        if not chosen:
            lines.append(f"  {group}: no even-frame file")
            continue
        higher = sum(float(row["spread_page"]) > float(row["spread_opening"]) for row in chosen)
        lines.append(
            f"  {group}: opening {mean(float(row['spread_opening']) for row in chosen):.1f}, "
            f"page {mean(float(row['spread_page']) for row in chosen):.1f}, "
            f"page higher on {higher} of {len(chosen)}"
        )
        for row in chosen:
            if float(row["spread_page"]) <= float(row["spread_opening"]):
                lines.append(
                    f"    clip {row['clip']}: opening {row['spread_opening']}, page {row['spread_page']}, CRF {row['spread_crf']}"
                )
    text = "\n".join(lines) + "\n"
    (OUT / "reading.txt").write_text(text, encoding="utf-8")
    print(text)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    log = {row["clip"]: row for row in load_csv(dm.CLIPS / "log.csv")}
    off = load_csv(dm.CLIPS / "decisions.csv")
    on = load_csv(dm.CLIPS / "decisions_scenecut.csv")
    openings = opening_rows(log, off)
    write_table(OUT / "opening.csv", openings)
    chart_openings(openings)
    runs = run_rows(log, off, "off", "scores") + run_rows(log, on, "on", "scores_b")
    write_table(OUT / "below90.csv", runs)
    chart_runs(runs)
    busy = busy_rows(off)
    write_table(OUT / "busy.csv", busy)
    comparison_busy = []
    for row in busy:
        if row["group"] != "comparison" or row["opening_busy"] == "" or row["page_busy"] == "":
            continue
        comparison_busy.append(
            {"clip": row["clip"], "opening_busy": float(row["opening_busy"]), "page_busy": float(row["page_busy"])}
        )
    chart_pairs(
        comparison_busy,
        "opening_busy",
        "page_busy",
        "Local-contrast drop",
        OUT / "busy_squares.png",
        "Busy squares only, even-frame file, scene-cut off",
    )
    scenecut = scenecut_rows(on)
    write_table(OUT / "scenecut_on_contrast.csv", scenecut)
    chart_pairs(
        [
            {
                "clip": row["clip"],
                "opening": float(row["spread_opening"]),
                "page": float(row["spread_page"]),
            }
            for row in scenecut
            if row["group"] == "comparison" and row["spread_opening"] and row["spread_page"]
        ],
        "opening",
        "page",
        "Local-contrast drop",
        OUT / "scenecut_on_contrast.png",
        "Even-frame file, scene-cut on",
    )
    write_reading(openings, runs, busy, scenecut)


if __name__ == "__main__":
    main()
