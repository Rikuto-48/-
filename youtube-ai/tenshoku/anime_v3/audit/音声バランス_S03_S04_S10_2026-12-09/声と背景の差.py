# 台詞ごとの「声」と「背景(BGM+効果音)」の音量差を測る。mix.py をそのまま実行して中の音を取り出す
import sys,json,os,numpy as np
d=sys.argv[1]; src=open(d+'/src/mix.py').read()
g={'__file__':os.path.abspath(d+'/src/mix.py'),'__name__':'x'}
sys.argv=['mix.py','/tmp/claude-0/s/490491364873/scratchpad/_m.wav','/tmp/claude-0/s/490491364873/scratchpad/_v.wav']
exec(compile(src,'mix.py','exec'),g)
SR=g['SR']; v=g['voice']*0.9; bg=g['se']*0.8*g['sduck']+g['bgm']*0.7*g['duck']*g['lvl']
tl=json.load(open(d+'/src/timeline.json'))['lines']
db=lambda x:20*np.log10(np.sqrt(np.mean(x**2))+1e-9)
for L in tl:
    a,b=int(L['s']*SR),int(L['e']*SR)
    # 声のある所だけ(声の包絡が大きい所)
    vv=v[a:b]; bb=bg[a:b]
    env=np.convolve(np.abs(vv),np.ones(480)/480,'same'); m=env>env.max()*0.15
    # 背景の最大(短い窓)も
    w=2400; bmax=max(db(bb[i:i+w]) for i in range(0,len(bb)-w,w//2))
    print(f"{L['id']:3s} 声 {db(vv[m]):6.1f}dB 背景 {db(bb[m]):6.1f}dB 差 {db(vv[m])-db(bb[m]):5.1f}  背景の山 {bmax:6.1f}  声の山 {20*np.log10(np.abs(vv).max()):5.1f}")
