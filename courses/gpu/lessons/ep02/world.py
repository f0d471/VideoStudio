"""Instanced voxel world renderer for EP02 with per-face mask & highlight control.

Extends EP01's "Tidal Lighthouse" OpenGL 4.3 aesthetic with:
- Exact per-face 6-bit mask rendering driven directly by trace.json
- Per-face highlight bitmask (e.g. newly exposed faces, removed face, cavity walls)
- Arbitrary side length n (2x2x2 corner migration, 3x3x3 main platform & cavity)
- Custom sun direction for physically real shadow-change shot in shadow_end
- Camera-locked 3D axis orientation gizmo (x/y/z) and safe-area label helper
"""
import functools
import itertools
import json
import math
import random
import sys
from math import cos, pi, sin
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageColor, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str((HERE / "../../research/film03").resolve()))
from common import (
    arrow,
    blue,
    canvas,
    ease,
    font,
    gold,
    grey,
    ink,
    jade,
    label,
    mix,
    paper,
    red,
    white,
)

TRACE = json.loads((HERE / "trace.json").read_text(encoding="utf8"))
CELLS3 = list(itertools.product(range(3), repeat=3))
CELLS2 = list(itertools.product(range(2), repeat=3))
DIRS = [(-1, 0, 0), (1, 0, 0), (0, -1, 0), (0, 1, 0), (0, 0, -1), (0, 0, 1)]
DIR_NAMES = ["−x", "+x", "−y", "+y", "−z", "+z"]
DIR_CN = ["左", "右", "下", "上", "后", "前"]
BIT_WEIGHTS = [1, 2, 4, 8, 16, 32]

# Accent colors specific to EP02 semantics (always paired with shape/position/text)
TEAL = "#13a88a"
AMBER = "#ffae23"
COBALT = "#269fec"
CORAL = "#e05a3c"
SLATE_LIGHT = "#dce5e6"
AXIS_X = "#cf4a36"
AXIS_Y = "#188f64"
AXIS_Z = "#176da8"
DARK_BG = "#10354b"

V = np.array
cache = functools.lru_cache


def norm(a):
    a = V(a, dtype=float)
    n = np.linalg.norm(a)
    return a if n == 0 else a / n


def basis(v):
    f = norm(v)
    up = V([0.0, 1.0, 0.0])
    if abs(np.dot(f, up)) > 0.995:
        up = V([0.0, 0.0, -1.0])
    r = norm(np.cross(f, up))
    return V([r, np.cross(r, f), f])


@cache(128)
def rgb(c):
    return tuple(i / 255.0 for i in ImageColor.getrgb(c))


def box(x, y, z, w, h, d, c, bits=63, hi_bits=0, hi_color="#13a88a"):
    """Return 14-float instance record: center(3), radius(3), color(3), bits, hi_bits, hi_rgb(3)."""
    return [x, y, z, w / 2, h / 2, d / 2, *rgb(c), float(bits), float(hi_bits), *rgb(hi_color)]


VS = """#version 430
in vec3 vertex, normal, center, radius, pigment, hiColor;
in float bits, hiBits;
uniform mat4 vp;
out vec3 N, P, C, Q, HC;
flat out int HI;
void main(){
    N = normal;
    Q = vertex;
    P = center + radius * vertex;
    C = pigment;
    HC = hiColor;
    int j = (N.y != 0. ? 2 : N.z != 0. ? 4 : 0) + (N.x + N.y + N.z > 0. ? 1 : 0);
    HI = (int(hiBits) & (1 << j)) != 0 ? 1 : 0;
    gl_Position = (int(bits) & (1 << j)) == 0 ? vec4(3., 3., 3., 1.) : vp * vec4(P, 1.);
}"""

