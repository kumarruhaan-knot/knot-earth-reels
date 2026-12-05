# "What would happen if a crown-of-thorns starfish crawled onto your reef?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *
from lib import _fin

def cots_star(size=1.0):
    """Crown-of-thorns starfish: disc + 14 arms, all covered in spines. Arms are sub-groups for wiggling."""
    body = M("#9c2f5e", 0.5); spine = M("#ff6a3d", 0.4, emit=0.15)
    disc = sph((0, 0, 0.12), (0.62, 0.62, 0.2), body, 32, 16)
    parts = [disc]
    for i in range(18):
        a = random.uniform(0, 6.28); r = random.uniform(0, 0.5)
        p = Vector((r * math.cos(a), r * math.sin(a), 0.22))
        c = cone(tuple(p + Vector((0, 0, 0.1))), 0.035, 0.0, 0.24, spine, verts=6); point_dir(c, (p.x * 0.6, p.y * 0.6, 1)); parts.append(c)
    root = group(parts, (0, 0, 0))
    arms = []
    for i in range(14):
        a = i / 14 * 6.28
        d = Vector((math.cos(a), math.sin(a), -0.05)).normalized()
        arm = cone((0, 0, 0), 0.2, 0.05, 1.0, body, verts=12); arm.location = d * 1.0; point_dir(arm, d)
        ap = [arm]
        for k in range(6):
            p = d * (0.6 + k * 0.13) + Vector((0, 0, 0.12))
            sd = (d * 0.3 + Vector((0, 0, 1))).normalized()
            c = cone(tuple(p + sd * 0.1), 0.03, 0.0, 0.2, spine, verts=6); point_dir(c, sd); ap.append(c)
        g = group(ap, (0, 0, 0.1)); g["a"] = a; arms.append(g)
        parent(g, root)
    root.scale = (size,) * 3
    return root, arms

def wiggle(arms, f, amp=0.12, spd=0.25):
    for k, g in enumerate(arms):
        g.rotation_euler = (amp * math.sin(f * spd + k * 0.9) * math.sin(g["a"]), -amp * math.sin(f * spd + k * 0.9) * math.cos(g["a"]), 0)

def stomach():
    o = sph((0, 0, 0), (1.0, 1.0, 0.35), M("#d8e86a", 0.15, emit=0.15, alpha=0.85), 48, 24); bumpy(o, 0.12, 1.8)
    return group([o], (0, 0, 0))

WHITE_CORAL = M("#f3f1ea", 0.7)
updates = []

if SEG == 0:
    corals, bubbles = build_reef(); fishes = reef_fish(8)
    star, arms = cots_star(0.55)
    cam = camera((0, -8.5, 2.4), (0, 1.5, 0.8), 30)
    def upd(f):
        k = f / NF
        star.location = (-4.5 + 4.0 * k, 0.2 + 0.6 * k, 0.05); star.rotation_euler.z = f * 0.01
        wiggle(arms, f)
        fish_upd(fishes, f); bubbles_at(bubbles, f)
        cam.location = (0, -8.5 + f * 0.02, 2.4); look(cam, (-1.5 + 1.5 * k, 1.5, 0.6))
    updates.append(upd)

