# "What would happen if a moray eel bit you?"
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lib import *

N_SEG = 22
def moray(col="#5f8f2e", spot="#d6e05a"):
    """Moray head (pointing +X) with hinged lower jaw, teeth, plus a hidden pharyngeal jaw.
    The body is a chain of spheres placed each frame by body_at()."""
    m = M(col, 0.45, coat=0.3)
    head = sph((0, 0, 0), (0.62, 0.32, 0.34), m, 32, 16)
    upper = sph((0.45, 0, 0.05), (0.42, 0.24, 0.12), m, 24, 12)
    parts = [head, upper]
    for s in (1, -1):
        parts.append(sph((0.32, 0.2 * s, 0.2), (0.07,) * 3, M("#f0e8a0", 0.2), 10, 6))
        parts.append(sph((0.36, 0.25 * s, 0.21), (0.035,) * 3, M(BLACK, 0.1), 8, 6))
    for i in range(5):
        parts.append(cone((0.75 - i * 0.1, 0.13, -0.06), 0.025, 0, 0.09, M(WHITE, 0.3), rot=(math.pi, 0, 0), verts=5))
        parts.append(cone((0.75 - i * 0.1, -0.13, -0.06), 0.025, 0, 0.09, M(WHITE, 0.3), rot=(math.pi, 0, 0), verts=5))
    root = group(parts, (0, 0, 0))
    jh = empty((0.05, 0, -0.08)); jaw = sph((0.45, 0, -0.12), (0.42, 0.22, 0.08), m, 24, 12); parent(jaw, jh); parent(jh, root)
    inner = sph((0.3, 0, -0.03), (0.4, 0.2, 0.06), M("#7a2030", 0.6), 16, 8); parent(inner, root)
    ph = empty((0.0, 0, 0.0))
    pj = [sph((0.0, 0, 0.0), (0.24, 0.13, 0.07), M("#ffb3c0", 0.4, emit=2.0), 16, 8)]
    for i in range(3):
        pj.append(cone((0.1 - i * 0.06, 0.05, -0.04), 0.015, 0, 0.06, M(WHITE, 0.3), rot=(math.pi, 0, 0), verts=5))
        pj.append(cone((0.1 - i * 0.06, -0.05, -0.04), 0.015, 0, 0.06, M(WHITE, 0.3), rot=(math.pi, 0, 0), verts=5))
    for p in pj: parent(p, ph)
    parent(ph, root)
    body = []
    for i in range(N_SEG):
        r = 0.3 * (1 - i / (N_SEG * 1.3))
        b = sph((0, 0, 0), (0.28, r, r * 1.05), M(col if i % 3 else spot, 0.45, coat=0.3), 16, 8); body.append(b)
    return {"root": root, "jaw": jh, "ph": ph, "body": body}

def body_at(e, f, path):
    """path(s) -> (Vector pos, heading) for s in [0,1] where s=0 is the head."""
    for i, b in enumerate(e["body"]):
        p, a = path((i + 1) / N_SEG, f); b.location = p; b.rotation_euler = (0, 0, a)
    p, a = path(0, f); e["root"].location = p; e["root"].rotation_euler = (0, 0, a)

def cave():
    parts = []
    for i in range(9):
        a = i / 8 * math.pi
        parts.append(rock((-0.6, math.cos(a) * 1.0, 0.1 + math.sin(a) * 0.9), (0.7, 0.55, 0.5), "#6c6157"))
    parts.append(sph((-1.0, 0, 0.55), (0.6, 0.85, 0.7), M("#0a0f14", 1.0), 16, 8))
    return parts

def mouth(e, f, rate=0.18, amp=0.35, base=0.05):
    e["jaw"].rotation_euler.y = -(base + amp * (0.5 + 0.5 * math.sin(f * rate)))

def tail_in_cave(head_x, z=0.6):
    def path(s, f):
        x = head_x - s * 3.2; y = 0.12 * math.sin(s * 8 + f * 0.15) * s
        return Vector((x, y, z)), 0.15 * math.cos(s * 8 + f * 0.15)
    return path