FS = """#version 430
in vec3 N, P, C, Q, HC;
flat in int HI;
uniform mat4 sun;
uniform vec3 sunDir;
uniform vec3 eye;
uniform int stage;
uniform sampler2D shade;
out vec4 color;
float hash(vec3 p){
    p = fract(p * .1031);
    p += dot(p, p.yzx + 33.33);
    return fract((p.x + p.y) * p.z);
}
void main(){
    vec3 v = eye - P;
    if (dot(v, N) <= 0.) discard;
    vec3 u = (sun * vec4(P, 1.)).xyz * .5 + .5;
    float s = 0.;
    for (int i = -1; i <= 1; i++)
        for (int j = -1; j <= 1; j++)
            s += step(u.z - .0009, texture(shade, u.xy + vec2(i, j) / 2048.).r) / 9.;
    vec3 d = normalize(sunDir);
    vec3 a = abs(Q) * (1. - abs(N));
    float e = max(a.x, max(a.y, a.z));
    float g = hash(floor(P * vec3(9., 23., 10.)));
    vec3 baseC = HI == 1 ? HC : C;
    vec3 c = baseC * (.95 + .08 * g + .045 * (hash(floor(P * 4.)) - .5));
    vec3 litEnv = vec3(.52, .59, .76) + .08 * N.y;
    if (stage == 0) {
        litEnv = vec3(.48, .56, .74) + .08 * N.y;
    }
    vec3 ink = c * (litEnv + vec3(.66, .57, .40) * s * max(dot(d, N), 0.));
    if (HI == 1) {
        // Slight self-illumination & crisp inner frame so highlighted faces read clearly
        ink = mix(ink, baseC * 1.08, .28);
        float inner = smoothstep(.78, .85, e) * (1. - smoothstep(.89, .95, e));
        ink = mix(ink, vec3(1., .98, .88), inner * .85);
    }
    float edge = smoothstep(1. - max(.018, 1.35 * fwidth(e)), 1., e);
    ink = mix(ink, ink * .60 + .035, edge * .84);
    ink += vec3(.16, .13, .07) * s * pow(max(dot(normalize(d + normalize(v)), N), 0.), 20.);
    if (stage == 0) {
        if (P.y < .012 && N.y > .9) {
            float h = hash(floor(P * vec3(2., 1., 8.)));
            ink = mix(vec3(.035, .46, .63), vec3(.26, .85, .83), .23 + .36 * h + .18 * sin(P.z * .6) + .22 * s);
            ink += vec3(.52, .36, .21) * smoothstep(.973, 1., h);
        }
        ink = mix(ink, vec3(.75, .89, .97), smoothstep(11., 52., length(v)) * .97);
    }
    color = vec4(ink, 1.);
}"""


@cache(1)
def engine():
    g = gl.create_standalone_context(require=430)
    f = g.simple_framebuffer((1920, 912))
    z = g.depth_texture((2048, 2048))
    z.compare_func = ""
    shadow = g.framebuffer(depth_attachment=z)
    prog = g.program(vertex_shader=VS, fragment_shader=FS)
    depth = g.program(vertex_shader=VS, fragment_shader="#version 430\nvoid main(){}")
    verts = []
    for i, j in itertools.product(range(3), [-1, 1]):
        for x, y in [(-1, -1), (1, -1), (1, 1), (-1, -1), (1, 1), (-1, 1)]:
            verts.append([*np.roll([j, x, y], i), *np.roll([j, 0, 0], i)])
    b = g.buffer(V(verts, "f4").tobytes())
    ob = g.buffer(reserve=56 * 12000)
    main_vao = g.vertex_array(
        prog,
        [
            (b, "3f 3f", "vertex", "normal"),
            (ob, "3f 3f 3f 1f 1f 3f /i", "center", "radius", "pigment", "bits", "hiBits", "hiColor"),
        ],
    )
    depth_vao = g.vertex_array(
        depth,
        [
            (b, "3f 3f", "vertex", "normal"),
            (ob, "3f 3f 12x 1f 16x /i", "center", "radius", "bits"),
        ],
    )
    g.enable(gl.DEPTH_TEST)
    return g, f, z, shadow, prog, depth, ob, main_vao, depth_vao


def project(m, p):
    x, y, z, w = m @ V([*p, 1.0])
    if abs(w) < 1e-6:
        return 960, 456
    return round(960 + 960 * x / w), round(456 - 456 * y / w)


_last_key = None


