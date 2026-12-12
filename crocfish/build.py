# "What would happen if you stepped on a crocodile fish?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
import lib

def croc(col="#9c8a6c"):
    """Long flat fish (nose +X) with a wide flat crocodile-like head, head spines, skin fringe,
    and eyes with a lacy flap (iris lappet) that can cover the pupil."""
    m = M(col, 0.8)
    body = sph((-0.6, 0, 0), (1.5, 0.34, 0.17), m, 40, 16)
    head = sph((0.85, 0, 0.0), (0.7, 0.42, 0.13), m, 32, 16)
    for v in head.data.vertices:  # flatten to a snout
        v.co.y *= 1 - 0.45 * max(0.0, v.co.x)
    tail = cone((-2.25, 0, 0), 0.3, 0.0, 0.45, m, rot=(0, math.pi / 2, 0), scale=(1, 0.15, 1))
    mouth = cyl((1.2, 0, -0.03), 0.01, 1.0, M("#3a2a20", 0.7), rot=(math.pi / 2, 0, 0), verts=6); mouth.scale = (1, 1, 0.55)
    parts = [body, head, tail, mouth]
    spots = []
    for i in range(26):
        x = random.uniform(-1.9, 1.2)
        sp = sph((x, random.uniform(-0.25, 0.25), 0.15 if x < 0.3 else 0.12), (0.08, 0.08, 0.02), M("#4f4134", 0.8), 8, 6); parts.append(sp); spots.append(sp)
    for i in range(16):  # skin fringe around head edge
        a = i / 15 * math.pi - math.pi / 2
        parts.append(cone((0.65 + 0.6 * math.cos(a) * 0.7, 0.4 * math.sin(a) * 1.05, -0.02), 0.04, 0.0, 0.12, M("#b5a27f", 0.8), rot=(math.pi / 2 * (1 if a > 0 else -1), 0, 0), verts=4))
    for x in (0.55, 0.35, 0.15):  # head spines
        for s in (1, -1):
            parts.append(cone((x, 0.28 * s, 0.13), 0.025, 0.0, 0.14, M("#e8e0cc", 0.4), rot=(-0.9 * s, 0, 0), verts=5))
    eyes = []; flaps = []
    for s in (1, -1):
        parts.append(sph((0.55, 0.17 * s, 0.13), (0.11, 0.11, 0.08), M("#d8c07a", 0.3), 14, 8))
        e = sph((0.57, 0.17 * s, 0.2), (0.055,) * 3, M(BLACK, 0.1), 10, 6); parts.append(e); eyes.append(e)
    root = group(parts, (0, 0, 0))
    for s in (1, -1):  # lacy lappet: ring of tiny gold beads over the pupil
        fl = empty((0.57, 0.17 * s, 0.24)); parent(fl, root)
        for j in range(14):
            a = j / 14 * 6.28; r = 0.045 * (1 if j % 2 else 0.5)
            b = sph((0.57 + r * math.cos(a), 0.17 * s + r * math.sin(a), 0.24), (0.018,) * 3, M("#c9a24a", 0.4), 6, 4); parent(b, fl)
        flaps.append(fl)
    return {"root": root, "flaps": flaps, "spots": spots, "body": body, "head": head, "eyes": eyes}

def place(g, x, y, heading=0.0, rise=0.0):
    g["root"].location = (x, y, sand_h(x, y) + 0.1 + rise)
    g["root"].rotation_euler = (0, 0, heading)
def flap(g, k):
    for fl in g["flaps"]: fl.scale = (k + 0.0001,) * 3
def camo(g, k):
    """k=0 bright 'reveal' colour, k=1 sand camouflage."""
    a = Vector(lin("#c8712f")); b = Vector(lin("#d9c49a"))
    c = a.lerp(b, k)
    for o in (g["body"], g["head"]):
        o.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)

