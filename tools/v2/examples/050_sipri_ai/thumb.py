import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
A="/home/claude/unknown-uncovered/tools/v2/assets/"; W,H=1080,1920
def F(n,s): return ImageFont.truetype(A+n,s,layout_engine=ImageFont.Layout.RAQM)
bg=Image.open("media/050_arms/drone_0.jpg").convert("RGB"); s=max(W/bg.width,H/bg.height); bg=bg.resize((int(bg.width*s)+1,int(bg.height*s)+1),Image.LANCZOS)
bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width-W)//2+W,(bg.height-H)//2+H)); bg=ImageEnhance.Brightness(ImageEnhance.Color(bg).enhance(0.6)).enhance(0.55)
img=bg.convert("RGBA"); y=np.linspace(0,1,H)[:,None]
g=np.zeros((H,W,4),np.uint8); g[...,0]=6; g[...,1]=6; g[...,2]=10; g[...,3]=(np.clip(np.abs(y-0.5)*1.9+0.3,0,0.93)*255).astype(np.uint8).repeat(W,1)
img.alpha_composite(Image.fromarray(g,"RGBA"))
def text(xy,t,font,fill,anc="mm"):
    sl=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sl).text((xy[0]+5,xy[1]+8),t,font=font,fill=(0,0,0,220),anchor=anc)
    img.alpha_composite(sl.filter(ImageFilter.GaussianBlur(14))); ImageDraw.Draw(img).text(xy,t,font=font,fill=fill,anchor=anc)
text((W/2,250),"TOP 100 ARMS MAKERS",F("Anton-Regular.ttf",96),(255,200,80))
text((W/2,410),"हथियारों की लिस्ट में",F("Mukta-ExtraBold.ttf",104),(255,255,255))
text((W/2,560),"घुसीं 2 AI कंपनियाँ!",F("Mukta-ExtraBold.ttf",120),(110,200,255))
d=ImageDraw.Draw(img)
for i,tag in enumerate(("AI","</>")):
    x0=170+i*400; d.rounded_rectangle([x0,700,x0+340,1100],26,fill=(8,10,16,230),outline=(255,200,80,255),width=5)
    text((x0+170,860),"?",F("Anton-Regular.ttf",220),(255,255,255))
    d.rounded_rectangle([x0+100,1010,x0+240,1075],14,fill=(255,200,80,255)); text((x0+170,1042),tag,F("Anton-Regular.ttf",48),(10,10,14))
text((W/2,1210),"+115% IN ONE YEAR",F("Anton-Regular.ttf",86),(90,230,150))
st=Image.new("RGBA",(480,150),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle([0,0,479,149],30,fill=(225,40,40))
sd.text((240,68),"भारत कहाँ?",font=F("Mukta-ExtraBold.ttf",88),fill="white",anchor="mm"); st=st.rotate(-5,expand=True,resample=Image.BICUBIC)
img.alpha_composite(st,((W-st.width)//2,1320))
logo=Image.open(A+"logo_uu.png").convert("RGBA"); logo.thumbnail((120,120)); img.alpha_composite(logo,(W-logo.width-50,50))
ImageDraw.Draw(img).text((W/2,1880),"Data: SIPRI Top 100 (7 Dec 2026) · Photo: Artvill, CC BY 4.0, Wikimedia Commons",font=F("Anton-Regular.ttf",22),fill=(200,200,200),anchor="mm")
img.convert("RGB").save("pub/thumbnail.jpg",quality=88)
