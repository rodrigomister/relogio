"""Fenix: apaga valores fixos da arte, redesenha os medidores em quadros e deixa so o que nao muda."""
import numpy as np, math, scipy.ndimage as nd
from PIL import Image, ImageDraw
im=Image.open('mostrador.png').convert('RGBA'); a=np.array(im).astype(float); H,W=a.shape[:2]; yy,xx=np.mgrid[:H,:W]; rng=np.random.default_rng(5)
def apaga(m):
    ys,xs=np.where(m); y0,y1,x0,x1=max(0,ys.min()-14),ys.max()+15,max(0,xs.min()-14),xs.max()+15; s=a[y0:y1,x0:x1,:3]; M=m[y0:y1,x0:x1]
    bad=nd.binary_dilation(s.max(2)>44,iterations=4); ok=(~bad).astype(float); w=nd.gaussian_filter(ok,14)+1e-6; f=np.stack([nd.gaussian_filter(s[...,k]*ok,14)/w for k in range(3)],2)+rng.normal(0,1,M.shape)[...,None]
    s[bad&M]=f[bad&M]
ret=lambda x0,y0,x1,y1:(xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1)
for r in ((288,300,612,400),(222,174,304,262),(134,350,206,402),(206,496,314,544),(407,122,456,160),(405,514,474,550),(426,430,546,468)): apaga(ret(*r))
G=[((262.5,197),68,88),((166,353.5),76,92),((258,506),66,83.5)]
for (cx,cy),r0,r1 in G:
    R=np.hypot(xx-cx,yy-cy); m=(R>r0)&(R<r1)
    for (ox,oy),rb in (((262.5,196.5),91),((166.5,353.5),96),((258.5,506),87.5)): m&=abs(np.hypot(xx-ox,yy-oy)-rb)>4.5   # nao morder os aros claros
    apaga(m)
apaga(ret(368,438,410,461))
base=Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA')
VERDE=(198,250,0,255); CINZA=(96,96,96,255); S=4
def arco(img,c,r0,r1,ini,fim,cor):
    if fim-ini<.2: return
    b=int(r1+4); q=Image.new('RGBA',(2*b*S,2*b*S),cor[:3]+(0,)); d=ImageDraw.Draw(q); n=max(3,int(fim-ini)); fx,fy=c[0]-round(c[0]),c[1]-round(c[1])
    P=lambda r,g:((b+fx+r*math.sin(math.radians(g)))*S,(b+fy-r*math.cos(math.radians(g)))*S)
    d.polygon([P(r1,ini+(fim-ini)*i/n) for i in range(n+1)]+[P(r0,fim-(fim-ini)*i/n) for i in range(n+1)],fill=cor); img.alpha_composite(q.resize((2*b,2*b),Image.LANCZOS),(round(c[0])-b,round(c[1])-b))
def anel(img,c,r0,r1,ini,fim,seg,frac,vao):
    """arco dividido em segmentos, verde ate a fracao"""
    p=(fim-ini)/seg; lim=ini+(fim-ini)*frac
    for i in range(seg):
        a0,a1=ini+i*p+vao/2,ini+(i+1)*p-vao/2; arco(img,c,r0,r1,a0,a1,CINZA)
        if lim>a0: arco(img,c,r0,r1,a0,min(a1,lim),VERDE)
D=[(G[0][0],75.5,81.5,-125,115,4,2),(G[1][0],79.5,89.5,180,540,10,2),(G[2][0],72.5,78.5,0,360,6,2)]
def desenha(f,bat):
    q=base.copy()
    for d,v in zip(D,f): anel(q,*d[:-1],v,d[-1])
    e=Image.new('RGBA',(50*S,30*S),VERDE[:3]+(0,)); k=ImageDraw.Draw(e); w=41*bat
    if w>0: k.rectangle([0,0,w*S,21*S],fill=VERDE if bat>.15 else (255,60,30,255))
    q.alpha_composite(e.resize((50,30),Image.LANCZOS),(369,439)); return q
z=[0,0,0]; desenha(z,0).save('mostrador_limpo.png')
for i in range(25): desenha([i/24,0,0],0).save(f'cor{i:02d}.png')
for i in range(21): desenha([0,i/20,0],0).save(f'bat{i:02d}.png')
for i in range(37): desenha([0,0,i/36],0).save(f'pas{i:02d}.png')
for i in range(11): desenha(z,i/10).save(f'ico{i:02d}.png')
r=np.array(Image.open('aro.png').convert('RGBA')); Y,X=np.mgrid[:r.shape[0],:r.shape[1]]; r[np.hypot(X-356,Y-356)>333,3]=0; Image.fromarray(r).save('aro_limpo.png')
q=desenha([.55,.8,.73],.8); e=Image.new('RGBA',q.size,(0,0,0,255)); e.alpha_composite(q); e.convert('RGB').resize((1370,1380),3).save('z3.png')
