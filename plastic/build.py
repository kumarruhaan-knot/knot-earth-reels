# "What would happen if a plastic bag landed on a coral reef?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
from lib import _fin

def bag():
    m = M("#f4f6f8", 0.25, alpha=0.45)
    b = sph((0, 0, 0), (0.8, 0.5, 1.0), m, 32, 16); bumpy(b, 0.22, 1.6)
    parts = [b]
    for s in (1, -1):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.22, minor_radius=0.04, location=(0.3 * s, 0, 1.05), rotation=(math.pi / 2, 0, 0))
        parts.append(_fin(bpy.context.object, m))
    return group(parts, (0, 0, 0))

def bottle(col):
    return group([cyl((0, 0, 0), 0.16, 0.6, M(col, 0.1, alpha=0.6), verts=16),
                  cyl((0, 0, 0.38), 0.07, 0.16, M(col, 0.1, alpha=0.6), verts=12),
                  cyl((0, 0, 0.48), 0.08, 0.06, M("#2f7bff", 0.4), verts=12)], (0, 0, 0))
def straw(col):
    return group([cyl((0, 0, 0), 0.03, 0.9, M(col, 0.3), verts=8)], (0, 0, 0))

DARK = M("#7a5a63", 0.7); WHITE_CORAL = M("#f3f1ea", 0.7)
updates = []

if SEG == 0:
    corals, bubbles = build_reef(); fishes = reef_fish(8)
    bg = bag()
    cam = camera((0, -8.0, 1.4), (0, 2, 2.6), 30)
    def upd(f):
        k = f / NF
        bg.location = (0.4 * math.sin(f * 0.05), 1.5, 7.2 - 3.2 * k)
        bg.rotation_euler = (0.3 * math.sin(f * 0.07), 0.25 * math.sin(f * 0.05), f * 0.01)
        bg.scale = (1, 1, 1 + 0.08 * math.sin(f * 0.15))
        fish_upd(fishes, f); bubbles_at(bubbles, f)
        cam.location = (0, -8.0 + f * 0.01, 1.4); look(cam, (0, 2, 2.6 + 0.6 * math.sin(k * 1.5)))
    updates.append(upd)

elif SEG in (1, 2):
    world_grad("#06304f", "#33c4e0", 0.9); sn = sun((0.35, 0.15, 0.4), 3.2, "#f3fbff", 15); sand()
    random.seed(11)
    cor, _ = c_branch((0, 0, 0), "#ff5fa2", h=1.6); cor.scale = (1.4,) * 3
    for i, (x, y) in enumerate([(-2.8, 1.5), (2.6, 2.0), (-1.5, 3.5), (1.8, 4.0), (3.2, 0.0), (-3.3, -0.4)]):
        g, _ = CORALS[(i + 1) % 6]((0, 0, 0), random.choice(CORAL_COLS)); g.location = (x, y, -0.05); g.scale = (0.9,) * 3
    bg = bag(); fishes = reef_fish(5, cy=3)
    if SEG == 1:
        t_wrap = word_t("wraps") or 1.0; t_light = word_t("light") or 2.6
        cam = camera((0.8, -8.2, 2.6), (0, 0, 1.4), 30)
        st = {"d": False}
        def upd(f):
            k = ease(f / F(t_wrap + 0.6))
            w = ease((f - F(t_wrap)) / 20)
            bg.location = (0.5 * (1 - k), 0.0, 4.5 - 3.0 * k)
            bg.rotation_euler = (0.2 * (1 - w) * math.sin(f * 0.07), 0, f * 0.004)
            wob = 1 + 0.05 * math.sin(f * 0.2)
            bg.scale = (1 + 0.9 * w * wob, 1 + 1.6 * w * wob, 1 + 0.4 * w)
            if f >= F(t_light) and not st["d"]:
                set_mat(cor, DARK); st["d"] = True
            sn.data.energy = 3.2 - 1.2 * ease((f - F(t_light)) / 15)
            fish_upd(fishes, f)
            cam.location = (0.8, -8.2 + f * 0.012, 2.6); look(cam, (0, 0, 1.4))
        updates.append(upd)
    else:
        set_mat(cor, DARK)
        bg.location = (0, 0, 1.5); bg.scale = (1.9, 2.6, 1.4)
        germs = [germ(random.choice(["#7ee04a", "#b6f03a", "#4ad08a"])) for _ in range(9)]
        gp = [(random.uniform(0, 6.28), random.uniform(2.5, 4), random.uniform(0.4, 2.4)) for _ in germs]
        t_g = word_t("germs") or 2.0
        cam = camera((1.8, -6.6, 2.4), (0, 0, 1.3), 30)
        def upd(f):
            bg.scale = (1.9 + 0.05 * math.sin(f * 0.2), 2.6, 1.4)
            for o, (a, r, z) in zip(germs, gp):
                k = ease((f - F(t_g) + 10) / 40)
                rr = r * (1 - 0.8 * k)
                o.location = (rr * math.cos(a + f * 0.03), rr * math.sin(a + f * 0.03), z + 0.1 * math.sin(f * 0.3 + a))
                o.rotation_euler = (0, 0, f * 0.1 + a)
                o.scale = (0.9 * min(1, max(0, (f - F(t_g) + 25) / 8)),) * 3
            fish_upd(fishes, f)
            cam.location = (1.8 - f * 0.004, -6.6 + f * 0.006, 2.4); look(cam, (0, 0, 1.3))
        updates.append(upd)

