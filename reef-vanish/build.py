# "What if every coral reef disappeared overnight?" — @knot.earth
# Procedural Blender scene builder + renderer (run with the `bpy` Python module).
# Usage: python build.py SEG OUTDIR [STEP] [FRAMES(comma list, relative)]
import bpy, math, random, sys, json, os
from mathutils import Vector, noise, Euler

HERE = os.path.dirname(os.path.abspath(__file__))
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
sc.cycles.samples = 10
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
    bpy.context.view_layer.update()
    ch.parent = par; ch.matrix_parent_inverse = par.matrix_world.inverted()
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
             (2.4, 4.2), (4.2, 3.0), (-4.6, 1.5), (0.9, -0.2), (-1.7, -0.3), (2.0, -1.2), (-0.6, 6.0), (3.6, 6.2), (-3.2, 6.4)]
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

# ================================================================ SEGMENTS
updates = []

if SEG in (0, 5):
    corals, bubbles = build_reef()
    fishes = []
    for i in range(9):
        fo = fish(FISH_COLS[i % len(FISH_COLS)], random.uniform(0.35, 0.55), stripes=(i % 3 == 0))
        fishes.append((fo, dict(cx=random.uniform(-1.5, 1.5), cy=random.uniform(1, 4), cz=random.uniform(1.4, 3.0),
                                rx=random.uniform(2, 4), ry=random.uniform(0.8, 2), speed=random.uniform(0.02, 0.04) * random.choice([1, -1]),
                                phase=random.uniform(0, 6))))
    cam = camera((0, -8.5, 2.2), (0, 2, 1.2), 30)
    if SEG == 0:
        t0 = word_t("disappeared") or 2.1; t1 = (word_t("overnight") or 2.6) + 0.5
        order = sorted(range(len(corals)), key=lambda k: random.random())
        for n, k in enumerate(order):
            corals[k]["fp"] = F(t0) + n * (F(t1) - F(t0)) / len(order)
    else:
        for n, c in enumerate(corals):
            c["fg"] = 4 + n * 2.2
    def upd(f):
        for c in corals:
            s = c["s"]
            if SEG == 0: s = pop_scale(f, c["fp"], s)
            else: s = grow_scale(f, c["fg"], s)
            c["g"].scale = (s,) * 3
            c["g"].rotation_euler.x = 0.03 * math.sin(f * 0.08 + c["phase"])
        for fo, p in fishes:
            if SEG == 0:
                swim(fo, f, **p)
            else:  # fish swim back in from the sides
                swim(fo, f, **p); k = ease((f - 10) / 50); fo.location.x += (1 - k) * 9 * (1 if p["speed"] > 0 else -1)
        bubbles_at(bubbles, f)
        if SEG == 0:
            cam.location = (0, -8.5 + f * 0.018, 2.2); look(cam, (0, 2, 1.1))
            if F(t0) <= f:  # tiny camera shake at the vanish
                cam.location.x += 0.03 * math.sin(f * 2.1)
        else:
            cam.location = (math.sin(f * 0.006) * 2, -9 + f * 0.01, 2.6 - f * 0.004); look(cam, (0, 2.5, 1.2))
    updates.append(upd)

