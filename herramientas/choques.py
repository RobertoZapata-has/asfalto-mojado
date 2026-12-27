# Arma son/choques.mp3 con grabaciones de dominio público (ver CREDITOS.md). Uso: choques.py <crash.pack de rallybench>
import sys,json,subprocess,numpy as np
from scipy.io import wavfile
from scipy import signal as sg
b=open(sys.argv[1],'rb').read();n=int.from_bytes(b[4:8],'little');h=json.loads(b[8:8+n]);open('/tmp/so/c.ogg','wb').write(b[8+n:]);subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/so/c.ogg','-ac','1','-ar','48000','/tmp/so/c.wav'],check=True)
R,x=wavfile.read('/tmp/so/c.wav');x=x.astype('f')/32768;AT=h['meta']['at'];T=lambda k,i=0:x[AT[k][i][0]:AT[k][i][0]+AT[k][i][1]].copy()
def mez(*l): # (señal, ganancia, retraso s, velocidad)
    o=[]
    for s,g,d,v in l:
        if v!=1:s=np.interp(np.arange(0,len(s)-1,v),np.arange(len(s)),s)
        o.append((s*g/max(1e-6,np.abs(s).max()),int(d*R)))
    m=max(len(s)+d for s,d in o);y=np.zeros(m,'f')
    for s,d in o:y[d:d+len(s)]+=s
    return y
def cierra(y,seg,pico=.92,sat=1.5):
    y=sg.sosfilt(sg.butter(2,38/(R/2),'high',output='sos'),y);y=np.tanh(y/np.abs(y).max()*sat);y=y[:int(seg*R)];k=int(.12*R);y[-k:]*=np.linspace(1,0,k)**2;return (y/np.abs(y).max()*pico).astype('f')
S={}
for i in range(3):
    S[f'auto1{i}']=cierra(mez((T('crumple_soft',i),1,0,1),(T('bounce_bumper',i),.45,.01,1),(T('part_loose',i),.18,.06,1)),.75,.62)
    S[f'auto2{i}']=cierra(mez((T('crumple_mid',i),1,0,.97),(T('hit_ground_mid',i),.45,0,1),(T('bounce_bonnet',i),.35,.03,1),(T('glass_fall_road',i),.12,.10,1)),1.05,.82)
    S[f'auto3{i}']=cierra(mez((T('crumple_hard',i),1,0,.92),(T('hit_ground_hard',i),.65,0,.9),(T('roof_crush_hard',i),.55,.02,1),(T('glass_lamp',i),.40,.03,1),(T('glass_fall_road',i+1),.24,.16,1),(T('part_loose',i),.25,.35,1)),1.6,.95,2)
    S[f'riel1{i}']=cierra(mez((T('hit_sign',i),1,0,1.0),(T('hit_asphalt_soft',i),.6,0,1)),.7,.60)
    S[f'riel2{i}']=cierra(mez((T('hit_sign',i+1),1,0,.80),(T('hit_asphalt_hard',i),.8,0,1),(T('crumple_soft',i),.5,.01,1)),1.1,.86,1.8)
S['caida']=cierra(mez((T('hit_ground_hard',1),1,0,.85),(T('crumple_soft',3),.35,.01,.9),(T('part_loose',2),.25,.05,1)),.8,.8)
for k,ks,v in(('roce',('loop_scrape_stone','loop_drag'),1.25),):
    a=T(ks[0]);c=T(ks[1]);m=min(len(a),len(c),int(3.2*R));y=mez((a[:m],1,0,v),(c[:m],.45,0,v));y=sg.sosfilt(sg.butter(1,[500/(R/2),9000/(R/2)],'band',output='sos'),y);f=int(.25*R);y=y/np.abs(y).max();z=y[:-f].copy();t=np.linspace(0,1,f);z[:f]=z[:f]*np.sqrt(t)+y[-f:]*np.sqrt(1-t);S[k]=np.tanh(z*2)*.6
o=[np.zeros(int(.2*R),'f')];F={};p=len(o[0])
for k,y in S.items():
    F[k]=[round(p/R,4),round(len(y)/R,4)]
    if k=='roce':y=np.concatenate([y,y[:int(.1*R)]])
    g=np.zeros(int(.12*R),'f');o+= [y,g];p+=len(y)+len(g)
y=np.concatenate(o);wavfile.write('/tmp/so/o.wav',R,(y*32000).astype('i2'));subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/so/o.wav','-c:a','libmp3lame','-b:a','96k','/home/claude/asfalto-mojado/son/choques.mp3'],check=True);json.dump(F,open('/tmp/so/fx.json','w'));print(json.dumps(F));
for k,y in S.items():
    f=np.abs(np.fft.rfft(y));print(k,'dur',round(len(y)/R,2),'centro Hz',int((f*np.fft.rfftfreq(len(y),1/R)).sum()/f.sum()),'rms',round(float(np.sqrt((y**2).mean())),3))
