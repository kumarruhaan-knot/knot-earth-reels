# "What would happen if a mantis shrimp punched you?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

SEGCOL = ["#2fd18a", "#21b8c9", "#3a7bff", "#7a4dff", "#ff4f8b", "#ff7a3d", "#ffd21f"]
def mantis(size=1.0):
    """Rainbow mantis shrimp facing +X: segmented body, stalk eyes, two club arms on hinges."""
    parts = []
    for i, c in enumerate(SEGCOL):
        x = 0.9 - i * 0.32
        r = 0.36 - abs(i - 2) * 0.03
        parts.append(sph((x, 0, 0.35), (0.22, r, r * 0.8), M(c, 0.3, coat=0.6), 24, 12))
    parts.append(cone((-1.4, 0, 0.32), 0.4, 0.05, 0.4, M("#ff4f8b", 0.4), rot=(0, -math.pi / 2, 0), scale=(1, 1, 0.25)))  # tail fan
    eyes = []
    for s in (1, -1):
        st = cyl((1.15, 0.12 * s, 0.68), 0.035, 0.36, M("#2fd18a", 0.4), rot=(0.3 * -s, 0.35, 0), verts=8); parts.append(st)
        e = sph((1.22, 0.18 * s, 0.86), (0.1, 0.1, 0.13), M("#e0b030", 0.2, emit=0.4), 14, 8); parts.append(e); eyes.append(e)
        parts.append(sph((1.27, 0.18 * s, 0.86), (0.06, 0.1, 0.03), M(BLACK, 0.2), 10, 6))
        for k in range(3):  # legs
            parts.append(cyl((0.4 - k * 0.3, 0.28 * s, 0.12), 0.03, 0.3, M("#ff7a3d", 0.5), rot=(0.5 * s, 0, 0), verts=6))
        parts.append(cyl((1.25, 0.1 * s, 0.55), 0.015, 0.9, M("#ff7a3d", 0.5), rot=(0.4 * -s, 1.1, 0), verts=6))  # antenna
    root = group(parts, (0, 0, 0))
    clubs = []
    for s in (1, -1):
        h = empty((1.05, 0.2 * s, 0.25))
        a1 = cyl((1.05, 0.2 * s, 0.05), 0.06, 0.4, M("#2fd18a", 0.4), verts=8)
        cl = sph((1.05, 0.2 * s, -0.15), (0.13, 0.1, 0.13), M("#ff3d6e", 0.3, coat=0.6), 14, 8)
        parent(a1, h); parent(cl, h); parent(h, root); clubs.append(h)
    root.scale = (size,) * 3
    return {"root": root, "clubs": clubs, "eyes": eyes}

def strike(m, f, f0, dur=4):
    """Club swing: folded (rot 0) -> fully out (-1.9 rad about Y) for `dur` frames, then retract."""
    d = f - f0
    if d < 0: a = 0.0
    elif d < 1.5: a = -1.9 * d / 1.5
    elif d < dur: a = -1.9
    else: a = -1.9 * max(0, 1 - (d - dur) / 8)
    for c in m["clubs"]: c.rotation_euler.y = a

