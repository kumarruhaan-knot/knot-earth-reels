# "What would happen if you swam over a titan triggerfish nest?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
import lib

def trigger():
    """Titan triggerfish (nose +X): tall olive body, dark mask, buck teeth, angry brows."""
    m = M("#c8b25a", 0.4, coat=0.3)
    body = sph((0, 0, 0), (0.95, 0.36, 0.75), m, 36, 18)
    for v in body.data.vertices:  # pointy snout
        if v.co.x > 0.3: v.co.z *= 1 - 0.5 * (v.co.x - 0.3)
    mask = sph((0.35, 0, 0.1), (0.55, 0.37, 0.45), M("#3d4a2e", 0.5), 24, 12)
    tail = cone((-1.05, 0, 0), 0.5, 0.0, 0.6, M("#3d4a2e", 0.5), rot=(0, math.pi / 2, 0), scale=(1, 0.18, 1))
    dors = cone((-0.35, 0, 0.7), 0.35, 0.0, 0.5, M("#3d4a2e", 0.5), rot=(0, -0.7, 0), scale=(1, 0.15, 1))
    anal = cone((-0.35, 0, -0.68), 0.35, 0.0, 0.5, M("#3d4a2e", 0.5), rot=(0, math.pi + 0.7, 0), scale=(1, 0.15, 1))
    spine = cone((0.25, 0, 0.82), 0.06, 0.0, 0.4, M("#2a2a1a", 0.4), rot=(0, -0.3, 0), verts=6)
    parts = [body, mask, tail, dors, anal, spine]
    for i in range(16):
        parts.append(sph((random.uniform(-0.7, 0.2), 0.33 * random.choice([1, -1]), random.uniform(-0.5, 0.5)), (0.07, 0.03, 0.07), M("#8a7a2e", 0.5), 8, 6))
    for s in (1, -1):
        parts.append(sph((0.45, 0.28 * s, 0.32), (0.13,) * 3, M(WHITE, 0.2), 12, 8))
        parts.append(sph((0.53, 0.33 * s, 0.32), (0.06,) * 3, M(BLACK, 0.1), 10, 6))
        b = cyl((0.47, 0.3 * s, 0.47), 0.03, 0.28, M("#1a1a10", 0.5), rot=(0, math.pi / 2, 0.35 * s), verts=6)
        b.rotation_euler = (0, math.pi / 2 - 0.35, 0); parts.append(b)
    teeth = [cube((1.0, 0.045 * s, -0.12), (0.06, 0.04, 0.07), M("#fff6e0", 0.3), bevel=0.02) for s in (1, -1)]
    lips = sph((0.97, 0, -0.1), (0.07, 0.12, 0.1), M("#e0a050", 0.4), 12, 8)
    parts += teeth + [lips]
    return group(parts, (0, 0, 0))

def diver(shirt="#ff7a1a"):
    """Swimmer lying face-down: head toward -Y after rotation; heading via rotation z."""
    hu, hp = human(shirt, mask=True, size=1.0)
    tank = cyl((0, 0.35, 1.1), 0.16, 0.7, M("#e8e8e8", 0.3, coat=0.5), verts=16); parent(tank, hu)
    for s in (1, -1):
        fl = cube((0.16 * s, -0.1, -0.15), (0.13, 0.3, 0.02), M("#ffd21f", 0.4)); parent(fl, hu)
    return hu

def diver_at(d, f, x, y, z, heading=0.0):
    d.location = (x, y, z + 0.05 * math.sin(f * 0.2))
    d.rotation_euler = (math.pi / 2 - 0.15, 0.08 * math.sin(f * 0.4), heading)

def nest(x, y):
    bpy.ops.mesh.primitive_torus_add(major_radius=1.1, minor_radius=0.25, location=(x, y, sand_h(x, y) + 0.02))
    t = lib._fin(bpy.context.object, M("#dcc391", 0.9)); t.scale = (1, 1, 0.5)
    pit = sph((x, y, sand_h(x, y) - 0.05), (1.0, 1.0, 0.12), M("#bba06e", 0.9), 32, 12)
    return t, pit

