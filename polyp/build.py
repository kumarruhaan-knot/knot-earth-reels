# "What would happen if you shrank to the size of a coral polyp?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
from lib import _fin

def polyp(col="#d9a86b", tcol="#6dffc0", n=12, R=0.42, H=0.9):
    m = M(col, 0.45, coat=0.3)
    parts = [cyl((0, 0, H / 2), R, H, m, verts=24), cyl((0, 0, H), R * 1.08, 0.08, M("#f0c890", 0.4), verts=24),
             sph((0, 0, H + 0.03), (0.16, 0.11, 0.05), M("#3a1020", 0.6), 16, 8)]
    root = group(parts, (0, 0, 0))
    tents = []
    for i in range(n):
        a = i / n * 6.28
        L = 0.85
        t = cone((0, 0, L / 2), 0.075, 0.025, L, M(col, 0.4), verts=8)
        tip = sph((0, 0, L), (0.06,) * 3, M(tcol, 0.3, emit=3.0), 10, 6)
        g = group([t, tip], (0, 0, 0))
        g.location = (R * 0.85 * math.cos(a), R * 0.85 * math.sin(a), H)
        g["a"] = a; g["ph"] = random.uniform(0, 6)
        parent(g, root); tents.append(g)
    return root, tents

def set_tents(tents, f, open_=1.0, curl=0.0, wave=0.25):
    for g in tents:
        th = 0.55 + wave * math.sin(f * 0.18 + g["ph"]) if curl <= 0 else (0.55 * (1 - curl) - 1.5 * curl)
        g.rotation_euler = (0, th, g["a"])
        s = 0.12 + 0.88 * open_
        g.scale = (1, 1, max(0.001, s))

def coral_floor(col="#c99a63"):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=80, y_subdivisions=80, size=40, location=(0, 0, 0))
    o = bpy.context.object
    for v in o.data.vertices:
        v.co.z += 0.35 * noise.noise(Vector((v.co.x * 0.2, v.co.y * 0.2, 0))) + 0.04 * noise.noise(v.co * 3)
    return _fin(o, M(col, 0.7))

updates = []
if SEG == 0:
    corals, bubbles = build_reef(); fishes = reef_fish(7)
    hu, hp = human("#ff7a1a", mask=True)
    hu.location = (0.6, -1.4, 0.0)
    t_sh = word_t("shrank") or 1.6
    sparks = [sph((0, 0, 0), (0.05,) * 3, M("#fff59a", 0.2, emit=6), 8, 6) for _ in range(20)]
    sv = [Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-0.2, 1))).normalized() for _ in sparks]
    cam = camera((0.8, -7.5, 1.8), (0.4, 0, 1.0), 30)
    def upd(f):
        k = ease((f - F(t_sh)) / 16)
        s = 1 - 0.93 * k
        hu.scale = (s,) * 3; hu.location.z = 0.05 + 0.6 * k
        hu.rotation_euler.z = 0.15 * math.sin(f * 0.1) + k * 6.28
        d = f - F(t_sh)
        for o, v in zip(sparks, sv):
            if 0 < d < 22:
                o.location = Vector((0.6, -1.4, 1.0)) + v * d * 0.08; o.scale = (0.05 * (1 - d / 22),) * 3
            else:
                o.scale = (0, 0, 0)
        fish_upd(fishes, f); bubbles_at(bubbles, f)
        z = ease((f - F(t_sh) - 8) / 30)
        cam.location = (0.8 - 0.2 * z, -7.5 + 5.2 * z, 1.8 - 1.0 * z); look(cam, (0.6, -1.4, 1.0 - 0.6 * z))
    updates.append(upd)

