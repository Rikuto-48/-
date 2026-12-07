# 10秒テストを作りながら、工程ごとの処理時間を測る(音声・描画・エンコード)。
# 使い方:python3 bench.py 9x16 出力.mp4   → ../audit/処理速度_計測_9x16.json
#        SCRIPT=script10_b.json TAG=_追加原画版 python3 bench.py 9x16 出力.mp4 → ../audit/処理速度_計測_9x16_追加原画版.json
# 本番の出力は「4並列で描画 → 本番設定でエンコード」で作る。確認用の設定は比較のために測るだけ。
import subprocess, time, json, os, sys, tempfile, re
HERE=os.path.dirname(os.path.abspath(__file__)); A=os.path.join(HERE,'../audio/')
mode=sys.argv[1]; out=sys.argv[2]; JOBS=int(os.environ.get('JOBS','4'))
SC=os.environ.get('SCRIPT'); SCA=['--script',SC] if SC else []; TAG=os.environ.get('TAG','')
W,H=(1080,1920) if mode=='9x16' else (1920,1080); FPS=30; N=300
tmp=tempfile.mkdtemp(prefix='bench_')
R={'条件':{'台本':SC or 'script10.json','形':mode,'大きさ':f'{W}x{H}','コマ数':N,'CPU':os.cpu_count(),'GPU':'なし','並列数':JOBS}}
def run(cmd,**k):
    t=time.perf_counter(); subprocess.run(cmd,check=True,**k); return round(time.perf_counter()-t,2)

# 1) 音声
R['音声']={'ミックス作成(mix10.py)':run(['python3',os.path.join(HERE,'mix10.py'),f'{tmp}/m.wav',f'{tmp}/v.wav'],stdout=subprocess.DEVNULL),
          '音量調整+AAC変換(ffmpeg loudnorm)':run(['ffmpeg','-v','error','-y','-i',A+'mix10.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-c:a','aac','-b:a','192k',f'{tmp}/a.m4a'])}

# 2) 描画:1本で(工程ごとの内訳つき)と、並列で
serial=f'{tmp}/serial.raw'
R['描画']={'1プロセス':{'時間':run(['python3',os.path.join(HERE,'render.py'),mode,serial,'--timing',f'{tmp}/t.json',*SCA])}}
R['描画']['1プロセス']['内訳']=json.load(open(f'{tmp}/t.json',encoding='utf-8'))
chunks=[(i*N//JOBS,(i+1)*N//JOBS) for i in range(JOBS)]
t=time.perf_counter()
ps=[subprocess.Popen(['python3',os.path.join(HERE,'render.py'),mode,f'{tmp}/p{i}.raw','--range',str(a),str(b),*SCA]) for i,(a,b) in enumerate(chunks)]
for p in ps: p.wait()
R['描画'][f'{JOBS}並列']={'時間':round(time.perf_counter()-t,2)}
with open(f'{tmp}/par.raw','wb') as f:
    for i in range(JOBS): f.write(open(f'{tmp}/p{i}.raw','rb').read())
R['描画']['並列と1プロセスの結果が同じ']=open(serial,'rb').read()==open(f'{tmp}/par.raw','rb').read()

# 3) エンコード(映像のみ)の設定を比べる。画質は描画したコマ(無圧縮)と比べたSSIM・PSNR
raw_in=['-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i',serial]
presets={'本番(x264 slow, CRF17)':['-preset','slow','-crf','17'],
         '中間(x264 medium, CRF18)':['-preset','medium','-crf','18'],
         '確認用(x264 veryfast, CRF20)':['-preset','veryfast','-crf','20'],
         '確認用・最速(x264 ultrafast, CRF23)':['-preset','ultrafast','-crf','23']}
R['エンコード']={}
for name,opt in presets.items():
    o=f'{tmp}/{len(R["エンコード"])}.mp4'
    sec=run(['ffmpeg','-v','error','-y',*raw_in,'-c:v','libx264',*opt,'-pix_fmt','yuv420p',o])
    q=subprocess.run(['ffmpeg','-v','info','-i',o,*raw_in,'-lavfi','[0:v]format=yuv420p[a];[1:v]format=yuv420p[b];[a][b]ssim;[0:v]format=yuv420p[c];[1:v]format=yuv420p[d];[c][d]psnr','-f','null','-'],capture_output=True,text=True).stderr
    ssim=re.search(r'SSIM .*All:([\d.]+)',q); psnr=re.search(r'PSNR .*average:([\d.inf]+)',q)
    R['エンコード'][name]={'時間':sec,'サイズMB':round(os.path.getsize(o)/1e6,2),'SSIM':float(ssim.group(1)) if ssim else None,'PSNR(dB)':psnr.group(1) if psnr else None}

# 4) 本番の出力:並列で描いたコマ → 本番設定+音声
R['本番の出力']={'エンコード+音声(時間)':run(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i',f'{tmp}/par.raw',
    '-i',A+'mix10.wav','-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',
    '-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-shortest','-movflags','+faststart',out]),'ファイル':os.path.relpath(out,os.path.join(HERE,'../..'))}
d=R['描画']; e=R['エンコード']
R['合計(10秒1本・機械の時間)']={
  '今の本番の手順(4並列描画+本番エンコード+音声)':round(R['音声']['ミックス作成(mix10.py)']+d[f'{JOBS}並列']['時間']+R['本番の出力']['エンコード+音声(時間)'],1),
  '確認用(4並列描画+veryfast)':round(R['音声']['ミックス作成(mix10.py)']+d[f'{JOBS}並列']['時間']+e['確認用(x264 veryfast, CRF20)']['時間'],1)}
json.dump(R,open(os.path.join(HERE,f'../audit/処理速度_計測_{mode}{TAG}.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(json.dumps(R,ensure_ascii=False,indent=1))
for f in os.listdir(tmp): os.remove(os.path.join(tmp,f))
os.rmdir(tmp)
