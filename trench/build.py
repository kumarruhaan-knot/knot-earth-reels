# "What would happen if you fell into the Mariana Trench?"  (unique: deep-sea scale what-if)
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
import lib

def set_world(ramp, bg, depth):
    """depth 0 = sunlit blue, 1 = pitch black."""
    top = Vector(lin("#33c4e0")).lerp(Vector(lin("#000000")), min(1, depth * 1.2))
    bot = Vector(lin("#06304f")).lerp(Vector(lin("#000000")), min(1, depth * 1.5))
    ramp.color_ramp.elements[0].color = (*bot, 1); ramp.color_ramp.elements[1].color = (*top, 1)
    bg.inputs["Strength"].default_value = 0.9 * (1 - depth) + 0.02

def point(loc, energy, col="#ffffff"):
    ld = bpy.data.lights.new("p", "POINT"); ld.energy = energy; ld.color = lin(col); ld.shadow_soft_size = 1.0
    o = bpy.data.objects.new("p", ld); sc.collection.objects.link(o); o.location = loc; return o

def snailfish(col="#f2c4d0"):
    m = M(col, 0.2, emit=0.4, alpha=0.75)
    body = sph((0, 0, 0), (0.6, 0.35, 0.38), m, 24, 12)
    tail = sph((-0.75, 0, 0), (0.7, 0.12, 0.25), m, 20, 10)
    parts = [body, tail]
    for s in (1, -1):
        parts.append(sph((0.35, 0.22 * s, 0.12), (0.07,) * 3, M(BLACK, 0.1), 10, 6))
        parts.append(sph((0.0, 0.33 * s, -0.1), (0.25, 0.05, 0.2), m, 12, 6))
    return group(parts, (0, 0, 0))

def elephant():
    m = M("#8f949c", 0.7)
    parts = [sph((0, 0, 0), (1.0, 0.65, 0.6), m, 24, 12), sph((1.0, 0, 0.35), (0.45, 0.42, 0.42), m, 20, 10)]
    trunk = cyl((1.45, 0, -0.1), 0.1, 0.9, m, rot=(0, 0.25, 0), verts=10); parts.append(trunk)
    for s in (1, -1):
        parts.append(sph((0.85, 0.42 * s, 0.4), (0.12, 0.35, 0.4), m, 16, 8))
        parts.append(sph((1.3, 0.2 * s, 0.5), (0.05,) * 3, M(BLACK, 0.1), 8, 6))
    for x in (0.55, -0.55):
        for s in (1, -1):
            parts.append(cyl((x, 0.35 * s, -0.75), 0.17, 0.7, m, verts=12))
    return group(parts, (0, 0, 0))

