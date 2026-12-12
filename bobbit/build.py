# "What would happen if you stepped on a bobbit worm?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
import lib

SEGN = 30
def bobbit():
    """Segmented iridescent worm. Head at index 0 with snapping jaws (open along X) and 5 antennae."""
    body_m = [M("#7a3f8f", 0.25, coat=0.8), M("#3f8f7a", 0.25, coat=0.8)]
    segs = [sph((0, 0, 0), (0.14, 0.14, 0.14), body_m[i % 2], 16, 10) for i in range(SEGN)]
    head = empty((0, 0, 0))
    hd = sph((0, 0, 0), (0.2, 0.2, 0.16), M("#5a2f6f", 0.3, coat=0.8), 20, 10); parent(hd, head)
    jaws = []
    for s in (1, -1):
        jp = empty((0, 0.06 * s, 0.1)); parent(jp, head)
        j = cone((0, 0.07 * s, 0.38), 0.1, 0.0, 0.6, M("#2a1a10", 0.2, coat=1.0), rot=(0.25 * s, 0, 0), verts=8); parent(j, jp)
        for t in range(3):
            tt = cone((0, 0.07 * s - 0.07 * s, 0.2 + t * 0.12), 0.025, 0.0, 0.1, M("#f2ece2", 0.3), rot=(-1.4 * s, 0, 0), verts=4); parent(tt, jp)
        jaws.append((jp, s))
    ants = []
    for i in range(5):
        a = (i - 2) * 0.35
        an = cyl((0, 0, 0), 0.018, 0.5, M("#d8f0ff", 0.1, emit=0.0, coat=1.0), verts=6)
        tip = sph((0, 0, 0), (0.035,) * 3, M("#9ff7ff", 0.1, emit=2.0), 8, 6)
        ants.append((an, tip, a))
    return {"segs": segs, "head": head, "jaws": jaws, "ants": ants}

def pose(w, base, out=0.35, length=1.0, open_=0.3, ant=1.0, sway=0.0, f=0):
    """Worm rises from hole at base (x,y). `out` = height of head above sand. Rest of body trails underground."""
    bx, by = base; z0 = sand_h(bx, by)
    hx = bx + sway * 0.2 * math.sin(f * 0.15)
    hz = z0 + out
    # head
    w["head"].location = (hx, by, hz)
    w["head"].rotation_euler = (0, 0.15 * sway * math.sin(f * 0.1), 0)
    for jp, s in w["jaws"]:
        jp.rotation_euler = (s * open_, 0, 0)
    for i, (an, tip, a) in enumerate(w["ants"]):
        L = 0.5 * ant
        d = Vector((math.sin(a) * 0.5 - 0.3, math.cos(a) * 0.4, 1.0)).normalized()
        d = Vector((d.x + 0.08 * math.sin(f * 0.2 + i), d.y, d.z)).normalized()
        p0 = Vector((hx - 0.08, by, hz + 0.05))
        an.location = p0 + d * L / 2; point_dir(an, d); an.scale = (1, 1, max(0.001, L / 0.5))
        tip.location = p0 + d * L; tip.scale = (0.035 * ant + 0.0001,) * 3
    # body: goes down from head into sand then along an arc underground (visible only when length shows it)
    for i, sg in enumerate(w["segs"]):
        t = (i + 1) * 0.17 * length
        if t < out:
            sg.location = (hx, by, hz - t); sg.scale = (0.14,) * 3
        else:
            u = t - out
            sg.location = (bx - u * 0.9, by + 0.3 * math.sin(u * 1.5), z0 - 0.15 - 0.25 * u)
            sg.scale = (0.14,) * 3

