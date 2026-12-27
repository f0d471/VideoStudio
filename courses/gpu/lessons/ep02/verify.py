"""Independent verifier for EP02 sources, trace.json, script, and voice clips.

Usage:
  python -B verify.py --pre-voice   # Verify sources, trace, and script before TTS
  python -B verify.py               # Full verification including timeline & voices
"""
import hashlib
import html
import re
import itertools
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from voice_asset import asset_path

MESH_PY = HERE / "../../research/film03/mesh.py"
PYTHON_HTML = ROOT.parent / "Raw/AI_Infra/GPU_Architecture/07_studio/python.html"
LIB_JSON = HERE / "../../references/library.json"
VOICE_DIR = ROOT / "assets/voice/ep02"


def closed_form_cube(n, hole):
    """Independent closed-form reference (different algorithm from experiment.py)."""
    out = []
    for x, y, z in itertools.product(range(n), repeat=3):
        p = (x, y, z)
        if p == hole:
            out.append(0)
            continue
        m = (
            1 * (x == 0 or (x - 1, y, z) == hole)
            + 2 * (x == n - 1 or (x + 1, y, z) == hole)
            + 4 * (y == 0 or (x, y - 1, z) == hole)
            + 8 * (y == n - 1 or (x, y + 1, z) == hole)
            + 16 * (z == 0 or (x, y, z - 1) == hole)
            + 32 * (z == n - 1 or (x, y, z + 1) == hole)
        )
        out.append(m)
    return out


