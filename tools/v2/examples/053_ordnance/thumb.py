import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
A="/home/claude/unknown-uncovered/tools/v2/assets/"; W,H=1080,1920
def F(n,s): return ImageFont.truetype(A+n,s,layout_engine=ImageFont.Layout.RAQM)
img=Image.new("RGBA",(W,H),(14,10,4,255))
glow=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(glow).ellipse([-200,500,1280,1600],fill=(200,130,20,90)); img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(160)))
def factory(d,x,y,s,col):
    d.rectangle([x-40*s,y-10*s,x+40*s,y+30*s],fill=col)
    for j in range(3):
        x0=x-40*s+j*26.7*s; d.polygon([(x0,y-10*s),(x0+26.7*s,y-10*s),(x0+26.7*s,y-30*s)],fill=col)
    d.rectangle([x+22*s,y-52*s,x+32*s,y-10*s],fill=col)
    for j in range(2): d.rectangle([x-30*s+j*30*s,y+6*s,x-18*s+j*30*s,y+18*s],fill=(10,12,16))
    for j in range(2):
        r=(6+4*j)*s; cx=x+27*s+5*j*s; cy=y-60*s-14*j*s; d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=(110,100,100))
lay=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
for i in range(41):
    x=130+(i%7)*137; y=820+(i//7)*125; factory(d,x,y,1.0,(232,70,64))
img.alpha_composite(lay)
def text(xy,t,font,fill,anc="mm",stroke=0):
    sl=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sl).text((xy[0]+5,xy[1]+8),t,font=font,fill=(0,0,0,230),anchor=anc,stroke_width=stroke,stroke_fill=(0,0,0))
    img.alpha_composite(sl.filter(ImageFilter.GaussianBlur(14))); ImageDraw.Draw(img).text(xy,t,font=font,fill=fill,anchor=anc,stroke_width=stroke,stroke_fill=(20,12,0))
text((W/2,230),"41 सरकारी फ़ैक्ट्रियाँ",F("Mukta-ExtraBold.ttf",112),(255,255,255))
rb=Image.new("RGBA",(820,120),(0,0,0,0)); ImageDraw.Draw(rb).rounded_rectangle([0,0,819,119],24,fill=(225,40,40)); ImageDraw.Draw(rb).text((410,58),"₹2,844 करोड़ का घाटा",font=F("Mukta-ExtraBold.ttf",76),fill="white",anchor="mm")
img.alpha_composite(rb,((W-820)//2,340))
text((W/2,580),"5 साल में क्या हुआ?",F("Mukta-ExtraBold.ttf",120),(255,210,70),stroke=4)
st=Image.new("RGBA",(720,150),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle([0,0,719,149],30,fill=(20,140,70))
sd.text((360,70),"नतीजा चौंका देगा!",font=F("Mukta-ExtraBold.ttf",78),fill="white",anchor="mm"); st=st.rotate(-5,expand=True,resample=Image.BICUBIC)
img.alpha_composite(st,((W-st.width)//2,1530))
logo=Image.open(A+"logo_uu.png").convert("RGBA"); logo.thumbnail((120,120)); img.alpha_composite(logo,(W-logo.width-50,50))
ImageDraw.Draw(img).text((W/2,1880),"Data: Ministry of Defence / PIB, 15 Dec 2026",font=F("Anton-Regular.ttf",24),fill=(200,200,200),anchor="mm")
img.convert("RGB").save("pub/thumbnail.jpg",quality=88)
