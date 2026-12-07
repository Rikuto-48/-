# 音声モデルの同一性を確認するための証跡を作る(Codexの監査用)。
# 使い方:python3 audit_voice.py [MMDAgent_Example-1.8 を展開したフォルダ]
# 出力:../audit/音声_同一性_証跡.json(ハッシュ・版・相関)。
# 音声モデル(.htsvoice)はリポジトリに入れていない。手元に無い場合は「記録済みの値」と照合できるよう、ハッシュだけを残す。
import hashlib, json, os, sys, subprocess, wave, numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.normpath(os.path.join(HERE,'../..'))
def sha(p):
    if not os.path.exists(p): return None
    h=hashlib.sha256(); f=open(p,'rb')
    for b in iter(lambda:f.read(1<<20),b''): h.update(b)
    return h.hexdigest()
def rd(p):
    w=wave.open(p); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768; return a,w.getframerate()
def corr(a,b):
    n=min(len(a),len(b)); a=a[:n]; b=b[:n]; return float(np.dot(a,b)/(np.linalg.norm(a)*np.linalg.norm(b)+1e-12))
rel=lambda p: os.path.relpath(p,ROOT)
out={'作成':'audit_voice.py','説明':'短尺01の声と、原画アニメ10秒テストの声が同じものかを確かめる記録'}

mmd=sys.argv[1] if len(sys.argv)>1 else '/tmp/claude-0/s/490491364873/scratchpad/mei/MMDAgent_Example-1.8'
model={}
for p in ['Voice/takumi/takumi_happy.htsvoice','Voice/mei/mei_normal.htsvoice','Voice/takumi/COPYRIGHT.txt','Voice/takumi/README.txt','Voice/mei/COPYRIGHT.txt','Voice/mei/README.txt']:
    f=os.path.join(mmd,p); model[p]={'sha256':sha(f),'bytes':os.path.getsize(f) if os.path.exists(f) else None}
zp=os.path.join(os.path.dirname(mmd),'mmd.zip')
model['MMDAgent_Example-1.8.zip(配布ファイル)']={'sha256':sha(zp),'bytes':os.path.getsize(zp) if os.path.exists(zp) else None,
  '入手元':'https://sourceforge.net/projects/mmdagent/files/MMDAgent_Example/MMDAgent_Example-1.8/MMDAgent_Example-1.8.zip/download'}
out['音声モデル']=model

ver={}
try: r=subprocess.run(['open_jtalk'],capture_output=True,text=True); ver['open_jtalk']=[l.strip() for l in (r.stdout+r.stderr).splitlines() if l.startswith('Version')][0]
except Exception as e: ver['open_jtalk']=f'取得できず: {e}'
try:
    q=subprocess.run(['dpkg-query','-W','-f=${Package} ${Version}\n','open-jtalk','open-jtalk-mecab-naist-jdic','libhtsengine1'],capture_output=True,text=True).stdout
    ver['パッケージ']=q.strip().splitlines()
except Exception as e: ver['パッケージ']=f'取得できず: {e}'
try:
    import pyworld; ver['pyworld']=pyworld.__version__
except Exception as e: ver['pyworld']=f'取得できず: {e}'
out['道具の版']=ver
out['音声合成の設定']={'台本ファイル':'short01/src/tts.py','sha256':sha(os.path.join(ROOT,'short01/src/tts.py')),
  'おっちゃん':'takumi_happy.htsvoice','若手':'mei_normal.htsvoice','辞書':'/var/lib/mecab/dic/open-jtalk/naist-jdic',
  '注意':'声の高さ・抑揚・速さは tts.py の中で pyworld を使って加工している(短尺01と同じ)'}

