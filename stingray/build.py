# "What would happen if you stepped on a stingray?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
import lib

def stingray(col="#b89a6e"):
    """Flat diamond disc (nose +X), tail with a barb on a pivot so it can whip up."""
    m = M(col, 0.7)
    disc = sph((0, 0, 0), (1.1, 1.35, 0.16), m, 48, 24)
    for v in disc.data.vertices:  # pointy wing tips
        v.co.x *= 1 - 0.35 * abs(v.co.y)
    belly = sph((0, 0, -0.05), (0.95, 1.1, 0.1), M("#f2ece2", 0.6), 32, 16)
    parts = [disc, belly]
    for s in (1, -1):
        parts.append(sph((0.45, 0.22 * s, 0.14), (0.09, 0.09, 0.09), M("#e9e2c8", 0.2), 12, 8))
        parts.append(sph((0.5, 0.23 * s, 0.19), (0.045,) * 3, M(BLACK, 0.1), 10, 6))
    for i in range(10):
        parts.append(sph((random.uniform(-0.6, 0.5), random.uniform(-0.8, 0.8), 0.13), (0.08, 0.08, 0.02), M("#7c6448", 0.8), 8, 6))
    root = group(parts, (0, 0, 0))
    th = empty((-0.95, 0, 0))
    tail = cyl((-1.9, 0, 0), 0.07, 1.9, m, rot=(0, math.pi / 2, 0), verts=10)
    barb = cone((-1.45, 0, 0.07), 0.035, 0.0, 0.55, M("#f0e6d0", 0.3), rot=(0, -math.pi / 2, 0), verts=6)
    tip = sph((-1.72, 0, 0.07), (0.04,) * 3, M("#ff3b30", 0.3, emit=0.0), 8, 6)
    teeth = []
    for i in range(6):
        t = cone((-1.25 - i * 0.07, 0.04, 0.09), 0.02, 0.0, 0.09, M("#f0e6d0", 0.3), rot=(-1.2, 0, 0), verts=4)
        t2 = cone((-1.25 - i * 0.07, -0.04, 0.09), 0.02, 0.0, 0.09, M("#f0e6d0", 0.3), rot=(1.2, 0, 0), verts=4)
        teeth += [t, t2]
    for o in [tail, barb, tip] + teeth: parent(o, th)
    parent(th, root)
    return {"root": root, "tail": th, "tip": tip, "disc": disc}

def ray_place(r, x, y, bury=0.0, flap=0.0, heading=0.0, rise=0.0):
    r["root"].location = (x, y, sand_h(x, y) + 0.1 - 0.19 * bury + rise)
    r["root"].rotation_euler = (0.0, 0.0, heading)
    r["disc"].scale = (1.1, 1.35, 0.16 * (1 + flap))

def sand_cover(x, y):
    """A thin, bumpy sand blanket that hides the ray when buried."""
    o = sph((x, y, sand_h(x, y) + 0.12), (1.25, 1.5, 0.12), M("#e9d4a2", 0.85), 32, 16); bumpy(o, 0.08, 3.0)
    return o

