import sys, os, math
OUT = sys.argv[1]; sys.argv = [sys.argv[0], "spec.json"]
sys.path.insert(0, "/home/claude/unknown-uncovered/tools/v2"); os.chdir("/home/claude/work/043")
from PIL import Image, ImageDraw
import uu_story as US, uu_render as R
W, H = 1080, 1920; A = (240, 170, 50)
img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
V = US.mn_view(76.0, 26.0, 24.0); P, k = V; US.mn_map(img, V, "thumb")
d = ImageDraw.Draw(img)
L0 = P(78.5, 23.0); L1 = P(84.0, 18.5)
pts = [(L0[0] + (L1[0] - L0[0]) * u, L0[1] + (L1[1] - L0[1]) * u - 320 * math.sin(math.pi * u)) for u in [j / 40 * 0.62 for j in range(41)]]
d.line(pts, fill=(255, 190, 80, 255), width=12); US.glow_dot(img, pts[-1][0], pts[-1][1], 22, (255, 230, 140))
A_ = P(77.2, 28.6); B_ = P(73.05, 33.7); ex, ey = (A_[0] + B_[0]) / 2, (A_[1] + B_[1]) / 2 - 40
d.line([A_, B_], fill=A + (200,), width=6)
US.rect_a(img, (ex - 80, ey - 52, ex + 80, ey + 52), (250, 240, 220), 1.0, 8)
d.line([(ex - 80, ey - 52), (ex, ey + 8), (ex + 80, ey - 52)], fill=(150, 60, 50, 255), width=6)
US.glow_dot(img, B_[0], B_[1], 14, (232, 64, 70))
US.text_a(img, (B_[0] + 10, B_[1] - 50), "PAKISTAN", R.F("anton", 52), (230, 200, 190), 1.0, "mm", shadow=8)
US.rect_a(img, (40, 1280, W - 40, 1700), (5, 8, 10), 0.8, 26)
US.text_a(img, (W / 2, 1380), "मिसाइल टेस्ट से पहले", R.F("hindi", 96), (255, 255, 255), 1.0, "mm", shadow=12)
US.text_a(img, (W / 2, 1530), "पाकिस्तान को चिट्ठी?", R.F("hindi", 118), A, 1.0, "mm", shadow=12)
US.text_a(img, (W / 2, 1640), "THE SECRET RULEBOOK", R.F("anton", 52), (200, 220, 210), 1.0, "mm")
st = Image.new("RGBA", (440, 124), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
sd.rounded_rectangle([0, 0, 439, 123], 26, fill=(220, 40, 40, 255)); sd.text((220, 60), "गुप्त समझौता!", font=R.F("hindi", 70), fill=(255, 255, 255), anchor="mm")
st = st.rotate(-6, expand=True, resample=Image.BICUBIC); img.alpha_composite(st, (W - st.width - 40, 260))
logo = Image.open("/home/claude/unknown-uncovered/tools/v2/assets/logo_uu.png").convert("RGBA"); logo.thumbnail((110, 110)); img.alpha_composite(logo, (W - 150, 50))
img.convert("RGB").save(OUT, quality=88)