def render(
    B,
    az,
    alt,
    dist,
    target=(0, 1.8, 0),
    center=960,
    zoom=2.55,
    stage=1,
    sun_from=(-0.75, 1.0, 0.48),
    bg_color=None,
    key=None,
):
    """Render instanced boxes to a 1920x1080 PIL Image (top 1920x912 is 3D, bottom 168px paper)."""
    global _last_key
    g, f, z, shadow, prog, depth, ob, main_vao, depth_vao = engine()
    sdir = norm(sun_from)
    data_key = (key, tuple(round(x, 4) for x in sdir)) if key is not None else None
    data = V(B, "f4").tobytes()
    if data_key is None or data_key != _last_key:
        _last_key = data_key if data_key is not None else hash(data)
        ob.write(data)
        sun = np.eye(4)
        sun[:3, :3] = np.diag([0.058, 0.058, 0.018]) @ basis(-sdir)
        shadow.use()
        shadow.clear(depth=1.0)
        depth["vp"].write(sun.T.astype("f4").tobytes())
        depth_vao.render(instances=len(B))
        prog["sun"].write(sun.T.astype("f4").tobytes())
        prog["sunDir"].value = tuple(sdir)
    eye = V(target, dtype=float) + dist * V([sin(az) * cos(alt), sin(alt), cos(az) * cos(alt)])
    m = np.eye(4)
    m[:3, :3] = basis(V(target, dtype=float) - eye)
    m[:3, 3] = -m[:3, :3] @ eye
    m = V([[zoom * 912 / 1920, 0, center / 960 - 1, 0], [0, zoom, 0, 0], [0, 0, 1.001, -0.12], [0, 0, 1, 0]]) @ m
    f.use()
    if bg_color is not None:
        f.clear(*rgb(bg_color))
    else:
        f.clear(*(rgb(paper) if stage else (0.52, 0.81, 0.97)))
    prog["eye"].value = tuple(eye)
    prog["stage"].value = stage
    prog["vp"].write(m.T.astype("f4").tobytes())
    z.use(0)
    main_vao.render(instances=len(B))
    im = canvas()
    im.paste(Image.frombytes("RGB", (1920, 912), f.read(), "raw", "RGB", 0, -1))
    return im, m


