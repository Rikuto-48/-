# 30秒対応の検証をまとめて実行する(本番の30秒動画は作らない)。
# 使い方:python3 test30.py   → ../audit/30秒対応_テスト結果.json(すべて合格なら終了コード0)
# 1. 台本の点検(30秒版・10秒最終試作)
# 2. 900コマの通し(試験モード:絵を描かず、コマ番号の模様で全900コマを並列で流し、出来た動画のコマ番号が 0〜899 と順に並ぶか)縦・横
# 3. 並列の1つが異常終了したら止まるか/1コマ欠けたら止まるか(わざと起こす)
# 4. 台本の誤り(音声の長さ違い・カットのすき間・尺の外の台詞)を点検で止められるか
# 5. 10秒の旧版の再現性:改修前のプログラム(git の改修前のコミット)で描いたコマと、全300コマがバイト単位で同じか(10秒最終試作・縦横)
# 6. 決めポーズ(口が開いたままの絵)が、声の無いところで何コマ出るか
import subprocess, json, os, sys, tempfile, hashlib, time, shutil, wave
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import validate
BASE=os.environ.get('BASE_COMMIT','de85267')   # 改修前のコミット(10秒最終試作の確定版)
OUT={}; T0=time.perf_counter(); tmp=tempfile.mkdtemp(prefix='test30_')
def prender(mode,script,extra=(),env=None):
    rep=f'{tmp}/r.json'
    rc=subprocess.run(['python3',os.path.join(HERE,'prender.py'),mode,f'{tmp}/o.mp4','--script',script,'--report',rep,*extra],env=env,stdout=subprocess.DEVNULL).returncode
    return rc,json.load(open(rep,encoding='utf-8'))
def ok(name,cond,detail):
    OUT[name]={'合格':bool(cond),'内容':detail}; print(('OK  ' if cond else 'NG  ')+name,flush=True)

# 1
for s in ('script30.json','script10_f.json'):
    V=validate.check(s); ok(f'1. 台本の点検 {s}',V['合格'],{'コマ数':V['コマ数'],'エラー':V['エラー'],'注意':V['注意'],'声と台詞の照合':V.get('声と台詞の照合'),'セーフゾーン(縦)':V.get('セーフゾーン(縦)'),'音声':V['音声']})
# 2
for m in ('9x16','16x9'):
    rc,R=prender(m,'script30.json',['--probe'])
    d=R.get('つないだ動画',{}); ok(f'2. 900コマの通し(試験モード){m}',rc==0 and d.get('コマ数')==900 and d.get('読んだコマ番号',{}).get('順に並ぶ'),
       {'結果':R['結果'],'つないだ動画':d,'区間':R.get('区間'),'時間(秒)':R['時間(秒)']})
# 3
e=dict(os.environ,PRENDER_FAULT='2:crash@500')
rc,R=prender('9x16','script30.json',['--probe'],e)
ok('3a. 並列の1つが異常終了(区間2の500コマ目で終了させる)→止まる',rc!=0 and any('区間2' in x for x in R.get('見つかった異常',[])),{'結果':R['結果'],'見つかった異常':R.get('見つかった異常')})
e=dict(os.environ,PRENDER_FAULT='1:drop@300')
rc,R=prender('9x16','script30.json',['--probe'],e)
ok('3b. 1コマ欠ける(区間1の300コマ目を書かない)→止まる',rc!=0 and any('300' in x for x in R.get('見つかった異常',[])),{'結果':R['結果'],'見つかった異常':R.get('見つかった異常')})
# 4
S=json.load(open(os.path.join(HERE,'script30.json'),encoding='utf-8'))
def bad(name,fn,expect):
    x=json.loads(json.dumps(S)); fn(x); p=os.path.join(HERE,f'_test_{len(OUT)}.json'); json.dump(x,open(p,'w'),ensure_ascii=False)
    try: V=validate.check(p)
    finally: os.remove(p)
    ok(name,not V['合格'] and any(expect in y for y in V['エラー']),V['エラー'])