updates = []
if SEG in (0, 1, 2, 4):
    fishes = reef_set(5)
    mt = mantis(1.0); mt["root"].location = (0, 0, sand_h(0, 0) + 0.05)
    burrow = cyl((-0.4, 0.2, sand_h(0, 0) - 0.02), 0.9, 0.1, M("#7a6648", 0.9), verts=24)

    if SEG == 0:
        t_p = word_t("punched") or 1.8
        ar, hand, fingers = arm(sleeve="#ff7a1a"); ar.location = (3.6, 0, 0.6); ar.rotation_euler.z = math.pi
        fl = flash((2.0, 0, 0.4), "#fff6c0")
        cam = camera((2.4, -3.8, 1.5), (0.9, 0, 0.5), 30)
        def upd(f):
            k = ease(f / (F(t_p) + 2))
            ar.location = (5.0 - 1.6 * k - (0.6 * ease((f - F(t_p) - 2) / 4) * -1), 0, 0.5)
            strike(mt, f, F(t_p))
            flash_at(fl, f, F(t_p) + 1.5, 0.6)
            for e in mt["eyes"]: e.rotation_euler.z = 0.3 * math.sin(f * 0.2)
            fish_upd(fishes, f)
            cam.location = (2.4 - f * 0.006, -3.8 + f * 0.004, 1.5); look(cam, (0.9, 0, 0.5))
        updates.append(upd)
    elif SEG == 1:
        cam = camera((0.4, -3.4, 1.0), (0.6, 0, 0.45), 32)
        trails = [cyl((1.7, 0, 0.3 - i * 0.1), 0.015, 1.2, M(WHITE, 0.2, emit=3.0, alpha=0.7), rot=(0, math.pi / 2, 0), verts=6) for i in range(3)]
        def upd(f):
            per = 26; f0 = (f // per) * per + 8
            strike(mt, f, f0)
            show = 0 <= f - f0 < 4
            for t in trails: t.scale = (1, 1, 1) if show else (0, 0, 0)
            fish_upd(fishes, f)
            cam.location = (0.4 + f * 0.003, -3.4 + f * 0.004, 1.0); look(cam, (0.7, 0, 0.45))
        updates.append(upd)
    elif SEG == 2:
        t_b = word_t("bubble") or 2.0; t_c = word_t("collapses") or 3.0; t_fl = word_t("flash") or 4.0
        mt["root"].location.x = -0.2
        bub = sph((1.55, 0, 0.1), (1, 1, 1), M("#e8fbff", 0.02, emit=0.3, alpha=0.35), 24, 12); bub.scale = (0, 0, 0)
        fl = flash((1.55, 0, 0.1), "#fff2a8", 0.5)
        cam = camera((2.0, -2.7, 0.9), (1.2, 0, 0.3), 34)
        def upd(f):
            strike(mt, f, F(t_b) - 6, dur=200)
            g = ease((f - F(t_b) + 6) / 12); c = ease((f - F(t_c)) / 10)
            s = 0.32 * g * (1 - c); bub.scale = (s, s, s)
            flash_at(fl, f, F(t_fl) - 2, 0.55, 10)
            fish_upd(fishes, f)
            cam.location = (2.0 - f * 0.002, -2.7 + f * 0.002, 0.9); look(cam, (1.2, 0, 0.3))
        updates.append(upd)
    else:
        t_sm = word_t("smashes") or 1.5
        snail = []
        for i in range(5):
            r = 0.3 - i * 0.05
            snail.append(sph((1.75 + 0.06 * i, 0, 0.25 + i * 0.1), (r, r, r * 0.8), M(random.choice(["#f2d6a2", "#c98b5e", "#e8b07a"]), 0.5), 16, 8))
        crab = []
        cb = sph((-1.8, 1.4, 0.2), (0.45, 0.35, 0.18), M("#e85a2a", 0.4), 20, 10); crab.append(cb)
        for s in (1, -1):
            crab.append(sph((-1.4, 1.4 + 0.3 * s, 0.3), (0.15, 0.1, 0.1), M("#e85a2a", 0.4), 12, 6))
        vel = [Vector((random.uniform(0.0, 0.08), random.uniform(-0.06, 0.06), random.uniform(0.02, 0.08))) for _ in snail]
        cam = camera((2.6, -3.2, 1.6), (1.0, 0, 0.4), 30)
        def upd(f):
            strike(mt, f, F(t_sm))
            d = f - F(t_sm) - 1.5
            for i, p in enumerate(snail):
                base = Vector((1.75 + 0.06 * i, 0, 0.25 + i * 0.1))
                if d > 0:
                    p.location = base + vel[i] * d + Vector((0, 0, -0.002 * d * d))
                    p.location.z = max(p.location.z, 0.1)
                    p.rotation_euler = (d * 0.2 * i, d * 0.1, 0)
                else:
                    p.location = base
            for c in crab: c.location.x = c.location.x  # crab waits in the background
            fish_upd(fishes, f)
            cam.location = (2.6 - f * 0.004, -3.2 + f * 0.004, 1.6); look(cam, (1.0, 0, 0.4))
        updates.append(upd)

elif SEG == 3:
    world_grad("#0b2238", "#1d6f8c", 0.7); sun((0.6, 0.2, 0.5), 2.8)
    floor = cube((0, 0, -0.6), (6, 6, 0.5), M("#3a3f46", 0.7))
    tank = cube((0, 0, 1.0), (2.2, 1.4, 1.0), M("#bfefff", 0.02, alpha=0.18))
    gravel = cube((0, 0, 0.12), (2.15, 1.35, 0.1), M("#e9d4a2", 0.9))
    mt = mantis(0.8); mt["root"].location = (0.6, 0, 0.22)
    cracks = []
    for i in range(9):
        a = i / 9 * 6.28 + random.uniform(-0.2, 0.2); L = random.uniform(0.4, 0.9)
        c = cube((2.22, math.cos(a) * L / 2, 0.75 + math.sin(a) * L / 2), (0.01, 0.012, L / 2), M(WHITE, 0.2, emit=1.0), rot=(-a + math.pi / 2, 0, 0))
        c.scale = (0, 0, 0); cracks.append((c, L))
    t_cr = word_t("crack") or 1.5
    cam = camera((5.6, -3.6, 1.9), (1.6, 0, 0.8), 32)
    def upd(f):
        strike(mt, f, F(t_cr) - 2)
        strike(mt, f, F(t_cr) - 2) if f < F(t_cr) + 20 else None
        k = ease((f - F(t_cr)) / 4)
        for c, L in cracks: c.scale = (0.01, 0.012, L / 2 * k) if k > 0 else (0, 0, 0)
        cam.location = (5.6 - f * 0.006, -3.6 + f * 0.004, 1.9); look(cam, (1.6, 0, 0.8))
    updates.append(upd)
else:
    mt = mantis(0.45); mt["root"].location = (1.8, -0.6, sand_h(1.8, -0.6) + 0.04); mt["root"].rotation_euler.z = 2.4
    updates.append(cta_reef())

render(updates)
