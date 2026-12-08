# Unique one: "This is what a coral reef looks like at night under a blue light." (coral fluorescence)
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

NEON = ["#39ff6a", "#ff8a1f", "#ff2d55", "#39ff6a", "#d4ff2a", "#ff5fd2"]
def glow_mat(col):
    """Own material per coral so its glow can be animated (Emission Strength)."""
    m = bpy.data.materials.new("g" + col)
    try: m.use_nodes = True
    except Exception: pass
    b = m.node_tree.nodes.get("Principled BSDF"); c = lin(col)
    b.inputs["Base Color"].default_value = (*[x * 0.25 for x in c], 1)
    b.inputs["Roughness"].default_value = 0.5
    b.inputs["Emission Color"].default_value = (*c, 1)
    b.inputs["Emission Strength"].default_value = 0.0
    return m, b

def night_reef(n=14):
    world_grad("#01040c", "#06183a", 0.35)
    sun((0.3, 0.1, 0.4), 0.25, "#8fb0ff", 10)
    sand(col="#3c4a66")
    corals = []
    spots = [(-2.4, 1.0), (-1.0, 2.2), (0.4, 1.2), (1.8, 2.0), (3.0, 0.6), (-3.4, 3.4), (-0.4, 3.8), (2.4, 4.2),
             (4.2, 3.0), (-4.4, 1.5), (-1.6, -0.2), (1.6, -0.8), (-0.4, 6.0), (3.4, 6.0)][:n]
    for i, (x, y) in enumerate(spots):
        col = NEON[i % len(NEON)]
        g, _ = CORALS[i % len(CORALS)]((0, 0, 0), "#555555")
        m, b = glow_mat(col); set_mat(g, m)
        g.location = (x, y, sand_h(x, y) - 0.05); g.rotation_euler.z = random.uniform(0, 6.28)
        s = random.uniform(0.85, 1.25); g.scale = (s,) * 3
        corals.append({"g": g, "b": b, "pos": Vector((x, y, 0.6)), "phase": random.uniform(0, 6)})
    motes = []
    for i in range(30):
        o = sph((random.uniform(-5, 5), random.uniform(-1, 7), random.uniform(0.3, 4)), (0.02,) * 3, M("#9fd8ff", 0.2, emit=3.0), 6, 4)
        motes.append(o)
    return corals, motes

def torch_diver():
    hu, hp = human("#1d2b4a", mask=True, size=1.0)
    ld = bpy.data.lights.new("torch", "SPOT"); ld.energy = 900; ld.color = lin("#3a6bff"); ld.spot_size = math.radians(38); ld.spot_blend = 0.5
    lo = bpy.data.objects.new("torch", ld); sc.collection.objects.link(lo)
    beam = cone((0, 0, 0), 0.9, 0.05, 3.2, M("#3a6bff", 0.1, emit=0.6, alpha=0.08), verts=24)
    return hu, lo, beam

def clear_near(cam, keep, r=2.6):
    for c in corals:
        if c is not keep and (c["pos"].xy - cam.location.xy).length < r: c["g"].location.z = -50

def aim(obj, frm, to, axis="-Z"):
    obj.location = frm
    obj.rotation_euler = (Vector(to) - Vector(frm)).to_track_quat(axis, "Y").to_euler()

updates = []
corals, motes = night_reef()
def drift(f):
    for i, m in enumerate(motes): m.location.z += 0.004 * math.sin(i)
    for c in corals: c["g"].rotation_euler.x = 0.03 * math.sin(f * 0.08 + c["phase"])

if SEG == 0:
    hu, lo, beam = torch_diver()
    cam = camera((0.5, -8.0, 3.0), (0, 2.0, 0.8), 30)
    def upd(f):
        hu.location = (-2.6, -1.6, 2.6 + 0.1 * math.sin(f * 0.07)); hu.rotation_euler = (1.2, 0, -0.5)
        tx = -3.0 + 7.0 * ease(f / NF); tgt = Vector((tx, 2.2, 0.4)); src = Vector((-2.0, -1.4, 2.6))
        aim(lo, src, tgt); d = (tgt - src).normalized(); beam.location = src + d * 1.6; point_dir(beam, -d)
        for c in corals:
            v = (c["pos"] - src).normalized(); ang = math.degrees(math.acos(max(-1, min(1, v.dot(d)))))
            c["b"].inputs["Emission Strength"].default_value = 4.0 * max(0.0, 1 - ang / 18)
        drift(f)
        cam.location = (0.5 + f * 0.004, -8.0 + f * 0.008, 3.0); look(cam, (0, 2.0, 0.8))
    updates.append(upd)
elif SEG == 1:
    cam = camera((0, -7.5, 4.6), (0, 2.4, 0.6), 30)
    def upd(f):
        for i, c in enumerate(corals):
            k = ease((f - i * 3) / 10)
            c["b"].inputs["Emission Strength"].default_value = 3.2 * k * (0.9 + 0.1 * math.sin(f * 0.2 + c["phase"]))
        drift(f)
        a = f * 0.004
        cam.location = (7.5 * math.sin(a), 2.4 - 7.5 * math.cos(a) + 2.4 * 0, 4.6 - f * 0.006); look(cam, (0, 2.4, 0.6))
    updates.append(upd)
