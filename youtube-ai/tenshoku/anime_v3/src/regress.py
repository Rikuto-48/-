# 回帰試験(本番の30秒動画は作らない)。軽量試験と、人物入り本番設定の試験を分けて記録する。
# 使い方:python3 regress.py [軽量|人物入り]   → ../audit/回帰試験_結果.json(すべて合格なら終了コード0)
# 軽量試験(絵を描かない。コマ番号の模様だけ):
#   L1 30秒900コマの通し 縦・横
#   L2 異常終了・欠落・重複・順番違い・記録の不備を見つける(crash/kill9/drop/dup/swap/nodone/badrange)。どれも出力を作らない
#   L3 1回目だけ異常終了 → 異常のあった区間だけ描き直して合格
#   L4 不正な入力を描画の前に止める(必須レイアウトの欠落・台詞IDの重複・fps≦0・未知の演出・承認されていないWAV・SHA-256不一致・時刻の不整合・壊れたJSON)
# 人物入り本番設定(人物を描く。区間動画は本番画質 x264 slow CRF17):
#   R1 10秒最終試作の全300コマが、改修前(de85267)と同じ(縦・横。標準の並列設定)
#   R2 30秒の短い範囲を、区間の境目をまたいで並列で描き、1並列で描いたものと全コマ同じ(縦・横)
#   R3 人物入りで1区間を強制終了(-9)→ その区間だけ描き直して、全コマが1並列と同じ
import subprocess, json, os, sys, tempfile, hashlib, time, shutil
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import validate
BASE=os.environ.get('BASE_COMMIT','de85267')
which=sys.argv[1] if len(sys.argv)>1 else 'すべて'
RES_PATH=os.path.join(HERE,'../audit/回帰試験_結果.json')
OUT=json.load(open(RES_PATH,encoding='utf-8')) if os.path.exists(RES_PATH) else {}
OUT['実行日']=time.strftime('%Y-%m-%d')
OUT['コミット(実行時のHEAD)']=subprocess.run(['git','-C',HERE,'rev-parse','--short','HEAD'],capture_output=True,text=True).stdout.strip()
tmp=tempfile.mkdtemp(prefix='regress_')
def prender(mode,script,extra=(),env=None,out=None):
    rep=f'{tmp}/r.json'; out=out or f'{tmp}/o.mp4'
    if os.path.exists(out): os.remove(out)
    t=time.perf_counter()
    rc=subprocess.run(['python3',os.path.join(HERE,'prender.py'),mode,out,'--script',script,'--report',rep,*extra],env=env,stdout=subprocess.DEVNULL).returncode
    R=json.load(open(rep,encoding='utf-8')); R['_出力がある']=os.path.exists(out); return rc,R
def rec(sec,name,cond,detail):
    OUT.setdefault(sec,{})[name]={'合格':bool(cond),'内容':detail}; print(('OK  ' if cond else 'NG  ')+sec+' '+name,flush=True)
def brief(R): return {k:R.get(k) for k in ('結果','止めた理由','見つかった異常','描き直し','区間','時間(秒)','つないだ動画') if k in R}|{'出力ができたか':R.get('_出力がある')}

