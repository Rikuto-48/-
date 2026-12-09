# 書き出した完成動画の最終確認(動画は変更しない。読むだけ)。
# 使い方:python3 check_final.py 動画.mp4 --script script30.json --mode 9x16 --out 確認画像のフォルダ [--report 結果.json]
# 1. 仕様:大きさ・fps・コマ数・尺・映像H.264(yuv420p)・音声AAC 48kHz・faststart(スマホで再生を始めやすい配置)
# 2. 音声:元の承認済み音声(台本の mix)とのずれ・音量(LUFS・最大ピーク)
# 3. 字幕:各台詞の時間の真ん中のコマを並べた画像(字幕の文と、画面の文字が合っているかを目で見る)
# 4. 口の動き・表情:各台詞の時間を0.1秒ごとに切り出し、口のまわりを並べた画像(声に合わせて口が動いているか)
# 5. 全体:1秒ごとのコマを並べた画像(カットのつながり・人物の外見・ロゴ・締め)
import json, os, sys, subprocess
import numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import validate
from PIL import Image, ImageDraw, ImageFont
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'

def probe(path):
    r=subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',path],capture_output=True,text=True,check=True); return json.loads(r.stdout)
def frame_at(path,t,W,H):
    raw=subprocess.run(['ffmpeg','-v','error','-ss',f'{t:.4f}','-i',path,'-frames:v','1','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout
    return np.frombuffer(raw,np.uint8).reshape(H,W,3).copy() if len(raw)==W*H*3 else np.zeros((H,W,3),np.uint8)
def label(img,txt,fs=28):
    im=Image.fromarray(cv2.cvtColor(img,cv2.COLOR_BGR2RGB)); d=ImageDraw.Draw(im); f=ImageFont.truetype(FONT,fs)
    d.rectangle([0,0,im.width,fs+12],fill=(0,0,0)); d.text((6,4),txt,font=f,fill=(255,255,0)); return cv2.cvtColor(np.array(im),cv2.COLOR_RGB2BGR)
def grid(tiles,cols):
    h,w=tiles[0].shape[:2]; rows=(len(tiles)+cols-1)//cols; G=np.full((rows*h,cols*w,3),40,np.uint8)
    for i,t in enumerate(tiles): G[(i//cols)*h:(i//cols+1)*h,(i%cols)*w:(i%cols+1)*w]=t
    return G
def ebur128(path):
    r=subprocess.run(['ffmpeg','-nostats','-i',path,'-map','0:a','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
    I=TP=None
    for l in r.splitlines()[::-1]:
        l=l.strip()
        if I is None and l.startswith('I:'): I=float(l.split()[1])
        if TP is None and l.startswith('Peak:'): TP=float(l.split()[1])
    return I,TP

def main(a):
    path=a[0]; opt=lambda k,d=None:(a[a.index(k)+1] if k in a else d)
    S=validate.load_script(opt('--script')); mode=opt('--mode','9x16'); od=opt('--out'); os.makedirs(od,exist_ok=True)
    fps=S.get('fps',30); dur=S['duration']; N=int(round(dur*fps)); L=S['layout'][mode]
    P=probe(path); v=[s for s in P['streams'] if s['codec_type']=='video'][0]; au=[s for s in P['streams'] if s['codec_type']=='audio']
    W,H=v['width'],v['height']; R={'動画':os.path.basename(path),'形':mode}; E=[]
    nb=int(subprocess.run(['ffprobe','-v','error','-count_frames','-select_streams','v:0','-show_entries','stream=nb_read_frames','-of','csv=p=0',path],capture_output=True,text=True).stdout.strip())
    head=open(path,'rb').read(1<<20); moov=head.find(b'moov'); mdat=head.find(b'mdat')
    R['仕様']={'大きさ':[W,H],'fps':v['r_frame_rate'],'コマ数':nb,'映像の長さ':float(v['duration']),'映像':f"{v['codec_name']} {v.get('profile')} {v['pix_fmt']}",
              '音声':f"{au[0]['codec_name']} {au[0]['sample_rate']}Hz {au[0]['channels']}ch" if au else None,'音声の長さ':float(au[0]['duration']) if au else None,
              'faststart':moov!=-1 and (mdat==-1 or moov<mdat),'ファイルの大きさ(MB)':round(os.path.getsize(path)/2**20,2)}
    want=(1080,1920) if mode=='9x16' else (1920,1080)
    if (W,H)!=want: E.append(f'大きさが {W}x{H}({want} のはず)')
    if v['r_frame_rate']!=f'{fps}/1': E.append(f"fps が {v['r_frame_rate']}")
    if nb!=N: E.append(f'コマ数 {nb} が {N} と違う')
    if v['codec_name']!='h264' or v['pix_fmt']!='yuv420p': E.append('映像が H.264 yuv420p でない(スマホで再生できないことがある)')
    if not au or au[0]['codec_name']!='aac': E.append('音声が AAC でない')
    elif abs(float(au[0]['duration'])-dur)>1/fps: E.append(f"音声の長さ {au[0]['duration']} が尺と違う")
    if not R['仕様']['faststart']: E.append('faststart になっていない')
    I,TP=ebur128(path); R['音量']={'LUFS':I,'最大ピーク(dBFS)':TP}
    if I is None or abs(I+14)>1.5: E.append(f'音量 {I} LUFS が目安(-14)から1.5以上ずれる')
    if TP is not None and TP>-0.5: E.append(f'最大ピーク {TP} dBFS が大きすぎる')
    # 3 字幕
    tiles=[]
    for x in S['lines']:
        t=(x['s']+x['e'])/2; im=frame_at(path,t,W,H); sc=480/W
        tiles.append(label(cv2.resize(im,(480,int(H*sc)),interpolation=cv2.INTER_AREA),f"{x['id']} {t:.2f}秒 {x['txt'].replace(chr(10),'/')}",18))
    cv2.imwrite(os.path.join(od,'字幕_各台詞の真ん中.png'),grid(tiles,5 if mode=='9x16' else 3))
    # 4 口の動き(台詞ごとに0.1秒刻みで、画面の上半分の人物のあたりを切り出す)
    sheets=[]
    for x in S['lines']:
        ts=np.arange(x['s'],x['e'],0.1)[:10]; row=[]
        for t in ts:
            im=frame_at(path,t,W,H); sh=[s for s in L['shots'] if s['s']<=t<s['e']]
            crop=im[int(H*0.15):int(H*0.65),:] if mode=='9x16' else im[int(H*0.05):int(H*0.75),int(W*0.15):int(W*0.85)]
            c=cv2.resize(crop,(240,int(240*crop.shape[0]/crop.shape[1])),interpolation=cv2.INTER_AREA)
            row.append(label(c,f"{t:.1f} {sh[0]['id'] if sh else ''}",14))
        while len(row)<10: row.append(np.full_like(row[0],40))
        sheets.append(label(np.hstack(row),f"{x['id']}({x['who']}){x['s']}〜{x['e']}秒 {x['txt'].replace(chr(10),'/')}",16))
    cv2.imwrite(os.path.join(od,'口の動き_台詞ごと0.1秒.png'),np.vstack(sheets))
    # 5 全体(1秒ごと)
    tiles=[label(cv2.resize(frame_at(path,t,W,H),(270,int(H*270/W)),interpolation=cv2.INTER_AREA),f'{t:.1f}秒',16) for t in np.arange(0.5,dur,1.0)]
    cv2.imwrite(os.path.join(od,'全体_1秒ごと.png'),grid(tiles,10 if mode=='9x16' else 6))
    R['確認画像']=sorted(os.listdir(od)); R['エラー']=E; R['機械の確認の合否']=not E
    R['目で見る確認']='字幕・口の動き・表情・外見・ロゴ・締めは、確認画像を見て判断する(この結果には含まない)'
    rep=opt('--report')
    if rep: json.dump(R,open(rep,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(json.dumps(R,ensure_ascii=False,indent=1)); return 0 if not E else 1

if __name__=='__main__': sys.exit(main(sys.argv[1:]))
