# "What would happen if a box jellyfish touched you?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
import lib

JCOL = "#bfe9ff"
def jelly(alpha=0.35, n_t=4, beads=None, L=2.6):
    beads = beads or int(L * 9)
    """Box-shaped translucent bell with 4 corner tentacle bunches; tentacles are bead chains we pose per frame."""
    bm = M(JCOL, 0.05, emit=0.25, alpha=alpha)
    bell = cube((0, 0, 0), (0.55, 0.55, 0.45), bm, bevel=0.35)
    inner = sph((0, 0, -0.05), (0.3, 0.3, 0.3), M("#ffd6f0", 0.2, emit=0.4, alpha=0.5), 16, 8)
    root = group([bell, inner], (0, 0, 0))
    tents = []
    tm = M(JCOL, 0.1, emit=0.5, alpha=min(1, alpha + 0.2))
    for cx, cy in [(0.42, 0.42), (-0.42, 0.42), (0.42, -0.42), (-0.42, -0.42)]:
        for k in range(n_t):
            chain = []
            for b in range(beads):
                o = sph((0, 0, 0), (0.025,) * 3, tm, 8, 4); chain.append(o)
            tents.append({"c": (cx + 0.05 * (k - 1.5), cy), "beads": chain, "ph": random.uniform(0, 6)})
    return {"root": root, "bell": bell, "tents": tents, "L": L}

def jelly_pose(j, f, loc, pulse=1.0, sparkle=0.0):
    x, y, z = loc
    p = 1 + 0.08 * math.sin(f * 0.25) * pulse
    j["root"].location = (x, y, z + 0.06 * math.sin(f * 0.25))
    j["bell"].scale = (0.55 * p, 0.55 * p, 0.45 / p)
    for t in j["tents"]:
        n = len(t["beads"])
        for i, o in enumerate(t["beads"]):
            s = i / (n - 1)
            dx = 0.25 * s * math.sin(f * 0.12 + t["ph"] + s * 3)
            dy = 0.25 * s * math.cos(f * 0.1 + t["ph"] + s * 2.5)
            o.location = (x + t["c"][0] + dx, y + t["c"][1] + dy, z - 0.35 - s * j["L"])
            sp = 1.0
            if sparkle > 0 and (i + int(f * 0.5) + int(t["ph"] * 3)) % 4 == 0:
                sp = 1 + 1.0 * sparkle
            o.scale = (0.025 * sp,) * 3

def water_surface(z=4.2):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=60, y_subdivisions=60, size=60, location=(0, 0, z))
    o = bpy.context.object
    for v in o.data.vertices:
        v.co.z += 0.08 * noise.noise(Vector((v.co.x * 0.6, v.co.y * 0.6, 0)))
    return lib._fin(o, M("#9fe6ff", 0.05, emit=0.4, alpha=0.35))

def heart():
    m = M("#ff2a4a", 0.3, emit=2.0)
    a = sph((0.07, 0, 0.05), (0.09,) * 3, m, 16, 8); b = sph((-0.07, 0, 0.05), (0.09,) * 3, m, 16, 8)
    c = cone((0, 0, -0.06), 0.15, 0.0, 0.2, m, rot=(math.pi, 0, 0), verts=16)
    return group([a, b, c], (0, 0, 0))

