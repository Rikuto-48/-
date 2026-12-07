# 口の形版の確認用の画像を作る。
#  ../design/口の形_追加原画.png              … 基本姿勢に「あいうえお」の口を入れたところ(口のまわりの拡大)
#  ../design/改善前後の比較_口の形_縦/横.png   … 追加原画版と口の形版の、同じ秒のおっちゃんの顔(MP4から取り出す)
import os, sys, subprocess, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
sys.argv=[sys.argv[0],'--script','script10_c.json']
import render as r
from compare_b_util import label, pad_h, pad_v
D=os.path.join(HERE,'../design/'); V=os.path.join(HERE,'../../試写/')
c=r.Char('oji_b'); ts=[]
for v,cap in [('_','閉じ(基本姿勢)'),('a','あ'),('i','い'),('u','う'),('e','え'),('o','お')]:
    st={'t':0,'mouth':(0,1),'blink':0,'brow':0,'worry':0,'head_ang':0,'head_dx':0,'head_dy':0,'hand_ang':0,'hand_sc':1,'vis':v}
    t=c.draw(st)[230:600,500:820]; o=(np.clip(t[...,:3]+0.92*(1-t[...,3:4]),0,1)*255+0.5).astype(np.uint8)
    ts.append(label(cv2.resize(o,(256,296),interpolation=cv2.INTER_AREA),cap,24,44))
cv2.imwrite(D+'口の形_追加原画.png',label(pad_h(ts,8),'おっちゃん:基本姿勢+口の形の追加原画(鼻の下〜あごひげだけを入れ替え)',24,48))
def frame(mp,t):
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',mp,'-frames:v','1','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR)
times=[(4.3,'4.3秒「ちょい」'),(5.0,'5.0秒「わし」'),(5.9,'5.9秒「カープ」'),(6.6,'6.6秒「広島」'),(7.3,'7.3秒「おっちゃん」')]
for mode,box in [('縦',(330,1110,140,940)),('横',(120,1000,330,1190))]:
    y0,y1,x0,x1=box; cols=[]
    for t,cap in times:
        a=frame(V+f'02_原画アニメ_会話テスト10秒_{mode}_追加原画版.mp4',t)[y0:y1,x0:x1]
        b=frame(V+f'02_原画アニメ_会話テスト10秒_{mode}_口の形版.mp4',t)[y0:y1,x0:x1]
        sc=300/a.shape[1]; f=lambda im:cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
        cols.append(label(pad_v([label(f(a),'追加原画版',20,36),label(f(b),'口の形版',20,36)],8),cap,22,44))
    cv2.imwrite(D+f'改善前後の比較_口の形_{mode}.png',pad_h(cols,10))
print('ok')
