# "What would happen if you stepped on a stargazer?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
import lib

def stargazer(col="#8a7a66"):
    """Boxy fish buried face-up (nose +X): eyes on top, huge upturned mouth on a hinge, spines behind head."""
    m = M(col, 0.6)
    head = cube((0.3, 0, 0), (0.55, 0.5, 0.32), m, bevel=0.2)
    body = sph((-0.6, 0, -0.05), (0.9, 0.42, 0.3), m, 32, 16)
    tail = cone((-1.55, 0, -0.05), 0.3, 0.0, 0.45, m, rot=(0, math.pi / 2, 0), scale=(1, 0.2, 1))
    parts = [head, body, tail]
    for i in range(18):  # white speckles
        parts.append(sph((random.uniform(-1.2, 0.7), random.uniform(-0.4, 0.4), 0.3), (0.05, 0.05, 0.02), M("#efe8da", 0.5), 8, 6))
    eyes = []
    for s in (1, -1):
        parts.append(sph((0.35, 0.18 * s, 0.33), (0.13, 0.13, 0.1), M("#f6f0c8", 0.2), 14, 8))
        e = sph((0.37, 0.18 * s, 0.42), (0.065,) * 3, M(BLACK, 0.1), 10, 6); parts.append(e); eyes.append(e)
    root = group(parts, (0, 0, 0))
    jaw = empty((0.85, 0, 0.0))
    lip = sph((0.95, 0, 0.28), (0.12, 0.42, 0.06), M("#5b4a3c", 0.6), 20, 10)
    gape = sph((0.92, 0, 0.31), (0.06, 0.36, 0.04), M("#2a0e10", 0.7), 16, 8)
    fringe = [cone((0.99, -0.32 + i * 0.08, 0.34), 0.02, 0.0, 0.1, M("#efe8da", 0.4), verts=4) for i in range(9)]
    for o in [lip, gape] + fringe: parent(o, jaw)
    parent(jaw, root)
    spines = []
    for s in (1, -1):
        sp = cone((0.05, 0.52 * s, 0.05), 0.06, 0.0, 0.45, M("#e8e0cc", 0.3), rot=(-1.2 * s, 0, 0), verts=6)
        parent(sp, root); spines.append(sp)
    return {"root": root, "jaw": jaw, "gape": gape, "spines": spines, "eyes": eyes}

def place(g, x, y, bury=0.8, heading=0.0, rise=0.0):
    g["root"].location = (x, y, sand_h(x, y) + 0.3 - 0.42 * bury + rise)
    g["root"].rotation_euler = (0, 0, heading)

def bolts(n=8):
    return [cyl((0, 0, 0), 0.025, 1.0, M("#fff35a", 0.2, emit=8.0), verts=6) for _ in range(n)]
def bolts_at(bs, f, c, on, r=0.9):
    for i, b in enumerate(bs):
        if not on or (f + i) % 3 == 0:
            b.scale = (0, 0, 0); continue
        a = i / len(bs) * 6.28 + f * 0.7
        d = Vector((math.cos(a), math.sin(a), random.uniform(0.2, 0.9))).normalized()
        L = r * random.uniform(0.5, 1.0)
        b.location = Vector(c) + d * L / 2; point_dir(b, d); b.scale = (1, 1, L)

