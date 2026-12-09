# Shared Blender helpers for @knot.earth Reels (run with the `bpy` Python module).
# Usage: python build.py SEG OUTDIR [STEP] [FRAMES(comma list, relative)]
import bpy, math, random, sys, json, os
from mathutils import Vector, noise, Euler

# Usage from a video script: python VIDEO/build.py SEG OUTDIR [STEP] [FRAMES]
HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
T = json.load(open(os.path.join(HERE, "timing.json")))
SEG = int(sys.argv[1]); OUT = sys.argv[2]
STEP = int(sys.argv[3]) if len(sys.argv) > 3 else 1
ONLY = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else None
S = T["segs"][SEG]; FPS = T["fps"]; NF = S["frames"]
os.makedirs(OUT, exist_ok=True)
random.seed(7 + SEG)

def word_t(word, nth=0):
    hits = [w for w in S["words"] if w[2].lower().strip(".,%!?") == word.lower()]
    return hits[nth][0] if hits else None
def F(t):  # seconds (within segment) -> local frame
    return t * FPS

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = 9
sc.cycles.denoiser = "OPENIMAGEDENOISE"
try: sc.cycles.denoising_prefilter = "FAST"
except Exception: pass
sc.cycles.use_adaptive_sampling = True
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4
sc.cycles.diffuse_bounces = 2
sc.cycles.glossy_bounces = 2
sc.cycles.transmission_bounces = 2
sc.cycles.transparent_max_bounces = 4
sc.render.resolution_x = 540; sc.render.resolution_y = 960
sc.render.use_persistent_data = True
sc.render.fps = FPS
sc.render.image_settings.file_format = "PNG"
try:
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.exposure = 0.15
except Exception:
    pass

def lin(h):
    h = h.lstrip("#"); c = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

_mats = {}
def M(h, rough=0.45, emit=0.0, alpha=1.0, coat=0.0):
    key = (h, rough, emit, alpha, coat)
    if key in _mats: return _mats[key]
    m = bpy.data.materials.new(h)
    try: m.use_nodes = True
    except Exception: pass
    b = m.node_tree.nodes.get("Principled BSDF")
    c = lin(h)
    b.inputs["Base Color"].default_value = (*c, 1)
    b.inputs["Roughness"].default_value = rough
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*c, 1)
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    _mats[key] = m
    return m

def _fin(o, mat, smooth=True):
    if mat: o.data.materials.append(mat)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o
def sph(loc, scale, mat, seg=32, ring=16, smooth=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=ring, location=loc)
    o = bpy.context.object; o.scale = scale; return _fin(o, mat, smooth)
def cyl(loc, r, d, mat, rot=(0, 0, 0), verts=16, smooth=True):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=d, location=loc, rotation=rot)
    return _fin(bpy.context.object, mat, smooth)
