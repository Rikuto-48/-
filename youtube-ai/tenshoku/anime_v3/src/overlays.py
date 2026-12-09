# 30秒版で使う、画面の上に重ねる絵(文字・①②③のカード・メモ・次回予告・横の帯)。
# 台本の "overlays" に書いたものだけを描く。台本に "overlays" が無い10秒版では何も描かない(前と同じ画像になる)。
# 人物の顔・体は描かない(キャラクターは代表の原画だけ)。ここで描くのは、文字と簡単な図形の小物だけ。
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
NAVY=(29,39,51,255); RED=(214,36,40,255); WHITE=(255,255,255,255); CREAM=(255,252,240,255); YEL=(255,204,0,255)
_cache={}

def _f(s): return ImageFont.truetype(FONT,s,index=0)
def _arr(im):
    a=np.asarray(im).astype(np.float32)/255; a=a[...,[2,1,0,3]].copy(); a[...,:3]*=a[...,3:4]; return a
def ease(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def env(t,a,b,fi=0.12,fo=0.15): return float(ease((t-a)/fi)*ease((b-t)/fo))

def icon(d,kind,cx,cy,s):
    """カードの絵(チェックリスト・2人・吹き出し)。簡単な図形だけ"""
    w=max(3,int(s*0.06))
    if kind=='check':
        d.rounded_rectangle((cx-s*0.36,cy-s*0.44,cx+s*0.36,cy+s*0.44),int(s*0.08),fill=WHITE,outline=NAVY,width=w)
        for k in range(3):
            y=cy-s*0.22+k*s*0.22
            d.line((cx-s*0.24,y,cx-s*0.16,y+s*0.07,cx-s*0.04,y-s*0.08),fill=RED,width=w)
            d.line((cx+s*0.02,y,cx+s*0.24,y),fill=NAVY,width=w)
    elif kind=='people':
        for dx,col in ((-0.2,(70,110,200,255)),(0.2,(196,160,106,255))):
            x=cx+dx*s; d.ellipse((x-s*0.13,cy-s*0.4,x+s*0.13,cy-s*0.14),fill=col,outline=NAVY,width=w)
            d.pieslice((x-s*0.24,cy-s*0.08,x+s*0.24,cy+s*0.5),180,360,fill=col,outline=NAVY,width=w)
    elif kind=='bubble':
        d.rounded_rectangle((cx-s*0.42,cy-s*0.36,cx+s*0.42,cy+s*0.2),int(s*0.14),fill=WHITE,outline=NAVY,width=w)
        d.polygon([(cx-s*0.18,cy+s*0.18),(cx-s*0.3,cy+s*0.42),(cx-s*0.02,cy+s*0.18)],fill=WHITE,outline=NAVY)
        d.line((cx-s*0.18,cy+s*0.2,cx-s*0.02,cy+s*0.2),fill=WHITE,width=w+2)
        for k in (-1,0,1): r=s*0.05; d.ellipse((cx+k*s*0.2-r,cy-s*0.08-r,cx+k*s*0.2+r,cy-s*0.08+r),fill=NAVY)
    elif kind=='door':   # 離れる(扉と外向きの矢印)。S03で追加
        d.rounded_rectangle((cx-s*0.34,cy-s*0.44,cx+s*0.06,cy+s*0.44),int(s*0.05),fill=WHITE,outline=NAVY,width=w)
        d.ellipse((cx-s*0.06,cy-s*0.02,cx+s*0.02,cy+s*0.06),fill=NAVY)
        d.line((cx+s*0.0,cy,cx+s*0.38,cy),fill=RED,width=w+2)
        d.polygon([(cx+s*0.44,cy),(cx+s*0.28,cy-s*0.12),(cx+s*0.28,cy+s*0.12)],fill=RED)
    elif kind=='star':   # 欲しい(星)。S03で追加
        pts=[(cx+s*0.42*np.sin(k*np.pi/5)*(1 if k%2==0 else 0.45),cy-s*0.42*np.cos(k*np.pi/5)*(1 if k%2==0 else 0.45)) for k in range(10)]
        d.polygon(pts,fill=YEL,outline=NAVY); d.line(pts+[pts[0]],fill=NAVY,width=w)
    elif kind=='q':
        d.text((cx,cy+s*0.05),'?',font=_f(int(s*0.7)),fill=RED,anchor='mm',stroke_width=w,stroke_fill=WHITE)

def card(num,label,kind,hl,w=300,h=330):
    key=('card',num,label,kind,hl,w,h)
    if key in _cache: return _cache[key]
    im=Image.new('RGBA',(w+24,h+24),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((12,12,12+w,12+h),26,fill=CREAM,outline=YEL if hl else NAVY,width=12 if hl else 5)
    d.ellipse((30,28,94,92),fill=RED); d.text((62,61),num,font=_f(40),fill=WHITE,anchor='mm')
    icon(d,kind,12+w/2,12+h*0.45,h*0.48)
    lab=label.split('\n'); fs=34 if max(len(x) for x in lab)<=8 else 28
    for i,r in enumerate(lab): d.text((12+w/2,12+h-30-(len(lab)-1-i)*(fs+6)),r,font=_f(fs),fill=NAVY,anchor='ms')
    _cache[key]=_arr(im); return _cache[key]

def text(rows,fs,fill=WHITE,stroke=NAVY,sw=8,box=None):
    key=('text',tuple(rows),fs,fill,stroke,sw,box)
    if key in _cache: return _cache[key]
    f=_f(fs); pad=sw+24
    ws=[f.getbbox(r)[2] for r in rows]; W=max(ws)+pad*2; H=int(fs*1.25*len(rows))+pad*2
    im=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(im)
    if box: d.rounded_rectangle((4,4,W-4,H-4),28,fill=box)
    for i,r in enumerate(rows): d.text(((W-ws[i])//2,pad+int(i*fs*1.25)),r,font=f,fill=fill,stroke_width=sw,stroke_fill=stroke)
    _cache[key]=_arr(im); return _cache[key]

def memo(spec,prog):
    """メモ(紙)。prog:鉛筆の線の進み(0〜1)。文字は台本の画面の文字だけ(書き込みの文字は書かない)"""
    w,h=spec.get('size',[860,560]); key=('memo',spec['title'],round(prog,3),w,h)
    if key in _cache: return _cache[key]
    im=Image.new('RGBA',(w+40,h+40),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((26,30,26+w,30+h),18,fill=(0,0,0,60))
    d.rounded_rectangle((20,20,20+w,20+h),18,fill=(255,253,244,255),outline=(200,200,200,255),width=2)
    for k in range(1,int(h/58)): d.line((40,20+k*58+30,w,20+k*58+30),fill=(196,214,236,255),width=2)
    d.line((80,20,80,20+h),fill=(236,150,150,255),width=3)
    for k in range(9): x=60+k*(w-80)/8; d.ellipse((x-9,34,x+9,52),fill=(210,210,210,255))
    d.text((20+w/2,110),spec['title'],font=_f(44),fill=NAVY,anchor='ms')
    labs=spec.get('labels',[spec.get('label','')]); n=len(labs)
    for j,lab in enumerate(labs):   # 書き込みの行(1行目 y=196、2行目以降は100ずつ下)。鉛筆は行ごとに順に進む
        y=196+j*100
        d.text((100,y+14),lab,font=_f(40),fill=RED,anchor='ls')
        x0=100+_f(40).getbbox(lab)[2]+20; x1=w-40
        d.line((x0,y+14,x1,y+14),fill=(150,150,150,255),width=3)
        p=float(np.clip(prog*n-j,0,1))
        if p>0:   # 鉛筆の線(なみ線)。文字は書かない
            xe=x0+(x1-x0)*p; xs=np.arange(x0,xe,4.0)
            if len(xs)>1: d.line([(float(x),y+float(10*np.sin((x-x0)/14))) for x in xs],fill=(40,70,160,255),width=5)
            if p<1 or j==n-1: px=xe; d.polygon([(px,y),(px+60,y-70),(px+80,y-55),(px+12,y+14)],fill=(242,190,60,255),outline=NAVY)
    for i,r in enumerate(spec.get('note',[])): d.text((100,310+(n-1)*100+i*56),r,font=_f(32),fill=(90,90,90,255),anchor='ls')
    a=_arr(im)
    if len(_cache)>400: _cache.clear()
    _cache[key]=a; return a

def nextcard(spec):
    key=('next',spec['title'],spec['body'])
    if key in _cache: return _cache[key]
    w,h=spec.get('size',[900,520]); im=Image.new('RGBA',(w+24,h+24),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((12,12,12+w,12+h),30,fill=NAVY,outline=WHITE,width=6)
    d.rounded_rectangle((40,36,220,100),26,fill=RED); d.text((130,69),spec['title'],font=_f(40),fill=WHITE,anchor='mm')
    d.text((12+w/2,170),spec['body'],font=_f(56),fill=WHITE,anchor='ms')
    for k in range(3):
        cx=12+w/2+(k-1)*260; cy=330
        d.rounded_rectangle((cx-110,cy-110,cx+110,cy+110),24,fill=CREAM)
        d.ellipse((cx-100,cy-100,cx-48,cy-48),fill=RED); d.text((cx-74,cy-73),'①②③'[k],font=_f(34),fill=WHITE,anchor='mm')
        icon(d,'q',cx,cy+10,200)
    _cache[key]=_arr(im); return _cache[key]

def panel(fr,box,t,s,e):
    """横の画面の、ブランドの赤い帯(縦の画面の下の帯と同じ色・模様)。2人の原画の切れた辺を隠し、ロゴを置く"""
    x0,y0,x1,y1=box; k=float(ease((t-s)/0.3)); xr=int(x0+(x1-x0)*k) if x0==0 else x1
    if xr<=x0: return
    b=fr[y0:y1,x0:xr]; b[:]=np.array([0.17,0.16,0.80])
    yy=np.arange(b.shape[0])[:,None]; xx=np.arange(b.shape[1])[None,:]
    dots=((np.hypot((xx%28)-14,(yy%28)-14))<4).astype(np.float32)[...,None]
    b[:]=b*(1-dots*0.18)+np.array([0.1,0.1,0.55])*dots*0.18
    if x0==0: fr[y0:y1,max(0,xr-14):xr-6]=1.0; fr[y0:y1,max(0,xr-6):xr]=np.array([0.2,0.15,0.11])

def draw(fr,t,sh,L,SCRIPT,paste):
    for o in SCRIPT.get('overlays',[]):
        if not(o['s']<=t<=o['e']) or (o.get('shot') and sh['id'] not in o['shot']): continue
        pos=L.get('ov',{}).get(o['id'])
        if pos is None: continue          # その向きでは出さない
        op=env(t,o['s'],o['e'],o.get('fi',0.12),o.get('fo',0.15)); ty=o['type']
        if ty=='panel': panel(fr,pos,t,o['s'],o['e']); continue
        x,y,sc=pos[:3]
        if ty=='text':
            im=text(o['rows'],o.get('fs',64),tuple(o.get('fill',WHITE)),tuple(o.get('stroke',NAVY)),o.get('sw',8),tuple(o['box']) if o.get('box') else None)
            pop=1+0.25*np.exp(-(t-o['s'])*10)*np.cos((t-o['s'])*16) if o.get('pop') else 1
            paste(fr,im,x,y+(1-op)*16,op,sc*max(0.7,pop))
        elif ty=='cards':
            vert=len(pos)>3 and pos[3]=='v'; gap=pos[4] if len(pos)>4 else 330
            for i,it in enumerate(o['items']):
                if t<it['t']: continue
                hl=any(a<=t<b and k==i for a,b,k in o.get('hl',[]))
                c=card('①②③'[i],it['label'],it['icon'],hl); q=env(t,it['t'],o['e'],0.18,0.15)
                pop=1+0.18*np.exp(-(t-it['t'])*9)*np.cos((t-it['t'])*15)
                off=(i-(len(o['items'])-1)/2) if len(o['items'])!=3 else (i-1)   # 3枚は今までどおり
                cx=x+(0 if vert else off*gap); cy=y+(off*gap if vert else 0)
                paste(fr,c,cx,cy+(1-q)*30,q,sc*pop*(1.06 if hl else 1.0))
        elif ty=='memo':
            pen=o.get('pen'); prog=0.0 if not pen else float(ease((t-pen[0])/(pen[1]-pen[0])))
            im=memo(o,prog); k=float(ease((t-o['s'])/0.35)); sl=o.get('slide',[0,300])
            paste(fr,im,x+sl[0]*(1-k),y+sl[1]*(1-k),op,sc*(0.85+0.15*k))
        elif ty=='next':
            k=float(ease((t-o['s'])/0.3)); paste(fr,nextcard(o),x,y+(1-k)*40,op,sc*(0.9+0.1*k))
