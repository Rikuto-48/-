# 並列で描いて1本の動画にする(30秒対応)。尺・コマ数・音声は台本から読む。
# 使い方:
#   python3 prender.py 9x16 出力.mp4 --script script30.json [--jobs 4] [--quality prod|check] [--probe] [--report 結果.json]
#   --probe:絵を描かずにコマ番号の模様を書く試験(900コマの流れ・欠落の検出を短時間で確かめる)
# 手順と点検:
#   1) validate.py で台本を点検(エラーがあれば描かない)
#   2) コマを jobs 個の区間に分け、区間ごとに render.py を並列で動かす(各区間は音声なしの動画+記録JSON)
#   3) 各区間:終了コードが0か/記録JSONがあり「完了」か/書いたコマ番号が区間の全部で抜け・重複が無いか/動画のコマ数が区間と同じか
#      → 1つでも違えば、その区間を名指しして止める(つなぎ合わせない)
#   4) 区間をつなぎ(再エンコードしない)、台本の音声を付ける(-14 LUFS)。尺は台本の尺で切る
#   5) 出来た動画:コマ数=尺×fps か/映像と音声の長さが尺と1コマ以内で同じか。--probe のときは全コマを読み、コマ番号が 0,1,2… と順に並ぶか
import subprocess, json, os, sys, time, tempfile, shutil, hashlib
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE)
import validate