updates = []
if SEG < 5:
    fishes = reef_set(5)
    g = croc(); flap(g, 0)
    for p in [(-2.4, 1.6), (2.6, 2.4), (-1.0, 3.6)]:
        rock((p[0], p[1], sand_h(*p) + 0.1), (random.uniform(0.5, 0.9), random.uniform(0.4, 0.6), 0.35), "#7b6a58")
    if SEG == 0:
        t_st = word_t("stepped") or 1.4
        place(g, 0, 0.3, heading=-0.5); camo(g, 1.0)
        lg, foot = leg()
        cam = camera((3.0, -3.4, 1.5), (0, 0.3, 0.4), 30)
        def upd(f):
            k = ease((f - F(t_st) + 14) / 14)
            lg.location = (0.4, 0.25, 2.8 - 2.6 * k)
            fish_upd(fishes, f)
            cam.location = (3.0 - f * 0.006, -3.4 + f * 0.005, 1.5); look(cam, (0, 0.3, 0.4))
        updates.append(upd)
    elif SEG == 1:
        t_c = word_t("camouflage") or 1.6; t_cr = word_t("crocodile") or 4.0
        place(g, 0, 0.3, heading=-0.5)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.7, minor_radius=0.035); ring = lib._fin(bpy.context.object, M("#ffe11a", 0.3, emit=3.0)); ring.scale = (0, 0, 0)
        cam = camera((1.6, -2.8, 3.2), (0.0, 0.3, 0.1), 30)
        def upd(f):
            camo(g, ease((f - F(t_c) + 4) / 24))
            k = ease((f - F(t_cr)) / 8)
            ring.location = g["root"].matrix_world @ Vector((0.9, 0, 0.15)); ring.scale = (k, k * 0.7, k)
            ring.rotation_euler = (0, 0, -0.5)
            fish_upd(fishes, f)
            cam.location = (1.6 - f * 0.003, -2.8 + f * 0.003, 3.2 - f * 0.003); look(cam, (0.0, 0.3, 0.1))
        updates.append(upd)
    elif SEG == 2:
        t_st = word_t("step") or 0.2; t_sp = word_t("spines") or 1.6; t_cut = word_t("cut") or 3.0
        place(g, 0, 0.3, heading=-0.5); camo(g, 1.0)
        lg, foot = leg()
        fl = flash((0, 0, 0), "#ff3b30", 0.5)
        sp_objs = [o for o in g["root"].children if o.name.startswith("Cone") and o.data.materials and o.data.materials[0].name.startswith("#e8e0cc")]
        cam = camera((-1.8, -3.0, 1.4), (0.3, 0.2, 0.4), 32)
        def upd(f):
            k = ease((f - F(t_st)) / 12)
            lg.location = (0.4, 0.15, 2.6 - 2.35 * k)
            kv = ease((f - F(t_sp)) / 6)
            for sp in sp_objs:
                sp.data.materials[0] = M("#ff3b30", 0.3, emit=3.0) if kv > 0.5 else M("#e8e0cc", 0.4)
                sp.scale = (1, 1, 1 + 1.2 * kv)
            fl.location = (0.4, 0.15, sand_h(0, 0.3) + 0.35); flash_at(fl, f, F(t_cut), 0.5)
            fish_upd(fishes, f)
            cam.location = (-1.8 + f * 0.004, -3.0 + f * 0.006, 1.4); look(cam, (0.3, 0.3, 0.4))
        updates.append(upd)
    elif SEG == 3:
        t_l = word_t("lacy") or 2.6; t_w = word_t("watching") or 6.0
        place(g, 0, 0.3, heading=-0.5); camo(g, 1.0)
        prey = fish("#2fa8ff", 0.25)
        cam = camera((0.9, -0.6, 1.1), (0.45, 0.05, 0.25), 40)
        def upd(f):
            flap(g, ease((f - F(t_l)) / 10))
            for e in g["eyes"]:
                e.location.x = 0.57 + 0.015 * math.sin(f * 0.1)
            px = -1.5 + 3.0 * ease(f / NF)
            prey.location = (px, 1.4, sand_h(px, 1.4) + 0.7)
            fish_upd(fishes, f)
            zoom = ease((f - F(t_w) + 10) / 20)
            cam.location = (0.9 + 0.8 * zoom, -0.6 - 1.2 * zoom, 1.1 + 0.6 * zoom); look(cam, (0.45, 0.1, 0.25))
        updates.append(upd)
    else:
        t_wt = word_t("waits") or 0.6; t_s = word_t("snaps") or 3.0
        place(g, 0, 0.3, heading=-0.5); camo(g, 1.0); flap(g, 1.0)
        prey = fish("#ffd21f", 0.3, stripes=True)
        cam = camera((2.6, -2.6, 1.5), (0.3, 0.2, 0.4), 30)
        def upd(f):
            fs = F(t_s)
            pt = min(1.0, f / max(1, fs))
            hx = g["root"].matrix_world @ Vector((1.2, 0, 0))
            px = hx.x - 2.0 + 2.0 * pt
            gone = f > fs + 3
            prey.location = (px, hx.y + 0.3, sand_h(px, hx.y) + 0.55 - 0.2 * pt); prey.scale = (0, 0, 0) if gone else (0.3,) * 3
            lunge = math.sin(min(1.0, max(0.0, (f - fs) / 8)) * math.pi) if f >= fs else 0
            place(g, 0, 0.3, heading=-0.5, rise=0.25 * lunge)
            g["root"].rotation_euler = (0, -0.3 * lunge, -0.5)
            fish_upd(fishes, f)
            cam.location = (2.6 - f * 0.004, -2.6 + f * 0.004, 1.5); look(cam, (0.3, 0.2, 0.4))
        updates.append(upd)
else:
    g = croc(); flap(g, 0); camo(g, 0.6)
    def extra(f):
        a = f * 0.02
        place(g, 2.0 * math.cos(a), 1.5 + 1.2 * math.sin(a), heading=a + math.pi / 2, rise=1.0)
    updates.append(cta_reef(extra))

render(updates)
