"""Aviator: arredonda a arte, apaga os ponteiros desenhados, corrige numeros trocados e endireita os ponteiros pequenos."""
import numpy as np, math, scipy.ndimage as nd
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'; K=1.03; C=(357.3,364.5); rng=np.random.default_rng(7)
def estica(im,cx,k): return im.transform(im.size,Image.AFFINE,(1/k,0,cx-cx/k,0,1,0),Image.BICUBIC)
o=Image.open('src/aviator_mostrador.png').convert('RGBA'); m0=Image.new('RGBA',(740,740)); m0.paste(o,(0,0)); im=estica(m0,C[0],K)
a=np.array(im).astype(float); H,W=a.shape[:2]; yy,xx=np.mgrid[:H,:W]; X=lambda x:C[0]+(x-C[0])*K
R=np.hypot(xx-C[0],yy-C[1]); T=np.degrees(np.arctan2(xx-C[0],C[1]-yy))%360; a[R>353,3]=0
def apaga(m,lim=60):
    ys,xs=np.where(m); s=(slice(max(0,ys.min()-14),ys.max()+15),slice(max(0,xs.min()-14),xs.max()+15)); v=a[s][...,:3]; M=m[s]; ok=((v.max(2)<lim)&~M).astype(float)
    w=nd.gaussian_filter(ok,9)+1e-6; f=np.stack([nd.gaussian_filter(v[...,k]*ok,9)/w for k in range(3)],2)+rng.normal(0,2,M.shape)[...,None]; v[M]=f[M]
def faixa(x0,y0,x1,y1,l):
    d=np.hypot(x1-x0,y1-y0); u=((xx-x0)*(x1-x0)+(yy-y0)*(y1-y0))/d; p=abs((xx-x0)*(y1-y0)-(yy-y0)*(x1-x0))/d; return (u>-2)&(u<d+2)&(p<l)
SUB=[((X(244.3),355),(X(244.6),296)),((X(471.3),355),(X(508.5),307)),((X(358.5),495),(X(399.5),451.5))]
for (cx,cy),(tx,ty) in SUB:
    apaga(np.hypot(xx-cx,yy-cy)<16); apaga(faixa(cx,cy,tx,ty,8))
