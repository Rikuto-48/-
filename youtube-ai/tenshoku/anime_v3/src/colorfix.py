# カット間の色をそろえる(承認済みの基準原画の色に合わせる)。原画ファイルは変えず、部品を作るときにだけ使う。
# 色の種類ごとに「測る範囲」で中央値を取り、基準原画との差(Lab)を「直す範囲」の同じ種類の色にだけ足す。
import cv2, numpy as np
CLS={'肌':lambda h:(h[...,0]>=5)&(h[...,0]<=25)&(h[...,1]>=40)&(h[...,1]<=200)&(h[...,2]>150),
     '赤':lambda h:((h[...,0]<=8)|(h[...,0]>=170))&(h[...,1]>120)&(h[...,2]>100),
     '灰色':lambda h:(h[...,1]<50)&(h[...,2]>60)&(h[...,2]<200),
     'ベージュ':lambda h:(h[...,0]>=10)&(h[...,0]<=25)&(h[...,1]>=60)&(h[...,1]<=170)&(h[...,2]>120)&(h[...,2]<235),
     '白':lambda h:(h[...,1]<30)&(h[...,2]>200),
     '黒':lambda h:h[...,2]<60,
     '紺':lambda h:(h[...,0]>=100)&(h[...,0]<=140)&(h[...,1]>35)&(h[...,2]>25)&(h[...,2]<130),
     '青':lambda h:(h[...,0]>=100)&(h[...,0]<=130)&(h[...,1]>80)&(h[...,2]>=70)&(h[...,2]<=220),
     'ネクタイの赤':lambda h:((h[...,0]<=6)|(h[...,0]>=150))&(h[...,1]>60)&(h[...,2]>50)}
# 承認済みの基準原画の色(consistency.py で測った中央値)
REF={'oji':{'肌':'#fdcd8f','赤':'#d6312a','灰色':'#787676','ベージュ':'#cb9f6b','白':'#fefefe'},
     'waka':{'肌':'#fdd49a','黒':'#2d2e34','紺':'#232d4a','白':'#fbf8f5','青':'#1b4179'}}
def hex2bgr(h): return np.uint8([[[int(h[5:7],16),int(h[3:5],16),int(h[1:3],16)]]])
def lab(c): return cv2.cvtColor(c.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
def boxmask(shape,boxes):
    m=np.zeros(shape,bool)
    for x0,y0,x1,y1 in boxes: m[y0:y1,x0:x1]=True
    return m
def measure(img,alpha,cls,boxes):
    h=cv2.cvtColor(img,cv2.COLOR_BGR2HSV).astype(int); m=CLS[cls](h)&boxmask(img.shape[:2],boxes)&(alpha>200)
    if m.sum()<50: return None,0
    return np.median(img[m],axis=0).astype(np.uint8),int(m.sum())
def apply(img,alpha,rules,log=None,fixed=None,deltas_out=None):
    """rules:[{who,cls,meas:[box],fix:[box],tie:bool}]。tie=True はネクタイの赤を基準原画の青の色相に置きかえてから合わせる"""
    out=img.copy()
    for r in rules:
        fixm=boxmask(img.shape[:2],r['fix'])&(alpha>0)
        if r.get('exclude'): fixm&=~boxmask(img.shape[:2],r['exclude'])   # 手など、別の色の部分をよける(指定した絵だけ)
        if r.get('tie'):
            hsv=cv2.cvtColor(out,cv2.COLOR_BGR2HSV); h=hsv.astype(int)
            red=CLS['ネクタイの赤'](h)&fixm
            refh=int(cv2.cvtColor(hex2bgr(REF['waka']['青']),cv2.COLOR_BGR2HSV)[0,0,0])
            hsv[...,0]=np.where(red,refh,hsv[...,0]); out=cv2.cvtColor(hsv,cv2.COLOR_HSV2BGR)
        med,n=measure(out,alpha,r['cls'],r['meas'])
        if fixed is not None: d=np.array(fixed.pop(0),np.float32)   # 口の形の差分には、基本姿勢と同じ量だけ足す
        else:
            if med is None: continue
            d=lab(hex2bgr(REF[r['who']][r['cls']]))[0,0]-lab(med[None,None])[0,0]
        if deltas_out is not None: deltas_out.append([float(x) for x in d])
        h=cv2.cvtColor(out,cv2.COLOR_BGR2HSV).astype(int)
        m=(CLS[r['cls']](h)&fixm).astype(np.float32)
        m=cv2.GaussianBlur(m,(0,0),1.2)[...,None]*r.get('strength',1.0)
        if r.get('feather'):   # 直す範囲の境目をぼかし、四角い境目が見えないようにする(指定した絵だけ)
            bm=boxmask(img.shape[:2],r['fix'])&~boxmask(img.shape[:2],r.get('exclude',[]))
            fm=(CLS[r['cls']](h)&(alpha>0)).astype(np.float32)*cv2.GaussianBlur(bm.astype(np.float32),(0,0),r['feather'])
            m=cv2.GaussianBlur(fm,(0,0),1.2)[...,None]*r.get('strength',1.0)
        L=lab(out)+d*m; out=np.clip(cv2.cvtColor(L,cv2.COLOR_LAB2BGR)*255+0.5,0,255).astype(np.uint8)
        if log is not None and fixed is None:
            after,_=measure(out,alpha,r['cls'],r['meas'])
            de=lambda c:float(np.linalg.norm(lab(hex2bgr(REF[r['who']][r['cls']]))[0,0]-lab(c[None,None])[0,0]))
            log.append({'部分':f"{r['who']}・{r['cls']}",'直す前ΔE':round(de(img_med(img,alpha,r)),1) if not r.get('tie') else '赤→青','直した後ΔE':round(de(after),1),'画素数':n})
    return out
def img_med(img,alpha,r):
    m,_=measure(img,alpha,r['cls'],r['meas']); return m