updates = []
if SEG < 5:
    fishes = reef_set(4)
    surf = water_surface()
    if SEG == 0:
        t_t = word_t("touched") or 1.8
        hu, hp = human("#ffcf3d", size=1.0); hu.location = (0, 0, 2.3); hu.rotation_euler = (0, 0, 0.3)
        j = jelly(0.3)
        cam = camera((0.5, -6.0, 1.6), (0, 0.6, 1.8), 30)
        def upd(f):
            k = ease((f - F(t_t) + 30) / 30)
            jelly_pose(j, f, (-2.6 + 2.1 * k, 0.6, 3.0))
            sh = 0.06 * math.sin(f * 2.0) if f > F(t_t) else 0
            hu.location = (sh, 0, 2.3 + 0.08 * math.sin(f * 0.15))
            fish_upd(fishes, f)
            cam.location = (0.5 - f * 0.004, -6.0 + f * 0.01, 1.6); look(cam, (0, 0.6, 1.8))
        updates.append(upd)
    elif SEG == 1:
        t_s = word_t("see") or 1.5; t_c = word_t("coming") or 4.0
        j = jelly(0.12)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.9, minor_radius=0.03); ring = lib._fin(bpy.context.object, M("#ffe11a", 0.3, emit=3.0)); ring.scale = (0, 0, 0)
        ring.rotation_euler = (math.pi / 2, 0, 0)
        hu, hp = human("#ffcf3d", size=1.0)
        cam = camera((0.0, -5.2, 2.2), (0, 0.5, 2.0), 30)
        def upd(f):
            jelly_pose(j, f, (0.2, 0.5, 2.9))
            k = ease((f - F(t_s)) / 8) * (1 - ease((f - F(t_s) - 40) / 10))
            ring.location = (0.2, 0.3, 2.9); ring.scale = (k, k, k)
            kc = ease((f - F(t_c) + 20) / 30)
            hu.location = (2.6 - 1.2 * kc, 1.2, 2.2); hu.rotation_euler = (0, 0, 0.6)
            fish_upd(fishes, f)
            cam.location = (0.0 + f * 0.003, -5.2 + f * 0.008, 2.2); look(cam, (0.2, 0.5, 2.0))
        updates.append(upd)
    elif SEG == 2:
        t_th = word_t("three") or 1.2; t_h = word_t("harpoons") or 4.8
        j = jelly(0.3, L=3.6)
        tape = cyl((0, 0, 0), 0.02, 1.0, M("#ffe11a", 0.3, emit=2.5), verts=6)
        cam = camera((1.6, -3.6, 3.2), (0.2, 0.5, 1.8), 30)
        def upd(f):
            jelly_pose(j, f, (0.0, 0.5, 3.8), sparkle=ease((f - F(t_h)) / 6))
            k = ease((f - F(t_th)) / 18)
            tape.location = (0.9, 0.5, 3.45 - 1.8 * k); tape.scale = (1, 1, max(0.001, 3.6 * k))
            zz = 2.6 - 1.4 * ease((f - F(t_th) - 10) / 50)
            cam.location = (1.6 - f * 0.002, -3.6 + f * 0.004, zz + 0.6); look(cam, (0.2, 0.5, zz))
            fish_upd(fishes, f)
        updates.append(upd)
    elif SEG == 3:
        t_sk = word_t("skin") or 1.0; t_h = word_t("heart") or 2.0
        hu, hp = human("#ffcf3d", size=1.3); hu.location = (0, 0, 0.6); hu.rotation_euler = (0, 0, 0.2)
        ht = heart()
        welts = [sph((0, 0, 0), (0.0,) * 3, M("#ff3b30", 0.4, emit=1.5), 8, 6) for _ in range(8)]
        j = jelly(0.3)
        cam = camera((0.6, -4.4, 2.4), (0, 0, 2.0), 32)
        def upd(f):
            jelly_pose(j, f, (-1.7, 0.8, 3.6))
            kw = ease((f - F(t_sk)) / 10)
            for i, wl in enumerate(welts):
                s = 0.06 * kw; wl.scale = (s, s * 0.6, s)
                wl.location = hu.matrix_world @ Vector((0.42 + 0.02 * (i % 2), -0.04, 1.2 - i * 0.07))
            kh = ease((f - F(t_h)) / 6)
            beat = 1 + 0.25 * max(0, math.sin(f * 0.9)) ** 8
            ht.location = hu.matrix_world @ Vector((0.1, -0.3, 1.25)); ht.scale = (1.3 * kh * beat,) * 3
            fish_upd(fishes, f)
            cam.location = (0.6 - f * 0.002, -4.4 + f * 0.008, 2.4); look(cam, (0, 0, 2.0))
        updates.append(upd)
    else:
        t_v = word_t("vinegar") or 0.8; t_n = word_t("nets") or 5.5
        bot = group([cyl((0, 0, 0), 0.18, 0.7, M("#f3f0d0", 0.1, alpha=0.6), verts=20),
                     cyl((0, 0, 0.45), 0.07, 0.2, M("#f3f0d0", 0.1, alpha=0.6), verts=12),
                     cyl((0, 0, 0.0), 0.185, 0.3, M("#e83b3b", 0.4), verts=20)], (0, 0, 0))
        ar, hand, fingers = arm(length=1.4)
        drops = [sph((0, 0, 0), (0.0,) * 3, M("#f3f0d0", 0.05, emit=0.4, alpha=0.7), 8, 6) for _ in range(10)]
        net = []
        for i in range(9):
            net.append(cyl((-4 + i, 3.0, 2.0), 0.02, 4.0, M("#ffffff", 0.4, emit=0.4), verts=6))
        for i in range(5):
            net.append(cyl((0, 3.0, 0.2 + i * 0.9), 0.02, 8.0, M("#ffffff", 0.4, emit=0.4), rot=(0, math.pi / 2, 0), verts=6))
        j = jelly(0.3)
        hu, hp = human("#ffcf3d", size=1.0)
        cam = camera((0.6, -4.0, 2.6), (0, 0.5, 2.0), 32)
        def upd(f):
            kn = ease((f - F(t_n) + 6) / 14)
            kv = ease((f - F(t_v)) / 10) * (1 - kn)
            ar.location = (-1.0, 0.3, 1.6 - 5 * kn); ar.rotation_euler = (0, 0, 0)
            bot.location = (0.4, 0.3, 2.6 - 5 * kn); bot.rotation_euler = (0, 2.2 * kv, 0)
            for i, d in enumerate(drops):
                ph = (f * 0.06 + i / 10) % 1
                s = 0.04 * kv; d.scale = (s, s, s * 1.4)
                d.location = (0.15 + 0.05 * math.sin(i), 0.3, 2.3 - 0.8 * ph - 5 * kn)
            for o in net:
                o.scale = (kn, kn, kn) if kn > 0.01 else (0, 0, 0)
            hu.location = (-0.6, 1.4, 0.4); hu.scale = (max(kn, 0.0001),) * 3
            jelly_pose(j, f, (0.8, 4.6, 2.4))
            j["root"].scale = (kn,) * 3
            for t in j["tents"]:
                for o in t["beads"]: o.scale = Vector(o.scale) * kn
            fish_upd(fishes, f)
            cam.location = (0.6 - f * 0.002, -4.0 + f * 0.004 - 2.0 * kn, 2.6); look(cam, (0, 0.8, 1.8))
        updates.append(upd)
else:
    j = jelly(0.3)
    def extra(f):
        jelly_pose(j, f, (1.5 * math.sin(f * 0.01), 2.5, 3.2 + 0.4 * math.sin(f * 0.02)))
    updates.append(cta_reef(extra))

render(updates)