elif SEG == 3:
    world_grad("#06304f", "#33c4e0", 0.9); sun((0.35, 0.15, 0.4), 3.2, "#f3fbff", 15); sand()
    random.seed(11)
    a_, _ = c_branch((0, 0, 0), "#ff5fa2", h=1.6); a_.location = (-1.6, 0.6, 0); a_.scale = (1.1,) * 3
    random.seed(11)
    b_, _ = c_branch((0, 0, 0), "#ff5fa2", h=1.6); b_.location = (1.6, 0.6, 0); b_.scale = (1.1,) * 3
    bg = bag(); bg.location = (1.6, 0.6, 1.2); bg.scale = (1.5, 2.0, 1.15)
    t_89 = word_t("eighty-nine") or 3.0
    cam = camera((0, -9.0, 2.3), (0, 0.6, 1.1), 30)
    st = {"w": False}
    def upd(f):
        if f >= F(t_89) + 4 and not st["w"]:
            set_mat(b_, WHITE_CORAL); st["w"] = True
        bg.scale = (1.5 + 0.04 * math.sin(f * 0.2), 2.0, 1.15)
        cam.location = (0.3 * math.sin(f * 0.02), -9.0 + f * 0.005, 2.3); look(cam, (0, 0.6, 1.1))
    updates.append(upd)

elif SEG == 4:
    corals, bubbles = build_reef(); fishes = reef_fish(5)
    junk = []
    for i in range(36):
        kind = i % 3
        o = bag() if kind == 0 else bottle(random.choice(["#bfe9ff", "#d6ffd9", "#ffffff"])) if kind == 1 else straw(random.choice(["#ff3d6e", "#2fa8ff", "#ffd21f"]))
        o.scale = (0.45 if kind == 0 else 1.0,) * 3
        p = Vector((random.uniform(-5, 5), random.uniform(-0.5, 7), random.uniform(0.2, 1.4)))
        junk.append((o, p, random.uniform(0, 6), random.uniform(0, 1), 0.45 if kind == 0 else 1.0))
    t_bil = word_t("billion") or 1.0
    cam = camera((0, -7.0, 3.0), (0, 2.0, 0.8), 28)
    def upd(f):
        for o, p, ph, delay, base in junk:
            o.location = p + Vector((0.15 * math.sin(f * 0.04 + ph), 0, 0.08 * math.sin(f * 0.06 + ph)))
            o.rotation_euler = (0.6 * math.sin(ph), 1.2 * math.cos(ph) + 0.1 * math.sin(f * 0.05), ph)
            s = min(1.0, max(0.0, (f - F(t_bil) + 12 - delay * 20) / 5))
            o.scale = (base * s,) * 3
        fish_upd(fishes, f); bubbles_at(bubbles, f)
        cam.location = (0, -7.0 - f * 0.014, 3.0 + f * 0.008); look(cam, (0, 2.0, 0.8))
    updates.append(upd)

else:
    updates.append(cta_reef())

render(updates)