elif SEG == 1:
    world_grad("#062c46", "#2a9fbf", 0.75)
    sun((0.35, 0.15, 0.4), 2.6, "#e8f6ff", 15)
    sand(col="#d9c79c")
    for i in range(14):  # dead rubble where the reef was
        rock((random.uniform(-5, 5), random.uniform(-1, 7), 0), (random.uniform(0.2, 0.55), random.uniform(0.2, 0.5), random.uniform(0.15, 0.3)), random.choice(["#a59d94", "#bdb7ae", "#8f877e"]))
    school = []
    for i in range(14):
        fo = fish(FISH_COLS[i % len(FISH_COLS)], random.uniform(0.3, 0.45), stripes=(i % 4 == 0))
        school.append((fo, random.uniform(0, 6.28), random.uniform(0.7, 1.6), random.uniform(1.0, 2.6), random.uniform(0.6, 1.4)))
    sk = shark(); sk.scale = (0.9,) * 3
    t_sud = word_t("suddenly") or 5.0; t_hide = word_t("hide") or 7.0
    fs = F(t_sud) - 6
    cam = camera((0, -7, 2.0), (0, 2, 1.6), 30)
    world_ramp = None
    bubbles = []
    def upd(f):
        for k, (fo, ph, r, z, sp) in enumerate(school):
            a = ph + f * 0.05 * sp
            if f < fs:  # nervous, tight circling ball over the bare sand
                x = r * math.cos(a); y = 2 + r * 0.6 * math.sin(a); zz = z + 0.15 * math.sin(f * 0.3 + ph)
                fo.location = (x, y, zz); fo.rotation_euler = (0, 0, a + math.pi / 2 + 0.25 * math.sin(f * 1.3 + k))
            else:  # scatter away from the shark
                d = f - fs
                base = Vector((r * math.cos(a), 2 + r * 0.6 * math.sin(a), z))
                away = Vector((math.cos(ph), 0.5 * math.sin(ph), 0.4 * math.sin(ph * 3))).normalized()
                p = base + away * (d * 0.16 * sp + 0.002 * d * d)
                fo.location = p; fo.rotation_euler = (0, 0, math.atan2(away.y, away.x) + 0.35 * math.sin(f * 1.8 + k))
        # shark cruises in from the right
        k = (f - (fs - 20)) / 70
        sk.location = (9 - 12 * ease(k) - max(0, k - 1) * 4, 3.2, 1.8 + 0.2 * math.sin(f * 0.07))
        sk.rotation_euler = (0, 0, math.pi + 0.08 * math.sin(f * 0.5))
        cam.location = (math.sin(f * 0.01) * 1.2, -7 + f * 0.006, 2.0); look(cam, (0, 2, 1.6))
    updates.append(upd)

