# "What would happen if you stepped on an electric ray?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
import lib

def eray(col="#a7865e"):
    """Round flat disc (nose +X), short thick tail with paddle fin, two kidney-shaped electric organs."""
    m = M(col, 0.7)
    disc = sph((0, 0, 0), (1.05, 1.05, 0.17), m, 48, 24)
    belly = sph((0, 0, -0.05), (0.95, 0.95, 0.1), M("#f2ece2", 0.6), 32, 16)
    tail = cyl((-1.35, 0, 0), 0.16, 0.9, m, rot=(0, math.pi / 2, 0), verts=14)
    fin = sph((-1.9, 0, 0.02), (0.28, 0.06, 0.25), m, 16, 8)
    parts = [disc, belly, tail, fin]
    for s in (1, -1):
        parts.append(sph((0.4, 0.2 * s, 0.15), (0.08,) * 3, M("#e9e2c8", 0.2), 12, 8))
        parts.append(sph((0.44, 0.2 * s, 0.2), (0.04,) * 3, M(BLACK, 0.1), 10, 6))
    for i in range(14):
        parts.append(sph((random.uniform(-0.7, 0.6), random.uniform(-0.8, 0.8), 0.15), (0.07, 0.07, 0.02), M("#5e4a34", 0.8), 8, 6))
    root = group(parts, (0, 0, 0))
    organs = []
    for s in (1, -1):
        o = sph((0.15, 0.5 * s, 0.12), (0.32, 0.18, 0.06), M("#fff35a", 0.2, emit=5.0, alpha=0.85), 16, 8)
        o.rotation_euler = (0, 0, 0.5 * s); parent(o, root); organs.append(o)
    return {"root": root, "disc": disc, "organs": organs}

def place(r, x, y, bury=0.0, heading=0.0, rise=0.0, flap=0.0):
    r["root"].location = (x, y, sand_h(x, y) + 0.1 - 0.2 * bury + rise)
    r["root"].rotation_euler = (0, 0, heading)
    r["disc"].scale = (1.05, 1.05, 0.17 * (1 + flap))
def organs_on(r, k):
    for o in r["organs"]: o.scale = (0.32 * k, 0.18 * k, 0.06 * k)

def sand_cover(x, y):
    o = sph((x, y, sand_h(x, y) + 0.12), (1.2, 1.2, 0.12), M("#e9d4a2", 0.85), 32, 16); bumpy(o, 0.08, 3.0); return o

def bolts(n=8):
    return [cyl((0, 0, 0), 0.025, 1.0, M("#fff35a", 0.2, emit=8.0), verts=6) for _ in range(n)]
