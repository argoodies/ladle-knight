import numpy as np, json, wave
SR=44100; M=json.load(open('marks.json')); END=M['end']; N=int(END*SR)+SR
L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def f(m): return 440*2**((m-69)/12)
def add(sig,t,pan=0.0,g=1.0):
    i=int(t*SR); j=min(N,i+len(sig)); s=sig[:j-i]*g
    L[i:j]+=s*np.sqrt((1-pan)/2); R[i:j]+=s*np.sqrt((1+pan)/2)
def env(n,a,d):
    t=np.arange(n)/SR; e=np.minimum(1,t/max(a,1e-4))*np.exp(-t/d); return e
def chime(m,dur=2.5):
    n=int(dur*SR); t=np.arange(n)/SR; fr=f(m)
    s=np.sin(2*np.pi*fr*t)+.35*np.sin(2*np.pi*fr*2.0*t)*np.exp(-t*3)+.18*np.sin(2*np.pi*fr*3.01*t)*np.exp(-t*6)
    return s*env(n,.004,.7)
def bell(m,dur=4):
    n=int(dur*SR); t=np.arange(n)/SR; fr=f(m)
    s=sum(a*np.sin(2*np.pi*fr*r*t)*np.exp(-t*k) for a,r,k in [(1,1,.6),(.5,2.76,1.4),(.3,5.4,2.6),(.15,8.9,4)])
    return s*np.minimum(1,t/.003)
def pad(ms,dur,att=1.2,rel=1.5):
    n=int(dur*SR); t=np.arange(n)/SR
    s=np.zeros(n)
    for m in ms:
        for d in (-.12,.0,.12):
            fr=f(m)*2**(d/12); s+=np.sin(2*np.pi*fr*t+rng.uniform(0,6))+.25*np.sin(2*np.pi*2*fr*t)
    e=np.minimum(1,t/att)*np.minimum(1,(dur-t)/rel).clip(0)
    return s*e/len(ms)/3
def bass(m,dur=.5):
    n=int(dur*SR); t=np.arange(n)/SR; fr=f(m)
    s=np.sin(2*np.pi*fr*t)+.4*np.sin(2*np.pi*2*fr*t)*np.exp(-t*8)
    return s*env(n,.005,dur*.6)
def kick():
    n=int(.45*SR); t=np.arange(n)/SR; fr=45+90*np.exp(-t*30); ph=2*np.pi*np.cumsum(fr)/SR
    return np.sin(ph)*np.exp(-t*7)
def noise(dur,dec,lp=None):
    n=int(dur*SR); x=rng.standard_normal(n)
    if lp:
        X=np.fft.rfft(x); fr=np.fft.rfftfreq(n,1/SR); X*= 1/(1+(fr/lp)**2); x=np.fft.irfft(X,n)
        x/=np.abs(x).max()+1e-9
    t=np.arange(n)/SR; return x*np.exp(-t/dec)
def tom(m):
    n=int(.5*SR); t=np.arange(n)/SR; fr=f(m)*(1+.5*np.exp(-t*25)); ph=2*np.pi*np.cumsum(fr)/SR
    return np.sin(ph)*np.exp(-t*6)
BPM=100; B=60/BPM
# --- calm section: 0 .. fight1
c0, c1 = 0.0, M['fight1']
chords=[[62,66,69,73,76],[59,62,66,69,73],[55,59,62,66,69],[57,61,64,67,71]]   # Dmaj9 Bm9 Gmaj9 A13ish
bars=int((c1-c0)/(4*B))+1
for b in range(bars):
    t=c0+b*4*B; add(pad(chords[b%4],4*B+1.4,att=.9),t,0,.32)
    add(bass(chords[b%4][0]-24,4*B),t,0,.35)