updates = []
if SEG < 5:
    fishes = reef_set(5)
    r = stingray()
    for p in [(-2.4, 1.6), (2.6, 2.4), (-1.0, 3.6)]:
        rock((p[0], p[1], sand_h(*p) + 0.1), (random.uniform(0.5, 0.9), random.uniform(0.4, 0.6), 0.35), "#7b6a58")
    if SEG in (0, 1, 2):
        ray_place(r, 0, 0.3, bury=1.0, heading=-0.5)
    if SEG == 0:
        t_st = word_t("stepped") or 1.5
        lg, foot = leg()
        cam = camera((3.6, -3.8, 1.6), (0, 0.3, 0.5), 30)
        def upd(f):
            k = ease((f - F(t_st) + 14) / 14)
            lg.location = (0.2, 0.2, 2.8 - 2.6 * k)
            fish_upd(fishes, f)
            cam.location = (3.6 - f * 0.006, -3.8 + f * 0.004, 1.6); look(cam, (0, 0.3, 0.5))
        updates.append(upd)
    elif SEG == 1:
        t_e = word_t("eyes") or 4.0; t_b = word_t("bury") or 0.6
        bpy.ops.mesh.primitive_torus_add(major_radius=0.42, minor_radius=0.035); ring = lib._fin(bpy.context.object, M("#ffe11a", 0.3, emit=3.0)); ring.scale = (0, 0, 1)
        cam = camera((0.6, -4.6, 3.6), (0, 0.3, 0.1), 30)
        def upd(f):
            kb = ease((f - F(t_b)) / 30)
            kb = 0.4 + 0.6 * kb
            ray_place(r, 0, 0.3, bury=kb, heading=-0.5, flap=0.3 * math.sin(f * 0.4) * (1 - kb))
            # eyes peek out of the sand
            k = ease((f - F(t_e)) / 8)
            e = r["root"].matrix_world @ Vector((0.48, 0, 0.2))
            ring.location = e; ring.scale = (k, k, k)
            fish_upd(fishes, f)
            cam.location = (0.6 - f * 0.004, -4.6 + f * 0.012, 3.6 - f * 0.008); look(cam, (0, 0.3, 0.1))
        updates.append(upd)
    elif SEG == 2:
        t_st = word_t("step") or 0.2; t_w = word_t("whips") or 2.0
        lg, foot = leg()
        r["tip"].data.materials[0] = M("#ff3b30", 0.3, emit=4.0)
        cam = camera((-3.4, -3.4, 1.5), (-0.6, 0.2, 0.6), 30)
        def upd(f):
            k = ease((f - F(t_st)) / 12)
            lg.location = (0.25, 0.25, 2.6 - 2.3 * k)
            kw = ease((f - F(t_w)) / 4)
            ray_place(r, 0, 0.3, bury=1 - 0.6 * kw, heading=-0.5)
            r["tail"].rotation_euler = (0, 1.9 * kw + 0.2 * kw * math.sin(f * 0.8), 0.6 * kw)
            fish_upd(fishes, f)
            cam.location = (-3.4 + f * 0.004, -3.4 + f * 0.004, 1.5); look(cam, (-0.5, 0.2, 0.7))
        updates.append(upd)
    elif SEG == 3:
        t_v = word_t("venom") or 0.3; t_s = word_t("serrated") or 3.0
        r["root"].location = (0, 0, 1.0); r["root"].rotation_euler = (0, 0, 0)
        r["tail"].rotation_euler = (0, 0.5, 0)
        r["tip"].data.materials[0] = M("#ff3b30", 0.3, emit=4.0)
        venom = [sph((0, 0, 0), (0.0,) * 3, M("#a33cff", 0.3, emit=2.5), 10, 6) for _ in range(10)]
        cam = camera((-1.0, -2.6, 1.9), (-1.4, 0, 1.35), 45)
        def upd(f):
            r["root"].location = (0, 0, 1.0 + 0.05 * math.sin(f * 0.1))
            bw = r["tail"].matrix_world
            for i, v in enumerate(venom):
                ph = (f * 0.04 + i / 10) % 1
                s = 0.05 * math.sin(ph * math.pi) * ease((f - F(t_v)) / 6)
                v.scale = (s,) * 3; v.location = bw @ Vector((-1.2 - 0.5 * ph, 0.05 * math.sin(i), 0.1 + 0.15 * ph))
            z = ease((f - F(t_s) + 10) / 25)
            cam.location = (-1.0 - 0.3 * z, -2.6 + 1.0 * z, 1.9 - 0.2 * z); look(cam, (-1.45, 0, 1.35))
            fish_upd(fishes, f)
        updates.append(upd)
    else:
        t_sh = word_t("shuffle") or 3.0; t_g = word_t("glide") or 5.0
        hu, hp = human("#ff7a1a", mask=True, size=1.1)
        ps = puffs()
        cam = camera((-0.4, -8.0, 2.4), (-0.4, 0.8, 0.8), 30)
        def upd(f):
            k = ease((f - F(t_sh) + 10) / 60)
            x = -2.4 + 1.8 * k
            hu.location = (x, -0.6, sand_h(x, -0.6)); hu.rotation_euler = (0, 0, -math.pi / 2 + 0.1 * math.sin(f * 0.5))
            puffs_at(ps, f, x, -0.6, 0 < k < 1)
            g = ease((f - F(t_g) + 18) / 40)
            gx, gy = 0.4 + 2.5 * g, 0.6 + 3.0 * g
            ray_place(r, gx, gy, bury=0, flap=0.6 * math.sin(f * 0.35) * min(1, g * 4), heading=0.5, rise=1.2 * g)
            r["tail"].rotation_euler = (0, 0.1 * math.sin(f * 0.3), 0.15 * math.sin(f * 0.2))
            fish_upd(fishes, f)
            cam.location = (-0.4 + f * 0.006, -8.0 + f * 0.006, 2.4); look(cam, (-0.4 + f * 0.008, 0.8, 0.8))
        updates.append(upd)
else:
    r = stingray()
    def extra(f):
        a = f * 0.02
        ray_place(r, 2.0 * math.cos(a), 1.5 + 1.5 * math.sin(a), flap=0.5 * math.sin(f * 0.35), heading=a + math.pi / 2, rise=1.0)
    updates.append(cta_reef(extra))

render(updates)
