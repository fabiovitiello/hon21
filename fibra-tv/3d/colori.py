"""Compone le texture (colore e metallo) dalle immagini degli strati. Uso: python3 colori.py CARTELLA_LAVORO"""
import sys, json, numpy as np; from PIL import Image, ImageDraw, ImageFilter
D=sys.argv[1]; K=40; rng=np.random.default_rng(1)
for n in('tx','rx'):
    im=lambda l:1-np.asarray(Image.open(f'{D}/{n}-{l}.png').convert('L'),float)/255
    for l in 'FB':
        cu,ma,si=im(l+'.Cu'),im(l+'.Mask'),im(l+'.SilkS')
        c=np.zeros((2000,3600,3)); base=np.array([8,38,92.]); rame=np.array([14,62,138.])
        c[:]=base; c+=(rame-base)*cu[...,None]; sag=np.asarray(Image.fromarray((cu*255).astype('uint8')).filter(ImageFilter.GaussianBlur(3)),float)/255
        c*=(.86+.28*np.abs(cu-sag))[...,None]+.1
        si=si*(1-ma); c+=(np.array([236,238,235.])-c)*si[...,None]
        nudo=ma*(1-cu); c+=(np.array([150,140,95.])-c)*nudo[...,None]; st=ma*cu; c+=(np.array([205,205,200.])-c)*st[...,None]
        c*=1+rng.normal(0,.008,(2000,3600,1))
        M=Image.fromarray((st*255).astype('uint8')); A=Image.fromarray(c.clip(0,255).astype('uint8')); d=ImageDraw.Draw(A); e=ImageDraw.Draw(M)
        for x,y,f in json.load(open(f'{D}/{n}-fori.json')):
            r=f/2*K; q=[x*K-r,y*K-r,x*K+r,y*K+r]; d.ellipse(q,fill=(16,40,70) if f<.5 else (20,20,18)); e.ellipse(q,fill=0)
        if l=='B': pass
        A.save(f'{D}/{n}-{l}.jpg',quality=92); R=np.asarray(M,float)/255
        # formato glTF: G = rugosita', B = metallo
        g=np.zeros((2000,3600,3),'uint8'); g[...,1]=(95+R*-15+si*70).clip(0,255); g[...,2]=R*255; Image.fromarray(g).save(f'{D}/{n}-{l}-mr.png')
