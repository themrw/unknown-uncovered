import sys, os, math
OUT = sys.argv[1]; sys.argv = [sys.argv[0], "spec.json"]
sys.path.insert(0, "/home/claude/unknown-uncovered/tools/v2"); os.chdir("/home/claude/work/042")
from PIL import Image, ImageDraw, ImageFilter
import uu_story as US, uu_render as R
W, H = 1080, 1920; C1, C2, A = (80, 220, 255), (170, 110, 255), (255, 160, 60)
img = Image.new("RGBA", (W, H), (0, 0, 0, 255)); US.ai_bg(img, 1.3, 0.8)
cx, cy, S = W / 2, 930, 360
# circuit traces radiating from the chip
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
for side in range(4):
    for j in range(7):
        o = -S / 2 + S * (j + 0.5) / 7
        if side == 0: p = [(cx + o, cy - S / 2), (cx + o, cy - S / 2 - 90 - 30 * (j % 3)), (cx + o * 2.1, cy - S / 2 - 200 - 30 * (j % 3))]
        if side == 1: p = [(cx + o, cy + S / 2), (cx + o, cy + S / 2 + 90 + 30 * (j % 3)), (cx + o * 2.1, cy + S / 2 + 200 + 30 * (j % 3))]
        if side == 2: p = [(cx - S / 2, cy + o), (cx - S / 2 - 80 - 25 * (j % 3), cy + o), (cx - S / 2 - 170 - 25 * (j % 3), cy + o * 1.9)]
        if side == 3: p = [(cx + S / 2, cy + o), (cx + S / 2 + 80 + 25 * (j % 3), cy + o), (cx + S / 2 + 170 + 25 * (j % 3), cy + o * 1.9)]
        col = C1 if (j + side) % 2 else C2
        d.line(p, fill=col + (220,), width=5); x, y = p[-1]; d.ellipse([x - 11, y - 11, x + 11, y + 11], fill=col + (255,))
glow = lay.filter(ImageFilter.GaussianBlur(10)); img.alpha_composite(glow); img.alpha_composite(lay)
# chip
g2 = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g2).rounded_rectangle([cx - S / 2 - 30, cy - S / 2 - 30, cx + S / 2 + 30, cy + S / 2 + 30], 50, fill=C1 + (150,))
img.alpha_composite(g2.filter(ImageFilter.GaussianBlur(45)))
d = ImageDraw.Draw(img)
d.rounded_rectangle([cx - S / 2, cy - S / 2, cx + S / 2, cy + S / 2], 44, fill=(14, 18, 44, 255), outline=C1 + (255,), width=8)
d.rounded_rectangle([cx - S / 2 + 40, cy - S / 2 + 40, cx + S / 2 - 40, cy + S / 2 - 40], 30, outline=C2 + (200,), width=4)
US.text_a(img, (cx, cy - 10), "AI", R.F("anton", 230), (235, 250, 255), 1.0, "mm", shadow=20)
def T(xy, s_, f, c, anc="mm", sh=14): US.text_a(img, xy, s_, f, c, 1.0, anc, shadow=sh)
T((W / 2, 230), "AI की रेस में", R.F("hindi", 112), (255, 255, 255))
T((W / 2, 370), "भारत कहाँ?", R.F("hindi", 150), A)
US._ai_box(img, (240, 1370, W - 240, 1560), 1.0, A)
T((W / 2, 1465), "#?", R.F("anton", 170), A)
T((W / 2, 1640), "71 देशों की रैंकिंग", R.F("hindi", 70), (200, 230, 255))
st = Image.new("RGBA", (420, 124), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
sd.rounded_rectangle([0, 0, 419, 123], 26, fill=(220, 40, 40, 255)); sd.text((210, 60), "बड़ा ट्विस्ट!", font=R.F("hindi", 70), fill=(255, 255, 255), anchor="mm")
st = st.rotate(-6, expand=True, resample=Image.BICUBIC); img.alpha_composite(st, (W - st.width - 30, 520))
logo = Image.open("/home/claude/unknown-uncovered/tools/v2/assets/logo_uu.png").convert("RGBA"); logo.thumbnail((110, 110)); img.alpha_composite(logo, (W - 150, 50))
img.convert("RGB").save(OUT, quality=88)
