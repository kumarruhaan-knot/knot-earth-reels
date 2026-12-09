# "What would happen if you stepped on a sea urchin?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

def urchin(size=1.0):
    """Long-spined urchin: dark round test with ~70 thin radiating spines (each on its own pivot)."""
    body = sph((0, 0, 0), (0.45, 0.45, 0.36), M("#1d1028", 0.4, coat=0.5), 32, 16)
    ring = sph((0, 0, 0.3), (0.12, 0.12, 0.06), M("#ff8a1f", 0.3, emit=1.5), 16, 8)
    root = group([body, ring], (0, 0, 0))
    spines = []
    rnd = random.Random(11)
    for i in range(70):
        z = rnd.uniform(-0.2, 1.0); a = rnd.uniform(0, 6.28); r = math.sqrt(max(0, 1 - z * z))
        d = Vector((r * math.cos(a), r * math.sin(a), z)).normalized()
        L = rnd.uniform(1.0, 1.6)
        h = empty(tuple(d * 0.38))
        sp = cone((0, 0, L / 2), 0.035, 0.004, L, M("#140a1c", 0.3, coat=0.6), verts=6)
        parent(sp, h); point_dir(h, d); parent(h, root)
        spines.append({"h": h, "d": d, "L": L})
    root.scale = (size,) * 3
    return {"root": root, "spines": spines}

def algae_patch(loc, n=9):
    out = []
    for i in range(n):
        p = (loc[0] + random.uniform(-0.5, 0.5), loc[1] + random.uniform(-0.5, 0.5))
        o = sph((p[0], p[1], sand_h(*p) + 0.05), (0.18, 0.18, 0.1), M("#4fbf3a", 0.6), 10, 6)
        out.append(o)
    return out

