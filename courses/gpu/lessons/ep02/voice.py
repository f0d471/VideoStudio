"""Online TTS synthesis for EP02 narration (zh-CN-YunyangNeural).

Online approval is scoped to the current EP02 revision, not future edits.
Do NOT run this script without explicit creator approval for EP02's script text.
"""
import asyncio
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from voice_asset import asset_path


async def synthesize():
    import edge_tts

    voice_dir = ROOT / "assets/voice/ep02"
    voice_dir.mkdir(parents=True, exist_ok=True)
    for line in (HERE / "script.txt").read_text(encoding="utf8").splitlines():
        if not line.strip():
            continue
        key, words = line.split("|", 1)
        for i, s in enumerate(words.split("/")):
            p = asset_path(voice_dir, key, i, s)
            if p.exists() and p.stat().st_size > 800:
                continue
            for attempt in range(5):
                try:
                    tmp = pathlib.Path(str(p) + ".tmp")
                    await edge_tts.Communicate(s, "zh-CN-YunyangNeural", rate="+0%").save(str(tmp))
                    tmp.replace(p)
                    print(p.name, flush=True)
                    break
                except Exception as exc:
                    print(exc, flush=True)
                    if attempt == 4:
                        raise
                    await asyncio.sleep(2 + attempt)


if __name__ == "__main__":
    if "--authorized-ep02" not in sys.argv:
        sys.exit(
            "REFUSED: online TTS for EP02 requires explicit creator approval. "
            "Pass --authorized-ep02 only after approval is recorded."
        )
    asyncio.run(synthesize())
