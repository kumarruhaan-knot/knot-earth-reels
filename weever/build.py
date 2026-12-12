# "What would happen if you stepped on a weever fish?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
import lib

def weever(col="#d9c08a"):
    """Long sandy fish (nose +X), eyes on top, black venomous dorsal fin on a hinge."""
    m = M(col, 0.5, coat=0.3)
    body = sph((0, 0, 0), (1.25, 0.26, 0.3), m, 40, 20)
    belly = sph((0.1, 0, -0.08), (1.05, 0.22, 0.2), M("#f4ecd8", 0.5), 24, 12)
    tail = cone((-1.35, 0, 0), 0.32, 0.0, 0.5, m, rot=(0, math.pi / 2, 0), scale=(1, 0.2, 1))
    mouth = sph((1.18, 0, 0.05), (0.12, 0.14, 0.04), M("#3a1f1a", 0.6), 12, 8); mouth.rotation_euler = (0, -0.6, 0)
    parts = [body, belly, tail, mouth]
    for s in (1, -1):
        parts.append(sph((0.85, 0.11 * s, 0.24), (0.09,) * 3, M("#f6f0c8", 0.2), 12, 8))
        parts.append(sph((0.9, 0.12 * s, 0.31), (0.045,) * 3, M(BLACK, 0.1), 10, 6))
    for i in range(14):
        parts.append(sph((random.uniform(-1.0, 0.8), random.uniform(-0.2, 0.2), 0.24), (0.06, 0.04, 0.02), M("#8f7449", 0.8), 8, 6))
    root = group(parts, (0, 0, 0))
    hinge = empty((0.45, 0, 0.26))
    fin = cone((0.45, 0, 0.42), 0.22, 0.0, 0.34, M("#151515", 0.3), rot=(0, -0.3, 0), scale=(1, 0.12, 1))
    spines = []
    for i in range(5):
        sp = cone((0.3 + i * 0.07, 0, 0.5), 0.02, 0.0, 0.42, M("#151515", 0.2), verts=5); spines.append(sp)
    tips = [sph((0.3 + i * 0.07, 0, 0.71), (0.022,) * 3, M("#ff3b30", 0.3), 8, 6) for i in range(5)]
    for o in [fin] + spines + tips: parent(o, hinge)
    parent(hinge, root)
    return {"root": root, "fin": hinge, "tips": tips}

def place(w, x, y, bury=0.0, heading=0.0, rise=0.0, wig=0.0):
    w["root"].location = (x, y, sand_h(x, y) + 0.22 - 0.32 * bury + rise)
    w["root"].rotation_euler = (0, 0, heading + wig)

def fin_up(w, k):
    w["fin"].rotation_euler = (0, -1.2 * (1 - k), 0)

