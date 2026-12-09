import numpy as np, soundfile as sf, pyworld as pw, re, subprocess, sys, os
V='/tmp/claude-0/s/490491364873/scratchpad/mei/MMDAgent_Example-1.8/Voice'
D='/var/lib/mecab/dic/open-jtalk/naist-jdic'
O=os.environ.get('S10_TMP','/tmp/claude-0/s/490491364873/scratchpad/s10/tts/')
def jtalk(text,voice,r,name):
    subprocess.run(['open_jtalk','-x',D,'-m',voice,'-r',str(r),'-ot',O+name+'.lab','-ow',O+name+'_raw.wav'],input=text.encode(),check=True)
def labels(p):
    on=False;segs=[]
    for line in open(p,encoding='utf-8',errors='ignore'):
        if line.startswith('[Output label]'): on=True; continue
        if on:
            m=re.match(r'(\d+) (\d+) \S+?\^\S+?-(\S+?)\+',line)
            if m: segs.append((int(m.group(1))/1e7,int(m.group(2))/1e7,m.group(3)))
    return segs
st=lambda s: np.asarray(s)*np.log(2)/12
def shape(name,expand=1.3,choi=0,q_rise=0,final=None,stretch=1.0,shift=0,gain=1.0):
    x,sr=sf.read(O+name+'_raw.wav'); x=x.astype(float); fp=5.0
    f0,t=pw.harvest(x,sr,frame_period=fp); sp=pw.cheaptrick(x,f0,t,sr); ap=pw.d4c(x,f0,t,sr)
    segs=labels(O+name+'.lab'); ph=[s[2] for s in segs]
    lf=np.log(np.where(f0>0,f0,np.nan)); mean=np.nanmean(lf); lf=mean+(lf-mean)*expand+st(shift)
    if choi:
        m=(t>=segs[1][0])&(t<segs[7][1]); lf[m]+=st(choi)*np.linspace(1,.3,m.sum())
    if q_rise:
        for i in range(len(ph)-2):
            if ph[i+1]=='N' and ph[i+2] in ('pau','sil') and ph[i]=='u':
                m=(t>=segs[i][0])&(t<segs[i+1][1]); lf[m]+=st(q_rise)*np.linspace(0,1,m.sum())**1.5
    fi=None
    if final:
        k=[i for i,p in enumerate(ph) if p not in('sil','pau')][-1]  # last vowel
        a,b=segs[k-1][0],segs[k][1]; m=(t>=a)&(t<b); n=m.sum(); up,dn=final
        lf[m]+=st(np.concatenate([np.linspace(0,up,n//2),np.linspace(up,dn,n-n//2)])); fi=k
    f0n=np.where(np.isnan(lf),0,np.exp(lf))
    if fi is not None and stretch!=1.0:
        ia,ib=int(segs[fi][0]*1000/fp),int(segs[fi][1]*1000/fp)
        idx=np.concatenate([np.arange(ia),np.linspace(ia,ib-1,int((ib-ia)*stretch)).astype(int),np.arange(ib,len(t))])
        f0n,sp,ap=f0n[idx],sp[idx],ap[idx]
    y=pw.synthesize(np.ascontiguousarray(f0n),np.ascontiguousarray(sp),np.ascontiguousarray(ap),sr,fp)
    sf.write(O+name+'_fx.wav',y/np.max(np.abs(y))*0.9*gain,sr)


# ---- 短尺S10「最低3年は働くべき?」(上は短尺01の tts.py と同じ処理。声:おっちゃん Takumi happy、若手 Mei normal)
# 使い方:python3 tts.py → 一時フォルダに各台詞のWAVと音素の時間(.lab)、長さ(dur.json)
T=V+'/takumi/takumi_happy.htsvoice'; M=V+'/mei/mei_normal.htsvoice'
lines=[('w1',M,1.1,'最低3年は、働くべきですかね。',None),
 ('o1',T,1.0,'ちょい待ち！',dict(expand=1.45,choi=3)),
 ('o2',T,1.15,'年数より、これを、書いてみんさい。',dict(expand=1.35,final=(2,-2),stretch=1.1)),
 ('o3',T,1.15,'ひとつ。続けたら、得られること。',dict(expand=1.35)),
 ('o4',T,1.15,'たとえば、今の仕事を、ひとりで回せるようになる。',dict(expand=1.35)),
 ('o5',T,1.15,'ふたつ。離れたら、得られること。',dict(expand=1.35)),
 ('o6',T,1.15,'たとえば、やりたい仕事に、早く近づける。',dict(expand=1.35)),
 ('w2',M,1.1,'どっちも、ありますね。',None),
 ('o7',T,1.15,'ほうよ。どっちが正しいかは、人によって違う。',dict(expand=1.35)),
 ('o8',T,1.15,'並べてみたら、自分で選びやすくなるけえ。',dict(expand=1.45,final=(2,-3),stretch=1.15)),
 ('o9',T,1.15,'まずは、両方ひとつずつ、書いてみんさい。',dict(expand=1.35,final=(2,-3),stretch=1.2))]
import json
res={}
for name,v,r,text,cfg in lines:
    jtalk(text,v,r,name)
    if cfg is None: os.replace(O+name+'_raw.wav',O+name+'_fx.wav')
    else: shape(name,**cfg)
    subprocess.run(['ffmpeg','-v','error','-y','-i',O+name+'_fx.wav','-af','silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse','-ar','48000','-ac','1',O+name+'.wav'],check=True)
    d=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',O+name+'.wav'],capture_output=True,text=True).stdout)
    res[name]=round(d,2)
print(res); json.dump(res,open(O+'dur.json','w'))
