"""Recria bipes de relogio digital por sintese (sem amostras de terceiros)."""
import numpy as np, scipy.io.wavfile as w, scipy.signal as sg, subprocess
R=44100
def tom(f,ms,harm=(1,0,.22,0,.08)):
    n=int(R*ms/1000); t=np.arange(n)/R; x=sum(a*np.sin(2*np.pi*f*(i+1)*t) for i,a in enumerate(harm) if a and f*(i+1)<18000)
    k=int(R*.003); e=np.ones(n); e[:k]=np.linspace(0,1,k); e[-k:]=np.linspace(1,0,k); return x*e
def sil(ms): return np.zeros(int(R*ms/1000))
def salvar(nome,*p):
    x=np.concatenate([sil(20),*p,sil(60)]); x=x/abs(x).max()*.87; w.write(nome+'.wav',R,(x*32767).astype('int16'))
    subprocess.run(['ffmpeg','-v','error','-y','-i',nome+'.wav','-ac','1','-ar','44100','-b:a','128k','-map_metadata','-1','app/assets/raw/'+nome+'.mp3'],check=True)
def rep(n,a,g): 
    o=[]
    for i in range(n): o+= [a]+([sil(g)] if i<n-1 else [])
    return o
salvar('casio_classico',*rep(2,tom(4096,62),62))          # pi-pi curto e agudo
salvar('casio_robusto',*rep(2,tom(4096,110),90))          # dois bipes mais cheios
salvar('casio_antigo',tom(2048,90),sil(50),tom(4096,90))  # grave e agudo
salvar('aqualand_duplo',*rep(2,tom(3277,150),100))        # mais grave e longo
salvar('aqualand_mergulho',*rep(3,tom(2731,120),70))      # tres bipes de aviso
# grilo: agudo de 4096 Hz picotado em pulsos curtos, em grupos ("cri-cri-cri")
def cri(f,pulsos,liga,pausa): return np.concatenate(rep(pulsos,tom(f,liga),pausa))
salvar('citizen_grilo',*rep(3,cri(4096,4,15.6,15.6),110))
salvar('citizen_grilo_2x',*rep(2,cri(4096,4,15.6,15.6),110))
salvar('citizen_grilo_rapido',*rep(2,cri(4096,10,7.8,7.8),130))
salvar('citizen_grilo_grave',*rep(3,cri(2731,3,20,16),120))
salvar('citizen_trinado',*[tom(4096 if i%2==0 else 3277,31) for i in range(16)])
salvar('casio_alarme',*rep(2,np.concatenate(rep(4,tom(4096,40),40)),110))
salvar('seiko_duplo',*rep(2,tom(2048,75,(1,.15,.3,0,.12)),125))
salvar('timex_triplo',*rep(3,tom(3000,55,(1,.1,.25)),55))
subprocess.run(['ffmpeg','-v','error','-y','-i','beep1.mp3','-c:a','copy','-map_metadata','-1','app/assets/raw/meu_bipe.mp3'],check=True)
