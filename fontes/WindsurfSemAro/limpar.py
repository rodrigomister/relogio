"""Limpa a arte: apaga os digitos fixos dos visores, tira a sujeira do aro e cria os 15 quadros da barra de segundos."""
import numpy as np, scipy.ndimage as nd
from PIL import Image, ImageDraw
im=np.array(Image.open('mostrador.png').convert('RGBA')).astype(float); rgb=im[...,:3]
H,W=rgb.shape[:2]; yy,xx=np.mgrid[:H,:W]
def apagar(reg,poly=None):
    x0,y0,x1,y1=reg; s=rgb[y0:y1,x0:x1]; L=s.mean(2)
    bad=nd.binary_dilation(L<105,iterations=5)
    ok=(~bad).astype(float); g=12
    w=nd.gaussian_filter(ok,g)+1e-6; f=np.stack([nd.gaussian_filter(s[...,k]*ok,g)/w for k in range(3)],2)
    f+=np.random.default_rng(1).normal(0,1.2,s.shape[:2])[...,None]
    m=nd.gaussian_filter(bad.astype(float),.8)[...,None]; m=np.where(bad[...,None],np.maximum(m,.999),m); rgb[y0:y1,x0:x1]=s*(1-m)+f*m
apagar((474,306,602,376)); apagar((154,510,232,542)); apagar((215,527,503,633))
# barra: mascara de cada segmento
r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
seg=[]
X=[(140.7,167.6),(170.8,197.6),(200.4,226),(229.6,255.4),(259,285.5),(289,315.4),(319,345.2),(349,375.2),(379,405.2),(409,435)]
for i,(a,z) in enumerate(X):
    q=8; m=Image.new('L',((W)*2,(H)*2)); d=ImageDraw.Draw(m)
    t=lambda x:360+(139.5+((x-110)*3-447)*.0795)/3 if x>255 else 360+(117+max(0,(x-140)*3)*.062)/3
    d.polygon([(a*2,t(a)*2),(z*2,t(z)*2),(z*2,(360+328/3)*2),(a*2,(360+328/3)*2)],fill=255)
    seg.append(np.asarray(m.resize((W,H),Image.LANCZOS)).astype(float)/255)
seg=[nd.gaussian_filter(nd.binary_dilation(m>.4,iterations=1).astype(float),.4) for m in seg]
area=(xx>430)&(xx<620)&(yy>400)&(yy<640)
for cond in ((b>45)&(b-r>35),(g>45)&(g-r>30)&(g-b>30)):
    lab,n=nd.label(nd.binary_erosion(cond&area,iterations=1)); sz=nd.sum(np.ones_like(lab),lab,range(1,n+1)); top=np.argsort(sz)[::-1][:2]+1
    cs=sorted(top,key=lambda k:nd.center_of_mass(lab==k)[0]+ .5*nd.center_of_mass(lab==k)[1]); print([int(sz[k-1]) for k in cs],[nd.center_of_mass(lab==k) for k in cs])
    for k in cs: seg.append(nd.gaussian_filter(nd.binary_dilation(lab==k,iterations=2).astype(float),.5))
# acende os 4 primeiros (na arte vinham apagados) com o mesmo laranja dos demais
ref=rgb[415:462,262:283].mean(1)
for i in range(4):
    m=nd.binary_erosion(seg[i]>.5,iterations=1).astype(float)[...,None]; y=np.clip(yy,405,466); c=np.stack([np.interp(y,np.arange(415,462),ref[:,k]) for k in range(3)],2)
    rgb[:]=rgb*(1-m)+c*m
for i in range(1,5):   # separadores entre eles
    x0,x1=X[i-1][1],X[i][0]; m=((xx>=x0-.3)&(xx<=x1+.3)&(yy>398)&(yy<470))[...,None]; rgb[:]=np.where(m,np.array([12,8,7]),rgb)
def salvar(a,n): Image.fromarray(np.concatenate([a,im[...,3:]],2).clip(0,255).astype('uint8'),'RGBA').save(n)
salvar(rgb,'mostrador_limpo.png')
a=rgb.copy()
for i in range(15):
    # LCD nunca veda 100%: o segmento escurece, mas deixa passar um pouco da cor
    if i: m=seg[i-1][...,None]; a=a*(1-m)+(rgb*.27+np.array([13,13,13]))*m
    salvar(a,f'barra{i:02d}.png')
# de 30 a 60 s as cores voltam, da esquerda para a direita: n acesos, resto escuro
esc=a.copy(); a=esc.copy()
for i in range(14):
    if i: m=seg[i-1][...,None]; a=a*(1-m)+rgb*m
    salvar(a,f'volta{i:02d}.png')
# octogono SEC 1/10: 10 segmentos de 36 graus. 5 s apagando e 5 s acendendo, um a cada meio segundo, a partir do .00
Q=8; x0,y0=115,145; N=200*Q
def pol(pts,f=0):
    k=Image.new('L',(N,N)); ImageDraw.Draw(k).polygon([(x/6*Q,y/6*Q) for x,y in pts],fill=255); return np.asarray(k)>0
fora=pol([(292,92),(916,92),(1115,292),(1115,914),(912,1107),(292,1107),(93,912),(93,292)]); dentro=pol([(365, 212), (877, 212), (1000, 335), (1000, 843), (877, 966), (365, 966), (242, 843), (242, 335)])
vy,vx=np.mgrid[:N,:N]; cx,cy=604/6*Q,599/6*Q; tt=np.degrees(np.arctan2(vx-cx,cy-vy))%360; dist=np.hypot(vx-cx,vy-cy)
b=np.round(tt/36)*36; fio=dist*np.abs(np.sin(np.radians(tt-b)))<1.15*Q; anel=fora&~dentro
red=lambda k:np.asarray(Image.fromarray((k*255).astype('uint8')).resize((200,200),Image.LANCZOS)).astype(float)/255
cel=[red(anel&~fio&(np.floor(tt/36)==i)) for i in range(10)]; AN=red(anel)
gr=np.random.default_rng(3).normal(0,1.3,(200,200))[...,None]; prof=nd.gaussian_filter(anel.astype(float),2*Q)[::Q,::Q][...,None]
aceso=np.array([196,206,190])*(.72+.3*np.clip((prof-.45)/.4,0,1))+gr; apagado=aceso*.15+np.array([10,11,11]); base=rgb.copy()
for n in range(20):
    lit=[(i>=n) if n<10 else (i<n-10) for i in range(10)]; z=base[y0:y0+200,x0:x0+200].copy(); z=z*(1-AN[...,None])+np.array([9,9,9])*AN[...,None]
    for i in range(10): z=z*(1-cel[i][...,None])+(aceso if lit[i] else apagado)*cel[i][...,None]
    b2=base.copy(); b2[y0:y0+200,x0:x0+200]=z; salvar(b2,f'oct{n:02d}.png')
r=np.array(Image.open('aro.png').convert('RGBA')); z=r[166:182,96:108]; k=z[...,:3].mean(2)>40; z[k&(z[...,3]>0),:3]=(8,8,8); Image.fromarray(r).save('aro_limpo.png')
S=Image.new('RGB',(1500,1250))
for i,n in enumerate(('barra00.png','barra07.png','barra12.png','barra14.png')):
    q=Image.open(n); t=Image.new('RGBA',q.size,(0,0,0,255)); t.alpha_composite(q); S.paste(t.crop((110,290,650,650)).convert('RGB').resize((750,500),3),(i%2*750,i//2*510))
q=Image.open('aro_limpo.png'); S.paste(q.crop((40,100,200,260)).convert('RGB').resize((230,230)),(0,1020)); S.save('z3.png')