updates = []
if SEG < 5:
    fishes = reef_set(5)
    g = stargazer()
    sand_patch = sph((0, 0, 0), (1.9, 1.4, 0.12), M("#e9d4a2", 0.85), 32, 16); bumpy(sand_patch, 0.12, 2.5)
    def cover(x, y, heading):
        sand_patch.location = (x - 0.6 * math.cos(heading), y - 0.6 * math.sin(heading), sand_h(x, y) + 0.03)
        sand_patch.rotation_euler = (0, 0, heading)
    for p in [(-2.4, 1.6), (2.6, 2.4), (-1.0, 3.6)]:
        rock((p[0], p[1], sand_h(*p) + 0.1), (random.uniform(0.5, 0.9), random.uniform(0.4, 0.6), 0.35), "#7b6a58")
    if SEG == 0:
        t_st = word_t("stepped") or 1.2
        place(g, 0, 0.3, heading=-0.6); cover(0, 0.3, -0.6)
        lg, foot = leg()
        cam = camera((3.0, -3.4, 1.5), (0, 0.3, 0.4), 30)
        def upd(f):
            k = ease((f - F(t_st) + 14) / 14)
            lg.location = (-0.3, 0.6, 2.8 - 2.55 * k)
            g["jaw"].rotation_euler = (0, -0.5 * ease((f - F(t_st)) / 4), 0)
            fish_upd(fishes, f)
            cam.location = (3.0 - f * 0.006, -3.4 + f * 0.005, 1.5); look(cam, (0, 0.3, 0.4))
        updates.append(upd)
    elif SEG == 1:
        t_b = word_t("bury") or 0.6; t_e = word_t("eyes") or 2.6; t_m = word_t("mouth") or 3.6
        bpy.ops.mesh.primitive_torus_add(major_radius=0.45, minor_radius=0.03); ring = lib._fin(bpy.context.object, M("#ffe11a", 0.3, emit=3.0)); ring.scale = (0, 0, 0)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.03); ring2 = lib._fin(bpy.context.object, M("#ff4f8b", 0.3, emit=3.0)); ring2.scale = (0, 0, 0)
        cam = camera((2.2, -2.6, 2.6), (0.3, 0.3, 0.1), 32)
        def upd(f):
            kb = ease((f - F(t_b)) / 30)
            place(g, 0.3, 0.3, bury=0.2 + 0.6 * kb, heading=-0.6, rise=0.05 * math.sin(f * 1.4) * (1 - kb)); cover(0.3, 0.3, -0.6)
            sand_patch.scale = (1.9 * kb, 1.4 * kb, 0.12)
            k = ease((f - F(t_e)) / 8)
            ring.location = g["root"].matrix_world @ Vector((0.37, 0, 0.45)); ring.scale = (k, k, k)
            k2 = ease((f - F(t_m)) / 8)
            ring2.location = g["root"].matrix_world @ Vector((0.95, 0, 0.2)); ring2.scale = (k2 * 0.4, k2, k2)
            ring2.rotation_euler = (0, 0, -0.6)
            g["jaw"].rotation_euler = (0, -0.35 * k2 * (0.5 + 0.5 * math.sin(f * 0.3)), 0)
            fish_upd(fishes, f)
            cam.location = (2.2 - f * 0.005, -2.6 + f * 0.004, 2.6 - f * 0.004); look(cam, (0.3, 0.3, 0.1))
        updates.append(upd)
    elif SEG == 2:
        t_st = word_t("step") or 0.2; t_v = word_t("venomous") or 1.6
        place(g, 0, 0.3, heading=-0.6); cover(0, 0.3, -0.6)
        lg, foot = leg()
        fl = flash((0, 0, 0), "#ff3b30", 0.5)
        cam = camera((-1.8, -3.0, 1.4), (0.0, 0.2, 0.4), 32)
        def upd(f):
            k = ease((f - F(t_st)) / 12)
            lg.location = (-0.2, 0.75, 2.6 - 2.3 * k)
            kv = ease((f - F(t_v)) / 6)
            for sp in g["spines"]:
                sp.data.materials[0] = M("#ff3b30", 0.3, emit=3.0) if kv > 0.5 else M("#e8e0cc", 0.3)
                sp.scale = (1, 1, 1 + 0.6 * kv)
            fl.location = g["root"].matrix_world @ Vector((0.05, 0.6, 0.3)); flash_at(fl, f, F(t_v), 0.5)
            fish_upd(fishes, f)
            cam.location = (-1.8 + f * 0.004, -3.0 + f * 0.006, 1.4); look(cam, (0.0, 0.3, 0.4))
        updates.append(upd)
    elif SEG == 3:
        t_sh = word_t("shock") or 1.8; t_z = word_t("zaps") or 5.0; t_o = word_t("organs") or 2.6
        place(g, 0, 0.3, heading=-0.6); cover(0, 0.3, -0.6)
        bs = bolts(10)
        organ = [sph((0, 0, 0), (0.0,) * 3, M("#fff35a", 0.2, emit=5.0, alpha=0.8), 12, 8) for _ in range(2)]
        hand_r, hand, fingers = arm(length=1.4)
        cam = camera((1.8, -2.2, 1.9), (0.2, 0.3, 0.4), 34)
        def upd(f):
            on = (F(t_sh) <= f < F(t_sh) + 22) or (F(t_z) <= f < F(t_z) + 22)
            c = g["root"].matrix_world @ Vector((0.35, 0, 0.45))
            bolts_at(bs, f, c, on)
            ko = ease((f - F(t_o)) / 6) * (0.75 + 0.25 * math.sin(f * 0.8))
            for i, s in enumerate((1, -1)):
                organ[i].location = g["root"].matrix_world @ Vector((0.2, 0.18 * s, 0.33)); organ[i].scale = (0.12 * ko,) * 3
            kh = ease((f - F(t_sh) + 14) / 12)
            jolt = 0.6 if on else 0.0
            hand_r.location = (-2.6 + 2.2 * kh - jolt * 0.5, 0.0, 1.0 + jolt + 0.05 * math.sin(f * 2.1) * (1 if on else 0))
            hand_r.rotation_euler = (0, 0.35, -0.3)
            fish_upd(fishes, f)
            cam.location = (1.8 - f * 0.003, -2.2 + f * 0.002, 1.9); look(cam, (0.2, 0.3, 0.5))
        updates.append(upd)
    else:
        t_w = word_t("wait") or 1.0; t_g = word_t("gulp") or 4.0
        place(g, 0, 0.3, heading=-0.6); cover(0, 0.3, -0.6)
        prey = fish("#ffd21f", 0.3, stripes=True)
        cam = camera((2.6, -2.6, 1.6), (0.3, 0.2, 0.6), 30)
        def upd(f):
            kg = ease((f - F(t_g)) / 5)
            p_t = (f - F(t_w)) / (F(t_g) - F(t_w) + 4)
            px = -2.5 + 3.4 * min(1.0, max(0.0, p_t)); pz = 0.9 - 0.3 * min(1.0, max(0.0, p_t))
            prey.location = (px, 0.2 + 0.1 * math.sin(f * 0.2), sand_h(px, 0.2) + pz); prey.rotation_euler = (0, 0, 0.1 * math.sin(f * 0.9))
            gone = f > F(t_g) + 3
            prey.scale = (0, 0, 0) if gone else (0.3,) * 3
            lunge = math.sin(min(1.0, (f - F(t_g)) / 8) * math.pi) if f >= F(t_g) else 0
            place(g, 0, 0.3, bury=0.8 - 0.5 * lunge, heading=-0.6)
            g["jaw"].rotation_euler = (0, -1.0 * lunge, 0)
            fish_upd(fishes, f)
            cam.location = (2.6 - f * 0.004, -2.6 + f * 0.004, 1.6); look(cam, (0.3, 0.2, 0.6))
        updates.append(upd)
else:
    g = stargazer()
    def extra(f):
        a = f * 0.02
        place(g, 2.0 * math.cos(a), 1.5 + 1.2 * math.sin(a), bury=0, heading=a + math.pi / 2, rise=1.0)
        g["jaw"].rotation_euler = (0, -0.2 - 0.2 * math.sin(f * 0.2), 0)
    updates.append(cta_reef(extra))

render(updates)