mel=[74,76,78,81, 78,76,74,73, 71,74,78,76, 74,73,71,69, 69,71,73,76, 74,71,69,66]
for k in range(int((c1-.8)/(B/2))):
    m=mel[k%len(mel)]; t=c0+.6+k*B/2
    if t<c1-.2: add(chime(m+12 if k%8==7 else m),t,(k%3-1)*.4,.22)
# meteor shimmer ~1.0s
#for k in range(14): add(chime(86+k%7*2,1.2),.85+k*.035,.5-k*.07,.06)
# --- fight: fight1 .. jungle
f0,f1=M['fight1'],M['jungle']
add(noise(1.2,.5,6000),f0-.05,0,.25); add(kick(),f0,0,.9)
dm=[[50,53,57],[46,50,53],[48,52,55],[45,49,52]]   # Dm Bb C A
beat=int((f1-f0)/B)
for i in range(beat):
    t=f0+i*B; bar=i//4
    add(kick(),t,0,.75 if i%2==0 else .5)
    if i%4 in (1,3): add(noise(.25,.06,3500),t,.1,.28)
    for h in range(2): add(noise(.05,.015,9000),t+h*B/2,-.3,.06)
    root=dm[bar%4][0]-12
    for h in range(2): add(bass(root if h==0 else root+12,B/2),t+h*B/2,0,.4)
    arp=dm[bar%4]+[dm[bar%4][0]+12]
    for h in range(4): add(chime(arp[(i*4+h)%4]+12,.5),t+h*B/4,(h-1.5)*.3,.09)
    if i%4==0: add(pad([m+12 for m in dm[bar%4]],4*B+.5,att=.3,rel=.5),t,0,.22)
# second fight: toms fill & accent
t2=M['fight2']
for k,m in enumerate([50,47,45,43]): add(tom(m),t2-.45+k*.11,(k-1.5)*.3,.5)
add(noise(1.4,.6,7000),t2,0,.28)
for i in range(int((f1-t2)/B)):
    t=t2+i*B
    if i%2: add(tom(43),t+B/2,.2,.3)
# riser into pillar
n=int(1.6*SR); tt=np.arange(n)/SR; rs=noise(1.6,9,2500)*(tt/1.6)**2; add(rs,f1-1.6,0,.35)
# --- pillar
add(kick(),f1,0,1); add(tom(31),f1,0,.8); add(noise(2.5,1.0,8000),f1,0,.35)
add(pad([50,57,62,66,69,74],M['poster']-f1+1.5,att=.2,rel=1.2),f1,0,.42)
# --- poster: resolution
p0=M['poster']+.3
add(pad([50,57,62,66,69,73,76],END-p0+.2,att=.6,rel=2.4),p0,0,.42)
add(bass(38,3),p0,0,.45)
for k,m in enumerate([74,78,81,85,86]): add(bell(m,4),p0+.25+k*.32,(k-2)*.25,.16)
add(bell(62,5),p0,0,.18)
# master
mx=max(np.abs(L).max(),np.abs(R).max()); L/=mx/0.89; R/=mx/0.89
S=np.load('sfx.npy')[:len(L)]
if len(S)<len(L): S=np.pad(S,(0,len(L)-len(S)))
tt=np.arange(len(L))/SR; duck=1-0.45*np.clip((tt-M['fight1']+.2)/.4,0,1)*np.clip((M['jungle']+.2-tt)/.4,0,1)
S=S/np.abs(S).max()*0.85
L=np.tanh((L*duck+S)*1.1)*0.92; R=np.tanh((R*duck+S)*1.1)*0.92
n=int(END*SR); fo=int(1.6*SR); L=L[:n]; R=R[:n]; ramp=np.linspace(1,0,fo); L[-fo:]*=ramp; R[-fo:]*=ramp
fi=int(.3*SR); L[:fi]*=np.linspace(0,1,fi); R[:fi]*=np.linspace(0,1,fi)
st=(np.stack([L,R],1)*32767).astype(np.int16)
w=wave.open('music.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes()); w.close(); print('ok',END)