bad('4a. 音声の長さが尺と違う(10秒の音声)→点検で止まる',lambda x:x['audio'].update(mix='../audio/mix10.wav'),'音声の長さ')
def gap(x):
    L=json.load(open(os.path.join(HERE,'layout30_9x16.json'))); L['shots'][3]['e']-=0.2; x['layout_files']={}; x['layout']={'9x16':L}
bad('4b. カットにすき間がある→点検で止まる',gap,'すき間')
bad('4c. 台詞が尺の外→点検で止まる',lambda x:x['lines'][-1].update(e=30.5),'尺の外')
bad('4d. 台詞の時間に声が無い(最後の台詞を声の無い27.5〜29.5秒にずらす)→点検で止まる',lambda x:x['lines'][-1].update(s=27.5,e=29.5),'声が無い')
# 5
# 改修前の render.py と rig.json を、src と同じ階層の一時フォルダに取り出す(../parts などの場所が同じになるように)。終わったら消す
old=os.path.join(HERE,'../_old_src_test'); os.makedirs(old,exist_ok=True)
for f in ('render.py','rig.json'):
    open(os.path.join(old,f),'wb').write(subprocess.run(['git','-C',HERE,'show',f'{BASE}:./{f}'],capture_output=True,check=True).stdout)
for m in ('9x16','16x9'):
    rc,R=prender(m,'script10_f.json',['--quality','check'])
    new=[h for _,h in R.get('全コマのmd5',[])]
    # 改修前のプログラムで全300コマを描き、コマごとにmd5(4区間に分けて描き、そのつど消す)
    oh=[]
    W,H=(1080,1920) if m=='9x16' else (1920,1080); fs=W*H*3
    for a,b in [(0,75),(75,150),(150,225),(225,300)]:
        raw=f'{tmp}/old.raw'
        subprocess.run(['python3',os.path.join(old,'render.py'),m,raw,'--range',str(a),str(b),'--script',os.path.join(HERE,'script10_f.json')],check=True,cwd=old)
        with open(raw,'rb') as f:
            while True:
                c=f.read(fs)
                if not c: break
                oh.append(hashlib.md5(c).hexdigest())
        os.remove(raw)
    same=len(new)==300 and new==oh
    ok(f'5. 10秒最終試作の再現性(全300コマ・改修前のプログラムと同じ){m}',same,{'改修前のコミット':BASE,'新しい手順のコマ数':len(new),'改修前のコマ数':len(oh),
       '違うコマ':[i for i in range(min(len(new),len(oh))) if new[i]!=oh[i]][:10],'並列の結果':R['結果']})
# 6
S=json.load(open(os.path.join(HERE,'script30.json'),encoding='utf-8'))
w=wave.open(os.path.normpath(os.path.join(HERE,S['audio']['voice']))); sr=w.getframerate()
a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
res={}
for m in ('9x16','16x9'):
    L=json.load(open(os.path.join(HERE,S['layout_files'][m])))
    k=[x for x in L['shots'] if 'oji_k' in x.get('cast',[])][0]; fr=[]
    for i in range(int(k['s']*30),int(np.ceil(k['e']*30))):
        t=i/30
        if not(k['s']<=t<k['e']): continue
        seg=a[int(t*sr):int((t+1/30)*sr)]; fr.append((round(t,3),float(np.sqrt((seg**2).mean()))))
    th=0.02*np.abs(a).max(); quiet=[t for t,r in fr if r<th]
    res[m]={'決めポーズのコマ数':len(fr),'声の無いコマ':quiet}
ok('6. 決めポーズ(口が開いた絵)が声の無いところで出るのは3コマ以下',all(len(v['声の無いコマ'])<=3 for v in res.values()),res)
OUT['合計時間(秒)']=round(time.perf_counter()-T0,1)
shutil.rmtree(tmp,ignore_errors=True); shutil.rmtree(old,ignore_errors=True)
json.dump(OUT,open(os.path.join(HERE,'../audit/30秒対応_テスト結果.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
allok=all(v['合格'] for k,v in OUT.items() if isinstance(v,dict))
print('すべて合格' if allok else '不合格あり'); sys.exit(0 if allok else 1)
