import sys
sys.path.insert(0, "/home/claude/unknown-uncovered/tools/v2"); sys.argv = [sys.argv[0], "spec.json"] + sys.argv[1:]
import uu_render as R
from PIL import Image, ImageDraw, ImageEnhance
W, H = 1080, 1920; out = sys.argv[2]
bg = Image.open("media/044_lac/pangong_2.jpg").convert("RGB")
s = max(W / bg.width, H / bg.height); bg = bg.resize((int(bg.width * s), int(bg.height * s)), Image.LANCZOS)
bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width - W) // 2 + W, (bg.height - H) // 2 + H))
bg = ImageEnhance.Brightness(bg).enhance(0.6).convert("RGBA"); d = ImageDraw.Draw(bg)
sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
for y in range(H): sd.line([(0, y), (W, y)], fill=(5, 6, 10, int(200 * abs(y - H * 0.5) / (H * 0.5))))
bg.alpha_composite(sh); d = ImageDraw.Draw(bg)
def T(xy, s_, f, c):
    for dx, dy in ((5, 5), (3, 3)): d.text((xy[0] + dx, xy[1] + dy), s_, font=f, fill=(0, 0, 0), anchor="mm")
    d.text(xy, s_, font=f, fill=c, anchor="mm")
fi, fc = R.flag("IN", 170), R.flag("CN", 170)
bg.alpha_composite(fi, (170, 760)); bg.alpha_composite(fc, (W - 170 - fc.width, 760))
T((W / 2, 840), "VS", R.F("anton", 110), (255, 255, 255))
T((W / 2, 300), "45 साल बाद", R.F("hindi", 120), (255, 255, 255))
T((W / 2, 470), "सीमा पर चली", R.F("hindi", 120), (255, 196, 70))
T((W / 2, 625), "गोली!", R.F("hindi", 150), (255, 80, 70))
T((W / 2, 1120), "1975 → 2020", R.F("anton", 150), (255, 255, 255))
T((W / 2, 1245), "FIRST SHOTS IN 45 YEARS", R.F("anton", 64), (255, 196, 70))
st = Image.new("RGBA", (520, 130), (0, 0, 0, 0)); s2 = ImageDraw.Draw(st)
s2.rounded_rectangle([0, 0, 519, 129], 28, fill=(220, 40, 40, 255)); s2.text((260, 64), "किसने चलाई?", font=R.F("hindi", 78), fill=(255, 255, 255), anchor="mm")
st = st.rotate(-6, expand=True, resample=Image.BICUBIC); bg.alpha_composite(st, (W // 2 - st.width // 2, 1340))
logo = R.LOGO.resize((110, 110), Image.LANCZOS); bg.alpha_composite(logo, (W - 150, 50))
bg.convert("RGB").save(out, quality=88)