elif SEG in (1, 2, 3, 4):
    night = SEG >= 2
    if night:
        world_grad("#02050f", "#0a1a3a", 0.35); sun((0.35, 0.15, 0.4), 0.5, "#9fb8ff", 15)
    else:
        world_grad("#0b4a6b", "#3fd0e8", 0.9); sun((0.35, 0.15, 0.4), 3.0, "#f3fbff", 15)
    coral_floor()
    if night:
        ld = bpy.data.lights.new('pt', 'POINT'); ld.energy = 60; ld.color = lin('#ffd7a8')
        po = bpy.data.objects.new('pt', ld); sc.collection.objects.link(po); po.location = (0.8, -1.2, 1.6)
    polyps = []
    for ix in range(-3, 4):
        for iy in range(0, 6):
            x = ix * 1.45 + (0.7 if iy % 2 else 0) + random.uniform(-0.15, 0.15); y = iy * 1.4 + random.uniform(-0.15, 0.15)
            if (x - 0.0) ** 2 + (y - 0.8) ** 2 < 2.6: continue
            r, t = polyp(tcol=random.choice(["#6dffc0", "#5fd8ff", "#ff7bd5", "#ffe86b"]))
            z = 0.35 * noise.noise(Vector((x * 0.2, y * 0.2, 0)))
            r.location = (x, y, z - 0.05); r.scale = (random.uniform(0.85, 1.1),) * 3
            polyps.append((r, t, random.uniform(0, 20)))
    big, bt = polyp(tcol="#ff7bd5"); big.location = (0, 1.4, 0.0); big.scale = (1.15,) * 3
    hu, hp = human("#ff7a1a", mask=True, size=0.45)
    hu.location = (0.1, 0.1, 0.05)
    t_n = word_t("night") or 0.4
    if SEG == 1:
        cam = camera((1.0, -2.2, 1.1), (0.1, 0.6, 0.5), 28)
        def upd(f):
            for r, t, ph in polyps + [(big, bt, 0)]:
                set_tents(t, f, open_=0.0)
            hu.rotation_euler.z = 0.8 * math.sin(f * 0.04)
            cam.location = (1.0 - f * 0.006, -2.2 - f * 0.012, 1.1 + f * 0.01); look(cam, (0.1, 0.6, 0.5))
        updates.append(upd)
    else:
        darts = [sph((0, 0, 0), (0.04,) * 3, M("#fff35a", 0.2, emit=12), 8, 6) for _ in range(16)]
        dsrc = [random.randrange(len(bt)) for _ in darts]
        t_fire = word_t("fire") or 1.0
        cam = camera((2.4, -3.0, 1.4), (0, 1.0, 0.8), 28)
        def upd(f):
            for r, t, ph in polyps:
                op = 1.0 if SEG > 2 else ease((f - F(t_n) - ph) / 18)
                set_tents(t, f, open_=op)
            hu.rotation_euler.z = 0.0
            if SEG == 2:
                set_tents(bt, f, open_=ease((f - F(t_n)) / 18))
                hu.location = (0.1, 0.1, 0.05); hu.rotation_euler.z = 0.6 * math.sin(f * 0.15)
                cam.location = (1.1, -2.0 + f * 0.003, 1.2); look(cam, (0.1, 0.7, 0.6))
            elif SEG == 3:
                set_tents(bt, f, open_=1.0, wave=0.12)
                bpy.context.view_layer.update()
                target = Vector((0.1, 0.1, 0.45))
                for k, (o, si) in enumerate(zip(darts, dsrc)):
                    tip = bt[si].children[1].matrix_world.translation if len(bt[si].children) > 1 else big.location
                    cyc = (f - F(t_fire) + k * 3) % 14
                    if f >= F(t_fire) - 4:
                        u = cyc / 4.0
                        o.location = tip.lerp(target, min(1, u)); o.scale = (0.04,) * 3 if u <= 1 else (0, 0, 0)
                    else:
                        o.scale = (0, 0, 0)
                shake = 0.04 * math.sin(f * 3.1) if f >= F(t_fire) else 0
                hu.location = (0.1 + shake, 0.1, 0.05)
                cam.location = (1.0, -1.6, 0.9); look(cam, (0.05, 0.6, 0.6))
            else:
                k = ease(f / (NF * 0.45)); sink = ease((f - NF * 0.5) / (NF * 0.3))
                set_tents(bt, f, open_=1.0, curl=k * 0.8, wave=0.1)
                mouth = big.location + Vector((0, 0, 0.9 * 1.15 + 0.05))
                p = Vector((0.1, 0.1, 0.05)).lerp(mouth, k)
                p.z -= 0.5 * sink
                hu.location = p; hu.scale = (0.45 * (1 - sink),) * 3; hu.rotation_euler.x = k * 1.2
                for o in darts: o.scale = (0, 0, 0)
                cam.location = (1.3, -1.9, 1.3 + 0.6 * k); look(cam, (0, 1.0, 0.6 + 0.6 * k))
        updates.append(upd)
else:
    updates.append(cta_reef())

render(updates)