updates = []
if SEG in (0, 2):
    ramp, bg = world_grad("#06304f", "#33c4e0", 0.9)
    sn = sun((0.3, 0.1, 0.4), 3.0, "#f3fbff", 15)
    diver, P = human(shirt="#ff4f8b", mask=True)
    lamp = point((0, -2.0, 1.5), 0.0, "#cfe8ff")
    bubbles = [sph((0, 0, 0), (0.05,) * 3, M("#e8fbff", 0.05, emit=0.4, alpha=0.55), 10, 6) for _ in range(14)]
    snow = [sph((random.uniform(-3, 3), random.uniform(-1, 3), random.uniform(-3, 4)), (0.025,) * 3, M("#ffffff", 0.5, emit=0.8), 6, 4) for _ in range(40)]
    if SEG == 0:
        t_f = word_t("fell") or 1.2
        surface = cyl((0, 0, 3.2), 30, 0.02, M("#8fe6ff", 0.05, alpha=0.5), verts=48)
        cam = camera((0, -6.0, 2.4), (0, 0, 1.6), 30)
        def upd(f):
            kf = ease((f - F(t_f) + 4) / 16)
            z = 3.0 - 3.6 * kf - 0.02 * max(0, f - F(t_f))
            diver.location = (0, 0, z); diver.rotation_euler = (0.3 * kf, 0.2 * math.sin(f * 0.1), 0.15 * math.sin(f * 0.07))
            set_world(ramp, bg, 0.05 * kf); sn.data.energy = 3.0
            for i, b in enumerate(bubbles):
                ph = (f * 0.03 + i / len(bubbles)) % 1
                b.location = (0.3 * math.sin(i * 2.1), -0.2 + 0.2 * math.cos(i), z + 1.8 + ph * 2.5); b.scale = (0.05 * kf,) * 3
            for s in snow: s.scale = (0, 0, 0)
            cam.location = (0, -6.0, 2.4 - 1.5 * kf); look(cam, (0, 0, z + 1.0))
        updates.append(upd)
    else:
        t_d = word_t("disappears") or 2.0; t_b = word_t("black") or 4.5; t_fr = word_t("freezing") or 5.3
        cam = camera((0, -5.0, 1.2), (0, 0, 1.0), 32)
        frost = [sph((0, 0, 0), (0.0,) * 3, M("#bfe9ff", 0.1, emit=1.5, alpha=0.8), 6, 4) for _ in range(20)]
        def upd(f):
            dk = ease((f - F(t_d) + 10) / (F(t_b) - F(t_d) + 20))
            set_world(ramp, bg, 0.1 + 0.9 * dk); sn.data.energy = 3.0 * (1 - dk) + 0.01
            lamp.data.energy = 150 * dk
            diver.location = (0, 0, 0.1 * math.sin(f * 0.05)); diver.rotation_euler = (0.25, 0.1 * math.sin(f * 0.08), 0.2 * math.sin(f * 0.05))
            for i, s in enumerate(snow):  # marine snow rushing up past the falling diver
                s.location.z = ((i * 0.173 + f * 0.08) % 7.0) - 3.0
                s.scale = (0.025 * dk + 0.0001,) * 3
            kf = ease((f - F(t_fr)) / 10)
            for i, fr in enumerate(frost):
                a = i / len(frost) * 6.28
                fr.location = (0.55 * math.cos(a), -0.3 + 0.3 * math.sin(a), 0.2 + (i % 5) * 0.35)
                fr.scale = (0.05 * kf,) * 3
            for b in bubbles: b.scale = (0, 0, 0)
            cam.location = (0.3 * math.sin(f * 0.02), -5.0 + f * 0.004, 1.2); look(cam, (0, 0, 1.0))
        updates.append(upd)
elif SEG == 1:
    # cross-section diagram: ocean, trench, Everest dropped in
    world_grad("#0b1b2e", "#1c4a6e", 0.8); sun((0.6, 0.2, 0.5), 3.0, "#ffffff", 10)
    water = cube((0, 2.6, -5.5), (14, 0.2, 5.5), M("#1f7fc6", 0.6))
    surf = cube((0, -0.5, 0.0), (14, 3.0, 0.06), M("#bff3ff", 0.2, emit=1.5))
    sky = cube((0, 2.6, 4.0), (14, 0.2, 4.0), M("#9fdcff", 0.6, emit=0.5))
    lw = cube((-8.0, 0, -6.5), (5.0, 2.2, 3.5), M("#5b4a3c", 0.9))
    rw = cube((8.0, 0, -6.5), (5.0, 2.2, 3.5), M("#5b4a3c", 0.9))
    floor = cube((0, 0, -11.6), (14, 2.2, 0.6), M("#4a3b30", 0.9))
    ev = cone((0, 0, 0), 2.6, 0.0, 8.8, M("#8d7f74", 0.8), verts=24)
    cap = cone((0, 0, 0), 0.98, 0.0, 2.9, M("#ffffff", 0.5), verts=24)
    lineq = cube((0, -2.1, 0), (14, 0.03, 0.03), M("#ffe11a", 0.3, emit=4.0))
    t_e = word_t("Everest") or 2.4; t_p = word_t("peak") or 4.2
    cam = camera((0, -26, -4.5), (0, 0, -4.5), 32)
    def upd(f):
        kd = ease((f - F(t_e) + 2) / 26)
        bottom = 6.0 - (6.0 + 11.0) * kd  # cone base z
        ev.location = (0, 0, bottom + 4.4); cap.location = (0, 0, bottom + 8.8 - 1.45)
        kp = ease((f - F(t_p)) / 8)
        lineq.location = (0, -2.1, bottom + 8.8); lineq.scale = (14 * kp, 0.03, 0.03)
        cam.location = (0, -26 + 2 * ease(f / NF), -4.5); look(cam, (0, 0, -4.5))
    updates.append(upd)
