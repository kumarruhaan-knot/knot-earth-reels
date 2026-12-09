# "What if I told you this beach is made of fish poop?" (parrotfish make white sand)
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

def parrotfish(size=1.0):
    """Chunky turquoise fish (nose +X) with a white parrot beak, pink scale patches and a moving jaw."""
    m = M("#22c7a9", 0.35, coat=0.4); m2 = M("#ff6fb1", 0.4, coat=0.3)
    body = sph((0, 0, 0), (1, 0.45, 0.62), m)
    parts = [body,
             cone((-1.15, 0, 0), 0.6, 0.0, 0.75, m2, rot=(0, math.pi / 2, 0), scale=(1, 0.22, 1)),
             cone((-0.1, 0, 0.55), 0.45, 0.0, 0.5, m2, rot=(0, -0.5, 0), scale=(1, 0.18, 1)),
             sph((0.3, 0, 0.0), (0.5, 0.47, 0.4), m2, 16, 8)]
    for s in (1, -1):
        parts.append(sph((0.55, 0.3 * s, 0.22), (0.14,) * 3, M(WHITE, 0.2), 16, 10))
        parts.append(sph((0.64, 0.38 * s, 0.24), (0.07,) * 3, M(BLACK, 0.1), 12, 8))
    beak_top = sph((0.98, 0, 0.04), (0.17, 0.2, 0.1), M("#f4f4ee", 0.25), 16, 8)
    parts.append(beak_top)
    root = group(parts, (0, 0, 0))
    jh = empty((0.85, 0, -0.04)); jaw = sph((0.98, 0, -0.08), (0.16, 0.19, 0.08), M("#f4f4ee", 0.25), 16, 8)
    parent(jaw, jh); parent(jh, root)
    root.scale = (size,) * 3
    return {"root": root, "jaw": jh}

def chomp(p, f, on=1.0):
    p["jaw"].rotation_euler.y = -0.45 * on * max(0, math.sin(f * 0.6))

def white_sand_pile(loc):
    o = sph(loc, (0.0,) * 3, M("#fbf8ef", 0.8), 32, 16); return o

updates = []
if SEG == 0:
    # tropical beach: white sand, turquoise shallows, sky
    world_grad("#9fd6f5", "#2b8fe0", 0.7); sun((0.9, 0.2, 0.9), 2.6, "#fff4e0", 4)
    sand(col="#fbf6e6")
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 50, 0.12))
    sea = bpy.context.object; sea.data.materials.append(M("#18b8c4", 0.05, alpha=0.85))
    for x, y, s in [(-2.2, 1.0, 0.25), (1.8, 2.6, 0.3), (0.2, 0.4, 0.15)]:
        sph((x, y, sand_h(x, y) + 0.05), (s, s * 1.3, s * 0.5), M("#f0e6d0", 0.4), 16, 8)  # shells
    t_p = word_t("poop") or 2.0
    p = parrotfish(0.9); p["root"].location = (40, 0, 0)
    cam = camera((0, -4, 1.8), (0, 10, 0.9), 28)
    def upd(f):
        k = (f - F(t_p) + 14) / 32
        if 0 <= k <= 1:
            x = -3.2 + 6.4 * k; z = 0.2 + 3.0 * math.sin(k * math.pi)
            p["root"].location = (x, 13.0, z); p["root"].rotation_euler = (0, -math.cos(k * math.pi) * 0.9, 0)
        else:
            p["root"].location = (40, 0, 0)
        cam.location = (0.3 * math.sin(f * 0.02), -4 + f * 0.02, 1.8); look(cam, (0, 10, 1.2))
    updates.append(upd)
