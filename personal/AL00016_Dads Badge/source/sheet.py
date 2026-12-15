from PIL import Image, ImageDraw, ImageFont
import glob
f=lambda s: ImageFont.truetype(glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf',recursive=True)[0],s)
g=lambda s: ImageFont.truetype(glob.glob('/usr/share/fonts/**/DejaVuSans.ttf',recursive=True)[0],s)
W,H=2400,1450
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
d.text((60,40),"AL00016  Dad's badge  -  4-colour relief, mockup v1",font=f(54),fill=(30,30,30))
a=Image.open('src/emblem.png').resize((1000,1000)); im.paste(a,(60,180))
b=Image.open('work/relief_top.png').resize((1000,1000)); im.paste(b,(1120,180))
d.text((60,1195),"Your emblem",font=f(36),fill=(60,60,60)); d.text((1120,1195),"Traced relief, 100 mm (top view, lit)",font=f(36),fill=(60,60,60))
x=2170; y=200
d.text((x-20,y-20),"AMS slots",font=f(34),fill=(30,30,30))
for i,(nm,c,note) in enumerate([("1 Yellow",(248,200,28),"rim, hand, rays, base"),("2 Red",(200,32,30),"top text, ground"),("3 White",(236,230,214),"band, beads, hills"),("4 Green",(38,128,52),"ring, leaves, text")]):
    yy=y+40+i*150; d.rounded_rectangle((x-20,yy,x+40,yy+60),10,fill=c,outline=(80,80,80))
    d.text((x-20,yy+68),nm,font=f(26),fill=(30,30,30)); d.text((x-20,yy+100),note,font=g(18),fill=(90,90,90))
d.text((60,1260),"Relief heights: base 2.0 mm, red/cream ground 3.0, rays + hills 3.4, beads 3.6, text + leaves 3.7, green ring + bead outlines 3.8, rim 4.2, hand 4.4 mm.",font=g(28),fill=(50,50,50))
d.text((60,1305),"Telugu text and hand are traced from your image pixels (not retyped). Bevel highlights dropped; every line is at least 0.45 mm wide.",font=g(28),fill=(50,50,50))
d.text((60,1350),"Print face up, 0.16 mm layers, one multi-colour plate. Back is flat yellow.",font=g(28),fill=(50,50,50))
im.save('work/mockup_v1.png')
