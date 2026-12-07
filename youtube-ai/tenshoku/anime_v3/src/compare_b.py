# 追加原画版の確認用の画像を作る。
#  1) ../design/パーツ分割図_追加原画.png      … 頭・体・口・目の分け方
#  2) ../design/口パクとまばたき_追加原画.png   … 口の開き(0〜1)とまばたきの差分
#  3) ../design/改善前後の比較_追加原画_縦/横.png … 改善版と追加原画版の同じ時刻のコマ(MP4から取り出す)
import sys, os, subprocess, numpy as np, cv2
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
sys.argv=[sys.argv[0],'--script','script10_b.json']
import render as r
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
D=os.path.join(HERE,'../design/'); P=os.path.join(HERE,'../parts/'); V=os.path.join(HERE,'../../試写/')
def font(n): return ImageFont.truetype(F,n,index=0)
def label(img,txt,fs=30,h=56):
    im=Image.new('RGB',(img.shape[1],img.shape[0]+h),(255,255,255)); im.paste(Image.fromarray(cv2.cvtColor(img,cv2.COLOR_BGR2RGB)),(0,h))
    ImageDraw.Draw(im).text((10,10),txt,font=font(fs),fill=(30,30,30)); return cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR)
def on_bg(t,bg=(0.92,0.92,0.92)):
    return (np.clip(t[...,:3]+np.array(bg)*(1-t[...,3:4]),0,1)*255+0.5).astype(np.uint8)
def pad_h(ims,gap=16):
    H=max(i.shape[0] for i in ims); out=[]
    for i in ims: out+= [np.vstack([i,np.full((H-i.shape[0],i.shape[1],3),255,np.uint8)]),np.full((H,gap,3),255,np.uint8)]
    return np.hstack(out[:-1])
def pad_v(ims,gap=16):
    W=max(i.shape[1] for i in ims); out=[]
    for i in ims: out+= [np.hstack([i,np.full((i.shape[0],W-i.shape[1],3),255,np.uint8)]),np.full((gap,W,3),255,np.uint8)]
    return np.vstack(out[:-1])

# 1) パーツ分割図
tiles=[]
for n,title in [('oji_b','おっちゃん:基本姿勢'),('waka_w','若手:困り顔')]:
    head=r.load(f'{n}_head.png'); body=r.load(f'{n}_body.png')
    sep=np.zeros_like(body); r.over(sep,body); hd=head.copy()
    M=np.float32([[1,0,0],[0,1,-60]]); hd=cv2.warpAffine(hd,M,(hd.shape[1],hd.shape[0]))
    canvas=np.zeros_like(body); r.over(canvas,body); r.over(canvas,hd)
    a=on_bg(canvas)
    ov=on_bg(r.load(f'{n}_head_plate.png'))
    for f,c in [('mouth',(0,0,255)),('eye0',(255,0,0)),('eye1',(0,170,0))]:
        m=cv2.imread(P+f'{n}_{f}.png',-1)[...,3]>40; ov[m]=(ov[m]*0.35+np.array(c)*0.65).astype(np.uint8)
    cs,_=cv2.findContours((cv2.imread(P+f'{n}_head.png',-1)[...,3]>128).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(ov,cs,-1,(0,140,255),3)
    sc=0.42
    tiles.append(label(cv2.resize(a,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA),f'{title}:頭(上にずらして表示)と体',24))
    tiles.append(label(cv2.resize(ov,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA),'下地(目を閉じた面)+口(赤)・目(青緑)、橙=頭の範囲',24))
cv2.imwrite(D+'パーツ分割図_追加原画.png',pad_v([pad_h(tiles[:2]),pad_h(tiles[2:])]))

# 2) 口パクとまばたき
rows=[]
for n,box,title in [('oji_b',(530,230,790,490),'おっちゃん(口を閉じた原画:口の線の色で下に広げる)'),('waka_w',(420,420,740,740),'若手(口を開けた原画:口を縦に縮める。閉じきらない)')]:
    c=r.Char(n); ts=[]
    for mo,bl,cap in [((0,1),0,'口 0'),((0.35,1),0,'口 0.35'),((0.7,0.9),0,'口 0.7'),((1.0,1),0,'口 1.0'),((0,1),0.6,'まばたき途中'),((0,1),1.0,'目を閉じる')]:
        st={'t':0,'mouth':mo,'blink':bl,'brow':0,'worry':0,'head_ang':0,'head_dx':0,'head_dy':0,'hand_ang':0,'hand_sc':1}
        x0,y0,x1,y1=box; t=c.draw(st)[y0:y1,x0:x1]
        ts.append(label(cv2.resize(on_bg(t),(280,280),interpolation=cv2.INTER_AREA),cap,22,40))
    rows.append(label(pad_h(ts,8),title,24,48))
cv2.imwrite(D+'口パクとまばたき_追加原画.png',pad_v(rows))

# 3) 改善前後(同じ時刻)
def frame(mp,t):
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(t),'-i',mp,'-frames:v','1','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(raw,np.uint8),cv2.IMREAD_COLOR)
for mode,tag,sc in [('縦','9x16',0.4),('横','16x9',0.36)]:
    old=V+f'02_原画アニメ_会話テスト10秒_{mode}_改善版.mp4'; new=V+f'02_原画アニメ_会話テスト10秒_{mode}_追加原画版.mp4'
    cols=[]
    for t,cap in [(1.5,'1.5秒 相談'),(4.5,'4.5秒 ちょい待ち'),(6.0,'6.0秒 自己紹介'),(8.6,'8.6秒 2人')]:
        a=cv2.resize(frame(old,t),None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA); b=cv2.resize(frame(new,t),None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA)
        cols.append(label(pad_v([label(a,'改善版',22,40),label(b,'追加原画版',22,40)],8),cap,26,48))
    cv2.imwrite(D+f'改善前後の比較_追加原画_{mode}.png',pad_h(cols) if mode=='縦' else pad_v([pad_h(cols[:2]),pad_h(cols[2:])]))
    # 手と顔の境界(おっちゃんの寄り):改善版は手が顔に重なる原画、追加原画版は手の無い原画
    if mode=='縦':
        a=frame(old,4.5)[250:1250,100:1000]; b=frame(new,4.5)[250:1250,100:1000]
        cv2.imwrite(D+'改善前後の比較_手と顔_追加原画.png',pad_h([label(cv2.resize(a,None,fx=0.6,fy=0.6),'改善版 4.5秒(手と顔の境界がある)',24,48),
                                                        label(cv2.resize(b,None,fx=0.6,fy=0.6),'追加原画版 4.5秒(顔に手が重ならない)',24,48)]))
print('ok')
