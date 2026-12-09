# "What would happen if you picked up a cone snail?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

def cone_snail(size=1.0, c1="#c98a3e", c2="#f4ead2"):
    """Cone shell lying along X (narrow end +X), banded pattern, siphon + proboscis + harpoon."""
    parts = []
    n = 9
    for i in range(n):  # banded shell from stacked frustums
        x0 = -0.7 + i * 1.4 / n; x1 = x0 + 1.4 / n
        r0 = 0.48 * (1 - (x0 + 0.7) / 1.5); r1 = 0.48 * (1 - (x1 + 0.7) / 1.5)
        parts.append(cone(((x0 + x1) / 2, 0, 0), r0, r1, 1.4 / n + 0.005, M(c1 if i % 2 else c2, 0.35, coat=0.6), rot=(0, math.pi / 2, 0), verts=24))
    spire = cone((-0.82, 0, 0), 0.47, 0.0, 0.25, M(c2, 0.35, coat=0.6), rot=(0, -math.pi / 2, 0), verts=24)
    parts.append(spire)
    for i in range(16):  # tent-like spots
        a = random.uniform(0, 6.28); x = random.uniform(-0.6, 0.5); r = 0.48 * (1 - (x + 0.7) / 1.5) + 0.005
        parts.append(sph((x, r * math.cos(a), r * math.sin(a)), (0.05, 0.03, 0.03), M("#5a3418", 0.5), 8, 6))
    root = group(parts, (0, 0, 0))
    siphon = cyl((0.85, 0, 0.12), 0.05, 0.3, M("#ff7aa8", 0.4), rot=(0, math.pi / 2 - 0.3, 0), verts=10)
    eyes = [sph((0.75, s * 0.12, 0.18), (0.035,) * 3, M(BLACK, 0.1), 8, 6) for s in (1, -1)]
    prob = empty((0.75, 0, -0.05))
    pr = cyl((0.25, 0, 0), 0.04, 0.5, M("#ff4f8b", 0.4, emit=0.4), rot=(0, math.pi / 2, 0), verts=10); parent(pr, prob)
    harp = cone((0.0, 0, 0), 0.025, 0.0, 0.3, M("#ffffff", 0.2, emit=1.5), rot=(0, math.pi / 2, 0), verts=6)
    for o in [siphon] + eyes: parent(o, root); o.scale = (0, 0, 0)
    parent(prob, root); prob.scale = (0, 1, 1)
    if SEG != 2: harp.scale = (0, 0, 0)
    root.scale = (size,) * 3
    return {"root": root, "siphon": siphon, "eyes": eyes, "prob": prob, "harp": harp}

def show(o, k, base):
    o.scale = tuple(b * k for b in base)

