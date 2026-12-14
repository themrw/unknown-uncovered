import numpy as np, math
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
A="/home/claude/unknown-uncovered/tools/v2/assets/"; W,H=1080,1920
def F(n,s): return ImageFont.truetype(A+n,s,layout_engine=ImageFont.Layout.RAQM)
bg=Image.open("media/050_arms/drone_0.jpg").convert("RGB"); s=max(W/bg.width,H/bg.height)*1.1; bg=bg.resize((int(bg.width*s)+1,int(bg.height*s)+1),Image.LANCZOS)
bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H)); bg=ImageEnhance.Brightness(ImageEnhance.Color(bg).enhance(0.3)).enhance(0.35)
img=bg.convert("RGBA")
# tricolor glow rays from center
rays=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(rays); cx,cy=W/2,1000
for k in range(24):
    a=k*2*math.pi/24; col=[(255,153,51),(255,255,255),(19,136,8)][k%3]
    d.polygon([(cx,cy),(cx+1600*math.cos(a-0.06),cy+1600*math.sin(a-0.06)),(cx+1600*math.cos(a+0.06),cy+1600*math.sin(a+0.06))],fill=col+(38,))
img.alpha_composite(rays.filter(ImageFilter.GaussianBlur(8)))
glow=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(glow).ellipse([cx-420,cy-420,cx+420,cy+420],fill=(255,190,80,90)); img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
def text(xy,t,font,fill,anc="mm",sh=14,stroke=0):
    sl=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sl).text((xy[0]+5,xy[1]+8),t,font=font,fill=(0,0,0,230),anchor=anc,stroke_width=stroke,stroke_fill=(0,0,0,230))
    img.alpha_composite(sl.filter(ImageFilter.GaussianBlur(sh))); ImageDraw.Draw(img).text(xy,t,font=font,fill=fill,anchor=anc,stroke_width=stroke,stroke_fill=(20,12,0))
text((W/2,240),"दुनिया की टॉप 100",F("Mukta-ExtraBold.ttf",110),(255,255,255))
text((W/2,380),"हथियार कंपनियों में",F("Mukta-ExtraBold.ttf",96),(255,255,255))
text((W/2,560),"भारत की 3!",F("Mukta-ExtraBold.ttf",190),(255,196,60),stroke=4)
# 3 shields
for i in range(3):
    x0=120+i*300; y0=760; w=240; h=300; sh=Image.new("RGBA",(w,h),(0,0,0,0)); sd=ImageDraw.Draw(sh)
    poly=[(0,0),(w,0),(w,h*0.62),(w/2,h),(0,h*0.62)]; sd.polygon(poly,fill=(10,14,26,240))
    for j,cl in enumerate(((255,153,51),(255,255,255),(19,136,8))): sd.rectangle([0,j*22,w,j*22+20],fill=cl+(255,))
    sd.line(poly+[poly[0]],fill=(255,196,60,255),width=8)
    sd.text((w/2,175),"?",font=F("Anton-Regular.ttf",150),fill=(255,255,255,255),anchor="mm")
    img.alpha_composite(sh,(x0,y0))
# ribbon
rb=Image.new("RGBA",(960,130),(0,0,0,0)); rd=ImageDraw.Draw(rb); rd.rounded_rectangle([0,0,959,129],26,fill=(20,140,70,255))
rd.text((480,62),"2 तो नई AI कंपनियों से भी आगे!",font=F("Mukta-ExtraBold.ttf",66),fill="white",anchor="mm")
img.alpha_composite(rb,((W-960)//2,1120))
st=Image.new("RGBA",(420,140),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle([0,0,419,139],30,fill=(225,40,40))
sd.text((210,64),"कौन सी?",font=F("Mukta-ExtraBold.ttf",88),fill="white",anchor="mm"); st=st.rotate(-6,expand=True,resample=Image.BICUBIC)
img.alpha_composite(st,((W-st.width)//2,1300))
logo=Image.open(A+"logo_uu.png").convert("RGBA"); logo.thumbnail((120,120)); img.alpha_composite(logo,(W-logo.width-50,50))
ImageDraw.Draw(img).text((W/2,1880),"Data: SIPRI Top 100 (7 Dec 2026) · Photo: Artvill, CC BY 4.0, Wikimedia Commons",font=F("Anton-Regular.ttf",22),fill=(200,200,200),anchor="mm")
img.convert("RGB").save("pub/thumbnail.jpg",quality=88)
