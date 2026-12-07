# 基準原画(ラスター)を部品に分けて動かす描画プログラム。
# 使い方:python3 render.py 9x16 out.mp4   /   python3 render.py 16x9 out.mp4
#        python3 render.py 9x16 still.png 4.3   (その秒のコマを1枚だけ書き出す)
import cv2, numpy as np, json, os, sys, subprocess, wave
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); P=os.path.join(HERE,'../parts/')
RIG=json.load(open(os.path.join(HERE,'rig.json'),encoding='utf-8'))['chars']
AUTO=json.load(open(P+'rig_auto.json'))
SCRIPT=json.load(open(os.path.join(HERE,'script10.json'),encoding='utf-8'))
VIS=json.load(open(os.path.join(HERE,'../../anime/src/visemes.json')))   # v1と同じ口の形データ(音素の時間)
FPS=30; DUR=SCRIPT['duration']; FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'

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
            if s<=t<e: return VMAP[v],L.get('mouth_gain',1.0)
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

class Char:
    def __init__(s,name):
        s.n=name; s.R=RIG[name]; s.A=AUTO[name]; s.x0=s.R['xrange'][0]
        s.body=load(f'{name}_body.png'); s.head=load(f'{name}_head.png'); s.plate=load(f'{name}_head_plate.png')
        s.mouth=load(f'{name}_mouth.png'); s.hand=load(f'{name}_hand.png') if 'hand' in s.R else None
        s.eyes=[load(f'{name}_eye{i}.png') for i in range(len(s.A['eyes']))]
        s.h,s.w=s.body.shape[:2]
        L=np.array(s.A['mouthL'],np.float32); R=np.array(s.A['mouthR'],np.float32)
        s.L=L; s.R2=R; d=R-L; s.c=np.linalg.norm(d)/2; s.u=d/np.linalg.norm(d); s.nv=np.array([-s.u[1],s.u[0]])
        if s.nv[1]<0: s.nv=-s.nv
        loc=lambda p:(p[0]-s.x0,p[1])
        s.brows=[loc(b) for b in s.R['brows']]; s.jaw=s.R['jaw']; s.jc=loc(s.jaw['center'])
        s.hp=loc(s.R['head_pivot']); s.handp=loc(s.R['hand_pivot']) if 'hand_pivot' in s.R else None
    def face(s,mo,blink,brow,worry):
        t,sx=float(np.clip(mo[0],0,1)),float(mo[1])
        img=s.plate.copy()
        img=local_warp(img,[(s.jc[0],s.jc[1],0,-(1-t)*s.jaw['lift'],s.jaw['rx']*0.55,s.jaw['ry']*0.6)])
        # 閉じた口の線(口角どうしを結ぶ、ほほえみの形)
        sag=s.c*0.16; pts=[]
        for k in np.linspace(0,1,24):
            p=(1-k)**2*s.L+2*(1-k)*k*((s.L+s.R2)/2+s.nv*sag*2)+k**2*s.R2; pts.append(p)
        pts=(np.array(pts)*8).astype(np.int32)
        a=np.zeros(img.shape[:2],np.float32); cv2.polylines(a,[pts],False,1.0,3,cv2.LINE_AA,shift=3)
        a=a[...,None]*img[...,3:4]*float(1-ease(t/0.22)); col=np.array([0.14,0.11,0.13],np.float32)
        img[...,:3]=img[...,:3]*(1-a)+col*a
        if t>0.04:
            U=np.stack([s.u,s.nv],1); M=U@np.diag([sx,t])@U.T
            off=s.L-M@s.L+U@np.array([s.c*(1-sx),0])
            mw=cv2.warpAffine(s.mouth,np.hstack([M,off[:,None]]).astype(np.float32),(s.w,s.h),flags=cv2.INTER_CUBIC)
            mw[...,3:4]*=img[...,3:4]; mw[...,:3]*=img[...,3:4]
            img=over(img,mw)
        for i,E in enumerate(s.eyes):
            top=np.array(s.A['eyes'][i]['top'],np.float32); bot=np.array(s.A['eyes'][i]['bot'],np.float32)
            if blink<0.15: img=over(img,E)
            elif blink<0.85:
                yb=float(bot[:,1].mean()); f=0.45
                M=np.array([[1,0,0],[0,f,yb*(1-f)]],np.float32)
                img=over(img,cv2.warpAffine(E,M,(s.w,s.h),flags=cv2.INTER_CUBIC))
            else:
                yc=top[:,1]+0.62*(bot[:,1]-top[:,1]); q=np.stack([top[:,0],yc],1)
                q=q[2:-2] if len(q)>8 else q
                a=np.zeros(img.shape[:2],np.float32)
                cv2.polylines(a,[(q*8).astype(np.int32)],False,1.0,3 if i==1 else 2,cv2.LINE_AA,shift=3)
                a=a[...,None]; img[...,:3]=img[...,:3]*(1-a)+np.array([0.12,0.1,0.12],np.float32)*a
        bw=[]
        for i,(bx,by) in enumerate(s.brows):
            bw.append((bx,by,0,-brow,28,14))
        if worry>0 and 'worry' in s.R:
            for (bx,by,dy) in s.R['worry']: bw.append((bx-s.x0,by,0,dy*worry,12,10))
        return local_warp(img,bw)
    def draw(s,st):
        """st:状態(口・まばたき・眉・頭の角度・手など)→ 原画と同じ大きさの乗算済みRGBA"""
        cv=np.zeros((s.h,s.w,4),np.float32)
        br=1+0.005*np.sin(2*np.pi*st['t']/3.1+(0 if s.n=='oji' else 1.7))
        Mb=np.array([[1,0,0],[0,br,s.h*(1-br)]],np.float32)
        over(cv,cv2.warpAffine(s.body,Mb,(s.w,s.h),flags=cv2.INTER_LINEAR))
        f=s.face(st['mouth'],st['blink'],st['brow'],st['worry'])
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
def voice_env():
    w=wave.open(os.path.join(HERE,'../audio/voice10.wav')); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    sr=w.getframerate(); n=int(DUR*FPS); e=np.zeros(n)
    for i in range(n):
        seg=a[int(i/FPS*sr):int((i+1)/FPS*sr)]; e[i]=np.sqrt((seg**2).mean()) if len(seg) else 0
    e=e/e.max(); return np.convolve(e,np.ones(3)/3,'same')