updates = []
if SEG < 5:
    fishes = reef_set(5)
    sn = cone_snail(0.9); sn["root"].location = (0, 0.3, sand_h(0, 0.3) + 0.38); sn["root"].rotation_euler.z = -0.4
    for p in [(-1.8, 0.8), (1.9, 1.6), (-1.0, 2.6)]:
        rock((p[0], p[1], sand_h(*p) + 0.1), (random.uniform(0.5, 0.9), random.uniform(0.4, 0.6), 0.35), "#7b6a58")
    sip_base = (1, 1, 1); eye_base = (0.035,) * 3
    def reveal(k):
        sn["siphon"].scale = (k, k, k)
        for e in sn["eyes"]: e.scale = (0.035 * k,) * 3
    if SEG == 0:
        t_p = word_t("picked") or 1.5
        ar, hand, fingers = arm(sleeve="#ff7a1a"); ar.rotation_euler = (0, 0.5, math.pi * 0.8)
        cam = camera((2.4, -3.0, 1.3), (0, 0.3, 0.5), 30)
        def upd(f):
            k = ease((f - F(t_p) + 16) / 20)
            ar.location = (3.4 - 1.6 * k, 1.6 - 0.8 * k, 2.3 - 1.0 * k)
            fish_upd(fishes, f)
            cam.location = (2.4 - f * 0.006, -3.0 + f * 0.004, 1.3); look(cam, (0, 0.3, 0.55))
        updates.append(upd)
    elif SEG == 1:
        t_h = word_t("hunter") or 2.5
        cam = camera((1.8, -1.9, 1.0), (0, 0.3, 0.4), 34)
        def upd(f):
            reveal(ease((f - F(t_h)) / 8))
            fish_upd(fishes, f)
            a = -0.9 + f * 0.005
            cam.location = (2.6 * math.cos(a), 0.3 + 2.6 * math.sin(a), 1.0); look(cam, (0, 0.3, 0.45))
        updates.append(upd)
    elif SEG == 2:
        t_f = word_t("fires") or 0.3; t_fr = word_t("freeze") or 4.0
        reveal(1)
        prey = fish("#ffd21f", 0.45)
        fl = flash((0, 0, 0), "#ffffff", 0.3)
        sn["root"].rotation_euler.z = 0.0
        tip0 = Vector((0, 0.3, 0))
        cam = camera((0.9, -2.6, 1.0), (0.9, 0.3, 0.6), 32)
        def upd(f):
            sn["root"].rotation_euler.z = 0.0
            hit = F(t_f) + 10
            kp = ease((f - F(t_f) + 6) / 8)
            sn["prob"].scale = (0.2 + 1.4 * kp, 1, 1)
            pw = sn["prob"].matrix_world @ Vector((0.5, 0, 0))
            fz = min(f, hit); px = 1.7 - 0.02 * fz
            prey.location = (px, 0.3 + 0.1 * math.sin(fz * 0.2), 0.7 + 0.05 * math.sin(fz * 0.3))
            prey.rotation_euler = (0.4 * ease((f - hit) / 10), 0, math.pi + (0.15 * math.sin(f * 0.8) if f < hit else 0))
            # harpoon travels from proboscis tip to the fish
            kh = ease((f - F(t_f) + 2) / 8)
            sn["harp"].location = pw.lerp(Vector(prey.location), kh) if kh < 1 else Vector(prey.location) + Vector((-0.3, 0, 0))
            hv = Vector(prey.location) - pw
            point_dir(sn["harp"], hv if hv.length > 0 else (1, 0, 0))
            flash_at(fl, f, hit, 0.5); fl.location = prey.location
            fish_upd(fishes, f)
            cam.location = (0.9 + f * 0.001, -2.6 + f * 0.003, 1.0); look(cam, (0.9, 0.3, 0.6))
        updates.append(upd)
    elif SEG == 3:
        t_g = word_t("geographic") or 0.5; t_c = word_t("cigarette") or 4.0
        reveal(1)
        sn["root"].scale = (1.3,) * 3
        bpy.ops.mesh.primitive_torus_add(major_radius=1.25, minor_radius=0.05, location=(0, 0.3, sand_h(0, 0.3) + 0.05))
        ring = bpy.context.object; ring.data.materials.append(M("#ff3b30", 0.3, emit=4.0)); ring.scale = (0, 0, 0)
        cam = camera((0, -3.6, 2.4), (0, 0.3, 0.3), 30)
        def upd(f):
            k = ease((f - F(t_g)) / 6); p = 1 + 0.06 * math.sin(f * 0.5)
            ring.scale = (k * p, k * p, 1)
            fish_upd(fishes, f)
            cam.location = (0.8 * math.sin(f * 0.01), -3.6 + f * 0.008, 2.4 - f * 0.004); look(cam, (0, 0.3, 0.3))
        updates.append(upd)
    else:
        t_pk = word_t("painkiller") or 4.0
        reveal(1)
        sn["root"].location = (-0.9, 0.3, sand_h(-0.9, 0.3) + 0.38)
        pl = pill(); pl.scale = (0, 0, 0); pl.location = (0.9, 0.3, 1.0)
        sparks = [sph((0, 0, 0), (0.0,) * 3, M("#ffe11a", 0.2, emit=5.0), 8, 6) for _ in range(10)]
        cam = camera((0, -3.4, 1.3), (0, 0.3, 0.7), 30)
        def upd(f):
            k = ease((f - F(t_pk) + 6) / 8)
            pl.scale = (k * 0.9,) * 3; pl.rotation_euler = (0.6, 0.3, f * 0.05)
            for i, s in enumerate(sparks):
                a = i / 10 * 6.28 + f * 0.04
                s.scale = (0.05 * k,) * 3; s.location = (0.9 + 0.9 * math.cos(a), 0.3, 1.0 + 0.9 * math.sin(a))
            fish_upd(fishes, f)
            cam.location = (0.3 * math.sin(f * 0.01), -3.4 + f * 0.004, 1.3); look(cam, (0, 0.3, 0.7))
        updates.append(upd)
else:
    sn = cone_snail(0.45); sn["root"].location = (1.6, -0.9, sand_h(1.6, -0.9) + 0.2)
    updates.append(cta_reef())

render(updates)
