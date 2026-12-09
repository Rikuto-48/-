import sys,glob,os,numpy as np,soundfile as sf,pyworld as pw
for d in sys.argv[1:]:
    print('==',d)
    for p in sorted(glob.glob(d+'/*.wav')):
        n=os.path.basename(p)
        if '_' in n or n.startswith('dur'): continue
        x,sr=sf.read(p); x=x.astype(float)
        df=np.abs(np.diff(x)); loc=np.sqrt(np.convolve(x**2,np.ones(480)/480,'same'))[1:]+1e-4
        clicks=int(np.sum((df>0.25)&(df>8*loc)))
        clip=int(np.sum(np.abs(x)>0.99))
        f0,t=pw.harvest(x,sr,frame_period=5.0); v=f0>0
        st=12*np.log2(np.where(v,f0,1))
        j=[(round(t[i],2),round(st[i+1]-st[i],1)) for i in range(len(f0)-1) if v[i] and v[i+1] and abs(st[i+1]-st[i])>4]
        # 端の無音以外の短い大きな音(異音)
        print(f'{n:7s} 長さ{len(x)/sr:5.2f} クリック{clicks} 音割れ{clip} 高さの跳び(>4半音){j[:6]} 高さ {np.nanmedian(f0[v]):.0f}Hz 幅 {np.ptp(st[v]):.1f}半音')
