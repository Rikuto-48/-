# 並列の安定性の計測(縦型10秒・人物入り・本番画質)。本番の30秒動画は作らない。
# 使い方:python3 measure_stability.py [--quick]   → ../audit/安定性_計測.json
# 1. 改修前(遅延読み込みの前)の描画プログラムで、4並列のメモリを測る(終了コード-9が出た設定の再現。出力は作らず、区間動画は一時フォルダに書いて消す)
# 2. 改修後の prender.py で、並列数 1/2/4 × FFmpegのスレッド数 1/2/自動(0)を測る:メモリ合計の最大・プロセスごとの最大・CPU使用率・時間・合否
#    どの設定でも全300コマのmd5が同じか(設定によって絵が変わらないか)も確かめる
# 改修前のプログラムは git の 1c3ca4a(監査対象)から一時ファイルに取り出し、終わったら消す
import subprocess, json, os, sys, tempfile, time, shutil
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import monitor
BEFORE=os.environ.get('BEFORE_COMMIT','1c3ca4a')
SCRIPT='script10_f.json'; MODE='9x16'
quick='--quick' in sys.argv
OUT={'目的':'縦型10秒の4並列でワーカーが終了コード-9で終わった件の調査と、安定して動く標準設定の決定',
     '台本':SCRIPT,'形':MODE,'画質':'本番(x264 slow CRF17)','マシン':{'CPUのコア数':os.cpu_count(),'メモリ(MB)':round(monitor.mem_total()/2**20)}}
try:
    v=open('/sys/fs/cgroup/memory.max').read().strip(); OUT['マシン']['cgroupのメモリ上限']=v
except OSError: OUT['マシン']['cgroupのメモリ上限']='読めない'
tmp=tempfile.mkdtemp(prefix='measure_')

# 1. 改修前の4並列
old=os.path.join(HERE,'_render_before_tmp.py')
open(old,'wb').write(subprocess.run(['git','-C',HERE,'show',f'{BEFORE}:./render.py'],capture_output=True,check=True).stdout)
try:
    t0=time.perf_counter(); mon=monitor.Monitor(os.getpid()).start(); ps=[]
    for i,(s,e) in enumerate([(0,75),(75,150),(150,225),(225,300)]):
        ps.append(subprocess.Popen(['python3',old,MODE,f'{tmp}/b{i}.mkv','--range',str(s),str(e),'--video-only','prod','--script',SCRIPT],
                                   cwd=HERE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,env=dict(os.environ,PRENDER_VALIDATED='1')))
    rcs=[p.wait() for p in ps]; mon.stop()
    OUT['改修前(1c3ca4a)の4並列']={'終了コード':rcs,**mon.result()}
    print('改修前 4並列',rcs,mon.result()['メモリ合計の最大(MB)'],flush=True)
finally:
    os.remove(old)

# 2. 改修後
rows=[]; ref=None
for jobs in (1,2,4):
    for fth in ((2,) if quick else (1,2,0)):
        rep=f'{tmp}/r.json'
        rc=subprocess.run(['python3',os.path.join(HERE,'prender.py'),MODE,f'{tmp}/o.mp4','--script',SCRIPT,'--quality','prod',
                           '--jobs',str(jobs),'--ffmpeg-threads',str(fth),'--retry','0','--report',rep],stdout=subprocess.DEVNULL).returncode
        R=json.load(open(rep,encoding='utf-8')); md5=[h for _,h in R.get('全コマのmd5',[])]
        if ref is None and md5: ref=md5
        m=R.get('メモリ・CPU',{})
        row={'並列数':jobs,'FFmpegのスレッド数':'自動' if fth==0 else fth,'結果':R['結果'],'終了コード':rc,
             '使った並列数':R.get('並列数の決定',{}).get('使った並列数'),
             'メモリ合計の最大(MB)':m.get('メモリ合計の最大(MB)'),'描画ワーカー1つの最大(MB)':max([x[0] for x in m.get('プロセスごとの最大(MB)',[]) if 'render.py' in x[1]] or [None]),
             'FFmpeg1つの最大(MB)':max([x[0] for x in m.get('プロセスごとの最大(MB)',[]) if x[1].startswith('ffmpeg')] or [None]),
             '空きメモリの最小(MB)':m.get('空きメモリの最小(MB)'),'CPU使用率(%)':m.get('CPU使用率(全コア平均%)'),'時間(秒)':R.get('時間(秒)'),
             '全300コマ':len(md5),'絵が1つ目の設定と同じ':md5==ref,'異常':R.get('見つかった異常'),'区間の終了コード':[x.get('終了コード') for x in R.get('各区間',[])]}
        rows.append(row); print(row,flush=True)
OUT['改修後(並列数×FFmpegのスレッド数)']=rows
shutil.rmtree(tmp,ignore_errors=True)
json.dump(OUT,open(os.path.join(HERE,'../audit/安定性_計測.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print('保存:../audit/安定性_計測.json')