def terr_cone(x, y, alpha=0.18, col="#ff3b30"):
    c = cone((x, y, 3.0), 3.2, 0.3, 6.0, M(col, 0.2, emit=0.8, alpha=alpha), rot=(math.pi, 0, 0), verts=48)
    return c

updates = []
NX, NY = 0.0, 1.0
if SEG < 5:
    fishes = reef_set(4)
    nest(NX, NY)
    tf = trigger(); tf.scale = (0.9,) * 3
    if SEG == 0:
        t_n = word_t("nest") or 2.2
        d = diver()
        cam = camera((4.4, -4.4, 2.2), (0, 1.0, 1.0), 28)
        def upd(f):
            kd = (f) / 75
            diver_at(d, f, -3.0 + 3.0 * min(1, kd), 1.0, 2.6, heading=-math.pi / 2)
            kr = ease((f - F(t_n)) / 10)
            tf.location = (NX + 0.3, NY, sand_h(NX, NY) + 0.6 + 1.0 * kr); tf.rotation_euler = (0, -0.4 * kr, math.pi - 0.3)
            fish_upd(fishes, f)
            cam.location = (4.4 - f * 0.006, -4.4 + f * 0.006, 2.2); look(cam, (0, 1.0, 1.2))
        updates.append(upd)
    elif SEG == 1:
        t_d = word_t("dig") or 0.9; t_g = word_t("guard") or 2.6
        ps = puffs(8)
        bpy.ops.mesh.primitive_torus_add(major_radius=1.5, minor_radius=0.04); ring = lib._fin(bpy.context.object, M("#ffe11a", 0.3, emit=3.0)); ring.scale = (0, 0, 0)
        ring.location = (NX, NY, sand_h(NX, NY) + 0.2)
        cam = camera((0.4, -4.6, 3.6), (0, 1.0, 0.4), 30)
        def upd(f):
            kd = 1 - ease((f - F(t_g)) / 10)
            if kd > 0:
                tf.location = (NX + 0.2, NY, sand_h(NX, NY) + 0.55 + 0.1 * math.sin(f * 0.8))
                tf.rotation_euler = (0.2 * math.sin(f * 0.6), 0.9, 0.5)
            else:
                a = (f - F(t_g)) * 0.06
                tf.location = (NX + 1.6 * math.cos(a), NY + 1.6 * math.sin(a), sand_h(NX, NY) + 0.9)
                tf.rotation_euler = (0, 0, a + math.pi / 2)
            puffs_at(ps, f, NX + 0.6, NY, f > F(t_d) and kd > 0)
            k = ease((f - F(t_g)) / 8); ring.scale = (k, k, k)
            fish_upd(fishes, f)
            cam.location = (0.4 + f * 0.003, -4.6 + f * 0.006, 3.6); look(cam, (0, 1.0, 0.4))
        updates.append(upd)
    elif SEG == 2:
        t_c = word_t("charges") or 1.2; t_b = word_t("bites") or 1.8; t_cr = word_t("crush") or 4.0
        shell = cone((0, 0, 0), 0.3, 0.0, 0.6, M("#ffb3a0", 0.4, coat=0.4), verts=24)
        bits = [cone((0, 0, 0), 0.12, 0.0, 0.2, M("#ffb3a0", 0.4), verts=5) for _ in range(7)]
        fl = flash((0, 0, 0), "#ffffff", 0.5)
        cam = camera((3.2, -1.2, 1.8), (-0.4, 1.0, 1.5), 30)
        def upd(f):
            kc = ease((f - F(t_c)) / 10)
            tf.location = (-2.4 + 4.0 * kc - 0.4 * ease((f - F(t_b) - 6) / 8), 1.0, 1.5)
            tf.rotation_euler = (0, 0.1 * math.sin(f * 1.5) * kc, 0.15 * math.sin(f * 0.9))
            sx = 2.6
            dsh = f - F(t_cr)
            shell.location = (sx, 1.0, 1.3); shell.rotation_euler = (0, math.pi / 2, 0)
            shell.scale = (1, 1, 1) if dsh < 0 else (0, 0, 0)
            for i, bt in enumerate(bits):
                a = i / 7 * 6.28
                if dsh < 0:
                    bt.scale = (0, 0, 0)
                else:
                    bt.scale = (1, 1, 1); bt.location = (sx + 0.08 * dsh * math.cos(a) + 0.2, 1.0 + 0.08 * dsh * math.sin(a), 1.3 - 0.02 * dsh)
                    bt.rotation_euler = (dsh * 0.2 + i, i, 0)
            if dsh >= -12 and dsh < 0:
                tf.location = (1.6 + 0.6 * ease((dsh + 12) / 12), 1.0, 1.35)
            fl.location = (sx, 0.9, 1.35); flash_at(fl, f, F(t_cr), 0.6)
            fish_upd(fishes, f)
            cam.location = (3.2 - f * 0.004, -1.2 - f * 0.006, 1.8); look(cam, (0.4, 1.0, 1.4))
        updates.append(upd)
    elif SEG == 3:
        t_c = word_t("cone") or 2.0; t_u = word_t("up") or 2.8
        c = terr_cone(NX, NY)
        d = diver()
        cam = camera((0.5, -9.5, 3.2), (0, 1.0, 2.4), 26)
        def upd(f):
            kc = ease((f - F(t_c) + 8) / 12); c.scale = (kc, kc, kc)
            ku = ease((f - F(t_u)) / 50)
            diver_at(d, f, 0.3, NY - 0.3, 1.6 + 3.0 * ku, heading=-math.pi / 2)
            d.rotation_euler = (0.4 + 0.4 * (1 - ku), 0, -math.pi / 2)
            a = f * 0.08
            tf.location = (NX + 0.4 * math.cos(a), NY + 0.4 * math.sin(a), 1.0 + 2.6 * ku); tf.rotation_euler = (0, -0.5, math.pi / 2)
            fish_upd(fishes, f)
            cam.location = (0.5, -9.5 + f * 0.004, 3.2); look(cam, (0, 1.0, 2.4))
        updates.append(upd)
    else:
        t_s = word_t("sideways") or 1.6; t_a = word_t("alone") or 3.2
        c = terr_cone(NX, NY)
        cg = terr_cone(NX, NY, 0.0, "#34d27a"); cg.scale = (0, 0, 0)
        d = diver()
        cam = camera((0.5, -10.5, 2.8), (0.8, 1.0, 2.0), 26)
        def upd(f):
            ks = ease((f - F(t_s)) / 40)
            diver_at(d, f, 0.2 + 4.8 * ks, NY - 0.3, 2.4, heading=0.0)
            ka = ease((f - F(t_a)) / 10)
            c.data.materials[0] = M("#ff3b30", 0.2, emit=0.8, alpha=0.18) if ka < 0.5 else M("#34d27a", 0.2, emit=0.8, alpha=0.18)
            tx = 0.2 + 2.6 * ks * (1 - ka)
            tf.location = (tx, NY + 0.4, 2.0 - 1.0 * ka); tf.rotation_euler = (0, 0, 0 if ka < 0.5 else math.pi)
            fish_upd(fishes, f)
            cam.location = (0.5 + f * 0.01, -10.5, 2.8); look(cam, (0.8 + f * 0.01, 1.0, 2.0))
        updates.append(upd)
else:
    tf = trigger()
    def extra(f):
        a = f * 0.025
        tf.location = (2.2 * math.cos(a), 1.5 + 1.2 * math.sin(a), 1.6); tf.rotation_euler = (0, 0, a + math.pi / 2 + 0.15 * math.sin(f * 0.6))
        tf.scale = (0.6,) * 3
    updates.append(cta_reef(extra))

render(updates)
