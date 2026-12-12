# "What would happen if a whale shark swallowed you?"  (open-ocean, gentle-giant twist)
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
import lib

def whaleshark():
    """Whale shark (nose +X), length ~6 units before scaling. Mouth is a hinged dark slot at the front."""
    m = M("#34495e", 0.45); bel = M("#e6edf2", 0.5)
    body = sph((0, 0, 0), (3.0, 0.95, 0.8), m, 48, 24)
    for v in body.data.vertices:  # broad flat head
        if v.co.x > 0.2:
            v.co.z *= 1 - 0.35 * (v.co.x - 0.2)
            v.co.y *= 1 + 0.12 * (v.co.x - 0.2)
    belly = sph((0.3, 0, -0.25), (2.6, 0.85, 0.5), bel, 32, 16)
    tail = cone((-3.3, 0, 0.3), 1.4, 0.0, 1.1, m, rot=(0, math.pi / 2 + 0.5, 0), scale=(1, 0.15, 1))
    tail2 = cone((-3.2, 0, -0.4), 0.9, 0.0, 0.9, m, rot=(0, math.pi / 2 - 0.6, 0), scale=(1, 0.15, 1))
    dors = cone((-0.7, 0, 0.9), 0.7, 0.0, 1.1, m, rot=(0, -0.45, 0), scale=(1, 0.14, 1))
    dors2 = cone((-2.2, 0, 0.55), 0.3, 0.0, 0.45, m, rot=(0, -0.45, 0), scale=(1, 0.14, 1))
    parts = [body, belly, tail, tail2, dors, dors2]
    for s in (1, -1):
        parts.append(cone((0.4, 0.95 * s, -0.35), 0.6, 0.0, 1.6, m, rot=(1.2 * s, 0, 0.5 * s), scale=(1, 0.12, 1)))
        parts.append(sph((2.45, 0.78 * s, 0.05), (0.08,) * 3, M(BLACK, 0.05), 10, 6))
        for k in range(3):  # ridges
            r = cyl((-0.6, (0.35 + 0.2 * k) * s, 0.62 - 0.12 * k), 0.035, 4.2, M("#2a3a4c", 0.5), rot=(0, math.pi / 2, 0), verts=8)
            parts.append(r)
        for k in range(5):  # gill slits
            parts.append(cube((1.6 - 0.14 * k, 0.92 * s, 0.0), (0.02, 0.01, 0.28), M("#22303d", 0.6)))
    spots = []
    sm = M("#f2f6fa", 0.4)
    for i in range(110):
        u = random.uniform(-0.95, 0.9); a = random.uniform(0.1, math.pi - 0.1)
        x = 3.0 * u; ry = 0.95 * math.sqrt(max(0, 1 - u * u)); rz = 0.8 * math.sqrt(max(0, 1 - u * u))
        if x > 0.2: rz *= 1 - 0.35 * (x - 0.2); ry *= 1 + 0.12 * (x - 0.2)
        y = ry * math.cos(a); z = rz * math.sin(a)
        if z < 0.12: continue
        s_ = sph((x, y, z), (0.055, 0.055, 0.03), sm, 8, 6); point_dir(s_, (0, y, z)); spots.append(s_)
    parts += spots
    root = group(parts, (0, 0, 0))
    jaw = empty((2.6, 0, -0.1))
    gape = sph((3.0, 0, -0.12), (0.12, 0.85, 0.2), M("#1a0f14", 0.7), 24, 12)
    lip = sph((2.95, 0, -0.28), (0.18, 0.9, 0.08), m, 24, 12)
    for o in (gape, lip): parent(o, jaw)
    parent(jaw, root)
    return {"root": root, "jaw": jaw, "gape": gape, "spots": spots}

def open_mouth(w, k):
    w["gape"].scale = (0.12, 0.85, 0.2 + 0.45 * k)
    w["jaw"].rotation_euler = (0, 0.35 * k, 0)

def ocean():
    world_grad("#02152c", "#2aa7d8", 1.0); sun((0.3, 0.1, 0.4), 2.6, "#eaf8ff", 20)
    motes = []
    for i in range(60):
        mo = sph((random.uniform(-10, 10), random.uniform(-6, 14), random.uniform(-4, 6)), (0.025,) * 3, M("#c8f0ff", 0.3, emit=0.8, alpha=0.6), 6, 4)
        motes.append((mo, mo.location.copy(), random.uniform(0, 6)))
    return motes
def motes_at(motes, f):
    for mo, base, ph in motes:
        mo.location = (base.x + 0.2 * math.sin(f * 0.03 + ph), base.y, base.z + 0.2 * math.sin(f * 0.02 + ph * 2))

