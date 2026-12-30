"""Suunto Core: apaga valores fixos, separa os icones de estado e cria os quadros da bateria e do grafico."""
import numpy as np, json, math
from PIL import Image
im=Image.open('mostrador.png').convert('RGBA'); a=np.array(im).astype(float); H,W=a.shape[:2]; yy,xx=np.mgrid[:H,:W]
L=a[...,:3].mean(2)
# centro do anel de graduacoes: media dos pontos medios dos tracos opostos
c0=np.array([363.5,367.]); r=np.hypot(xx-c0[0],yy-c0[1]); t=np.degrees(np.arctan2(xx-c0[0],c0[1]-yy))%360
P={}
for h in range(1,12):
    m=(r>244)&(r<285)&(abs((t-h*30+180)%360-180)<4)&(L>170); P[h]=np.array([xx[m].mean(),yy[m].mean()])
mid=np.mean([(P[h]+P[h+6])/2 for h in range(1,6)],0); C=[round(float(v),1) for v in mid]
R=np.hypot(xx-C[0],yy-C[1]); T=np.degrees(np.arctan2(xx-C[0],C[1]-yy))%360; m=(R>235)&(R<290)&(L>170)&(abs((T%30+15)%30-15)<3); print('centro',C,'raios',np.percentile(R[m],[2,98]))
# redesenha as graduacoes apagadas exatamente a cada 6 graus
from PIL import ImageDraw
z=(R>240)&(R<279)&(abs((T%30+15)%30-15)>1.6); z&=~((yy<130)&(abs(xx-C[0])<26))
for x0,y0,x1,y1 in ((488,158,528,207),(534,488,564,528),(168,488,202,528),(296,575,440,610)): z&=~((xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1)&(R<262))   # nao morder icones e logotipo
a[z,:3]=(9,9,9)
q=Image.new('RGBA',(W*4,H*4),(58,58,58,0)); d=ImageDraw.Draw(q)
for n in range(60):
    if n%5==0: continue
    g=math.radians(n*6); f=lambda rr,l:((C[0]+rr*math.sin(g)+l*math.cos(g)+.5)*4,(C[1]-rr*math.cos(g)+l*math.sin(g)+.5)*4); d.polygon([f(263,-2.4),f(277,-2.4),f(277,2.4),f(263,2.4)],fill=(58,58,58,255))
b=Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA'); b.alpha_composite(q.resize((W,H),Image.LANCZOS)); a=np.array(b).astype(float)
ret=lambda x0,y0,x1,y1:(slice(y0,y1),slice(x0,x1))
def rec(b): return Image.fromarray(a[ret(*b)].clip(0,255).astype('uint8'),'RGBA')
IC=dict(cadeado=(394,161,430,204),alarme=(441,161,480,204),bluetooth=(490,161,526,206))
for n,b in IC.items():
    q=np.array(rec(b)); q[...,3]=255; Image.fromarray(q).save(f'ic_{n}.png'); d=q.copy(); d[...,:3]=(d[...,:3]*.24).astype('uint8'); Image.fromarray(d).save(f'ic_{n}_apagado.png')
gr=a[ret(205,482,530,548)].copy()
for b in ((192,213,548,280),(151,285,589,427)): a[ret(*b)][...,:3]=0
for n in('cadeado','alarme'): a[ret(*IC[n])][...,:3]*=.24
a[ret(249,173,284,190)][...,:3]=0
def salvar(z,n): Image.fromarray(z.clip(0,255).astype('uint8'),'RGBA').save(n)
bat=(251,174.3,282,188.5)
for i in range(11):
    z=a.copy(); x1=int(251+31*i/10)
    if i: z[ret(251,175,x1,189)][...,:3]=(235,235,235) if i>1 else (235,60,40)
    salvar(z,f'bat{i:02d}.png')
for i in range(25):
    z=a.copy(); g=gr.copy(); lim=205+int(3+317*i/24)-205; apag=np.ones(g.shape[1]); apag[lim:]=.3; g[...,:3]*=apag[None,:,None]; z[ret(205,482,530,548)]=g; salvar(z,f'gra{i:02d}.png')
z=a.copy(); z[ret(205,482,530,548)][...,:3]*=.3; salvar(z,'mostrador_limpo.png'); json.dump(C,open('centro.json','w'))

# versao sem aro: so o visor
import glob
for n in glob.glob('bat[0-9]*.png')+glob.glob('gra[0-9]*.png')+['mostrador_limpo.png']:
    z=np.array(Image.open(n)); z[R>281,:3]=0; Image.fromarray(z).save('int_'+n)
