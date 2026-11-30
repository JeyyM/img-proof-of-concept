"""
Runs the 3 kernels on every clip and writes the cut lists to a file.
Inputs gray frames from FFMPEG. Each block in the file names its clip.
"""

import subprocess
import sys
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = Path(__file__).resolve().parent
FFMPEG = Path(
    r"C:\Users\asus\AppData\Local\Programs\Python\Python313\Lib\site-packages"
    r"\imageio_ffmpeg\binaries\ffmpeg-win-x86_64-v7.1.exe"
)
GCC = Path(r"C:\winlibs\mingw64\bin\gcc.exe")
NASM = Path(r"C:\winlibs\mingw64\bin\nasm.exe")
BUILD = SRC / "build"
CUT_FINDER = BUILD / "list_cuts.exe"
CLIPS = ROOT / "clips"
CHUNK = 1 << 20


def compile_cut_finder():
    """Build list_cuts.exe from the C loop, compiled twice, and the assembly."""
    BUILD.mkdir(parents=True, exist_ok=True)

    # Ordinary C. The vectorizer is off, so the loop stays one pixel at a time.
    subprocess.run(
        [
            str(GCC), "-O2", "-fno-tree-vectorize", "-fno-tree-slp-vectorize",
            "-DBRIGHTNESS_FUNCTION=brightness_ordinary_c", "-c", "-o", str(BUILD / "brightness_ordinary_c.o"),
            str(ROOT / "src" / "brightness_c.c"),
        ],
        check=True,
    )

    # C with auto-vectorization on. -fno-tree-vectorize and -fno-tree-slp-vectorize are left off.
    # The vectorizer rewrites the one-pixel loop so one instruction handles many pixels.
    subprocess.run(
        [
            str(GCC), "-O2", "-mavx2", "-ftree-vectorize",
            "-DBRIGHTNESS_FUNCTION=brightness_compiler_c", "-c", "-o", str(BUILD / "brightness_compiler_c.o"),
            str(ROOT / "src" / "brightness_c.c"),
        ],
        check=True,
    )

    # AVX2 assembly loop: that does 32 pixels per instruction
    subprocess.run(
        [
            str(NASM), "-f", "win64",
            "-o", str(BUILD / "brightness_avx2.o"),
            str(ROOT / "src" / "brightness_avx2.asm"),
        ],
        check=True,
    )

    subprocess.run(
        [
            str(GCC), "-O2", "-mavx2", "-o", str(CUT_FINDER),
            str(SRC / "list_cuts.c"),
            str(BUILD / "brightness_ordinary_c.o"),
            str(BUILD / "brightness_compiler_c.o"),
            str(BUILD / "brightness_avx2.o"),
        ],
        check=True,
    )


def pass_frames(ffmpeg, cut_finder):
    """Pass the frames from FFMPEG to list_cuts"""
    try:
        while True:
            chunk = ffmpeg.stdout.read(CHUNK)
            if not chunk:
                break
            cut_finder.stdin.write(chunk)
    finally:
        cut_finder.stdin.close()
        ffmpeg.stdout.close()


def read_pipe(pipe, pieces):
    """Read one finished pipe. The pieces list is shared with the main thread."""
    pieces.append(pipe.read())


def clip_paths():
    """The lossless clips, in order."""
    paths = sorted(CLIPS.glob("[0-9][0-9].mkv"))
    if not paths:
        raise SystemExit("no clips found")
    return paths


def saved_blocks():
    """Cut lists already written. A clip is reused instead of decoded again."""
    cuts_file = CLIPS / "cuts.txt"
    if not cuts_file.exists():
        return {}
    blocks = {}
    current = None
    lines = []
    for line in cuts_file.read_text(encoding="utf-8").splitlines():
        if line.startswith("clip "):
            if current is not None:
                blocks[current] = "\n".join(lines).strip() + "\n"
            current = line.split()[1]
            lines = [line]
        elif current is not None and line.strip():
            lines.append(line)
    if current is not None:
        blocks[current] = "\n".join(lines).strip() + "\n"
    return blocks