def bolts_at(bs, f, c, on, r=1.2):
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
    r = eray(); organs_on(r, 0)
    for p in [(-2.4, 1.6), (2.6, 2.4), (-1.0, 3.6)]:
        rock((p[0], p[1], sand_h(*p) + 0.1), (random.uniform(0.5, 0.9), random.uniform(0.4, 0.6), 0.35), "#7b6a58")
    if SEG == 0:
        t_st = word_t("stepped") or 1.4
        place(r, 0, 0.3, bury=1.0, heading=-0.5); cv = sand_cover(0, 0.3)
        lg, foot = leg()
        cam = camera((3.4, -3.6, 1.6), (0, 0.3, 0.5), 30)
        def upd(f):
            k = ease((f - F(t_st) + 14) / 14)
            lg.location = (0.2, 0.2, 2.8 - 2.6 * k)
            fish_upd(fishes, f)
            cam.location = (3.4 - f * 0.006, -3.6 + f * 0.004, 1.6); look(cam, (0, 0.3, 0.5))
        updates.append(upd)
    elif SEG == 1:
        t_b = word_t("bury") or 0.8; t_h = word_t("hidden") or 2.5
        cv = sand_cover(0.3, 0.3)
        ps = puffs(6)
        bpy.ops.mesh.primitive_torus_add(major_radius=1.3, minor_radius=0.04); ring = lib._fin(bpy.context.object, M("#ffe11a", 0.3, emit=3.0)); ring.scale = (0, 0, 0)
        cam = camera((2.6, -3.0, 3.0), (0.3, 0.3, 0.1), 32)
        def upd(f):
            kb = ease((f - F(t_b)) / 30)
            place(r, 0.3, 0.3, bury=kb, heading=-0.5, rise=0.5 * (1 - kb), flap=0.15 * math.sin(f * 0.5) * (1 - kb))
            cv.scale = (1.2 * kb, 1.2 * kb, 0.12 * kb)
            puffs_at(ps, f, 0.3, 0.3, on=0.1 < kb < 0.95)
            k = ease((f - F(t_h)) / 8)
            ring.location = (0.3, 0.3, sand_h(0.3, 0.3) + 0.3); ring.scale = (k, k, k)
            fish_upd(fishes, f)
            cam.location = (2.6 - f * 0.005, -3.0 + f * 0.004, 3.0 - f * 0.004); look(cam, (0.3, 0.3, 0.1))
        updates.append(upd)
    elif SEG == 2:
        t_st = word_t("step") or 0.2; t_j = word_t("jolt") or 1.4; t_k = word_t("knock") or 3.5
        place(r, 0, 0.3, bury=1.0, heading=-0.5); cv = sand_cover(0, 0.3)
        lg, foot = leg()
        bs = bolts(12)
        fl = flash((0, 0, 0), "#fff35a", 0.8)
        cam = camera((-2.4, -3.4, 1.5), (0.0, 0.3, 0.7), 30)
        def upd(f):
            k = ease((f - F(t_st)) / 12)
            on = (F(t_j) <= f < F(t_j) + 30)
            fly = ease((f - F(t_k)) / 8)
            lg.location = (0.2, 0.2, 2.8 - 2.6 * k + (0.25 * math.sin(f * 3) if on else 0) + 1.6 * fly)
            lg.rotation_euler = (0, -0.8 * fly, 0)
            bolts_at(bs, f, (0, 0.3, sand_h(0, 0.3) + 0.3), on or (F(t_k) <= f < F(t_k) + 10), 1.5)
            fl.location = (0, 0.3, sand_h(0, 0.3) + 0.3); flash_at(fl, f, F(t_j), 0.8)
            fish_upd(fishes, f)
            cam.location = (-2.4 + f * 0.004, -3.4 + f * 0.005, 1.5); look(cam, (0.0, 0.3, 0.7))
        updates.append(upd)
    elif SEG == 3:
        t_o = word_t("organs") or 1.6; t_bt = word_t("built-in") or 2.6; t_s = word_t("stun") or 4.5; t_w = word_t("swallow") or 5.6
        prey = fish("#ffd21f", 0.3, stripes=True)
        bs = bolts(10)
        cam = camera((1.6, -2.2, 3.4), (0.0, 0.3, 0.2), 32)
        def upd(f):
            place(r, 0, 0.3, bury=0.0, heading=-0.5, rise=0.25 + 0.05 * math.sin(f * 0.2), flap=0.1 * math.sin(f * 0.3))
            ko = ease((f - F(t_o)) / 6) * (0.8 + 0.2 * math.sin(f * 0.9 + (2 if f > F(t_bt) else 0)))
            organs_on(r, ko)
            px = -2.5 + 2.3 * min(1.0, max(0.0, f / max(1, F(t_s))))
            stunned = f >= F(t_s)
            on = F(t_s) <= f < F(t_s) + 16
            c = r["root"].matrix_world @ Vector((0.3, 0, 0.2))
            bolts_at(bs, f, c, on, 1.0)
            kw = ease((f - F(t_w)) / 10)
            prey.location = (px + 0.4 * kw, 0.7 - 0.3 * kw, sand_h(px, 0.7) + 0.9 - 0.5 * kw)
            prey.rotation_euler = (math.pi * 0.9 if stunned else 0.1 * math.sin(f), 0, 0)
            prey.scale = (0.3 * (1 - kw),) * 3
            fish_upd(fishes, f)
            cam.location = (1.6 - f * 0.003, -2.2 + f * 0.002, 3.4); look(cam, (0.0, 0.3, 0.3))
        updates.append(upd)
    else:
        t_sh = word_t("shuffle") or 0.6; t_sw = word_t("swims") or 3.0
        cv = sand_cover(1.0, 0.6)
        lg, foot = leg()
        ps = puffs(8)
        cam = camera((3.0, -3.8, 1.8), (0.6, 0.6, 0.4), 30)
        def upd(f):
            ks = ease((f - F(t_sh)) / 40)
            lx = -1.4 + 1.8 * ks
            lg.location = (lx, 0.4, 0.15 + 0.04 * abs(math.sin(f * 0.4)))
            puffs_at(ps, f, lx, 0.25, on=f >= F(t_sh))
            kw = ease((f - F(t_sw) + 6) / 30)
            place(r, 1.0 + 3.0 * kw, 0.6 + 1.5 * kw, bury=1.0 - kw, heading=0.5, rise=0.6 * kw, flap=0.25 * math.sin(f * 0.6) * kw)
            cv.scale = (1.2 * (1 - kw), 1.2 * (1 - kw), 0.12 * (1 - kw))
            fish_upd(fishes, f)
            cam.location = (3.0 - f * 0.004, -3.8 + f * 0.004, 1.8); look(cam, (0.6 + kw, 0.6 + kw, 0.4))
        updates.append(upd)
else:
    r = eray(); organs_on(r, 0)
    def extra(f):
        a = f * 0.02
        place(r, 2.0 * math.cos(a), 1.5 + 1.2 * math.sin(a), heading=a + math.pi / 2, rise=1.0, flap=0.25 * math.sin(f * 0.4))
        organs_on(r, 0.6 + 0.4 * math.sin(f * 0.3))
    updates.append(cta_reef(extra))

render(updates)
