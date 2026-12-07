# 基準原画からキャラクターを切り抜き、パーツ(体・頭・手)と口・目の差分素材を作る。
# 入力:../../原画/基準原画_バナー_v1.webp(変更しない) 出力:../parts/*.png, ../parts/rig_auto.json
import cv2, numpy as np, json, os, sys
HERE=os.path.dirname(os.path.abspath(__file__))
SRC=os.path.join(HERE,'../../原画/基準原画_バナー_v1.webp')
OUT=os.path.join(HERE,'../parts'); os.makedirs(OUT,exist_ok=True)
RIG=json.load(open(os.path.join(HERE,'rig.json'),encoding='utf-8'))
im=cv2.imread(SRC,cv2.IMREAD_COLOR); H,W=im.shape[:2]
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV)

def poly_mask(shape,pts,feather=0):
    m=np.zeros(shape,np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],255,cv2.LINE_AA)
    if feather: m=cv2.GaussianBlur(m,(0,0),feather)
    return m

def silhouette(x0,x1):
    """背景(黄色の放射・紅葉)をつながりで判定し、残りをキャラクターとする"""
    white=(hsv[...,2]>215)&(hsv[...,1]<45); dark=hsv[...,2]<70
    barrier=cv2.dilate((white|dark).astype(np.uint8),np.ones((3,3),np.uint8))[:,x0:x1]
    n,lab=cv2.connectedComponents((1-barrier).astype(np.uint8),connectivity=4)
    hs=hsv[:,x0:x1]
    strong=((hs[...,0]>=12)&(hs[...,0]<=38)&(hs[...,1]>185)&(hs[...,2]>190)) | \
           (((hs[...,0]<=8)|(hs[...,0]>=170))&(hs[...,1]>170)&(hs[...,2]>150))
    cnt=np.bincount(lab[strong],minlength=n); tot=np.bincount(lab.ravel(),minlength=n)
    bgids=np.where((cnt>150)&(cnt>0.25*tot))[0]; bgids=bgids[bgids!=0] if 0 in bgids and barrier.ravel()[np.argmax(lab.ravel()==0)] else bgids
    bg=np.isin(lab,bgids)&(barrier==0)
    fg=(~bg).astype(np.uint8)
    n2,l2,st,_=cv2.connectedComponentsWithStats(fg,connectivity=4)
    big=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); fg=(l2==big).astype(np.uint8)
    # 穴埋め
    inv=(1-fg).astype(np.uint8); n3,l3,st3,_=cv2.connectedComponentsWithStats(inv,connectivity=4)
    for i in range(1,n3):
        x,y,w,h,a=st3[i]
        if a<400 and x>0 and y>0 and x+w<fg.shape[1] and y+h<fg.shape[0]:
            hh=hs[l3==i]
            yellow=((hh[:,0]>=12)&(hh[:,0]<=38)&(hh[:,1]>150)).mean()>0.4   # 指や首のすき間の背景は穴のまま
            if not yellow: fg[l3==i]=1
    a=cv2.GaussianBlur(fg.astype(np.float32)*255,(0,0),0.7)
    return a.astype(np.uint8)

