# "What would happen if you stepped on a stonefish?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

def stonefish(size=1.0):
    """Lumpy rock-coloured fish with an upturned mouth, eyes on top and 13 dorsal spines."""
    body = sph((0, 0, 0), (1.3, 0.75, 0.5), M("#7b6a58", 0.9), 48, 24); bumpy(body, 0.18, 2.2)
    parts = [body]
    for i in range(14):
        p = (random.uniform(-1, 1), random.uniform(-0.6, 0.6), 0.35)
        parts.append(sph(p, (random.uniform(0.12, 0.25),) * 3, M(random.choice(["#8e7c66", "#5f5446", "#a08a6c", "#6e7f5a"]), 0.95), 12, 8))
    parts.append(sph((1.15, 0, 0.12), (0.25, 0.5, 0.08), M("#3a2420", 0.7), 16, 8))  # mouth
    eyes = []
    for s in (1, -1):
        e = sph((0.75, 0.28 * s, 0.42), (0.11, 0.11, 0.11), M("#d9c9a0", 0.3), 12, 8)
        p = sph((0.82, 0.31 * s, 0.47), (0.05,) * 3, M(BLACK, 0.1), 10, 6)
        parts += [e, p]; eyes += [e, p]
    root = group(parts, (0, 0, 0))
    spines = []
    for i in range(13):
        x = 0.55 - i * 0.12
        sp = cone((x, 0, 0.4), 0.045, 0.0, 0.5, M("#5c4b3c", 0.6), verts=6)
        tip = sph((x, 0, 0.66), (0.035,) * 3, M("#ff3b30", 0.3, emit=3.0), 8, 6)
        h = empty((x, 0, 0.4)); parent(sp, h); parent(tip, h); parent(h, root)
        spines.append(h)
    root.scale = (size,) * 3
    return {"root": root, "eyes": eyes, "spines": spines}

def leg(skin="#c98b5e"):
    sk = M(skin, 0.55)
    shin = cyl((0, 0, 1.0), 0.13, 2.0, sk, verts=16)
    foot = sph((0.0, -0.2, 0.05), (0.18, 0.34, 0.12), sk, 24, 12)
    shorts = cyl((0, 0, 2.2), 0.2, 0.6, M("#1f2a44", 0.6), verts=16)
    fin = cone((0, -0.55, 0.04), 0.3, 0.05, 0.6, M("#ffd21f", 0.4), rot=(math.pi / 2, 0, 0), verts=12, scale=(1, 0.3, 1))
    root = group([shin, foot, shorts, fin], (0, 0, 0))
    return root, foot

