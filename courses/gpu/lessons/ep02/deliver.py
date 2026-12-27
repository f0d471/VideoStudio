"""Mux formal chapters into EP02-review.mp4 and verify audio/video/caption fidelity."""
import hashlib
import json
import subprocess as sp
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / "out/gpu/lessons/ep02"
VOICE = ROOT / "assets/voice/ep02"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str((HERE / "../../research/film03").resolve()))

import sdr709
from common import label
from score import SCRIPT, stamp
from voice_asset import asset_path

# Formal 3 chapters matching videos.json gpu-02 (plus readable sub-chapter markers)
CHAPTERS = {
    "inverse":"下标反推坐标","reason":"面数与朝向","combine":"按位或与进位","shader":"着色器逐句解析","law":"表面数量通式",
    "pit": "位置与下标",
    "row": "一排格子与下标",
    "list": "列表读写示例",
    "voxel": "体素与占用表",
    "stride": "三轴编号与跨步",
    "locate": "定位坑壁所属格",
    "pair": "共享面与空格",
    "touch": "共面、共棱与共点",
    "air": "表面判定规则",
    "hero_cut": "剖面与邻格检查",
    "dirs_code": "六方向与代码",
    "bits": "六位开关与位运算",
    "reconstruct": "方向记录变回坑底",
    "before54": "表面变化",
    "delta58": "逐面核对 54→58",
    "reverse": "反向查找依赖",
    "candidates": "候选与清零边界",
    "corner": "角块迁移实验",
    "cavity": "封闭空腔与剖视",
    "shadow_end": "光照边界与小结",
}


def mux(cues, total):
    ch = [(b, CHAPTERS[k]) for k, i, s, b, *_ in cues if i == 0 and k in CHAPTERS]
    meta = ";FFMETADATA1\ntitle=体素与表面\n"
    for (a, name), (b, _) in zip(ch, ch[1:] + [(total, "")]):
        meta += f"[CHAPTER]\nTIMEBASE=1/24\nSTART={a}\nEND={b}\ntitle={name}\n"
    (OUT / "chapters.txt").write_text(meta, encoding="utf8")
    sp.run(
        [
            "ffmpeg", "-v", "error", "-y",
            "-i", str(OUT / "EP02.mp4"),
            "-i", str(OUT / "chapters.txt"),
            "-map", "0", "-map_metadata", "1", "-map_chapters", "1",
            "-c", "copy", "-movflags", "+faststart", str(OUT / "EP02-review.mp4"),
        ],
        check=True,
    )


def audio_qa(movie, cues, total):
    v = np.frombuffer(
        sp.check_output(["ffmpeg", "-v", "error", "-xerror", "-i", str(movie), "-vn", "-ar", "24000", "-ac", "1", "-f", "s16le", "-"]),
        "<i2",
    )
    raw = np.frombuffer(wave.open(str(OUT / "EP02.wav"), "rb").readframes(total * 1000), "<i2")
    assert len(raw) == total * 1000 and abs(len(v) - len(raw)) < 1025
    hashes = json.loads((HERE / "voices.json").read_text(encoding="utf8"))
    cors = []
    for k, i, s, b, l, n, h in cues:
        p = asset_path(VOICE, k, i, s)
        assert hashlib.sha256(p.read_bytes()).hexdigest() == hashes[p.name]
        a = (b + l) * 1000
        z = a + n * 1000
        cors.append(float(np.corrcoef(raw[a:z], v[a:z])[0, 1]))
    assert min(cors) > 0.95, min(cors)
    return min(cors)


def video_qa(movie, cues):
    cmd = [
        "ffmpeg", "-v", "error", "-xerror", "-i", str(movie), "-an",
        "-filter_complex", "[0:v]split[a][b];[a]crop=1920:144:0:924,scale=480:36[c];[b]crop=1920:912:0:0,scale=480:30[d];[c][d]vstack,format=gray",
        "-f", "rawvideo", "-",
    ]
    p = sp.Popen(cmd, stdout=sp.PIPE)
    err = []
    mins = []
    ref = Image.new("RGB", (1920, 144), "#f3f6f1")
    blank = np.asarray(ref.convert("L").resize((480, 36))).astype(float)
    srt = (OUT / "EP02.srt").read_text(encoding="utf8")
    for k, i, s, b, l, n, h in cues:
        assert SCRIPT[k][i] == s and f"{stamp(b + l - 2)} --> {stamp(b + l + n + 3)}\n{s}" in srt
        im = ref.copy()
        label(im, 960, 65, s, 51, "#10191f", 0, 1752)
        target = np.asarray(im.convert("L").resize((480, 36))).astype(float)
        for f in range(l + n + h):
            data = np.frombuffer(p.stdout.read(480 * 66), np.uint8).reshape(66, 480)
            if k == "pit" and i == 0 and f < 53:
                continue
            expected = target if (l - 2) <= f < (l + n + 3) else blank
            delta = data[:36] - expected
            err.append((float(np.sqrt(np.mean(delta * delta))), b + f))
            mins.append((float(data[36:].std()), b + f))
    assert not p.stdout.read(1) and p.wait() == 0
    print("worst caption rms:", max(err), "min picture std:", min(mins))
    assert max(err)[0] < 13 and min(mins)[0] > 3
    return {"worst_caption_rms": max(err), "min_picture_std": min(mins)}


if __name__ == "__main__":
    cues = json.loads((HERE / "timeline.json").read_text(encoding="utf8"))
    total = sum(sum(c[4:]) for c in cues)
    mux(cues, total)
    movie = OUT / "EP02-review.mp4"
    info = json.loads(sp.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_chapters", "-of", "json", str(movie)]))
    v, a = info["streams"][:2]
    assert int(v["nb_frames"]) == total and (v["width"], v["height"], v["r_frame_rate"]) == (1920, 1080, "24/1")
    assert len(info["chapters"]) == len(CHAPTERS) and abs(float(a["duration"]) - total / 24) < 0.05
    report = {
        "video": sdr709.probe(str(movie)),
        "frames": total,
        "seconds": total / 24,
        "audio_seconds": float(a["duration"]),
        "chapters": len(CHAPTERS),
        "sentences": len(cues),
        "sha256": hashlib.sha256(movie.read_bytes()).hexdigest(),
        "min_audio_correlation": audio_qa(movie, cues, total),
    }
    report.update(video_qa(movie, cues))
    (HERE / "delivery.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(json.dumps(report, indent=2))