def dark_region(img,roi,vmax=95):
    x0,y0,x1,y1=roi; v=cv2.cvtColor(img[y0:y1,x0:x1],cv2.COLOR_BGR2HSV)[...,2]
    d=(v<vmax).astype(np.uint8)*255
    d=cv2.morphologyEx(d,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    cs,_=cv2.findContours(d,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    c=max(cs,key=cv2.contourArea); m=np.zeros_like(d); cv2.drawContours(m,[c],-1,255,-1)
    full=np.zeros(img.shape[:2],np.uint8); full[y0:y1,x0:x1]=m; return full

def nonskin_region(img,roi,grow=3):
    x0,y0,x1,y1=roi; hs=cv2.cvtColor(img[y0:y1,x0:x1],cv2.COLOR_BGR2HSV)
    skin=(hs[...,0]>=8)&(hs[...,0]<=25)&(hs[...,1]>=40)&(hs[...,1]<=175)&(hs[...,2]>150)
    d=(~skin).astype(np.uint8)*255
    d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    d=cv2.morphologyEx(d,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
    cs,_=cv2.findContours(d,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    c=max(cs,key=cv2.contourArea); m=np.zeros_like(d); cv2.drawContours(m,[c],-1,255,-1)
    m=cv2.dilate(m,np.ones((grow,grow),np.uint8))
    full=np.zeros(img.shape[:2],np.uint8); full[y0:y1,x0:x1]=m; return full

auto={}
for name,R in RIG['chars'].items():
    x0,x1=R['xrange']; img=im[:,x0:x1].copy(); h,w=img.shape[:2]
    sil=silhouette(x0,x1)
    for ex in R.get('exclude',[]):
        sil=cv2.min(sil,255-poly_mask(sil.shape,[[p[0]-x0,p[1]] for p in ex]))
    off=lambda pts:[[p[0]-x0,p[1]] for p in pts]
    head=poly_mask((h,w),off(R['head']))
    hand=np.zeros((h,w),np.uint8)
    if 'hand' in R:
        hp=poly_mask((h,w),off(R['hand']))
        # 指のすき間の髪も手と一緒に動かす(小さい角度なら目立たない。下の補完が見えにくくなる)
        hm=hp
        hand=cv2.min(hm,sil)
    # 首のつなぎ目をぼかした頭マスク
    nk=R['neck_blend']; yy=np.arange(h)[:,None].astype(np.float32)
    ramp=np.clip((nk[1]-yy)/(nk[1]-nk[0]),0,1)
    headA=(head.astype(np.float32)/255*ramp*sil/255)
    headA=np.where(hand>0,0,headA)*(1-hand/255.0)
    # 隠れていた部分の補完(手の下・頭の下)
    def fill(base_img,hole):
        return cv2.inpaint(base_img,hole,5,cv2.INPAINT_TELEA)
    handHole=cv2.dilate((hand>0).astype(np.uint8)*255,np.ones((13,13),np.uint8))
    headImg=img.copy()
    if 'hand' in R:
        hu=cv2.bitwise_or(cv2.bitwise_and(handHole,head),poly_mask((h,w),off(R['head_under_hand'])))
        # 背景の黄色を拾わないよう、輪郭の外を髪(上)・肌(下)の色にしてから補完する
        pre2=img.copy(); hairc=np.array([128,128,134],np.uint8); skinc=np.median(img[(head>0)&(sil>200)&(yy[:,:1].repeat(w,1)>330)&(np.arange(w)[None,:]>360)],axis=0).astype(np.uint8)
        outside=(sil<200)
        pre2[outside&(yy[:,:1].repeat(w,1)<300)]=hairc; pre2[outside&(yy[:,:1].repeat(w,1)>=300)]=skinc
        headImg=cv2.inpaint(pre2,hu,15,cv2.INPAINT_NS)
    pre=img.copy()
    if 'hand' in R:
        jm=(sil>128)&(hand==0)&(yy[:,:1].repeat(w,1)>470)&(np.arange(w)[None,:]<300)
        pre[sil<128]=np.median(img[jm],axis=0).astype(np.uint8)
    bodyImg=fill(pre,handHole) if 'hand' in R else img
    cv2.imwrite(f'{OUT}/{name}_silhouette.png',sil)
    def rgba(c,a): return np.dstack([c,np.clip(a,0,255).astype(np.uint8)])
    # 体:頭の下は輪郭外を透明に(頭が動いても二重にならないよう、首より上は消す)
    bodyA=sil.astype(np.float32)*np.where(yy<nk[0],0.0,1.0)
    bodyHoleA=np.maximum(bodyA,0)
    if 'hand' in R:
        # 手の下に隠れていた体:シルエット内だけ残す。手の外側(背景)は透明
        under=cv2.dilate(hand,np.ones((7,7),np.uint8))
        body_sil=cv2.erode(poly_mask((h,w),off(R['body_under_hand'])),np.ones((3,3),np.uint8))
        bodyHoleA=np.where(under>0,np.minimum(bodyA,body_sil),bodyA)
    cv2.imwrite(f'{OUT}/{name}_body.png',rgba(bodyImg,bodyHoleA))
    # 頭:手で隠れていた髪・顔も補完した上で、頭の形+手の下の部分を不透明に
    headFull=np.maximum(headA*255,cv2.min(cv2.bitwise_and(handHole,head),poly_mask((h,w),off(R.get('head_under_hand',R['head'])))).astype(np.float32)*ramp)
    cv2.imwrite(f'{OUT}/{name}_head.png',rgba(headImg,headFull))
    if 'hand' in R: cv2.imwrite(f'{OUT}/{name}_hand.png',rgba(img,hand))
    # 口
    mroi=[R['mouth_roi'][0]-x0,R['mouth_roi'][1],R['mouth_roi'][2]-x0,R['mouth_roi'][3]]
    mm=nonskin_region(img,mroi,3)
    ys,xs=np.where(mm>0)
    L=[int(xs.min()),int(ys[xs==xs.min()].mean())]; Rr=[int(xs.max()),int(ys[xs==xs.max()].mean())]
    cv2.imwrite(f'{OUT}/{name}_mouth.png',rgba(headImg,mm))
    hole=cv2.dilate(mm,np.ones((5,5),np.uint8))
    closed=cv2.inpaint(headImg,hole,11,cv2.INPAINT_TELEA)
    eyes=[]
    for i,er in enumerate(R.get('eye_rois',[])):
        e=[er[0]-x0,er[1],er[2]-x0,er[3]]
        em=nonskin_region(img,e,3)
        ys2,xs2=np.where(em>0)
        top={};bot={}
        for x in range(xs2.min(),xs2.max()+1):
            c=ys2[xs2==x]
            if len(c): top[x]=int(c.min()); bot[x]=int(c.max())
        cv2.imwrite(f'{OUT}/{name}_eye{i}.png',rgba(headImg,em))
        closed=cv2.inpaint(closed,cv2.dilate(em,np.ones((5,5),np.uint8)),9,cv2.INPAINT_TELEA)
        eyes.append({'top':[[x,top[x]] for x in sorted(top)],'bot':[[x,bot[x]] for x in sorted(bot)]})
    cv2.imwrite(f'{OUT}/{name}_head_plate.png',rgba(closed,headFull))
    auto[name]={'mouthL':L,'mouthR':Rr,'eyes':eyes,'size':[w,h]}
    print(name,'mouth corners',L,Rr,'hand px',int((hand>0).sum()))
json.dump(auto,open(f'{OUT}/rig_auto.json','w'),ensure_ascii=False)
