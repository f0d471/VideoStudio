"""Audio mixdown & timeline builder for EP02 (24 fps, 24 kHz, 1000 samples/frame)."""
import hashlib
import json
import math
import subprocess as sp
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from voice_asset import asset_path

OUT = ROOT / "out/gpu/lessons/ep02"
VOICE = ROOT / "assets/voice/ep02"
SCRIPT = {
    k: s.split("/")
    for k, s in (l.split("|", 1) for l in (HERE / "script.txt").read_text(encoding="utf8").splitlines() if l.strip())
}

# Thinking pauses (59 frames ≈ 2.46s) and end hold
THINK_PAUSES = {
    ("list", 5),
    ("reason", 2), ("law",5), ("list",1), ("combine",6),
    ("before54", 4),
    ("before54", 5),
    ("corner", 3),
    ("corner", 4),
}

# Subtle procedural foley markers: (key, sentence_idx) -> [(ratio_in_sentence, is_stone_thud)]
SFX = {
    ("pit", 1): [(0.62, 1)],
    ("list", 6): [(0.25, 0)],
    ("hero_cut", 2): [(0.45, 1)],
    ("bits", 0): [(0.42, 0)],
    ("reconstruct", 1): [(0.48, 1)],
    ("before54", 3): [(0.55, 1)],
    ("corner", 5): [(0.40, 1)],
    ("cavity", 4): [(0.45, 1)],
    ("shadow_end", 1): [(0.38, 1)],
}


def stamp(f):
    ms = round(f / 24 * 1000)
    return f"00:{ms // 60000:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def mixdown():
    OUT.mkdir(parents=True, exist_ok=True)
    cues = []
    speech = []
    srt = []
    t = 0
    hashes = {}
    rng = np.random.default_rng(202)
    for k, lines in SCRIPT.items():
        for i, s in enumerate(lines):
            path = asset_path(VOICE, k, i, s)
            hashes[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
            a = np.frombuffer(
                sp.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "24000", "-f", "s16le", "-"]),
                "<i2",
            ).astype(float)
            ix = np.flatnonzero(abs(a) > 85)
            a = a[max(0, ix[0] - 1500) : ix[-1] + 2100]
            a *= min(2.0, 4020.0 / np.sqrt(np.mean(a * a)))
            l = 61 if t == 0 else (6 if i == 0 else 2)
            n = math.ceil(len(a) / 1000)
            h = 59 if (k, i) in THINK_PAUSES else (14 if i == len(lines) - 1 else 7)
            if k == "shadow_end" and i == len(lines) - 1:
                h = 65
            cues.append([k, i, s, t, l, n, h])
            srt.append(f"{len(cues)}\n{stamp(t + l - 2)} --> {stamp(t + l + n + 3)}\n{s}\n")
            w = np.pad(a, (l * 1000, (h + n) * 1000 - len(a)))
            x = np.arange(len(w)) / 24000.0
            # Gentle ambient sea bed on island shots only
            if k in ("pit", "hero_cut", "shadow_end") or (k == "reconstruct" and i >= 1):
                env = np.minimum(1.0, np.minimum(x, x[::-1]) * 3.0)
                w += np.interp(x, x[::22], rng.normal(0, 175, len(x[::22]))) * env
            for q, r in SFX.get((k, i), []):
                j = round((l + n * q) * 1000)
                u = x[: min(6100, len(x) - j)]
                w[j : j + len(u)] += np.exp(-u * 29.0) * (
                    2100 * np.sin(u * (820 if r else 1640)) + rng.normal(0, 2000 if r else 880, len(u))
                )
            speech.append((28200 * np.tanh(w / 28200.0)).astype("<i2"))
            t += l + n + h
    with wave.open(str(OUT / "EP02.wav"), "wb") as f:
        f.setparams((1, 2, 24000, 0, "NONE", ""))
        f.writeframes(np.concatenate(speech).tobytes())
    (OUT / "EP02.srt").write_text("\n".join(srt), encoding="utf8")
    (HERE / "timeline.json").write_text(
        json.dumps(cues, ensure_ascii=False).replace("], [", "],\n["), encoding="utf8"
    )
    (HERE / "voices.json").write_text(json.dumps(hashes, indent=1), encoding="utf8")
    print(f"EP02 mixdown done: {t} frames ({t/24:.2f}s), {len(cues)} cues")


if __name__ == "__main__":
    mixdown()
