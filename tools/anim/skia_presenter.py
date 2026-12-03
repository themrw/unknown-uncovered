# Cartoon presenter with Rhubarb lip-sync, drawn with Skia (anti-aliased vector), OpenMoji props (CC BY-SA 4.0).
import sys, json, math, subprocess, skia, numpy as np
W, H, FPS = 1080, 1920, 30
wav, cues_f, out = sys.argv[1], sys.argv[2], sys.argv[3]
cues = json.load(open(cues_f))["mouthCues"]; dur = cues[-1]["end"]
def mouth_at(t):
    for c in cues:
        if c["start"] <= t < c["end"]: return c["value"]
    return "X"
def svg_img(path, size):
    stream = skia.Stream.MakeFromFile(path); dom = skia.SVGDOM.MakeFromStream(stream)
    dom.setContainerSize(skia.Size(size, size)); surf = skia.Surface(size, size); c = surf.getCanvas(); dom.render(c); return surf.makeImageSnapshot()
props = [svg_img(f"openmoji/{n}.svg", 260) for n in ("1F680", "1F1EE-1F1F3", "1F4DC")]
P = lambda col: skia.Paint(Color=col, AntiAlias=True)
def ease_back(x):
    c1 = 1.70158; c3 = c1 + 1; x = min(max(x, 0), 1); return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
MOUTH = {  # (width, open height, roundness) per Rhubarb mouth shape
    "A": (70, 6, 0), "B": (110, 26, 0), "C": (120, 52, 0), "D": (130, 80, 0), "E": (90, 60, 1), "F": (60, 40, 1), "G": (100, 18, 0), "H": (110, 40, 0), "X": (80, 6, 0)}
proc = subprocess.Popen(["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", wav,
                         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", out], stdin=subprocess.PIPE)
surf = skia.Surface(W, H); c = surf.getCanvas()
for fi in range(int(dur * FPS) + 15):
    t = fi / FPS
    # background: gradient + soft parallax circles
    bg = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, H)], [0xFF0E2A47, 0xFF2E6FA8, 0xFFF4B26A]))
    c.drawRect(skia.Rect(0, 0, W, H), bg)
    for k in range(7):
        x = (k * 210 + t * (20 + k * 6)) % (W + 300) - 150; y = 300 + k * 190
        c.drawCircle(x, y, 90 + k * 10, P(skia.Color4f(1, 1, 1, 0.06).toColor()))
    # floor
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-50, 1500, W + 50, 2100), 80, 80), P(0xFF1F5C3A))
    # character
    bob = 8 * math.sin(t * 2.2); cx, cy = W / 2, 1050 + bob
    c.save(); c.translate(cx, cy); c.rotate(2.5 * math.sin(t * 1.3))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-230, 260, 230, 700), 120, 120), P(0xFFFF7A1A))       # body (kurta)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-40, 230, 40, 300), 20, 20), P(0xFFE8B07A))           # neck
    c.drawCircle(0, 0, 250, P(0xFFF1C18E))                                                          # head
    hair = skia.Path(); hair.addArc(skia.Rect(-255, -260, 255, 230), 190, 160); hair.close(); c.drawPath(hair, P(0xFF2B1B12))
    blink = 1.0 if (t % 3.2) > 0.12 else 0.1
    for sx in (-90, 90):
        c.drawOval(skia.Rect(sx - 38, -40 - 46 * blink, sx + 38, -40 + 46 * blink), P(0xFFFFFFFF))
        c.drawCircle(sx + 6 * math.sin(t * 0.7), -36, 20 * blink, P(0xFF1A1A1A))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(sx - 46, -120 - 6 * math.sin(t * 3), sx + 46, -104 - 6 * math.sin(t * 3)), 8, 8), P(0xFF2B1B12))
    c.drawCircle(-170, 60, 34, P(skia.Color4f(1, 0.45, 0.45, 0.35).toColor())); c.drawCircle(170, 60, 34, P(skia.Color4f(1, 0.45, 0.45, 0.35).toColor()))
    mw, mh, rnd = MOUTH[mouth_at(t)]
    r = skia.Rect(-mw / 2, 110 - mh / 2, mw / 2, 110 + mh / 2)
    c.drawRRect(skia.RRect.MakeRectXY(r, mw / 2 if rnd else 22, mh / 2 if rnd else 22), P(0xFF7A1F1F))
    if mh > 30: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-mw / 3, 110 + mh / 6, mw / 3, 110 + mh / 2 - 4), 14, 14), P(0xFFE86B6B))
    c.restore()
    # props pop in with overshoot
    for k, (img, at, x) in enumerate(zip(props, (0.5, 4.0, 8.0), (180, 900, 540))):
        s = ease_back((t - at) / 0.5)
        if s <= 0: continue
        c.save(); c.translate(x, 420 + 14 * math.sin(t * 2 + k)); c.scale(s, s); c.drawImage(img, -130, -130); c.restore()
    # title
    font = skia.Font(skia.Typeface("DejaVu Sans", skia.FontStyle.Bold()), 50)
    c.drawString("Skia + Rhubarb lip-sync demo", 90, 180, font, P(0xFFFFFFFF))
    c.drawString("Props: OpenMoji (CC BY-SA 4.0)", 90, 1860, skia.Font(skia.Typeface("DejaVu Sans"), 30), P(0xCCFFFFFF))
    arr = surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)
    proc.stdin.write(arr.tobytes())
proc.stdin.close(); proc.wait(); print("done", out)