elif SEG == 2:
    hero = corals[2]
    for c in corals: c["b"].inputs["Emission Strength"].default_value = 1.6
    blue = [sph((0, 0, 0), (0.06,) * 3, M("#3a6bff", 0.2, emit=6.0), 8, 6) for _ in range(10)]
    green = [sph((0, 0, 0), (0.06,) * 3, M("#39ff6a", 0.2, emit=6.0), 8, 6) for _ in range(10)]
    hp = hero["g"].location.copy() + Vector((0, 0, 0.9))
    cam = camera((hp.x + 1.6, hp.y - 3.0, hp.z + 0.6), tuple(hp), 32)
    clear_near(cam, hero)
    def upd(f):
        for i, (b, g) in enumerate(zip(blue, green)):
            ph = ((f + i * 6) % 60) / 60
            a = i / 10 * 6.28
            start = hp + Vector((math.cos(a) * 2.5, math.sin(a) * 2.5 - 1.0, 1.2))
            if ph < 0.5:
                k = ph / 0.5; b.location = start.lerp(hp, k); b.scale = (0.06,) * 3; g.scale = (0,) * 3
            else:
                k = (ph - 0.5) / 0.5; g.location = hp.lerp(hp + Vector((math.cos(a + 1) * 2.2, math.sin(a + 1) * 2.2 - 0.6, 1.6)), k)
                g.scale = (0.06,) * 3; b.scale = (0,) * 3
        hero["b"].inputs["Emission Strength"].default_value = 3.5 + 1.0 * math.sin(f * 0.3)
        drift(f)
        cam.location = (hp.x + 1.6 - f * 0.004, hp.y - 3.0 + f * 0.004, hp.z + 0.6); look(cam, tuple(hp))
    updates.append(upd)
elif SEG == 3:
    hero = corals[1]
    for c in corals: c["b"].inputs["Emission Strength"].default_value = 2.0
    hp = hero["g"].location.copy() + Vector((0, 0, 0.8))
    shield = sph(tuple(hp), (1.3, 1.3, 1.1), M("#ffd23f", 0.1, emit=0.8, alpha=0.15), 32, 16)
    algae = [sph(tuple(hp + Vector((random.uniform(-0.5, 0.5), random.uniform(-0.5, 0.5), random.uniform(-0.3, 0.5)))), (0.07,) * 3, M("#c8a23a", 0.4, emit=1.5), 8, 6) for _ in range(14)]
    rays = [cyl(tuple(hp + Vector((0.6 * (i - 2), 0, 3.0))), 0.03, 2.4, M("#fff4b0", 0.2, emit=4.0), verts=6) for i in range(5)]
    t_s = word_t("sunscreen") or 2.0
    cam = camera((hp.x + 2.0, hp.y - 3.6, hp.z + 1.2), tuple(hp), 30)
    clear_near(cam, hero)
    def upd(f):
        k = ease((f - F(t_s) + 6) / 10)
        s = k * (1 + 0.03 * math.sin(f * 0.3)); shield.scale = (1.3 * s, 1.3 * s, 1.1 * s)
        for i, r in enumerate(rays):
            z = 3.4 - ((f * 0.06 + i * 0.4) % 1.6); r.location.z = hp.z + z + (0.0 if z > 1.4 * k + 0.1 else 0)
            r.scale = (1, 1, 0.5)
        for i, a in enumerate(algae): a.scale = (0.07 * (1 + 0.3 * math.sin(f * 0.25 + i)),) * 3
        hero["b"].inputs["Emission Strength"].default_value = 3.0
        drift(f)
        cam.location = (hp.x + 2.0 - f * 0.004, hp.y - 3.6 + f * 0.004, hp.z + 1.2); look(cam, tuple(hp))
    updates.append(upd)
elif SEG == 4:
    hero = corals[0]
    for c in corals: c["b"].inputs["Emission Strength"].default_value = 1.4
    hb = hero["b"]; base_c = hb.inputs["Base Color"].default_value[:]
    t_bl = word_t("bleach") or 1.5; t_br = word_t("brighter") or 3.5
    hp = hero["g"].location.copy() + Vector((0, 0, 0.8))
    cam = camera((hp.x + 1.8, hp.y - 3.2, hp.z + 0.9), tuple(hp), 30)
    clear_near(cam, hero)
    def upd(f):
        w = ease((f - F(t_bl)) / 12); g = ease((f - F(t_br) + 4) / 8)
        hb.inputs["Base Color"].default_value = tuple(base_c[i] * (1 - w) + 0.85 * w for i in range(3)) + (1,)
        hb.inputs["Emission Color"].default_value = (*lin("#ff2df0"), 1) if g > 0 else (*lin("#39ff6a"), 1)
        hb.inputs["Emission Strength"].default_value = (2.0 * (1 - w)) + 9.0 * g * (0.85 + 0.15 * math.sin(f * 0.5))
        drift(f)
        cam.location = (hp.x + 1.8 - f * 0.004, hp.y - 3.2 + f * 0.004, hp.z + 0.9); look(cam, tuple(hp))
    updates.append(upd)
else:
    hu, lo, beam = torch_diver()
    cam = camera((0, -9.0, 2.8), (0, 2.5, 1.0), 30)
    def upd(f):
        for c in corals: c["b"].inputs["Emission Strength"].default_value = 3.0 * (0.9 + 0.1 * math.sin(f * 0.2 + c["phase"]))
        hu.location = (2.6, -0.5, 2.8 + 0.1 * math.sin(f * 0.07)); hu.rotation_euler = (1.2, 0, 0.6)
        src = Vector((2.2, -0.2, 2.8)); tgt = Vector((0, 3.0, 0.3)); aim(lo, src, tgt)
        d = (tgt - src).normalized(); beam.location = src + d * 1.6; point_dir(beam, -d)
        drift(f)
        cam.location = (math.sin(f * 0.006) * 1.5, -9.0 + f * 0.01, 2.8); look(cam, (0, 2.5, 1.0))
    updates.append(upd)

render(updates)
