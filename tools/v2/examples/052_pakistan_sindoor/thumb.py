import math
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
A="/home/claude/unknown-uncovered/tools/v2/assets/"; W,H=1080,1920
def F(n,s): return ImageFont.truetype(A+n,s,layout_engine=ImageFont.Layout.RAQM)
fr=Image.open("/tmp/h.png").convert("RGB").crop((0,520,1080,1400)).resize((1309,1067),Image.LANCZOS)
img=Image.new("RGBA",(W,H),(8,10,18,255)); m=ImageEnhance.Brightness(fr).enhance(0.8).convert("RGBA")
import numpy as np
al=np.ones((m.height,m.width),np.float32); r=np.arange(m.height)
al*=np.clip(r/220,0,1)[:,None]*np.clip((m.height-r)/260,0,1)[:,None]
m.putalpha(Image.fromarray((al*255).astype("uint8")))
img.alpha_composite(m,((W-m.width)//2,560))
# vignette
v=Image.new("RGBA",(W,H),(0,0,0,0)); vd=ImageDraw.Draw(v)
vd.rectangle([0,0,W,620],fill=(8,10,18,255)); vd.rectangle([0,1560,W,H],fill=(8,10,18,255)); img.alpha_composite(v.filter(ImageFilter.GaussianBlur(60)))
glow=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(glow).ellipse([200,700,760,1260],fill=(230,40,40,70)); img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(120)))
def text(xy,t,font,fill,anc="mm",sh=14,stroke=0):
    sl=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sl).text((xy[0]+5,xy[1]+8),t,font=font,fill=(0,0,0,230),anchor=anc,stroke_width=stroke,stroke_fill=(0,0,0,230))
    img.alpha_composite(sl.filter(ImageFilter.GaussianBlur(sh))); ImageDraw.Draw(img).text(xy,t,font=font,fill=fill,anchor=anc,stroke_width=stroke,stroke_fill=(20,12,0))
rb=Image.new("RGBA",(700,96),(0,0,0,0)); ImageDraw.Draw(rb).rounded_rectangle([0,0,699,95],20,fill=(255,140,30)); ImageDraw.Draw(rb).text((350,46),"ऑपरेशन सिंदूर के बाद",font=F("Mukta-ExtraBold.ttf",62),fill=(20,10,0),anchor="mm")
img.alpha_composite(rb,((W-700)//2,180))
text((W/2,370),"पाकिस्तान ने चुपचाप",F("Mukta-ExtraBold.ttf",104),(255,255,255))
text((W/2,530),"क्या बदला?",F("Mukta-ExtraBold.ttf",180),(255,210,70),stroke=4)
st=Image.new("RGBA",(760,150),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle([0,0,759,149],30,fill=(225,40,40))
sd.text((380,70),"और क़ीमत कौन चुका रहा?",font=F("Mukta-ExtraBold.ttf",68),fill="white",anchor="mm"); st=st.rotate(-5,expand=True,resample=Image.BICUBIC)
img.alpha_composite(st,((W-st.width)//2,1330))
text((W/2,1600),"3 बड़े बदलाव",F("Mukta-ExtraBold.ttf",70),(255,255,255))
for i in range(3):
    x=W/2+(i-1)*230; b=Image.new("RGBA",(190,130),(0,0,0,0)); bd=ImageDraw.Draw(b); bd.rounded_rectangle([0,0,189,129],22,fill=(20,24,40,240),outline=(255,210,70),width=5)
    bd.text((95,66),"?",font=F("Anton-Regular.ttf",96),fill=(255,210,70),anchor="mm"); img.alpha_composite(b,(int(x-95),1670))
logo=Image.open(A+"logo_uu.png").convert("RGBA"); logo.thumbnail((120,120)); img.alpha_composite(logo,(W-logo.width-50,50))
ImageDraw.Draw(img).text((W/2,1880),"Based on CLAWS (Dec 2026), Dawn, Al Jazeera · Map: Natural Earth (India POV)",font=F("Anton-Regular.ttf",22),fill=(200,200,200),anchor="mm")
img.convert("RGB").save("pub/thumbnail.jpg",quality=88)
