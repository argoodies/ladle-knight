import json, numpy as np, sfx
SR=sfx.SR; M=json.load(open('marks.json')); CL=json.load(open('clips.json'))
out=np.zeros(int((M['end']+8)*SR))
for key,d,a,b in CL:
    if not key.startswith('fight'): continue
    try: ev=json.load(open(f'i_{d}/ev.json'))      # the 60 fps recording the picture is made of (2026-12-23; f_ was the old 30 fps one)
    except FileNotFoundError:
        try: ev=json.load(open(f'f_{d}/ev.json'))
        except FileNotFoundError: continue
    for e in ev:
        fr=e[0]
        if fr<a or fr>=b: continue
        T=M[key]+(fr-a)/30
        for off,sig in sfx.render(e[1:]):
            i=int((T+off)*SR)
            if i<0 or i>=len(out): continue
            n=min(len(sig),len(out)-i); out[i:i+n]+=sig[:n]
np.save('sfx.npy',out); print('fx',np.abs(out).max())
