import sys
LG=sys.argv[1]
LOC={'stall2','bar2','alch2','towerin','poster'}
import subprocess, glob, json, numpy as np
from PIL import Image
W,H=1080,2346; FPS=30; X=10
def clip(name,a,b): return [f for f in sorted(glob.glob(f'f_{name}'+('_'+LG if name in LOC else '')+'/*.jpg'))[a:b]]
PAD=(H-1920)//2
def padposter(im):
    a=np.asarray(im).astype(np.float32); bg=np.array([7,7,14],np.float32)
    top=np.linspace(0,1,260)**1.5; a[:260]=a[:260]*top[:,None,None]+bg*(1-top[:,None,None])
    bot=np.linspace(1,0,120)**1.5; a[-120:]=a[-120:]*bot[:,None,None]+bg*(1-bot[:,None,None])
    out=np.empty((H,W,3),np.float32); out[:]=bg; out[PAD:PAD+1920]=a
    return Image.fromarray(out.astype(np.uint8))
def render(f, i=0, n=1, poster=False):
    im=Image.open(f).convert('RGB')
    if not poster: return im.resize((W,H),Image.LANCZOS)
    im=padposter(im); z=1+0.05*i/max(1,n-1); w,h=W/z,H/z
    return im.resize((W,H),Image.LANCZOS,box=((W-w)/2,(H-h)/2,(W+w)/2,(H+h)/2))
CL=[('town0','townst',2,72),('stall','stall2',15,200),('town','townsb',6,75),('bar','bar2',38,178),('alch','alch2',80,245),('towerin','towerin',50,105),('fight1','fight1s',90,150),('fight2','fight2b',140,240),('jungle','jungle',12,78),('poster','poster',0,82)]

seq=[(k,clip(d,a,b)) for k,d,a,b in CL]
ff=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p',f'pv_{LG}.mp4'],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
marks={}; t=0; tail=[]
def R(name,c,i): return render(c[i],i,len(c),name=='poster')
for k,(name,c) in enumerate(seq):
    xf=0 if k==0 else (18 if name=='poster' else X)
    marks[name]=(t-len(tail))/FPS
    for i in range(xf): ff.stdin.write(Image.blend(tail[i],R(name,c,i),(i+1)/(xf+1)).tobytes()); t+=1
    last=k==len(seq)-1; nx=0 if last else (18 if seq[k+1][0]=='poster' else X)
    for i in range(xf,len(c)-nx):
        im=R(name,c,i)
        if k==0 and i<15: im=Image.blend(Image.new('RGB',(W,H)),im,i/15)
        ff.stdin.write(im.tobytes()); t+=1
    tail=[R(name,c,i) for i in range(len(c)-nx,len(c))]
ff.stdin.close(); ff.wait(); marks['end']=t/FPS
print(marks)
