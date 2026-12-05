# Captions, stickers, sound design and final encode for a @knot.earth Reel.
# Usage: python3 post.py VIDEO_DIR FRAMES_DIR OUT.mp4   (stickers come from VIDEO_DIR/fx.json)
import json, os, sys, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE, FR, OUTMP4 = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
FX = json.load(open(os.path.join(HERE, "fx.json")))
T = json.load(open(os.path.join(HERE, "timing.json")))
FPS = T["fps"]; SEGS = T["segs"]
NF = SEGS[-1]["f1"]
W, H = 1080, 1920
FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
f_cap = ImageFont.truetype(FONT, 92)
f_st = ImageFont.truetype(FONT, 64)
f_st_big = ImageFont.truetype(FONT, 120)
YEL = (255, 225, 26); WHITE = (255, 255, 255); BLACK = (0, 0, 0)

# ---- caption chunks (global seconds)
words = []
for s in SEGS:
    for a, b, w in s["words"]:
        words.append([s["t0"] + a, s["t0"] + b, w, s["i"]])
chunks = []; cur = []
for i, w in enumerate(words):
    cur.append(w)
    end_sent = w[2][-1] in ".,?!" or (i + 1 < len(words) and words[i + 1][3] != w[3])
    if len(cur) == 3 or end_sent or i == len(words) - 1:
        chunks.append(cur); cur = []
for i, c in enumerate(chunks):
    nxt = chunks[i + 1][0][0] if i + 1 < len(chunks) else T["total"]
    c_end = min(nxt, c[-1][1] + 0.6)
    chunks[i] = (c[0][0], c_end, c)

def word_global(seg, word):
    for a, b, w in SEGS[seg]["words"]:
        if w.lower().strip(".,%!?") == word.lower():
            return SEGS[seg]["t0"] + a
    raise KeyError(word)

def seg_end(i): return SEGS[i]["t0"] + SEGS[i]["frames"] / FPS
def resolve(spec, default_seg):
    if isinstance(spec, (int, float)): return float(spec)
    if spec == "segend": return seg_end(default_seg)
    if spec.startswith("segend:"): return seg_end(int(spec.split(":")[1]))
    if spec.startswith("segstart:"): return SEGS[int(spec.split(":")[1])]["t0"] + 0.1
    sg, w = spec.split(":", 1) if ":" in spec else (default_seg, spec)
    return word_global(int(sg), w)
STICKERS = []
for st in FX["stickers"]:
    a_ = resolve(st["start"], st["seg"]); b_ = resolve(st.get("end", "segend"), st["seg"])
    STICKERS.append((a_, b_, st["lines"], tuple(st.get("bg", [255, 79, 139])), tuple(st.get("fg", [255, 255, 255])), st.get("angle", -3), st.get("y", 340)))
STICKERS.append((SEGS[-1]["t0"] + 0.1, T["total"] + 1, ["FOLLOW", "@knot.earth"], (255, 225, 26), BLACK, -2, 380))

def draw_text_stroke(d, xy, text, font, fill, stroke=10):
    d.text(xy, text, font=font, fill=fill, stroke_width=stroke, stroke_fill=BLACK)

def sticker_img(lines, bg, fg):
    big, small = lines
    bw = f_st_big.getbbox(big); sw = f_st.getbbox(small)
    w = max(bw[2] - bw[0], sw[2] - sw[0]) + 90; h = (bw[3] - bw[1]) + (sw[3] - sw[1]) + 110
    im = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 18, w + 12, h + 18), 38, fill=(0, 0, 0, 140))  # shadow
    d.rounded_rectangle((6, 6, w + 6, h + 6), 38, fill=bg + (255,), outline=(0, 0, 0, 255), width=7)
    d.text(((w + 12 - (bw[2] - bw[0])) / 2 - bw[0], 30 - bw[1]), big, font=f_st_big, fill=fg)
    d.text(((w + 12 - (sw[2] - sw[0])) / 2 - sw[0], 30 + (bw[3] - bw[1]) + 30 - sw[1]), small, font=f_st, fill=fg)
    return im
def fit(im, maxw=W - 70):
    return im if im.width <= maxw else im.resize((maxw, int(im.height * maxw / im.width)), Image.LANCZOS)
ST_IMGS = [fit(sticker_img(s[2], s[3], s[4])) for s in STICKERS]

def overshoot(x):  # pop-in scale 0 -> 1.15 -> 1
    if x <= 0: return 0.0
    if x < 0.12: return 1.15 * x / 0.12
    if x < 0.22: return 1.15 - 0.15 * (x - 0.12) / 0.1
    return 1.0

def compose(fi):
    t = fi / FPS
    src = os.path.join(FR, f"f{fi:05d}.png")
    im = Image.open(src).convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    # stickers
    for (a, b, lines, bg, fg, ang, y), simg in zip(STICKERS, ST_IMGS):
        if a <= t < b:
            k = overshoot(t - a)
            wob = ang + 2 * math.sin(t * 3)
            sz = (max(1, int(simg.width * k)), max(1, int(simg.height * k)))
            s2 = simg.resize(sz, Image.LANCZOS).rotate(wob, expand=True, resample=Image.BICUBIC)
            im.alpha_composite(s2, (int(W / 2 - s2.width / 2), int(y - s2.height / 2)))
    # captions
    d = ImageDraw.Draw(im)
    for a, b, c in chunks:
        if a <= t < b:
            toks = [w[2].upper() for w in c]
            sp = 26
            widths = [f_cap.getbbox(x)[2] - f_cap.getbbox(x)[0] for x in toks]
            total = sum(widths) + sp * (len(toks) - 1)
            scale_lines = [list(range(len(toks)))]
            if total > W - 120:  # wrap into two lines
                scale_lines = [list(range(0, 2)), list(range(2, len(toks)))] if len(toks) > 2 else [[0], [1]]
            y = 1240
            pop = overshoot((t - a) * 1.6)
            for li, idxs in enumerate(scale_lines):
                lw = sum(widths[i] for i in idxs) + sp * (len(idxs) - 1)
                x = (W - lw) / 2
                for i in idxs:
                    active = c[i][0] <= t
                    col = YEL if (active and (i == len(c) - 1 or t < c[i + 1][0])) else WHITE
                    bb = f_cap.getbbox(toks[i])
                    draw_text_stroke(d, (x - bb[0], y + li * 112 - (1 - pop) * 30), toks[i], f_cap, col, 11)
                    x += widths[i] + sp
            break
    return im.convert("RGB")

