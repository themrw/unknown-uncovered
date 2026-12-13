import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
A="/home/claude/unknown-uncovered/tools/v2/assets/"; W,H=1080,1920
def F(n,s): return ImageFont.truetype(A+n,s,layout_engine=ImageFont.Layout.RAQM)
bg=Image.open("media/049_congo/fouga_1.jpg").convert("RGB"); s=max(W/bg.width,H/bg.height); bg=bg.resize((int(bg.width*s)+1,int(bg.height*s)+1),Image.LANCZOS)
bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H)); bg=ImageEnhance.Brightness(ImageEnhance.Color(bg).enhance(0.7)).enhance(0.6)
img=bg.convert("RGBA"); y=np.linspace(0,1,H)[:,None]
g=np.zeros((H,W,4),np.uint8); g[...,0]=10; g[...,1]=8; g[...,2]=4; g[...,3]=(np.clip(np.abs(y-0.5)*1.9+0.25,0,0.93)*255).astype(np.uint8).repeat(W,1)
img.alpha_composite(Image.fromarray(g,"RGBA"))
def text(xy,t,font,fill,anc="mm"):
    sl=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sl).text((xy[0]+5,xy[1]+8),t,font=font,fill=(0,0,0,220),anchor=anc)
    img.alpha_composite(sl.filter(ImageFilter.GaussianBlur(14))); ImageDraw.Draw(img).text(xy,t,font=font,fill=fill,anchor=anc)
text((W/2,240),"1961 · AFRICA",F("Anton-Regular.ttf",110),(240,190,90))
text((W/2,410),"1 जेट ने रोक दिया",F("Mukta-ExtraBold.ttf",120),(255,255,255))
text((W/2,560),"पूरा संयुक्त राष्ट्र!",F("Mukta-ExtraBold.ttf",120),(255,90,80))
text((W/2,1180),"1 JET vs THE WHOLE UN",F("Anton-Regular.ttf",86),(255,255,255))
st=Image.new("RGBA",(620,150),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle([0,0,619,149],30,fill=(225,40,40))
sd.text((310,68),"इसे रोका किसने?",font=F("Mukta-ExtraBold.ttf",84),fill="white",anchor="mm"); st=st.rotate(-5,expand=True,resample=Image.BICUBIC)
img.alpha_composite(st,((W-st.width)//2,1300))
logo=Image.open(A+"logo_uu.png").convert("RGBA"); logo.thumbnail((120,120)); img.alpha_composite(logo,(W-logo.width-50,50))
ImageDraw.Draw(img).text((W/2,1880),"Fouga Magister (type) · Photo: Julian Herzog, CC BY 4.0, Wikimedia Commons",font=F("Anton-Regular.ttf",22),fill=(200,200,200),anchor="mm")
img.convert("RGB").save("pub/thumbnail.jpg",quality=88)