@cache(1)
def island_base():
    """Original EP01-compatible Tidal Lighthouse island world."""
    r = random.Random(187)
    B = []
    b = lambda *a: B.append(box(*a))
    b(0, -0.2, 0, 160, 0.4, 160, "#2088ab")
    for v in [-1, 1]:
        b(1.39 * v, 0.1, 0, 0.22, 0.24, 3, "#593c43")
    for cx, cz, size in [(-7, -6, 4.6), (6, -12, 5), (-17, -18, 6), (16, -7, 4), (0, -28, 8), (-6, 3, 2.1), (9, 2, 2)]:
        for i in range(-int(size), int(size) + 1):
            for j in range(-int(size), int(size) + 1):
                x, z = cx + i, cz + j
                l = size - math.hypot(i, j) + r.uniform(-0.7, 0.7)
                if l < 0:
                    continue
                h = 0.25 + int(l * (0.45 if cz == -6 else 1)) * 0.77
                b(x, h / 2 - 0.1, z, 1, h + 0.2, 1, r.choice(["#826281", "#5d506b", "#935e5a"]))
                b(x, h, z, 1, 0.23, 1, r.choice(["#e9c777", "#f7ca75"] if l < 0.85 else ["#93bc52", "#53a674", "#bad84c"]))
                if r.random() < 0.19 and l > 1 and (cz != -6 or l < 2):
                    s = r.uniform(0.64, 1.5)
                    b(x, h + s * 0.6, z, 0.21, s * 1.3, 0.23, "#6b3d30")
                    for a in range(3):
                        w = (1.22 - 0.33 * a) * s
                        b(x, h + (1.02 + a * 0.48) * s, z, w, 0.63 * s, w, ["#115668", "#178772", "#50af6f"][a])
                elif r.random() < 0.29:
                    b(x + 0.14, h + 0.22, z, 0.22, 0.28, 0.22, r.choice(["#ff7851", "#fff6bd"]))
    for x, z in [(-7, -6)]:
        for i in range(15):
            w = 2.15 - 0.055 * i
            b(x, 2 + i * 0.39, z, w, 0.4, w, "#ee492e" if i // 4 % 2 else "#fff1cf")
            if i in [2, 7, 12]:
                b(x, 2 + i * 0.39, z + w / 2, 0.32, 0.48, 0.1, "#18354d")
        for y, w, h, c in [
            (7.82, 2.45, 0.28, "#18354d"),
            (8.45, 1.45, 1, "#ffca42"),
            (9, 2, 0.25, "#a93525"),
            (9.3, 1.34, 0.4, "#de4234"),
            (9.6, 0.65, 0.27, "#ff6034"),
            (10, 0.09, 0.72, "#213044"),
        ]:
            b(x, y, z, w, h, w, c)
        for i, j in itertools.product([-1, 1], repeat=2):
            b(x + 0.71 * i, 8.45, z + 0.71 * j, 0.1, 1.1, 0.1, "#254054")
        b(x + 0.51, 10.24, z, 1, 0.4, 0.07, "#ec3624")
    for z in [-4, 4.5]:
        x = 3 if z < 0 else -3.4
        b(x, 0.24, z, 1.7, 0.36, 0.77, "#b34324")
        b(x, 1, z, 0.06, 2, 0.08, "#81472a")
        for i in range(6):
            b(x + 0.35 - i * 0.042, 0.65 + i * 0.215, z, 0.78 - i * 0.1, 0.21, 0.07, "#fff3c9")
    for i in range(44):
        b(r.uniform(-40, 40), r.uniform(7, 15), r.uniform(-41, -24), r.uniform(2, 10), r.uniform(0.42, 1.7), 3, "#fffbed")
    return B


def stone_color(j, highlight_hole=True):
    if highlight_hole and j == 16:
        return AMBER
    if j == 13:
        return COBALT
    return ["#c28f71", "#e6b985", "#fff1c2"][CELLS3[j][1]]


def rock3(j, spread=0.0, bits=63, c=None, hi_bits=0, hi_color=TEAL, offset=(0.0, 0.0, 0.0), scale=1.0):
    x, y, z = CELLS3[j]
    ox, oy, oz = offset
    return box(
        (x - 1) * (1 + spread * 0.21) + ox,
        0.72 + y * (1 + spread) + oy,
        (z - 1) * (1 + spread * 0.21) + oz,
        scale,
        scale,
        scale,
        c or stone_color(j),
        bits,
        hi_bits,
        hi_color,
    )


def rock2(j, spread=0.0, bits=63, c=None, hi_bits=0, hi_color=TEAL, offset=(0.0, 0.0, 0.0), scale=1.0):
    x, y, z = CELLS2[j]
    ox, oy, oz = offset
    base_c = AMBER if j == 7 else ["#c79b79", "#ebd0a3"][y]
    return box(
        (x - 0.5) * (1 + spread) + ox,
        1.1 + y * (1 + spread) + oy,
        (z - 0.5) * (1 + spread) + oz,
        scale,
        scale,
        scale,
        c or base_c,
        bits,
        hi_bits,
        hi_color,
    )


def rock3_world_center(j):
    x, y, z = CELLS3[j]
    return V([x - 1.0, 0.72 + y, z - 1.0])


def rock2_world_center(j):
    x, y, z = CELLS2[j]
    return V([x - 0.5, 1.1 + y, z - 0.5])


def _has_cjk_or_special(s):
    for ch in s:
        cp = ord(ch)
        if cp > 127 and ch not in "−×÷·≠≡≥≤":
            return True
    return False


def text(im, x, y, s, n=52, c=ink, b=1, w=1800):
    """Draw centered text with automatic font fallback so CJK/symbols never render tofu boxes."""
    s = str(s).replace("⇄", "←→").replace("↔", "←→")
    style = b
    if style == 2 and _has_cjk_or_special(s):
        style = 1
    label(im, x, y, s, n, c, style, w)


def pill_text(im, x, y, s, n=36, c=ink, bg="#f3f6f1", border="#b9c9cd", b=1, w=640, pad_x=20, pad_y=11):
    """Draw crisp text on a subtle rounded paper pill (for labels over busy 3D sea/stone)."""
    s = str(s).replace("⇄", "←→").replace("↔", "←→")
    style = 1 if (b == 2 and _has_cjk_or_special(s)) else b
    d = ImageDraw.Draw(im)
    sz = int(n)
    while sz > 18:
        f = font(sz, style)
        a, tp, u, bt = d.textbbox((0, 0), s, font=f)
        if u - a <= w:
            break
        sz -= 2
    tw, th = u - a, bt - tp
    cx = max(tw / 2 + pad_x + 12, min(1920 - tw / 2 - pad_x - 12, x))
    cy = max(th / 2 + pad_y + 12, min(896 - th / 2 - pad_y, y))
    d.rounded_rectangle(
        (cx - tw / 2 - pad_x, cy - th / 2 - pad_y, cx + tw / 2 + pad_x, cy + th / 2 + pad_y),
        10,
        fill=bg,
        outline=border,
        width=2,
    )
    d.text((round(cx - (a + u) / 2), round(cy - (bt + tp) / 2)), s, font=f, fill=c)
    return cx, cy


def draw_3d_arrow(im, m, p0, p1, c=blue, w=7, label_str=None, label_offset=(0, -34), label_size=34, pill=False):
    """Draw an arrow between two 3D points projected with m, optionally labeling the tip."""
    a = project(m, p0)
    b = project(m, p1)
    if math.hypot(b[0] - a[0], b[1] - a[1]) > 8:
        arrow(ImageDraw.Draw(im), a[0], a[1], b[0], b[1], c, w)
    if label_str:
        lx = max(72, min(1848, b[0] + label_offset[0]))
        ly = max(48, min(860, b[1] + label_offset[1]))
        if pill:
            pill_text(im, lx, ly, label_str, label_size, c, "#f7f9f5", c, 1, 220, pad_x=11, pad_y=6)
        else:
            text(im, lx, ly, label_str, label_size, c, 1, 220)
    return a, b


def line(im, p, q, c=ink, w=4):
    ImageDraw.Draw(im).line((*p, *q), c, w)


def dashed_line(im, p, q, c=red, w=4, dash=14, gap=10):
    d = ImageDraw.Draw(im)
    dx, dy = q[0] - p[0], q[1] - p[1]
    length = math.hypot(dx, dy)
    if length < 1:
        return
    ux, uy = dx / length, dy / length
    pos = 0.0
    while pos < length:
        end = min(length, pos + dash)
        d.line((p[0] + ux * pos, p[1] + uy * pos, p[0] + ux * end, p[1] + uy * end), c, w)
        pos += dash + gap


def dashed_poly(im, pts, c=CORAL, w=4, dash=14, gap=10):
    for a, b in zip(pts, pts[1:] + pts[:1]):
        dashed_line(im, a, b, c, w, dash, gap)


def ring(im, p, r, c=gold, w=6):
    ImageDraw.Draw(im).ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), outline=c, width=w)


