# nieve y roca: relieve con ruido periódico y luz rasante
import numpy as np,cv2
rg=np.random.default_rng(3);N=1024;fr=np.fft.fftfreq(N)*N;FX,FY=np.meshgrid(fr,fr);F=np.hypot(FX,FY);F[0,0]=1
def ru(b,lo=0,hi=1e9,an=1,ang=0):
    c,s=np.cos(ang),np.sin(ang);G=np.hypot((FX*c+FY*s)*an,(-FX*s+FY*c)/an);G[0,0]=1
    z=np.fft.ifft2(np.fft.fft2(rg.normal(0,1,(N,N)))*G**-b*((F>=lo)&(F<=hi))).real;return (z-z.mean())/z.std()
def suave(h,s):return np.fft.ifft2(np.fft.fft2(h)*np.exp(-2*(np.pi*F*s/N)**2)).real
def luz(h,k,el=.55):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*k;n=1/np.sqrt(gx*gx+gy*gy+1);return np.clip((-gx*.6-gy*.55+1)*n*el+(1-el),0,2)
h=ru(1.7,2,60)*1.0+ru(1.2,6,90,2.6,.5)*.55+ru(.6,60,300)*.10
rip=np.sin((h*2.2)+(np.arange(N)[None,:]/N*2*np.pi*14)+ru(2,1,8)*1.6)*.10*(ru(2,1,6)>-.2);h=h+suave(rip,2)
l=luz(h,2.6);v=.80*l+.018*ru(0,200,512);im=v[...,None]*(np.array([1.0,.965,.925])+(np.clip(1-l,0,.5)*.35)[...,None]*np.array([.35,.05,-.25]));im[rg.random((N,N))>.9988]=1.05
im=im/np.percentile(im,99.3)*.98;cv2.imwrite('pl_nieve.png',(np.clip(im,0,1)*255).astype(np.uint8))
yy,xx=np.mgrid[0:N,0:N];n=230;pts=rg.random((n,2))*N;D0=np.full((N,N),1e9);D1=D0.copy();X=(xx+ru(1.6,3,60)*16)%N;Y=(yy+ru(1.6,3,60)*16)%N;idv=np.zeros((N,N),int)
for i,(px,py) in enumerate(pts):
    dx=np.abs(X-px);dx=np.minimum(dx,N-dx);dy=np.abs(Y-py);dy=np.minimum(dy,N-dy)*1.7;d=np.hypot(dx,dy);m=d<D0;D1=np.where(m,D0,np.minimum(D1,d));idv=np.where(m,i,idv);D0=np.where(m,d,D0)
gr=np.clip((D1-D0)/9,0,1);alt=rg.random(n)[idv];ti=rg.normal(0,1,(n,2))[idv];dx=((X-pts[idv,0]+N/2)%N-N/2);dy=((Y-pts[idv,1]+N/2)%N-N/2)
h=suave(alt*9+(ti[...,0]*dx+ti[...,1]*dy)*.09+gr*7+ru(1.5,4,200)*3.2+np.abs(ru(1.2,8,260))*2.2+ru(.7,60,400)*.7,1.0)
l=luz(h,.55,.7);c1,c2,c3=np.array([.42,.44,.47]),np.array([.36,.41,.48]),np.array([.49,.50,.51]);t=np.clip(ru(1.5,1,30)*.25+alt*.7,0,1)[...,None];col=np.where(t<.45,c1*(1-t/.45)+c2*t/.45,c2*(1-(t-.45)/.6)+c3*(t-.45)/.6)
im=col*(l*1.05)[...,None]*(.42+.58*gr)[...,None]*(1+.06*ru(.4,30,400))[...,None];cv2.imwrite('pl_roca.png',(np.clip(im*1.15,0,1)*255).astype(np.uint8))
# arena con ondas de viento
fx=np.arange(N)/N*2*np.pi;war=ru(2.2,1,7)*2.1+ru(1.8,5,30)*.35;fase=np.add.outer(fx*17,fx*5)+war;rip=(np.sin(fase)+.28*np.sin(2*fase+.9))*(.55+.45*np.clip(ru(2,1,5)*.6+.5,0,1))
h=rip*1.5+ru(1.8,2,40)*1.5+ru(.5,80,450)*.16;l=luz(h,.42,.62);v=l+.045*ru(0,150,512);im=np.clip(v,0,2)[...,None]*np.array([.62,.76,.90]);im*=(1+.06*ru(1.6,1,12))[...,None];gr=rg.random((N,N));im[gr>.9975]*=.55;im[gr<.0012]*=1.25;im=im/np.percentile(im,99.6)
cv2.imwrite('pl_arena.png',(np.clip(im,0,1)*255).astype(np.uint8))