elif SEG == 2:
    ramp, bg = world_grad("#bfe6ff", "#3d9be8", 1.0)
    sn = sun((0.9, 0.2, 2.2), 4.0, "#fff2d6", 3)
    # sea surface
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=90, y_subdivisions=60, size=1, location=(0, 0, 0))
    sea = bpy.context.object; sea.scale = (60, 40, 1); sea.location = (-24, 0, 0)
    _fin(sea, M("#0a78b8", 0.55))
    base_co = [v.co.copy() for v in sea.data.vertices]
    # beach (sloped) + house + palm
    beach = cube((10, 0, -0.3), (6, 20, 1.2), M("#f1dca5", 0.9), bevel=0.3, rot=(0, -0.18, 0))
    house_parts = [cube((0, 0, 0.6), (0.8, 0.8, 0.6), M("#fff1d9", 0.6), bevel=0.04),
                   cone((0, 0, 1.55), 1.3, 0.0, 0.8, M("#e2483d", 0.5), verts=4, rot=(0, 0, math.pi / 4)),
                   cube((0.81, 0, 0.35), (0.02, 0.22, 0.35), M("#7a4a2a", 0.6)),
                   cube((0.81, 0.45, 0.75), (0.02, 0.16, 0.16), M("#8fd6ff", 0.1, emit=0.3)),
                   cube((0.81, -0.45, 0.75), (0.02, 0.16, 0.16), M("#8fd6ff", 0.1, emit=0.3))]
    house = group(house_parts, (0, 0, 0)); house.location = (9.0, 1.0, 0.95); house.rotation_euler.z = math.pi
    palm = [cyl((0, 0, 1.4), 0.12, 2.8, M("#9b6a3c", 0.8), rot=(0, 0.12, 0))]
    for i in range(6):
        a = i / 6 * 6.28
        lf = sph((0.17 + 0.6 * math.cos(a), 0.6 * math.sin(a), 2.75), (0.8, 0.18, 0.05), M("#2fbf4a", 0.6), 16, 8)
        lf.rotation_euler = (0, 0.35, a)
        palm.append(lf)
    pg = group(palm, (0, 0, 0)); pg.location = (7.3, -1.6, 0.6)
    # reef bumps poking up offshore
    reef = []
    for i in range(9):
        g, _ = random.choice([c_brain, c_tubes, c_branch])((0, 0, 0), random.choice(CORAL_COLS))
        g.location = (-4 + random.uniform(-0.8, 0.8), -5 + i * 1.2, -0.3); g.scale = (0.9,) * 3
        reef.append(g)
    # wave: half-cylinder body + foam crest
    def make_wave():
        body = sph((0, 0, 0), (1.0, 9, 1.0), M("#0f86c8", 0.25, coat=0.3), 32, 16)
        foam = sph((0.35, 0, 0.85), (0.55, 9.2, 0.35), M("#f6fdff", 0.6), 24, 12); bumpy(foam, 0.15, 1.5)
        return group([body, foam], (0, 0, 0))
    w1 = make_wave(); w2 = make_wave()
    splash = [sph((0, 0, 0), (0.18,) * 3, M("#f2fbff", 0.4), 10, 6) for _ in range(40)]
    sp_v = [Vector((random.uniform(-0.2, 1.4), random.uniform(-1.5, 1.5), random.uniform(1.0, 2.5))) for _ in splash]
    t_97 = word_t("97") or 2.5; t_wo = word_t("without") or 5.0; t_slam = word_t("slam") or 7.0; t_coast = word_t("coast") or 8.0
    fA0, fA1 = 0, F(t_wo) - 4
    fB0 = F(t_wo) + 4; fImpact = F(t_coast) - 2
    cam = camera((-19, -15, 8), (1, 0, 0.3), 26)
    def wave_at(w, x, h):
        w.location = (x, 0, -0.55); w.scale = (max(h, 0.001) * 0.9, 1, max(h, 0.001))
    def upd(f):
        for v, c in zip(sea.data.vertices, base_co):
            v.co.z = 0.012 * math.sin(c.x * 40 + f * 0.25) + 0.008 * math.sin(c.y * 30 + f * 0.18)
        # phase A: wave hits the reef and is tamed
        k = (f - fA0) / (fA1 - fA0)
        xA = -15 + 23 * k
        if xA < -4.2: hA = 2.6
        else: hA = max(0.25, 2.6 - (xA + 4.2) * 1.6)
        wave_at(w1, xA, hA if f < fA1 else 0)
        # reef pops away at "without"
        for i, g in enumerate(reef):
            g.scale = (pop_scale(f, F(t_wo) + i * 1.0, 0.9),) * 3
        # storm: sky darkens
        s = ease((f - F(t_wo)) / 30)
        c0 = [a + (b - a) * s for a, b in zip(lin("#bfe6ff"), lin("#4a5560"))]
        c1 = [a + (b - a) * s for a, b in zip(lin("#3d9be8"), lin("#1f2833"))]
        ramp.color_ramp.elements[0].color = (*c0, 1); ramp.color_ramp.elements[1].color = (*c1, 1)
        sn.data.energy = 4.0 - 2.6 * s
        # phase B: big storm wave slams the coast
        if f >= fB0:
            kb = (f - fB0) / (fImpact - fB0)
            xB = -16 + 23.5 * ease(min(kb, 1.0)) if kb < 1 else 7.5 + (f - fImpact) * 0.08
            hB = 3.6 if kb < 1 else max(0.0, 3.6 - (f - fImpact) * 0.25)
            wave_at(w2, xB, hB)
        else:
            wave_at(w2, -30, 0)
        # house tumbles + splash after impact
        d = f - fImpact
        if d > 0:
            house.location = (9.0 + d * 0.12, 1.0, 0.95 + 1.8 * math.sin(min(d, 30) / 30 * math.pi))
            house.rotation_euler = (0, d * 0.09, math.pi + d * 0.03)
            pg.rotation_euler = (0, min(d * 0.05, 1.3), 0)
            for o, v in zip(splash, sp_v):
                t = d / FPS
                o.location = (7.8 + v.x * t * 5, v.y, 0.8 + v.z * t * 5 - 9.8 * t * t * 1.4)
                o.scale = (0.18,) * 3 if o.location.z > -0.2 else (0, 0, 0)
        else:
            for o in splash: o.scale = (0, 0, 0)
        shake = 0.06 * math.sin(f * 2.7) if 0 < d < 20 else 0
        cam.location = (-19 + f * 0.02 + shake, -15 + f * 0.01, 8 + shake); look(cam, (1 + f * 0.01, 0, 0.3))
    updates.append(upd)

