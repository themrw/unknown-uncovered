import math, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
from PIL import features
A="/home/claude/unknown-uncovered/tools/v2/assets/"; M="/home/claude/unknown-uncovered/media/007_story/"
W,H=1080,1920
def F(n,s): return ImageFont.truetype(A+n,s,layout_engine=ImageFont.Layout.RAQM)
bg=Image.open(M+"powerplant_2.jpg").convert("RGB")
s=max(W/bg.width,H/bg.height)*1.15; bg=bg.resize((int(bg.width*s),int(bg.height*s)),Image.LANCZOS)
bg=bg.crop(((bg.width-W)//2,bg.height-H,(bg.width-W)//2+W,bg.height))
bg=ImageEnhance.Color(bg).enhance(0.35); bg=ImageEnhance.Brightness(bg).enhance(0.55)
img=bg.convert("RGBA")
# grade: dark navy top, warm bottom glow
g=np.zeros((H,W,4),np.uint8); y=np.linspace(0,1,H)[:,None]
g[...,0]=8; g[...,1]=12; g[...,2]=28; g[...,3]=(np.clip(1.05-y*0.9,0.25,0.95)*255).astype(np.uint8).repeat(W,1)
img.alpha_composite(Image.fromarray(g,"RGBA"))
glow=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(glow); d.ellipse([140,980,940,1500],fill=(255,190,60,120))
img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(160)))
def text(xy,t,font,fill,anc="mm",sh=14,stroke=0):
    sl=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sl).text((xy[0]+5,xy[1]+8),t,font=font,fill=(0,0,0,200),anchor=anc)
    img.alpha_composite(sl.filter(ImageFilter.GaussianBlur(sh)))
    ImageDraw.Draw(img).text(xy,t,font=font,fill=fill,anchor=anc,stroke_width=stroke,stroke_fill=(0,0,0))
text((W/2,250),"अमेरिका का",F("Mukta-ExtraBold.ttf",112),(255,255,255))
text((W/2,400),"हर 10वाँ बल्ब",F("Mukta-ExtraBold.ttf",140),(255,200,60))
text((W/2,560),"रूसी परमाणु बमों से जला!",F("Mukta-ExtraBold.ttf",88),(255,255,255))
# 10 bulbs, one lit with radiation sign  (4x supersampled)
SS=4; bw,bh=96,150; gap=4; row=Image.new("RGBA",((bw+gap)*10*SS,(bh+120)*SS),(0,0,0,0))
for i in range(10):
    L=Image.new("RGBA",(bw*SS,bh*SS),(0,0,0,0)); dd=ImageDraw.Draw(L); lit=(i==6)
    r=bw*SS*0.47; cx=bw*SS/2; cy=r+4*SS
    body=(255,214,80,255) if lit else (70,78,92,255)
    dd.ellipse([cx-r,cy-r,cx+r,cy+r],fill=body)
    dd.polygon([(cx-r*0.62,cy+r*0.7),(cx+r*0.62,cy+r*0.7),(cx+r*0.4,cy+r*1.5),(cx-r*0.4,cy+r*1.5)],fill=body)
    for k in range(3): dd.rounded_rectangle([cx-r*0.44,cy+r*1.5+k*r*0.27,cx+r*0.44,cy+r*1.5+k*r*0.27+r*0.2],8,fill=(190,190,200,255) if lit else (110,115,125,255))
    if lit:
        rr=r*0.62
        for a0 in (90,210,330): dd.pieslice([cx-rr,cy-rr,cx+rr,cy+rr],a0-30,a0+30,fill=(20,20,20,255))
        dd.ellipse([cx-rr*0.32,cy-rr*0.32,cx+rr*0.32,cy+rr*0.32],fill=(255,214,80,255)); dd.ellipse([cx-rr*0.2,cy-rr*0.2,cx+rr*0.2,cy+rr*0.2],fill=(20,20,20,255))
    row.alpha_composite(L,(i*(bw+gap)*SS,60*SS))
row=row.resize((row.width//SS,row.height//SS),Image.LANCZOS)
x0=(W-row.width)//2; y0=700
halo=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(halo).ellipse([x0+6*(bw+gap)-90,y0-30,x0+6*(bw+gap)+bw+90,y0+260],fill=(255,210,80,200))
img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(50)))
img.alpha_composite(row,(x0,y0))
text((W/2,1030),"20,000 BOMBS",F("Anton-Regular.ttf",150),(255,255,255),sh=18)
text((W/2,1160),"→ POWER PLANT FUEL",F("Anton-Regular.ttf",80),(255,200,60))
text((W/2,1250),"MEGATONS TO MEGAWATTS · 1993–2013",F("Anton-Regular.ttf",44),(220,225,235))
# sticker
st=Image.new("RGBA",(420,140),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle([0,0,419,139],28,fill=(225,40,40))
sd.text((210,62),"पर कैसे?",font=F("Mukta-ExtraBold.ttf",84),fill="white",anchor="mm"); st=st.rotate(-5,expand=True,resample=Image.BICUBIC)
img.alpha_composite(st,((W-st.width)//2,1330))
logo=Image.open(A+"logo_uu.png").convert("RGBA"); logo.thumbnail((120,120)); img.alpha_composite(logo,(W-logo.width-50,50))
ImageDraw.Draw(img).text((W/2,1880),"~10% of US electricity for ~20 yrs (Centrus Energy) · Photo: Jakec, CC BY-SA 3.0, Wikimedia Commons",font=F("Anton-Regular.ttf",22),fill=(200,200,200),anchor="mm")
img.convert("RGB").save("thumbnail_v2.jpg",quality=88)
