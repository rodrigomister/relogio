import json
T=[34,38,30]; C=(659,677.5)
def cfg(slug,img,k):
    X=lambda x:round(240+(x-C[0])*k,1); Y=lambda y:round(240+(y-C[1])*k,1); s=lambda v:round(v*k,2)
    def it(tipo,x,y,h,**o): return dict(tipo=tipo,x=X(x),y=Y(y),altura=s(h),cor=T,**o)
    fixo=[it('relogio',806,794,51,largura=s(29),espaco=s(6)),it('segundo',806,864,51,largura=s(29),espaco=s(6))]
    P=[[it('semana',362,698,58)]+[it('dia',800,700,55,largura=s(28),espaco=s(6)),it('lcd',864,700,55,texto='-'),it('mes',893,700,55,largura=s(28),espaco=s(6))]+fixo]
    for n,d in (('BAT','bateria'),('STP','passos'),('BPM','batimentos')): P.append([it('lcd',362,698,58,texto=n),it(d,800,700,55,largura=s(27),espaco=s(6),w=s(178),alinhar='CENTER_H')]+fixo)
    q=lambda x,y:[X(x/2+190),Y(y/2+190)]
    return dict(nome={'BlueAngels':'Blue Angels','BlueAngelsSemAro':'Blue Angels sem aro'}[slug],slug=slug,revisao=1,tamanhos=[48],fundo=[dict(img=img,centro=[660,660],escala=k)],
     ponteiros=dict(hora=dict(img='horas.png',centro=[100,400],comprimento=s(318)),minuto=dict(img='minutos.png',centro=[100,400],comprimento=s(424)),segundo=dict(img='segundos.png',centro=[100,400],comprimento=s(430))),
     ponteiros_extra=[dict(img='p_amarelo.png',centro=[100,400],comprimento=s(122),em=q(942,563),dado='minuto',max=60),dict(img='p_branco.png',centro=[100,400],comprimento=s(92),em=q(942,563),dado='hora24',max=24),
      dict(img='p_amarelo.png',centro=[100,400],comprimento=s(76),em=q(495,751),dado='bateria',inicio=-85,giro=102),dict(img='p_branco.png',centro=[100,400],comprimento=s(66),em=q(1405,755),dado='passos')],
     paginas=P,toque=[X(320),Y(670),s(680),s(285)],
     aod=dict(mascara='claro',img='aod.png',cor=[86,86,86],raio_min=s(340),raio_max=s(452),excluir=[[X(x),Y(y),s(w),s(h)] for x,y,w,h in ((555,302,210,45),(328,508,36,64),(955,508,36,64),(525,1013,260,31))]),
     previa=dict(h=10,m=9,s=36,h24=True,meta_passos=10000,valores=dict(STEP='6800',BATTERY='80',HEART='72')))
for a in (('BlueAngels','mostrador_limpo.png',.3664),('BlueAngelsSemAro','mostrador_interno.png',.4965)): json.dump(cfg(*a),open(a[0]+'.json','w'),indent=1)
