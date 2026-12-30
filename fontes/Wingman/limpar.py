"""Wingman: corrige a escala de altitudes pela foto, refaz o anel LCD dos segundos (60 segmentos) e limpa o aro."""
import numpy as np, math
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'
im=Image.open('mostrador.png').convert('RGBA'); a=np.array(im).astype(float); H,W=a.shape[:2]; yy,xx=np.mgrid[:H,:W]
C=(347.5,358); r=np.hypot(xx-C[0],yy-C[1]); t=np.degrees(np.arctan2(xx-C[0],C[1]-yy)); rng=np.random.default_rng(3)
def apaga(m):
    a[m,:3]=np.median(a[ref][:,:3],0)+rng.normal(0,1.6,(int(m.sum()),1)); a[m,3]=255
ref=(r>300)&(r<330)&(a[...,:3].max(2)<45)
B=(248,248,246); O=(232,88,20)
troca=[('50',595,169,O),('90',654,340,O),('115',649,421.5,B),('130',621,499.5,O),('155',575,567,B),('170',510.5,626.5,O),('40',187.5,632.5,O),('45',120,574,B),('80',76,511.5,O),('120',35,347.5,O),('125',51.5,256,B),('160',94,176,O),('165',162,102,B)]
for _,x,y,_c in troca:
    g=math.degrees(math.atan2(x-C[0],C[1]-y)); d=(t-g+180)%360-180; rr=math.hypot(x-C[0],y-C[1]); apaga((abs(d)<5.3)&(abs(r-rr)<17)&(r<337))
apaga((yy>24)&(yy<53)&(xx>312)&(xx<384)); apaga((yy>649)&(yy<671)&(xx>306)&(xx<398))
im=Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA')
def escreve(txt,x,y,rot,px,cor,larg=1):
    f=ImageFont.truetype(F,px*4); b=f.getbbox(txt); q=Image.new('RGBA',(800,800),cor+(0,)); ImageDraw.Draw(q).text((400-(b[0]+b[2])/2,400-(b[1]+b[3])/2),txt,font=f,fill=cor+(255,),stroke_width=2,stroke_fill=cor+(255,))
    if larg!=1: w=int(800*larg); e=Image.new('RGBA',(800,800),cor+(0,)); e.paste(q.resize((w,800)),((800-w)//2,0)); q=e
    q=q.rotate(-rot,Image.BICUBIC).resize((200,200),Image.LANCZOS); im.alpha_composite(q,(max(0,round(x-100)),max(0,round(y-100))),(max(0,-round(x-100)),max(0,-round(y-100))))
for s,x,y,c in troca:
    g=math.degrees(math.atan2(x-C[0],C[1]-y)); escreve(s,x,y,g if abs(g)<90 else g-math.copysign(180,g),29,c,.92 if len(s)==2 else .82)
escreve('\u2190359\u00b0 0\u00b0\u2192',347.5,39,0,18,B); escreve('\u2190180\u00b0 179\u00b0\u2192',352,660,0,16,B)
# subdial dos segundos
cx,cy=223,303.5; a=np.array(im).astype(float)
R=np.hypot(xx-cx,yy-cy); lum=a[...,:3].mean(2); m=(R<18)&((lum<110)|(a[...,3]<250)); a[m,:3]=(6,6,8); a[m,3]=255
im=Image.fromarray(a.astype('uint8'),'RGBA'); S=4; N=250
disco=im.crop((round(cx-88),round(cy-88.5),round(cx+88),round(cy+87.5))); d2=disco.resize((round(176*.93*S),)*2,Image.LANCZOS); mk=Image.new('L',d2.size); q=84.6*.93*S; ImageDraw.Draw(mk).ellipse([d2.width/2-q,d2.width/2-q,d2.width/2+q,d2.width/2+q],fill=255)
def cunha(d,r0,r1,a0,a1,cor):
    P=lambda r,g:(N*S/2+r*S*math.sin(math.radians(g)),N*S/2-r*S*math.cos(math.radians(g))); n=6
    d.polygon([P(r1,a0+(a1-a0)*i/n) for i in range(n+1)]+[P(r0,a1-(a1-a0)*i/n) for i in range(n+1)],fill=cor)
CL=np.array([172,178,152]); ES=tuple((CL*.2+13).astype(int)); GAP=tuple((CL*.55).astype(int))
def quadro(n):
    b=Image.new('RGBA',(N*S,N*S),(0,0,0,0)); d=ImageDraw.Draw(b); c=N*S/2; el=lambda r,cor:d.ellipse([c-r*S,c-r*S,c+r*S,c+r*S],fill=cor)
    el(116,(9,9,11,255)); el(98.5,GAP); 
    for k in range(60): cunha(d,79,98.5,k*6-3+3+.55,k*6+6-.55,ES if k<n else tuple(CL))
    el(80.5,(9,9,11,255))
    for k in range(60):
        h=.95 if k%5==0 else .55; cunha(d,102,115,k*6-h,k*6+h,(250,250,248))
    b.paste(d2,(round(c-d2.width/2),round(c-d2.height/2)),mk); b=b.resize((N,N),Image.LANCZOS); o=im.copy(); o.alpha_composite(b,(round(cx-N/2),round(cy-N/2))); return o
for n in range(60): quadro(n).save(f'seg{n:02d}.png')
quadro(0).save('mostrador_limpo.png')
# caixa do modo ativo fica escura, como na foto
for nome,x in(('time',148),('date',254)):
    p=np.array(im.crop((x,466,x+95,514)).convert('RGB')).astype(float); L=p.mean(2); Y,X=np.mgrid[:48,:95]; tx=(X>13)&(X<82)&(Y>10)&(Y<38)
    g=Image.new('L',(95*4,48*4)); ImageDraw.Draw(g).rounded_rectangle([3*4,3*4,92*4,45*4],9*4,fill=255); g=np.asarray(g.resize((95,48),Image.LANCZOS))/255
    k=(np.where(tx,np.clip((L-110)/90,.2,1),.2)*g+(1-g))[...,None]; Image.fromarray((p*k).astype('uint8')).convert('RGBA').save(f'caixa_{nome}.png')
r2=np.array(Image.open('aro.png').convert('RGBA')); Y,X=np.mgrid[:r2.shape[0],:r2.shape[1]]; r2[np.hypot(X-385.5,Y-386.5)>383,3]=0; Image.fromarray(r2).save('aro_limpo.png')
Z=Image.new('RGB',(1500,1000)); q=quadro(48); e=Image.new('RGBA',q.size,(0,0,0,255)); e.alpha_composite(q); Z.paste(e.convert('RGB').resize((970,1000),3),(0,0)); Z.paste(e.crop((95,175,351,431)).convert('RGB').resize((520,520),3),(975,0)); Z.paste(Image.open('caixa_time.png').convert('RGB').resize((285,144)),(975,600)); Z.save('z3.png')