def probe_count(path):
    r=subprocess.run(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames','-of','csv=p=0',path],capture_output=True,text=True)
    return int(r.stdout.strip() or 0)
def probe_dur(path,kind):
    r=subprocess.run(['ffprobe','-v','error','-select_streams',kind,'-show_entries','stream=duration','-of','csv=p=0',path],capture_output=True,text=True)
    return float(r.stdout.strip() or 'nan')

def main(argv):
    a=list(argv); mode=a[0]; out=a[1]
    opt=lambda k,d=None:(a[a.index(k)+1] if k in a else d)
    script=opt('--script'); jobs=int(opt('--jobs',4)); q=opt('--quality','check'); probe='--probe' in a; rep=opt('--report')
    R={'形':mode,'台本':script,'並列数':jobs,'画質':'試験(コマ番号の模様)' if probe else q,'開始':time.strftime('%Y-%m-%d %H:%M:%S')}
    t0=time.perf_counter()
    V=validate.check(script); R['台本の点検']={'合格':V['合格'],'エラー':V['エラー'],'注意':V['注意']}
    def done(ok,msg=None):
        R['結果']='合格' if ok else '不合格';
        if msg: R['止めた理由']=msg
        R['時間(秒)']=round(time.perf_counter()-t0,1)
        if rep: json.dump(R,open(rep,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
        print(json.dumps(R,ensure_ascii=False,indent=1)); return 0 if ok else 1
    if not V['合格']: return done(False,'台本の点検でエラー')
    S=validate.load_script(script); fps=S.get('fps',30); N=V['コマ数']; dur=S['duration']
    AU={'mix':'../audio/mix10.wav',**S.get('audio',{})}; mix=os.path.normpath(os.path.join(HERE,AU['mix']))
    tmp=tempfile.mkdtemp(prefix='prender_')
    try:
        chunks=[(i*N//jobs,(i+1)*N//jobs) for i in range(jobs)]
        R['区間']=[list(c) for c in chunks]
        ps=[]; tr=time.perf_counter()
        for i,(s,e) in enumerate(chunks):
            env=dict(os.environ)
            f=os.environ.get('PRENDER_FAULT','')   # 試験用:"区間番号:crash@コマ" など。指定した区間にだけ渡す
            env.pop('RENDER_FAULT',None)
            if f and f.split(':')[0]==str(i): env['RENDER_FAULT']=f.split(':',1)[1]
            cmd=['python3',os.path.join(HERE,'render.py'),mode,f'{tmp}/seg{i}.mkv','--range',str(s),str(e),'--video-only',q,'--manifest',f'{tmp}/seg{i}.json','--script',script]+(['--probe'] if probe else [])
            ps.append(subprocess.Popen(cmd,env=env,stdout=subprocess.DEVNULL,stderr=open(f'{tmp}/seg{i}.log','w')))
        rcs=[p.wait() for p in ps]; R['描画の時間(秒)']=round(time.perf_counter()-tr,1)
        R['各区間']=[]; bad=[]
        for i,(s,e) in enumerate(chunks):
            r={'区間':i,'コマ':[s,e],'終了コード':rcs[i]}
            mf=f'{tmp}/seg{i}.json'
            if rcs[i]!=0: bad.append(f'区間{i}:異常終了(終了コード {rcs[i]})')
            if not os.path.exists(mf): bad.append(f'区間{i}:記録が無い(最後まで描けていない)'); R['各区間'].append(r); continue
            M=json.load(open(mf)); got=[g for g,_ in M['コマ']]
            r['書いたコマ数']=len(got); miss=sorted(set(range(s,e))-set(got)); dup=len(got)-len(set(got))
            if miss: bad.append(f'区間{i}:欠けたコマ {miss[:10]}')
            if dup: bad.append(f'区間{i}:重複したコマ {dup}')
            if got!=sorted(got): bad.append(f'区間{i}:コマの順番が違う')
            n=probe_count(f'{tmp}/seg{i}.mkv') if os.path.exists(f'{tmp}/seg{i}.mkv') else 0
            r['動画のコマ数']=n
            if n!=e-s: bad.append(f'区間{i}:動画のコマ数 {n} が区間の {e-s} と違う')
            r['md5(コマの一覧)']=hashlib.md5(json.dumps(M['コマ']).encode()).hexdigest()
            R['各区間'].append(r)
        if bad: R['見つかった異常']=bad; return done(False,'区間の点検で異常')
        R['全コマのmd5']=[m for i in range(jobs) for m in json.load(open(f'{tmp}/seg{i}.json'))['コマ']]
        # つなぐ+音声
        with open(f'{tmp}/list.txt','w') as f:
            for i in range(jobs): f.write(f"file '{tmp}/seg{i}.mkv'\n")
        te=time.perf_counter()
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{tmp}/list.txt','-i',mix,'-map','0:v','-map','1:a','-c:v','copy',
            '-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-t',f'{dur:.3f}','-movflags','+faststart',out],check=True)
        R['つなぎ+音声(秒)']=round(time.perf_counter()-te,1)
        # 出来た動画の点検
        n=probe_count(out); vd=probe_dur(out,'v:0'); ad=probe_dur(out,'a:0')
        R['出来た動画']={'ファイル':out,'コマ数':n,'映像の長さ':vd,'音声の長さ':ad,'台本の尺':dur}
        err=[]
        if n!=N: err.append(f'コマ数 {n} が {N} と違う')
        if abs(vd-dur)>1/fps: err.append(f'映像の長さ {vd} が尺と違う')
        if abs(ad-dur)>1/fps: err.append(f'音声の長さ {ad} が尺と違う')
        if probe:   # 全コマを読み、模様からコマ番号を読む
            W,H=json.load(open(f'{tmp}/seg0.json'))['大きさ']
            raw=subprocess.run(['ffmpeg','-v','error','-i',out,'-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
            fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W); ids=[]
            for im in fr:
                ids.append(sum(int(im[(b//4)*32+20,(b%4)*32+20]>128)<<b for b in range(12)))
            R['出来た動画']['読んだコマ番号']={'数':len(ids),'最初':ids[:3],'最後':ids[-3:],'順に並ぶ':ids==list(range(N))}
            if ids!=list(range(N)):
                d=[k for k in range(min(len(ids),N)) if ids[k]!=k]; err.append(f'コマ番号が順に並ばない(最初のずれ {d[:1]})')
        if err: R['見つかった異常']=err; return done(False,'出来た動画の点検で異常')
        return done(True)
    finally:
        shutil.rmtree(tmp,ignore_errors=True)

if __name__=='__main__': sys.exit(main(sys.argv[1:]))
