# "What would happen if every shark on a coral reef disappeared?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
from lib import _fin

def grouper(hat=False):
    m = M("#b5523a", 0.45)
    parts = [sph((0, 0, 0), (1.2, 0.55, 0.72), m),
             cone((-1.3, 0, 0), 0.6, 0.0, 0.7, m, rot=(0, math.pi / 2, 0), scale=(1, 0.2, 1)),
             cone((-0.1, 0, 0.62), 0.5, 0.0, 0.4, m, rot=(0, -0.4, 0), scale=(1, 0.15, 1)),
             sph((1.12, 0, -0.12), (0.22, 0.32, 0.2), M("#3a0d12", 0.6), 16, 8)]
    for i in range(14):
        a = random.uniform(-0.8, 0.8); b = random.uniform(-0.6, 0.6)
        parts.append(sph((math.sin(a) * 1.0, (1 if i % 2 else -1) * 0.5 * math.cos(b), math.sin(b) * 0.5), (0.06,) * 3, M("#ffe0c8", 0.5), 8, 6))
    for s in (1, -1):
        parts.append(sph((0.75, 0.33 * s, 0.22), (0.17,) * 3, M(WHITE, 0.2), 12, 8))
        parts.append(sph((0.84, 0.42 * s, 0.24), (0.085,) * 3, M(BLACK, 0.1), 10, 6))
    if hat:
        parts.append(cone((0.45, 0, 0.95), 0.25, 0.0, 0.6, M(random.choice(["#ff4fa0", "#2fa8ff", "#ffd21f"]), 0.4), verts=16))
        parts.append(sph((0.45, 0, 1.27), (0.08,) * 3, M(WHITE, 0.3, emit=1), 8, 6))
    return group(parts, (0, 0, 0))

def seaweed(h):
    m = M(random.choice(["#4f8f2a", "#6aa83a", "#3f7a22"]), 0.6)
    segs = []
    for k in range(4):
        c = cyl((0, 0, h * (k + 0.5) / 4), 0.13, h / 4 * 1.05, m, verts=8); c.scale = (1, 0.25, 1); segs.append(c)
    return group(segs, (0, 0, 0))

BROWN = M("#8a7a66", 0.8)
updates = []
corals, bubbles = (None, None)

if SEG in (0, 1, 2, 3, 4):
    corals, bubbles = build_reef()

if SEG == 0:
    fishes = reef_fish(8); sk = shark(); t_d = word_t("disappeared") or 2.5
    cam = camera((0, -9.0, 2.4), (0, 2.5, 1.4), 30)
    def upd(f):
        sk.location = (5 - f * 0.07, 3.0, 2.2 + 0.15 * math.sin(f * 0.07)); sk.rotation_euler = (0, 0, math.pi + 0.06 * math.sin(f * 0.4))
        sk.scale = (pop_scale(f, F(t_d), 0.8),) * 3
        fish_upd(fishes, f); bubbles_at(bubbles, f)
        cam.location = (0, -9.0 + f * 0.012, 2.4); look(cam, (0, 2.5, 1.4))
    updates.append(upd)

elif SEG == 1:
    fishes = reef_fish(4)
    gs = [grouper(True) for _ in range(4)]
    for g in gs: g.scale = (0.6,) * 3
    conf = [cube((0, 0, 0), (0.05, 0.05, 0.015), M(random.choice(["#ff4fa0", "#2fa8ff", "#ffd21f", "#7dff6a", "#ff8a1f"]), 0.4, emit=0.6)) for _ in range(60)]
    cp = [(random.uniform(-3, 3), random.uniform(0, 4), random.uniform(0, 6), random.uniform(0, 6)) for _ in conf]
    t_p = word_t("party") or 1.8
    cam = camera((0, -7.0, 2.2), (0, 1.8, 1.6), 30)
    def upd(f):
        for i, g in enumerate(gs):
            a = i / 4 * 6.28 + f * 0.04
            g.location = (1.5 * math.cos(a), 1.8 + 0.9 * math.sin(a), 1.6 + 0.35 * abs(math.sin(f * 0.25 + i)))
            g.rotation_euler = (0.25 * math.sin(f * 0.3 + i), 0, a + math.pi / 2 + 0.4 * math.sin(f * 0.5))
        for o, (x, y, z0, ph) in zip(conf, cp):
            if f >= F(t_p) - 4:
                z = 5 - ((f - F(t_p) + 4) * 0.05 + z0 * 0.5) % 5
                o.location = (x + 0.2 * math.sin(f * 0.1 + ph), y, z); o.rotation_euler = (f * 0.2 + ph, f * 0.15, ph)
                o.scale = (0.05, 0.05, 0.015)
            else:
                o.scale = (0, 0, 0)
        fish_upd(fishes, f); bubbles_at(bubbles, f)
        cam.location = (0.4 * math.sin(f * 0.03), -7.0, 2.2); look(cam, (0, 1.8, 1.6))
    updates.append(upd)