def cross(im, p):
    for a in [-1, 1]:
        for b in [0, 1]:
            x, y = p
            t = (x + 10 * a * b, y + 10 * a * (1 - b))
            q = (x + 37 * a * b, y + 37 * a * (1 - b))
            line(im, t, q, ink, 10)
            line(im, t, q, white, 5)


def axis_gizmo(im, az, alt, cx=116, cy=112, length=60):
    """Draw a clean 3D orientation axis indicator locked to the current camera basis."""
    d = ImageDraw.Draw(im)
    eye_dir = V([sin(az) * cos(alt), sin(alt), cos(az) * cos(alt)])
    b = basis(-eye_dir)
    # Soft circular halo so axes read cleanly over both sky/sea and light paper
    d.ellipse((cx - length - 28, cy - length - 28, cx + length + 28, cy + length + 28), fill="#f3f6f1", outline="#c6d3d6", width=2)
    axes = [
        (V([1, 0, 0]), "x", AXIS_X),
        (V([0, 1, 0]), "y", AXIS_Y),
        (V([0, 0, 1]), "z", AXIS_Z),
    ]
    # Sort back-to-front by camera-space depth
    projected = []
    for vec, name, col in axes:
        cv = b @ vec
        projected.append((cv[2], cv[0], -cv[1], name, col))
    projected.sort(key=lambda t: -t[0])
    d.ellipse((cx - 5, cy - 5, cx + 5, cy + 5), fill=ink)
    for depth_v, sx, sy, name, col in projected:
        ex, ey = cx + sx * length, cy + sy * length
        if math.hypot(ex - cx, ey - cy) > 8:
            arrow(d, cx, cy, ex, ey, col, 4)
        lx, ly = cx + sx * (length + 18), cy + sy * (length + 18)
        text(im, lx, ly, name, 28, col, 2, 60)


def draw_wire_box(im, m, center, half=0.5, c=CORAL, w=4, dashed=True):
    """Draw an unobtrusive wireframe cube (used for air cells / out-of-bounds / cutaway assists)."""
    cx, cy, cz = center
    corners = [
        (cx + sx * half, cy + sy * half, cz + sz * half)
        for sx, sy, sz in itertools.product((-1, 1), repeat=3)
    ]
    pts = [project(m, p) for p in corners]
    edges = [
        (0, 1), (0, 2), (0, 4), (1, 3), (1, 5), (2, 3),
        (2, 6), (3, 7), (4, 5), (4, 6), (5, 7), (6, 7),
    ]
    for i, j in edges:
        if dashed:
            dashed_line(im, pts[i], pts[j], c, w, 12, 9)
        else:
            line(im, pts[i], pts[j], c, w)


