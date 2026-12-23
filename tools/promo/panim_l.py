import sys
LG=sys.argv[1]
import numpy as np
from PIL import Image
W,H=1080,1920; N=180; rng=np.random.default_rng(7)
P=np.asarray(Image.open(f'/tmp/poster3/poster_g5_{LG}.png').convert('RGB').resize((W,H),Image.LANCZOS)).astype(np.float32)
r,g,b=P[...,0],P[...,1],P[...,2]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
fire=np.clip((r-b-60)/80,0,1)*np.clip((r-90)/80,0,1)*(yy<1150)          # warm pixels in the scene half
lum=(r+g+b)/3
title=np.clip((lum-150)/80,0,1)*((yy>1240)&(yy<1530)&(xx>280)&(xx<760))   # the white wordmark
# embers
E=55; ex=rng.uniform(600,820,E); ey=rng.uniform(300,1060,E); ev=rng.uniform(2.5,6,E); ph=rng.uniform(0,6.3,E); es=rng.uniform(1.8,3.6,E); el=rng.uniform(0,1,E)
F=10; fx=rng.uniform(40,1040,F); fy=rng.uniform(450,1100,F); fp=rng.uniform(0,6.3,F)
def glow(acc,x,y,s,col,a):
    x0,x1=int(max(0,x-4*s)),int(min(W,x+4*s+1)); y0,y1=int(max(0,y-4*s)),int(min(H,y+4*s+1))
    if x0>=x1 or y0>=y1: return
    d2=(xx[y0:y1,x0:x1]-x)**2+(yy[y0:y1,x0:x1]-y)**2
    acc[y0:y1,x0:x1]+=a*np.exp(-d2/(2*s*s))[...,None]*np.array(col,np.float32)/255
for i in range(N):
    t=i/30
    # the pillar sways: rows shift sideways, more toward the top
    amp=(1-np.clip(yy/1100,0,1))*7+2
    dx=amp*np.sin(yy/55-t*7.5)+2.5*np.sin(yy/23+t*11)
    sx=np.clip(xx+dx*fire,0,W-1).astype(np.int32)
    out=P[yy.astype(np.int32),sx]
    flick=1+0.10*np.sin(t*13.1)+0.06*np.sin(t*23.7+1)+0.05*np.sin(t*7.3)
    out=out*(1+(flick-1)*fire[...,None])
    acc=np.zeros_like(P)
    # warm breathing glow around the base
    glow(acc,710,980,140,(255,150,60),0.10*flick)
    for k in range(E):
        u=(el[k]+t*ev[k]/60)%1
        y=1060-u*780; x=ex[k]+18*np.sin(ph[k]+t*2.2+u*6)
        a=np.sin(np.pi*u)**1.5
        glow(acc,x,y,es[k],(255,180,80),2.2*a)
    for k in range(F):
        x=fx[k]+30*np.sin(fp[k]+t*0.9); y=fy[k]+20*np.sin(fp[k]*1.7+t*0.7)
        glow(acc,x,y,4,(190,255,140),0.55*(0.5+0.5*np.sin(fp[k]+t*2.6)))
    # a slow shine over the wordmark, once
    c=-300+(i-55)*22
    band=np.exp(-((xx-yy*0.35-c+400)/60)**2)
    out=out+acc*255*0.6+title[...,None]*band[...,None]*170*(i>50)
    Image.fromarray(np.clip(out,0,255).astype(np.uint8)).save(f'/dev/shm/ladle/vid/f_poster_{LG}/{i:04d}.jpg',quality=94)
print('ok')
