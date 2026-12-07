# 並列で描いて1本の動画にする(30秒対応・安定化版)。尺・コマ数・音声は台本から読む。
# 使い方:
#   python3 prender.py 9x16 出力.mp4 --script script30.json [--jobs 2] [--ffmpeg-threads 2] [--quality prod|check]
#                      [--probe] [--frames 開始 終了] [--retry 1] [--report 結果.json]
#   --jobs:並列数(省略時は標準設定 STD。空きメモリが足りないときは自動で減らし、報告に書く)
#   --ffmpeg-threads:区間動画のエンコードのスレッド数(省略時は標準設定)
#   --probe:絵を描かずにコマ番号の模様を書く軽量試験
#   --frames:一部のコマだけ(短区間の試験用)。音声もその範囲を切り出す
#   --retry:異常があった区間だけを、1つずつ(並列なしで)描き直す回数。0なら描き直さない
# 手順と点検:
#   1) validate.py で台本を点検(エラーがあれば描かない)
#   2) コマを区間に分け、区間ごとに render.py を並列で動かす(各区間は音声なしの動画+記録JSON)
#   3) 各区間を点検:終了コード/記録の「完了」/記録の範囲=指示した範囲/コマ番号の抜け・重複・順番/区間動画のコマ数
#      異常のあった区間は、区間番号・終了コード・ログを ../logs/ に保存し、--retry の回数だけその区間だけを描き直す
#   4) 区間をつなぎ(再エンコードしない)、台本の音声を付ける(-14 LUFS)。作るのは作業用のファイル
#   5) つないだ動画を点検:コマ数/コマの並び(区間ごとのコマのmd5の並びと、つないだ動画のコマのmd5の並びが同じ)/
#      映像・音声の長さ/音声のずれ(元の音声との相互相関)/--probe のときはコマ番号を読み直す
#   6) すべて合格したときだけ、作業用のファイルを「出力.mp4」に置き換える(不合格なら出力は作らない・前のファイルも消さない)
import subprocess, json, os, sys, time, tempfile, shutil, hashlib, signal, wave
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,HERE)
import validate, monitor

# 標準設定(速さより安定性を優先。../audit/安定性_計測.json の計測で決めた・2026-12-07)
#   縦10秒・本番画質:2並列×FFmpeg2スレッド=最大2967MB・88秒/4並列=最大4772MB・58秒/1並列=最大1804MB・148秒(16GBのマシン)
#   4並列は速いが、メモリの最大が2並列の約1.6倍で、メモリの少ないマシンでの余裕が小さいため、標準は2並列にする
STD={'jobs':2,'ffmpeg_threads':2}
# 区間1つあたりのメモリの見込み(MB)。計測した最大値(描画ワーカー1並列のとき1197MB・FFmpeg 2スレッドで547MB・自動で653MB)に余裕を足したもの
EST_MB={'render':1300,'ffmpeg_per_thread':40,'ffmpeg_base':550}
LOGS=os.path.join(HERE,'../logs')

def ffprobe(args):
    return subprocess.run(['ffprobe','-v','error',*args],capture_output=True,text=True).stdout.strip()
def probe_count(path):
    return int(ffprobe(['-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames','-of','csv=p=0',path]) or 0)
def probe_stream(path,kind,key):
    v=ffprobe(['-select_streams',kind,'-show_entries',f'stream={key}','-of','csv=p=0',path])
    try: return float(v)
    except ValueError: return float('nan')
def framemd5(path):
    r=subprocess.run(['ffmpeg','-v','error','-i',path,'-map','0:v','-f','framemd5','-'],capture_output=True,text=True).stdout
    return [l.split(',')[-1].strip() for l in r.splitlines() if l and not l.startswith('#')]
def sig_name(rc):
    if rc is None: return None
    if rc<0:
        try: return f'シグナル{-rc}({signal.Signals(-rc).name})で強制終了'
        except ValueError: return f'シグナル{-rc}'
    return None
def read_mono(path,sr=48000,ss=None,t=None):
    cmd=['ffmpeg','-v','error',*(['-ss',str(ss)] if ss else []),'-i',path,*(['-t',str(t)] if t else []),'-map','0:a','-ac','1','-ar',str(sr),'-f','f32le','-']
    return np.frombuffer(subprocess.run(cmd,capture_output=True).stdout,np.float32)
def lag_ms(a,b,sr=48000,maxlag=0.1):
    """b が a に対して何ミリ秒ずれているか(相互相関の最大の位置)"""
    n=min(len(a),len(b)); a=a[:n]-a[:n].mean(); b=b[:n]-b[:n].mean(); m=1<<int(np.ceil(np.log2(2*n)))
    c=np.fft.irfft(np.fft.rfft(b,m)*np.conj(np.fft.rfft(a,m)),m); L=int(maxlag*sr)
    c=np.concatenate([c[-L:],c[:L+1]]); return round((int(np.argmax(c))-L)/sr*1000,2)