elif SEG in (1, 2, 3):
    world_grad("#06304f", "#33c4e0", 0.9); sun((0.35, 0.15, 0.4), 3.2, "#f3fbff", 15); sand()
    tbl, _ = c_table((0, 0, 0), "#ff7a3d"); tbl.scale = (1.7,) * 3
    for i, (x, y) in enumerate([(-2.8, 1.5), (2.6, 2.0), (-1.5, 3.5), (1.8, 4.0), (3.5, 0.2), (-3.6, -0.2)]):
        g, _ = CORALS[i % 6]((0, 0, 0), random.choice(CORAL_COLS)); g.location = (x, y, -0.05); g.scale = (0.9,) * 3
    star, arms = cots_star(0.75)
    top = 1.7 * 1.02 + 0.12
    fishes = reef_fish(5, cy=3)
    if SEG == 1:
        cam = camera((2.8, -5.0, 1.6), (0, 0, 1.1), 32)
        t_ven = word_t("venomous") or 2.5
        def upd(f):
            k = ease(f / (NF * 0.75))
            # crawl up the stalk side and onto the table top
            if k < 0.5:
                star.location = (-2.8 + 1.0 * k * 2, -0.4, 0.05)
            else:
                kk = (k - 0.5) * 2
                star.location = (-1.8 + 1.8 * kk, -0.4 + 0.4 * kk, 0.05 + (top - 0.05) * ease(kk))
            star.rotation_euler = (0, 0, f * 0.008)
            wiggle(arms, f, 0.15)
            fish_upd(fishes, f)
            zoom = ease((f - F(t_ven)) / 20)
            cam.location = (2.8 - 0.9 * zoom, -5.0 + 1.6 * zoom, 1.6 + 0.6 * zoom); look(cam, (star.location.x * 0.5, star.location.y * 0.5, 1.2 + 0.4 * zoom))
        updates.append(upd)
    elif SEG == 2:
        stm = stomach(); t_st = word_t("stomach") or 1.5
        cam = camera((2.4, -3.4, 2.9), (0, 0, 1.8), 30)
        def upd(f):
            star.location = (0, 0, top + 0.05 * math.sin(f * 0.2)); star.rotation_euler.z = 0.3
            wiggle(arms, f, 0.06, 0.15)
            s = ease((f - F(t_st) + 4) / 30)
            pulse = 1 + 0.05 * math.sin(f * 0.5)
            stm.location = (0, 0, top - 0.02); stm.scale = (0.001 + 1.55 * s * pulse, 0.001 + 1.35 * s * pulse, 0.001 + s)
            fish_upd(fishes, f)
            cam.location = (2.4 - f * 0.003, -3.4 + f * 0.004, 2.9); look(cam, (0, 0, 1.8))
        updates.append(upd)
    else:
        stm = stomach(); t_wh = word_t("white") or 2.5; t_dig = word_t("digests") or 0.5
        cam = camera((3.4, -4.6, 3.0), (0, 0, 1.4), 30)
        state = {"white": False}
        def upd(f):
            s = 1 - ease((f - F(t_dig) - 8) / 25)
            stm.location = (0, 0, top - 0.02); stm.scale = (0.001 + 1.55 * s, 0.001 + 1.35 * s, 0.001 + s)
            lift = ease((f - F(t_wh) + 14) / 30)
            star.location = (-2.6 * lift, 0.6 * lift, top + 0.4 * math.sin(lift * math.pi) - (top - 0.05) * max(0, lift - 0.5) * 2)
            wiggle(arms, f, 0.12)
            if f >= F(t_wh) - 10 and not state["white"]:
                set_mat(tbl, WHITE_CORAL); state["white"] = True
            fish_upd(fishes, f)
            cam.location = (3.4, -4.6 + f * 0.006, 3.0); look(cam, (-0.4 * lift, 0, 1.4))
        updates.append(upd)

elif SEG == 4:
    corals, bubbles = build_reef(); fishes = reef_fish(6)
    stars = []
    t_out = word_t("outbreak") or 4.0
    for i, c in enumerate(corals):
        st, arms = cots_star(0.32)
        p = c["g"].location
        stars.append((st, arms, Vector((p.x, p.y, 1.25)), 0 if i < 2 else F(t_out) - 6 + i * 1.5, c))
    cam = camera((0, -9.5, 4.6), (0, 2.5, 0.6), 28)
    def upd(f):
        for st, arms, p, fa, c in stars:
            sc_ = 0.32 * min(1.0, max(0.0, (f - fa) / 6)) if f >= fa else 0.0
            st.scale = (sc_,) * 3; st.location = p + Vector((0.2 * math.sin(f * 0.05), 0, 0))
            wiggle(arms, f, 0.12)
            if f >= fa + 18 and not c.get("w"):
                set_mat(c["g"], WHITE_CORAL); c["w"] = True
        fish_upd(fishes, f); bubbles_at(bubbles, f)
        cam.location = (0, -9.5 - f * 0.01, 4.6 + f * 0.006); look(cam, (0, 2.5, 0.6))
    updates.append(upd)

else:
    updates.append(cta_reef())

render(updates)