updates = []
if SEG < 5:
    fishes = reef_set(5)
    u = urchin(0.9); u["root"].location = (0, 0.3, sand_h(0, 0.3) + 0.25)
    for p in [(-1.8, 0.8), (1.9, 1.2), (-1.0, 2.6), (2.6, 2.8)]:
        rock((p[0], p[1], sand_h(*p) + 0.1), (random.uniform(0.5, 0.9), random.uniform(0.4, 0.6), 0.35), "#7b6a58")
    def sway(f):
        for i, s in enumerate(u["spines"]):
            s["h"].scale = (1, 1, 1 + 0.04 * math.sin(f * 0.15 + i))

    if SEG == 0:
        t_st = word_t("stepped") or 1.5
        lg, foot = leg()
        cam = camera((3.8, -3.6, 1.6), (0, 0.3, 0.7), 30)
        def upd(f):
            k = ease((f - F(t_st) + 14) / 14)
            lg.location = (-0.05, 0.3, 3.4 - 2.25 * k)
            sway(f); fish_upd(fishes, f)
            cam.location = (3.8 - f * 0.006, -3.6 + f * 0.004, 1.6); look(cam, (0, 0.3, 0.8))
        updates.append(upd)
    elif SEG == 1:
        t_sn = word_t("snap") or 3.5
        cam = camera((2.6, -2.6, 1.2), (0, 0.3, 0.6), 34)
        snapped = u["spines"][:14]
        for s in snapped:
            s["mw"] = s["h"].matrix_world.copy()
        def upd(f):
            sway(f)
            d = f - F(t_sn)
            for j, s in enumerate(snapped):
                if d > j * 0.6:
                    dd = d - j * 0.6
                    s["h"].location = s["d"] * (0.38 + 0.05 * dd) - Vector((0, 0, 0.012 * dd * dd)) * 0.3
                    s["h"].scale = (1, 1, 0.55)
            fish_upd(fishes, f)
            a = -0.8 + f * 0.006
            cam.location = (3.2 * math.cos(a), 0.3 + 3.2 * math.sin(a), 1.2 + f * 0.002); look(cam, (0, 0.3, 0.6))
        updates.append(upd)
    else:
        u["root"].location.x = 2.2 if SEG != 4 else -0.8
        if SEG in (2, 3):
            lg, foot = leg()
            tips = []
            for i in range(14):
                a = random.uniform(0, 6.28); r = math.sqrt(random.uniform(0.0, 0.7))
                x = 0.15 * r * math.cos(a); y = -0.2 + 0.3 * r * math.sin(a)
                zz = 0.05 + 0.12 * math.sqrt(max(0.05, 1 - r * r)) + 0.012
                t = sph((x, y, zz), (0.05, 0.05, 0.02), M("#140a1c", 0.3), 8, 6)
                parent(t, lg); t.scale = (0, 0, 0); tips.append(t)
            lg.location = (-0.6, 0.6, sand_h(-0.6, 0.6) + 0.07)
            lg.rotation_euler = (0, 0, 0.3)
            cam = camera((0.5, -1.2, 1.1), (-0.55, 0.4, 0.1), 32)
            red = M("#d8463a", 0.5); purple = M("#a33cff", 0.3, emit=2.0, alpha=0.45)
            if SEG == 2:
                t_tips = word_t("stuck") or 1.5; t_v = word_t("venom") or 4.0
                glow = sph((-0.54, 0.41, 0.15), (0.0,) * 3, purple, 16, 8)
                def upd(f):
                    for i, t in enumerate(tips):
                        k = ease((f - F(t_tips) + 4 - i * 1.5) / 4); t.scale = (0.05 * k, 0.05 * k, 0.02 * k)
                    g = ease((f - F(t_v) + 4) / 8) * (0.3 + 0.04 * math.sin(f * 0.5))
                    glow.scale = (g, g * 1.2, g * 0.4)
                    fish_upd(fishes, f)
                    cam.location = (0.5 - f * 0.002, -1.2 + f * 0.002, 1.1); look(cam, (-0.55, 0.4, 0.1))
                updates.append(upd)
            else:
                t_th = word_t("throbs") or 0.6; t_tat = word_t("tattoos") or 4.5
                for t in tips: t.scale = (0.05, 0.05, 0.02)
                def upd(f):
                    pulse = 1 + 0.03 * max(0, math.sin(f * 0.45)) * ease((f - F(t_th)) / 6)
                    foot.scale = (0.18 * pulse, 0.34 * pulse, 0.12 * pulse)
                    if f >= F(t_th) and foot.data.materials[0] is not red: foot.data.materials[0] = red
                    fish_upd(fishes, f)
                    z = ease((f - F(t_tat) + 20) / 30)
                    cam.location = (0.5 - 0.5 * z, -1.2 + 0.6 * z, 1.1 - 0.1 * z); look(cam, (-0.55, 0.4, 0.1))
                updates.append(upd)
        else:  # SEG 4: hot water then urchin grazing algae
            t_hot = word_t("hot") or 3.0; t_alg = word_t("urchins") or 6.0
            patch = algae_patch((0.9, 0.3), 12)
            bowl = cyl((-2.6, -1.2, 0.0), 0.8, 0.6, M("#e8eef2", 0.2), verts=32)
            water = cyl((-2.6, -1.2, 0.29), 0.72, 0.04, M("#ff9b4a", 0.1, emit=1.2), verts=32)
            steam = [sph((0, 0, 0), (0.0,) * 3, M("#ffffff", 0.5, emit=0.6, alpha=0.5), 10, 6) for _ in range(6)]
            for o in (bowl, water): o.scale = (0, 0, 0)
            cam = camera((0, -5.5, 2.0), (-0.6, 0.3, 0.5), 30)
            def upd(f):
                sway(f)
                kb = ease((f - F(t_hot) + 4) / 6) * (1 - ease((f - F(t_alg) + 6) / 6))
                bowl.scale = (kb, kb, kb); water.scale = (kb, kb, kb)
                for i, s in enumerate(steam):
                    ph = (f * 0.03 + i / 6) % 1
                    r = 0.22 * math.sin(ph * math.pi) * kb
                    s.scale = (r,) * 3; s.location = (-2.6 + 0.3 * math.sin(i * 2 + f * 0.05), -1.2, 0.4 + ph * 1.4)
                ka = ease((f - F(t_alg)) / 70)
                ux = -0.8 + 2.2 * ka
                u["root"].location = (ux, 0.3, sand_h(ux, 0.3) + 0.25)
                for o in patch:
                    kk = 1 - ease((ux + 0.4 - o.location.x) / 0.5) if ka > 0 else 1
                    o.scale = (0.18 * kk, 0.18 * kk, 0.1 * kk)
                fish_upd(fishes, f)
                cam.location = (0.4 * math.sin(f * 0.01), -5.5 + f * 0.006, 2.0); look(cam, (-0.6 + 1.4 * ka, 0.3, 0.5))
            updates.append(upd)
else:
    u = urchin(0.45); u["root"].location = (1.6, -0.9, sand_h(1.6, -0.9) + 0.15)
    updates.append(cta_reef())

render(updates)
