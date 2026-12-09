import numpy as np, sys
sys.path.insert(0, "/home/claude/unknown-uncovered/tools/v2")
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
A="/home/claude/unknown-uncovered/tools/v2/assets/"; W,H=1080,1920
sys.argv=["x","spec.json"]; import uu_render as R
def F(n,s): return ImageFont.truetype(A+n,s,layout_engine=ImageFont.Layout.RAQM)
bg=Image.open("media/047_korea/bigswitch_0.jpg").convert("RGB"); s=max(W/bg.width,H/bg.height); bg=bg.resize((int(bg.width*s)+1,int(bg.height*s)+1),Image.LANCZOS)
bg=bg.crop(((bg.width-W)//2,0,(bg.width-W)//2+W,H)); bg=ImageEnhance.Brightness(bg).enhance(0.55)
img=bg.convert("RGBA"); y=np.linspace(0,1,H)[:,None]
g=np.zeros((H,W,4),np.uint8); g[...,0]=14; g[...,1]=10; g[...,2]=4; g[...,3]=(np.clip(np.abs(y-0.5)*1.8+0.3,0,0.92)*255).astype(np.uint8).repeat(W,1)
img.alpha_composite(Image.fromarray(g,"RGBA"))
def text(xy,t,font,fill,anc="mm"):
    sl=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sl).text((xy[0]+5,xy[1]+8),t,font=font,fill=(0,0,0,220),anchor=anc)
    img.alpha_composite(sl.filter(ImageFilter.GaussianBlur(14))); ImageDraw.Draw(img).text(xy,t,font=font,fill=fill,anchor=anc)
text((W/2,250),"1953 · KOREA",F("Anton-Regular.ttf",120),(240,190,90))
text((W/2,420),"22,959 युद्धबंदी",F("Mukta-ExtraBold.ttf",130),(255,255,255))
text((W/2,570),"दोनों दुश्मन पक्षों ने",F("Mukta-ExtraBold.ttf",90),(255,255,255))
text((W/2,690),"किसे सौंप दिए?",F("Mukta-ExtraBold.ttf",120),(255,200,80))
for i,cc in enumerate(("US","CN")):
    fl=R.flag(cc,190); x=180 if i==0 else W-180-fl.width; img.alpha_composite(fl.convert("RGBA"),(x,880))
d=ImageDraw.Draw(img); cx,cy=W/2,960
for sg in (-1,1): d.line([(cx-60,cy-60*sg),(cx+60,cy+60*sg)],fill=(255,80,70),width=22)
# key + question
k=Image.new("RGBA",(560,280),(0,0,0,0)); kd=ImageDraw.Draw(k); col=(255,200,80,255)
kd.ellipse([10,40,210,240],outline=col,width=36); kd.rectangle([200,120,540,160],fill=col); kd.rectangle([430,160,470,230],fill=col); kd.rectangle([500,160,540,210],fill=col)
img.alpha_composite(k,((W-560)//2,1130))
st=Image.new("RGBA",(560,150),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle([0,0,559,149],30,fill=(225,40,40))
sd.text((280,68),"कौन सा देश?",font=F("Mukta-ExtraBold.ttf",90),fill="white",anchor="mm"); st=st.rotate(-5,expand=True,resample=Image.BICUBIC)
img.alpha_composite(st,((W-st.width)//2,1480))
logo=Image.open(A+"logo_uu.png").convert("RGBA"); logo.thumbnail((120,120)); img.alpha_composite(logo,(W-logo.width-50,50))
ImageDraw.Draw(img).text((W/2,1880),"Photo: Unknown author, Public domain, Wikimedia Commons · Source: UN docs, IDSA",font=F("Anton-Regular.ttf",22),fill=(200,200,200),anchor="mm")
img.convert("RGB").save("pub/thumbnail.jpg",quality=88)
