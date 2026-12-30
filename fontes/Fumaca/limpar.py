"""Corrige a arte: FAM vira FAB, o segundo 20 da escala verde vira 22, e fecha a janela da data."""
import numpy as np, math
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
im=Image.open('mostrador.png').convert('RGBA'); a=np.array(im).astype(float); H,W=a.shape[:2]; yy,xx=np.mgrid[:H,:W]
def setor(cx,cy,r0,r1,a0,a1):
    r=np.hypot(xx-cx,yy-cy); t=np.degrees(np.arctan2(xx-cx,cy-yy)); return (r>r0)&(r<r1)&(t>a0)&(t<a1)
m=setor(338.6,525,71,91,4.2,16); ref=a[setor(338.6,525,76,88,20,34)][:,:3]; a[m,:3]=np.median(ref,0)
m=setor(339,335,151,180,-38.5,-20.2); ref=a[setor(339,335,151,180,8,13)|setor(339,335,151,180,-13,-8)][:,:3]; ref=ref[ref.max(1)<70]
a[m,:3]=np.median(ref,0)+np.random.default_rng(2).normal(0,1.5,(m.sum(),1))
im=Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA')
def escreve(txt,cx,cy,r,ang,px,cor,larg=1):
    f=ImageFont.truetype(F,px*4); x0,y0,x1,y1=f.getbbox(txt); t=Image.new('RGBA',(400,400),cor+(0,)); ImageDraw.Draw(t).text((200-(x0+x1)/2,200-(y0+y1)/2),txt,font=f,fill=cor+(255,),stroke_width=1 if txt=='22' else 0,stroke_fill=cor+(255,))
    t=t.resize((int(400*larg),400)); q=Image.new('RGBA',(400,400),cor+(0,)); q.paste(t,((400-t.width)//2,0)); q=q.rotate(-ang,Image.BICUBIC).resize((100,100),Image.LANCZOS)
    x=cx+r*math.sin(math.radians(ang)); y=cy-r*math.cos(math.radians(ang)); im.alpha_composite(q,(round(x-50),round(y-50)))
escreve('B',338.6,525,82.5,9.3,18,(250,248,246)); escreve('22',339,335,168.5,-30,30,(20,214,40),.95)
j=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(j); d.rounded_rectangle([520,317,574,360],3,fill=(236,236,232,255)); d.rectangle([520,317,574,321],fill=(196,196,194,255)); j.alpha_composite(im)
# janela da data 35% maior, crescendo para o centro do mostrador
b=(510,310,585,368); w=j.crop(b); w=w.resize((round(w.width*1.35),round(w.height*1.35)),Image.LANCZOS)
j.paste(w,(586-w.width,339-w.height//2))
j.save('mostrador_limpo.png')
