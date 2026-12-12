# "What would happen if you stepped on a devil scorpionfish?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
import lib

def devil(col="#8a6f5a"):
    """Lumpy camouflaged fish (nose +X): upturned mouth, dorsal spine row, folded pectoral 'wings'
    with bright orange undersides, and finger-like walking rays."""
    m = M(col, 0.8)
    body = sph((0, 0, 0), (0.95, 0.42, 0.38), m, 32, 16); bumpy(body, 0.12, 3.0)
    head = sph((0.7, 0, 0.05), (0.42, 0.4, 0.34), m, 24, 12); bumpy(head, 0.15, 3.5)
    tail = cone((-1.2, 0, 0.0), 0.32, 0.0, 0.5, m, rot=(0, math.pi / 2, 0), scale=(1, 0.2, 1))
    mouth = sph((1.05, 0, 0.18), (0.12, 0.3, 0.05), M("#3a1f18", 0.7), 16, 8)
    parts = [body, head, tail, mouth]
    for i in range(14):
        parts.append(sph((random.uniform(-0.8, 0.9), random.uniform(-0.35, 0.35), 0.33), (0.07, 0.07, 0.05), M(random.choice(["#5e4a3c", "#b59a7a", "#6f7a4a"]), 0.9), 8, 6))
    for s in (1, -1):
        parts.append(sph((0.8, 0.22 * s, 0.33), (0.09,) * 3, M("#d8c07a", 0.3), 12, 8))
        parts.append(sph((0.84, 0.25 * s, 0.38), (0.045,) * 3, M(BLACK, 0.1), 10, 6))
    root = group(parts, (0, 0, 0))
    spines = []
    for i in range(9):
        x = 0.55 - i * 0.17
        sp = cone((x, 0, 0.38), 0.035, 0.0, 0.45 - 0.02 * i, M("#e8e0cc", 0.4), rot=(0, -0.35, 0), verts=6)
        parent(sp, root); spines.append(sp)
    wings = []
    for s in (1, -1):
        piv = empty((0.25, 0.35 * s, 0.0)); parent(piv, root)
        top = sph((0.05, 0.75 * s, 0.0), (0.42, 0.45, 0.04), m, 20, 10); parent(top, piv)
        under = sph((0.05, 0.75 * s, -0.035), (0.4, 0.43, 0.03), M("#ff7a1a", 0.4, emit=0.6), 20, 10); parent(under, piv)
        band = sph((0.05, 0.95 * s, -0.04), (0.3, 0.12, 0.03), M("#ffd21f", 0.4, emit=0.6), 16, 8); parent(band, piv)
        wings.append((piv, s))
    legs = []
    for s in (1, -1):
        for j in range(2):
            lp = empty((0.45 - 0.2 * j, 0.32 * s, -0.25)); parent(lp, root)
            lg_ = cyl((0.45 - 0.2 * j, 0.32 * s, -0.4), 0.035, 0.32, m, verts=8); parent(lg_, lp)
            legs.append((lp, s, j))
    return {"root": root, "spines": spines, "wings": wings, "legs": legs}

def place(g, x, y, bury=0.6, heading=0.0, rise=0.0):
    g["root"].location = (x, y, sand_h(x, y) + 0.45 - 0.4 * bury + rise)
    g["root"].rotation_euler = (0, 0, heading)
def wings(g, k):
    for piv, s in g["wings"]:
        piv.rotation_euler = (s * (1.25 * k - 0.25 * (1 - k)), 0, 0)
        sc_ = 0.35 + 0.65 * k; piv.scale = (sc_, sc_, 1)
def walk(g, f, on):
    for lp, s, j in g["legs"]:
        lp.rotation_euler = (0, 0.5 * math.sin(f * 0.5 + j * math.pi + (s > 0) * 1.5) if on else 0, 0)

