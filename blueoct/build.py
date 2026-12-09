# "What would happen if you picked up a blue-ringed octopus?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
import lib

def torus(loc, R, r, mat):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, location=loc, major_segments=24, minor_segments=8)
    return lib._fin(bpy.context.object, mat)

def octopus(size=1.0):
    """Small yellow-brown octopus with blue rings (emission animated via ring material)."""
    body = M("#d8b04a", 0.5, coat=0.3)
    ring_m = M("#2a6cff", 0.2, emit=0.4)
    em = ring_m.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"]
    mantle = sph((0, 0, 0.55), (0.42, 0.42, 0.5), body, 32, 16)
    head = sph((0, 0, 0.15), (0.32, 0.32, 0.22), body, 24, 12)
    parts = [mantle, head]
    for s in (1, -1):
        parts.append(sph((0.24 * s, -0.22, 0.25), (0.08,) * 3, M("#f4e6b0", 0.2), 12, 8))
        parts.append(sph((0.26 * s, -0.28, 0.25), (0.04,) * 3, M(BLACK, 0.1), 8, 6))
    rnd = random.Random(3)
    for i in range(9):  # rings on mantle
        a = rnd.uniform(0, 6.28); z = rnd.uniform(0.35, 0.9)
        rr = math.sqrt(max(0.01, 1 - ((z - 0.55) / 0.5) ** 2))
        p = Vector((0.42 * rr * math.cos(a), 0.42 * rr * math.sin(a), z))
        t = torus(tuple(p), 0.07, 0.018, ring_m); point_dir(t, p - Vector((0, 0, 0.55))); parts.append(t)
    root = group(parts, (0, 0, 0))
    arms = []
    for k in range(8):
        a = k / 8 * 6.28
        segs = []
        for j in range(9):
            r = 0.13 * (1 - j / 11)
            o = sph((0, 0, 0), (r,) * 3, body if j % 3 else ring_m, 12, 8); parent(o, root); segs.append(o)
        arms.append((a, segs))
    root.scale = (size,) * 3
    return {"root": root, "arms": arms, "em": em}

def oct_pose(o, f, curl=0.5, wave=1.0):
    for k, (a, segs) in enumerate(o["arms"]):
        x = y = 0.0; z = 0.1; ang = 0.0
        for j, s in enumerate(segs):
            ang += curl * 0.12 + wave * 0.15 * math.sin(f * 0.15 + j * 0.6 + k)
            r = 0.2 + j * 0.1
            x = r * math.cos(a); y = r * math.sin(a)
            z = 0.1 + 0.25 * math.sin(ang) - 0.03 * j
            s.location = (x, y, max(0.02, z))

def rings(o, f, f_on, base=0.4, hi=9.0):
    k = ease((f - f_on) / 4)
    o["em"].default_value = base + (hi - base) * k * (0.6 + 0.4 * math.sin(f * 0.9))

updates = []
if SEG < 3:
    fishes = reef_set(5)
    rk = rock((0, 0.3, sand_h(0, 0.3) + 0.15), (0.9, 0.8, 0.4), "#7b6a58")
    o = octopus(0.6); o["root"].location = (0, 0.3, sand_h(0, 0.3) + 0.58)
    if SEG == 0:
        t_p = word_t("picked") or 1.5
        ar, hand, fingers = arm(sleeve="#ff7a1a"); ar.rotation_euler = (0, 0.5, math.pi * 0.85)
        cam = camera((2.6, -2.8, 1.4), (0, 0.3, 0.6), 30)
        def upd(f):
            k = ease((f - F(t_p) + 16) / 20)
            ar.location = (3.6 - 1.6 * k, 1.2 - 0.6 * k, 2.4 - 1.0 * k)
            oct_pose(o, f, wave=1.0); rings(o, f, 9999)
            fish_upd(fishes, f)
            cam.location = (2.6 - f * 0.006, -2.8 + f * 0.004, 1.4); look(cam, (0, 0.3, 0.7))
        updates.append(upd)
    elif SEG == 1:
        t_g = word_t("golf") or 1.0; t_fl = word_t("flash") or 3.5
        ball = sph((0.85, 0.0, sand_h(0.85, 0.0) + 0.6), (0.0,) * 3, M("#f7f7f7", 0.3), 32, 16); bumpy(ball, 0.02, 30)
        cam = camera((0.9, -2.2, 1.0), (0.3, 0.3, 0.65), 34)
        def upd(f):
            kg = ease((f - F(t_g)) / 6) * (1 - ease((f - F(t_fl) + 4) / 6))
            ball.scale = (0.24 * kg,) * 3
            oct_pose(o, f, wave=1.0 + 1.5 * ease((f - F(t_fl)) / 4)); rings(o, f, F(t_fl))
            fish_upd(fishes, f)
            cam.location = (0.9 - f * 0.003, -2.2 + f * 0.003, 1.0); look(cam, (0.25, 0.3, 0.7))
        updates.append(upd)
    else:
        t_b = word_t("bite") or 0.4; t_v = word_t("venom") or 2.5
        ar, hand, fingers = arm(sleeve="#ff7a1a"); ar.rotation_euler = (0, 0.5, math.pi * 0.85)
        ar.location = (2.0, 0.6, 1.4)
        fl = flash((0.4, 0.2, 0.9), "#ffffff", 0.3)
        venom = [sph((0, 0, 0), (0.0,) * 3, M("#a33cff", 0.3, emit=3.0), 10, 6) for _ in range(14)]
        cam = camera((1.8, -2.4, 1.3), (0.8, 0.4, 0.9), 32)
        hw = None
        def upd(f):
            oct_pose(o, f, wave=1.6); rings(o, f, 0)
            flash_at(fl, f, F(t_b), 0.4)
            kv = ease((f - F(t_v) + 6) / 30)
            for i, v in enumerate(venom):
                ph = ((f * 0.02 + i / 14) % 1) * kv
                p = Vector((0.45, 0.2, 0.95)).lerp(Vector((2.0, 0.6, 1.4)), ph)
                s = 0.06 * kv * math.sin(min(1, ph * 1.2) * math.pi) if kv > 0 else 0
                v.scale = (s,) * 3; v.location = p + Vector((0, 0.05 * math.sin(i * 3), 0.05 * math.cos(i * 2)))
            fish_upd(fishes, f)
            cam.location = (1.8 - f * 0.003, -2.4 + f * 0.003, 1.3); look(cam, (0.8, 0.4, 0.9))
        updates.append(upd)