elif SEG == 2:
    gs = [grouper(False) for _ in range(9)]
    gd = [(i / 9 * 6.28, random.uniform(1.6, 3.4), random.uniform(1.2, 2.6), 0 if i < 3 else F(word_t("explode") or 1.2) + (i - 3) * 3) for i in range(9)]
    pf = [fish("#3ddc84", 0.45) for _ in range(7)]
    t_eat = word_t("eating") or 2.6
    pd = [(random.uniform(0, 6.28), random.uniform(1.0, 2.5), F(t_eat) + i * 5) for i in range(7)]
    cam = camera((0, -8.5, 2.6), (0, 2.0, 1.5), 30)
    def upd(f):
        for g, (a, r, z, fa) in zip(gs, gd):
            g.scale = (0.55 * min(1, max(0, (f - fa) / 5)) if f >= fa else 0.0,) * 3
            aa = a + f * 0.05
            g.location = (r * math.cos(aa), 2.0 + 0.8 * r * math.sin(aa) * 0.6, z); g.rotation_euler = (0, 0, aa + math.pi / 2 + 0.2 * math.sin(f * 0.6))
        for o, (a, r, fe) in zip(pf, pd):
            aa = a - f * 0.07
            o.location = (r * math.cos(aa), 2.0 + 0.6 * r * math.sin(aa), 1.6 + 0.3 * math.sin(f * 0.2 + a))
            o.rotation_euler = (0, 0, aa - math.pi / 2 + 0.3 * math.sin(f + a))
            o.scale = (pop_scale(f, fe, 0.45),) * 3
        bubbles_at(bubbles, f)
        cam.location = (0, -8.5 + f * 0.01, 2.6); look(cam, (0, 2.0, 1.5))
    updates.append(upd)

elif SEG == 3:
    gs = [grouper(False) for _ in range(5)]
    for g in gs: g.scale = (0.5,) * 3
    weeds = []
    t_sp = word_t("spreads") or 1.0; t_sm = word_t("smothers") or 2.5
    for i in range(70):
        h = random.uniform(1.2, 2.8)
        w = seaweed(h); p = (random.uniform(-5, 5), random.uniform(-1.5, 7), -0.05)
        w.location = p; w.rotation_euler.z = random.uniform(0, 6.28)
        d = math.hypot(p[0], p[1] - 2)
        weeds.append((w, F(t_sp) - 6 + d * 4 + random.uniform(0, 6), random.uniform(0, 6)))
    cam = camera((0, -9.0, 2.8), (0, 2.4, 1.2), 30)
    st = {"b": False}
    def upd(f):
        for w, fg, ph in weeds:
            g = ease((f - fg) / 18)
            w.scale = (1, 1, max(0.001, g)); w.rotation_euler.x = 0.12 * math.sin(f * 0.08 + ph)
        if f >= F(t_sm) and not st["b"]:
            for c in corals: set_mat(c["g"], BROWN)
            st["b"] = True
        for i, g in enumerate(gs):
            a = i / 5 * 6.28 + f * 0.03
            g.location = (3 * math.cos(a), 3 + 1.5 * math.sin(a), 2.6); g.rotation_euler = (0, 0, a + math.pi / 2)
        bubbles_at(bubbles, f)
        cam.location = (0, -9.0 + f * 0.008, 2.8 + f * 0.004); look(cam, (0, 2.4, 1.2))
    updates.append(upd)

elif SEG == 4:
    fishes = reef_fish(9); sk = shark()
    cam = camera((-1.0, -7.5, 2.0), (0, 2.0, 1.8), 28)
    def upd(f):
        k = f / NF
        sk.location = (6 - 11 * k, 1.8, 2.0 + 0.2 * math.sin(f * 0.07)); sk.rotation_euler = (0, 0, math.pi + 0.07 * math.sin(f * 0.4))
        sk.scale = (0.85,) * 3
        fish_upd(fishes, f); bubbles_at(bubbles, f)
        cam.location = (-1.0 + 0.5 * k, -7.5 + f * 0.006, 2.0); look(cam, (sk.location.x * 0.4, 2.0, 1.8))
    updates.append(upd)

else:
    sk = shark(); sk.scale = (0.6,) * 3
    def extra(f):
        sk.location = (-6 + f * 0.09, 6.0, 2.8); sk.rotation_euler = (0, 0, 0.06 * math.sin(f * 0.4))
    updates.append(cta_reef(extra))

render(updates)