def bus():
    parts = [cube((0, 0, 0), (1.8, 0.45, 0.55), M("#ffc61a", 0.4), bevel=0.08)]
    for i in range(6):
        parts.append(cube((-1.4 + i * 0.5, -0.46, 0.18), (0.18, 0.01, 0.17), M("#2b3b4f", 0.2)))
    for x in (-1.1, 1.1):
        for s in (1, -1):
            parts.append(cyl((x, 0.42 * s, -0.55), 0.22, 0.12, M("#1a1a1a", 0.6), rot=(math.pi / 2, 0, 0), verts=20))
    return group(parts, (0, 0, 0))

updates = []
motes = ocean()
w = whaleshark()
if SEG == 0:
    t_s = word_t("swallowed") or 1.6
    d, _ = human("#ff7a1a", mask=True, size=1.0)
    cam = camera((-1.2, -6.5, 0.6), (3.0, 0, 0.4), 26)
    def upd(f):
        k = ease(f / 70)
        w["root"].location = (13 - 7.0 * k, 3.0, 0.4); w["root"].rotation_euler = (0, 0, math.pi + 0.45); w["root"].scale = (1.8,) * 3
        open_mouth(w, ease((f - F(t_s) + 10) / 12))
        d.location = (2.2, -1.6, -1.2 + 0.05 * math.sin(f * 0.2)); d.rotation_euler = (0.3, 0, 0.9)
        motes_at(motes, f)
        cam.location = (-1.2 + f * 0.006, -6.5 + f * 0.01, 0.6); look(cam, (3.0, 0.5, 0.4))
    updates.append(upd)
elif SEG == 1:
    t_bus = word_t("bus") or 2.3; t_m = word_t("mouth") or 3.6
    b = bus(); b.scale = (0, 0, 0)
    d, _ = human("#ff7a1a", mask=True, size=0.9)
    tape = cyl((0, 0, 0), 0.04, 1.0, M("#ffe11a", 0.3, emit=2.5), verts=6)
    cam = camera((0.0, -14.0, 1.0), (0, 0, 0.2), 30)
    def upd(f):
        w["root"].location = (1.6 - f * 0.012, 0, 1.2); w["root"].rotation_euler = (0, 0, 0); w["root"].scale = (2.0,) * 3
        kb = grow_scale(f, F(t_bus), 1.0)
        b.scale = (3.4 * kb, 3.4 * kb, 3.4 * kb); b.location = (0.0 - f * 0.012, 0.6, -2.6)
        km = ease((f - F(t_m)) / 10)
        open_mouth(w, km)
        mx = w["root"].matrix_world @ Vector((3.02, 0, -0.15))
        tape.location = (mx.x + 0.3, mx.y - 1.9, mx.z); tape.rotation_euler = (math.pi / 2, 0, 0); tape.scale = (1, 1, max(0.001, 3.4 * km))
        d.location = (-7.5, -1.0, 2.0); d.rotation_euler = (0.2, 0, 0.3)
        motes_at(motes, f)
        cam.location = (0.0 - f * 0.01, -14.0 + f * 0.006, 1.0); look(cam, (-f * 0.01, 0, 0.0))
    updates.append(upd)
elif SEG == 2:
    t_tw = word_t("twist") or 1.0; t_th = word_t("throat") or 2.2; t_n = word_t("narrow") or 3.6
    bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.05); ring = lib._fin(bpy.context.object, M("#ff3b30", 0.3, emit=3.0)); ring.scale = (0, 0, 0)
    d, _ = human("#ff7a1a", mask=True, size=1.0)
    xs = [cyl((0, 0, 0), 0.07, 1.4, M("#ff3b30", 0.3, emit=3.0), verts=8) for _ in range(2)]
    cam = camera((8.5, -4.2, 0.8), (4.2, 0, -0.2), 30)
    def upd(f):
        w["root"].location = (0, 0, 0); w["root"].rotation_euler = (0, 0, 0); w["root"].scale = (1.6,) * 3
        open_mouth(w, 1.0)
        kt = ease((f - F(t_th)) / 10)
        ks = 1 - 0.65 * ease((f - F(t_n) + 4) / 10)
        ring.location = (5.0, -0.1, -0.2); ring.rotation_euler = (0, math.pi / 2, 0); ring.scale = (kt * ks, kt * ks, kt * ks)
        d.location = (5.2, 0.6, 0.9); d.rotation_euler = (0, 0, 1.0)
        kx = ease((f - F(t_n) - 4) / 5)
        for i, x in enumerate(xs):
            x.location = (5.2, -0.4, -0.2); x.rotation_euler = (0, 0.0, 0); x.rotation_euler = (0.8 * (1 if i else -1), 0, 0); x.scale = (kx,) * 3
        motes_at(motes, f)
        cam.location = (8.5 - f * 0.006, -4.2 + f * 0.004, 0.8); look(cam, (4.2, -0.6, -0.3))
    updates.append(upd)
