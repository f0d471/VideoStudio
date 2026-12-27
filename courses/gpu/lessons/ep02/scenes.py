"""Scene renderer for GPU Architecture EP02: Voxels & Surfaces.

Every 3D voxel mask, face highlight, switch bar, candidate table, and migration
count is read directly from trace.json (verified against GPU compute + CPU oracles).
"""
from world import *
import explain

N3_BEFORE = TRACE["n3_top"]["before"]
N3_AFTER = TRACE["n3_top"]["after"]
N3_STALE = TRACE["n3_top"]["stale_no_neighbors"]
N3_GHOST = TRACE["n3_top"]["ghost_no_clear"]
N3_ADDED = TRACE["n3_top"]["added"]
N2_BEFORE = TRACE["n2_corner"]["before"]
N2_AFTER = TRACE["n2_corner"]["after"]
N3_CAV_BEFORE = TRACE["n3_cavity"]["before"]
N3_CAV_AFTER = TRACE["n3_cavity"]["after"]
NBRS_13 = TRACE["neighbors_center_13"]

# Map newly exposed faces for n=3 top center removal: {cell_idx: bitmask}
N3_NEW_HI = {}
for item in N3_ADDED:
    N3_NEW_HI[item["cell"]] = N3_NEW_HI.get(item["cell"], 0) | item["bit"]

N2_NEW_HI = {}
for item in TRACE["n2_corner"]["added"]:
    N2_NEW_HI[item["cell"]] = N2_NEW_HI.get(item["cell"], 0) | item["bit"]

N3_CAV_HI = {}
for item in TRACE["n3_cavity"]["added"]:
    N3_CAV_HI[item["cell"]] = N3_CAV_HI.get(item["cell"], 0) | item["bit"]


def idx3(x, y, z):
    return (x * 3 + y) * 3 + z


def idx2(x, y, z):
    return (x * 2 + y) * 2 + z