files={}
for p in ['short01/audio/voice_only.wav','short01/audio/mix.wav',
          'anime_v3/audio/source_tts/b1.wav','anime_v3/audio/source_tts/o2a.wav','anime_v3/audio/source_tts/o2b.wav',
          'anime_v3/audio/source_tts/b1.lab','anime_v3/audio/source_tts/o2a.lab','anime_v3/audio/source_tts/o2b.lab',
          'anime/src/lab/b1.lab','anime/src/lab/o2a.lab','anime/src/lab/o2b.lab',
          'anime_v3/audio/voice10.wav','anime_v3/audio/mix10.wav',
          '試写/02_原画アニメ_会話テスト10秒_縦.mp4','試写/02_原画アニメ_会話テスト10秒_横.mp4',
          '試写/02_原画アニメ_会話テスト10秒_縦_改善版.mp4','試写/02_原画アニメ_会話テスト10秒_横_改善版.mp4',
          '試写/02_原画アニメ_会話テスト10秒_縦_追加原画版.mp4','試写/02_原画アニメ_会話テスト10秒_横_追加原画版.mp4',
          '試写/02_原画アニメ_会話テスト10秒_縦_口の形版.mp4','試写/02_原画アニメ_会話テスト10秒_横_口の形版.mp4',
          '試写/02_原画アニメ_会話テスト10秒_縦_最終試作.mp4','試写/02_原画アニメ_会話テスト10秒_横_最終試作.mp4']:
    files[p]=sha(os.path.join(ROOT,p))
out['ファイルのハッシュ(sha256)']=files

chk={}
vo,sr=rd(os.path.join(ROOT,'short01/audio/voice_only.wav')); v10,_=rd(os.path.join(ROOT,'anime_v3/audio/voice10.wav'))
n=int(7.85*sr); chk['voice10 と short01 の voice_only(0〜7.85秒)の相関']=round(corr(vo[:n],v10[:n]),6)
starts={'b1':0.15,'o2a':4.05,'o2b':4.85}
for k,t in starts.items():
    a,_=rd(os.path.join(ROOT,f'anime_v3/audio/source_tts/{k}.wav')); i=int(t*sr)
    chk[f'{k}.wav と short01 voice_only({t}秒から)の相関']=round(corr(a,vo[i:i+len(a)]),6)
for k in starts:
    chk[f'{k}.lab が v1アニメ(anime/src/lab)と同じ']=files[f'anime_v3/audio/source_tts/{k}.lab']==files[f'anime/src/lab/{k}.lab']
# MP4の音声のずれ(10ミリ秒単位、包絡の相互相関)
for mp in ['試写/02_原画アニメ_会話テスト10秒_縦.mp4','試写/02_原画アニメ_会話テスト10秒_横.mp4','試写/02_原画アニメ_会話テスト10秒_縦_改善版.mp4','試写/02_原画アニメ_会話テスト10秒_横_改善版.mp4',
           '試写/02_原画アニメ_会話テスト10秒_縦_追加原画版.mp4','試写/02_原画アニメ_会話テスト10秒_横_追加原画版.mp4',
           '試写/02_原画アニメ_会話テスト10秒_縦_口の形版.mp4','試写/02_原画アニメ_会話テスト10秒_横_口の形版.mp4',
           '試写/02_原画アニメ_会話テスト10秒_縦_最終試作.mp4','試写/02_原画アニメ_会話テスト10秒_横_最終試作.mp4']:
    raw=subprocess.run(['ffmpeg','-v','error','-i',os.path.join(ROOT,mp),'-ac','1','-ar','48000','-f','s16le','-'],capture_output=True).stdout
    m=np.frombuffer(raw,np.int16).astype(np.float32)/32768; x,_=rd(os.path.join(ROOT,'anime_v3/audio/mix10.wav'))
    L=min(len(m),len(x)); k=480; e1=np.abs(m[:L//k*k]).reshape(-1,k).mean(1); e2=np.abs(x[:L//k*k]).reshape(-1,k).mean(1)
    best=max(range(-20,21),key=lambda s:float(np.dot(np.roll(e1,s),e2))); chk[f'{mp} の音声のずれ(ミリ秒)']=best*10
out['照合']=chk
os.makedirs(os.path.join(ROOT,'anime_v3/audit'),exist_ok=True)
json.dump(out,open(os.path.join(ROOT,'anime_v3/audit/音声_同一性_証跡.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(json.dumps(chk,ensure_ascii=False,indent=1))