# ---- audio
SR = 44100; DUR = NF / FPS + 0.2
def tone_pad():
    t = np.arange(int(SR * DUR)) / SR
    chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]  # Am F C G
    out = np.zeros_like(t)
    for ci in range(int(DUR / 4) + 1):
        notes = chords[ci % 4]
        s0 = ci * 4.0
        m = (t >= s0) & (t < s0 + 4.6)
        tt = t[m] - s0
        env = np.minimum(1, tt / 0.8) * np.minimum(1, np.maximum(0, (4.6 - tt) / 0.8))
        for n in notes:
            fq = 440 * 2 ** ((n - 69) / 12)
            out[m] += env * (np.sin(2 * np.pi * fq * tt) + 0.3 * np.sin(2 * np.pi * fq * 2 * tt + 0.3) + 0.5 * np.sin(2 * np.pi * fq / 2 * tt))
    # soft plucked arpeggio
    for k in range(int(DUR / 0.5)):
        s0 = k * 0.5; ch = chords[int(s0 / 4) % 4]; n = ch[k % 3] + 12
        fq = 440 * 2 ** ((n - 69) / 12); i0 = int(s0 * SR); L = int(0.45 * SR)
        tt = np.arange(L) / SR
        seg = np.sin(2 * np.pi * fq * tt) * np.exp(-tt * 7)
        out[i0:i0 + L] += 0.6 * seg[:len(out) - i0]
    return out / np.max(np.abs(out)) * 0.10
def whoosh(at, length=0.5, gain=0.25):
    n = int(length * SR); x = np.random.randn(n)
    # sweep-ish via moving average of varying width
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    y = np.convolve(x, np.ones(30) / 30, mode="same") * env
    return int(at * SR), y * gain / (np.max(np.abs(y)) + 1e-9)
def pop(at, gain=0.3):
    n = int(0.12 * SR); tt = np.arange(n) / SR
    f = 900 * np.exp(-tt * 25) + 200
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 30)
    return int(at * SR), y * gain
def boom(at, gain=0.55):
    n = int(1.4 * SR); tt = np.arange(n) / SR
    y = (np.sin(2 * np.pi * 45 * tt) * 0.8 + np.convolve(np.random.randn(n), np.ones(80) / 80, "same") * 3) * np.exp(-tt * 3)
    return int(at * SR), y * gain / np.max(np.abs(y))

def mix_audio(path):
    np.random.seed(3)
    buf = tone_pad()
    fx = []
    for s in SEGS[1:]:
        fx.append(whoosh(s["t0"] - 0.2))
    for p in FX.get("pops", []):
        t_ = resolve(p["at"], p.get("seg", 0))
        for k in range(p.get("n", 1)):
            fx.append(pop(t_ + k * 0.075, 0.22))
    for p in FX.get("booms", []):
        fx.append(boom(resolve(p["at"], p.get("seg", 0))))
    for st in STICKERS:
        fx.append(pop(st[0], 0.35))
    for i0, y in fx:
        i1 = min(len(buf), i0 + len(y)); buf[i0:i1] += y[:i1 - i0]
    buf = np.clip(buf, -1, 1)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((buf * 32767).astype(np.int16).tobytes())

if __name__ == "__main__":
    tmp = "/root/post_" + os.path.basename(HERE); os.makedirs(tmp, exist_ok=True)
    mix_audio(f"{tmp}/bed.wav")
    only = os.environ.get("ONLY")
    frames = [int(x) for x in only.split(",")] if only else range(NF)
    for fi in frames:
        compose(fi).save(f"{tmp}/c{fi:05d}.jpg", quality=93)
    if only: sys.exit(0)
    # voice: place each clip at its segment start
    inputs = ["-i", f"{tmp}/bed.wav"]; flt = []
    for s in SEGS:
        inputs += ["-i", os.path.join(HERE, "vo", f"l{s['i']}.mp3")]
        ms = int(s["audio_at"] * 1000)
        flt.append(f"[{s['i'] + 2}:a]adelay={ms}|{ms},volume=1.6[v{s['i']}]")
    flt.append("".join(f"[v{i}]" for i in range(6)) + "amix=inputs=6:normalize=0[vo]")
    flt.append("[1:a]volume=1.0[bg];[vo][bg]amix=inputs=2:normalize=0,alimiter=limit=0.95[a]")
    subprocess.run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{tmp}/c%05d.jpg", *inputs,
                    "-filter_complex", ";".join(flt), "-map", "0:v", "-map", "[a]",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-pix_fmt", "yuv420p", "-profile:v", "high",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", OUTMP4], check=True)
    print("wrote", OUTMP4)