updates = []
if SEG in (0, 1, 2, 3, 4):
    fishes = reef_set(5)
    sf = stonefish(0.9); sf["root"].location = (0, 0.3, sand_h(0, 0.3) + 0.12)
    for h in sf["spines"]: h.scale = (1, 1, 0.25)
    rocks = []
    for p in [(-1.8, 0.8), (1.9, 1.2), (-1.0, 2.6), (3.0, -0.4), (2.6, 2.8), (-2.6, -0.5)]:
        rocks.append(rock((p[0], p[1], sand_h(*p) + 0.1), (random.uniform(0.5, 0.9), random.uniform(0.4, 0.6), 0.35), "#7b6a58"))

    if SEG == 0:
        t_st = word_t("stepped") or 1.5
        lg, foot = leg()
        cam = camera((3.8, -3.6, 1.6), (0, 0.3, 0.5), 30)
        def upd(f):
            k = ease((f - F(t_st) + 14) / 14)
            lg.location = (-0.1, 0.25, 2.6 - 2.05 * k)
            fish_upd(fishes, f)
            cam.location = (3.8 - f * 0.006, -3.6 + f * 0.004, 1.6); look(cam, (0, 0.3, 0.6))
        updates.append(upd)
    elif SEG == 1:
        t_rock = word_t("rock") or 3.0
        cam = camera((0, -7.0, 4.2), (0, 0.8, 0.2), 30)
        ring = cyl((0, 0.3, 0.05), 1.35, 0.04, M("#ffe11a", 0.3, emit=3.0), verts=48); ring.scale = (0, 0, 1)
        def upd(f):
            k = ease((f - F(t_rock)) / 10)
            ring.scale = (k * 1.05, k * 0.75, 1); ring.location.z = sand_h(0, 0.3) + 0.05
            fish_upd(fishes, f)
            cam.location = (math.sin(f * 0.012) * 1.2, -7.0 + f * 0.01, 4.2 - f * 0.004); look(cam, (0, 0.8, 0.2))
        updates.append(upd)
    elif SEG == 2:
        t_sp = word_t("spines") or 1.0
        cam = camera((2.6, -2.2, 1.5), (0, 0.3, 0.45), 32)
        def upd(f):
            for i, h in enumerate(sf["spines"]):
                k = ease((f - F(t_sp) + 6 - i * 1.2) / 6)
                h.scale = (1, 1, 0.25 + 0.95 * k)
            fish_upd(fishes, f)
            cam.location = (2.6 - f * 0.01, -2.2 + f * 0.002, 1.5 + f * 0.002); look(cam, (0, 0.3, 0.5))
        updates.append(upd)
    elif SEG == 3:
        t_b = word_t("balloon") or 4.0
        sf["root"].location.x = 30
        for r in rocks: r.location.x += 40
        lg, foot = leg(); lg.location = (0, 0.6, sand_h(0, 0.6) + 0.05)
        red = M("#d8463a", 0.5)
        cam = camera((2.2, -2.6, 1.1), (0, 0.4, 0.5), 32)
        def upd(f):
            k = ease((f - F(t_b) + 30) / 30)
            pulse = 1 + 0.05 * math.sin(f * 0.6)
            foot.scale = ((0.18 + 0.32 * k) * pulse, (0.34 + 0.2 * k) * pulse, (0.12 + 0.28 * k) * pulse)
            if k > 0.5 and foot.data.materials[0] is not red: foot.data.materials[0] = red
            fish_upd(fishes, f)
            cam.location = (2.2 - f * 0.004, -2.6 + f * 0.004, 1.1); look(cam, (0, 0.4, 0.5))
        updates.append(upd)
    else:
        t_sh = word_t("shuffle") or 5.0
        hu, hp = human("#ff7a1a", mask=True, size=1.1)
        for h in sf["spines"]: h.scale = (1, 1, 0.25)
        puffs = [sph((0, 0, 0), (0.0,) * 3, M("#e9d4a2", 0.9, alpha=0.6), 10, 6) for _ in range(6)]
        cam = camera((-0.6, -8.0, 2.2), (-0.8, 0.6, 0.8), 30)
        def upd(f):
            k = ease((f - F(t_sh) + 10) / 60)
            x = -2.4 + 2.0 * k
            hu.location = (x, -0.6, sand_h(x, -0.6)); hu.rotation_euler = (0, 0, -math.pi / 2 + 0.1 * math.sin(f * 0.5))
            # stonefish scoots away once feet start shuffling
            sf["root"].location = (0 + 2.2 * ease((f - F(t_sh) - 10) / 30), 0.3 + 1.2 * ease((f - F(t_sh) - 10) / 30), sand_h(0, 0.3) + 0.12)
            for i, p in enumerate(puffs):
                ph = (f * 0.15 + i / 6) % 1
                s = 0.25 * math.sin(ph * math.pi) if 0 < k < 1 else 0
                p.scale = (s,) * 3; p.location = (x + 0.3 * (i % 2 - 0.5), -0.6 + 0.2 * ph, sand_h(x, -0.6) + 0.1 + ph * 0.3)
            fish_upd(fishes, f)
            cam.location = (-0.6 + f * 0.004, -8.0 + f * 0.006, 2.2); look(cam, (-0.8 + f * 0.006, 0.6, 0.8))
        updates.append(upd)
else:
    sf = stonefish(0.5); sf["root"].location = (1.6, -0.9, sand_h(1.6, -0.9) + 0.07)
    updates.append(cta_reef())

render(updates)
