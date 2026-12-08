import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
A="/home/claude/unknown-uncovered/tools/v2/assets/"; W,H=1080,1920
def F(n,s): return ImageFont.truetype(A+n,s,layout_engine=ImageFont.Layout.RAQM)
bg=Image.open("media/046_rail/loco_2.jpg").convert("RGB"); s=max(W/bg.width,H/bg.height); bg=bg.resize((int(bg.width*s)+1,int(bg.height*s)+1),Image.LANCZOS)
bg=bg.crop(((bg.width-W)//2+120,0,(bg.width-W)//2+120+W,H)); bg=ImageEnhance.Brightness(ImageEnhance.Color(bg).enhance(0.6)).enhance(0.6)
img=bg.convert("RGBA"); y=np.linspace(0,1,H)[:,None]
g=np.zeros((H,W,4),np.uint8); g[...,0]=4; g[...,1]=10; g[...,2]=24; g[...,3]=(np.clip(np.abs(y-0.55)*1.9+0.25,0,0.93)*255).astype(np.uint8).repeat(W,1)
img.alpha_composite(Image.fromarray(g,"RGBA"))
def text(xy,t,font,fill,anc="mm"):
    sl=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sl).text((xy[0]+5,xy[1]+8),t,font=font,fill=(0,0,0,220),anchor=anc)
    img.alpha_composite(sl.filter(ImageFilter.GaussianBlur(14))); ImageDraw.Draw(img).text(xy,t,font=font,fill=fill,anchor=anc)
text((W/2,250),"सिर्फ़ 6 साल में",F("Mukta-ExtraBold.ttf",118),(255,255,255))
text((W/2,410),"एक पूरा जर्मनी!",F("Mukta-ExtraBold.ttf",140),(90,210,255))
text((W/2,560),"⚡ 33,000 KM ⚡".replace("⚡",""),F("Anton-Regular.ttf",150),(255,212,80))
text((W/2,665),"OF RAIL LINES ELECTRIFIED",F("Anton-Regular.ttf",58),(235,240,248))
# battery ranking teaser (no country revealed)
d=ImageDraw.Draw(img)
for i,(pct,col) in enumerate([(None,None),(None,None),(82,(90,210,255)),(64,(255,170,70))]):
    y0=1080+i*110; d.rounded_rectangle([200,y0,820,y0+80],14,fill=(10,14,24,235),outline=(210,220,235),width=4); d.rectangle([820,y0+24,836,y0+56],fill=(210,220,235))
    text((150,y0+40),f"#{i+1}",F("Anton-Regular.ttf",58),(255,212,80) if pct is None else (220,225,235))
    if pct: d.rounded_rectangle([208,y0+8,208+604*pct/100,y0+72],10,fill=col); text((510,y0+40),f"{pct}%",F("Anton-Regular.ttf",50),(255,255,255))
    else: text((510,y0+40),"?",F("Anton-Regular.ttf",62),(255,212,80))
st=Image.new("RGBA",(440,140),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle([0,0,439,139],28,fill=(225,40,40))
sd.text((220,62),"भारत कहाँ?",font=F("Mukta-ExtraBold.ttf",80),fill="white",anchor="mm"); st=st.rotate(6,expand=True,resample=Image.BICUBIC)
img.alpha_composite(st,((W-st.width)//2,1540))
logo=Image.open(A+"logo_uu.png").convert("RGBA"); logo.thumbnail((120,120)); img.alpha_composite(logo,(W-logo.width-50,50))
ImageDraw.Draw(img).text((W/2,1880),"Data: Ministry of Railways / PIB · Photo: Adityamadhav83, CC BY-SA 3.0, Wikimedia Commons",font=F("Anton-Regular.ttf",22),fill=(200,200,200),anchor="mm")
img.convert("RGB").save("pub/thumbnail.jpg",quality=88)