elif SEG == 3:
    world_grad("#000000", "#02060c", 0.05)
    lamp = point((0.5, -2.5, 3.0), 260, "#cfe8ff")
    floor = sand(30, "#3b3a3f", -0.0)
    t_p = word_t("pressure") or 1.0; t_el = word_t("elephant") or 4.6; t_th = word_t("thumb") or 5.6
    thumb = group([cyl((0, 0, 0.6), 0.35, 1.2, M("#c98b5e", 0.55), verts=24), sph((0, 0, 1.2), (0.35, 0.35, 0.3), M("#c98b5e", 0.55), 24, 12),
                   sph((0, -0.12, 1.3), (0.22, 0.2, 0.12), M("#f2d2c0", 0.3), 16, 8)], (0, 0, 0))
    el = elephant()
    arrows = [cone((0, 0, 0), 0.15, 0.0, 0.5, M("#ff3b30", 0.3, emit=3.0), verts=8) for _ in range(8)]
    cam = camera((2.6, -4.2, 2.0), (0, 0, 1.2), 30)
    def upd(f):
        kp = ease((f - F(t_p)) / 10)
        for i, a in enumerate(arrows):
            ang = i / len(arrows) * 6.28
            r = 1.6 - 0.25 * math.sin(f * 0.4)
            a.location = (r * math.cos(ang), r * math.sin(ang), 1.0); point_dir(a, (-math.cos(ang), -math.sin(ang), 0))
            a.scale = (kp, kp, kp) if f < F(t_el) - 4 else (0, 0, 0)
        ke = ease((f - F(t_el) + 4) / 10)
        el.location = (0, 0.1, 6.0 - (6.0 - 2.25) * ke); el.scale = (0.75 * ke + 0.001,) * 3
        squish = 1 - 0.25 * ease((f - F(t_el) - 6) / 4)
        thumb.scale = (1 + (1 - squish), 1 + (1 - squish), squish)
        el.location.z = 6.0 - (6.0 - (1.5 * squish + 0.75)) * ke
        cam.location = (2.6 - f * 0.004, -4.2 + f * 0.003, 2.0 + 1.0 * ke); look(cam, (0, 0, 1.2 + 0.8 * ke))
    updates.append(upd)
elif SEG == 4:
    world_grad("#000000", "#020814", 0.05)
    point((0.0, -3.0, 2.5), 220, "#cfe8ff")
    floor = sand(30, "#3b3a3f", 0.0)
    fishes = [snailfish() for _ in range(4)]
    snow = [sph((random.uniform(-3, 3), random.uniform(-1, 4), random.uniform(0, 4)), (0.025,) * 3, M("#ffffff", 0.5, emit=0.8), 6, 4) for _ in range(30)]
    t_s = word_t("snailfish") or 2.5; t_c = word_t("crushed") or 5.0
    cam = camera((0, -5.0, 1.6), (0, 0.5, 1.2), 30)
    def upd(f):
        for i, g in enumerate(fishes):
            x = -2.5 + ((f * 0.012 + i * 0.3) % 1) * 5.0 if i else 0.0
            g.location = (x if i else 0.3 * math.sin(f * 0.03), 0.5 + i * 0.8, 0.9 + 0.35 * i + 0.1 * math.sin(f * 0.1 + i))
            wob = 1 + 0.08 * math.sin(f * 0.3 + i)
            g.scale = (0.9 * wob, 0.9 / wob, 0.9 / wob) if i == 0 else (0.6,) * 3
            g.rotation_euler = (0, 0, 0.15 * math.sin(f * 0.2 + i))
        kc = ease((f - F(t_c)) / 6)
        g0 = fishes[0]
        sq = 1 - 0.35 * kc * (1 - ease((f - F(t_c) - 10) / 8))
        g0.scale = (0.9 / sq, 0.9 / sq, 0.9 * sq)
        for i, s in enumerate(snow): s.location.z = (i * 0.137 - f * 0.01) % 4
        cam.location = (0.2 * math.sin(f * 0.02), -5.0 + f * 0.006, 1.6); look(cam, (0, 0.5, 1.2))
    updates.append(upd)
else:
    sf = snailfish("#ffd2e0")
    def extra(f):
        a = f * 0.02
        sf.location = (2.0 * math.cos(a), 1.5 + 1.2 * math.sin(a), 2.2); sf.rotation_euler = (0, 0, a + math.pi / 2); sf.scale = (0.6,) * 3
    updates.append(cta_reef(extra))

render(updates)
