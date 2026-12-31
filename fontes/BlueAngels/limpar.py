"""Blue Angels: reconstroi o centro do mostrador sem os ponteiros e digitos desenhados, usando as pecas soltas."""
import numpy as np, math, scipy.ndimage as nd
from PIL import Image, ImageDraw
P=lambda n:Image.open(f'src/blue_angels_{n}.png').convert('RGBA')
m=P('mostrador_completo'); im=m.resize((m.width*2,m.height*2),Image.LANCZOS); o=np.array(im).astype(float); a=o.copy(); H,W=a.shape[:2]; yy,xx=np.mgrid[:H,:W]
q=lambda x,y:(x/2+190,y/2+190)                       # medidas tiradas da ampliacao 4x a partir de (95,95)
C=q(938,975); R=np.hypot(xx-C[0],yy-C[1])*2; T=np.degrees(np.arctan2(xx-C[0],C[1]-yy))%360; rng=np.random.default_rng(8); L=o[...,:3].max(2)
ret=lambda x0,y0,x1,y1:(xx>=x0/2+190)&(xx<x1/2+190)&(yy>=y0/2+190)&(yy<y1/2+190)
def poli(p):
    g=Image.new('L',(W,H)); ImageDraw.Draw(g).polygon([q(*v) for v in p],fill=255); return np.asarray(g)>0
# fundo escuro: cor mediana de cada raio, so com pixels escuros
pf=np.array([np.median(o[(R>=r)&(R<r+10)&(L<75)][:,:3],0) for r in range(400,900,10)]); pf=nd.uniform_filter1d(pf,2,axis=0)
idx=np.clip((R-400)/10,0,len(pf)-1); ruido=nd.gaussian_filter(rng.normal(0,1,(H,W)),.7)*2
base=np.stack([np.interp(idx,np.arange(len(pf)),pf[:,k]) for k in range(3)],2)+ruido[...,None]; d=R<808; a[d,:3]=base[d]
def por(img,cx,cy,larg,alt=None,cut=None,chave=False):
    i=img.crop(cut) if cut else img; w=round(larg/2); h=round((alt or larg*i.height/i.width)/2); i=i.resize((w,h),Image.LANCZOS); z=np.array(i).astype(float)
    if chave: z[...,3]=np.clip((z[...,:3].max(2)-70)/90,0,1)*255
    b=Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA'); x,y=q(cx,cy); b.alpha_composite(Image.fromarray(z.astype('uint8'),'RGBA'),(round(x-w/2),round(y-h/2))); a[:]=np.array(b)
def disco(n,box):   # recorta o disco e descarta a sombra quadrada
    i=P(n).crop(box); k=Image.new('L',(i.width*4,i.height*4)); ImageDraw.Draw(k).ellipse([2,2,k.width-3,k.height-3],fill=255); i.putalpha(Image.fromarray(np.minimum(np.array(i)[...,3],np.array(k.resize(i.size,Image.LANCZOS))))); return i
por(disco('subdial_radio',(2,2,163,159)),492,752,424); por(disco('subdial_direito',(2,2,162,158)),1405,755,384); por(disco('subdial_24h',(2,3,190,192)),942,560,664)
# marcadores e numeros grandes: voltam da arte; 2 e 7 horas estavam sob os ponteiros e sao espelho de 10 e 5
esp=o[:, np.clip(np.round(2*C[0]-xx[0]).astype(int),0,W-1)]
def ang(c,l): return abs((T-c+180)%360-180)<l
def cola(src,m): s=src[...,:3]; k=(np.clip((s.max(2)-110)/60,0,1)*m*(s[...,0]-s[...,2]<75))[...,None]; a[...,:3]=a[...,:3]*(1-k)+s*k
for h,l,r0 in ((30,8,690),(90,9,695),(150,8,690),(180,8,735),(240,8,690),(270,9,700),(300,8,690),(330,8,690)): cola(o,ang(h,l)&(R>r0)&(R<812))
cola(o,ret(820,60,1060,217)&(R<900))
for c,l in ((60,10.5),(210,7.5)): z=ang(c,l)&(R>=690)&(R<893); a[z,:3]=np.where((R<808)[...,None],a[...,:3],esp[...,:3])[z]; cola(esp,ang(c,l)&(R>690)&(R<812))
# visores: moldura da arte, digitos apagados
VIS=[[(270,975),(690,975),(690,1172),(270,1172)],[(1192,975),(1600,975),(1600,1330),(1440,1507),(1192,1507)]]
for p in VIS: z=poli(p); a[z]=o[z]
def limpa(p):
    z=poli(p); s=a[...,:3]; bad=nd.binary_dilation((s.mean(2)<118)&z,iterations=6)&z; ok=(z&~bad).astype(float); w=nd.gaussian_filter(ok,16)+1e-6; f=np.stack([nd.gaussian_filter(s[...,k]*ok,16)/w for k in range(3)],2)+ruido[...,None]*.6; s[bad]=f[bad]
