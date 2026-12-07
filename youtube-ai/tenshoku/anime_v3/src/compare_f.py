# 最終試作の確認用の画像を作る。
#  ../design/改善前後の比較_最終試作_縦/横.png … 口の形版と最終試作の同じ秒のコマ(MP4から)
#  ../design/あごひげの比較_口だけ入れ替え.png  … 口の形版(あごひげも入れ替わる)と最終試作(口だけ)
#  ../design/色合わせの比較.png                  … 原画のまま(左)と色合わせ後(右)
import os, sys, subprocess, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
sys.argv=[sys.argv[0],'--script','script10_f.json']
import render as r
from compare_b_util import label, pad_h, pad_v
D=os.path.join(HERE,'../design/'); V=os.path.join(HERE,'../../試写/'); G=os.path.join(HERE,'../../原画/'); P=os.path.join(HERE,'../parts/')
def frame(mp,t):
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',mp,'-frames:v','1','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR)
times=[(1.5,'1.5秒 相談'),(4.4,'4.4秒 ちょい待ち'),(5.5,'5.5秒 自己紹介'),(7.3,'7.3秒 若手の反応(新)'),(9.0,'9.0秒 2人')]
for mode,sc in [('縦',0.3),('横',0.27)]:
    cols=[]
    for t,cap in times:
        a=frame(V+f'02_原画アニメ_会話テスト10秒_{mode}_口の形版.mp4',t); b=frame(V+f'02_原画アニメ_会話テスト10秒_{mode}_最終試作.mp4',t)
        f=lambda im:cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
        cols.append(label(pad_v([label(f(a),'口の形版',20,36),label(f(b),'最終試作',20,36)],8),cap,22,44))
    out=pad_h(cols,10) if mode=='縦' else pad_v([pad_h(cols[:3],10),pad_h(cols[3:],10)],10)
    cv2.imwrite(D+f'改善前後の比較_最終試作_{mode}.png',out)
# あごひげ
c=r.Char('oji_f'); cb=r.Char('oji_b'); rows=[]
for nm,ch,mk in [('口の形版(鼻の下〜あごひげを入れ替え):あごひげの毛先が形ごとに変わる',cb,lambda v:v),('最終試作(口だけ入れ替え):あごひげ・口ひげは基本姿勢のまま',c,lambda v:('only',v))]:
    ts=[]
    for v,cap in [('_','閉じ'),('a','あ'),('i','い'),('u','う'),('e','え'),('o','お')]:
        st={'t':0,'mouth':(0,1),'blink':0,'brow':0,'worry':0,'head_ang':0,'head_dx':0,'head_dy':0,'hand_ang':0,'hand_sc':1,'vis':mk(v)}
        t=ch.draw(st)[370:600,520:800]; o=(np.clip(t[...,:3]+0.92*(1-t[...,3:4]),0,1)*255+0.5).astype(np.uint8)
        ts.append(label(cv2.resize(o,(252,207),interpolation=cv2.INTER_AREA),cap,22,38))
    rows.append(label(pad_h(ts,6),nm,22,44))
cv2.imwrite(D+'あごひげの比較_口だけ入れ替え.png',pad_v(rows,14))
# 色合わせ
def flat(a): al=a[...,3:]/255; return (a[...,:3]*al+235*(1-al)).astype(np.uint8)
rows=[]
for src,part,cap,sc in [('追加原画_若手_困り顔_v1.webp','waka_f_head.png','若手:困り顔(話す)',0.3),('追加原画_若手_困り顔_口閉じ_v1.webp','waka_q_head.png','若手:口を閉じた困り顔(ネクタイ 赤→青)',0.3),
                        ('追加原画_おっちゃん_基本姿勢_v1.webp','oji_f_head.png','おっちゃん:基本姿勢',0.3),('追加原画_2人_笑顔_v1.webp','two_f_head.png','2人の笑顔(ネクタイ 赤→青)',0.26)]:
    a=flat(cv2.imread(G+src,-1)); b=cv2.imread(P+part,-1)
    if part.startswith(('waka_f','oji_f')):   # 頭と体を重ねて全身にする
        bd=cv2.imread(P+part.replace('_head','_body'),-1).astype(np.float32)/255; hd=b.astype(np.float32)/255
        al=hd[...,3:]+bd[...,3:]*(1-hd[...,3:]); col=(hd[...,:3]*hd[...,3:]+bd[...,:3]*bd[...,3:]*(1-hd[...,3:]))/np.maximum(al,1e-4)
        b=np.dstack([col*255,al*255]).astype(np.uint8)
    b=flat(b); f=lambda im:cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
    rows.append(label(pad_h([label(f(a),'原画のまま',20,34),label(f(b),'色合わせ後(動画で使用)',20,34)],10),cap,22,42))
cv2.imwrite(D+'色合わせの比較.png',pad_v([pad_h(rows[:2],20),pad_h(rows[2:],20)],14))
print('ok')
