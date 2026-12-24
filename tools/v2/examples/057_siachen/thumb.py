import math, sys, os
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
R="/home/claude/unknown-uncovered/"; A=R+"tools/v2/assets/"; W,H=1080,1920
def F(n,s): return ImageFont.truetype(A+n,s,layout_engine=ImageFont.Layout.RAQM)
BG=sys.argv[1] if len(sys.argv)>1 else None
img=Image.new("RGBA",(W,H),(6,12,26,255))
if BG:
    ph=Image.open(BG).convert("RGB"); s=max(W/ph.width,H/ph.height); ph=ph.resize((int(ph.width*s)+1,int(ph.height*s)+1),Image.LANCZOS)
    x0=(ph.width-W)//2; y0=(ph.height-H)//2; img=ImageEnhance.Brightness(ph.crop((x0,y0,x0+W,y0+H))).enhance(0.6).convert("RGBA")
v=Image.new("RGBA",(W,H),(0,0,0,0)); vd=ImageDraw.Draw(v); vd.rectangle([0,0,W,720],fill=(4,10,22,225)); vd.rectangle([0,1560,W,H],fill=(4,10,22,225)); img.alpha_composite(v.filter(ImageFilter.GaussianBlur(70)))
def text(xy,t,font,fill,stroke=0):
    sl=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sl).text((xy[0]+5,xy[1]+8),t,font=font,fill=(0,0,0,230),anchor="mm",stroke_width=stroke,stroke_fill=(0,0,0))
    img.alpha_composite(sl.filter(ImageFilter.GaussianBlur(14))); ImageDraw.Draw(img).text(xy,t,font=font,fill=fill,anchor="mm",stroke_width=stroke,stroke_fill=(10,15,30))
rb=Image.new("RGBA",(640,104),(0,0,0,0)); ImageDraw.Draw(rb).rounded_rectangle([0,0,639,103],22,fill=(170,220,255)); ImageDraw.Draw(rb).text((320,50),"सियाचिन · 1984",font=F("Mukta-ExtraBold.ttf",68),fill=(5,15,35),anchor="mm")
img.alpha_composite(rb,((W-640)//2,180))
text((W/2,400),"एक ऑर्डर ने",F("Mukta-ExtraBold.ttf",130),(255,255,255),stroke=3)
text((W/2,560),"खेल पलट दिया?",F("Mukta-ExtraBold.ttf",130),(255,210,70),stroke=4)
slip=Image.new("RGBA",(680,520),(0,0,0,0)); sd=ImageDraw.Draw(slip); sd.rounded_rectangle([0,0,679,519],14,fill=(238,232,216))
for yy in range(90,510,52): sd.line([(30,yy),(650,yy)],fill=(205,195,175),width=2)
sd.text((40,50),"ORDER · LONDON · 1984",font=F("Anton-Regular.ttf",44),fill=(70,60,50),anchor="lm")
for i,l in enumerate(["ARCTIC WEATHER GEAR","QUANTITY: VERY LARGE","CUSTOMER: ???"]): sd.text((40,140+i*95),l,font=F("Anton-Regular.ttf",58),fill=(30,26,22),anchor="lm")
slip=slip.rotate(4,expand=True,resample=Image.BICUBIC); img.alpha_composite(slip,((W-slip.width)//2,820))
st=Image.new("RGBA",(620,130),(0,0,0,0)); stdr=ImageDraw.Draw(st); stdr.rounded_rectangle([0,0,619,129],30,fill=(225,40,40))
stdr.text((310,62),"छुपी कहानी!",font=F("Mukta-ExtraBold.ttf",80),fill="white",anchor="mm"); st=st.rotate(-6,expand=True,resample=Image.BICUBIC)
img.alpha_composite(st,((W-st.width)//2,1500))
logo=Image.open(A+"logo_uu.png").convert("RGBA"); logo.thumbnail((120,120)); img.alpha_composite(logo,(W-logo.width-50,50))
cr=sys.argv[2] if len(sys.argv)>2 else ""
ImageDraw.Draw(img).text((W/2,1890),cr,font=F("Anton-Regular.ttf",22),fill=(200,200,200),anchor="mm")
img.convert("RGB").save("pub/thumbnail.jpg",quality=88)