def cone(loc, r1, r2, d, mat, rot=(0, 0, 0), verts=16, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=d, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = scale; return _fin(o, mat, False)
def cube(loc, scale, mat, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.scale = scale
    if bevel:
        m = o.modifiers.new("b", "BEVEL"); m.width = bevel; m.segments = 3
    return _fin(o, mat, bool(bevel))
def empty(loc=(0, 0, 0), name="E"):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc; return e
def parent(ch, par):
    if par.parent is None:
        inv = par.matrix_basis.inverted()
    else:
        bpy.context.view_layer.update(); inv = par.matrix_world.inverted()
    ch.parent = par; ch.matrix_parent_inverse = inv
def group(objs, loc):
    g = empty(loc)
    for o in objs: parent(o, g)
    return g
def bumpy(o, amt=0.08, freq=2.0, ridged=False):
    for v in o.data.vertices:
        n = noise.noise(v.co * freq)
        k = math.sin(14 * n) if ridged else n
        v.co *= 1 + amt * k
def point_dir(o, d):
    o.rotation_euler = Vector(d).to_track_quat("Z", "Y").to_euler()

def look(cam, target):
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
def camera(loc, target, lens=32):
    cd = bpy.data.cameras.new("cam"); cd.lens = lens
    c = bpy.data.objects.new("cam", cd); sc.collection.objects.link(c); sc.camera = c
    c.location = loc; look(c, target); return c

def world_grad(bottom, top, strength=1.0):
    w = bpy.data.worlds.new("w"); sc.world = w
    try: w.use_nodes = True
    except Exception: pass
    nt = w.node_tree; N = nt.nodes; L = nt.links
    bg = N.get("Background")
    tc = N.new("ShaderNodeTexCoord"); sep = N.new("ShaderNodeSeparateXYZ"); ramp = N.new("ShaderNodeValToRGB")
    L.new(tc.outputs["Normal"], sep.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.4; mr.inputs["From Max"].default_value = 0.8
    L.new(sep.outputs["Z"], mr.inputs["Value"]); L.new(mr.outputs["Result"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].color = (*lin(bottom), 1); ramp.color_ramp.elements[1].color = (*lin(top), 1)
    L.new(ramp.outputs["Color"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = strength
    return ramp, bg
def sun(rot=(0.5, 0.2, 0.6), strength=3.5, col="#fff4e0", angle=8):
    ld = bpy.data.lights.new("sun", "SUN"); ld.energy = strength; ld.color = lin(col); ld.angle = math.radians(angle)
    o = bpy.data.objects.new("sun", ld); sc.collection.objects.link(o); o.rotation_euler = rot; return o

# ---------------------------------------------------------------- characters
FISH_COLS = ["#ff8a1f", "#ffd21f", "#2fa8ff", "#ff4f8b", "#7dff6a", "#b06bff", "#ff6a3d"]
BLACK = "#111111"; WHITE = "#ffffff"
def fish(col, size=1.0, stripes=False):
    m = M(col, 0.35, coat=0.4)
    body = sph((0, 0, 0), (1, 0.42, 0.62), m)
    tail = cone((-1.15, 0, 0), 0.55, 0.0, 0.75, m, rot=(0, math.pi / 2, 0), scale=(1, 0.22, 1))
    dors = cone((-0.1, 0, 0.55), 0.38, 0.0, 0.45, m, rot=(0, -0.5, 0), scale=(1, 0.18, 1))
    parts = [body, tail, dors]
    if stripes:
        for x in (0.35, -0.35):
            parts.append(cyl((x, 0, 0), 0.6, 0.16, M(WHITE, 0.4), rot=(0, math.pi / 2, 0), verts=24))
            parts[-1].scale = (1.02, 0.72, 1)
    for s in (1, -1):
        parts.append(sph((0.62, 0.27 * s, 0.16), (0.17, 0.17, 0.17), M(WHITE, 0.2), 16, 10))
        parts.append(sph((0.72, 0.37 * s, 0.18), (0.085, 0.085, 0.085), M(BLACK, 0.1), 12, 8))
    g = group(parts, (0, 0, 0)); g.scale = (size,) * 3
    return g
def shark():
    m = M("#7f8c99", 0.4); bel = M("#e9eef2", 0.5)
    parts = [sph((0, 0, 0), (2.4, 0.62, 0.7), m),
             sph((0.3, 0, -0.2), (2.0, 0.5, 0.45), bel),
             cone((-2.5, 0, 0.25), 1.0, 0.0, 1.0, m, rot=(0, math.pi / 2 + 0.4, 0), scale=(1, 0.18, 1)),
             cone((-0.2, 0, 0.9), 0.75, 0.0, 1.2, m, rot=(0, -0.45, 0), scale=(1, 0.15, 1)),
             cone((0.3, 0.6, -0.35), 0.5, 0.0, 1.0, m, rot=(1.1, 0, 0.3), scale=(1, 0.15, 1)),
             cone((0.3, -0.6, -0.35), 0.5, 0.0, 1.0, m, rot=(-1.1, 0, 0.3), scale=(1, 0.15, 1)),
             sph((2.05, 0, -0.25), (0.35, 0.36, 0.1), M("#3a0d12", 0.6))]
    for s in (1, -1):
        parts.append(sph((1.7, 0.42 * s, 0.18), (0.13, 0.13, 0.13), M(BLACK, 0.05), 12, 8))
    for i in range(6):  # teeth
        a = (i - 2.5) * 0.12
        parts.append(cone((2.15 - abs(a) * 0.4, a * 1.3, -0.18), 0.05, 0, 0.12, M(WHITE, 0.3), rot=(math.pi, 0, 0), verts=6))
    return group(parts, (0, 0, 0))

# ---------------------------------------------------------------- corals
CORAL_COLS = ["#ff5fa2", "#ff7a3d", "#c86bff", "#ffd23f", "#35e0c2", "#ff3d6e", "#6be36b", "#4fb4ff"]
def c_branch(loc, col, h=1.5):
    m = M(col, 0.5); parts = []
    for i in range(random.randint(6, 9)):
        a = random.uniform(0, 6.28); tilt = random.uniform(0.0, 0.6)
        d = Vector((math.sin(tilt) * math.cos(a), math.sin(tilt) * math.sin(a), math.cos(tilt)))
        L = h * random.uniform(0.6, 1.0)
        c = cyl((0, 0, 0), 0.09, L, m, verts=10); c.location = d * L / 2; point_dir(c, d); parts.append(c)
        parts.append(sph(tuple(d * L), (0.13,) * 3, M(col, 0.4, emit=0.25), 12, 8))
        if random.random() < 0.7:  # sub-branch
            p = d * L * 0.55; a2 = a + random.uniform(-1, 1)
            d2 = Vector((math.sin(tilt + 0.5) * math.cos(a2), math.sin(tilt + 0.5) * math.sin(a2), math.cos(tilt + 0.5)))
            L2 = L * 0.45
            c2 = cyl((0, 0, 0), 0.07, L2, m, verts=8); c2.location = p + d2 * L2 / 2; point_dir(c2, d2); parts.append(c2)
            parts.append(sph(tuple(p + d2 * L2), (0.1,) * 3, M(col, 0.4, emit=0.25), 10, 6))
    return group(parts, (0, 0, 0)), loc
def c_brain(loc, col, r=0.8):
    o = sph((0, 0, 0), (r, r, r * 0.7), M(col, 0.6), 64, 32); bumpy(o, 0.05, 2.4, ridged=True)
    return group([o], (0, 0, 0)), loc
def c_table(loc, col):
    m = M(col, 0.5)
    parts = [cyl((0, 0, 0.45), 0.14, 0.9, m), cyl((0, 0, 0.95), 1.0, 0.14, m, verts=32)]
    parts[1].scale = (1, 0.85, 1)
    for i in range(10):
        a = i / 10 * 6.28
        parts.append(sph((0.95 * math.cos(a), 0.8 * math.sin(a), 1.0), (0.1,) * 3, M(col, 0.4, emit=0.3), 10, 6))
    return group(parts, (0, 0, 0)), loc
def c_tubes(loc, col):
    parts = []
    for i in range(6):
        a = random.uniform(0, 6.28); rr = random.uniform(0, 0.35); h = random.uniform(0.5, 1.3)
        x, y = rr * math.cos(a), rr * math.sin(a)
        parts.append(cyl((x, y, h / 2), 0.13, h, M(col, 0.45), verts=14))
        parts.append(cyl((x, y, h + 0.001), 0.09, 0.02, M("#2a0f1f", 0.8), verts=14))
    return group(parts, (0, 0, 0)), loc
def c_fan(loc, col):
    o = sph((0, 0, 0.9), (1.0, 0.05, 0.95), M(col, 0.6), 48, 24); bumpy(o, 0.06, 3.0)
    s = cyl((0, 0, 0.1), 0.08, 0.3, M(col, 0.6))
    return group([o, s], (0, 0, 0)), loc
def c_anemone(loc, col):
    parts = [sph((0, 0, 0.15), (0.45, 0.45, 0.3), M("#8a3b6b", 0.5))]
    for i in range(22):
        a = random.uniform(0, 6.28); tilt = random.uniform(0.1, 0.7)
        d = Vector((math.sin(tilt) * math.cos(a), math.sin(tilt) * math.sin(a), math.cos(tilt))); L = random.uniform(0.5, 0.8)
        c = cyl((0, 0, 0), 0.035, L, M(col, 0.4), verts=6); c.location = Vector((0, 0, 0.25)) + d * L / 2; point_dir(c, d); parts.append(c)
        parts.append(sph(tuple(Vector((0, 0, 0.25)) + d * L), (0.055,) * 3, M(col, 0.3, emit=0.6), 8, 6))
    return group(parts, (0, 0, 0)), loc
CORALS = [c_branch, c_brain, c_table, c_tubes, c_fan, c_anemone]

def sand(size=70, col="#e9d4a2", z=0.0):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=120, y_subdivisions=120, size=size, location=(0, 0, z))
    o = bpy.context.object
    for v in o.data.vertices:
        v.co.z += 0.25 * noise.noise(Vector((v.co.x * 0.15, v.co.y * 0.15, 0))) + 0.05 * noise.noise(v.co * 0.9)
    return _fin(o, M(col, 0.85))
def rock(loc, s, col="#8d7f74"):
    o = sph(loc, s, M(col, 0.8), 24, 12); bumpy(o, 0.25, 1.3); return o

def build_reef():
    world_grad("#06304f", "#33c4e0", 0.9)
    sun((0.35, 0.15, 0.4), 3.2, "#f3fbff", 15)
    sand()
    corals = []
    spots = [(-2.6, 1.0), (-1.2, 2.2), (0.3, 1.4), (1.8, 2.0), (3.0, 0.6), (-3.4, 3.4), (-0.4, 3.8),
             (2.4, 4.2), (4.2, 3.0), (-4.6, 1.5), (4.8, 5.0), (-1.7, -0.3), (2.0, -1.2), (-0.6, 6.0), (3.6, 6.2), (-3.2, 6.4)]
    for i, (x, y) in enumerate(spots):
        fn = CORALS[i % len(CORALS)]
        g, loc = fn((x, y, 0), random.choice(CORAL_COLS))
        g.location = (x, y, -0.05); g.rotation_euler.z = random.uniform(0, 6.28)
        s = random.uniform(0.85, 1.25); g.scale = (s,) * 3
        corals.append({"g": g, "s": s, "phase": random.uniform(0, 6)})
    for i in range(5):
        rock((random.uniform(-5, 5), random.uniform(1, 7), 0), (random.uniform(0.3, 0.7), random.uniform(0.3, 0.6), 0.3))
    bubbles = []
    for i in range(18):
        b = sph((0, 0, 0), (0.06,) * 3, M("#e8fbff", 0.05, emit=0.4, alpha=0.55), 10, 6)
        bubbles.append({"o": b, "x": random.uniform(-5, 5), "y": random.uniform(-1, 7), "sp": random.uniform(0.02, 0.05), "z0": random.uniform(0, 8)})
    return corals, bubbles

def bubbles_at(bubbles, f):
    for b in bubbles:
        z = (b["z0"] + f * b["sp"]) % 8
        b["o"].location = (b["x"] + 0.1 * math.sin(f * 0.1 + b["z0"]), b["y"], z)

def swim(o, f, cx, cy, cz, rx, ry, speed, phase, wig=0.12):
    a = phase + f * speed
    x = cx + rx * math.cos(a); y = cy + ry * math.sin(a); z = cz + 0.25 * math.sin(a * 2.3 + phase)
    dx = -rx * math.sin(a) * speed; dy = ry * math.cos(a) * speed
    o.location = (x, y, z)
    o.rotation_euler = (0, 0, math.atan2(dy, dx) + wig * math.sin(f * 0.9 + phase))

def pop_scale(f, f_pop, base):
    d = f - f_pop
    if d < 0: return base
    if d < 2: return base * (1 + 0.15 * d / 2)
    if d < 6: return base * 1.15 * (1 - (d - 2) / 4)
    return 0.0
def grow_scale(f, f_g, base):
    d = f - f_g
    if d < 0: return 0.0
    if d < 6: return base * 1.15 * (d / 6)
    if d < 9: return base * (1.15 - 0.15 * (d - 6) / 3)
    return base

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


def human(shirt="#2f6fd6", skin="#c98b5e", hair="#2a1a10", size=1.0, mask=False):
    """Cartoon swimmer standing along +Z, facing -Y. Returns (root, parts dict)."""
    sk = M(skin, 0.55)
    torso = cyl((0, 0, 1.05), 0.28, 0.75, M(shirt, 0.6), verts=20)
    hips = sph((0, 0, 0.68), (0.28, 0.24, 0.16), M("#1f2a44", 0.6), 20, 10)
    head = sph((0, 0, 1.72), (0.3, 0.3, 0.32), sk, 32, 16)
    hr = sph((0, 0.04, 1.84), (0.31, 0.3, 0.22), M(hair, 0.7), 24, 12)
    parts = [torso, hips, head, hr]
    eyes = []
    for s in (1, -1):
        e = sph((0.1 * s, -0.26, 1.76), (0.085, 0.06, 0.09), M(WHITE, 0.2), 12, 8)
        p = sph((0.1 * s, -0.31, 1.75), (0.045,) * 3, M(BLACK, 0.1), 10, 6)
        parts += [e, p]; eyes.append(p)
    mouth = sph((0, -0.28, 1.6), (0.09, 0.03, 0.03), M("#5a1f1f", 0.5), 12, 6); parts.append(mouth)
    if mask:
        parts.append(sph((0, -0.24, 1.77), (0.27, 0.1, 0.13), M("#33d6ff", 0.05, alpha=0.5), 20, 10))
    limbs = {}
    for nm, a, b, r, mat in [("la", (0.33, 0, 1.38), (0.45, 0, 0.8), 0.07, sk), ("ra", (-0.33, 0, 1.38), (-0.45, 0, 0.8), 0.07, sk),
                             ("ll", (0.14, 0, 0.62), (0.16, 0, 0.0), 0.09, M("#1f2a44", 0.6)), ("rl", (-0.14, 0, 0.62), (-0.16, 0, 0.0), 0.09, M("#1f2a44", 0.6))]:
        A, B = Vector(a), Vector(b); d = B - A
        c = cyl(tuple(A + d / 2), r, d.length, mat, verts=10); point_dir(c, d); parts.append(c); limbs[nm] = c
        parts.append(sph(b, (r * 1.2,) * 3, sk if nm[1] == "a" else M("#f2f2f2", 0.5), 10, 6))
    root = group(parts, (0, 0, 0)); root.scale = (size,) * 3
    return root, {"eyes": eyes, "mouth": mouth, "head": head}

def render(updates):
    frames = ONLY if ONLY is not None else list(range(0, NF, STEP))
    for f in frames:
        sc.frame_set(f)
        for u in updates: u(f)
        sc.render.filepath = os.path.join(OUT, f"f{S['f0'] + f:05d}.png")
        bpy.ops.render.render(write_still=True)
    print("DONE seg", SEG, len(frames))

def set_mat(g, mat):
    for ch in g.children_recursive:
        if ch.type == "MESH" and ch.data.materials:
            ch.data.materials[0] = mat

def reef_fish(n=9, cx=0.0, cy=2.5):
    out = []
    for i in range(n):
        fo = fish(FISH_COLS[i % len(FISH_COLS)], random.uniform(0.35, 0.55), stripes=(i % 3 == 0))
        out.append((fo, dict(cx=cx + random.uniform(-1.5, 1.5), cy=cy + random.uniform(-1.5, 1.5), cz=random.uniform(1.4, 3.0),
                             rx=random.uniform(2, 4), ry=random.uniform(0.8, 2), speed=random.uniform(0.02, 0.04) * random.choice([1, -1]),
                             phase=random.uniform(0, 6))))
    return out
def fish_upd(fishes, f):
    for fo, p in fishes: swim(fo, f, **p)

def cta_reef(extra=None):
    """Closing shot: healthy reef, fish, slow drift. extra(f) for per-video additions."""
    corals, bubbles = build_reef(); fishes = reef_fish(10)
    cam = camera((0, -9, 2.6), (0, 2.5, 1.2), 30)
    def upd(f):
        for c in corals:
            c["g"].rotation_euler.x = 0.03 * math.sin(f * 0.08 + c["phase"])
        fish_upd(fishes, f); bubbles_at(bubbles, f)
        cam.location = (math.sin(f * 0.006) * 2, -9 + f * 0.01, 2.6 - f * 0.004); look(cam, (0, 2.5, 1.2))
        if extra: extra(f)
    return upd

def germ(col="#7ee04a"):
    m = M(col, 0.4, emit=0.3)
    parts = [sph((0, 0, 0), (0.25,) * 3, m, 16, 10)]
    for i in range(10):
        d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
        c = cone(tuple(d * 0.28), 0.05, 0.0, 0.14, m, verts=6); point_dir(c, d); parts.append(c)
    for s in (1, -1):
        parts.append(sph((0.08 * s, -0.21, 0.07), (0.07,) * 3, M(WHITE, 0.2), 10, 6))
        parts.append(sph((0.08 * s, -0.26, 0.07), (0.035,) * 3, M(BLACK, 0.1), 8, 6))
    return group(parts, (0, 0, 0))

# ---------------------------------------------------------------- batch 2 helpers
def sand_h(x, y):
    v = Vector((x, y, 0))
    return 0.25 * noise.noise(Vector((x * 0.15, y * 0.15, 0))) + 0.05 * noise.noise(v * 0.9)

def reef_set(n_fish=6, spots=None, cy=3.5):
    """Daylight reef backdrop used by the 'what if it got you' reels."""
    world_grad("#06304f", "#33c4e0", 0.9); sun((0.35, 0.15, 0.4), 3.2, "#f3fbff", 15); sand()
    spots = spots or [(-3.4, 2.5), (3.2, 3.0), (-1.8, 5.0), (2.0, 5.5), (4.5, 1.0), (-4.5, 0.5)]
    for i, (x, y) in enumerate(spots):
        g, _ = CORALS[i % 6]((0, 0, 0), random.choice(CORAL_COLS)); g.location = (x, y, sand_h(x, y) - 0.05)
        g.rotation_euler.z = random.uniform(0, 6.28)
    return reef_fish(n_fish, cy=cy)

def arm(skin="#c98b5e", sleeve=None, length=1.6):
    """Forearm + hand pointing along +X from the origin (the shoulder end). Returns (root, hand, fingers)."""
    sk = M(skin, 0.55)
    parts = [cyl((length / 2, 0, 0), 0.11, length, M(sleeve, 0.6) if sleeve else sk, rot=(0, math.pi / 2, 0), verts=16)]
    hand = sph((length + 0.12, 0, 0), (0.2, 0.15, 0.07), sk, 20, 10); parts.append(hand)
    fingers = []
    for i in range(4):
        y = -0.11 + i * 0.075
        fg = cyl((length + 0.42, y, 0), 0.032, 0.26, sk, rot=(0, math.pi / 2, 0), verts=8); parts.append(fg); fingers.append(fg)
    parts.append(cyl((length + 0.22, 0.17, 0), 0.035, 0.2, sk, rot=(0, math.pi / 2, 0.8), verts=8))
    return group(parts, (0, 0, 0)), hand, fingers

def flash(loc, col="#ffffff", size=0.6):
    o = sph(loc, (size,) * 3, M(col, 0.1, emit=12.0), 16, 8); o.scale = (0, 0, 0); return o
def flash_at(o, f, f0, size, dur=6):
    d = f - f0
    s = size * (1 - d / dur) * min(1, d / 1.5 + 0.3) if 0 <= d < dur else 0.0
    o.scale = (s, s, s)

# ---------------------------------------------------------------- batch 3 helpers
def leg(skin="#c98b5e"):
    """Lower leg + bare foot standing along +Z (toes toward -Y). Returns (root, foot)."""
    sk = M(skin, 0.55)
    shin = cyl((0, 0, 1.0), 0.13, 2.0, sk, verts=16)
    foot = sph((0.0, -0.2, 0.05), (0.18, 0.34, 0.12), sk, 24, 12)
    shorts = cyl((0, 0, 2.2), 0.2, 0.6, M("#1f2a44", 0.6), verts=16)
    root = group([shin, foot, shorts], (0, 0, 0))
    return root, foot

def puffs(n=6):
    return [sph((0, 0, 0), (0.0,) * 3, M("#e9d4a2", 0.9, alpha=0.6), 10, 6) for _ in range(n)]
def puffs_at(ps, f, x, y, on=True):
    for i, p in enumerate(ps):
        ph = (f * 0.15 + i / len(ps)) % 1
        s = 0.25 * math.sin(ph * math.pi) if on else 0
        p.scale = (s,) * 3; p.location = (x + 0.3 * (i % 2 - 0.5), y + 0.2 * ph, sand_h(x, y) + 0.1 + ph * 0.3)

def pill(col1="#ff4f8b", col2="#ffffff"):
    a = cyl((0, 0, 0.25), 0.25, 0.5, M(col1, 0.2, coat=0.6), verts=24)
    b = cyl((0, 0, -0.25), 0.25, 0.5, M(col2, 0.2, coat=0.6), verts=24)
    c1 = sph((0, 0, 0.5), (0.25,) * 3, M(col1, 0.2, coat=0.6), 24, 12)
    c2 = sph((0, 0, -0.5), (0.25,) * 3, M(col2, 0.2, coat=0.6), 24, 12)
    return group([a, b, c1, c2], (0, 0, 0))