elif SEG == 3:
    world_grad("#ffe1b8", "#6fb4e8", 1.0)
    sun((1.1, 0.0, 2.6), 3.5, "#ffd9a6", 3)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=80, y_subdivisions=80, size=1, location=(0, 0, 0))
    sea = bpy.context.object; sea.scale = (60, 60, 1); _fin(sea, M("#1593b8", 0.1, coat=0.6))
    base_co = [v.co.copy() for v in sea.data.vertices]
    wood = M("#8a5a33", 0.7); dark = M("#5c3a1f", 0.8)
    boat = [cube((0, 0, 0.15), (1.6, 0.7, 0.35), wood, bevel=0.25), cube((0, 0, 0.42), (1.4, 0.55, 0.1), dark, bevel=0.05),
            cube((0, 0, 0.55), (0.2, 0.62, 0.05), wood, bevel=0.02)]
    bg_ = group(boat, (0, 0, 0))
    skin = M("#c98b5e", 0.6)
    man = [cyl((0.3, 0.2, 1.05), 0.3, 0.8, M("#2f6fd6", 0.6)),
           sph((0.3, 0.2, 1.75), (0.3, 0.3, 0.32), skin, 32, 16),
           cone((0.3, 0.2, 2.1), 0.55, 0.05, 0.3, M("#e8c35a", 0.7), verts=24)]
    for s in (1, -1):
        man.append(sph((0.3 + 0.1 * s, -0.06, 1.82), (0.08, 0.06, 0.08), M(WHITE, 0.2), 12, 8))
    pup = [sph((0.3 + 0.1 * s, -0.11, 1.81), (0.04,) * 3, M(BLACK, 0.1), 10, 6) for s in (1, -1)]
    mouth = sph((0.3, -0.25, 1.62), (0.1, 0.03, 0.03), M("#5a1f1f", 0.5), 12, 6)
    head = group([man[1], man[2], man[3], man[4], *pup, mouth], (0.3, 0.2, 1.5))
    arms = [cyl((0, 0, 0), 0.08, 0.75, M("#2f6fd6", 0.6), verts=10) for _ in range(2)]
    hands = [sph((0, 0, 0), (0.1,) * 3, skin, 12, 8) for _ in range(2)]
    rope = cyl((0, 0, 0), 0.025, 1, M("#d9c08a", 0.8), verts=8)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=0.75, location=(0, 0, 0))
    net = bpy.context.object; net.scale = (1, 1, 1.25)
    wf = net.modifiers.new("w", "WIREFRAME"); wf.thickness = 0.035; _fin(net, M("#2b3a2f", 0.7), False)
    drips = [sph((0, 0, 0), (0.05,) * 3, M("#bfefff", 0.1, emit=0.2), 8, 6) for _ in range(14)]
    dv = [(random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), random.uniform(0, 1)) for _ in drips]
    t_empty = word_t("empty") or 6.5; t_nets = word_t("nets") or 5.6
    f_up = F(t_nets) - 6
    cam = camera((3.2, -6.2, 2.0), (0.2, 0, 1.2), 30)
    def upd(f):
        for v, c in zip(sea.data.vertices, base_co):
            v.co.z = 0.01 * math.sin(c.x * 50 + f * 0.2) + 0.008 * math.sin(c.y * 40 + f * 0.15)
        bob = 0.05 * math.sin(f * 0.12)
        bg_.location.z = bob; bg_.rotation_euler = (0.03 * math.sin(f * 0.1), 0.04 * math.sin(f * 0.13), 0)
        man[0].location.z = 1.05 + bob
        # net hauled up: under water -> out, swinging
        k = ease((f - 10) / max(1, (f_up - 10)))
        nz = -3.0 + 4.6 * k
        nx = 1.9 + 0.12 * math.sin(f * 0.15)
        net.location = (nx, -0.2, nz)
        net.rotation_euler.z = f * 0.02
        top = Vector((nx, -0.2, nz + 0.95))
        # hands on the rope, pulling
        pull = 0.12 * math.sin(f * 0.35) if f < f_up else 0
        hand_c = Vector((1.05, -0.05, 1.45 + bob + pull))
        for i, (a, h) in enumerate(zip(arms, hands)):
            hp = hand_c + Vector((0, 0.12 * (1 if i else -1), 0.1 * i))
            sh = Vector((0.3 + (0.25 if i else 0.15), 0.2 + (0.25 if i else -0.25), 1.3 + bob))
            d = hp - sh; a.location = sh + d / 2; a.scale = (1, 1, d.length / 0.75); point_dir(a, d)
            h.location = hp
        d = top - hand_c; rope.location = hand_c + d / 2; rope.scale = (1, 1, d.length); point_dir(rope, d)
        # dripping when the net breaks the surface
        for o, (dx, dy, ph) in zip(drips, dv):
            if nz > 0:
                tt = ((f * 0.04 + ph) % 1.0)
                o.location = (nx + dx, -0.2 + dy, nz - 0.6 - tt * (nz + 0.4)); o.scale = (0.05,) * 3
            else:
                o.scale = (0, 0, 0)
        # head: looks at the net, then droops when it's empty
        s = ease((f - F(t_empty)) / 12)
        head.location.z = 1.5 + bob
        head.rotation_euler = (-0.35 * s, 0, -0.5 + 0.1 * s)
        for p in pup: p.location.z = 1.81 - 0.03 * s
        mouth.scale = (0.1, 0.03, 0.03 + 0.03 * s)
        cam.location = (3.2 - f * 0.004, -6.2 + f * 0.006, 2.0); look(cam, (0.9, 0, 1.2))
    updates.append(upd)