elif SEG in (1, 2, 3):
    fishes = reef_set(4)
    p = parrotfish(0.9)
    rk = rock((1.2, 0.6, sand_h(1.2, 0.6) + 0.4), (0.9, 0.8, 0.7), "#b9a898")
    algae = [sph((0.6 + random.uniform(-0.2, 0.2), 0.3 + random.uniform(-0.4, 0.4), sand_h(1.2, 0.6) + random.uniform(0.4, 0.9)),
                 (0.12, 0.12, 0.12), M("#4fbf3a", 0.6), 10, 6) for _ in range(8)]
    if SEG == 1:
        t_b = word_t("bites") or 2.5; t_m = word_t("Meet") or 0.2
        chips = [sph((0, 0, 0), (0.0,) * 3, M("#f0e6d8", 0.6), 8, 6) for _ in range(10)]
        cam = camera((-1.8, -4.4, 1.4), (0.0, 0.4, 0.8), 30)
        def upd(f):
            ka = ease((f - F(t_m)) / 30)
            x = -2.8 + 2.6 * ka
            bite = ease((f - F(t_b) + 4) / 8)
            lunge = 0.15 * max(0, math.sin(f * 0.6)) * bite
            p["root"].location = (x + lunge, 0.35, 0.85 + 0.05 * math.sin(f * 0.15)); p["root"].rotation_euler = (0, 0, 0.05 * math.sin(f * 0.5))
            chomp(p, f, 0.3 + 0.7 * bite)
            for i, a in enumerate(algae):
                kk = 1 - ease((f - F(t_b) - i * 4) / 8); a.scale = (0.12 * kk,) * 3
            for i, c in enumerate(chips):
                ph = ((f - F(t_b)) * 0.06 + i / 10) % 1 if f > F(t_b) else 0
                s = 0.05 * (1 - ph) * bite
                c.scale = (s,) * 3; c.location = (0.4 + 0.5 * ph * math.cos(i), 0.3 + 0.6 * ph * math.sin(i * 2), 0.8 + 0.3 * ph - 0.6 * ph * ph)
            fish_upd(fishes, f)
            cam.location = (-1.8 + f * 0.008, -4.4 + f * 0.006, 1.4); look(cam, (0.0, 0.4, 0.8))
        updates.append(upd)
    else:
        for a in algae: a.scale = (0, 0, 0)
        trail = [sph((0, 0, 0), (0.0,) * 3, M("#ffffff", 0.6, emit=0.3), 8, 6) for _ in range(26)]
        pile = white_sand_pile((-1.5, 0.8, sand_h(-1.5, 0.8)))
        if SEG == 2:
            t_g = word_t("grind") or 1.2; t_pp = word_t("poops") or 3.5
            grit = [sph((0, 0, 0), (0.0,) * 3, M("#ffffff", 0.5, emit=0.5), 8, 6) for _ in range(8)]
            cam = camera((0.4, -3.6, 1.4), (-0.3, 0.6, 0.9), 30)
            def upd(f):
                a = f * 0.012
                x = 0.6 - 2.6 * ease(f / 120)
                p["root"].location = (x, 0.6, 1.0 + 0.08 * math.sin(f * 0.2)); p["root"].rotation_euler = (0, 0, math.pi + 0.08 * math.sin(f * 0.6))
                chomp(p, f * 1.6, ease((f - F(t_g)) / 6) * (1 - ease((f - F(t_pp)) / 6)))
                # grinding sparkle inside throat
                for i, g in enumerate(grit):
                    on = ease((f - F(t_g)) / 6) * (1 - ease((f - F(t_pp)) / 6))
                    g.scale = (0.04 * on,) * 3
                    g.location = Vector(p["root"].location) + Vector((-0.35 + 0.1 * math.sin(f * 0.9 + i), 0.12 * math.cos(f * 1.1 + i * 2), 0.05 * math.sin(i)))
                kp = ease((f - F(t_pp)) / 6)
                for i, t in enumerate(trail):
                    ph = ((f * 0.03 + i / 26) % 1)
                    s = 0.06 * kp * (1 - 0.3 * ph)
                    tail = Vector(p["root"].location) + Vector((1.1 * 0.9, 0, -0.1))
                    t.scale = (s,) * 3; t.location = tail + Vector((0.2 * math.sin(i * 1.7) * ph, 0.15 * math.cos(i) * ph, -ph * (tail.z - 0.1)))
                kpile = ease((f - F(t_pp) - 10) / 40)
                pile.scale = (0.9 * kpile, 0.9 * kpile, 0.35 * kpile); pile.location = (x + 1.0, 0.6, sand_h(x + 1.0, 0.6))
                fish_upd(fishes, f)
                cam.location = (0.4 - f * 0.012, -3.6 + f * 0.004, 1.4); look(cam, (x + 0.3, 0.6, 0.8))
            updates.append(upd)
        else:
            t_h = word_t("hundreds") or 1.5
            pile.location = (0.0, 1.2, sand_h(0, 1.2) - 0.1)
            cam = camera((0.0, -6.0, 1.6), (0.0, 1.2, 1.0), 28)
            def upd(f):
                k = ease((f - F(t_h) + 6) / 50)
                pile.scale = (0.9 + 2.6 * k, 0.9 + 2.6 * k, 0.35 + 1.6 * k)
                a = f * 0.035
                p["root"].location = (2.2 * math.cos(a), 1.2 + 1.4 * math.sin(a), 2.0 + 1.6 * k)
                p["root"].rotation_euler = (0, 0, a + math.pi / 2)
                for i, t in enumerate(trail):
                    ph = ((f * 0.03 + i / 26) % 1)
                    tail = p["root"].matrix_world @ Vector((-1.1, 0, -0.1))
                    t.scale = (0.05 * (1 - ph),) * 3; t.location = tail + Vector((0, 0, -ph * 0.8))
                fish_upd(fishes, f)
                cam.location = (0.0, -6.0 - 2.0 * k, 1.6 + 1.0 * k); look(cam, (0.0, 1.2, 1.0 + 1.0 * k))
            updates.append(upd)