elif SEG == 3:
    t_sp = word_t("spit") or 0.9; t_pl = word_t("plankton") or 3.4
    d, _ = human("#ff7a1a", mask=True, size=1.0)
    bub = [sph((0, 0, 0), (0.0,) * 3, M("#e8fbff", 0.05, emit=0.4, alpha=0.5), 10, 6) for _ in range(14)]
    plank = [sph((0, 0, 0), (0.04,) * 3, M("#9dff6a", 0.3, emit=2.0), 6, 4) for _ in range(40)]
    cam = camera((10.0, -6.0, 1.0), (4.0, 0, 0.0), 30)
    def upd(f):
        w["root"].location = (0, 0, 0); w["root"].rotation_euler = (0, 0, 0); w["root"].scale = (1.6,) * 3
        dsp = f - F(t_sp)
        kp = ease((f - F(t_pl)) / 10)
        open_mouth(w, 0.4 + 0.6 * kp if dsp > 10 else ease(-dsp / 8 + 1) if dsp > 0 else 1.0)
        kd = ease(dsp / 14)
        d.location = (4.6 + 2.0 * kd, -1.4 * kd, -0.2 + 0.5 * kd); d.rotation_euler = (0.5 * kd, 1.5 * kd, 0.4 + 2.0 * kd)
        for i, b in enumerate(bub):
            ph = max(0, dsp) * 0.06 + i * 0.07
            s = 0.18 * (1 - min(1, ph)) if dsp > 0 else 0
            b.scale = (s,) * 3; b.location = (4.9 + 2.5 * ph, 0.4 * math.sin(i * 2.1), -0.2 + 0.4 * math.cos(i * 1.3) + 0.5 * ph)
        for i, p in enumerate(plank):
            ph = (f * 0.012 + i / 40) % 1
            r = 2.0 * (1 - ph)
            p.location = (5.0 + 3.0 * (1 - ph), r * math.cos(i * 2.4 + ph * 4), -0.2 + r * 0.6 * math.sin(i * 2.4 + ph * 4))
            p.scale = (0.05 * kp,) * 3
        motes_at(motes, f)
        cam.location = (10.0 - f * 0.006, -6.0 + f * 0.006, 1.0); look(cam, (4.5, 0, 0.0))
    updates.append(upd)
elif SEG == 4:
    t_sp = word_t("spots") or 1.8; t_fp = word_t("fingerprint") or 2.8; t_sc = word_t("scientists") or 3.8
    glow = M("#ffe11a", 0.3, emit=4.0); sm = M("#f2f6fa", 0.4)
    order = sorted(range(len(w["spots"])), key=lambda i: w["spots"][i].location.x)
    cam_ = camera((0.5, -3.6, 2.2), (0.5, 0, 0.4), 30)
    scan = cyl((0, 0, 0), 0.03, 3.0, M("#35e0c2", 0.2, emit=4.0), verts=8)
    def upd(f):
        w["root"].location = (0, 0, 0); w["root"].rotation_euler = (0, 0, 0.05 * math.sin(f * 0.03)); w["root"].scale = (1.0,) * 3
        open_mouth(w, 0.1)
        kf = (f - F(t_fp)) / 24
        n = int(len(order) * max(0.0, min(1.0, kf)))
        for j, i in enumerate(order):
            w["spots"][i].data.materials[0] = glow if j < n else sm
        ks = ease((f - F(t_sc)) / 30)
        scan.location = (2.2 - 4.4 * ks, 0, 0.9); scan.rotation_euler = (math.pi / 2, 0, 0); scan.scale = (1, 1, 1 if 0 < ks < 1 else 0)
        motes_at(motes, f)
        cam_.location = (1.5 - f * 0.012, -3.6, 2.2); look(cam_, (1.2 - f * 0.012, 0, 0.3))
    updates.append(upd)
else:
    d, _ = human("#ff7a1a", mask=True, size=1.0)
    cam = camera((-6.0, -9.0, -1.0), (0, 0, 1.0), 26)
    def upd(f):
        w["root"].location = (-6 + f * 0.06, 2.0, 2.0); w["root"].rotation_euler = (0, -0.05, 0.1); w["root"].scale = (1.6,) * 3
        open_mouth(w, 0.3)
        d.location = (-3.0 + f * 0.05, -1.5, 0.0); d.rotation_euler = (math.pi / 2 - 0.2, 0, -math.pi / 2)
        motes_at(motes, f)
        cam.location = (-6.0 + f * 0.04, -9.0, -1.0); look(cam, (-1.0 + f * 0.05, 0, 1.0))
    updates.append(upd)

render(updates)