elif SEG == 4:
    world_grad("#020814", "#0b1f3f", 1.0)
    # stars
    for i in range(160):
        v = Vector((random.uniform(-1, 1), random.uniform(0.2, 1), random.uniform(-1, 1))).normalized() * 60
        sph(tuple(v), (0.09,) * 3, M(WHITE, 0.5, emit=6), 6, 4, smooth=False)
    sun((0.4, 0.8, -0.6), 4.0, "#fff6ea", 1)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=3, location=(0, 0, 0))
    earth = bpy.context.object
    for p in earth.data.polygons: p.use_smooth = True
    m = bpy.data.materials.new("earth")
    try: m.use_nodes = True
    except Exception: pass
    N = m.node_tree.nodes; Lk = m.node_tree.links; b = N.get("Principled BSDF")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.6; nz.inputs["Detail"].default_value = 6
    rp = N.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.54; rp.color_ramp.elements[0].color = (*lin("#1268c9"), 1)
    rp.color_ramp.elements[1].position = 0.56; rp.color_ramp.elements[1].color = (*lin("#4cbf58"), 1)
    Lk.new(nz.outputs["Fac"], rp.inputs["Fac"]); Lk.new(rp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    earth.data.materials.append(m)
    atm = sph((0, 0, 0), (3.12,) * 3, M("#6fc8ff", 0.5, emit=0.6, alpha=0.12), 64, 32)
    # tiny glowing reef specks
    specks = []
    for i in range(40):
        lat = random.uniform(-0.45, 0.45); lon = random.uniform(0, 6.28)
        v = Vector((math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat))) * 3.01
        o = sph(tuple(v), (0.035,) * 3, M("#ff4fa0", 0.3, emit=8), 8, 6, smooth=False); parent(o, earth); specks.append(o)
    cam = camera((0, -4.8, 0.6), (0, 0, 0), 35)
    def upd(f):
        earth.rotation_euler = (0.35, 0, f * 0.012)
        k = ease(f / NF)
        cam.location = (0, -4.8 - 8.0 * k, 0.6 + 1.0 * k); look(cam, (0, 0, 0))
        pulse = 1 + 0.4 * math.sin(f * 0.4)
        for o in specks: o.scale = (0.035 * pulse,) * 3
    updates.append(upd)

# ---------------------------------------------------------------- render
frames = ONLY if ONLY is not None else list(range(0, NF, STEP))
for f in frames:
    sc.frame_set(f)
    for u in updates: u(f)
    sc.render.filepath = os.path.join(OUT, f"f{S['f0'] + f:05d}.png")
    bpy.ops.render.render(write_still=True)
print("DONE seg", SEG, len(frames))
