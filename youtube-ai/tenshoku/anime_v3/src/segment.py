# 基準原画からキャラクターを切り抜き、パーツ(体・頭・手)と口・目の差分素材を作る。
# 入力:../../原画/基準原画_バナー_v1.webp と、rig.json の src にある追加原画(どちらも変更しない)
# 出力:../parts/*.png, ../parts/rig_auto.json(基準原画の部品の作り方は前回から変えていない)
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

auto={}; COLORLOG={}
for name,R in RIG['chars'].items():
    if 'src' in R: continue          # 追加原画は下の make_from_rgba で作る
    x0,x1=R['xrange']; img=im[:,x0:x1].copy(); h,w=img.shape[:2]
    sil=silhouette(x0,x1)
    for ex in R.get('exclude',[]):
        sil=cv2.min(sil,255-poly_mask(sil.shape,[[p[0]-x0,p[1]] for p in ex]))
    off=lambda pts:[[p[0]-x0,p[1]] for p in pts]
    head=poly_mask((h,w),off(R['head']))
    hand=np.zeros((h,w),np.uint8)
    if 'hand' in R:
        # 手の形:手のひらの1点から、黒い輪郭線を越えずに広がる範囲(指・前腕)+その輪郭線と白いふち
        hsv_c=cv2.cvtColor(img,cv2.COLOR_BGR2HSV)
        dark=(hsv_c[...,2]<90); white=(hsv_c[...,2]>215)&(hsv_c[...,1]<45)
        n_,lab_=cv2.connectedComponents((~dark).astype(np.uint8),connectivity=4)
        sx_,sy_=R['hand_seed'][0]-x0,R['hand_seed'][1]
        core=(lab_==lab_[sy_,sx_]).astype(np.uint8)
        hp=poly_mask((h,w),off(R['hand']))>0
        ring=(cv2.dilate(core,np.ones((9,9),np.uint8))>0)&(dark|white)&hp
        hm=((core>0)|ring).astype(np.uint8)*255
        hm=cv2.morphologyEx(hm,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
        hm=cv2.GaussianBlur(hm,(0,0),0.6)
        hand=cv2.min(hm,sil)
    covered=(hand>128)          # 手で隠れている(原画に絵がない)部分
    # 首のつなぎ目をぼかした頭マスク
    nk=R['neck_blend']; yy=np.arange(h)[:,None].astype(np.float32); Y=yy[:,:1].repeat(w,1)
    ramp=np.clip((nk[1]-yy)/(nk[1]-nk[0]),0,1)
    def rgba(c,a): return np.dstack([c,np.clip(a,0,255).astype(np.uint8)])
    cv2.imwrite(f'{OUT}/{name}_silhouette.png',sil)
    # 頭:見えている部分は原画のまま。手で隠れている部分だけを補完する(手を動かしたときにだけ見える)
    headImg=img.copy()
    headA=head.astype(np.float32)/255*ramp*sil/255*255
    if 'hand' in R:
        pre2=img.copy(); hairc=np.array([128,128,134],np.uint8)
        skinc=np.median(img[(head>0)&(sil>200)&(Y>330)&(np.arange(w)[None,:]>360)],axis=0).astype(np.uint8)
        outside=(sil<200); pre2[outside&(Y<300)]=hairc; pre2[outside&(Y>=300)]=skinc
        hole=cv2.bitwise_and(cv2.dilate(covered.astype(np.uint8)*255,np.ones((5,5),np.uint8)),head)
        fillH=cv2.inpaint(pre2,hole,15,cv2.INPAINT_NS)
        headImg=np.where(covered[...,None],fillH,img)
        headA=np.where(covered&(head>0),255*ramp,headA)
    # 体:同じく、手で隠れている部分だけ補完
    bodyA=sil.astype(np.float32)*np.where(yy<nk[0],0.0,1.0)
    bodyImg=img
    if 'hand' in R:
        pre=img.copy(); jm=(sil>128)&(hand==0)&(Y>470)&(np.arange(w)[None,:]<300)
        pre[sil<128]=np.median(img[jm],axis=0).astype(np.uint8)
        fillB=cv2.inpaint(pre,cv2.dilate(covered.astype(np.uint8)*255,np.ones((5,5),np.uint8)),5,cv2.INPAINT_TELEA)
        bodyImg=np.where(covered[...,None],fillB,img)
        body_sil=cv2.erode(poly_mask((h,w),off(R['body_under_hand'])),np.ones((3,3),np.uint8))
        bodyA=np.where(covered,np.minimum(bodyA,body_sil),bodyA)
    cv2.imwrite(f'{OUT}/{name}_body.png',rgba(bodyImg,bodyA))
    cv2.imwrite(f'{OUT}/{name}_head.png',rgba(headImg,headA))
    if 'hand' in R:
        cv2.imwrite(f'{OUT}/{name}_hand.png',rgba(img,hand))
        cv2.imwrite(f'{OUT}/{name}_hand_covered.png',covered.astype(np.uint8)*255)
    # 口:閉じた口は、口の範囲の中だけ肌で埋める(外側は原画のまま)
    mroi=[R['mouth_roi'][0]-x0,R['mouth_roi'][1],R['mouth_roi'][2]-x0,R['mouth_roi'][3]]
    mm=nonskin_region(img,mroi,3)
    # 口角の細い線の先も口に含める(口を小さくしたときに線の切れ端が残らないように)
    dk=cv2.cvtColor(img,cv2.COLOR_BGR2HSV)[...,2]<110
    mm=np.where((cv2.dilate(mm,np.ones((9,9),np.uint8))>0)&dk,255,mm).astype(np.uint8)
    mm=cv2.morphologyEx(mm,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    ys,xs=np.where(mm>0)
    L=[int(xs.min()),int(ys[xs==xs.min()].mean())]; Rr=[int(xs.max()),int(ys[xs==xs.max()].mean())]
    cv2.imwrite(f'{OUT}/{name}_mouth.png',rgba(headImg,mm))
    closed=cv2.inpaint(headImg,cv2.dilate(mm,np.ones((5,5),np.uint8)),11,cv2.INPAINT_TELEA)
    closed=np.where((mm>0)[...,None],closed,headImg)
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
        # 閉じた目の下地:周りの肌の色で埋める(まつげや髪の色を引きずらないように)
        ring=(cv2.dilate(em,np.ones((11,11),np.uint8))>0)&(em==0)
        hs2=cv2.cvtColor(closed,cv2.COLOR_BGR2HSV); sk=ring&(hs2[...,2]>150)&(hs2[...,1]>40)&(hs2[...,1]<175)
        skin=np.median(closed[sk],axis=0)
        ce=cv2.inpaint(closed,cv2.dilate(em,np.ones((5,5),np.uint8)),9,cv2.INPAINT_TELEA).astype(np.float32)
        ce=ce*0.35+skin*0.65
        fm=cv2.GaussianBlur((em>0).astype(np.float32),(0,0),1.2)[...,None]
        closed=(closed*(1-fm)+ce*fm).astype(np.uint8)
        eyes.append({'top':[[x,top[x]] for x in sorted(top)],'bot':[[x,bot[x]] for x in sorted(bot)]})
    cv2.imwrite(f'{OUT}/{name}_head_plate.png',rgba(closed,headA))
    auto[name]={'mouthL':L,'mouthR':Rr,'eyes':eyes,'size':[w,h]}
    print(name,'mouth corners',L,Rr,'hand px',int((hand>0).sum()))

def make_from_rgba(name,R):
    """追加原画(背景が透明)から部品を作る。輪郭は原画の透明度をそのまま使う。
    原画の透明度は人物の内側でも 250〜254(少し透ける)、背景にも 1〜5 の薄い値があるので、
    10以下を0、240以上を255 に直線でのばす(縁のなめらかさは残る)。色は変えない。"""
    raw=cv2.imread(os.path.join(HERE,'../../原画/',R['src']),cv2.IMREAD_UNCHANGED)
    img=raw[...,:3].copy(); h,w=img.shape[:2]
    sil=np.clip((raw[...,3].astype(np.float32)-10)/(240-10)*255,0,255).astype(np.uint8)
    deltas=[]
    if 'color_fix' in R:     # カット間の色をそろえる(承認済みの基準原画の色に合わせる。colorfix.py)
        import colorfix; lg=[]
        img=colorfix.apply(img,raw[...,3],R['color_fix'],lg,deltas_out=deltas); COLORLOG[name]=lg
    img[sil==0]=0
    head=poly_mask((h,w),R['head'])
    nk=R['neck_blend']; yy=np.arange(h)[:,None].astype(np.float32)
    ramp=np.clip((nk[1]-yy)/(nk[1]-nk[0]),0,1)
    rgba=lambda c,a: np.dstack([c,np.clip(a,0,255).astype(np.uint8)])
    headA=head.astype(np.float32)/255*ramp*sil
    # 体:頭の形の中で首より上だけを抜く(襟や肩は体に残す)
    cut=np.where(yy<nk[0],head.astype(np.float32)/255,0.0)
    bodyA=sil.astype(np.float32)*(1-cut)
    cv2.imwrite(f'{OUT}/{name}_silhouette.png',sil)
    cv2.imwrite(f'{OUT}/{name}_body.png',rgba(img,bodyA))
    cv2.imwrite(f'{OUT}/{name}_head.png',rgba(img,headA))
    ent={'size':[w,h]}
    if R.get('mouth_mode')=='none':     # 口パクしない絵(若手の口を閉じた困り顔、2人の笑顔)
        mm=np.zeros((h,w),np.uint8); closed=img.copy(); ent['mouthL']=[0,0]; ent['mouthR']=[1,0]
    elif R.get('mouth_mode')=='line':
        x0,y0,x1,y1=R['mouth_roi']
        # 口が閉じた絵:口の線(黒い線)だけを取り出す。開くときはこの線を縦にのばす(歯や舌は描かない)
        v=cv2.cvtColor(img,cv2.COLOR_BGR2HSV)[...,2]; d=np.zeros((h,w),np.uint8)
        d[y0:y1,x0:x1]=(v[y0:y1,x0:x1]<110).astype(np.uint8)
        n,lab,st,_=cv2.connectedComponentsWithStats(d,connectivity=8)
        k=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); core=(lab==k).astype(np.uint8)*255
        mm=cv2.GaussianBlur(cv2.dilate(core,np.ones((3,3),np.uint8)),(0,0),0.7)
        ys,xs=np.where(core>0); top=[[int(x),int(ys[xs==x].min())] for x in range(xs.min(),xs.max()+1) if (xs==x).any()]
        bot=[[int(x),int(ys[xs==x].max())] for x in range(xs.min(),xs.max()+1) if (xs==x).any()]
        ent['line_top']=top; ent['line_bot']=bot
        closed=img.copy()
    else:
        mm=nonskin_region(img,R['mouth_roi'],3)
        mm=cv2.morphologyEx(mm,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
        closed=cv2.inpaint(img,cv2.dilate(mm,np.ones((5,5),np.uint8)),11,cv2.INPAINT_TELEA)
        fm=cv2.GaussianBlur(cv2.dilate((mm>0).astype(np.float32),np.ones((5,5),np.uint8)),(0,0),1.0)[...,None]
        closed=(img*(1-fm)+closed*fm).astype(np.uint8)     # 線の縁(にじみ)まで埋めて、うすい輪郭が残らないように
    if R.get('mouth_mode')!='none':
      ys,xs=np.where(mm>40)
      ent['mouthL']=[int(xs.min()),int(ys[xs==xs.min()].mean())]; ent['mouthR']=[int(xs.max()),int(ys[xs==xs.max()].mean())]
    cv2.imwrite(f'{OUT}/{name}_mouth.png',rgba(img,mm))
    eyes=[]
    for i,e in enumerate(R.get('eye_rois',[])):
        em=nonskin_region(img,e,3)
        ys2,xs2=np.where(em>0); top={};bot={}
        for x in range(xs2.min(),xs2.max()+1):
            c=ys2[xs2==x]
            if len(c): top[x]=int(c.min()); bot[x]=int(c.max())
        cv2.imwrite(f'{OUT}/{name}_eye{i}.png',rgba(img,em))
        ring=(cv2.dilate(em,np.ones((11,11),np.uint8))>0)&(em==0)
        hs2=cv2.cvtColor(closed,cv2.COLOR_BGR2HSV); sk=ring&(hs2[...,2]>150)&(hs2[...,1]>40)&(hs2[...,1]<175)
        skin=np.median(closed[sk],axis=0)
        ce=cv2.inpaint(closed,cv2.dilate(em,np.ones((7,7),np.uint8)),9,cv2.INPAINT_TELEA).astype(np.float32)
        ce=ce*0.35+skin*0.65
        fm=cv2.GaussianBlur(cv2.dilate((em>0).astype(np.float32),np.ones((5,5),np.uint8)),(0,0),1.2)[...,None]
        closed=(closed*(1-fm)+ce*fm).astype(np.uint8)
        eyes.append({'top':[[x,top[x]] for x in sorted(top)],'bot':[[x,bot[x]] for x in sorted(bot)]})
    ent['eyes']=eyes
    # 口の形の差分(追加原画_おっちゃん_口〇):鼻の下〜あごひげの範囲だけを使う。
    # 差分の絵は全体が描き直されていて、線が最大1ピクセルほどずれているので、口のまわりで位置合わせしてから切り抜く。
    # 目・輪郭・服は基本姿勢の絵のまま(口を変えるたびに顔全体がちらつかないように)
    if 'mouth_variants' in R:
        reg=poly_mask((h,w),R['mouth_region']).astype(np.float32)/255
        reg=cv2.GaussianBlur(reg,(0,0),4.0)
        bx0,by0,bx1,by1=330,250,990,640
        ring=(cv2.dilate((reg>0.01).astype(np.uint8),np.ones((61,61),np.uint8))>0)&(reg<0.01)
        def gray(c,a): return (cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype(np.float32)*(a/255)+255*(1-a/255))
        g0=gray(img,raw[...,3].astype(np.float32)); win=ring[by0:by1,bx0:bx1].astype(np.float32)
        ent['mouth_variants']={}
        for v,f in R['mouth_variants'].items():
            va=cv2.imread(os.path.join(HERE,'../../原画/',f),cv2.IMREAD_UNCHANGED)
            g1=gray(va[...,:3],va[...,3].astype(np.float32))
            (dx,dy),_=cv2.phaseCorrelate(g0[by0:by1,bx0:bx1]*win,g1[by0:by1,bx0:bx1]*win)
            M=np.float32([[1,0,-dx],[0,1,-dy]])
            vc=cv2.warpAffine(va,M,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
            if 'color_fix' in R:
                import colorfix; vc[...,:3]=colorfix.apply(vc[...,:3].copy(),vc[...,3],R['color_fix'],fixed=[list(d) for d in deltas])
            va_a=np.clip((vc[...,3].astype(np.float32)-10)/(240-10),0,1)
            cv2.imwrite(f'{OUT}/{name}_mouth_{v}.png',rgba(vc[...,:3],reg*va_a*255))
            ent['mouth_variants'][v]=[round(float(dx),2),round(float(dy),2)]
        print(name,'mouth variants shift',ent['mouth_variants'])
        # 口だけの差分(あごひげ・口ひげは基本姿勢のまま):差分の口(唇・歯・口の中)だけを切り抜き、
        # 下地は基本姿勢の閉じた口の線と下唇の影を肌でうめたもの(oji_b_mouth_clear.png)
        hsv0=cv2.cvtColor(img,cv2.COLOR_BGR2HSV).astype(int)
        lx0,ly0,lx1,ly1=R['mouth_roi']; clr=np.zeros((h,w),np.uint8)
        clr[ly0:ly1,lx0:lx1]=(hsv0[ly0:ly1,lx0:lx1,2]<215)
        sx0,sy0,sx1,sy1=R['lower_lip_shade']; clr[sy0:sy1,sx0:sx1]|=(hsv0[sy0:sy1,sx0:sx1,2]<238)
        clr=cv2.dilate(clr*255,np.ones((7,7),np.uint8))
        skin_fill=cv2.inpaint(img,clr,9,cv2.INPAINT_TELEA)
        fa=cv2.GaussianBlur(cv2.dilate(clr,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),1.5)
        cv2.imwrite(f'{OUT}/{name}_mouth_clear.png',rgba(skin_fill,fa))
        for v,f in R['mouth_variants'].items():
            vp=cv2.imread(f'{OUT}/{name}_mouth_{v}.png',cv2.IMREAD_UNCHANGED)
            hv=cv2.cvtColor(vp[...,:3],cv2.COLOR_BGR2HSV).astype(int)
            x0r,y0r,x1r,y1r=R['mouth_search']; sub=hv[y0r:y1r,x0r:x1r]
            mm=((sub[...,2]<90)|(((sub[...,0]<=8)|(sub[...,0]>=170))&(sub[...,1]>70))|((sub[...,1]<25)&(sub[...,2]>225))).astype(np.uint8)
            mm=cv2.morphologyEx(mm,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
            n,l,st,_=cv2.connectedComponentsWithStats(mm); k=1+np.argmax(st[1:,4]); core=(l==k).astype(np.uint8)
            cs,_=cv2.findContours(core,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); core=np.zeros_like(core); cv2.drawContours(core,cs,-1,1,-1)
            full=np.zeros((h,w),np.uint8); full[y0r:y1r,x0r:x1r]=core
            # 下唇の影まで含める(口の下 26ピクセル)+まわり4ピクセル
            k1=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)); down=np.zeros((53,1),np.uint8); down[26:]=1
            mk=cv2.dilate(cv2.dilate(full,down),k1).astype(np.float32)
            mk=cv2.GaussianBlur(mk,(0,0),1.6)*(vp[...,3].astype(np.float32)/255)
            cv2.imwrite(f'{OUT}/{name}_mouthonly_{v}.png',rgba(vp[...,:3],mk*255))
    cv2.imwrite(f'{OUT}/{name}_head_plate.png',rgba(closed,headA))
    print(name,'mouth corners',ent['mouthL'],ent['mouthR'],'eyes',len(eyes))
    return ent

for name,R in RIG['chars'].items():
    if 'src' in R: auto[name]=make_from_rgba(name,R)
json.dump(auto,open(f'{OUT}/rig_auto.json','w'),ensure_ascii=False)
if COLORLOG:
    json.dump({'説明':'カット間の色合わせ(colorfix.py)。基準原画(承認済み)の色との差 ΔE(CIE76)の、直す前と直した後。原画ファイルは変えていない','結果':COLORLOG},
              open(os.path.join(HERE,'../audit/色合わせ_記録.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
