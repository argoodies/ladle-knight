import numpy as np, json, math
SR=44100
rng=np.random.default_rng(3)
def osc(f,n,typ):
    ph=2*np.pi*f*np.arange(n)/SR
    if typ=='triangle': return 2/np.pi*np.arcsin(np.sin(ph))
    if typ=='square': return np.sign(np.sin(ph))*.6
    if typ=='sawtooth': return (2*((f*np.arange(n)/SR)%1)-1)*.6
    return np.sin(ph)
def tone(f,dur,vol,typ='sine'):
    n=int((dur+.05)*SR); t=np.arange(n)/SR
    g=np.where(t<.006,vol*t/.006,vol*np.exp(np.log(1e-4/max(vol,1e-6))*np.clip((t-.006)/max(dur-.006,1e-3),0,1)))
    g[t>dur]=0; return osc(f,n,typ)*g
def bp_noise(dur,vol,f0,f1,kind='bp',Q=1.1):
    n=int(dur*SR); x=rng.uniform(-1,1,n); y=np.zeros(n)
    fc=f0*(f1/f0)**(np.arange(n)/max(n-1,1))
    x1=x2=y1=y2=0.0
    for i in range(n):
        w=2*math.pi*min(fc[i],SR*.45)/SR; a=math.sin(w)/(2*Q); c=math.cos(w)
        if kind=='bp': b0,b1,b2=a,0,-a
        else: b0=b2=(1-c)/2; b1=1-c
        a0=1+a; a1=-2*c; a2=1-a
        yi=(b0*x[i]+b1*x1+b2*x2-a1*y1-a2*y2)/a0; x2,x1=x1,x[i]; y2,y1=y1,yi; y[i]=yi
    t=np.arange(n)/SR
    g=np.where(t<.012,vol*t/.012,vol*np.exp(np.log(1e-4/max(vol,1e-6))*np.clip((t-.012)/max(dur-.012,1e-3),0,1)))
    return y*g
def mtof(m): return 440*2**((m-69)/12)
def render(ev):
    nm=ev[0]; a=ev[1:]; out=[]   # list of (offset_sec, signal)
    if nm=='sfx':
        f,dur,vol=a[0],a[1],a[2]; typ=a[3] if len(a)>3 and isinstance(a[3],str) else 'sine'; w=a[4] if len(a)>4 else 0
        out.append((w,tone(f,dur,vol,typ)))
    elif nm=='noise':
        dur,vol,f0,f1=a[:4]; w=a[4] if len(a)>4 else 0
        if vol>0: out.append((w,bp_noise(dur,vol,f0,f1)))
    elif nm=='chime' and len(a)>3 and a[3]==2.2: pass   # the game's own background music; the video has its score
    elif nm=='chime':
        m=a[0]; w=a[1] if len(a)>1 else 0; vol=a[2] if len(a)>2 else .2; dec=a[3] if len(a)>3 else 1.6; f=mtof(m)
        out+= [(w,tone(f,dec,vol)),(w,tone(2*f,dec*.45,vol*.3)),(w,tone(4.2*f,.12,vol*.12))]
    elif nm=='bell':
        f=a[0]; vol=a[1] if len(a)>1 else .22
        for r,am,d in [(.5,.55,4.5),(1,1,3.4),(1.19,.55,2.6),(1.5,.32,2),(2,.45,1.5),(2.74,.22,1),(4.07,.1,.45)]: out.append((0,tone(f*r,d,vol*am)))
    elif nm=='ignite':
        vol=a[0]; w=a[1] if len(a)>1 else 0
        out.append((w,bp_noise(.03,.7,6000,3000)))
        for r,am,d in [(1,.22,.55),(2.76,.12,.32),(5.4,.07,.18),(8.93,.04,.1)]: out.append((w,tone(1180*r,d,vol*am)))
        n=bp_noise(.75,vol*1.3,120,600,'lp',1.2); out.append((w+.03,n))
    return out