apaga((xx>X(231))&(xx<X(256))&(yy>294)&(yy<320))
ang=28; u=(xx-X(515.5))*math.cos(math.radians(ang))+(yy-472)*math.sin(math.radians(ang)); v=-(xx-X(515.5))*math.sin(math.radians(ang))+(yy-472)*math.cos(math.radians(ang)); a[(abs(u)<20)&(abs(v)<15.5),:3]=(12,12,13)
def anel(r0,r1,a0,a1,cor): m=(R>r0)&(R<r1)&(T>a0)&(T<a1); a[m,:3]=np.array(cor)+rng.normal(0,1.5,(int(m.sum()),1))
r_of=lambda x,y:(math.hypot(X(x)-C[0],y-C[1]),math.degrees(math.atan2(X(x)-C[0],C[1]-y))%360)
PT=(17,17,18); 
for g0,g1 in ((52.5,59.5),(70,77.5),(86.5,94),(105.5,113.5),(114.5,167),(194.6,202),(229.5,238)): anel(318,343,g0,g1,PT)
anel(289.5,313,48.6,59,(236,236,236))
im=Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA')
def escreve(t,r,g,px,cor,larg=1,rot=None):
    f=ImageFont.truetype(F,px*4); b=f.getbbox(t); q=Image.new('RGBA',(480,480),cor+(0,)); ImageDraw.Draw(q).text((240-(b[0]+b[2])/2,240-(b[1]+b[3])/2),t,font=f,fill=cor+(255,)); w=int(480*larg); e=Image.new('RGBA',(480,480),cor+(0,)); e.paste(q.resize((w,480)),((480-w)//2,0)) if larg<=1 else e.paste(q.resize((w,480)).crop(((w-480)//2,0,(w-480)//2+480,480)),(0,0))
    if rot is None: rot=g if g<100 else g-180 if g<255 else g-360
    e=e.rotate(-rot,Image.BICUBIC).resize((120,120),Image.LANCZOS); im.alpha_composite(e,(round(C[0]+r*math.sin(math.radians(g))-60),round(C[1]-r*math.cos(math.radians(g))-60)))
BR=(238,238,238)
for t,g in (('3',56),('4',73.7),('5',90.3),('6',109.5),('7',127),('8',145),('9',162.3),('11',197.7),('13',233.8)): escreve(t,330.5,g,19,BR,1.1)
d=Image.new('RGBA',(W*4,H*4),BR+(0,)); p=ImageDraw.Draw(d)
for g in (118,136,153.5):
    s,c=math.sin(math.radians(g)),math.cos(math.radians(g)); p.line([((C[0]+322*s)*4,(C[1]-322*c)*4),((C[0]+338*s)*4,(C[1]-338*c)*4)],fill=BR+(255,),width=9)
im.alpha_composite(d.resize((W,H),Image.LANCZOS)); escreve('400',301.5,53.9,23,(22,22,22),.8)
f=ImageFont.truetype(F,24*4); q=Image.new('RGBA',(400,400),BR+(0,)); b=f.getbbox('30'); ImageDraw.Draw(q).text((200-(b[0]+b[2])/2,200-(b[1]+b[3])/2),'30',font=f,fill=BR+(255,)); q=q.resize((100,100),Image.LANCZOS); im.alpha_composite(q,(round(X(244.3)-50),round(307-50)))
# janela da data 35% maior: endireita, amplia e gira de volta
c0=(X(515),471.5); q=im.rotate(ang,Image.BICUBIC,center=c0).crop((round(c0[0]-25.5),round(c0[1]-23.5),round(c0[0]+25.5),round(c0[1]+23.5))); w=q.resize((round(q.width*1.35)*4,round(q.height*1.35)*4),Image.LANCZOS)
k=Image.new('L',w.size); ImageDraw.Draw(k).rounded_rectangle([0,0,w.width-1,w.height-1],22,fill=255); w.putalpha(k); g=Image.new('RGBA',(480,480)); g.paste(w,(240-w.width//2,240-w.height//2)); g=g.rotate(-ang,Image.BICUBIC).resize((120,120),Image.LANCZOS)
im.alpha_composite(g,(round(X(513))-60,478-60))
im.save('mostrador_limpo.png')
o=Image.open('src/aviator_aro.png').convert('RGBA'); q=np.array(o); q[717:,:,3]=0; estica(Image.fromarray(q),347.5,1.034).save('aro_limpo.png') if False else None
m1=Image.new('RGBA',(760,760)); m1.paste(Image.fromarray(q),(25,20)); estica(m1,372.5,1.034).save('aro_limpo.png')
h=np.array(Image.open('src/aviator_ponteiro_horas.png').convert('RGBA')); h[:,82:,3]=0; Image.fromarray(h).save('horas.png')
h=np.array(Image.open('src/aviator_ponteiro_minutos.png').convert('RGBA')); h[:,48:,3]=0; Image.fromarray(h).save('minutos.png')
s=np.array(Image.open('src/aviator_ponteiro_segundos.png').convert('RGBA')); print('cubo segundos',[ (np.where((s[...,3]>128)&(s[...,:3].max(2)<70))[i].mean()) for i in (1,0)]); Image.fromarray(s).save('segundos.png')
for n in (1,2,3):   # gira para apontar para cima, com o cubo no centro
    z=np.array(Image.open(f'src/aviator_ponteiro_subdial_{n}.png').convert('RGBA')); A=z[...,3]>128; Y,Q=np.mgrid[:z.shape[0],:z.shape[1]]; am=A&(z[...,0]>150)&(z[...,2]<90); pr=A&(z[...,:3].max(2)<60)&(Y>z.shape[0]*.3)&(Q<55)
    hx,hy=[(np.where(pr)[i].min()+np.where(pr)[i].max())/2 for i in (1,0)]; i=np.argmax(np.where(am,np.hypot(Q-hx,Y-hy),0)); tx,ty=np.where(am)[1].max(),np.where(am)[0].min(); mx,my=Q[am].mean(),Y[am].mean(); w=np.linalg.eigh(np.cov(np.stack([Q[am],Y[am]])))[1][:,1]; g=math.degrees(math.atan2(w[0],-w[1])); g=g if abs(g)<90 else g-math.copysign(180,g); print(n,'cubo',hx,hy,'angulo',round(g,1))
    c=Image.new('RGBA',(300,300)); c.paste(Image.fromarray(z),(round(150-hx),round(150-hy))); c=c.rotate(g,Image.BICUBIC,center=(150,150)); q=np.array(c); am=(q[...,3]>128)&(q[...,0]>150)&(q[...,2]<90); print('   eixo x',round(np.where(am)[1].mean(),1)); c.save(f'sub{n}.png')
Z=Image.new('RGB',(1500,1480),(150,60,150)); e=im.resize((1110,1110),3); Z.paste(e,(0,0),e)
for i,n in enumerate(('sub1','sub2','sub3')): e=Image.open(n+'.png'); Z.paste(e,(1130,i*300),e)
e=im.crop((400,250,740,620)).resize((640,696),3); Z.paste(e,(860,784),e); Z.save('z3.png')
