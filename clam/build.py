# "What would happen if a giant clam grabbed your foot?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
from lib import _fin

def ridged_shell(scale, col, z):
    o = sph((0, 0, 0), scale, M(col, 0.6), 64, 24)
    for v in o.data.vertices:
        a = math.atan2(v.co.x, -v.co.y)
        v.co *= 1 + 0.07 * math.sin(a * 9) * max(0, 1 - abs(v.co.z) * 0.8)
    o.location = (0, 0, z)
    return o

def clam(size=1.0, mantle_col="#1f8fd6", spot_col="#5cffd2", dead=False):
    """Giant clam: lower shell, hinged upper shell, glowing mantle. Returns dict of parts."""
    col = "#cfc7b6" if not dead else "#9a948a"
    lower = ridged_shell((1.6, 1.05, 0.5), col, -0.12)
    parts = [lower]
    mantle = None; spots = []
    if not dead:
        mantle = sph((0, -0.05, 0.08), (1.45, 0.92, 0.28), M(mantle_col, 0.3, coat=0.5), 48, 24); bumpy(mantle, 0.05, 2.2, ridged=True)
        parts.append(mantle)
        for i in range(40):
            a = random.uniform(0, 6.28); r = random.uniform(0.2, 1.0)
            p = (1.3 * r * math.cos(a), -0.05 + 0.8 * r * math.sin(a), 0.32 - 0.12 * r)
            s = sph(p, (0.05,) * 3, M(spot_col, 0.3, emit=2.5), 8, 6); spots.append(s); parts.append(s)
    root = group(parts, (0, 0, 0))
    hinge = empty((0, 1.0, 0.0))
    up = ridged_shell((1.6, 1.05, 0.45), col, 0.12)
    parent(up, hinge); parent(hinge, root)
    root.scale = (size,) * 3
    return {"root": root, "hinge": hinge, "mantle": mantle, "spots": spots}

updates = []
def sand_h(x, y):
    v = Vector((x, y, 0))
    return 0.25 * noise.noise(Vector((x * 0.15, y * 0.15, 0))) + 0.05 * noise.noise(v * 0.9)
H0 = max(sand_h(x, y) for x in (-1.5, 0, 1.5) for y in (-1, 0, 1)) + 0.05

if SEG in (0, 1, 2, 3):
    world_grad("#06304f", "#33c4e0", 0.9); sun((0.35, 0.15, 0.4), 3.2, "#f3fbff", 15); sand()
    for i, (x, y) in enumerate([(-3.4, 2.5), (3.2, 3.0), (-1.8, 5.0), (2.0, 5.5), (4.5, 1.0), (-4.5, 0.5)]):
        g, _ = CORALS[i % 6]((0, 0, 0), random.choice(CORAL_COLS)); g.location = (x, y, -0.05)
    fishes = reef_fish(6, cy=3.5)
    c = clam(1.0); c["root"].location.z = H0
    hu, hp = human("#ff7a1a", mask=True, size=1.25)
    if SEG == 0:
        t_g = word_t("grabbed") or 2.0
        cam = camera((5.4, -3.4, 2.6), (0.2, 0, 0.9), 30)
        def upd(f):
            k = ease(f / (F(t_g) + 6))
            hu.location = (0.35, -0.2 - 1.6 * (1 - k), H0 - 0.1 + 0.5 * (1 - k) + 0.1 * math.sin(f * 0.08)); hu.rotation_euler = (0, 0, 0.2)
            c["hinge"].rotation_euler.x = -0.7 + 0.08 * ease((f - F(t_g)) / 20)
            for p in hp["eyes"]: p.scale = (0.045 * (1 + 0.6 * ease((f - F(t_g)) / 6)),) * 3
            fish_upd(fishes, f)
            cam.location = (5.4 - f * 0.008, -3.4 + f * 0.006, 2.6); look(cam, (0.2, -0.2, 0.9))
        updates.append(upd)
    elif SEG == 1:
        t_sl = word_t("slowly") or 4.0
        cam = camera((6.0, -4.0, 2.8), (0.6, 0, 0.7), 30)
        def upd(f):
            c["hinge"].rotation_euler.x = -0.62 + 0.12 * (f / NF)
            k = ease((f - F(t_sl) + 20) / 40)
            hu.location = (0.35 + 2.2 * k, -0.2 - 0.8 * k, H0 - 0.1 + (0.25 * abs(math.sin(k * 9)) if 0 < k < 1 else 0.0))
            hu.rotation_euler = (0, 0, 0.2 + 1.2 * k)
            fish_upd(fishes, f)
            cam.location = (6.0, -4.0 + f * 0.006, 2.8); look(cam, (0.6 + 0.6 * k, -0.3, 0.7))
        updates.append(upd)
    elif SEG == 2:
        hu.location = (30, 0, 0)
        c["root"].scale = (1.35,) * 3
        cam = camera((5.0, -3.6, 2.4), (0, 0, 0.5), 30)
        def upd(f):
            k = ease(f / (NF * 0.6))
            c["hinge"].rotation_euler.x = -0.55 + 0.33 * k
            c["mantle"].scale = (1.45, 0.92 + 0.12 * k, 0.28 + 0.12 * k + 0.02 * math.sin(f * 0.3))
            fish_upd(fishes, f)
            cam.location = (5.0 - f * 0.006, -3.6 + f * 0.006, 2.4); look(cam, (0, 0, 0.5))
        updates.append(upd)
    else:
        hu.location = (30, 0, 0)
        c["hinge"].rotation_euler.x = -0.75
        t_al = word_t("algae") or 6.0
        cam = camera((3.4, -4.2, 4.0), (0, 0.0, 0.4), 30)
        def upd(f):
            z = ease((f - F(t_al) + 10) / 30)
            pulse = 1 + 0.6 * z * (0.5 + 0.5 * math.sin(f * 0.4))
            for s in c["spots"]: s.scale = (0.05 * pulse,) * 3
            fish_upd(fishes, f)
            cam.location = (3.4 - 1.4 * z, -4.2 + 1.8 * z + f * 0.004, 4.0 - 0.6 * z); look(cam, (0, 0.0, 0.3))
        updates.append(upd)

elif SEG == 4:
    world_grad("#062c46", "#2a9fbf", 0.8); sun((0.35, 0.15, 0.4), 2.6, "#e8f6ff", 15); sand(col="#d9c79c")
    for i in range(10):
        rock((random.uniform(-5, 5), random.uniform(0, 7), 0), (random.uniform(0.2, 0.5), random.uniform(0.2, 0.4), 0.2), "#a59d94")
    alive = clam(0.7); alive["root"].location = (0.6, 1.0, sand_h(0.6, 1.0) + 0.05); alive["hinge"].rotation_euler.x = -0.6
    deads = []
    for p in [(-2.8, 2.5), (2.9, 3.2), (-1.0, 4.8), (3.6, 0.2)]:
        d = clam(0.6, dead=True); d["root"].location = (p[0], p[1], sand_h(p[0], p[1]) + 0.05); d["hinge"].rotation_euler.x = -1.6
        d["root"].rotation_euler.z = random.uniform(0, 6.28); deads.append(d)
    cam = camera((0, -8.5, 3.6), (0, 2.2, 0.4), 28)
    def upd(f):
        cam.location = (0.5 * math.sin(f * 0.01), -8.5 + f * 0.012, 3.6); look(cam, (0, 2.2, 0.4))
    updates.append(upd)

else:
    c = clam(0.55); c["root"].location = (1.6, -0.8, sand_h(1.6, -0.8) + 0.05); c["hinge"].rotation_euler.x = -0.7
    updates.append(cta_reef())

render(updates)
