from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
R="/home/claude/unknown-uncovered/"; A=R+"tools/v2/assets/"; W,H=1080,1920
def F(n,s): return ImageFont.truetype(A+n,s,layout_engine=ImageFont.Layout.RAQM)
ph=Image.open(R+"media/055_liberia/bluehelmet_0.jpg").convert("RGB"); s=1250/ph.width
ph=ph.resize((1250,int(ph.height*s)),Image.LANCZOS)
img=Image.new("RGBA",(W,H),(4,10,24,255)); img.alpha_composite(ImageEnhance.Brightness(ph).enhance(0.9).convert("RGBA"),((W-1250)//2,1060-ph.height//2))
v=Image.new("RGBA",(W,H),(0,0,0,0)); vd=ImageDraw.Draw(v); vd.rectangle([0,0,W,760],fill=(4,10,24,235)); vd.rectangle([0,1500,W,H],fill=(4,10,24,235))
img.alpha_composite(v.filter(ImageFilter.GaussianBlur(70)))
def text(xy,t,font,fill,stroke=0):
    sl=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sl).text((xy[0]+5,xy[1]+8),t,font=font,fill=(0,0,0,230),anchor="mm",stroke_width=stroke,stroke_fill=(0,0,0))
    img.alpha_composite(sl.filter(ImageFilter.GaussianBlur(14))); ImageDraw.Draw(img).text(xy,t,font=font,fill=fill,anchor="mm",stroke_width=stroke,stroke_fill=(10,20,40))
rb=Image.new("RGBA",(780,104),(0,0,0,0)); ImageDraw.Draw(rb).rounded_rectangle([0,0,779,103],22,fill=(90,170,255)); ImageDraw.Draw(rb).text((390,50),"UN के इतिहास में पहली बार",font=F("Mukta-ExtraBold.ttf",64),fill=(5,15,35),anchor="mm")
img.alpha_composite(rb,((W-780)//2,190))
text((W/2,400),"सिर्फ़ महिलाओं की",F("Mukta-ExtraBold.ttf",112),(255,255,255))
text((W/2,540),"पुलिस यूनिट",F("Mukta-ExtraBold.ttf",130),(255,210,70),stroke=4)
text((W/2,1620),"किस देश की थी?",F("Mukta-ExtraBold.ttf",140),(255,255,255),stroke=4)
st=Image.new("RGBA",(560,120),(0,0,0,0)); sd=ImageDraw.Draw(st); sd.rounded_rectangle([0,0,559,119],28,fill=(225,40,40))
sd.text((280,56),"2007 की छुपी कहानी",font=F("Mukta-ExtraBold.ttf",60),fill="white",anchor="mm"); st=st.rotate(-5,expand=True,resample=Image.BICUBIC)
img.alpha_composite(st,((W-st.width)//2,1730))
logo=Image.open(A+"logo_uu.png").convert("RGBA"); logo.thumbnail((120,120)); img.alpha_composite(logo,(W-logo.width-50,50))
ImageDraw.Draw(img).text((W/2,1895),"Photo: Daniel Košinár · Public domain · Wikimedia Commons",font=F("Anton-Regular.ttf",22),fill=(200,200,200),anchor="mm")
img.convert("RGB").save("pub/thumbnail.jpg",quality=88)
