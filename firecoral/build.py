# "What would happen if you touched fire coral?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

def fire_coral(size=1.0):
    """Mustard-yellow blade coral with white tips and a coat of stinging cells."""
    m = M("#d9a23a", 0.55); tipm = M("#fff6dc", 0.4, emit=0.4)
    parts = []; cells = []
    for i in range(7):
        a = i / 7 * 6.28 + random.uniform(-0.3, 0.3); h = random.uniform(1.2, 2.0)
        blade = cube((0.55 * math.cos(a), 0.55 * math.sin(a), h / 2), (0.32, 0.06, h / 2), m, bevel=0.05, rot=(0, random.uniform(-0.25, 0.25), a))
        parts.append(blade)
        tp = sph((0.55 * math.cos(a), 0.55 * math.sin(a), h), (0.32, 0.08, 0.08), tipm, 12, 6); tp.rotation_euler.z = a; parts.append(tp)
        for k in range(6):
            z = random.uniform(0.2, h); off = random.uniform(-0.28, 0.28)
            p = Vector((0.55 * math.cos(a), 0.55 * math.sin(a), z)) + Vector((math.cos(a), math.sin(a), 0)) * off
            nrm = Vector((-math.sin(a), math.cos(a), 0))
            for sgn in (1, -1):
                q = p + nrm * 0.07 * sgn
                c = sph(tuple(q), (0.025,) * 3, M("#ffffff", 0.3, emit=1.5), 6, 4); parts.append(c); cells.append((c, nrm * sgn))
    root = group(parts, (0, 0, 0)); root.scale = (size,) * 3
    return root, cells

def jelly(col="#c86bff"):
    m = M(col, 0.1, emit=0.8, alpha=0.6)
    parts = [sph((0, 0, 0), (0.6, 0.6, 0.42), m, 32, 16)]
    tents = []
    for i in range(8):
        a = i / 8 * 6.28
        t = cyl((0.4 * math.cos(a), 0.4 * math.sin(a), -0.7), 0.025, 1.3, m, verts=6); parts.append(t); tents.append(t)
    return group(parts, (0, 0, 0)), tents

updates = []
if SEG in (0, 1, 2, 4):
    fishes = reef_set(5)
    fc, cells = fire_coral(1.0); fc.location = (0, 0, sand_h(0, 0) - 0.05)
    if SEG == 0:
        t_t = word_t("touched") or 1.6
        ar, hand, fingers = arm(sleeve="#ff7a1a"); ar.rotation_euler.z = math.pi
        fl = flash((0.55, -0.1, 1.3), "#ff5a1f", 0.7)
        cam = camera((3.4, -3.8, 1.8), (0.3, 0, 1.1), 30)
        def upd(f):
            k = ease(f / (F(t_t) + 2)); back = ease((f - F(t_t) - 3) / 5)
            ar.location = (3.6 - 1.1 * k + 1.2 * back, -0.1, 1.3)
            flash_at(fl, f, F(t_t) + 1, 0.7, 8)
            fish_upd(fishes, f)
            cam.location = (3.4 - f * 0.006, -3.8 + f * 0.004, 1.8); look(cam, (0.4, 0, 1.1))
        updates.append(upd)
    elif SEG == 1:
        t_j = word_t("jellyfish") or 3.5
        jl, tents = jelly(); jl.location = (2.2, 0.5, 2.0); jl.scale = (0, 0, 0)
        cam = camera((2.0, -5.2, 2.2), (1.0, 0.2, 1.2), 30)
        def upd(f):
            g = ease((f - F(t_j) + 8) / 10)
            pul = 1 + 0.12 * math.sin(f * 0.25)
            jl.scale = (g * pul, g * pul, g / pul); jl.location.z = 2.0 + 0.15 * math.sin(f * 0.25)
            for i, t in enumerate(tents): t.rotation_euler.x = 0.15 * math.sin(f * 0.2 + i)
            fish_upd(fishes, f)
            cam.location = (2.0 - f * 0.004, -5.2 + f * 0.006, 2.2); look(cam, (1.0, 0.2, 1.2))
        updates.append(upd)
    elif SEG == 2:
        t_f = word_t("fire") or 3.0
        harp = []
        for c, d in cells:
            h = cyl((0, 0, 0), 0.008, 1, M("#fff2a8", 0.2, emit=4.0), verts=4); point_dir(h, d); h.scale = (1, 1, 0); harp.append((h, c, d))
        cam = camera((1.6, -1.8, 1.4), (0.2, 0, 1.1), 34)
        def upd(f):
            for i, (h, c, d) in enumerate(harp):
                k = ease((f - F(t_f) - (i % 7)) / 3)
                L = 0.35 * k
                bpy.context.view_layer.update()
                p = c.matrix_world.translation
                h.location = p + d * L / 2; h.scale = (1, 1, L)
                c.scale = (0.025 * (1 + k),) * 3
            fish_upd(fishes, f)
            cam.location = (1.6 - f * 0.004, -1.8 + f * 0.002, 1.4); look(cam, (0.2, 0, 1.1))
        updates.append(upd)
    else:
        hu, hp = human("#ff7a1a", mask=True, size=1.1)
        cam = camera((3.0, -6.4, 2.6), (0, 0, 1.4), 30)
        def upd(f):
            hu.location = (1.6, -1.6, 2.3 + 0.15 * math.sin(f * 0.07)); hu.rotation_euler = (1.25, 0, 2.6)
            fish_upd(fishes, f)
            cam.location = (3.0 - f * 0.006, -6.4 + f * 0.006, 2.6); look(cam, (0.4, 0, 1.4))
        updates.append(upd)
elif SEG == 3:
    reef_set(3)
    ar, hand, fingers = arm(); ar.location = (-1.6, 0, 1.0)
    spots = []
    for i in range(26):
        x = random.uniform(0.2, 1.75); y = random.uniform(-0.09, 0.09)
        s = sph((x - 1.6, y, 1.0 + 0.1), (0.05, 0.05, 0.03), M("#d8302a", 0.5), 8, 6); parent(s, ar); s.scale = (0, 0, 0); spots.append((s, x))
    t_r = word_t("rash") or 1.5
    cam = camera((-0.2, -1.9, 1.9), (-0.4, 0, 1.0), 34)
    def upd(f):
        for i, (s, x) in enumerate(spots):
            k = ease((f - F(t_r) + 10 - x * 10) / 8)
            p = 1 + 0.2 * math.sin(f * 0.5 + i)
            s.scale = (0.05 * k * p, 0.05 * k * p, 0.03 * k)
        cam.location = (-0.2 + f * 0.003, -1.9, 1.9); look(cam, (-0.4, 0, 1.0))
    updates.append(upd)
else:
    fc, _ = fire_coral(0.6); fc.location = (2.0, -0.4, sand_h(2.0, -0.4) - 0.05)
    updates.append(cta_reef())

render(updates)