elif SEG in (3, 4):
    fishes = reef_set(4)
    hu, hp = human("#ff7a1a", mask=True, size=1.0)
    if SEG == 3:
        t_m = word_t("muscles") or 1.5; t_aw = word_t("awake") or 5.0
        cam = camera((0.3, -4.0, 1.6), (0, 0, 1.4), 32)
        def upd(f):
            k = ease((f - F(t_m)) / 50)
            hu.location = Vector((0, 0, 0.6 + 0.3 * math.sin(f * 0.05) * (1 - k))).lerp(Vector((-0.6, 0, 0.9)), k)
            hu.rotation_euler = (0, 1.3 * k, 0.15 * math.sin(f * 0.1) * (1 - k))
            for e in hp["eyes"]:  # eyes keep darting = still awake
                e.location.x = (0.1 if e.location.x > 0 else -0.1) + 0.04 * math.sin(f * 0.25) * ease((f - F(t_aw) + 10) / 10)
            fish_upd(fishes, f)
            z = ease((f - F(t_aw) + 20) / 25)
            cam.location = (0.3 + 0.7 * z, -4.0 + 2.0 * z, 1.6 - 0.1 * z); look(cam, (1.0 * z, 0, 1.2 + 0.15 * z))
        updates.append(upd)
    else:
        t_n = word_t("antivenom") or 0.8; t_kb = word_t("breathing") or 3.0; t_sv = word_t("survive") or 6.0
        b2, _ = human("#2fa8ff", mask=True, size=1.0, hair="#7a4a20")
        bub = [sph((0, 0, 0), (0.0,) * 3, M("#e8fbff", 0.05, emit=0.6, alpha=0.6), 10, 6) for _ in range(8)]
        cross = cube((0, 0, 3.0), (0.0, 0.0, 0.0), M("#ff3b30", 0.3, emit=2.0))
        cam = camera((0.8, -5.0, 1.8), (0.8, 0, 1.0), 32)
        def upd(f):
            kc = ease((f - F(t_n)) / 5) * (1 - ease((f - F(t_kb) + 3) / 5))
            cross.scale = (0.5 * kc, 0.08 * kc, 0.08 * kc); cross.rotation_euler = (0, 0, 0.785)
            kb = ease((f - F(t_kb) + 10) / 15)
            hu.location = (-0.6, 0, 0.9); hu.rotation_euler = (0, 1.3 - 0.9 * ease((f - F(t_sv) + 4) / 12), 0)
            b2.location = (2.4 - 0.4 * kb, 0.25, 0.1); b2.rotation_euler = (0, -0.35 * kb, 0)
            for i, b in enumerate(bub):
                ph = (f * 0.05 + i / 8) % 1
                s = 0.07 * kb * (1 - ease((f - F(t_sv)) / 6))
                b.scale = (s,) * 3; b.location = Vector((1.5, -0.25, 1.65)).lerp(Vector((1.1, -0.25, 1.35)), ph) + Vector((0, 0, 0.05 * math.sin(i)))
            fish_upd(fishes, f)
            cam.location = (0.8 + 0.3 * math.sin(f * 0.01), -5.0 + f * 0.006, 1.8); look(cam, (0.8, 0, 1.0))
        updates.append(upd)
else:
    o = octopus(0.35); o["root"].location = (1.6, -0.9, sand_h(1.6, -0.9) + 0.25)
    def extra(f):
        oct_pose(o, f); rings(o, f, 0, hi=4.0)
    updates.append(cta_reef(extra))

render(updates)