def verify_pre_voice():
    trace = json.loads((HERE / "trace.json").read_text(encoding="utf8"))

    # 1. Source integrity & key excerpts
    mesh_bytes = MESH_PY.read_bytes()
    mesh_text = mesh_bytes.decode("utf8")
    assert hashlib.sha256(mesh_bytes).hexdigest() == trace["mesh_sha256"]
    for snippet in [
        "const ivec3 dirs[6]=ivec3[6](ivec3(-1,0,0),ivec3(1,0,0),ivec3(0,-1,0),ivec3(0,1,0),ivec3(0,0,-1),ivec3(0,0,1));",
        "bool solid(ivec3 p){",
        "if (i >= (localOnly==1 ? 7 : n*n*n)) return;",
        "if(solid(p)) for(int j=0;j<6;j++) if(!solid(p+dirs[j]))mask |= 1u<<j;",
        "masks[i]=mask;",
        "i=(p.x*n+p.y)*n+p.z;",
    ]:
        assert snippet in mesh_text, f"Missing snippet in mesh.py: {snippet}"

    lib = json.loads(LIB_JSON.read_text(encoding="utf8"))
    py_bytes = PYTHON_HTML.read_bytes()
    py_sha = hashlib.sha256(py_bytes).hexdigest()
    assert py_sha == lib["python.html"]["sha256"] == trace["python_html_sha256"]
    py_text = py_bytes.decode("utf8")
    assert "3.1.3." in py_text and "Lists" in py_text and "squares" in py_text and "cubes" in py_text

    raw_text = html.unescape(re.sub("<[^>]+>", "", py_text))
    for fragment in ("cubes = [1, 8, 27, 65, 125]", "cubes[3] = 64", "[1, 8, 27, 64, 125]"):
        assert fragment in raw_text
    # Validate exactly what the film imports, not just the shader on disk.
    import explain
    assert explain.solid == ["all(greaterThanEqual(p,ivec3(0)))", "all(lessThan(p,ivec3(n)))", "any(notEqual(p,hole))"]
    assert explain.rows == ["uint mask=0u;", "if(solid(p))", "for(int j=0;j<6;j++)",
                            "if(!solid(p+dirs[j]))","mask |= 1u<<j;", "masks[i]=mask;"]
    assert list(map(list,explain.DIRS)) == trace["dirs"]
    assert set(trace["n3_top"]["valid_indices"]) == {7,13,15,16,17,25}
    assert trace["n3_cavity"]["after"][16] == 12
    assert trace["n3_cavity"]["after"][16] & 32 == 0
    assert trace["n3_top"]["ghost_no_clear"][16] == 8
    assert [(a["cell"],a["bit"]) for a in trace["n3_top"]["added"]] == [(7,2),(13,8),(15,32),(17,16),(25,1)]

    # 2. Closed-form verification of all key snapshots
    assert trace["exhaust_checked"] == 225
    assert trace["exhaust_per_n"] == {"1": 1, "2": 8, "3": 27, "4": 64, "5": 125}

    for key, n, hole, exp_before, exp_after, exp_valid, exp_oob in [
        ("edge", 3, (1, 2, 2), 54, 56, 5, 2),
        ("n3_top", 3, (1, 2, 1), 54, 58, 6, 1),
        ("n2_corner", 2, (1, 1, 1), 24, 24, 4, 3),
        ("n3_cavity", 3, (1, 1, 1), 54, 60, 7, 0),
    ]:
        snap = trace[key]
        assert snap["before"] == closed_form_cube(n, (-9, -9, -9)), key
        assert snap["after"] == closed_form_cube(n, hole), key
        assert sum(m.bit_count() for m in snap["before"]) == exp_before, key
        assert sum(m.bit_count() for m in snap["after"]) == exp_after, key
        assert len(snap["valid_indices"]) == exp_valid, key
        assert len(snap["oob"]) == exp_oob, key
        assert snap["after"][snap["hole_idx"]] == 0, key
        k = snap["before"][snap["hole_idx"]].bit_count()
        assert exp_after-exp_before == 6-2*k == snap["net_delta"]
        assert len(snap["lost"])==k and len(snap["added"])==6-k
        assert sum((a & b).bit_count() for a,b in zip(snap["before"],snap["after"])) == exp_before-k
        assert all(snap["before"][j]==v for j,v in enumerate(snap["after"]) if j not in snap["valid_indices"])

    # Same-count different-direction check
    sc = trace["same_count_diff_dir"]
    assert [(x["cell"], x["mask"], x["mask"].bit_count()) for x in sc] == [(13, 8, 1), (10, 4, 1), (4, 1, 1)]
    assert trace["n3_top"]["after"][17] == 56  # 8 | 16 | 32
    assert trace["list_demo"]["after"] == [9, 6, 8] and trace["list_demo"]["eight_index"] == 2

    # 3. Script hygiene & protection of unit1.md unseen test (4x4x4 / 96 / 102)
    raw_script = (HERE / "script.txt").read_text(encoding="utf8")
    lines = [l for l in raw_script.splitlines() if l.strip()]
    script_json = json.loads((HERE / "script.json").read_text(encoding="utf8"))
    assert len(lines) == len(script_json["rows"])
    import scenes
    from deliver import CHAPTERS
    assert len(lines)==len(CHAPTERS)
    assert {l.split("|")[0] for l in lines} == set(CHAPTERS) == set(scenes.DISPATCH)
    for stale in ("先清空被移除格","要先把它","形状与记录全变","先压住","可见外侧面","in_bounds(p)"):
        assert stale not in raw_script and stale not in (HERE/"scenes.py").read_text(encoding="utf8")
    total_chars = 0
    total_sentences = 0
    max_len = 0
    for line, row in zip(lines, script_json["rows"]):
        k, body = line.split("|", 1)
        assert k == row["id"]
        assert "".join(body.split("/")) == row["text"], f"Mismatch in {k}"
        for forbidden in ["算账", "四乘四乘四", "4×4×4", "九十六", "一百零二", "96", "102"]:
            assert forbidden not in body, f"Forbidden token {forbidden} in {k}"
        for s in body.split("/"):
            total_sentences += 1
            total_chars += len(s)
            max_len = max(max_len, len(s))
            assert 2 <= len(s) <= 36, f"Sentence length {len(s)} in {k}: {s}"

    print(
        f"PRE-VOICE OK: {len(lines)} scenes, {total_sentences} sentences, "
        f"{total_chars} chars (max sentence {max_len}), 225 exhaust, "
        f"n3_top 54->58, n2_corner 24->24, n3_cavity 54->60, sources verified"
    )
    return lines


def verify_voices():
    raw_script = (HERE / "script.txt").read_text(encoding="utf8")
    script = {k: s.split("/") for k, s in (l.split("|", 1) for l in raw_script.splitlines() if l.strip())}
    cues = json.loads((HERE / "timeline.json").read_text(encoding="utf8"))
    hashes = json.loads((HERE / "voices.json").read_text(encoding="utf8"))
    assert [x[:3] for x in cues] == [[k, i, s] for k, a in script.items() for i, s in enumerate(a)]
    f = 0
    for k, i, s, b, l, n, h in cues:
        assert b == f and l >= 2 and h >= 3 and n > 0
        p = asset_path(VOICE_DIR, k, i, s)
        assert hashlib.sha256(p.read_bytes()).hexdigest() == hashes[p.name]
        f += l + n + h
    print(f"VOICES OK: {len(cues)} clips, {f} frames ({f/24:.2f}s)")


if __name__ == "__main__":
    verify_pre_voice()
    if "--pre-voice" not in sys.argv:
        verify_voices()
