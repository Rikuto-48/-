# 処理中のメモリとCPUを測る(追加のライブラリなし。Linux の /proc を読む)。
# 使い方(プログラムから):m=Monitor(root_pid); m.start() … m.stop() → m.result()
#   root_pid とその子・孫(描画のワーカー・FFmpeg)のメモリ(RSS)の合計の最大値、プロセスごとの最大値、CPU使用率(全体)を記録する
import os, threading, time

def _children():
    kids={}
    for p in os.listdir('/proc'):
        if not p.isdigit(): continue
        try:
            st=open(f'/proc/{p}/stat').read(); r=st.rfind(')'); f=st[r+2:].split()
            kids.setdefault(int(f[1]),[]).append(int(p))
        except OSError: pass
    return kids
def _tree(root):
    k=_children(); out=[root]; i=0
    while i<len(out): out+=k.get(out[i],[]); i+=1
    return out
def _rss(pid):
    try:
        for l in open(f'/proc/{pid}/status'):
            if l.startswith('VmRSS:'): return int(l.split()[1])*1024
    except OSError: pass
    return 0
def _name(pid):
    try: return open(f'/proc/{pid}/cmdline','rb').read().split(b'\0')[0].decode().split('/')[-1]+(' '+' '.join(a.decode() for a in open(f'/proc/{pid}/cmdline','rb').read().split(b'\0')[1:3]))
    except OSError: return '?'
def _cpu():
    f=open('/proc/stat').readline().split()[1:]; v=list(map(int,f)); return sum(v),v[3]+v[4]
def mem_total():
    for l in open('/proc/meminfo'):
        if l.startswith('MemTotal:'): return int(l.split()[1])*1024
def mem_available():
    for l in open('/proc/meminfo'):
        if l.startswith('MemAvailable:'): return int(l.split()[1])*1024

class Monitor:
    def __init__(s,root,dt=0.2): s.root=root; s.dt=dt; s.peak=0; s.per={}; s.minavail=None; s.run=True; s.samples=0
    def _loop(s):
        while s.run:
            t=_tree(s.root); tot=0
            for p in t:
                r=_rss(p); tot+=r
                if r>s.per.get(p,(0,''))[0]: s.per[p]=(r,_name(p))
            s.peak=max(s.peak,tot); a=mem_available(); s.minavail=a if s.minavail is None else min(s.minavail,a); s.samples+=1
            time.sleep(s.dt)
    def start(s): s.c0=_cpu(); s.t0=time.perf_counter(); s.th=threading.Thread(target=s._loop,daemon=True); s.th.start(); return s
    def stop(s):
        s.run=False; s.th.join(); c1=_cpu(); tot=c1[0]-s.c0[0]; idle=c1[1]-s.c0[1]
        s.cpu=round(100*(1-idle/tot),1) if tot else None; s.wall=round(time.perf_counter()-s.t0,1); return s
    def result(s):
        top=sorted(s.per.values(),reverse=True)[:8]
        return {'メモリ合計の最大(MB)':round(s.peak/2**20),'プロセスごとの最大(MB)':[[round(r/2**20),n] for r,n in top],
                '空きメモリの最小(MB)':round((s.minavail or 0)/2**20),'マシンのメモリ(MB)':round(mem_total()/2**20),
                'CPU使用率(全コア平均%)':s.cpu,'CPUのコア数':os.cpu_count(),'時間(秒)':s.wall,'測った回数':s.samples}
