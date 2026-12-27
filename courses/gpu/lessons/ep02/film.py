"""Film renderer for EP02: supports `board`, `draft`, and `full` modes.

Optional `--timeline <path>` allows generating offline storyboards/animatics
before online TTS narration is approved.
"""
import json
import math
import os
import subprocess as sp
import sys
import time
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "out/gpu/lessons/ep02"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))

import sdr709
from scenes import draw_frame
from world import cover, ink

# Each item is a moving shot. Holds reuse the exact same picture.
MOVING = {(k,i) for k,indices in {
    "pit":range(5), "row":[0,1], "list":[2,4], "voxel":[0,1,2,6],
    "stride":[2,3,4], "inverse":[0], "pair":[2,3,5,6], "touch":range(7),
    "hero_cut":[0,1,2], "reason":[3], "dirs_code":[1], "bits":[2,4],
    "combine":[0,1,3], "reconstruct":[1], "before54":[1,2,3],
    "delta58":[2,5,7], "reverse":[2,5], "corner":[5,9], "cavity":[2,4,9],
    "law":[5,6], "shadow_end":range(10)
}.items() for i in indices}


def load_timeline(override=None):
    p = Path(override) if override else (HERE / "timeline.json")
    return json.loads(p.read_text(encoding="utf8"))


def board(cues):
    OUT.mkdir(parents=True, exist_ok=True)
    for a in range(0, len(cues), 40):
        batch = cues[a : a + 40]
        rows = math.ceil(len(batch) / 5)
        b = Image.new("RGB", (1600, 180 * rows), ink)
        for j, c in enumerate(batch):
            k, i, s = c[0], c[1], c[2]
            im = draw_frame(k, i, 0.80, s)
            b.paste(im.resize((320, 180), Image.Resampling.LANCZOS), ((j % 5) * 320, (j // 5) * 180))
        out_p = OUT / f"b{a}.jpg"
        b.save(out_p, quality=92)
        print(f"board saved {out_p} ({len(batch)} cues)", flush=True)


def render_film(draft, cues, audio_path=None, out_name=None):
    OUT.mkdir(parents=True, exist_ok=True)
    start = time.time()
    name = out_name or ("animatic" if draft else "EP02")
    out_dir = OUT if not out_name else Path(out_name).parent
    out_dir.mkdir(parents=True, exist_ok=True)
    final = Path(out_name) if out_name else (OUT / f"{name}.mp4")
    tmp = final.with_suffix(".partial.mp4")
    wav = None if audio_path is False else Path(audio_path) if audio_path else (OUT / "EP02.wav")

    cmd = [
        "ffmpeg", "-v", "error", "-y",
        "-f", "rawvideo", "-s", "640x360" if draft else "1920x1080", "-r", "24", "-pix_fmt", "rgb24", "-i", "-",
    ]
    if wav and wav.exists():
        cmd += ["-i", str(wav)]
    cmd += [
        *sdr709.output_args(""),
        "-c:v", "h264_nvenc", "-preset", "p4", "-rc", "constqp", "-qp", "18" if not draft else "22", "-bf", "2",
    ]
    if wav and wav.exists():
        cmd += ["-c:a", "aac", "-b:a", "160k"]
    cmd += ["-movflags", "+faststart", str(tmp)]

    p = sp.Popen(cmd, stdin=sp.PIPE)
    try:
        for cue in cues:
            k, i, s, base, l, n, h = cue
            if i == 0:
                print(f"{k:12s} frame={base:5d} elapsed={time.time() - start:5.1f}s", flush=True)
            prev = None
            data = None
            for f in range(l + n + h):
                t = min(1.0, max(0.0, (f - l) / max(1, n)))
                cap_on = (l - 2) <= f < (l + n + 3)
                intro = (base == 0 and f < 53)
                if draft:
                    t = round(t * 3) / 3
                elif (k,i) not in MOVING:
                    t = 0
                elif k in ("bits","stride","dirs_code") or (k=="row" and i==1):
                    t = min(1, int(t*6)/6+.001)
                elif k=="list":
                    t = float(t>.58)
                key = (t, cap_on, intro)
                if key != prev:
                    im = cover() if intro else draw_frame(k, i, t, s if cap_on else None)
                    if draft:
                        im = im.resize((640, 360), Image.Resampling.BILINEAR)
                    data = im.tobytes()
                    prev = key
                p.stdin.write(data)
    finally:
        p.stdin.close()
        rc = p.wait()
    if rc:
        raise RuntimeError(f"ffmpeg failed rc={rc}")
    sdr709.probe(str(tmp))
    os.replace(tmp, final)
    print(f"done {final} in {time.time() - start:.1f}s", flush=True)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "board"
    tl_override = None
    audio_override = None
    out_override = None
    args = sys.argv[2:]
    while args:
        flag = args.pop(0)
        if flag == "--timeline":
            tl_override = args.pop(0)
        elif flag == "--audio":
            audio_override = args.pop(0)
        elif flag == "--out":
            out_override = args.pop(0)
    cues = load_timeline(tl_override)
    if mode == "board":
        board(cues)
    elif mode in ("draft", "full"):
        render_film(mode == "draft", cues, audio_override, out_override)
    else:
        sys.exit(f"Unknown mode: {mode}")