limpa([(296,1002),(664,1002),(664,1146),(296,1146)]); limpa([(1222,1002),(1572,1002),(1572,1142),(1222,1142)]); limpa([(1222,1178),(1572,1178),(1572,1310),(1420,1478),(1222,1478)])
por(P('painel_listrado'),939,1069,498,178,cut=(5,5,134,71))
cola(o,ret(375,1180,712,1332)); cola(o,ret(686,1656,1180,1712)&(R>560))
por(P('logos'),540,1404,392,cut=(39,68,294,120),chave=True); por(P('modos'),938,1420,138*3.3,cut=(11,5,152,157),chave=True)
# o centro dos ponteiros nao coincide com o do aro na arte: desloca aos poucos entre os dois, na faixa do vidro
N=1320; gy,gx=np.mgrid[:N,:N]; rr=np.hypot(gx-660,gy-660); w=np.clip((rr-455)/95,0,1); w=w*w*(3-2*w); A=(654.5,661.5)
sx=gx-660+C[0]*(1-w)+A[0]*w; sy=gy-660+C[1]*(1-w)+A[1]*w; pre=a.copy(); pre[...,:3]*=pre[...,3:]/255
z=np.stack([nd.map_coordinates(pre[...,k],[sy,sx],order=1) for k in range(4)],2); z[...,:3]/=np.maximum(z[...,3:],1)/255
sai=Image.fromarray(z.clip(0,255).astype('uint8'),'RGBA'); sai.save('mostrador_limpo.png'); z=np.array(sai); z[rr>484,3]=0; Image.fromarray(z).save('mostrador_interno.png')
y=np.array(sai); tt=np.degrees(np.arctan2(gx-660,660-gy))%360; num=np.zeros(rr.shape,bool)
for c in (90,180,270): num|=abs((tt-c+180)%360-180)<8
y[(~num&(rr<424))|(rr<340)|(rr>452)]=[0,0,0,255]; Image.fromarray(y).save('aod.png')
# ponteiros: tira a sombra retangular em volta
def ponteiro(n,sai,hub,giro=0,amarelo=False,corte=None):
    i=np.array(P(n)); s=i[...,:3].astype(float); k=(s[...,0]>135)&(s[...,0]-s[...,2]>70) if amarelo else s.mean(2)>165
    k&=i[...,3]>150
    if corte: k&=corte(*np.mgrid[:i.shape[0],:i.shape[1]])
    l,c=nd.label(k); k=l==1+np.argmax(nd.sum(k,l,range(1,c+1))); al=nd.gaussian_filter(nd.binary_dilation(k).astype(float),.6)*255; i[...,3]=np.minimum(al,255); s2=s.copy()
    ix=nd.distance_transform_edt(~k,return_distances=False,return_indices=True); i[...,:3]=s2[ix[0],ix[1]]
    c=Image.new('RGBA',(600,700)); c.paste(Image.fromarray(i),(300-round(hub[0]),400-round(hub[1]))); c=c.rotate(giro,Image.BICUBIC,center=(300,400)); z=np.array(c)[...,3]>128; ys,xs=np.where(z); print(sai,'topo',ys.min(),'x na ponta',xs[ys<ys.min()+4].mean(),'x',xs.min(),xs.max(),'base',ys.max())
    c.crop((200,0,400,560)).save(sai)
ponteiro('horas','horas.png',(33.3,186.7),corte=lambda y,x:~((y>190)&(x<17))); ponteiro('minutos','minutos.png',(22,255),6.5); ponteiro('segundos','segundos.png',(18,241),amarelo=True)
ponteiro('ponteiro_branco','p_branco.png',(17.5,62)); ponteiro('ponteiro_amarelo','p_amarelo.png',(18.5,72.5),amarelo=True)
Z=Image.new('RGB',(1500,1000),(90,90,90)); e=sai.crop((180,180,1140,1160)).resize((980,1000)); Z.paste(e,(0,0),e)
for n,x in (('horas',960),('minutos',1080),('segundos',1200),('p_branco',1290),('p_amarelo',1370)): e=Image.open(n+'.png'); Z.paste(e,(x-20,300),e)
Z.save('z3.png'); y=Image.new('RGB',(1500,1000),(90,90,90)); f=sai.crop((700,200,1160,700)).resize((920,1000)); y.paste(f,(0,0),f)
for n,x in (('horas',930),('minutos',1200)): e=Image.open(n+'.png').crop((50,140,150,440)).resize((300,900)); y.paste(e,(x-20,50),e)
y.save('z4.png')
