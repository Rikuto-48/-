# 基準原画(ラスター)を部品に分けて動かす描画プログラム。
# 使い方:python3 render.py 9x16 out.mp4   /   python3 render.py 16x9 out.mp4
#        python3 render.py 9x16 still.png 4.3   (その秒のコマを1枚だけ書き出す)
#        --script 台本.json で台本を変えられる(省略時は script10.json = 改善版と同じ)
import cv2, numpy as np, json, os, sys, subprocess, wave
from PIL import Image, ImageDraw, ImageFont
import overlays
HERE=os.path.dirname(os.path.abspath(__file__)); P=os.path.join(HERE,'../parts/')
RIG=json.load(open(os.path.join(HERE,'rig.json'),encoding='utf-8'))['chars']
AUTO=json.load(open(P+'rig_auto.json'))
_SC='script10.json'
if '--script' in sys.argv: _i=sys.argv.index('--script'); _SC=sys.argv[_i+1]; del sys.argv[_i:_i+2]
# 描画を始める前に台本を点検する(validate.py)。誤りがあれば、どこが違うかを表示して終了コード2で止める。
# prender.py から呼ぶときは prender.py が先に点検済みなので、環境変数 PRENDER_VALIDATED=1 で省く(各区間で同じ点検を繰り返さない)
if __name__=='__main__' and os.environ.get('PRENDER_VALIDATED')!='1':
    import validate as _V
    _R=_V.check(_SC)
    if not _R['合格']:
        sys.stderr.write('台本の点検でエラー(描画を始めていない):\n'+'\n'.join('  - '+x for x in _R['エラー'])+'\n'); sys.exit(2)
SCRIPT=json.load(open(_SC if os.path.isabs(_SC) else os.path.join(HERE,_SC),encoding='utf-8'))
# 30秒対応:縦・横のレイアウトを別のファイルに分けた台本(layout_files)。10秒版の台本は今までどおり台本の中の layout を使う
for _m,_f in SCRIPT.get('layout_files',{}).items():
    SCRIPT.setdefault('layout',{})[_m]=json.load(open(os.path.join(HERE,_f),encoding='utf-8'))
ROLE=lambda n: RIG[n].get('role',n)      # 追加原画のキャラクターは、台詞・音声の上では元の役(oji / waka)
# 口の形データ(音素の時間)。台本に "visemes" があればそのファイル(src からの相対パス)、無ければ v1 と同じ(10秒版・30秒紹介は今までどおり)
VIS=json.load(open(os.path.join(HERE,SCRIPT.get('visemes','../../anime/src/visemes.json'))))
FPS=SCRIPT.get('fps',30); DUR=SCRIPT['duration']; NF=int(round(DUR*FPS)); FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'

def load(n):
    im=cv2.imread(P+n,cv2.IMREAD_UNCHANGED).astype(np.float32)/255
    im[...,:3]*=im[...,3:4]; return im          # 乗算済みアルファ
def over(dst,src):
    a=src[...,3:4]; dst[...,:3]=src[...,:3]+dst[...,:3]*(1-a)
    if dst.shape[2]==4: dst[...,3:4]=a+dst[...,3:4]*(1-a)
    return dst