def draw_face_outline(im, m, center, dir_idx, half=0.502, c=CORAL, w=5, dashed=True, fill_cross=False):
    """Highlight one unit face of a voxel using 3D projection."""
    cx, cy, cz = center
    dx, dy, dz = DIRS[dir_idx]
    fc = (cx + dx * half, cy + dy * half, cz + dz * half)
    # Two orthogonal tangent axes
    if dx != 0:
        u, v = (0, half, 0), (0, 0, half)
    elif dy != 0:
        u, v = (half, 0, 0), (0, 0, half)
    else:
        u, v = (half, 0, 0), (0, half, 0)
    quad = [
        (fc[0] - u[0] - v[0], fc[1] - u[1] - v[1], fc[2] - u[2] - v[2]),
        (fc[0] + u[0] - v[0], fc[1] + u[1] - v[1], fc[2] + u[2] - v[2]),
        (fc[0] + u[0] + v[0], fc[1] + u[1] + v[1], fc[2] + u[2] + v[2]),
        (fc[0] - u[0] + v[0], fc[1] - u[1] + v[1], fc[2] - u[2] + v[2]),
    ]
    pts = [project(m, p) for p in quad]
    if dashed:
        dashed_poly(im, pts, c, w, 12, 8)
    else:
        ImageDraw.Draw(im).polygon(pts, outline=c, width=w)
    if fill_cross:
        # Subtle cross-hatch so cutaway assist plane is unmistakably NOT a real stone face
        for k in range(1, 5):
            t = k / 5.0
            a = (pts[0][0] * (1 - t) + pts[1][0] * t, pts[0][1] * (1 - t) + pts[1][1] * t)
            b = (pts[3][0] * (1 - t) + pts[2][0] * t, pts[3][1] * (1 - t) + pts[2][1] * t)
            dashed_line(im, a, b, c, 2, 8, 8)
    return project(m, fc)


def flags_bar(im, x, y, v, focus=-1, w=116, show_weights=False, show_axis=True, hi_set=()):
    """Draw the 6-bit direction switch strip in mesh.py dirs order: -x,+x,-y,+y,-z,+z."""
    d = ImageDraw.Draw(im)
    for j in range(6):
        a = x + (j - 2.5) * w
        on = (v >> j) & 1
        active = j == focus or j in hi_set
        if show_axis:
            text(im, a, y - 96, DIR_NAMES[j], 34, AXIS_X if j < 2 else AXIS_Y if j < 4 else AXIS_Z, 2, w)
            text(im, a, y - 62, DIR_CN[j], 28, blue if active else grey, 1, w)
        else:
            text(im, a, y - 78, DIR_CN[j], 36, blue if active else ink, 1, w)
        bg = TEAL if (on and j in hi_set) else (blue if active else ("#1a5c7e" if on else "#dce5e6"))
        fg = white if (active or on) else ink
        d.rectangle((a - w / 2 + 5, y - 42, a + w / 2 - 5, y + 42), fill=bg, outline=gold if active else None, width=4 if active else 0)
        text(im, a, y, str(on), 54, fg, 2, w)
        if show_weights:
            text(im, a, y + 66, str(BIT_WEIGHTS[j]), 29, blue if active or on else grey, 2, w)
            text(im, a, y + 98, f"j={j}", 23, grey, 2, w)


def code_rows(im, lines, active=-1, x=1330, y=260, pitch=74, w=990, size=38):
    for j, s in enumerate(lines):
        if not s:
            continue
        is_act = (j == active) if isinstance(active, int) else (j in active)
        c = blue if is_act else (grey if (active >= 0 if isinstance(active, int) else bool(active)) else ink)
        text(im, x, y + j * pitch, s, size, c, 2, w)
        if is_act:
            line(im, (x - min(w * 0.42, 340), y + j * pitch + pitch * 0.42), (x + min(w * 0.42, 340), y + j * pitch + pitch * 0.42), gold, 5)


def caption_line(im, s):
    text(im, 960, 989, s, 51, "#10191f", 0, 1752)
    return im


def cover():
    im = canvas(DARK_BG)
    text(im, 960, 442, "体素与表面", 123, white, 1, 1600)
    text(im, 960, 637, "GPU 体系结构     02", 49, "#91ded9", 1, 1200)
    return im


def sea_platform(bits_list, hi_bits_map=None, hi_color=TEAL, sun_from=(-0.75, 1.0, 0.48), extra_boxes=()):
    """Build island + 3x3x3 platform using explicit 27-entry mask list from trace.json."""
    hi_bits_map = hi_bits_map or {}
    B = list(island_base())
    for j, bits in enumerate(bits_list):
        if bits:
            B.append(rock3(j, 0.0, bits, hi_bits=hi_bits_map.get(j, 0), hi_color=hi_color))
    B.extend(extra_boxes)
    return B