updates = []
fishes = reef_set(5, spots=[(-3.4, 3.5), (3.2, 3.0), (-1.8, 5.0), (2.0, 5.5), (4.5, 1.0), (-4.5, 0.5)])
cave()
e = moray()
e["ph"].location = (-0.3, 0, 0)
if SEG == 0:
    t_b = word_t("bit") or 1.8
    ar, hand, fingers = arm(sleeve="#ff7a1a"); ar.rotation_euler.z = math.pi
    cam = camera((2.8, -3.0, 1.3), (0.6, 0, 0.6), 30)
    def upd(f):
        k = ease(f / (F(t_b) - 2)); lunge = ease((f - F(t_b) + 3) / 3) * (1 - ease((f - F(t_b) - 6) / 10))
        ar.location = (3.6 - 0.9 * k + 0.8 * ease((f - F(t_b) - 1) / 4), 0, 0.65)
        body_at(e, f, tail_in_cave(-0.1 + 0.6 * k + 0.4 * lunge))
        e["jaw"].rotation_euler.y = -0.5 * k * (1 - lunge) - 0.05
        fish_upd(fishes, f)
        cam.location = (2.8 - f * 0.004, -3.0 + f * 0.004, 1.3); look(cam, (0.6, 0, 0.6))
    updates.append(upd)
elif SEG == 1:
    t_c = word_t("cornered") or 4.0
    hu, hp = human("#ff7a1a", mask=True, size=1.1)
    cam = camera((3.4, -4.8, 2.0), (0.6, 0, 0.9), 30)
    def upd(f):
        back = ease((f - F(t_c) + 10) / 20)
        hu.location = (3.4 - 0.6 * back, 0.6, 1.3 + 0.1 * math.sin(f * 0.07)); hu.rotation_euler = (1.3, 0, math.pi / 2 + 0.4)
        body_at(e, f, tail_in_cave(0.5 - 0.5 * back))
        mouth(e, f)
        fish_upd(fishes, f)
        cam.location = (3.4 - f * 0.004, -4.8 + f * 0.006, 2.0); look(cam, (0.8, 0, 0.9))
    updates.append(upd)
elif SEG == 2:
    t_j = word_t("jaws") or 2.0
    cam = camera((2.3, -0.5, 0.8), (0.4, 0, 0.55), 34)
    def upd(f):
        body_at(e, f, tail_in_cave(0.4))
        e["jaw"].rotation_euler.y = -0.55
        k = ease((f - F(t_j) + 4) / 10)
        e["ph"].location = (-0.3 + 0.8 * k, 0, -0.02)
        e["ph"].scale = (1 + 0.15 * k * (0.5 + 0.5 * math.sin(f * 0.4)),) * 3
        fish_upd(fishes, f)
        cam.location = (2.3 - f * 0.003, -0.5, 0.8); look(cam, (0.4, 0, 0.55))
    updates.append(upd)
elif SEG == 3:
    t_sh = word_t("shoot") or 2.5
    prey = fish("#ffd21f", 0.3)
    cam = camera((1.8, -3.2, 1.2), (0.9, 0, 0.6), 32)
    def upd(f):
        lunge = ease((f - F(t_sh) + 8) / 4) - 0.7 * ease((f - F(t_sh) - 10) / 20)
        body_at(e, f, tail_in_cave(0.3 + 0.8 * lunge))
        open_ = ease((f - F(t_sh) + 10) / 4) * (1 - ease((f - F(t_sh) - 1) / 3))
        e["jaw"].rotation_euler.y = -0.05 - 0.6 * open_
        pk = ease((f - F(t_sh) - 1) / 3) * (1 - ease((f - F(t_sh) - 6) / 4))
        e["ph"].location = (-0.3 + 1.1 * pk, 0, -0.02)
        caught = f > F(t_sh) + 2
        if not caught:
            prey.location = (2.2 + 0.4 * math.sin(f * 0.05), 0.1, 0.65); prey.rotation_euler = (0, 0, math.pi + 0.3 * math.sin(f * 0.3))
        else:
            prey.scale = (0, 0, 0)
        fish_upd(fishes, f)
        cam.location = (1.8 - f * 0.002, -3.2 + f * 0.003, 1.2); look(cam, (0.9, 0, 0.6))
    updates.append(upd)
elif SEG == 4:
    cam = camera((2.6, -2.4, 1.2), (0.4, 0, 0.6), 32)
    def upd(f):
        body_at(e, f, tail_in_cave(0.35))
        mouth(e, f, 0.12, 0.4)
        fish_upd(fishes, f)
        cam.location = (2.6 - f * 0.004, -2.4 + f * 0.003, 1.2); look(cam, (0.4, 0, 0.6))
    updates.append(upd)
else:
    for o in list(sc.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    e2 = moray()
    def upd2(f):
        def path(s, f_):
            return Vector((2.4 - s * 2.0, -1.0 + 0.1 * math.sin(s * 8 + f_ * 0.15), sand_h(2, -1) + 0.3)), 0.15 * math.cos(s * 8 + f_ * 0.15) + 0.4
        body_at(e2, f, path); mouth(e2, f, 0.12, 0.3)
    updates.append(cta_reef(upd2))

render(updates)