updates = []
if SEG < 5:
    night = SEG == 4
    if night:
        world_grad("#010614", "#0a2346", 0.35); sun((0.35, 0.15, 0.4), 0.5, "#bcd4ff", 6); sand()
        fishes = reef_fish(4, cy=3.5)
        for i, (x, y) in enumerate([(-3.4, 2.5), (3.2, 3.0), (-1.8, 5.0)]):
            g, _ = CORALS[i]((0, 0, 0), random.choice(CORAL_COLS)); g.location = (x, y, sand_h(x, y) - 0.05)
    else:
        fishes = reef_set(5)
    w = bobbit()
    hole = cyl((0, 0.3, sand_h(0, 0.3) + 0.01), 0.24, 0.02, M("#3a2a1a", 0.9), verts=20)
    for p in [(-2.4, 1.6), (2.6, 2.4)]:
        rock((p[0], p[1], sand_h(*p) + 0.1), (random.uniform(0.5, 0.9), random.uniform(0.4, 0.6), 0.35), "#7b6a58")
    B = (0, 0.3)
    if SEG == 0:
        t_st = word_t("stepped") or 1.4
        lg, foot = leg()
        cam = camera((2.2, -2.6, 1.2), (0, 0.3, 0.5), 30)
        def upd(f):
            k = ease((f - F(t_st) + 14) / 14)
            lg.location = (0.5, 0.45, 2.8 - 2.6 * k)
            snap = f >= F(t_st)
            pose(w, B, out=0.4 + (0.25 if snap else 0), open_=0.05 if snap and (f - F(t_st)) % 10 < 5 else 0.45, ant=1.0, sway=1.0, f=f)
            fish_upd(fishes, f)
            cam.location = (2.2 - f * 0.004, -2.6 + f * 0.003, 1.2); look(cam, (0, 0.3, 0.5))
        updates.append(upd)
    elif SEG == 1:
        t_l = word_t("long") or 2.5; t_j = word_t("jaws") or 4.5
        cam = camera((3.4, -5.6, 2.6), (-1.0, 0.3, 0.6), 28)
        def upd(f):
            up = ease((f - F(t_l) + 10) / 14) * (1 - ease((f - F(t_j) + 4) / 14))
            # rise out in a tall arc to show its length, then sink back
            out = 0.35 + 3.4 * up
            pose(w, B, out=out, length=1.0, open_=0.35, ant=1.0 - 0.6 * up, sway=1.0 + 2 * up, f=f)
            fish_upd(fishes, f)
            cam.location = (3.4 - f * 0.004, -5.6 + f * 0.004, 2.6); look(cam, (-0.2, 0.3, 0.6 + 1.2 * up))
        updates.append(upd)
    elif SEG == 2:
        t_s = word_t("snap") or 1.2; t_h = word_t("half") or 3.0
        prey = fish("#ffd21f", 0.35, stripes=True)
        halves = [fish("#ffd21f", 0.22, stripes=True) for _ in range(2)]
        fl = flash((0, 0, 0), "#ffffff", 0.6)
        cam = camera((2.2, -2.6, 1.3), (0, 0.3, 0.7), 32)
        def upd(f):
            fs = F(t_s)
            px = -2.0 + 2.0 * min(1.0, f / max(1, fs))
            hit = f >= fs
            prey.location = (px, 0.3, sand_h(px, 0.3) + 0.9); prey.scale = (0, 0, 0) if hit else (0.35,) * 3
            ks = ease((f - fs) / 20)
            for i, h in enumerate(halves):
                s = 1 if i else -1
                h.scale = (0.22,) * 3 if hit and f < F(t_h) + 20 else (0, 0, 0)
                h.location = (0.0 + s * 0.8 * ks, 0.3 + s * 0.4 * ks, sand_h(0, 0.3) + 0.9 + 0.5 * ks)
                h.rotation_euler = (s * 2.0 * ks, 0, s * 1.2 * ks)
            lunge = math.sin(min(1.0, max(0.0, (f - fs + 4) / 10)) * math.pi)
            pose(w, B, out=0.4 + 0.5 * lunge, open_=0.6 if f < fs - 2 else (0.02 if f < fs + 10 else 0.4), ant=1.0, sway=0.5, f=f)
            fl.location = (0, 0.3, sand_h(0, 0.3) + 0.9); flash_at(fl, f, fs, 0.6)
            fish_upd(fishes, f)
            cam.location = (2.2 - f * 0.003, -2.6 + f * 0.003, 1.3); look(cam, (0, 0.3, 0.8))
        updates.append(upd)
    elif SEG == 3:
        t_a = word_t("antennae") or 1.4; t_t = word_t("trap") or 6.0
        bpy.ops.mesh.primitive_torus_add(major_radius=0.6, minor_radius=0.03); ring = lib._fin(bpy.context.object, M("#ffe11a", 0.3, emit=3.0)); ring.scale = (0, 0, 0)
        prey = fish("#2fa8ff", 0.3)
        cam = camera((1.6, -2.0, 1.6), (0, 0.3, 0.9), 34)
        def upd(f):
            ka = ease((f - F(t_a)) / 10)
            for an, tip, a in w["ants"]:
                tip.data.materials[0] = M("#9ff7ff", 0.1, emit=2.0 + 6.0 * ka * (0.6 + 0.4 * math.sin(f * 0.5)))
            pose(w, B, out=0.35, open_=0.45, ant=1.0 + 0.5 * ka, sway=0.6, f=f)
            ring.location = (0, 0.3, sand_h(0, 0.3) + 0.95); ring.scale = (ka, ka, ka)
            px = -2.5 + 1.8 * ease(f / 120.0)
            prey.location = (px, 0.5, sand_h(px, 0.5) + 1.4); prey.rotation_euler = (0, 0, 0.1 * math.sin(f * 0.9))
            fish_upd(fishes, f)
            kt = ease((f - F(t_t) + 6) / 30)
            cam.location = (1.6 + 1.6 * kt, -2.0 - 2.0 * kt, 1.6 + 0.8 * kt); look(cam, (0, 0.3, 0.9))
        updates.append(upd)
    else:
        t_n = word_t("night") or 1.0; t_f = word_t("fish") or 3.5
        prey = fish("#ff6a3d", 0.3)
        lamp = bpy.data.lights.new("l", "POINT"); lamp.energy = 120; lamp.color = lin("#9fc8ff")
        lo = bpy.data.objects.new("l", lamp); sc.collection.objects.link(lo); lo.location = (0.5, -1.0, 2.5)
        moon = sph((-3, 12, 7), (0.8,) * 3, M("#f6f3e0", 0.2, emit=3.0), 24, 12)
        cam = camera((1.9, -2.4, 1.3), (0, 0.3, 0.7), 30)
        def upd(f):
            fg = F(t_f)
            px = -2.2 + 2.2 * min(1.0, f / max(1, fg))
            hit = f >= fg + 3
            prey.location = (px, 0.3, sand_h(px, 0.3) + 0.85); prey.scale = (0, 0, 0) if hit else (0.3,) * 3
            lunge = math.sin(min(1.0, max(0.0, (f - fg + 2) / 10)) * math.pi)
            pose(w, B, out=0.4 + 0.5 * lunge, open_=0.5 if f < fg else (0.02 if f < fg + 8 else 0.35), ant=1.0, sway=0.6, f=f)
            for an, tip, a in w["ants"]:
                tip.data.materials[0] = M("#9ff7ff", 0.1, emit=5.0)
            fish_upd(fishes, f)
            cam.location = (1.9 - f * 0.003, -2.4 + f * 0.003, 1.3); look(cam, (0, 0.3, 0.7))
        updates.append(upd)
else:
    w = bobbit()
    def extra(f):
        pose(w, (1.2, 1.0), out=0.5, open_=0.3 + 0.2 * math.sin(f * 0.2), ant=1.0, sway=1.0, f=f)
    updates.append(cta_reef(extra))

render(updates)