updates = []
if SEG < 5:
    fishes = reef_set(5)
    g = devil(); wings(g, 0)
    sand_patch = sph((0, 0, 0), (1.6, 1.2, 0.12), M("#e9d4a2", 0.85), 32, 16); bumpy(sand_patch, 0.12, 2.5)
    def cover(x, y, heading, k=1.0):
        sand_patch.location = (x - 0.4 * math.cos(heading), y - 0.4 * math.sin(heading), sand_h(x, y) + 0.05)
        sand_patch.rotation_euler = (0, 0, heading); sand_patch.scale = (1.6 * k, 1.2 * k, 0.12 * k + 0.0001)
    for p in [(-2.4, 1.6), (2.6, 2.4), (-1.0, 3.6)]:
        rock((p[0], p[1], sand_h(*p) + 0.1), (random.uniform(0.5, 0.9), random.uniform(0.4, 0.6), 0.35), "#7b6a58")
    if SEG == 0:
        t_st = word_t("stepped") or 1.4
        place(g, 0, 0.3, heading=-0.6); cover(0, 0.3, -0.6)
        lg, foot = leg()
        cam = camera((3.0, -3.4, 1.5), (0, 0.3, 0.4), 30)
        def upd(f):
            k = ease((f - F(t_st) + 14) / 14)
            lg.location = (-0.1, 0.45, 2.8 - 2.55 * k)
            fish_upd(fishes, f)
            cam.location = (3.0 - f * 0.006, -3.4 + f * 0.005, 1.5); look(cam, (0, 0.3, 0.4))
        updates.append(upd)
    elif SEG == 1:
        t_b = word_t("buries") or 0.4; t_w = word_t("walks") or 2.2
        cam = camera((2.4, -3.4, 2.0), (0.4, 0.3, 0.3), 30)
        def upd(f):
            kb = ease((f - F(t_b)) / 18) * (1 - ease((f - F(t_w) + 8) / 10))
            walking = f >= F(t_w) - 4
            x = -0.8 + (f - F(t_w) + 4) * 0.025 if walking else -0.8
            place(g, x, 0.3, bury=0.3 + 0.4 * kb, heading=0.0, rise=0.05 * abs(math.sin(f * 0.5)) if walking else 0)
            cover(x, 0.3, 0.0, kb)
            walk(g, f, walking)
            fish_upd(fishes, f)
            cam.location = (2.4 - f * 0.003, -3.4 + f * 0.004, 2.0); look(cam, (x + 0.6, 0.3, 0.3))
        updates.append(upd)
    elif SEG == 2:
        t_st = word_t("step") or 0.2; t_v = word_t("venomous") or 1.2
        place(g, 0, 0.3, heading=-0.6); cover(0, 0.3, -0.6, 0.6)
        lg, foot = leg()
        fl = flash((0, 0, 0), "#ff3b30", 0.5)
        cam = camera((-1.8, -3.0, 1.4), (0.0, 0.2, 0.4), 32)
        def upd(f):
            k = ease((f - F(t_st)) / 12)
            lg.location = (-0.1, 0.45, 2.6 - 2.3 * k)
            kv = ease((f - F(t_v)) / 6)
            for sp in g["spines"]:
                sp.data.materials[0] = M("#ff3b30", 0.3, emit=3.0) if kv > 0.5 else M("#e8e0cc", 0.4)
                sp.scale = (1, 1, 1 + 0.5 * kv)
            fl.location = (-0.1, 0.45, sand_h(0, 0.3) + 0.6); flash_at(fl, f, F(t_v), 0.5)
            fish_upd(fishes, f)
            cam.location = (-1.8 + f * 0.004, -3.0 + f * 0.006, 1.4); look(cam, (0.0, 0.3, 0.4))
        updates.append(upd)
    elif SEG == 3:
        t_sc = word_t("scared") or 0.6; t_fl = word_t("flashes") or 1.2; t_wr = word_t("warning") or 4.0
        place(g, 0, 0.3, bury=0.3, heading=-0.6)
        bpy.ops.mesh.primitive_torus_add(major_radius=1.4, minor_radius=0.035); ring = lib._fin(bpy.context.object, M("#ffe11a", 0.3, emit=3.0)); ring.scale = (0, 0, 0)
        intruder = fish("#2fa8ff", 0.4)
        cam = camera((1.0, -2.2, 3.2), (0.0, 0.3, 0.3), 34)
        def upd(f):
            kw = ease((f - F(t_fl)) / 5)
            wings(g, kw * (0.85 + 0.15 * math.sin(f * 0.6)))
            kr = ease((f - F(t_wr)) / 8)
            ring.location = (0, 0.3, sand_h(0, 0.3) + 0.5); ring.scale = (kr, kr, kr)
            back = ease((f - F(t_fl) - 6) / 20)
            ix = -2.0 + 1.2 * ease(f / max(1, F(t_fl))) - 2.0 * back
            intruder.location = (ix, 0.9, sand_h(ix, 0.9) + 0.9); intruder.rotation_euler = (0, 0, math.pi * back)
            fish_upd(fishes, f)
            cam.location = (1.0 - f * 0.002, -2.2 + f * 0.002, 3.2); look(cam, (0.0, 0.3, 0.3))
        updates.append(upd)
    else:
        t_h = word_t("hot") or 0.6; t_sh = word_t("shoes") or 3.4
        place(g, 0, 0.3, heading=-0.6); cover(0, 0.3, -0.6, 0.6)
        lg, foot = leg()
        shoe = cube((0, 0, 0), (0.22, 0.4, 0.09), M("#2f6fd6", 0.5), bevel=0.06)
        pot = cyl((0, 0, 0), 0.6, 0.6, M("#d8dde3", 0.2, coat=0.5), verts=32)
        water = cyl((0, 0, 0), 0.56, 0.05, M("#7fd6ff", 0.05, alpha=0.7), verts=32)
        steam = [sph((0, 0, 0), (0.0,) * 3, M("#ffffff", 0.9, alpha=0.5), 10, 6) for _ in range(6)]
        cam = camera((2.8, -3.4, 1.8), (0.3, 0.3, 0.6), 30)
        def upd(f):
            show_pot = f < F(t_sh) - 4
            kp = ease((f - F(t_h) + 6) / 8) if show_pot else 0
            pot.location = (1.4, -0.2, sand_h(1.4, -0.2) + 0.3); pot.scale = (kp, kp, kp)
            water.location = (1.4, -0.2, sand_h(1.4, -0.2) + 0.58); water.scale = (kp, kp, kp)
            for i, st in enumerate(steam):
                ph = (f * 0.03 + i / 6) % 1
                st.scale = (0.18 * math.sin(ph * math.pi) * kp,) * 3
                st.location = (1.4 + 0.2 * math.sin(i * 2 + f * 0.05), -0.2, sand_h(1.4, -0.2) + 0.7 + ph * 1.2)
            ks = ease((f - F(t_sh)) / 10)
            k = ease((f - F(t_sh) - 6) / 12)
            lg.location = (-0.1, 0.45, 2.6 - 2.2 * k)
            shoe.location = lg.location + Vector((0, -0.2, 0.05)); shoe.scale = (0.22 * ks, 0.4 * ks, 0.09 * ks)
            fish_upd(fishes, f)
            cam.location = (2.8 - f * 0.004, -3.4 + f * 0.004, 1.8); look(cam, (0.3, 0.3, 0.6))
        updates.append(upd)
else:
    g = devil()
    def extra(f):
        a = f * 0.02
        place(g, 2.0 * math.cos(a), 1.5 + 1.2 * math.sin(a), bury=0, heading=a + math.pi / 2, rise=1.0)
        wings(g, 0.6 + 0.3 * math.sin(f * 0.15))
    updates.append(cta_reef(extra))

render(updates)
