# 短尺S04の音声:声+効果音+BGM(短尺01の mix.py と同じ作り方。BGM・効果音はプログラムで合成)
# 使い方:python3 mix.py ../audio/mix.wav ../audio/voice_only.wav
import numpy as np, wave, sys
np.random.seed(4)
SR=48000; T=30.0; N=int(SR*T)
def rd(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(np.float32)/32768; return a
out=np.zeros(N,np.float32)
def put(a,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(a)); out[i:j]+=a[:j-i]*g
import json, os
base=os.environ.get('S04_TMP','/tmp/claude-0/s/490491364873/scratchpad/s04/tts/')
starts={x['id']:x['s'] for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'timeline.json')))['lines']}
voice=np.zeros(N,np.float32)
for k,t in starts.items():
    a=rd(base+f'{k}.wav'); a=a/np.sqrt(np.mean(a[np.abs(a)>0.05*np.abs(a).max()]**2))*0.15; a=a*min(1.0,0.95/np.abs(a).max());   # 2026-12-09 監査対応:台詞ごとの音量をそろえる(声の大きい所の平均で合わせ、山は0.95まで)
    i=int(t*SR); j=min(N,i+len(a)); voice[i:j]+=a[:j-i]
tt=lambda d: np.arange(int(d*SR))/SR
def env(n,a=0.005,r=0.1):
    e=np.ones(n); na=int(a*SR); nr=min(n,int(r*SR)); e[:na]=np.linspace(0,1,na); e[-nr:]*=np.linspace(1,0,nr); return e
def tone(f,d,g=0.3,r=None):
    x=tt(d); return np.sin(2*np.pi*f*x)*env(len(x),r=r or d*0.8)*g
def whoosh(d=0.45,g=0.25):
    n=int(d*SR); x=np.random.randn(n); 
    # moving lowpass via cumulative smoothing
    k=np.linspace(0.02,0.4,n); y=np.zeros(n); s=0
    for i in range(n): s+=k[i]*(x[i]-s); y[i]=s
    return y*np.sin(np.linspace(0,np.pi,n))*g*3
def pop(f=900,g=0.35): x=tt(0.09); return np.sin(2*np.pi*(f+ (f*0.6)*np.exp(-x*40))*x)*np.exp(-x*45)*g
se=np.zeros(N,np.float32)
def sput(a,t): i=int(t*SR); j=min(N,i+len(a)); se[i:j]+=a[:j-i]
def step_snd(t0):
    n=int(0.05*SR); x=np.random.randn(n)*np.exp(-np.arange(n)/SR*90)*0.06; sput(x,t0)
n=int(0.12*SR); sput(np.sin(2*np.pi*2400*np.arange(n)/SR)*0.2*np.exp(-np.arange(n)/SR*30),2.13)   # 「ちょい待ち」の合図
sput(whoosh(0.3,0.15),3.0)
for t,f in [(6.3,900),(7.4,1000),(8.75,1100)]: sput(pop(f),t)          # カード①②③
sput(whoosh(0.3,0.14),16.95)                                            # 帯の文字
def pen(t0,d=1.4):
    n=int(d*SR); x=np.random.randn(n)*0.035*(0.6+0.4*np.sin(np.arange(n)/SR*2*np.pi*9)); sput(x*np.sin(np.linspace(0,np.pi,n)),t0)
sput(whoosh(0.35,0.18),24.45); pen(25.3,0.6); pen(25.95,0.6); pen(26.6,0.6)   # メモと鉛筆(3行)
for i,f in enumerate([1568,2093,2637,3136]): sput(tone(f,0.25,0.12,0.2),27.4+i*0.06)   # 締め
# BGM 100bpm, chords C G Am F
bpm=100; beat=60/bpm; bgm=np.zeros(N,np.float32)
chords=[[261.6,329.6,392.0],[196.0,246.9,293.7],[220.0,261.6,329.6],[174.6,220.0,261.6]]
bar=beat*4; nb=int(T/bar)+1
for b in range(nb):
    ch=chords[b%4]; d=bar; x=tt(d); e=env(len(x),0.05,0.3)
    pad=sum(np.sin(2*np.pi*f*x)+0.3*np.sin(2*np.pi*2*f*x) for f in ch)/len(ch)*e*0.10
    i=int(b*bar*SR); j=min(N,i+len(pad)); bgm[i:j]+=pad[:j-i]
    # bass on beats 1,3
    for q in (0,2):
        bx=tt(beat*0.9); bs=np.sin(2*np.pi*ch[0]/2*bx)*np.exp(-bx*4)*0.18
        k=int((b*bar+q*beat)*SR); l=min(N,k+len(bs)); bgm[k:l]+=bs[:max(0,l-k)]
    # arpeggio pluck on 8ths
    for q in range(8):
        f=ch[q%3]*2; px=tt(beat/2); pl=np.sin(2*np.pi*f*px)*np.exp(-px*10)*0.05
        k=int((b*bar+q*beat/2)*SR); l=min(N,k+len(pl)); bgm[k:l]+=pl[:max(0,l-k)]
    # hat
    for q in range(8):
        hx=np.random.randn(int(0.03*SR))*np.exp(-np.arange(int(0.03*SR))/SR*150)*0.025
        k=int((b*bar+q*beat/2+beat/4)*SR); l=min(N,k+len(hx)); bgm[k:l]+=hx[:max(0,l-k)]
# ducking under voice
venv=np.convolve(np.abs(voice),np.ones(2400)/2400,mode='same'); duck=1-0.8*np.clip(venv*12,0,1)   # 監査対応:声の下でBGMを深く下げる(0.55→0.8)
sduck=1-0.7*np.clip(venv*12,0,1)    # 監査対応:声と重なる効果音を約3割に
lvl=np.where(np.arange(N)/SR>=27.3,1.4,1.0)
fade=np.ones(N); fo=int(1.0*SR); fade[-fo:]=np.linspace(1,0,fo)
mix=(voice*0.9+se*0.8*sduck+bgm*0.7*duck*lvl)*fade   # 監査対応:BGM全体を約3dB下げる(×0.7)
mix=mix/np.max(np.abs(mix))*0.9
w=wave.open(sys.argv[1],'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
w=wave.open(sys.argv[2],'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); v=voice/np.max(np.abs(voice))*0.9; w.writeframes((v*32767).astype(np.int16).tobytes()); w.close()