elif SEG == 4:
    world_grad("#020a1c", "#0b2a55", 0.5)
    ld = bpy.data.lights.new("moon", "SUN"); ld.energy = 0.9; ld.color = lin("#9fc3ff")
    mo = bpy.data.objects.new("moon", ld); sc.collection.objects.link(mo); mo.rotation_euler = (0.4, 0.2, 0.4)
    sand(col="#b9b2a0")
    for i, (x, y) in enumerate([(-2.6, 2.0), (2.4, 2.6), (-1.0, 3.8), (3.4, 0.6)]):
        g, _ = CORALS[i % 6]((0, 0, 0), random.choice(CORAL_COLS)); g.location = (x, y, sand_h(x, y) - 0.05)
    rk = rock((0.0, 0.8, sand_h(0, 0.8) + 0.2), (1.4, 1.0, 0.5), "#6e6a66")
    p = parrotfish(0.9); p["root"].location = (0, 0.4, 1.05)
    bub = sph((0, 0.4, 1.05), (0.0,) * 3, M("#cfe9ff", 0.05, emit=0.4, alpha=0.22), 48, 24)
    t_b = word_t("bubble") or 2.5; t_z = word_t("sleep") or 5.0
    zs = [sph((0, 0, 0), (0.0,) * 3, M("#ffffff", 0.3, emit=2.0), 8, 6) for _ in range(3)]
    cam = camera((0.8, -5.2, 1.9), (0, 0.4, 1.0), 30)
    def upd(f):
        p["root"].location = (0, 0.4, 1.05 + 0.04 * math.sin(f * 0.08))
        p["root"].rotation_euler = (0, 0, 0.03 * math.sin(f * 0.05))
        k = ease((f - F(t_b) + 6) / 30)
        bub.scale = (1.5 * k, 0.9 * k, 1.0 * k); bub.location = p["root"].location
        for i, z in enumerate(zs):
            ph = ((f - F(t_z)) * 0.02 + i / 3) % 1 if f > F(t_z) else 0
            s = 0.08 * math.sin(ph * math.pi)
            z.scale = (s,) * 3; z.location = (0.7 + 0.3 * ph, 0.4, 1.4 + 0.9 * ph)
        cam.location = (0.8 - f * 0.004, -5.2 + f * 0.006, 1.9); look(cam, (0, 0.4, 1.0))
    updates.append(upd)
else:
    p = parrotfish(0.5)
    def extra(f):
        a = f * 0.025
        p["root"].location = (2.5 * math.cos(a), 2.5 + 1.2 * math.sin(a), 1.6); p["root"].rotation_euler = (0, 0, a + math.pi / 2)
        chomp(p, f, 0.5)
    updates.append(cta_reef(extra))

render(updates)