def ease(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def env(t,a,b,fi=0.1,fo=0.15): return float(ease((t-a)/fi)*ease((b-t)/fo))

# ---------- 口・目・眉 ----------
VMAP={'a':(1.0,1.0),'i':(0.38,1.0),'u':(0.42,0.74),'e':(0.62,0.95),'o':(0.78,0.8),'c':(0.3,0.9),'m':(0.0,0.95),'_':(0.0,1.0)}
def viseme_at(who,t):
    for L in SCRIPT['lines']:
        if L['who']!=who or not(L['s']-0.05<=t<=L['e']+0.08): continue
        for s,e,v in VIS[L['id']]:
            if s<=t<e: return (VMAP[v][0],VMAP[v][1]*L.get('mouth_sx',1.0)),L.get('mouth_gain',1.0)
        return VMAP['_'],1.0
    return None,1.0
def mouth_state(who,t,idle):
    acc=np.zeros(2); n=0
    for dt in (-0.033,-0.016,0,0.016,0.033):     # 前後をならして自然な口の動きに
        v,g=viseme_at(who,t+dt)
        acc+= (v[0]*g,v[1]) if v else (idle,1.0); n+=1
    return acc/n

def local_warp(img,pts):
    """pts:[(cx,cy,dx,dy,sx,sy)] ガウスの重みで部分を少し動かす(眉・あご)"""
    if not pts: return img
    x0=int(max(0,min(p[0]-3*p[4] for p in pts))); x1=int(min(img.shape[1],max(p[0]+3*p[4] for p in pts)))
    y0=int(max(0,min(p[1]-3*p[5]-abs(p[3]) for p in pts))); y1=int(min(img.shape[0],max(p[1]+3*p[5]+abs(p[3]) for p in pts)))
    X,Y=np.meshgrid(np.arange(x0,x1,dtype=np.float32),np.arange(y0,y1,dtype=np.float32))
    mx=X.copy(); my=Y.copy()
    for cx,cy,dx,dy,sx,sy in pts:
        g=np.exp(-((X-cx)**2/(2*sx*sx)+(Y-cy)**2/(2*sy*sy)))
        mx-=dx*g; my-=dy*g
    img=img.copy(); img[y0:y1,x0:x1]=cv2.remap(img,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    return img

def sweat(img,x,y,r,op):
    """アニメの汗(頭の横に付く演出。顔の絵は変えない)"""
    ss=4; H,W=img.shape[:2]; x0,y0=int(x-r*2),int(y-r*3); x1,y1=int(x+r*2),int(y+r*2)
    lay=np.zeros(((y1-y0)*ss,(x1-x0)*ss,4),np.float32)
    cx,cy=(x-x0)*ss,(y-y0)*ss; R=r*ss
    pts=np.array([[cx,cy-R*2.6]]+[[cx+R*np.sin(a),cy+R*np.cos(a)] for a in np.linspace(-np.pi*0.62,np.pi*0.62,40)][::-1],np.int32)
    pts=np.vstack([pts[:1],pts[1:]])
    cv2.fillPoly(lay,[pts],(0.2,0.16,0.12,1.0),cv2.LINE_AA)
    inner=((pts-[cx,cy])*0.78+[cx,cy+R*0.08]).astype(np.int32); cv2.fillPoly(lay,[inner],(1.0,0.86,0.6,1.0),cv2.LINE_AA)
    cv2.ellipse(lay,(int(cx-R*0.3),int(cy-R*0.1)),(int(R*0.18),int(R*0.35)),20,0,360,(1,1,1,1),-1,cv2.LINE_AA)
    lay=cv2.resize(lay,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA); lay[...,:3]*=lay[...,3:4]; lay*=op
    sub=img[y0:y1,x0:x1]; over(sub,lay); return img

class LazyParts(dict):
    """口の形の部品を、初めて使うときに読み込む(使わない部品でメモリを使わないため。読み込む中身は前と同じ)"""
    def __init__(s,names): super().__init__(); s.names={k:v for k,v in names}
    def __contains__(s,k): return k in s.names
    def __getitem__(s,k):
        if not dict.__contains__(s,k): dict.__setitem__(s,k,load(s.names[k]))
        return dict.__getitem__(s,k)
class Char:
    def __init__(s,name):
        s.n=name; s.R=RIG[name]; s.A=AUTO[name]; s.x0=s.R['xrange'][0] if 'xrange' in s.R else 0
        s.role=ROLE(name); s.px=s.R.get('px',1.0)
        s.body=load(f'{name}_body.png'); s.head=load(f'{name}_head.png'); s.plate=load(f'{name}_head_plate.png')
        s.mouth=load(f'{name}_mouth.png'); s.hand=load(f'{name}_hand.png') if 'hand' in s.R else None
        s.eyes=[load(f'{name}_eye{i}.png') for i in range(len(s.A['eyes']))]
        s.mv=LazyParts([(v,f'{name}_mouth_{v}.png') for v in s.A.get('mouth_variants',{})])   # 口の形の差分(あいうえお)。使うときに読む
        s.mv2=LazyParts([(v,f'{name}_mouthonly_{v}.png') for v in s.A.get('mouth_variants',{}) if os.path.exists(P+f'{name}_mouthonly_{v}.png')])
        s.mclear=load(f'{name}_mouth_clear.png') if os.path.exists(P+f'{name}_mouth_clear.png') else None
        s.h,s.w=s.body.shape[:2]
        L=np.array(s.A['mouthL'],np.float32); R=np.array(s.A['mouthR'],np.float32)
        s.L=L; s.R2=R; d=R-L; s.c=np.linalg.norm(d)/2; s.u=d/np.linalg.norm(d); s.nv=np.array([-s.u[1],s.u[0]])
        if s.nv[1]<0: s.nv=-s.nv
        loc=lambda p:(p[0]-s.x0,p[1])
        s.brows=[loc(b) for b in s.R['brows']]; s.jaw=s.R['jaw']; s.jc=loc(s.jaw['center'])
        s.hp=loc(s.R['head_pivot']); s.handp=loc(s.R['hand_pivot']) if 'hand_pivot' in s.R else None
        if s.R.get('mouth_mode')=='line':
            # 口が閉じた原画:口の線の上端(列ごと)。開くときはここを支点に線を下へのばす
            tp=np.array(s.A['line_top'],np.float32); bt=np.array(s.A['line_bot'],np.float32)
            s.lx0=int(tp[0,0]); s.lx1=int(tp[-1,0]); s.ltop=tp[:,1]; s.lthick=float(np.median(bt[:,1]-tp[:,1]+1))
            mm=s.mouth; core=mm[...,3]>0.9; s.lcol=np.median(mm[...,:3][core]/mm[...,3:4][core],axis=0).astype(np.float32)   # 口の線の色
    def face(s,mo,blink,brow,worry,vis=None):
        t,sx=float(np.clip(mo[0],0,1)),float(mo[1])
        img=s.plate.copy()
        if s.R.get('mouth_mode')=='none':   # 口パクしない絵(口を閉じた困り顔・2人の笑顔):まばたきと眉だけ
            s.blink_eyes(img,blink,0.0); bs=s.R.get('brow_sigma',[28,14])
            return local_warp(img,[(bx,by,0,-brow*s.px,bs[0],bs[1]) for bx,by in s.brows])
        if vis is not None:   # 口の形の差分を入れ替える(代表の追加原画。原画の口をそのまま使い、変形しない)
            if isinstance(vis,tuple):   # ('only',形):口だけを入れ替える(あごひげ・口ひげは基本姿勢のまま)
                if vis[1] in s.mv2: over(img,s.mclear); over(img,s.mv2[vis[1]])
            elif vis in s.mv: over(img,s.mv[vis])
            s.blink_eyes(img,blink,0.0); bs=s.R.get('brow_sigma',[28,14])
            return local_warp(img,[(bx,by,0,-brow*s.px,bs[0],bs[1]) for bx,by in s.brows])
        if s.R.get('mouth_mode')=='line': return s.face_line(img,t,blink,brow)
        t=max(t,s.R.get('min_open',0.0))   # 追加原画の若手:口を開けた絵なので、閉じきらずに小さく開けたままにする(線を描き足さない)
        img=local_warp(img,[(s.jc[0],s.jc[1],0,-(1-t)*s.jaw['lift'],s.jaw['rx']*0.55,s.jaw['ry']*0.6)])
        # 閉じた口の線(口角どうしを結ぶ、ほほえみの形)
        sag=s.c*0.16*(1-1.3*worry); pts=[]   # 困っているときは口角が上がらない形
        for k in np.linspace(0,1,24):
            p=(1-k)**2*s.L+2*(1-k)*k*((s.L+s.R2)/2+s.nv*sag*2)+k**2*s.R2; pts.append(p)
        pts=(np.array(pts)*8).astype(np.int32)
        a=np.zeros(img.shape[:2],np.float32); cv2.polylines(a,[pts],False,1.0,3,cv2.LINE_AA,shift=3)
        a=a[...,None]*img[...,3:4]*float(1-ease(t/0.22))*(1.0 if s.R.get('closed_line',True) else 0.0); col=np.array([0.14,0.11,0.13],np.float32)
        img[...,:3]=img[...,:3]*(1-a)+col*a
        if t>0.04:
            U=np.stack([s.u,s.nv],1); M=U@np.diag([sx,t])@U.T
            off=s.L-M@s.L+U@np.array([s.c*(1-sx),0])
            mw=cv2.warpAffine(s.mouth,np.hstack([M,off[:,None]]).astype(np.float32),(s.w,s.h),flags=cv2.INTER_CUBIC)
            if worry>0.05:   # 困り顔:口の両端を下げ、中央を少し上げる(原画の口を曲げるだけ。描き足さない)
                xc=float((s.L[0]+s.R2[0])/2); hw=float(abs(s.R2[0]-s.L[0])/2)+1
                X,Y=np.meshgrid(np.arange(s.w,dtype=np.float32),np.arange(s.h,dtype=np.float32))
                d=7.0*worry*(np.clip(((X-xc)/hw)**2,0,1.4)-0.35)
                mw=cv2.remap(mw,X,Y-d,cv2.INTER_CUBIC)
            mw[...,3:4]*=img[...,3:4]; mw[...,:3]*=img[...,3:4]
            img=over(img,mw)
        s.blink_eyes(img,blink,worry)
        bw=[]
        bs=s.R.get('brow_sigma',[28,14])
        for i,(bx,by) in enumerate(s.brows):
            bw.append((bx,by,0,-brow*s.px,bs[0],bs[1]))
        if worry>0 and 'worry' in s.R:
            for (bx,by,dx,dy) in s.R['worry']: bw.append((bx-s.x0,by,dx*worry,dy*worry,12,10))
            # 口角を少し下げる(笑って見えないように)
            bw.append((s.L[0]+4,s.L[1],0,4.5*worry,9,7)); bw.append((s.R2[0]-4,s.R2[1],0,4.5*worry,9,7))
        img=local_warp(img,bw)
        if worry>0.3 and 'sweat' in s.R: img=sweat(img,s.R['sweat'][0]-s.x0,s.R['sweat'][1],s.R['sweat'][2],min(1,(worry-0.3)/0.4))
        return img
    def blink_eyes(s,img,blink,worry):
        for i,E in enumerate(s.eyes):
            top=np.array(s.A['eyes'][i]['top'],np.float32); bot=np.array(s.A['eyes'][i]['bot'],np.float32)
            if blink<0.15 and worry<0.05: over(img,E)
            elif blink<0.15:   # 困り顔:上まぶたを少し下げる(原画の目を下側に向けて少しだけ縮める)
                yb=float(bot[:,1].mean()); f=1-0.16*worry
                M=np.array([[1,0,0],[0,f,yb*(1-f)]],np.float32)
                over(img,cv2.warpAffine(E,M,(s.w,s.h),flags=cv2.INTER_CUBIC))
            elif blink<0.85:
                yb=float(bot[:,1].mean()); f=0.45
                M=np.array([[1,0,0],[0,f,yb*(1-f)]],np.float32)
                over(img,cv2.warpAffine(E,M,(s.w,s.h),flags=cv2.INTER_CUBIC))
            else:
                yc=top[:,1]+0.62*(bot[:,1]-top[:,1]); q=np.stack([top[:,0],yc],1)
                tr=s.R.get('lid_trim',0.0); k=max(2,int(len(q)*tr))   # 目尻・目頭のまつげの先は閉じ線に入れない
                q=q[k:-k] if len(q)>8 else q
                a=np.zeros(img.shape[:2],np.float32)
                cv2.polylines(a,[(q*8).astype(np.int32)],False,1.0,max(2,int(round((3 if i==1 else 2)*s.R.get('lid_w',1.0)))),cv2.LINE_AA,shift=3)
                a=a[...,None]; img[...,:3]=img[...,:3]*(1-a)+np.array([0.12,0.1,0.12],np.float32)*a
        return img
    def face_line(s,img,t,blink,brow):
        """口が閉じた原画(追加原画のおっちゃん)の口パク。
        あごを少し下げ、口の線の下側を下へ広げる(真ん中ほど大きく、口角はそのまま)。
        広げた部分は原画の口の線と同じ色でぬる。歯・舌・口の中の赤など、原画にない色や形は描き足さない。"""
        if t>0.03:
            img=local_warp(img,[(s.jc[0],s.jc[1],0,t*s.jaw['lift'],s.jaw['rx']*0.55,s.jaw['ry']*0.6)])
            op=t*s.R['mouth_open_px']; xs=np.arange(s.lx0,s.lx1+1,dtype=np.float32)
            xc=(s.lx0+s.lx1)/2; hw=(s.lx1-s.lx0)/2
            wgt=np.clip(1-((xs-xc)/hw)**2,0,1)**0.8
            top=s.ltop+s.lthick*0.5; low=s.ltop+s.lthick*0.5+op*wgt
            pts=np.concatenate([np.stack([xs,top],1),np.stack([xs[::-1],low[::-1]],1)])
            y0=int(s.ltop.min())-3; y1=int(low.max())+5; ss=4
            a=np.zeros(((y1-y0)*ss,(s.lx1-s.lx0+1)*ss),np.float32)
            cv2.fillPoly(a,[((pts-[s.lx0,y0])*ss).astype(np.int32)],1.0,cv2.LINE_AA)
            a=cv2.resize(a,(s.lx1-s.lx0+1,y1-y0),interpolation=cv2.INTER_AREA)
            a=np.clip(cv2.GaussianBlur(a,(0,0),0.5),0,1)[...,None]
            sub=img[y0:y1,s.lx0:s.lx1+1]; sub[...,:3]=sub[...,:3]*(1-a)+s.lcol*sub[...,3:4]*a
        s.blink_eyes(img,blink,0.0)
        bs=s.R.get('brow_sigma',[28,14])
        img=local_warp(img,[(bx,by,0,-brow*s.px,bs[0],bs[1]) for bx,by in s.brows])
        return img
    def draw(s,st):
        """st:状態(口・まばたき・眉・頭の角度・手など)→ 原画と同じ大きさの乗算済みRGBA"""
        cv=np.zeros((s.h,s.w,4),np.float32)
        br=1+st.get('breath',1.0)*0.005*np.sin(2*np.pi*st['t']/3.1+(0 if s.role=='oji' else 1.7))
        Mb=np.array([[1,0,0],[0,br,s.h*(1-br)]],np.float32)
        over(cv,cv2.warpAffine(s.body,Mb,(s.w,s.h),flags=cv2.INTER_LINEAR))
        f=s.face(st['mouth'],st['blink'],st['brow'],st['worry'],st.get('vis'))
        px,py=s.hp; dyb=(py-s.h)*(br-1)
        M=cv2.getRotationMatrix2D((px,py),st['head_ang'],1.0); M[0,2]+=st['head_dx']; M[1,2]+=st['head_dy']+dyb
        over(cv,cv2.warpAffine(f,M,(s.w,s.h),flags=cv2.INTER_CUBIC))
        if s.hand is not None:
            # 手は顔に重なっているので頭の動きに付いていく(すき間が開かないように)+手だけの動き
            hx,hy=s.handp; Mh=cv2.getRotationMatrix2D((hx,hy),-st['hand_ang'],st['hand_sc'])
            M3=np.vstack([M,[0,0,1]])@np.vstack([Mh,[0,0,1]])
            over(cv,cv2.warpAffine(s.hand,M3[:2].astype(np.float32),(s.w,s.h),flags=cv2.INTER_CUBIC))
        return cv

# ---------- 背景・演出・文字 ----------
def make_bg(W,H,cx,cy):
    yy,xx=np.mgrid[0:H*1.3:1,0:W*1.3:1].astype(np.float32); X=xx-W*0.15-cx; Y=yy-H*0.15-cy
    ang=np.arctan2(Y,X); r=np.sqrt(X*X+Y*Y)
    ray=(np.sin(ang*14)>0).astype(np.float32)
    c1=np.array([0.12,0.80,1.0]); c2=np.array([0.0,0.72,1.0])      # BGR:明るい黄・濃い黄
    bg=c1*ray[...,None]+c2*(1-ray[...,None])
    glow=np.exp(-(r/(0.55*max(W,H)))**2)[...,None]; bg=bg*(1-glow*0.55)+np.array([0.75,0.97,1.0])*glow*0.55
    vig=np.clip(r/(0.9*max(W,H)),0,1)[...,None]**2; bg=bg*(1-vig*0.35)+np.array([0.05,0.45,0.95])*vig*0.35
    return bg.astype(np.float32)
def leaves():
    src=cv2.imread(os.path.join(HERE,'../../原画/基準原画_バナー_v1.webp'))
    out=[]
    for (x0,y0,x1,y1) in [(0,0,150,175),(1840,0,2000,135)]:
        c=src[y0:y1,x0:x1]; hs=cv2.cvtColor(c,cv2.COLOR_BGR2HSV)
        m=(((hs[...,0]<=11)|(hs[...,0]>=170))&(hs[...,1]>120)&(hs[...,2]>90)).astype(np.uint8)*255
        m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); m=cv2.GaussianBlur(m,(0,0),0.8)
        rgba=np.dstack([c,m]).astype(np.float32)/255; rgba[...,:3]*=rgba[...,3:4]; out.append(rgba)
    return out
def text_img(rows,fs,fill,stroke=None,sw=0,stroke2=None,sw2=0,spacing=1.2):
    f=ImageFont.truetype(FONT,fs,index=0); pad=sw+sw2+10
    ws=[f.getbbox(r)[2] for r in rows]; W=max(ws)+pad*2; H=int(fs*spacing*len(rows))+pad*2
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    for i,r in enumerate(rows):
        x=(W-ws[i])//2; y=pad+int(i*fs*spacing)
        if stroke2: d.text((x,y),r,font=f,fill=stroke2,stroke_width=sw+sw2,stroke_fill=stroke2)
        d.text((x,y),r,font=f,fill=fill,stroke_width=sw,stroke_fill=stroke or fill)
    a=np.asarray(im).astype(np.float32)/255; a=a[...,[2,1,0,3]].copy(); a[...,:3]*=a[...,3:4]; return a
def sub_img(line,W):
    """short01 と同じ形の字幕(白い箱+話し手の札)"""
    rows=line['txt'].split('\n'); h=len(rows)*68+44; bw=840 if W==1080 else 1200
    im=Image.new('RGBA',(bw+20,h+60),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((10,40,10+bw,40+h),28,fill=(255,255,255,242))
    tc=(196,160,106,255) if line['who']=='waka' else (212,42,47,255); tag='若手' if line['who']=='waka' else 'おっちゃん'
    d.rounded_rectangle((36,12,186,64),26,fill=tc); f30=ImageFont.truetype(FONT,30,index=0)
    d.text((111,38),tag,font=f30,fill=(255,255,255),anchor='mm')
    f=ImageFont.truetype(FONT,50,index=0)
    for i,r in enumerate(rows): d.text((10+bw/2,40+70+i*68),r,font=f,fill=(29,39,51),anchor='ms')
    a=np.asarray(im).astype(np.float32)/255; a=a[...,[2,1,0,3]].copy(); a[...,:3]*=a[...,3:4]; return a
def paste(dst,src,x,y,op=1.0,sc=1.0):
    if op<=0: return
    if sc!=1.0: src=cv2.resize(src,None,fx=sc,fy=sc,interpolation=cv2.INTER_LINEAR)
    h,w=src.shape[:2]; x=int(round(x-w/2)); y=int(round(y-h/2))
    X0,Y0=max(0,x),max(0,y); X1,Y1=min(dst.shape[1],x+w),min(dst.shape[0],y+h)
    if X1<=X0 or Y1<=Y0: return
    s=src[Y0-y:Y1-y,X0-x:X1-x]*op; d=dst[Y0:Y1,X0:X1]; d[...,:3]=s[...,:3]+d[...,:3]*(1-s[...,3:4])
def speedlines(dst,cx,cy,amt,seed):
    if amt<=0: return
    rng=np.random.default_rng(seed); H,W=dst.shape[:2]; R=max(W,H)
    lay=np.zeros((H,W),np.float32)
    for k in range(70):
        a=rng.uniform(0,2*np.pi); r0=rng.uniform(0.42,0.6)*R*0.75; wdt=rng.uniform(0.006,0.018)
        p0=(cx+np.cos(a)*r0,cy+np.sin(a)*r0); p1=(cx+np.cos(a-wdt)*R*1.2,cy+np.sin(a-wdt)*R*1.2); p2=(cx+np.cos(a+wdt)*R*1.2,cy+np.sin(a+wdt)*R*1.2)
        cv2.fillPoly(lay,[np.array([p0,p1,p2],np.int32)],1.0,cv2.LINE_AA)
    lay=lay[...,None]*amt*0.85; dst[...,:3]=dst[...,:3]*(1-lay)+lay

# ---------- 演技(台本 script10.json から自動で作る部分と、指定した部分) ----------
# 音声のファイルは台本の "audio" から読む(無ければ10秒版の音声)
AUDIO={'voice':'../audio/voice10.wav','mix':'../audio/mix10.wav',**SCRIPT.get('audio',{})}
def apath(k): return os.path.normpath(os.path.join(HERE,AUDIO[k]))
def voice_env():
    w=wave.open(apath('voice')); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    sr=w.getframerate(); n=NF; e=np.zeros(n)
    for i in range(n):
        seg=a[int(i/FPS*sr):int((i+1)/FPS*sr)]; e[i]=np.sqrt((seg**2).mean()) if len(seg) else 0
    e=e/e.max(); return np.convolve(e,np.ones(3)/3,'same')
ENV=None
# 口の形の差分を使うときの、コマごとの口の形(a/i/u/e/o、閉じ=_)。1コマだけの形はちらつくので前の形に合わせる
SWAP={'a':'a','i':'i','u':'u','e':'e','o':'o','c':'c','m':'_','_':'_'}
_VT={}
def vis_track(role):
    if role in _VT: return _VT[role]
    n=NF+1; tr=['_']*n
    for k in range(n):
        t=k/FPS
        for L in SCRIPT['lines']:
            if L['who']==role and L['s']-0.03<=t<=L['e']+0.03:
                for a,b,v in VIS[L['id']]:
                    if a<=t<b: tr[k]=SWAP[v]
    # 子音(c)は、2コマ以内なら前の母音の形のまま、3コマ以上続くときだけ「う」(すぼめた口)にする
    k=0
    while k<n:
        if tr[k]=='c':
            j=k
            while j<n and tr[j]=='c': j+=1
            fill='u' if (j-k)>=3 or k==0 or tr[k-1] in ('_','c') else tr[k-1]
            for q in range(k,j): tr[q]=fill
            k=j
        else: k+=1
    for k in range(1,n-1):
        if tr[k]!=tr[k-1] and tr[k]!=tr[k+1]: tr[k]=tr[k-1]
    _VT[role]=tr; return tr
def speaking(who,t): return any(L['who']==who and L['s']<=t<=L['e'] for L in SCRIPT['lines'])
def blink_at(times,t):
    for b in times:
        k=(t-b)*FPS
        if 0<=k<6: return [0.5,1,1,0.6,0.3,0.1][int(k)]
    return 0.0
def act(name,t):
    A=SCRIPT['acting'][name]; fi=int(min(len(ENV)-1,t*FPS)); role=ROLE(name); px=RIG[name].get('px',1.0)
    e=ENV[fi] if speaking(role,t) else 0
    st={'t':t,'blink':blink_at(A.get('blinks',[]),t),'brow':0.0,'worry':0.0,'head_ang':0.0,'head_dx':0.0,'head_dy':0.0,'hand_ang':0.0,'hand_sc':1.0}
    idle=A.get('idle_mouth',0.15)
    for ev in A.get('laugh',[]):
        if ev[0]<=t<=ev[1]: idle=1.0
    st['mouth']=mouth_state(role,t,idle)
    if A.get('mouth_swap'):
        st['vis']=vis_track(role)[int(round(t*FPS))]
        if A['mouth_swap']=='mouth_only': st['vis']=('only',st['vis'])
    for ev in A.get('brow',[]): st['brow']+=ev[2]*env(t,ev[0],ev[1],0.08,0.25)
    for ev in A.get('worry',[]): st['worry']+=ev[2]*env(t,ev[0],ev[1],0.2,0.3)
    sway=np.sin(2*np.pi*t*0.45+(0 if role=='oji' else 2))
    amp=A.get('head_amp',1.0)
    st['head_ang']=A.get('tilt',0)+amp*(0.6*sway+(1.0*np.sin(2*np.pi*t*1.3) if speaking(role,t) else 0))
    st['head_dy']=(-4*e+1.2*sway)*px
    for ev in A.get('nod',[]):
        k=(t-ev)/0.45
        if 0<=k<=1: st['head_dy']+=6*px*np.sin(np.pi*k); st['head_ang']+=1.5*np.sin(np.pi*k)
    for ev in A.get('laugh',[]):
        if ev[0]<=t<=ev[1]: st['head_dy']+=2.5*px*abs(np.sin(2*np.pi*4*(t-ev[0]))); st['head_ang']+=-2*env(t,ev[0],ev[1],0.15,0.3)
    # 手:原画で手の下に隠れている顔を見せないよう、拡大(手前に出す)だけで動かす。範囲は rig.json の hand_limits
    #   (hand_limits.py で、動かしたときに見える補完の量を測って決めた)
    for ev in A.get('hand_push',[]):
        k=(t-ev)/0.6
        if 0<=k<=1.6:
            p=1-np.exp(-6*k)*np.cos(8*k) if k<=1 else 1.0
            back=ease((k-1)/0.6) if k>1 else 0
            st['hand_sc']+=0.045*p*(1-back)
    for ev in A.get('hand_wave',[]):
        if ev[0]<=t<=ev[1]: st['hand_sc']+=0.03*(0.5-0.5*np.cos(2*np.pi*ev[2]*(t-ev[0])))*env(t,ev[0],ev[1],0.15,0.2)
    if 'max_ang' in RIG[name]:   # 1枚の絵として動かすキャラクター:傾きを小さくして、絵の端が画面に出ないように
        st['head_ang']=float(np.clip(st['head_ang'],-RIG[name]['max_ang'],RIG[name]['max_ang']))
    lim=RIG[name].get('hand_limits')
    if lim:
        st['hand_ang']=float(np.clip(st['hand_ang'],*lim['ang'])); st['hand_sc']=float(np.clip(st['hand_sc'],*lim['sc']))
    return st

# ---------- 画面の組み立て ----------
def camera_at(L,t):
    for sh in L['shots']:
        if sh['s']<=t<sh['e']:
            k=(t-sh['s'])/(sh['e']-sh['s']); z=sh['z0']+(sh['z1']-sh['z0'])*ease(k)
            for p in sh.get('punch',[]):
                q=(t-p)/0.25
                if 0<=q<=1: z*=1+0.08*np.sin(np.pi*q)*(1-q*0.5)
            dx=dy=0
            for p in sh.get('shake',[]):
                q=t-p
                if 0<=q<0.35: dx+=10*np.sin(q*95)*(1-q/0.35); dy+=7*np.cos(q*120)*(1-q/0.35)
            return z,sh['c'],sh['to'],dx,dy,sh
    raise ValueError(t)
def main():
    global ENV
    # 使い方の追加:out が .raw なら、エンコードせずコマ(bgr24)だけを書く(処理時間の計測・並列用)
    #   --range 開始コマ 終了コマ / --timing 計測結果のJSON
    a=sys.argv[1:]; rng=None; tjson=None
    if '--range' in a: i=a.index('--range'); rng=(int(a[i+1]),int(a[i+2])); del a[i:i+3]
    if '--timing' in a: i=a.index('--timing'); tjson=a[i+1]; del a[i:i+2]
    # 30秒対応の追加(どれも指定したときだけ働く):
    #   --manifest 記録.json:書いたコマの番号とmd5を、最後まで書けたときだけ記録する(欠けたコマ・途中終了の検出用)
    #   --video-only 画質:音声なしの区間の動画を作る(prod=本番 x264 slow CRF17 / check=確認用 veryfast CRF20)。並列の各区間用
    #   --probe:絵を描かず、コマ番号を白黒の四角で入れた小さなコマを書く(900コマの流れを短時間で試すため。台本の各コマの計算はする)
    man=None; vonly=None; probe=False
    if '--manifest' in a: i=a.index('--manifest'); man=a[i+1]; del a[i:i+2]
    if '--video-only' in a: i=a.index('--video-only'); vonly=a[i+1]; del a[i:i+2]
    if '--probe' in a: a.remove('--probe'); probe=True
    fth=None   # --ffmpeg-threads N:区間動画のエンコードのスレッド数(省略時はFFmpegの自動)
    if '--ffmpeg-threads' in a: i=a.index('--ffmpeg-threads'); fth=a[i+1]; del a[i:i+2]
    # 試験用(環境変数 RENDER_FAULT を指定したときだけ働く。ふだんは何もしない):
    #   crash@N:N番のコマで終了コード3で終わる/kill9@N:N番のコマで自分を強制終了(終了コード-9と同じ)
    #   drop@N:N番を書かない/dup@N:N番を2回書く/swap@N:N番とN+1番の順番を入れ替えて書く
    #   nodone:記録の「完了」を false にする/badrange:記録の範囲を1つずらす
    fault=os.environ.get('RENDER_FAULT','')
    mode=a[0]; out=a[1]; one=float(a[2]) if len(a)>2 else None
    import time; TM={'準備':0.0,'キャラクターの部品の合成':0.0,'カメラの変形と重ね合わせ':0.0,'背景・演出・文字':0.0,'書き出し(エンコードへの受け渡し)':0.0}; t0=time.perf_counter()
    L=SCRIPT['layout'][mode]; W,H=L['size']; ENV=voice_env()
    if probe: W,H=(144,256) if H>W else (256,144)
    names=[]
    # 書くコマに出てくるカットの人物だけを読み込む(並列の各区間のメモリを減らすため。絵は同じ)
    need=[sh for sh in L['shots'] if any(sh['s']<=t<sh['e'] for t in ([one] if one is not None else [i/FPS for i in range(*(rng or (0,NF)))]))]
    for sh in need:
        for n in sh.get('cast',L['order']):
            if n not in names: names.append(n)
    chars={n:Char(n) for n in names}
    bg=make_bg(W,H,W/2,H*0.42); lv=leaves()
    subs={x['id']:sub_img(x,W) for x in SCRIPT['lines']}
    nameC=text_img(['広島のおっちゃん'],60,(212,42,47,255),(255,255,255,255),10,(29,39,51,255),4)
    lf=L.get('logo_fs',[58 if W==1080 else 54,132 if W==1080 else 116])   # ロゴの文字の大きさ(30秒版の横は帯に入る大きさに指定)
    logo1=text_img(['はじめての転職、'],lf[0],(255,255,255,255),(29,39,51,255),9)
    logo2=text_img(['ちょい待ち!'],lf[1],(214,36,40,255),(255,255,255,255),10,(29,39,51,255),6)
    bang=text_img(['!'],170,(214,36,40,255),(255,255,255,255),10,(29,39,51,255),6)
    frames=[one] if one is not None else [i/FPS for i in range(NF)]
    idx=list(range(NF)) if one is None else [None]
    if rng: frames=frames[rng[0]:rng[1]]; idx=idx[rng[0]:rng[1]]
    proc=None; rawf=None; md5s=[]; held=[]
    def emit(gi,img8):
        """1コマを書く(試験用の異常を起こす場所もここだけ)"""
        out=[(gi,img8)]
        if fault==f'drop@{gi}': out=[]
        elif fault==f'dup@{gi}': out=[(gi,img8),(gi,img8)]
        elif fault==f'swap@{gi}': held.append((gi,img8)); out=[]
        elif held and fault.startswith('swap@'): out=[(gi,img8)]+held; held.clear()
        for g,im in out:
            md5s.append([g,hashlib.md5(im.tobytes()).hexdigest()]); (rawf or proc.stdin).write(im.tobytes())
    import hashlib
    if one is None and out.endswith('.raw'): rawf=open(out,'wb')
    elif one is None and vonly:
        q=['-preset','slow','-crf','17'] if vonly=='prod' else ['-preset','veryfast','-crf','20']
        if probe: q=['-preset','veryfast','-qp','0']
        proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
            '-c:v','libx264',*q,*(['-threads',fth] if fth else []),'-pix_fmt','yuv444p' if probe else 'yuv420p',out],stdin=subprocess.PIPE)
    elif one is None:
        proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
            '-i',apath('mix'),'-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p',
            '-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    TM['準備']=time.perf_counter()-t0
    for gi,t in zip(idx,frames):
        if fault==f'crash@{gi}': os._exit(3)
        if fault==f'kill9@{gi}': import signal; os.kill(os.getpid(),signal.SIGKILL)
        tA=time.perf_counter(); tC=tD=0.0
        z,c,to,sdx,sdy,sh=camera_at(L,t)
        if probe:   # 計算だけして、コマ番号の模様を書く
            for n in sh.get('cast',L['order']): act(n,t)
            img8=np.zeros((H,W,3),np.uint8); bits=[(gi>>b)&1 for b in range(12)]
            for b,v in enumerate(bits): img8[(b//4)*32+8:(b//4)*32+32,(b%4)*32+8:(b%4)*32+32]=255*v
            emit(gi,img8); continue
        fr=np.zeros((H,W,3),np.float32)
        zb=1+(z-1)*0.35; Mbg=np.array([[zb,0,W/2-(W*0.15+W/2)*zb+sdx*0.3],[0,zb,H/2-(H*0.15+H*0.42)*zb+H*(0.42-0.5)+sdy*0.3]],np.float32)
        fr=cv2.warpAffine(bg,Mbg,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
        for k,(x,y,sc,fl) in enumerate(L['leaves']):
            a=3*np.sin(2*np.pi*t*0.35+k); M=cv2.getRotationMatrix2D((lv[k].shape[1]/2,lv[k].shape[0]/2),a,sc)
            M[0,2]+=x-lv[k].shape[1]/2; M[1,2]+=y-lv[k].shape[0]/2
            l=cv2.warpAffine(lv[k],M,(W,H)); fr=fr*(1-l[...,3:4])+l[...,:3]
        sl=sh.get('speedlines')
        if sl and sl[0]<=t<=sl[1]: speedlines(fr,to[0],to[1]*0.95,env(t,sl[0],sl[1],0.05,0.2),int(t*FPS)//2)
        frA=np.dstack([fr,np.ones((H,W,1),np.float32)])
        for n in sh.get('cast',L['order']):      # cast:そのカットに出すキャラクター(無ければ order の全員)
            ch=chars[n]; ox,oy,s=L['place'][n]
            # 原画の座標 → 画面の座標(配置 → カメラ)
            Mw=np.array([[s,0,ox],[0,s,oy],[0,0,1]],np.float32)
            Mc=np.array([[z,0,to[0]-c[0]*z+sdx],[0,z,to[1]-c[1]*z+sdy],[0,0,1]],np.float32)
            M=(Mc@Mw)[:2]
            x0,y0=M@[0,0,1]; x1,y1=M@[ch.w,ch.h,1]
            if x1<0 or x0>W or y1<0 or y0>H: continue
            tc=time.perf_counter(); img=ch.draw(act(n,t)); tD+=time.perf_counter()-tc; tc=time.perf_counter()
            # 画面の中でキャラクターがいる四角だけを計算する(全画面で計算するのと結果は同じ。速さのため)
            rx0,ry0=max(0,int(np.floor(min(x0,x1)))-8),max(0,int(np.floor(min(y0,y1)))-8)
            rx1,ry1=min(W,int(np.ceil(max(x0,x1)))+8),min(H,int(np.ceil(max(y0,y1)))+8)
            Mr=M.copy(); Mr[0,2]-=rx0; Mr[1,2]-=ry0
            lay=cv2.warpAffine(img,Mr,(rx1-rx0,ry1-ry0),flags=cv2.INTER_LANCZOS4 if M[0,0]>1.05 else cv2.INTER_AREA if M[0,0]<0.95 else cv2.INTER_CUBIC)
            lay=np.clip(lay,0,1); lay[...,:3]=np.minimum(lay[...,:3],lay[...,3:4])
            if M[0,0]>1.2:   # 拡大したときだけ軽く輪郭を締める
                bl=cv2.GaussianBlur(lay[...,:3],(0,0),1.2); lay[...,:3]=np.clip(lay[...,:3]+0.35*(lay[...,:3]-bl),0,lay[...,3:4])
            over(frA[ry0:ry1,rx0:rx1],lay); tC+=time.perf_counter()-tc
        fr=frA[...,:3]
        # 下の帯(人物の下の切れ目を隠す・ブランドの赤)
        if L.get('band'):
            y0=L['band']; band=fr[y0:]; band[:]=np.array([0.17,0.16,0.80]); band[:8]=1.0; band[8:14]=np.array([0.2,0.15,0.11])
            yy=np.arange(band.shape[0])[:,None]; xx=np.arange(W)[None,:]
            dots=((np.hypot((xx%28)-14,(yy%28)-14))<3+2*np.clip(yy/400,0,1)).astype(np.float32)[...,None]
            band[:]=band*(1-dots*0.18)+np.array([0.1,0.1,0.55])*dots*0.18
        if 'overlays' in SCRIPT: overlays.draw(fr,t,sh,L,SCRIPT,paste)   # 30秒版の文字・カード・メモ等(10秒版には無い)
        # 演出
        for p in SCRIPT['effects'].get('flash',[]):
            q=(t-p)*FPS
            if 0<=q<5: fr=fr+(1-fr)*[0.85,0.6,0.35,0.15,0.05][int(q)]
        for ev in SCRIPT['effects'].get('bang',[]):
            if ev[0]<=t<=ev[1] and sh['id']==ev[2]:
                k=(t-ev[0])/0.18; scb=1.0+0.4*max(0,1-k)
                paste(fr,bang,L['bang'][0],L['bang'][1],env(t,ev[0],ev[1],0.04,0.15),scb*(1+0.05*np.sin(t*30)))
        for ev in SCRIPT['effects'].get('namecard',[]):
            op=env(t,ev[0],ev[1],0.15,0.2); paste(fr,nameC,L['namecard'][0],L['namecard'][1]+(1-op)*20,op)
        for ev in SCRIPT['effects'].get('logo',[]):
            if sh['id']==ev[2]:
                k=(t-ev[0]); op=env(t,ev[0],ev[1],0.12,0.3)
                paste(fr,logo1,L['logo'][0],L['logo'][1],op)
                pop=1+0.35*np.exp(-k*9)*np.cos(k*18) if k>0 else 1
                paste(fr,logo2,L['logo'][0],L['logo'][1]+L['logo'][2],float(ease((t-ev[0]-0.15)/0.1))*op,max(0.6,pop))
        for x in SCRIPT['lines']:
            op=env(t,x['s'],x['e']+0.08,0.12,0.06)
            if op>0: paste(fr,subs[x['id']],L['sub'][0],L['sub'][1]-10,op)
        img8=(np.clip(fr,0,1)*255+0.5).astype(np.uint8)
        TM['キャラクターの部品の合成']+=tD; TM['カメラの変形と重ね合わせ']+=tC; TM['背景・演出・文字']+=time.perf_counter()-tA-tD-tC; tw=time.perf_counter()
        if one is not None: cv2.imwrite(out,img8); return
        emit(gi,img8); TM['書き出し(エンコードへの受け渡し)']+=time.perf_counter()-tw
    if rawf: rawf.close()
    else:
        proc.stdin.close(); proc.wait()
        if proc.returncode: sys.exit(f'ffmpeg failed: {proc.returncode}')
    if man:
        r=list(rng or [0,NF]); r=[r[0]+1,r[1]] if fault=='badrange' else r
        json.dump({'範囲':r,'大きさ':[W,H],'コマ':md5s,'完了':fault!='nodone'},open(man,'w'))
    TM['合計']=time.perf_counter()-t0; TM['コマ数']=len(frames)
    if tjson: json.dump({k:(round(v,2) if isinstance(v,float) else v) for k,v in TM.items()},open(tjson,'w'),ensure_ascii=False,indent=1)
if __name__=='__main__': main()
