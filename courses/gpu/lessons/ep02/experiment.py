"""Isolated GPU/CPU voxel surface experiment for EP02.

Extracts the compute shader and `run()` function from research/film03/mesh.py
via AST without executing mesh.py's benchmark or modifying any existing files.
Exhaustively compares GPU full, GPU local-update, and an independent CPU
reference across all 225 single-cell removals for side lengths n = 1..5.
"""
import ast
import hashlib
import itertools
import json
from pathlib import Path

import moderngl as gl
import numpy as np

HERE = Path(__file__).resolve().parent
MESH_PY = HERE / "../../research/film03/mesh.py"
PYTHON_HTML = HERE / "../../../../../Raw/AI_Infra/GPU_Architecture/07_studio/python.html"

DIRS = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]
DIR_NAMES = ["-x", "+x", "-y", "+y", "-z", "+z"]
DIR_CN = ["左", "右", "下", "上", "后", "前"]


def idx_of(n, p):
    x, y, z = p
    return (x * n + y) * n + z


def pos_of(n, i):
    return (i // (n * n), (i // n) % n, i % n)


def cpu_reference(n, hole):
    """Independent pure-Python reference using an explicit occupancy set."""
    solid = {p for p in itertools.product(range(n), repeat=3) if p != hole}
    out = [0] * (n ** 3)
    for p in itertools.product(range(n), repeat=3):
        if p in solid:
            m = 0
            for j, d in enumerate(DIRS):
                q = (p[0] + d[0], p[1] + d[1], p[2] + d[2])
                if q not in solid:
                    m |= 1 << j
            out[idx_of(n, p)] = m
    return out


def diff_summary(n, before, after, hole):
    """Summarize exact per-cell and per-face changes between two mask arrays."""
    lost = []
    added = []
    changed_cells = []
    for i in range(n ** 3):
        b, a = before[i], after[i]
        if b != a:
            changed_cells.append(i)
            p = list(pos_of(n, i))
            for j in range(6):
                bv = (b >> j) & 1
                av = (a >> j) & 1
                if bv == 1 and av == 0:
                    lost.append({"cell": i, "pos": p, "dir_idx": j, "dir": DIR_NAMES[j], "cn": DIR_CN[j], "bit": 1 << j})
                elif bv == 0 and av == 1:
                    added.append({"cell": i, "pos": p, "dir_idx": j, "dir": DIR_NAMES[j], "cn": DIR_CN[j], "bit": 1 << j})
    candidates = [hole] + [(hole[0] + d[0], hole[1] + d[1], hole[2] + d[2]) for d in DIRS]
    oob = [list(q) for q in candidates if not all(0 <= c < n for c in q)]
    valid = [idx_of(n, q) for q in candidates if all(0 <= c < n for c in q)]
    return {
        "n": n,
        "hole": list(hole),
        "hole_idx": idx_of(n, hole),
        "before_faces": sum(m.bit_count() for m in before),
        "after_faces": sum(m.bit_count() for m in after),
        "lost": lost,
        "added": added,
        "changed_cells": changed_cells,
        "candidates": [list(q) for q in candidates],
        "oob": oob,
        "valid_indices": valid,
        "before": before,
        "after": after,
        "net_delta": sum(m.bit_count() for m in after) - sum(m.bit_count() for m in before),
    }


def main():
    source = MESH_PY.read_text(encoding="utf8")
    nodes = ast.parse(source).body
    g = gl.create_standalone_context(require=430)
    shader_src = next(
        n.value.args[0].value
        for n in nodes
        if isinstance(n, ast.Assign) and n.targets[0].id == "shader"
    )
    shader = g.compute_shader(shader_src)
    fn = next(n for n in nodes if isinstance(n, ast.FunctionDef) and n.name == "run")
    ns = {"shader": shader, "g": g}
    exec(compile(ast.Module([fn], type_ignores=[]), "mesh.py", "exec"), ns)
    run_gpu = ns["run"]

    checked = 0
    per_n = {}
    snapshots = {}

    for n in range(1, 6):
        buf = g.buffer(reserve=(n ** 3) * 4)
        buf.bind_to_storage_buffer(0)
        # Round-trip index bijection check
        for i in range(n ** 3):
            assert idx_of(n, pos_of(n, i)) == i
        # Solid baseline
        run_gpu(n, (-5, -5, -5), 0)
        base_gpu = np.frombuffer(buf.read(), dtype="<u4").tolist()
        base_cpu = cpu_reference(n, (-5, -5, -5))
        assert base_gpu == base_cpu, (n, "baseline mismatch")

        count_n = 0
        for hole in itertools.product(range(n), repeat=3):
            # Full recompute
            run_gpu(n, hole, 0)
            full_gpu = np.frombuffer(buf.read(), dtype="<u4").tolist()

            # Reset to solid baseline, then run local-only update
            run_gpu(n, (-5, -5, -5), 0)
            run_gpu(n, hole, 1)
            local_gpu = np.frombuffer(buf.read(), dtype="<u4").tolist()

            ref = cpu_reference(n, hole)
            assert full_gpu == ref, (n, hole, "full vs cpu mismatch")
            assert local_gpu == ref, (n, hole, "local vs cpu mismatch")
            assert local_gpu == full_gpu, (n, hole, "local vs full mismatch")

            # Removed cell must be 0
            h_idx = idx_of(n, hole)
            k = base_gpu[h_idx].bit_count()
            delta = sum(m.bit_count() for m in local_gpu) - 6*n*n
            assert delta == 6-2*k, (n,hole,k,delta)
            if n==3 and hole==(1,2,2):
                snapshots["edge"] = diff_summary(n, base_gpu, local_gpu, hole)
            assert local_gpu[h_idx] == 0, (n, hole, "hole not cleared")

            # Every cell outside {hole} U face_neighbors(hole) must keep baseline mask
            allowed = {h_idx}
            for d in DIRS:
                q = (hole[0] + d[0], hole[1] + d[1], hole[2] + d[2])
                if all(0 <= c < n for c in q):
                    allowed.add(idx_of(n, q))
            for i in range(n ** 3):
                if i not in allowed:
                    assert local_gpu[i] == base_gpu[i], (n, hole, i, "unexpected change")

            # Store key snapshots for animation replay
            if (n, hole) == (3, (1, 2, 1)):
                s = diff_summary(n, base_gpu, local_gpu, hole)
                stale = base_gpu.copy()
                stale[h_idx] = 0
                s["stale_no_neighbors"] = stale
                s["ghost_no_clear"] = local_gpu.copy()
                s["ghost_no_clear"][h_idx] = base_gpu[h_idx]
                snapshots["n3_top"] = s
            elif (n, hole) == (2, (1, 1, 1)):
                snapshots["n2_corner"] = diff_summary(n, base_gpu, local_gpu, hole)
            elif (n, hole) == (3, (1, 1, 1)):
                snapshots["n3_cavity"] = diff_summary(n, base_gpu, local_gpu, hole)

            checked += 1
            count_n += 1

        buf.release()
        per_n[str(n)] = count_n

    assert checked == 225, checked
    assert snapshots["n3_top"]["before_faces"] == 54
    assert snapshots["n3_top"]["after_faces"] == 58
    assert len(snapshots["n3_top"]["valid_indices"]) == 6
    assert len(snapshots["n3_top"]["oob"]) == 1
    assert len(snapshots["n3_top"]["lost"]) == 1
    assert len(snapshots["n3_top"]["added"]) == 5

    assert snapshots["n2_corner"]["before_faces"] == 24
    assert snapshots["n2_corner"]["after_faces"] == 24
    assert len(snapshots["n2_corner"]["valid_indices"]) == 4
    assert len(snapshots["n2_corner"]["oob"]) == 3
    assert len(snapshots["n2_corner"]["lost"]) == 3
    assert len(snapshots["n2_corner"]["added"]) == 3

    assert snapshots["n3_cavity"]["before_faces"] == 54
    assert snapshots["n3_cavity"]["after_faces"] == 60
    assert len(snapshots["n3_cavity"]["valid_indices"]) == 7
    assert len(snapshots["n3_cavity"]["oob"]) == 0
    assert len(snapshots["n3_cavity"]["lost"]) == 0
    assert len(snapshots["n3_cavity"]["added"]) == 6

    # Neighbor classification around (1,1,1) in 3x3x3
    c_pos = (1, 1, 1)
    by_dist = {1: [], 2: [], 3: []}
    for p in itertools.product(range(3), repeat=3):
        if p == c_pos:
            continue
        md = sum(abs(a - b) for a, b in zip(p, c_pos))
        by_dist[md].append(idx_of(3, p))
    assert (len(by_dist[1]), len(by_dist[2]), len(by_dist[3])) == (6, 12, 8)

    # List mutation demo from python.html §3.1.3 concept
    arr = [9, 4, 8]
    arr_after = arr.copy()
    arr_after[1] = 6

    data = {
        "execution_mode": "real_device_opengl_compute_isolated_buffer",
        "gpu": g.info["GL_RENDERER"],
        "version": g.info["GL_VERSION"],
        "mesh_sha256": hashlib.sha256(MESH_PY.read_bytes()).hexdigest(),
        "python_html_sha256": hashlib.sha256(PYTHON_HTML.read_bytes()).hexdigest(),
        "dirs": DIRS,
        "dir_names": DIR_NAMES,
        "dir_cn": DIR_CN,
        "exhaust_checked": checked,
        "exhaust_per_n": per_n,
        "list_demo": {"before": arr, "write_index": 1, "write_value": 6, "after": arr_after, "eight_index": arr_after.index(8)},
        "neighbors_center_13": {"face": by_dist[1], "edge": by_dist[2], "vertex": by_dist[3]},
        "same_count_diff_dir": [
            {"cell": 13, "pos": [1, 1, 1], "mask": snapshots["n3_top"]["after"][13], "dir": "+y"},
            {"cell": 10, "pos": [1, 0, 1], "mask": snapshots["n3_top"]["after"][10], "dir": "-y"},
            {"cell": 4, "pos": [0, 1, 1], "mask": snapshots["n3_top"]["after"][4], "dir": "-x"},
        ],
        **snapshots,
    }
    out_path = HERE / "trace.json"
    out_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf8")
    print(f"OK: {checked} cases verified ({per_n}), GPU={data['gpu']}, wrote {out_path}")


if __name__ == "__main__":
    main()
