import numpy as np, soundfile as sf, pyworld as pw, sys, re
wav, lab, out, mode = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
x, sr = sf.read(wav); x=x.astype(np.float64)
# parse labels
segs=[]; on=False
for line in open(lab, encoding='utf-8', errors='ignore'):
    if line.startswith('[Output label]'): on=True; continue
    if on:
        m=re.match(r'(\d+) (\d+) \S+?\^\S+?-(\S+?)\+',line)
        if m: segs.append((int(m.group(1))/1e7,int(m.group(2))/1e7,m.group(3)))
        elif segs and line.strip()=='' : break
fp=5.0
f0,t=pw.harvest(x,sr,frame_period=fp); sp=pw.cheaptrick(x,f0,t,sr); ap=pw.d4c(x,f0,t,sr)
ph=[s[2] for s in segs]
def find_seq(seq,start=0):
    for i in range(start,len(ph)-len(seq)+1):
        if ph[i:i+len(seq)]==seq: return i
    return None
def rng(i,j): return segs[i][0],segs[j][1]
cfg={'B':dict(expand=1.3,q=5,yo_up=2,yo_dn=-3,choi=2,stretch=1.35),
     'C':dict(expand=1.5,q=7,yo_up=3,yo_dn=-4,choi=3,stretch=1.5)}.get(mode)
lf=np.log(np.where(f0>0,f0,np.nan)); mean=np.nanmean(lf)
if cfg:
    # expand range
    lf=mean+(lf-mean)*cfg['expand']
    st=lambda s: s*np.log(2)/12
    # ちょい待ち: first 4 phonemes after sil higher
    a,b=segs[1][0],segs[8][1] if len(segs)>8 else segs[-1][1]
    m=(t>=a)&(t<b); lf[m]+=st(cfg['choi'])*np.linspace(1,0.3,m.sum())
    # 使うん？ : find 'u','N','pau' after ts U k a
    i=find_seq(['a','u','N','pau'])
    if i is not None:
        a,b=rng(i+1,i+2)
        m=(t>=segs[i+1][0])&(t<segs[i+2][1]); n=m.sum()
        lf[m]+=st(cfg['q'])*np.linspace(0,1,n)**1.5
    # final よ: last 'y','o'
    i=max(k for k in range(len(ph)-1) if ph[k]=='y' and ph[k+1]=='o')
    a,b=segs[i][0],segs[i+1][1]; m=(t>=a)&(t<b); n=m.sum()
    curve=np.concatenate([np.linspace(0,cfg['yo_up'],n//2),np.linspace(cfg['yo_up'],cfg['yo_dn'],n-n//2)])
    lf[m]+=st(curve)
f0n=np.where(np.isnan(lf),0,np.exp(lf))
if cfg:
    # stretch final よ vowel
    i=max(k for k in range(len(ph)-1) if ph[k]=='y' and ph[k+1]=='o')+1
    a,b=segs[i][0],segs[i][1]; ia,ib=int(a/fp*1000),int(b/fp*1000)
    idx=np.concatenate([np.arange(ia),np.linspace(ia,ib-1,int((ib-ia)*cfg['stretch'])).astype(int),np.arange(ib,len(t))])
    f0n,sp,ap=f0n[idx],sp[idx],ap[idx]
y=pw.synthesize(np.ascontiguousarray(f0n),np.ascontiguousarray(sp),np.ascontiguousarray(ap),sr,fp)
y=y/np.max(np.abs(y))*0.9; sf.write(out,y,sr)
# report f0 summary on key spots
print(mode, 'len=%.2fs'%(len(y)/sr))