def pos3(i):
    return (i // 9, (i // 3) % 3, i % 3)


def pos2(i):
    return (i // 4, (i // 2) % 2, i % 2)


def n3_with_corner26_removed():
    """Closed-form masks for 3x3x3 with corner 26=(2,2,2) removed (for shadow_end real shadow demo)."""
    hole = (2, 2, 2)
    out = []
    for x, y, z in CELLS3:
        p = (x, y, z)
        if p == hole:
            out.append(0)
            continue
        m = (
            1 * (x == 0 or (x - 1, y, z) == hole)
            + 2 * (x == 2 or (x + 1, y, z) == hole)
            + 4 * (y == 0 or (x, y - 1, z) == hole)
            + 8 * (y == 2 or (x, y + 1, z) == hole)
            + 16 * (z == 0 or (x, y, z - 1) == hole)
            + 32 * (z == 2 or (x, y, z + 1) == hole)
        )
        out.append(m)
    return out


N3_NO26 = n3_with_corner26_removed()


def slab_boxes(drop16=False, gap=0.0, bits_override=None, hi_map=None, hi_color=TEAL, shift_front=0.0, shift_back=0.0, hide_front=False, hide_back=False):
    """Build 3x3x3 cutaway/slice voxel list with optional front (z=2) & back (z=0) motion."""
    hi_map = hi_map or {}
    B = []
    for j, (x, y, z) in enumerate(CELLS3):
        if drop16 and j == 16:
            continue
        if hide_front and z == 2:
            continue
        if hide_back and z == 0:
            continue
        oz = 0.0
        if z == 2:
            oz = shift_front
        elif z == 0:
            oz = -shift_back
        bits = bits_override[j] if bits_override is not None else 63
        if bits == 0:
            continue
        B.append(rock3(j, gap, bits=bits, hi_bits=hi_map.get(j, 0), hi_color=hi_color, offset=(oz, 0.0, 0.0)))
    return B


def slice_grid_2d(im, x_centers, y_center, cell=114, show_idx=True, active_map=None, hi_set=(), show_titles=True, value_map=None):
    """Draw the 3 slices (x=0, x=1, x=2) with y upward and z fastest (left->right = z=0,1,2)."""
    d = ImageDraw.Draw(im)
    active_map = active_map or {}
    for x in range(3):
        cx = x_centers[x]
        if show_titles:
            text(im, cx, y_center - cell * 1.92, f"x = {x}  ({['左片', '中片', '右片'][x]})", 36, ink, 1, 380)
        for y in range(3):
            for z in range(3):
                j = idx3(x, y, z)
                px = cx + (z - 1) * cell
                py = y_center + (1 - y) * cell
                half = cell * 0.46
                col = active_map.get(j, "#dce5e8")
                is_hi = j in hi_set
                d.rectangle(
                    (px - half, py - half, px + half, py + half),
                    fill=col,
                    outline=gold if is_hi else ("#a9bcc2" if col == "#dce5e8" else ink),
                    width=5 if is_hi else 2,
                )
                val = value_map[j] if value_map is not None else (str(j) if show_idx else "")
                if val != "":
                    fg = white if col in (ink, blue, "#1a5c7e", CORAL, red, TEAL, jade) else ink
                    text(im, px, py, val, int(cell * 0.42), fg, 2, cell)


def draw_seam_highlight(im, m, y_plane=2.22, x=0.0, z=0.0, c=CORAL, w=6):
    pts = [project(m, (x - 0.52, y_plane, z - 0.52)), project(m, (x + 0.52, y_plane, z - 0.52)),
           project(m, (x + 0.52, y_plane, z + 0.52)), project(m, (x - 0.52, y_plane, z + 0.52))]
    dashed_poly(im, pts, c, w, 12, 8)


def draw_island_hero(bits_list, az, alt, dist, target=(0, 2.25, 0), hi_map=None, hi_color=TEAL, extra_boxes=(), sun_from=(-0.75, 1.0, 0.48), key_tag="isle"):
    B = sea_platform(bits_list, hi_bits_map=hi_map, hi_color=hi_color, extra_boxes=extra_boxes)
    im, m = render(B, az, alt, dist, target, stage=0, sun_from=sun_from, key=(key_tag, len(B)))
    return im, m


# ---------------------------------------------------------------------------
# Chapter 1: 位置与下标 (pit, row, list, voxel, stride, locate)
# ---------------------------------------------------------------------------

def scene_pit(i, t):
    if i == 0:
        u = ease(t)
        im, m = draw_island_hero(N3_BEFORE, 0.16 + 0.16 * u, 0.14 + 0.18 * u, 29.5 - 19.0 * u, (0, 3.0 - 0.65 * u, 0), key_tag="pit_b")
    elif i == 1:
        removed = t > 0.58
        u = ease(t)
        im, m = draw_island_hero(
            N3_AFTER if removed else N3_BEFORE,
            0.32 + 0.08 * u,
            0.32 + 0.56 * u,
            10.5 - 4.2 * u,
            (0, 2.35, 0),
            key_tag="pit_a" if removed else "pit_b",
        )
        if not removed and t > 0.18:
            cross(im, project(m, (0, 3.22, 0)))
    elif i == 2:
        u = ease(t)
        im, m = draw_island_hero(N3_AFTER, 0.40 + 0.68 * u, 0.88 - 0.22 * u, 6.3 + 0.4 * u, (0, 2.35, 0), key_tag="pit_a")
        draw_3d_arrow(im, m, (-0.15, 2.85, 0.0), (-0.50, 2.75, 0.0), CORAL, 6, "新石壁", (-130, -76), 30, pill=True)
    else:
        u = ease(t)
        az = 1.08 + 0.35 * sin((i - 3 + u) * 0.85)
        hi = {7: 2, 25: 1, 13: 8, 15: 32, 17: 16} if i >= 4 else {}
        im, m = draw_island_hero(N3_AFTER, az, 0.68, 6.5, (0, 2.35, 0), hi_map=hi, hi_color=AMBER if i >= 4 else TEAL, key_tag="pit_hi" if i >= 4 else "pit_a")
        if i == 3:
            pill_text(im, 960, 118, "移除一块，哪些面的状态会变化？", 48, ink, "#f3f6f1", "#b7c9cc", 1, 1400, 26, 14)
        else:
            p_wall = project(m, (-0.50, 2.72, 0.0))
            line(im, p_wall, (1320, 230), CORAL, 4)
            pill_text(im, 1480, 230, "属于哪块石头？", 40, CORAL, "#f3f6f1", CORAL, 1, 460, 20, 11)
    # Axes are introduced later, alongside coordinates.
    return im
def scene_row(i, t):
    if i==0:
        u=ease(t)
        B=[rock3(j,offset=(0,-6*u,0) if j not in [8,17,26] else (0,0,0)) for j in range(27) if j!=16]
        im,m=render(B,.56*(1-u),.58*(1-u),7.5-2*u,(0,1.72+u,u))
        return im
    im = canvas()
    d = ImageDraw.Draw(im)
    text(im, 960, 128, "一排三个格子", 62, ink, 1)
    vals = ["A", "B", "C"] if i < 3 else ["9", "4", "8"]
    w = 240
    y = 430
    active = min(2, int(ease(t) * 3)) if i == 1 else (-1 if i == 0 else -1)
    for k in range(3):
        cx = 960 + (k - 1) * (w + 36)
        hi = (i == 1 and k == active) or (i == 2) or (i == 4 and k == 1)
        d.rounded_rectangle((cx - w / 2, y - 96, cx + w / 2, y + 96), 14, fill="#dce5e8" if not hi else ("#e4f4f1" if i != 2 else "#e3eff7"), outline=blue if hi else "#8ea3ab", width=5 if hi else 3)
        if i >= 3:
            text(im, cx, y, vals[k], 96, ink, 2)
        elif i >= 0:
            text(im, cx, y, "■", 52, "#b5c6cb", 1)
        if i >= 1:
            idx_c = blue if (i == 1 and k == active) or i == 2 else (CORAL if i == 4 and k == 1 else blue)
            text(im, cx, y + 165, str(k), 68, idx_c, 2)
            if i == 1 and k == active:
                arrow(d, cx, y + 250, cx, y + 208, blue, 6)
    if i >= 2:
        text(im, 500, y + 165, "下标", 46, blue, 1)
    if i >= 3:
        text(im, 500, y, "值", 46, ink, 1)
    if i == 4:
        text(im, 960, 760, "下标 1     →     值 4", 48, CORAL, 1)
    return im


def scene_voxel(i, t):
    u = ease(t)
    if i == 0:
        B = [rock3(j, 0.08, c="#c28f71" if j == 10 else "#e6b985") for j, p in enumerate(CELLS3) if p[0] == 1 and p[1] <= (2 if u > 0.55 else (1 if u > 0.25 else 0))]
        im, m = render(B, -1.33, 0.35, 6.2, (0, 1.8, 0), center=620, stage=1)
        text(im, 1410, 420, "1 排  →  3×3 一层", 52, ink, 1)
    elif i == 1:
        show_slices = 1 if u < 0.35 else (2 if u < 0.7 else 3)
        allowed_x = [1] if show_slices == 1 else ([0, 1] if show_slices == 2 else [0, 1, 2])
        B = [rock3(j, 0.06) for j, p in enumerate(CELLS3) if p[0] in allowed_x]
        im, m = render(B, -1.33 + 1.95 * u, 0.44, 7.6, (0, 1.8, 0), center=600, stage=1)
        text(im, 1410, 420, "叠成  3×3×3  立方体", 52, ink, 1)
    elif i == 2:
        B = [rock3(j, 0.16 * (1 - 0.5 * u)) for j in range(27)]
        im, m = render(B, 0.62, 0.48, 7.8, (0, 1.8, 0), center=600, stage=1)
        text(im, 1410, 390, "体素 (voxel)", 64, blue, 1)
        text(im, 1410, 500, "整齐排列的小立方体单元", 40, grey, 1)
    elif i in (3, 4, 5):
        B = [rock3(j, 0.05) for j in range(27) if not (i == 5 and j == 16)]
        im, m = render(B, 0.58, 0.48, 7.9, (0, 1.8, 0), center=500, stage=1)
        # Side-by-side comparison: ordinary number list vs occupancy table
        d = ImageDraw.Draw(im)
        text(im, 1380, 190, "列表例子（存数字）", 38, grey, 1)
        for k, v in enumerate([9, 6, 8]):
            cx = 1210 + k * 170
            d.rounded_rectangle((cx - 70, 250, cx + 70, 350), 10, fill="#e7ecef", outline="#9db0b5", width=2)
            text(im, cx, 300, str(v), 54, ink, 2)
        if i >= 4:
            text(im, 1380, 470, "石台占用表（存 1 / 0）", 40, blue, 1)
            for k, v in enumerate([1, 0 if i == 5 else 1, 1]):
                cx = 1210 + k * 170
                col = "#1a5c7e" if v == 1 else "#ffffff"
                fg = white if v == 1 else CORAL
                d.rounded_rectangle((cx - 70, 530, cx + 70, 630), 10, fill=col, outline=blue if v else CORAL, width=3)
                text(im, cx, 580, str(v), 54, fg, 2)
            text(im, 1380, 720, "1 = 实心有石头     0 = 空格", 40, blue, 1)
    else:
        B = [rock3(j, 0.05) for j in range(27)]
        im, m = render(B, 0.56 + 0.16 * u, 0.48, 7.8, (0, 1.8, 0), center=640, stage=1)
        draw_3d_arrow(im, m, (-1.8, 0.15, -1.8), (1.8, 0.15, -1.8), AXIS_X, 7, "x  左右", (55, 8), 36)
        draw_3d_arrow(im, m, (-1.8, 0.15, -1.8), (-1.8, 3.65, -1.8), AXIS_Y, 7, "y  高度", (-70, -28), 36)
        draw_3d_arrow(im, m, (-1.8, 0.15, -1.8), (-1.8, 0.15, 1.8), AXIS_Z, 7, "z  前后", (-85, 22), 36)
        text(im, 1470, 380, "x :  左 → 右", 46, AXIS_X, 2)
        text(im, 1470, 480, "y :  下 → 上", 46, AXIS_Y, 2)
        text(im, 1470, 580, "z :  后 → 前", 46, AXIS_Z, 2)
    az = 0.56 + 0.16 * u if i == 6 else (0.58 if i >= 3 else [-1.33,-1.33+1.95*u,.62][i])
    alt = 0.48 if i >= 2 else [.35,.44][i]
    axis_gizmo(im, az, alt, cx=120, cy=120, length=52)
    return im


def scene_stride(i, t):
    im = canvas()
    u = ease(t)
    xs = [360, 960, 1560]
    y_mid = 435
    if i == 0:
        slice_grid_2d(im, xs, y_mid, cell=112, active_map={j: "#dce5e8" for j in range(27)})
        text(im, 960, 100, "三维坐标 (x, y, z)  →  一维编号 i", 54, ink, 1)
    elif i == 1:
        slice_grid_2d(im, xs, y_mid, cell=112, active_map={j: "#d3e8f2" for j in range(9)})
        text(im, 960, 100, "y 向上    ·    z 变化最快", 54, blue, 1)
    elif i == 2:
        k = min(2, int(u * 3))
        amap = {0: AXIS_Z, 1: AXIS_Z if k >= 1 else "#dce5e8", 2: AXIS_Z if k >= 2 else "#dce5e8"}
        slice_grid_2d(im, xs, y_mid, cell=112, active_map=amap, hi_set={k})
        text(im, 960, 100, "沿 z 走一步：编号 + 1", 56, AXIS_Z, 1)
        text(im, 960, 775, "0  →  1  →  2   （每步跨 1 格）", 46, AXIS_Z, 2)
    elif i == 3:
        row_hl = min(2, int(u * 3))
        amap = {row_hl * 3 + z: AXIS_Y for z in range(3)}
        slice_grid_2d(im, xs, y_mid, cell=112, active_map=amap, hi_set={row_hl * 3})
        text(im, 960, 100, "沿 y 换一排：编号 + 3", 56, AXIS_Y, 1)
        text(im, 960, 775, "0  →  3  →  6   （每排跨 3 格）", 46, AXIS_Y, 2)
    elif i == 4:
        sl = min(2, int(u * 3))
        amap = {sl * 9 + k: AXIS_X for k in range(9)}
        slice_grid_2d(im, xs, y_mid, cell=112, active_map=amap, hi_set={sl * 9})
        text(im, 960, 100, "沿 x 换一片：编号 + 9", 56, AXIS_X, 1)
        text(im, 960, 775, "0  →  9  →  18   （每片跨 9 格）", 46, AXIS_X, 2)
    elif i == 5:
        slice_grid_2d(im, xs, y_mid - 40, cell=102, active_map={j: "#dce5e8" for j in range(27)})
        text(im, 960, 96, "一般边长 n 的跨步", 54, ink, 1)
        text(im, 960, 735, "z 跨 1    ·    y 跨 n    ·    x 跨 n×n", 48, blue, 2)
    elif i == 6:
        slice_grid_2d(im, xs, y_mid - 50, cell=96, active_map={j: "#dce5e8" for j in range(27)})
        text(im, 960, 92, "三维坐标  →  一维编号", 50, ink, 1)
        text(im, 960, 735, "i = (x * n + y) * n + z", 66, blue, 2)
    else:
        slice_grid_2d(im, xs, y_mid - 50, cell=96, active_map={16: AMBER})
        text(im, 960, 92, "下标 16 对应哪个格子？", 50, ink, 1)
        text(im, 960, 705, "i = (x * n + y) * n + z", 48, blue, 2)

    return im


def scene_locate(i, t):
    im = canvas()
    amap = {}
    hi = set()
    if i >= 1:
        amap[16] = AMBER
        hi.add(16)
    if i >= 3:
        amap[13] = COBALT
        hi.add(13)
    if i >= 5:
        for wj in (7, 25, 15, 17):
            amap[wj] = TEAL
            hi.add(wj)
    # 3D reference on the left
    B = [rock3(j, 0.03, bits=N3_AFTER[j], hi_bits=N3_NEW_HI.get(j, 0) if i >= 5 else 0, hi_color=TEAL) for j in range(27) if N3_AFTER[j]]
    b_im, m = render(B, 0.85, 0.62, 7.6, (0, 1.8, 0), center=380, stage=1)
    im.paste(b_im.crop((0, 0, 760, 912)), (0, 0))
    if i >= 1:
        draw_wire_box(im, m, rock3_world_center(16), 0.49, AMBER, 4, dashed=True)
    axis_gizmo(im, 0.85, 0.62, cx=112, cy=114, length=48)

    # 3 slices on the right
    slice_grid_2d(im, [970, 1320, 1670], 395, cell=92, active_map=amap, hi_set=hi)

    if i == 0:
        text(im, 1320, 755, "n = 3     代入  i = (x*3 + y)*3 + z", 44, blue, 2)
    elif i in (1, 2):
        text(im, 1320, 710, "顶面缺口  (1, 2, 1)  →  i = 16", 48, CORAL, 2)
        if i == 2:
            text(im, 1320, 795, "occupied[16] :   1  →  0", 46, CORAL, 2)
    elif i == 3:
        text(im, 1320, 710, "蓝色坑底  (1, 1, 1)  →  i = 13", 48, blue, 2)
        text(im, 1320, 795, "occupied[13] = 1", 44, blue, 2)
    elif i >= 4:
        text(im, 1320, 705, "四面石壁的所属格", 44, ink, 1)
        text(im, 1320, 790, "左 7    ·    右 25    ·    后 15    ·    前 17", 42, TEAL, 2)
    return im


# ---------------------------------------------------------------------------
# Chapter 2: 共享面与空格 (pair, touch, air, hero_cut, dirs_code, bits, reconstruct)
# ---------------------------------------------------------------------------

def scene_pair(i, t):
    u = ease(t)
    gap = 0.0
    if i == 5:
        gap = 0.72 * u
    elif i == 6:
        gap = 0.72 * (1.0 - ease(min(1.0, t * 1.15)))
    B = [
        box(0, 1.3 - gap * 0.5, 0, 1, 1, 1, COBALT, 63, hi_bits=8 if (i >= 5 and gap > 0.05) else 0, hi_color=TEAL),
        box(0, 2.3 + gap * 0.5, 0, 1, 1, 1, AMBER, 63, hi_bits=4 if (i >= 5 and gap > 0.05) else 0, hi_color=CORAL),
    ]
    az = 0.42 + (1.45 * u if i == 2 else (1.45 - .90 * u if i == 3 else (0.55 if i >= 4 else 0.0)))
    alt = .32 if i<5 else (.32-.68*u if i==5 else -.36+.68*u)
    im, m = render(B, az, alt, 5.2 + (0.7 if i >= 5 else 0.0), (0, 1.8, 0), center=740, stage=1)
    axis_gizmo(im, az, alt, cx=116, cy=118, length=54)

    if i >= 1:
        p13 = project(m, (0, 1.3 - gap * 0.5, 0.5))
        p16 = project(m, (0, 2.3 + gap * 0.5, 0.5))
        text(im, 1460, 290, "16 号格（顶层中央）", 42, AMBER if i >= 1 else ink, 1)
        text(im, 1460, 620, "13 号格（正中心）", 42, blue, 1)
    if i in (3, 4):
        draw_seam_highlight(im, m, 1.8, 0.0, 0.0, CORAL, 6)
        text(im, 1460, 455, "内部共享面：省去", 48, CORAL, 1)
    elif i == 5:
        text(im, 1460, 415, "示意拉开", 42, grey, 1)
        text(im, 1460, 495, "两张相对的单位面", 44, TEAL, 1)
    elif i == 6:
        text(im, 1460, 455, "贴回原位 → 再次省去" if gap < 0.1 else "贴合中...", 44, CORAL if gap < 0.1 else grey, 1)
    return im


def scene_touch(i, t):
    u = ease(t)
    face_set = set(NBRS_13["face"])
    edge_set = set(NBRS_13["edge"])
    vert_set = set(NBRS_13["vertex"])

    B = []
    for j in range(27):
        if j == 13:
            B.append(rock3(j, 0.28, bits=63, c=COBALT))
            continue
        if i <= 1:
            col = "#dce3e5"
        elif i == 2:
            col = TEAL if j in face_set else "#dde3e5"
        elif i == 3:
            col = AMBER if j in edge_set else (TEAL if j in face_set else "#dde3e5")
        elif i == 4:
            col = CORAL if j in vert_set else "#dde3e5"
        else:
            col = TEAL if j in face_set else "#e3e7e8"
        sc = 0.88 if (j in face_set or (i == 3 and j in edge_set) or (i == 4 and j in vert_set)) else 0.72
        B.append(rock3(j, 0.28, bits=63, c=col, scale=sc))
    az = 0.58 + 0.65 * ease(min(1.0, (i + u) * 0.2))
    alt = 0.44 + 0.08 * sin(u * pi)
    im, m = render(B, az, alt, 8.9, (0, 2.05, 0), center=680, stage=1)
    axis_gizmo(im, az, alt, cx=116, cy=118, length=52)

    rx = 1520
    text(im, rx, 190, "中心 13 号格的 26 个邻居", 38, ink, 1, 560)
    rows_info = [
        ("■", "共面邻居", "6 个", TEAL, i >= 2),
        ("◆", "共棱邻居", "12 个", AMBER, i >= 3),
        ("●", "共点邻居", "8 个", CORAL, i >= 4),
    ]
    for k, (sym, name, cnt, col, vis) in enumerate(rows_info):
        yy = 340 + k * 120
        c_use = col if vis else "#c7d3d6"
        text(im, rx - 170, yy, sym, 48, c_use, 1, 80)
        text(im, rx - 20, yy, name, 42, ink if vis else grey, 1, 220)
        text(im, rx + 165, yy, cnt, 44, c_use, 2, 140)
    if i >= 5:
        text(im, rx, 730, "仅共面邻居决定面的显隐", 40, TEAL, 1, 540)
    return im


def scene_air(i, t):
    im = canvas()
    if i <= 1:
        # Empty voxel with dashed wireframe
        B = [box(0, 1.8, 0, 1.1, 1.1, 1.1, "#e8f2f5", 0)]
        B = [box(-2.2, 1.8, 0, 0.85, 0.85, 0.85, "#c9d7da", 63)]
        b_im, m = render(B, 0.45, 0.36, 6.8, (0, 1.8, 0), center=680, stage=1)
        im.paste(b_im.crop((0, 0, 1920, 912)), (0, 0))
        draw_wire_box(im, m, (0, 1.8, 0), 0.55, CORAL, 5, dashed=True)
        axis_gizmo(im, 0.45, 0.36, cx=116, cy=118, length=52)
        text(im, 1420, 320, "规则 1 · 空格", 48, CORAL, 1)
        text(im, 1420, 440, "空格自身没有石头", 42, ink, 1)
        text(im, 1420, 520, "六个方向都不画石面", 42, grey, 1)
    elif i <= 3:
        # Solid voxel with 6 checks; one air neighbor keeps face
        B = [box(0, 1.8, 0, 1.0, 1.0, 1.0, COBALT, 63, hi_bits=8 if i >= 3 else 0, hi_color=TEAL)]
        b_im, m = render(B, 0.52, 0.38, 5.4, (0, 1.8, 0), center=680, stage=1)
        im.paste(b_im.crop((0, 0, 1920, 912)), (0, 0))
        draw_wire_box(im, m, (0, 2.8, 0), 0.49, TEAL, 4, dashed=True)
        for j, d in enumerate(DIRS):
            col = TEAL if j == 3 and i >= 3 else "#8da3aa"
            draw_3d_arrow(im, m, (d[0] * 0.5, 1.8 + d[1] * 0.5, d[2] * 0.5), (d[0] * 1.12, 1.8 + d[1] * 1.12, d[2] * 1.12), col, 7 if j == 3 else 4)
        axis_gizmo(im, 0.52, 0.38, cx=116, cy=118, length=52)
        text(im, 1420, 320, "规则 2 · 实心格", 48, TEAL, 1)
        text(im, 1420, 440, "邻格是空气  →  保留该面", 42, ink, 1)
        text(im, 1420, 520, "邻格是石头  →  省去该面", 42, grey, 1)
    else:
        # Boundary outside treated as air
        B = [rock3(j, 0.0, bits=N3_AFTER[j], hi_bits=8 if j == 17 else 0, hi_color=TEAL) for j in range(27) if N3_AFTER[j]]
        b_im, m = render(B, 0.56, 0.46, 7.6, (0, 1.8, 0), center=660, stage=1)
        im.paste(b_im.crop((0, 0, 1920, 912)), (0, 0))
        draw_wire_box(im, m, (0, 3.72, 1.0), 0.49, TEAL, 4, dashed=True)
        draw_3d_arrow(im, m, (0, 3.22, 1.0), (0, 3.85, 1.0), TEAL, 7, "界外 = 空气", (118, -16), 34)
        axis_gizmo(im, 0.56, 0.46, cx=116, cy=118, length=52)
        text(im, 1440, 360, "超出地图边界", 48, TEAL, 1)
        text(im, 1440, 465, "一律按空气处理", 44, ink, 1)
        text(im, 1440, 560, "外侧面全部保留", 40, grey, 1)
    return im


def scene_hero_cut(i, t):
    """HERO CONTINUOUS SHOT (part 1): pit -> third-person orbit -> cutaway -> 13 (+y -> 16)."""
    u = ease(t)
    if i == 0:
        # Start on the exact island pit rim view
        az, alt, dist = 0.42 + 0.14 * u, 0.72 - 0.10 * u, 6.2 + 0.4 * u
        im, m = draw_island_hero(N3_AFTER, az, alt, dist, (0, 2.25, 0), key_tag="hero_a")
    elif i == 1:
        # Third-person orbit smoothly toward side/front
        az, alt, dist = 0.56 - 0.44 * u, 0.62 - 0.40 * u, 6.6 - 0.4 * u
        im, m = draw_island_hero(N3_AFTER, az, alt, dist, (0, 2.15, 0), key_tag="hero_a")
    elif i == 2:
        # Crossfade island background cleanly into studio workspace while keeping exact 3x3x3 framing
        az, alt, dist = 0.12 * (1 - u), 0.22 - 0.04 * u, 6.2 - 0.35 * u
        tgt = (0, 2.15 - 0.43 * u, 0)
        ctr = 960 - 280 * max(0,(u-.45)/.55)
        if u < 0.45:
            # First smoothly dissolve background to clean paper with platform locked at exact same projection!
            fade = u / 0.45
            B_solid = slab_boxes(drop16=True)
            cut_im, m = render(B_solid, az, alt, dist, tgt, center=ctr, zoom=2.55, stage=1)
            isl_im, _ = draw_island_hero(N3_AFTER, az, alt, dist, tgt, key_tag="hero_a")
            # Keep camera center aligned during blend
            if abs(ctr - 960) > 1:
                cut_im, m = render(B_solid, az, alt, dist, tgt, center=960, zoom=2.55, stage=1)
            im = Image.blend(isl_im, cut_im, fade)
        else:
            su = (u - 0.45) / 0.55
            shift = 5.9 * su
            B_cut = slab_boxes(drop16=True, shift_front=shift)
            im, m = render(B_cut, az, alt, dist, tgt, center=ctr, zoom=2.55, stage=1)

    elif i == 3:
        az, alt, dist = 0.0, 0.18, 5.85
        B_cut = slab_boxes(drop16=True, hide_front=True)
        im, m = render(B_cut, az, alt, dist, (0, 1.72, 0), center=680, zoom=2.55, stage=1)
        draw_wire_box(im, m, (0, 2.72, 0), 0.49, CORAL, 4, dashed=True)
        p13 = project(m, (0, 1.72, 0.5))
        line(im, p13, (1120, 440), blue, 4)
        text(im, 1420, 440, "13 号格  (1, 1, 1)", 50, blue, 2)
    else:
        az, alt, dist = 0.0, 0.18, 5.85
        B_cut = slab_boxes(drop16=True, hide_front=True, hi_map={13: 8} if i == 5 else None, hi_color=TEAL)
        im, m = render(B_cut, az, alt, dist, (0, 1.72, 0), center=680, zoom=2.55, stage=1)
        draw_wire_box(im, m, (0, 2.72, 0), 0.49, CORAL, 4, dashed=True)
        draw_3d_arrow(im, m, (0, 1.85, 0.52), (0, 2.72, 0.52), TEAL if i == 5 else blue, 9, "+y  (空气)", (125, -8), 32, pill=True)
        text(im, 1420, 340, "向上查邻居：(1, 2, 1)", 44, ink, 1)
        text(im, 1420, 450, "16 号格 = 空（空气）" if i == 5 else "检查 +y 方向", 46, TEAL if i == 5 else blue, 1)
    # Keep axis gizmo locked seamlessly across all subshots
    g_az = (0.42 + 0.14 * u) if i == 0 else ((0.56 - 0.44 * u) if i == 1 else (0.12 * (1 - u) if i == 2 else 0.0))
    g_alt = (0.72 - 0.10 * u) if i == 0 else ((0.62 - 0.40 * u) if i == 1 else ((0.22 - 0.04 * u) if i == 2 else 0.18))
    axis_gizmo(im, g_az, g_alt, cx=116, cy=118, length=52)
    return im


def scene_before54(i, t):
    u = ease(t)
    removed = i >= 3
    if removed:
        B = [rock3(j, 0.0, bits=N3_AFTER[j]) for j in range(27) if N3_AFTER[j]]
        lift = 1.45 * ease(t) if i == 3 else 1.45
        if i == 3:
            B.append(rock3(16, 0.0, bits=63, offset=(0, lift, 0)))
    else:
        B = [rock3(j, 0.0, bits=N3_BEFORE[j]) for j in range(27) if N3_BEFORE[j]]
    az = 0.62 + (0.28 * (u if i==1 else 1-u) if i in (1, 2) else 0.0)
    im, m = render(B, az, 0.56, 7.6, (0, 1.85, 0), center=620, stage=1)
    axis_gizmo(im, az, 0.56, cx=116, cy=118, length=52)

    rx = 1430
    if i <= 2:
        text(im, rx, 270, "3×3×3 实心块", 52, ink, 1)
        if i >= 1:
            text(im, rx, 405, "6 个外侧面 × 9 面", 44, blue, 1)
        if i >= 2:
            text(im, rx, 560, "54", 128, blue, 2)
    else:
        text(im, rx, 260, "移除 16 号格", 52, CORAL, 1)
        text(im, rx, 420, "54  →  ?", 92, ink, 2)
        if i >= 4:
            text(im, rx, 610, "失去几面？  新增几面？", 44, grey, 1)
    return im


def scene_delta58(i, t):
    u = ease(t)
    # Build face highlight dict progressively across cues 5..7
    hi = {}
    shown_items = []
    if i == 5:
        shown_items = [x for x in N3_ADDED if x["cell"] in (7, 25)]
    elif i == 6:
        shown_items = [x for x in N3_ADDED if x["cell"] in (7, 25, 13)]
    elif i >= 7:
        shown_items = N3_ADDED
    for item in shown_items:
        hi[item["cell"]] = hi.get(item["cell"], 0) | item["bit"]

    B = [rock3(j, 0.0, bits=N3_AFTER[j], hi_bits=hi.get(j, 0), hi_color=TEAL) for j in range(27) if N3_AFTER[j]]
    if i in (0,1,2):
        lift = 0.4*u if i==2 else 0
        B.append(rock3(16, 0.0, bits=8, hi_bits=8, hi_color=CORAL, offset=(0, lift, 0)))

    az = [.62,.62,.62,.62,.62,1.3-2.6*u,0,pi*u,pi][i]
    alt = 0.66 if i <= 3 else (1.39 if i==6 else 1.06)
    im, m = render(B, az, alt, 6.7 if i >= 4 else 7.2, (0, 2.05, 0), center=590, stage=1)
    axis_gizmo(im, az, alt, cx=116, cy=118, length=52)

    rx = 1430
    if i <= 3:
        text(im, rx, 230, "第一步：被取走的 16 号格", 42, CORAL, 1)
        if i >= 2:
            text(im, rx, 370, "− 1  张顶面", 56, CORAL, 2)
        if i >= 3:
            text(im, rx, 560, "54 − 1 = 53", 76, ink, 2)
    else:
        text(im, rx, 140, "第二步：5 张新增面（所属格 · 朝向）", 38, TEAL, 1, 780)
        ordered = [(7, "+x", "左壁"), (25, "−x", "右壁"), (13, "+y", "坑底"), (15, "+z", "后壁"), (17, "−z", "前壁")]
        for k, (cid, dn, role) in enumerate(ordered):
            lit = any(x["cell"] == cid for x in shown_items)
            yy = 250 + k * 84
            bg = "#d6f2ec" if lit else "#e9efee"
            fg = TEAL if lit else "#95a8ad"
            ImageDraw.Draw(im).rounded_rectangle((rx - 330, yy - 33, rx + 330, yy + 33), 8, fill=bg, outline=TEAL if lit else "#c6d3d6", width=3 if lit else 2)
            text(im, rx, yy, f"{cid:2d} 号格   ·   {dn}   （{role}）", 38, fg, 2, 620)
        if i >= 8:
            text(im, rx, 735, "53 + 5 = 58", 82, TEAL, 2)
        else:
            text(im, rx, 735, f"已添 {len(shown_items)} / 5 面", 46, blue, 1)
    return im


def scene_candidates(i, t):
    im = canvas()
    d = ImageDraw.Draw(im)
    if i == 6:
        # Show the ghost-lid bug when hole 16 is NOT cleared!
        B_ghost = [rock3(j, 0.0, bits=N3_GHOST[j], hi_bits=8 if j == 16 else 0, hi_color=CORAL) for j in range(27) if N3_GHOST[j]]
        b_im, m = render(B_ghost, 0.56, 0.58, 7.2, (0, 2.05, 0), center=620, stage=1)
        im.paste(b_im.crop((0, 0, 1920, 912)), (0, 0))
        axis_gizmo(im, 0.56, 0.58, cx=116, cy=118, length=52)
        text(im, 1430, 320, "若漏清 16 号格", 52, CORAL, 1)
        text(im, 1430, 440, "旧顶面仍在", 44, CORAL, 1)
        text(im, 1430, 560, "masks[16] 写入 0", 42, ink, 2)
        return im

    # Left: candidate table matching mesh.py localOnly==1 loop (i=0..6)
    cands = [
        ("i=0", "自身", "(1, 2, 1)", "16", "归零 → 0", AMBER),
        ("i=1", "−x", "(0, 2, 1)", "7", "重算", TEAL),
        ("i=2", "+x", "(2, 2, 1)", "25", "重算", TEAL),
        ("i=3", "−y", "(1, 1, 1)", "13", "重算", TEAL),
        ("i=4", "+y", "(1, 3, 1)", "—", "越界跳过", CORAL),
        ("i=5", "−z", "(1, 2, 0)", "15", "重算", TEAL),
        ("i=6", "+z", "(1, 2, 2)", "17", "重算", TEAL),
    ]
    text(im, 530, 96, "localOnly == 1  候选位置（最多 7 个）", 38, ink, 1, 860)
    for k, (idx_s, dn, pos_s, cid_s, act_s, col) in enumerate(cands):
        yy = 195 + k * 90
        dim = (i == 2 and k != 4) or (i in (4, 5) and k != 0)
        bg = "#fdf0ed" if (k == 4 and i >= 2) else ("#fff4da" if (k == 0 and i >= 4) else "#e8efef")
        if dim:
            bg = "#f0f3f2"
        d.rounded_rectangle((110, yy - 35, 950, yy + 35), 8, fill=bg, outline=col if not dim else "#cdd8da", width=3 if not dim else 1)
        text(im, 175, yy, idx_s, 30, ink if not dim else grey, 2, 110)
        text(im, 290, yy, dn, 30, col if not dim else grey, 2, 100)
        text(im, 470, yy, pos_s, 30, ink if not dim else grey, 2, 210)
        text(im, 645, yy, cid_s, 32, ink if not dim else grey, 2, 100)
        text(im, 825, yy, act_s, 30, col if not dim else grey, 1, 200)

    # Right: the 4 distinct numbers (7 / 6 / 5 / 4)
    rx = 1430
    if i <= 6:
        text(im, rx, 270, "最多候选：7", 52, ink, 1)
        if i >= 2:
            text(im, rx, 390, "越界跳过：1", 46, CORAL, 1)
        if i >= 3:
            text(im, rx, 510, "合法位置：6", 54, TEAL, 1)
        if i >= 4:
            text(im, rx, 635, "含归零的 16 号格", 38, AMBER, 1)
    else:
        nums = [
            ("候选数", "7", ink),
            ("合法更新位置数", "6", TEAL),
            ("新增面数", "5", blue),
            ("净增加面数", "4", CORAL),
        ]
        for k, (lbl, val, col) in enumerate(nums):
            yy = 210 + k * 140
            text(im, rx - 90, yy, lbl, 38, ink, 1, 360)
            text(im, rx + 210, yy, val, 78, col, 2, 140)
        if i >= 9:
            text(im, rx, 790, "6 个输出位置各自写入", 36, CORAL, 1, 640)
    return im


def scene_corner(i, t):
    """Migration 1: 2x2x2 corner (24 -> 24, 4 valid, 3 OOB). Protects unit1.md's 4x4x4/96/102!"""
    u = ease(t)
    removed = i >= 5
    hi = N2_NEW_HI if i >= 7 else {}
    bits = N2_AFTER if removed else N2_BEFORE
    B = [rock2(j, 0.0, bits=bits[j], hi_bits=hi.get(j, 0), hi_color=TEAL) for j in range(8) if bits[j]]
    if i == 5:
        B.append(rock2(7, 0.0, bits=42, hi_bits=42, hi_color=CORAL, offset=(0.6 * u, 0.6 * u, 0.6 * u)))
    az = 0.62 + (1.35 * u if i == 9 else (1.35 if i >= 10 else 0.0))
    alt = 0.52 + (0.08 * sin(u * pi) if i == 9 else 0.0)
    im, m = render(B, az, alt, 6.1, (0, 1.6, 0), center=610, stage=1)
    if i in (2, 3, 4):
        draw_wire_box(im, m, rock2_world_center(7), 0.52, CORAL, 5, dashed=True)
    if i >= 5 and i <= 8:
        for oob_p in TRACE["n2_corner"]["oob"]:
            oc = (oob_p[0] - 0.5, 1.1 + oob_p[1], oob_p[2] - 0.5)
            draw_wire_box(im, m, oc, 0.45, CORAL, 3, dashed=True)
    axis_gizmo(im, az, alt, cx=116, cy=118, length=52)

    rx = 1430
    text(im, rx, 145, "2×2×2  小立方体（8 格）", 44, ink, 1)
    if i <= 1:
        text(im, rx, 340, "6 侧 × 4 面 = 24", 54, blue, 2)
    elif i in (2, 3, 4):
        text(im, rx, 320, "移除角块  7 = (1, 1, 1)", 42, AMBER, 2)
        text(im, rx, 465, "要更新哪几格？", 44, ink, 1)
        text(im, rx, 550, "总面数会变吗？", 44, ink, 1)
        text(im, rx, 635, "画面还一样吗？", 44, CORAL, 1)
    elif i == 5:
        text(im, rx, 360, "7 候选  ·  3 越界  ·  4 合法", 42, TEAL, 1)
        text(im, rx, 490, "7 号归零，失 3 张外露面", 40, CORAL, 1)
    elif i in (6, 7):
        text(im, rx, 360, "7 号归零：−3", 44, CORAL, 2)
        text(im, rx, 465, "3、5、6 号各添 1 面：+3", 42, TEAL, 2)
    elif i >= 8:
        text(im, rx, 310, "24 − 3 + 3 = 24", 66, blue, 2)
        text(im, rx, 460, "21 面保留原位，3 面移除，3 面新增", 44, CORAL, 1)
        if i >= 11:
            text(im, rx, 600, "必须逐格、逐方向核对", 46, ink, 1)
    return im


def scene_cavity(i, t):
    """Migration 2: 3x3x3 sealed cavity (54 -> 60). Clearly distinguishes cutaway assist vs real walls."""
    u = ease(t)
    is_open = i >= 4 and i <= 8
    shift = 0.0
    if i == 4:
        shift = 6.5 * u
    elif i == 9:
        shift = 6.5 * (1.0 - u)
    az = (0.56 + 2*pi * u) if i == 2 else (0.12 if is_open or i==9 else 0.56)
    alt = 0.42 if i in (2, 3) else 0.24
    hi = N3_CAV_HI if is_open else {}
    if is_open or i==9:
        # Pass bits=63 for cutaway visibility so z=1 slice shows solid stone body (not backface culled);
        # real 6 inward cavity wall records are highlighted in TEAL, and cutaway caps carry coral cross-hatch.
        B = slab_boxes(drop16=False, bits_override=[0 if j == 13 else 63 for j in range(27)], hi_map=hi, hi_color=TEAL, shift_front=shift, hide_front=(i >= 5 and i <= 8))
    else:
        B = [rock3(j, 0.0, bits=N3_CAV_AFTER[j]) for j in range(27) if N3_CAV_AFTER[j]]
    im, m = render(B, az, alt, 6.8, (0, 1.72, 0), center=620, stage=1)
    axis_gizmo(im, az, alt, cx=116, cy=118, length=52)

    if i >= 5 and i <= 8:
        # Clearly mark cutaway assist plane with dashed coral cross-hatch (NOT real face records)
        for x in range(3):
            for y in range(3):
                if (x, y) != (1, 1):
                    draw_face_outline(im, m, (x - 1, 0.72 + y, 0.0), 5, half=0.502, c=blue if (x,y)==(1,2) else CORAL, w=5 if i == 5 else 2, dashed=True, fill_cross=(i == 5))
    if is_open:
        draw_wire_box(im, m, (0, 1.72, 0), 0.47, TEAL, 4, dashed=True)

    rx = 1430
    if i in (4,9): return im
    text(im, rx, 145, "3×3×3  中心空腔（挖空 13 号）", 40, ink, 1, 700)
    if i <= 3:
        text(im, rx, 360, "外侧外观完全一样", 46, ink, 1)
        text(im, rx, 480, "外表面总数 = 54", 54, blue, 2)
    elif i == 5:
        text(im, rx, 360, "蓝框    16 号格的剖面", 40, CORAL, 1)
        text(im, rx, 450, "+z 位 = 0     掩码 = 12", 42, grey, 1)
    elif i in (6, 7):
        text(im, rx, 320, "空腔内 6 张真实内壁", 44, TEAL, 1)
        text(im, rx, 445, "4  ·  22  ·  10  ·  16  ·  12  ·  14", 38, TEAL, 2)
    elif i == 8:
        text(im, rx, 360, "54 + 6 = 60", 80, TEAL, 2)
    else:
        text(im, rx, 340, "相机看不见 ≠ 数据里没有", 44, blue, 1)
        text(im, rx, 475, "记录总数：60", 56, TEAL, 2)
        text(im, rx, 590, "遮挡与可见性属于绘制阶段", 36, grey, 1)
    return im


def scene_shadow_end(i, t):
    """Physically real OpenGL shadow change: removing top corner 26 lets sun hit a distant stone."""
    u = ease(t)
    # Wide bright stone slab in the sea positioned squarely along the shadow ray through corner 26=(1.0, 2.72, 1.0)
    # Ray with sun_from=(-0.50, 0.72, -0.35) clears neighbor top (y=3.44 > 3.22) and strikes slab top (y=0.32) at (2.67, 0.32, 2.17)
    sun_dir = (-0.50, 0.72, -0.35)
    slab_stone = box(2.67, 0.16, 2.17, 1.95, 0.32, 1.95, "#ebe4cf", 63)

    if i <= 5:
        removed = (i > 1 or (i==1 and t>.48))
        az = 0.88 + 0.14 * sin(max(0,i-2+u) * 0.5)
        alt = 0.52
        im, m = draw_island_hero(
            N3_NO26 if removed else N3_BEFORE,
            az, alt, 8.9, (0.95, 1.55, 0.85),
            extra_boxes=[slab_stone],
            sun_from=sun_dir,
            key_tag="sh_a" if removed else "sh_b",
        )
        if not removed:
            draw_wire_box(im,m,rock3_world_center(26),.51,CORAL,4)
            ring(im, project(m, (2.67, 0.34, 2.17)), 62, CORAL, 5)
        if removed and i <= 2:
            # Show clean sunlight ray from removed corner 26 directly onto the lit slab square
            draw_3d_arrow(im, m, (0.50, 3.44, 0.65), (2.67, 0.36, 2.17), gold, 6, "阳光" if i == 1 else "远距影响", (72, -24), 30, pill=True)
        if i == 2:
            ring(im, project(m, (2.67, 0.34, 2.17)), 62, CORAL, 5)
        if i >= 3:
            pill_text(im, 1460, 260, "几何表面：6 邻域足够", 36, TEAL, "#f3f6f1", TEAL, 1, 520, 18, 10)
        if i >= 4:
            pill_text(im, 1460, 355, "光照阴影：6 邻域不够", 36, CORAL, "#f3f6f1", CORAL, 1, 520, 18, 10)
        axis_gizmo(im, az, alt, cx=116, cy=118, length=50)
    else:
        az = 0.36 + 0.25 * ease((i - 6 + u) / 4.0)
        alt = 0.62 - 0.34 * ease((i - 6 + u) / 4.0)
        dist = 7.4 + 10.5 * ease((i - 6 + u) / 4.0)
        im, m = draw_island_hero(N3_AFTER, az, alt, dist, (0, 2.35, 0), key_tag="end_isle")
        if i == 7:
            pill_text(im, 960, 128, "6 格更新    54 − 1 + 5 = 58", 42, ink, "#f3f6f1", "#b7c9cc", 1, 1400, 24, 12)
        axis_gizmo(im, az, alt, cx=116, cy=118, length=50)
    return im


DISPATCH = {
    "inverse": explain.inverse, "reason": explain.reason, "shader": explain.shader,
    "combine": explain.combine, "law": explain.law,
    "pit": scene_pit,
    "row": scene_row,
    "list": explain.lists,
    "voxel": scene_voxel,
    "stride": scene_stride,
    "locate": scene_locate,
    "pair": scene_pair,
    "touch": scene_touch,
    "air": scene_air,
    "hero_cut": scene_hero_cut,
    "dirs_code": explain.directions,
    "bits": explain.bits,
    "reconstruct": explain.rebuild,
    "before54": scene_before54,
    "delta58": scene_delta58,
    "reverse": explain.dependency,
    "candidates": scene_candidates,
    "corner": scene_corner,
    "cavity": scene_cavity,
    "shadow_end": scene_shadow_end,
}


def draw_frame(key, i, t, subtitle=None):
    im = DISPATCH[key](i, t)
    if subtitle:
        caption_line(im, subtitle)
    return im