def ensure_cut_finder():
    """Compile when the executable is missing or older than its sources."""
    sources = [
        SRC / "brightness_c.c",
        SRC / "brightness_avx2.asm",
        SRC / "list_cuts.c",
    ]
    if CUT_FINDER.exists() and all(
        CUT_FINDER.stat().st_mtime >= source.stat().st_mtime for source in sources
    ):
        return
    compile_cut_finder()


def cuts_for(clip, method=None):
    """Turn one clip into gray frames and return the cut list. method runs one build."""
    command = [str(CUT_FINDER), "1920", "1080"]
    if method:
        command.append(method)
    ffmpeg = subprocess.Popen(
        [
            str(FFMPEG), "-hide_banner", "-loglevel", "error",
            "-i", str(clip),
            "-f", "rawvideo", "-pix_fmt", "gray", "-",
        ],
        stdout=subprocess.PIPE,
    )
    cut_finder = subprocess.Popen(
        command,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    # All three pipes have to be serviced together, or one of them fills and stalls.
    printed = []
    errors = []
    threads = [
        threading.Thread(target=pass_frames, args=(ffmpeg, cut_finder)),
        threading.Thread(target=read_pipe, args=(cut_finder.stdout, printed)),
        threading.Thread(target=read_pipe, args=(cut_finder.stderr, errors)),
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    cut_finder.wait()
    ffmpeg.wait()

    text = b"".join(printed).decode("utf-8").replace("\r\n", "\n").replace("\r", "\n").strip()
    if cut_finder.returncode != 0:
        message = b"".join(errors).decode("utf-8", "replace")
        raise SystemExit(message or f"list_cuts exited {cut_finder.returncode} on {clip.name}")
    shown = [line for line in text.splitlines() if not line.startswith("quiet ")]
    return "clip " + clip.stem + "\n" + "\n".join(shown) + "\n"


def saved_clip(stem):
    """Print one saved cut list. clips/cuts.txt is not rewritten."""
    stem = stem.zfill(2)
    saved = saved_blocks()
    block = saved.get(stem)
    if block is None:
        raise SystemExit(f"no saved cut list for clip {stem}")
    print(f"saved cut list for clip {stem}. cuts.txt is not rewritten.", flush=True)
    print(block, end="" if block.endswith("\n") else "\n")


def run_one(stem, method):
    """Run one build on one clip. clips/cuts.txt is not rewritten."""
    labels = {
        "ordinary": "Ordinary C",
        "compiler": "Optimized C",
        "avx2": "Handwritten AVX2",
    }
    stem = stem.zfill(2)
    clip = CLIPS / f"{stem}.mkv"
    if not clip.exists():
        raise SystemExit(f"no clip {stem}")
    ensure_cut_finder()
    print(f"{labels[method]} on clip {stem}. cuts.txt is not rewritten.", flush=True)
    block = cuts_for(clip, method)
    lines = []
    for line in block.splitlines():
        if line.startswith("seconds "):
            lines.append(f"sum {line.split()[1]} s")
        else:
            lines.append(line)
    text = "\n".join(lines)
    print(text, end="\n")


def main():
    args = sys.argv[1:]
    methods = {"--ordinary": "ordinary", "--compiler": "compiler", "--avx2": "avx2"}
    if args[:1] == ["--clip"] and len(args) == 2:
        saved_clip(args[1])
        return
    if args[:1] == ["--clip"] and len(args) == 3 and args[2] in methods:
        run_one(args[1], methods[args[2]])
        return
    if args:
        raise SystemExit(
            "usage: publish_cuts.py [--clip 01] [--clip 01 --ordinary|--compiler|--avx2]"
        )
    saved = saved_blocks()
    blocks = []
    compiled = False
    for clip in clip_paths():
        if clip.stem in saved:
            blocks.append(saved[clip.stem])
            print(f"keep {clip.stem}", flush=True)
            continue
        if not compiled:
            compile_cut_finder()
            compiled = True
        block = cuts_for(clip)
        blocks.append(block)
        print(block, end="\n")

    cuts_file = CLIPS / "cuts.txt"
    cuts_file.write_text("\n".join(blocks), encoding="utf-8", newline="\n")
    print(f"wrote {cuts_file}")


if __name__ == "__main__":
    main()
