# Usage: python3 mktiming.py VIDEO_DIR  -> writes VIDEO_DIR/timing.json from vo/
import json, subprocess, sys, os
D = sys.argv[1]; FPS = 24; GAP = 0.25; LEAD = 0.15
w = json.load(open(f"{D}/vo/words.json"))
n = len(w); segs = []; t = 0
for i in range(n):
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f"{D}/vo/l{i}.mp3"]))
    lead = LEAD if i == 0 else 0; tail = 1.3 if i == n - 1 else GAP
    L = lead + d + tail; f0 = round(t * FPS); f1 = round((t + L) * FPS)
    segs.append({"i": i, "t0": t, "audio_at": t + lead, "f0": f0, "f1": f1, "frames": f1 - f0,
                 "words": [[a + lead, b + lead, x] for a, b, x in w[str(i)]]})
    t += L
json.dump({"fps": FPS, "segs": segs, "total": t}, open(f"{D}/timing.json", "w"), indent=1)
print(D, round(t, 1), "s", segs[-1]["f1"], "frames")