if which in ('すべて','軽量'):
    L='軽量試験(絵を描かない)'; OUT[L]={}; t0=time.perf_counter()
    for m in ('9x16','16x9'):
        rc,R=prender(m,'script30.json',['--probe','--jobs','4'])
        d=R.get('つないだ動画',{})
        rec(L,f'L1 30秒900コマの通し {m}',rc==0 and d.get('コマ数')==900 and d.get('コマの並び(区間と同じ)') and d.get('読んだコマ番号',{}).get('順に並ぶ') and R['_出力がある'],brief(R))
    faults=[('crash@400','異常終了'),('kill9@400','異常終了'),('drop@300','欠けたコマ'),('dup@300','重複したコマ'),('swap@300','順番が違う'),('nodone','完了'),('badrange','範囲')]
    for f,key in faults:
        e=dict(os.environ,PRENDER_FAULT=f'1:{f}')
        rc,R=prender('9x16','script30.json',['--probe','--jobs','4','--retry','0'],e)
        rec(L,f'L2 区間1に {f} → 止まり、出力を作らない',rc!=0 and not R['_出力がある'] and any(key in x for x in R.get('見つかった異常',[])),brief(R)|{'ログの保存先':R.get('ログの保存先')})
    e=dict(os.environ,PRENDER_FAULT='2:kill9@500',PRENDER_FAULT_ONCE='1')
    rc,R=prender('9x16','script30.json',['--probe','--jobs','4','--retry','1'],e)
    rec(L,'L3 1回目だけ区間2を強制終了 → 区間2だけ描き直して合格',rc==0 and R['_出力がある'] and [x['区間'] for x in R.get('描き直し',[])]==[[2]] and R['各区間'][2]['試行']==2 and all(R['各区間'][i]['試行']==1 for i in (0,1,3)),brief(R)|{'各区間':R.get('各区間')})
    # L4 不正な入力
    S=json.load(open(os.path.join(HERE,'script30.json'),encoding='utf-8'))
    import wave
    sil=os.path.join(HERE,'../_regress_silence.wav')   # 承認されていない音声の代わり(30秒の無音)。試験の後で消す
    w=wave.open(sil,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(48000); w.writeframes(bytes(48000*30*4)); w.close()
    def bad(name,fn,expect,raw=None):
        p=os.path.join(HERE,f'_regress_bad.json')
        if raw is not None: open(p,'w').write(raw)
        else: x=json.loads(json.dumps(S)); fn(x); json.dump(x,open(p,'w'),ensure_ascii=False)
        try:
            V=validate.check(p)
            r=subprocess.run(['python3',os.path.join(HERE,'render.py'),'9x16',f'{tmp}/x.png','1.0','--script',p],capture_output=True,text=True)
            rc,R=prender('9x16',p,['--probe'])
        finally: os.remove(p)
        rec(L,name,not V['合格'] and any(expect in y for y in V['エラー']) and r.returncode==2 and rc!=0 and R.get('止めた理由','').startswith('台本の点検') and not R['_出力がある'],
            {'点検のエラー':V['エラー'],'render.pyの終了コード':r.returncode,'render.pyの表示':r.stderr.strip().splitlines()[:3],'prenderの止めた理由':R.get('止めた理由')})
    bad('L4a 必須レイアウトの欠落(16x9のファイル指定を消す)',lambda x:x['layout_files'].pop('16x9'),'必須のレイアウトが無い')
    def nokey(x):
        Lx=json.load(open(os.path.join(HERE,'layout30_9x16.json'))); Lx.pop('sub'); x['layout_files']={'16x9':'layout30_16x9.json'}; x['layout']={'9x16':Lx}
    bad('L4b 必須のレイアウト項目の欠落(縦の字幕の位置 sub を消す)',nokey,'必須のレイアウト項目が無い')
    bad('L4c 台詞IDの重複',lambda x:x['lines'][3].update(id=x['lines'][2]['id']),'台詞IDが重複')
    bad('L4d fpsが0',lambda x:x.update(fps=0),'fps が0以下')
    bad('L4e fpsが負',lambda x:x.update(fps=-30),'fps が0以下')
    bad('L4f 未知の演出の種類',lambda x:x['effects'].update(spin=[[1,2]]),'知らない演出の種類')
    bad('L4g 未知の重ねる絵の種類',lambda x:x['overlays'][0].update(type='video'),'知らない重ねる絵の種類')
    bad('L4h 承認済みでないWAV(30秒の無音のWAVを作って指定)',lambda x:x['audio'].update(mix='../_regress_silence.wav'),'承認済みの音声と違うWAV')
    bad('L4i 音声のSHA-256が台本の指定と違う',lambda x:x.update(audio_sha256={'mix':'0'*64}),'SHA-256が台本の指定と違う')
    bad('L4j 台詞の時刻の不整合(開始>終了)',lambda x:x['lines'][1].update(s=x['lines'][1]['e']+0.5),'開始が終了より後')
    bad('L4k 字幕と音声の不整合(台詞の時刻を声の無い所へ)',lambda x:x['lines'][-1].update(s=27.5,e=29.5),'声が無い')
    def shotbad(x):
        Lx=json.load(open(os.path.join(HERE,'layout30_9x16.json'))); Lx['shots'][3]['e']-=0.2; x['layout_files']={'16x9':'layout30_16x9.json'}; x['layout']={'9x16':Lx}
    bad('L4l カット時刻の不整合(すき間)',shotbad,'すき間')
    bad('L4m 演出の時刻が尺の外(ロゴを31秒に)',lambda x:x['effects']['logo'].append([31.0,31.5,x['effects']['logo'][0][2]]),'尺の外')
    bad('L4n 壊れたJSON',None,'JSONとして読めない',raw='{"fps": 30, "duration": ')
    os.remove(sil)
    OUT[L]['合計時間(秒)']=round(time.perf_counter()-t0,1)

if which in ('すべて','人物入り'):
    P='人物入り本番設定(人物を描く・本番画質)'; OUT[P]={}; t0=time.perf_counter()
    old=os.path.join(HERE,'../_old_src_test'); os.makedirs(old,exist_ok=True)
    for f in ('render.py','rig.json'):
        open(os.path.join(old,f),'wb').write(subprocess.run(['git','-C',HERE,'show',f'{BASE}:./{f}'],capture_output=True,check=True).stdout)
    for m in ('9x16','16x9'):
        rc,R=prender(m,'script10_f.json',['--quality','prod'])
        new=[h for _,h in R.get('全コマのmd5',[])]
        oh=[]; W,H=(1080,1920) if m=='9x16' else (1920,1080); fs=W*H*3
        for a,b in [(0,75),(75,150),(150,225),(225,300)]:
            raw=f'{tmp}/old.raw'
            subprocess.run(['python3',os.path.join(old,'render.py'),m,raw,'--range',str(a),str(b),'--script',os.path.join(HERE,'script10_f.json')],check=True,cwd=old)
            with open(raw,'rb') as f:
                while (c:=f.read(fs)): oh.append(hashlib.md5(c).hexdigest())
            os.remove(raw)
        rec(P,f'R1 10秒最終試作の全300コマが改修前({BASE})と同じ {m}',rc==0 and len(new)==300 and new==oh,
            brief(R)|{'並列数':R.get('並列数の決定'),'メモリ・CPU':R.get('メモリ・CPU'),'違うコマ':[i for i in range(min(len(new),len(oh))) if new[i]!=oh[i]][:10],'コマ数':[len(new),len(oh)]})
    shutil.rmtree(old,ignore_errors=True)
    # R2 30秒の短い範囲(区間の境目をまたぐ)
    cases=[('9x16',110,130,2),('9x16',440,470,3),('16x9',785,815,3),('16x9',0,24,4)]
    single={}
    for m,a,b,j in cases:
        rc1,R1=prender(m,'script30.json',['--quality','prod','--frames',str(a),str(b),'--jobs','1'])
        rcj,Rj=prender(m,'script30.json',['--quality','prod','--frames',str(a),str(b),'--jobs',str(j)])
        h1=[h for _,h in R1.get('全コマのmd5',[])]; hj=[h for _,h in Rj.get('全コマのmd5',[])]
        i1=[g for g,_ in R1.get('全コマのmd5',[])]
        single[(m,a,b)]=h1
        rec(P,f'R2 30秒 {m} {a}〜{b}コマ:{j}並列(境目 {[c[0] for c in Rj.get("区間",[])][1:]})と1並列が全コマ同じ',
            rc1==0 and rcj==0 and h1==hj and i1==list(range(a,b)) and Rj.get('つないだ動画',{}).get('コマ数')==b-a,
            {'1並列':brief(R1),f'{j}並列':brief(Rj),'コマ番号':[i1[:1],i1[-1:]]})
    # R3 人物入りで強制終了 → 描き直し
    e=dict(os.environ,PRENDER_FAULT='1:kill9@120',PRENDER_FAULT_ONCE='1')
    rc,R=prender('9x16','script30.json',['--quality','prod','--frames','110','130','--jobs','2','--retry','1'],e)
    h=[x for _,x in R.get('全コマのmd5',[])]
    rec(P,'R3 人物入り:区間1を1回目だけ強制終了(-9)→ 区間1だけ描き直し、全コマが1並列と同じ',
        rc==0 and [x['区間'] for x in R.get('描き直し',[])]==[[1]] and h==single[('9x16',110,130)],brief(R)|{'各区間':R.get('各区間')})
    OUT[P]['合計時間(秒)']=round(time.perf_counter()-t0,1)

shutil.rmtree(tmp,ignore_errors=True)
json.dump(OUT,open(RES_PATH,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
allok=all(v['合格'] for k in OUT if isinstance(OUT[k],dict) for v in OUT[k].values() if isinstance(v,dict) and '合格' in v)
print('すべて合格' if allok else '不合格あり'); sys.exit(0 if allok else 1)