def main(argv):
    a=list(argv); mode=a[0]; out=os.path.abspath(a[1])
    opt=lambda k,d=None:(a[a.index(k)+1] if k in a else d)
    script=opt('--script'); q=opt('--quality','check'); probe='--probe' in a; rep=opt('--report')
    jobs=int(opt('--jobs',STD['jobs'])); fth=int(opt('--ffmpeg-threads',STD['ffmpeg_threads'])); retry=int(opt('--retry',1))
    frames=[int(a[a.index('--frames')+1]),int(a[a.index('--frames')+2])] if '--frames' in a else None
    run_id=time.strftime('%Y%m%d_%H%M%S')+f'_{mode}_{os.getpid()}'
    R={'形':mode,'台本':script,'画質':'軽量試験(コマ番号の模様)' if probe else q,'開始':time.strftime('%Y-%m-%d %H:%M:%S'),'実行ID':run_id,
       '指定':{'並列数':jobs,'FFmpegのスレッド数':fth,'描き直しの回数':retry,'コマの範囲':frames}}
    t0=time.perf_counter(); mon=monitor.Monitor(os.getpid()).start()
    tmp=tempfile.mkdtemp(prefix='prender_'); logdir=os.path.join(LOGS,run_id)
    def save_logs(i,extra):
        os.makedirs(logdir,exist_ok=True)
        for ext in ('log','json'):
            if os.path.exists(f'{tmp}/seg{i}.{ext}'): shutil.copy(f'{tmp}/seg{i}.{ext}',f'{logdir}/区間{i}_試行{extra}.{ext}')
    def done(ok,msg=None):
        mon.stop(); R['メモリ・CPU']=mon.result()
        R['結果']='合格' if ok else '不合格'; R['確定']=bool(ok)
        if msg: R['止めた理由']=msg
        R['時間(秒)']=round(time.perf_counter()-t0,1)
        if not ok:
            os.makedirs(logdir,exist_ok=True); R['ログの保存先']=os.path.relpath(logdir,os.path.join(HERE,'../..'))
            json.dump(R,open(f'{logdir}/報告.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
        if rep: json.dump(R,open(rep,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
        print(json.dumps({k:v for k,v in R.items() if k!='全コマのmd5'},ensure_ascii=False,indent=1)); return 0 if ok else 1
    try:
        # 1) 台本の点検
        V=validate.check(script); R['台本の点検']={'合格':V['合格'],'エラー':V['エラー'],'注意':V['注意']}
        if not V['合格']: return done(False,'台本の点検でエラー(描画を始めていない)')
        S=validate.load_script(script); fps=S['fps'] if 'fps' in S else 30; N=V['コマ数']
        if mode not in S['layout']: return done(False,f'この台本に {mode} のレイアウトが無い')
        F0,F1=frames or [0,N]
        if not(0<=F0<F1<=N): return done(False,f'コマの範囲 {F0}〜{F1} が 0〜{N} の外')
        AU={'mix':'../audio/mix10.wav',**S.get('audio',{})}; mix=os.path.normpath(os.path.join(HERE,AU['mix']))
        # メモリの見込みで並列数を決める(足りなければ減らす)
        need=EST_MB['render']+EST_MB['ffmpeg_base']+EST_MB['ffmpeg_per_thread']*fth
        avail=monitor.mem_available()/2**20; cg=None
        try:
            v=open('/sys/fs/cgroup/memory.max').read().strip()
            if v!='max': cg=int(v)/2**20; avail=min(avail,cg)
        except OSError: pass
        fit=max(1,int(avail*0.6//need)); use=min(jobs,fit,F1-F0)
        R['並列数の決定']={'指定':jobs,'空きメモリ(MB)':round(avail),'cgroupの上限(MB)':cg,'1区間の見込み(MB)':need,'空きの6割で動かせる数':fit,'使った並列数':use}
        if use<jobs: R['並列数の決定']['注意']='空きメモリが足りないため並列数を減らした'
        n=F1-F0; chunks=[(F0+i*n//use,F0+(i+1)*n//use) for i in range(use)]
        R['区間']=[list(c) for c in chunks]
        def launch(i,s,e,attempt):
            env=dict(os.environ,PRENDER_VALIDATED='1'); env.pop('RENDER_FAULT',None)
            f=os.environ.get('PRENDER_FAULT','')   # 試験用:"区間番号:異常"。PRENDER_FAULT_ONCE=1 なら最初の試行だけ
            if f and f.split(':')[0]==str(i) and not(os.environ.get('PRENDER_FAULT_ONCE') and attempt>0): env['RENDER_FAULT']=f.split(':',1)[1]
            for x in (f'{tmp}/seg{i}.mkv',f'{tmp}/seg{i}.json'):
                if os.path.exists(x): os.remove(x)
            cmd=['python3',os.path.join(HERE,'render.py'),mode,f'{tmp}/seg{i}.mkv','--range',str(s),str(e),'--video-only',q,'--ffmpeg-threads',str(fth),
                 '--manifest',f'{tmp}/seg{i}.json','--script',script]+(['--probe'] if probe else [])
            return subprocess.Popen(cmd,env=env,stdout=subprocess.DEVNULL,stderr=open(f'{tmp}/seg{i}.log','w'))
        def check_seg(i,s,e,rc):
            bad=[]; r={'区間':i,'コマ':[s,e],'終了コード':rc}
            if sig_name(rc): r['終了の理由']=sig_name(rc)
            if rc!=0: bad.append(f'区間{i}:異常終了(終了コード {rc}{"、"+sig_name(rc) if sig_name(rc) else ""})')
            mf=f'{tmp}/seg{i}.json'
            if not os.path.exists(mf): bad.append(f'区間{i}:記録が無い(最後まで描けていない)'); return r,bad
            try: M=json.load(open(mf))
            except ValueError: bad.append(f'区間{i}:記録が壊れている'); return r,bad
            if M.get('完了') is not True: bad.append(f'区間{i}:記録の「完了」が true でない')
            if M.get('範囲')!=[s,e]: bad.append(f'区間{i}:記録の範囲 {M.get("範囲")} が指示した範囲 {[s,e]} と違う')
            got=[g for g,_ in M.get('コマ',[])]; r['書いたコマ数']=len(got)
            miss=sorted(set(range(s,e))-set(got)); extra=sorted(set(got)-set(range(s,e)))
            dup=sorted({g for g in got if got.count(g)>1})
            if miss: bad.append(f'区間{i}:欠けたコマ {miss[:10]}')
            if dup: bad.append(f'区間{i}:重複したコマ {dup[:10]}')
            if extra: bad.append(f'区間{i}:範囲の外のコマ {extra[:10]}')
            if not miss and not dup and got!=list(range(s,e)): bad.append(f'区間{i}:コマの順番が違う(最初の違い {[k+s for k in range(len(got)) if got[k]!=k+s][:1]})')
            if os.path.exists(f'{tmp}/seg{i}.mkv'):
                c=probe_count(f'{tmp}/seg{i}.mkv'); r['動画のコマ数']=c
                if c!=e-s: bad.append(f'区間{i}:動画のコマ数 {c} が区間の {e-s} と違う')
            else: bad.append(f'区間{i}:区間動画が無い')
            return r,bad
        # 2) 3) 描画と区間の点検(異常のあった区間だけ描き直す)
        tr=time.perf_counter(); todo=list(range(use)); R['各区間']={}; R['描き直し']=[]; attempt=0; bad_all={}
        while todo:
            if attempt==0: ps={i:launch(i,*chunks[i],0) for i in todo}; rcs={i:p.wait() for i,p in ps.items()}
            else:   # 描き直しは1区間ずつ(メモリに余裕を持たせる)
                rcs={}
                for i in todo: rcs[i]=launch(i,*chunks[i],attempt).wait()
            nxt=[]
            for i in todo:
                r,bad=check_seg(i,*chunks[i],rcs[i]); r['試行']=attempt+1; R['各区間'][i]=r
                if bad: save_logs(i,attempt+1); bad_all[i]=bad; nxt.append(i)
                else: bad_all.pop(i,None)
            if nxt and attempt<retry: R['描き直し'].append({'試行':attempt+2,'区間':nxt,'理由':{i:bad_all[i] for i in nxt}})
            attempt+=1; todo=nxt if attempt<=retry else []
            if not nxt: break
        R['各区間']=[R['各区間'][i] for i in range(use)]; R['描画の時間(秒)']=round(time.perf_counter()-tr,1)
        if bad_all:
            R['見つかった異常']=[b for i in sorted(bad_all) for b in bad_all[i]]
            return done(False,'区間の点検で異常(つなぎ合わせていない)')
        R['全コマのmd5']=[m for i in range(use) for m in json.load(open(f'{tmp}/seg{i}.json'))['コマ']]
        seg_fm=[h for i in range(use) for h in framemd5(f'{tmp}/seg{i}.mkv')]
        # 4) つなぐ+音声(作業用のファイル)
        with open(f'{tmp}/list.txt','w') as f:
            for i in range(use): f.write(f"file '{tmp}/seg{i}.mkv'\n")
        part=f'{tmp}/作業中.mp4'; ss=F0/fps; dur=(F1-F0)/fps
        te=time.perf_counter()
        # 音量の正規化(loudnorm)は、先に切った短い音声にかけると最後が約0.07秒欠ける(2026-12-07の回帰試験R2で見つけた)。
        # 範囲を指定したときは、音声全体を正規化してから切る(全体を書き出したときと同じ音になる)。全体のときは今までと同じ
        AF='loudnorm=I=-14:TP=-1.5:LRA=11'
        if F0 or F1!=N: AF+=f',atrim=start={ss:.6f}:duration={dur:.6f},asetpts=PTS-STARTPTS'
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{tmp}/list.txt','-i',mix,
            '-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-af',AF,'-ar','48000',
            '-t',f'{dur:.6f}','-movflags','+faststart',part],check=True)
        R['つなぎ+音声(秒)']=round(time.perf_counter()-te,1)
        # 5) つないだ動画の点検
        c=probe_count(part); vd=probe_stream(part,'v:0','duration'); ad=probe_stream(part,'a:0','duration')
        vs=probe_stream(part,'v:0','start_time'); as_=probe_stream(part,'a:0','start_time')
        fm=framemd5(part)
        R['つないだ動画']={'コマ数':c,'映像の長さ':vd,'音声の長さ':ad,'映像の開始':vs,'音声の開始':as_,'尺':round(dur,4),
                       'コマの並び(区間と同じ)':fm==seg_fm}
        err=[]
        if c!=F1-F0: err.append(f'コマ数 {c} が {F1-F0} と違う')
        if fm!=seg_fm:
            d=[k for k in range(min(len(fm),len(seg_fm))) if fm[k]!=seg_fm[k]]
            err.append(f'つないだ動画のコマの並びが区間と違う(数 {len(fm)}/{len(seg_fm)}、最初の違い {d[:1]})')
        if abs(vd-dur)>1/fps: err.append(f'映像の長さ {vd} が {dur:.3f} と違う')
        if abs(ad-dur)>1/fps: err.append(f'音声の長さ {ad} が {dur:.3f} と違う')
        if abs(vs)>1e-3 or abs(as_)>1e-3: err.append(f'映像・音声の始まりが0でない({vs}/{as_})')
        A=read_mono(part); B=read_mono(mix,ss=ss,t=dur)
        if np.abs(B).max()>1e-4:
            lg=lag_ms(B,A); R['つないだ動画']['音声のずれ(ミリ秒)']=lg
            if abs(lg)>1.0: err.append(f'音声が元の音声と {lg} ミリ秒ずれている')
        if probe:   # 全コマを読み、模様からコマ番号を読む
            W,H=json.load(open(f'{tmp}/seg0.json'))['大きさ']
            raw=subprocess.run(['ffmpeg','-v','error','-i',part,'-f','rawvideo','-pix_fmt','gray','-'],capture_output=True).stdout
            fr=np.frombuffer(raw,np.uint8).reshape(-1,H,W)
            ids=[sum(int(im[(b//4)*32+20,(b%4)*32+20]>128)<<b for b in range(12)) for im in fr]
            ok_ids=ids==list(range(F0,F1))
            R['つないだ動画']['読んだコマ番号']={'数':len(ids),'最初':ids[:3],'最後':ids[-3:],'順に並ぶ':ok_ids}
            if not ok_ids: err.append('読んだコマ番号が順に並ばない')
        if err:
            R['見つかった異常']=err; os.makedirs(logdir,exist_ok=True); shutil.copy(part,f'{logdir}/不合格_作業中.mp4')
            return done(False,'つないだ動画の点検で異常(出力は作っていない)')
        # 6) 合格したときだけ確定
        os.makedirs(os.path.dirname(out),exist_ok=True); shutil.copy(part,out+'.確定前'); os.replace(out+'.確定前',out)
        R['出力']={'ファイル':out,'sha256':hashlib.sha256(open(out,'rb').read()).hexdigest()}
        return done(True)
    except Exception as ex:   # 想定外の例外も、原因が分かる形で報告して止める(出力は作らない)
        import traceback; R['例外']=traceback.format_exc().splitlines()[-3:]
        return done(False,f'想定外のエラー:{type(ex).__name__}: {ex}')
    finally:
        shutil.rmtree(tmp,ignore_errors=True)

if __name__=='__main__': sys.exit(main(sys.argv[1:]))