ENV=None
def speaking(who,t): return any(L['who']==who and L['s']<=t<=L['e'] for L in SCRIPT['lines'])
def blink_at(times,t):
    for b in times:
        k=(t-b)*FPS
        if 0<=k<6: return [0.5,1,1,0.6,0.3,0.1][int(k)]
    return 0.0
def act(name,t):
    A=SCRIPT['acting'][name]; fi=int(min(len(ENV)-1,t*FPS)); e=ENV[fi] if speaking(name,t) else 0
    st={'t':t,'blink':blink_at(A.get('blinks',[]),t),'brow':0.0,'worry':0.0,'head_ang':0.0,'head_dx':0.0,'head_dy':0.0,'hand_ang':0.0,'hand_sc':1.0}
    idle=A.get('idle_mouth',0.15)
    for ev in A.get('laugh',[]):
        if ev[0]<=t<=ev[1]: idle=1.0
    st['mouth']=mouth_state(name,t,idle)
    for ev in A.get('brow',[]): st['brow']+=ev[2]*env(t,ev[0],ev[1],0.08,0.25)
    for ev in A.get('worry',[]): st['worry']+=ev[2]*env(t,ev[0],ev[1],0.2,0.3)
    sway=np.sin(2*np.pi*t*0.45+(0 if name=='oji' else 2))
    amp=A.get('head_amp',1.0)
    st['head_ang']=A.get('tilt',0)+amp*(0.6*sway+(1.0*np.sin(2*np.pi*t*1.3) if speaking(name,t) else 0))
    st['head_dy']=-4*e+1.2*sway
    for ev in A.get('nod',[]):
        k=(t-ev)/0.45
        if 0<=k<=1: st['head_dy']+=6*np.sin(np.pi*k); st['head_ang']+=1.5*np.sin(np.pi*k)
    for ev in A.get('laugh',[]):
        if ev[0]<=t<=ev[1]: st['head_dy']+=2.5*abs(np.sin(2*np.pi*4*(t-ev[0]))); st['head_ang']+=-2*env(t,ev[0],ev[1],0.15,0.3)
    for ev in A.get('hand_push',[]):
        k=(t-ev)/0.6
        if 0<=k<=1.6:
            p=1-np.exp(-6*k)*np.cos(8*k) if k<=1 else 1
            back=ease((k-1)/0.6) if k>1 else 0
            st['hand_ang']+=5*p*(1-back)+1.5*back; st['hand_sc']+=0.07*p*(1-back)+0.02*back
            st['brow']+=0
    for ev in A.get('hand_wave',[]):
        if ev[0]<=t<=ev[1]: st['hand_ang']+=(2.4+2.4*np.sin(2*np.pi*ev[2]*(t-ev[0])-np.pi/2))*env(t,ev[0],ev[1],0.15,0.2)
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
    mode=sys.argv[1]; out=sys.argv[2]; one=float(sys.argv[3]) if len(sys.argv)>3 else None
    L=SCRIPT['layout'][mode]; W,H=L['size']; ENV=voice_env()
    chars={n:Char(n) for n in ('oji','waka')}
    bg=make_bg(W,H,W/2,H*0.42); lv=leaves()
    subs={x['id']:sub_img(x,W) for x in SCRIPT['lines']}
    nameC=text_img(['広島のおっちゃん'],60,(212,42,47,255),(255,255,255,255),10,(29,39,51,255),4)
    logo1=text_img(['はじめての転職、'],58 if W==1080 else 54,(255,255,255,255),(29,39,51,255),9)
    logo2=text_img(['ちょい待ち!'],132 if W==1080 else 116,(214,36,40,255),(255,255,255,255),10,(29,39,51,255),6)
    bang=text_img(['!'],170,(214,36,40,255),(255,255,255,255),10,(29,39,51,255),6)
    frames=[one] if one is not None else [i/FPS for i in range(int(DUR*FPS))]
    proc=None
    if one is None:
        proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
            '-i',os.path.join(HERE,'../audio/mix10.wav'),'-c:v','libx264','-crf','17','-preset','slow','-pix_fmt','yuv420p',
            '-c:a','aac','-b:a','192k','-af','loudnorm=I=-14:TP=-1.5:LRA=11','-ar','48000','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for t in frames:
        z,c,to,sdx,sdy,sh=camera_at(L,t)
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
        for n in L['order']:
            ch=chars[n]; ox,oy,s=L['place'][n]
            # 原画の座標 → 画面の座標(配置 → カメラ)
            Mw=np.array([[s,0,ox],[0,s,oy],[0,0,1]],np.float32)
            Mc=np.array([[z,0,to[0]-c[0]*z+sdx],[0,z,to[1]-c[1]*z+sdy],[0,0,1]],np.float32)
            M=(Mc@Mw)[:2]
            x0,y0=M@[0,0,1]; x1,y1=M@[ch.w,ch.h,1]
            if x1<0 or x0>W or y1<0 or y0>H: continue
            img=ch.draw(act(n,t))
            lay=cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LANCZOS4 if M[0,0]>1.05 else cv2.INTER_AREA if M[0,0]<0.95 else cv2.INTER_CUBIC)
            lay=np.clip(lay,0,1); lay[...,:3]=np.minimum(lay[...,:3],lay[...,3:4])
            if M[0,0]>1.2:   # 拡大したときだけ軽く輪郭を締める
                bl=cv2.GaussianBlur(lay[...,:3],(0,0),1.2); lay[...,:3]=np.clip(lay[...,:3]+0.35*(lay[...,:3]-bl),0,lay[...,3:4])
            over(frA,lay)
        fr=frA[...,:3]
        # 下の帯(人物の下の切れ目を隠す・ブランドの赤)
        if L.get('band'):
            y0=L['band']; band=fr[y0:]; band[:]=np.array([0.17,0.16,0.80]); band[:8]=1.0; band[8:14]=np.array([0.2,0.15,0.11])
            yy=np.arange(band.shape[0])[:,None]; xx=np.arange(W)[None,:]
            dots=((np.hypot((xx%28)-14,(yy%28)-14))<3+2*np.clip(yy/400,0,1)).astype(np.float32)[...,None]
            band[:]=band*(1-dots*0.18)+np.array([0.1,0.1,0.55])*dots*0.18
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
        if one is not None: cv2.imwrite(out,img8); return
        proc.stdin.write(img8.tobytes())
    proc.stdin.close(); proc.wait()
if __name__=='__main__': main()