updates = []
if SEG < 5:
    fishes = reef_set(5)
    w = weever()
    for p in [(-2.4, 1.6), (2.6, 2.4), (-1.0, 3.6)]:
        rock((p[0], p[1], sand_h(*p) + 0.1), (random.uniform(0.5, 0.9), random.uniform(0.4, 0.6), 0.35), "#7b6a58")
    if SEG == 0:
        t_st = word_t("stepped") or 1.2
        place(w, 0, 0.3, bury=0.8, heading=-0.4); fin_up(w, 0)
        lg, foot = leg()
        cam = camera((3.4, -3.6, 1.5), (0, 0.3, 0.5), 30)
        def upd(f):
            k = ease((f - F(t_st) + 14) / 14)
            lg.location = (0.25, 0.1, 2.8 - 2.55 * k)
            fin_up(w, ease((f - F(t_st) - 4) / 4))
            fish_upd(fishes, f)
            cam.location = (3.4 - f * 0.006, -3.6 + f * 0.005, 1.5); look(cam, (0, 0.3, 0.5))
        updates.append(upd)
    elif SEG == 1:
        t_b = word_t("bury") or 0.5; t_p = word_t("paddle") or 3.5
        bpy.ops.mesh.primitive_torus_add(major_radius=0.35, minor_radius=0.03); ring = lib._fin(bpy.context.object, M("#ffe11a", 0.3, emit=3.0)); ring.scale = (0, 0, 0)
        hu, hp = human("#ff4f8b", size=1.0)
        cam = camera((1.2, -3.6, 2.6), (0, 0.3, 0.1), 32)
        def upd(f):
            kb = ease((f - F(t_b)) / 30)
            place(w, 0, 0.3, bury=kb * 0.85, heading=-0.4, wig=0.25 * math.sin(f * 1.2) * (1 - kb)); fin_up(w, 0)
            k = ease((f - F(t_b) - 30) / 8)
            ring.location = w["root"].matrix_world @ Vector((0.88, 0, 0.3)); ring.scale = (k, k, k)
            kp = ease((f - F(t_p) + 12) / 30)
            hu.location = (-3.0 + 1.6 * kp, 2.2, sand_h(-3.0, 2.2)); hu.rotation_euler = (0, 0, -math.pi / 2)
            fish_upd(fishes, f)
            cam.location = (1.2 - f * 0.004, -3.6 + f * 0.008, 2.6 - f * 0.004); look(cam, (0, 0.3, 0.1))
        updates.append(upd)
    elif SEG == 2:
        t_st = word_t("step") or 0.2; t_sp = word_t("spines") or 1.6; t_v = word_t("venom") or 3.0
        place(w, 0, 0.3, bury=0.8, heading=-0.4)
        lg, foot = leg()
        fl = flash((0, 0, 0), "#ff3b30", 0.5)
        cam = camera((-2.6, -2.8, 1.2), (0.2, 0.3, 0.5), 32)
        def upd(f):
            k = ease((f - F(t_st)) / 12)
            lg.location = (0.35, 0.25, 2.6 - 2.15 * k)
            fin_up(w, ease((f - F(t_sp)) / 5))
            for tp in w["tips"]:
                tp.data.materials[0] = M("#ff3b30", 0.3, emit=4.0 if f > F(t_v) else 0.0)
            fl.location = w["root"].matrix_world @ Vector((0.45, 0, 0.75)); flash_at(fl, f, F(t_v), 0.6)
            fish_upd(fishes, f)
            cam.location = (-2.6 + f * 0.004, -2.8 + f * 0.006, 1.2); look(cam, (0.2, 0.3, 0.5))
        updates.append(upd)
    elif SEG == 3:
        t_p = word_t("pain") or 0.3; t_sw = word_t("swell") or 3.0
        place(w, 1.6, 1.4, bury=0.8, heading=0.4)
        lg, foot = leg()
        lg.location = (0, 0, 0.0)
        glow = [sph((0, 0, 0), (0.0,) * 3, M("#ff2a2a", 0.3, emit=3.0, alpha=0.7), 12, 8) for _ in range(6)]
        cam = camera((0.6, -4.2, 1.4), (0, 0, 1.0), 32)
        def upd(f):
            kp = ease((f - F(t_p)) / 30)
            for i, g in enumerate(glow):
                ph = (f * 0.03 + i / 6) % 1
                s = 0.13 * kp * math.sin(ph * math.pi); g.scale = (s,) * 3; g.location = (0, -0.05, 0.1 + 2.2 * ph)
            ks = ease((f - F(t_sw)) / 16)
            foot.scale = (0.18 * (1 + 0.45 * ks), 0.34 * (1 + 0.25 * ks), 0.12 * (1 + 0.6 * ks + 0.05 * math.sin(f * 0.5) * ks))
            foot.data.materials[0] = M("#c98b5e", 0.55) if ks < 0.5 else M("#d8665a", 0.5)
            fish_upd(fishes, f)
            cam.location = (0.6 - f * 0.003, -4.2 + f * 0.006, 1.4); look(cam, (0, 0, 0.9))
        updates.append(upd)
    else:
        t_h = word_t("hot") or 0.8; t_sh = word_t("shoes") or 5.0
        place(w, 2.0, 2.2, bury=0.8, heading=0.6)
        lg, foot = leg()
        tub = cyl((0, 0, 0.45), 0.75, 0.9, M("#9ad8ff", 0.05, alpha=0.4), verts=32)
        rim = cyl((0, 0, 0.45), 0.8, 0.92, M("#ff9a3d", 0.4, alpha=0.35), verts=32)
        steam = [sph((0, 0, 0), (0.0,) * 3, M("#ffffff", 0.9, emit=0.3, alpha=0.25), 10, 6) for _ in range(10)]
        shoe = sph((0, 0, 0), (0.0,) * 3, M("#2f8cff", 0.4, coat=0.5), 24, 12)
        cam = camera((0.8, -4.4, 2.0), (0, 0, 0.9), 32)
        def upd(f):
            ks = ease((f - F(t_sh) + 8) / 10)
            kd = ease((f - F(t_h) + 6) / 14) * (1 - ks)
            lg.location = (0, 0, 2.2 - 1.9 * kd)
            tub.scale = rim.scale = ((1 - ks),) * 3
            for i, s_ in enumerate(steam):
                ph = (f * 0.02 + i / 10) % 1
                s = 0.16 * math.sin(ph * math.pi) * (1 - ks) * ease((f - F(t_h)) / 10)
                s_.scale = (s,) * 3; s_.location = (0.4 * math.sin(i * 2.3), 0.3 * math.cos(i * 1.7), 1.0 + 1.6 * ph)
            if ks > 0:
                lg.location = (0, 0, 0.12)
            fp = foot.matrix_world.translation
            sk = grow_scale(f, F(t_sh), 1.0)
            shoe.scale = (0.22 * sk, 0.4 * sk, 0.16 * sk); shoe.location = (fp.x, fp.y, fp.z)
            fish_upd(fishes, f)
            cam.location = (0.8 - f * 0.003, -4.4 + f * 0.004, 2.0); look(cam, (0, 0, 0.9))
        updates.append(upd)
else:
    w = weever()
    def extra(f):
        a = f * 0.025
        place(w, 2.2 * math.cos(a), 1.5 + 1.2 * math.sin(a), heading=a + math.pi / 2, rise=1.0, wig=0.2 * math.sin(f * 0.8))
        fin_up(w, 1)
    updates.append(cta_reef(extra))

render(updates)
