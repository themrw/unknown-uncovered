import sys, os
OUT = sys.argv[1]; sys.argv = [sys.argv[0], "spec.json"]
sys.path.insert(0, "/home/claude/unknown-uncovered/tools/v2"); os.chdir("/home/claude/work/041")
from PIL import Image, ImageDraw
import uu_story as US, uu_render as R
W, H = 1080, 1920
img = Image.new("RGBA", (W, H), (0, 0, 0, 255)); US.sj_stars(img, 1.0)
cx, cy, gr = W / 2, 980, 330
US.sj_globe(img, cx, cy, gr, 2.0)
lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); US.sj_draw_cloud(lay, cx, cy, gr, 9.0, spin=0.3); img.alpha_composite(lay)
A = (255, 196, 92)
def T(xy, s_, f, c, anc="mm", sh=14): US.text_a(img, xy, s_, f, c, 1.0, anc, shadow=sh)
T((W / 2, 250), "अंतरिक्ष में सबसे ज़्यादा", R.F("hindi", 92), (255, 255, 255))
T((W / 2, 385), "चीज़ें किसकी?", R.F("hindi", 128), A)
T((W / 2, 1450), "29,837", R.F("anton", 170), (255, 255, 255)); T((W / 2, 1565), "OBJECTS IN ORBIT · NASA DATA", R.F("anton", 52), (180, 210, 255))
st = Image.new("RGBA", (440, 124), (0, 0, 0, 0)); sd = ImageDraw.Draw(st)
sd.rounded_rectangle([0, 0, 439, 123], 26, fill=(220, 40, 40, 255)); sd.text((220, 60), "भारत कहाँ?", font=R.F("hindi", 76), fill=(255, 255, 255), anchor="mm")
st = st.rotate(-6, expand=True, resample=Image.BICUBIC); img.alpha_composite(st, (W - st.width - 40, 560))
logo = Image.open("/home/claude/unknown-uncovered/tools/v2/assets/logo_uu.png").convert("RGBA"); logo.thumbnail((110, 110)); img.alpha_composite(logo, (W - 150, 50))
img.convert("RGB").save(OUT, quality=88)
