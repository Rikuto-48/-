# 追加原画と基準原画の色が合っているかを確かめる(顔・服・髪の色の中央値を比べる)。
# 使い方:python3 consistency.py → ../audit/追加原画_一貫性_色.json と ../design/追加原画と基準原画の比較.png
# 色の差は CIE76 の ΔE(Lab の距離)。目安:2以下はほぼ見分けがつかない、5前後は並べると分かる、10以上ははっきり違う。
import cv2, numpy as np, json, os
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); G=os.path.join(HERE,'../../原画/')
ban=cv2.imread(G+'基準原画_バナー_v1.webp')
def rgba(f):
    a=cv2.imread(G+f,cv2.IMREAD_UNCHANGED); return a[...,:3],a[...,3]
oj,ojA=rgba('追加原画_おっちゃん_基本姿勢_v1.webp'); wk,wkA=rgba('追加原画_若手_困り顔_v1.webp')
H=lambda c:cv2.cvtColor(c,cv2.COLOR_BGR2HSV).astype(int)
cls={'肌':lambda h:(h[...,0]>=5)&(h[...,0]<=25)&(h[...,1]>=40)&(h[...,1]<=200)&(h[...,2]>150),
     '赤':lambda h:((h[...,0]<=8)|(h[...,0]>=170))&(h[...,1]>120)&(h[...,2]>100),
     '灰色':lambda h:(h[...,1]<50)&(h[...,2]>60)&(h[...,2]<200),
     'ベージュ':lambda h:(h[...,0]>=10)&(h[...,0]<=25)&(h[...,1]>=60)&(h[...,1]<=170)&(h[...,2]>120)&(h[...,2]<235),
     '白':lambda h:(h[...,1]<30)&(h[...,2]>200),
     '黒':lambda h:h[...,2]<60,
     '紺':lambda h:(h[...,0]>=100)&(h[...,0]<=135)&(h[...,1]>60)&(h[...,2]>30)&(h[...,2]<120),
     '青':lambda h:(h[...,0]>=100)&(h[...,0]<=130)&(h[...,1]>80)&(h[...,2]>=70)&(h[...,2]<=220)}
# (名前, 色の種類, 基準原画の範囲, 追加原画の範囲)
items={'おっちゃん':[('顔の肌','肌',(250,150,480,300),(510,250,810,500)),('キャップ','赤',(180,20,520,140),(440,20,880,240)),
                 ('髪','灰色',(160,100,260,250),(410,240,500,450)),('上着','ベージュ',(400,430,560,600),(150,700,450,900)),
                 ('Tシャツ','白',(330,450,430,600),(560,620,760,900))],
       '若手':[('顔の肌','肌',(1640,150,1780,300),(480,450,800,760)),('髪','黒',(1600,30,1850,120),(300,50,950,300)),
              ('スーツ','紺',(1500,420,1700,667),(150,850,550,1199)),('シャツ','白',(1820,400,1900,560),(560,760,700,1000)),
              ('ネクタイ','青',(1830,480,1930,667),(730,960,870,1199))]}
def med(img,box,c,alpha=None):
    x0,y0,x1,y1=box; s=img[y0:y1,x0:x1]; m=cls[c](H(s))
    if alpha is not None: m&=alpha[y0:y1,x0:x1]>200
    return np.median(s[m],axis=0).astype(np.uint8),int(m.sum())
def lab(c): return cv2.cvtColor(c.reshape(1,1,3),cv2.COLOR_BGR2LAB)[0,0].astype(float)*[100/255,1,1]-[0,128,128]
out={'説明':'色の中央値(sRGB の16進)と、基準原画との差 ΔE(CIE76)。影の多い部分は避けて範囲を選んだ。','結果':{}}
sw=[]
for who,lst in items.items():
    src,al=(oj,ojA) if who=='おっちゃん' else (wk,wkA)
    for nm,c,b1,b2 in lst:
        m1,n1=med(ban,b1,c); m2,n2=med(src,b2,c,al); de=float(np.linalg.norm(lab(m1)-lab(m2)))
        hx=lambda m:'#%02x%02x%02x'%(m[2],m[1],m[0])
        out['結果'][f'{who}・{nm}']={'基準原画':hx(m1),'追加原画':hx(m2),'ΔE':round(de,1),'画素数':[n1,n2]}
        sw.append((f'{who}・{nm}',m1,m2,de))
json.dump(out,open(os.path.join(HERE,'../audit/追加原画_一貫性_色.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(json.dumps(out['結果'],ensure_ascii=False,indent=0))

# 並べた比較画像:顔の高さをそろえて、基準原画(左)と追加原画(右)
def fit(c,h): return cv2.resize(c,(int(c.shape[1]*h/c.shape[0]),h),interpolation=cv2.INTER_AREA)
def flat(c,a,bg=(235,235,235)):
    a=a[...,None].astype(np.float32)/255; return (c*a+np.array(bg)*(1-a)).astype(np.uint8)
ojc=flat(oj,ojA)[0:900,280:1040]; wkc=flat(wk,wkA)[0:900,180:1060]
panels=[('基準原画(おっちゃん)',fit(ban[0:667,130:560],520)),('追加原画:基本姿勢',fit(ojc,520)),
        ('基準原画(若手)',fit(ban[0:520,1520:1960],520)),('追加原画:困り顔',fit(wkc,520))]
W=sum(p[1].shape[1] for p in panels)+20*(len(panels)+1); Hh=520+80+60+46*len(sw)+30
can=Image.new('RGB',(W,Hh),(255,255,255)); d=ImageDraw.Draw(can)
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; f=ImageFont.truetype(F,26,index=0); f2=ImageFont.truetype(F,22,index=0)
x=20
for t,p in panels:
    can.paste(Image.fromarray(cv2.cvtColor(p,cv2.COLOR_BGR2RGB)),(x,60)); d.text((x,18),t,font=f,fill=(30,30,30)); x+=p.shape[1]+20
y=60+520+30; d.text((20,y),'色の比較(左:基準原画 右:追加原画)  ΔE:2以下=ほぼ同じ/5前後=並べると分かる/10以上=はっきり違う',font=f2,fill=(30,30,30)); y+=40
for nm,m1,m2,de in sw:
    d.rectangle((20,y,80,y+36),fill=tuple(int(v) for v in m1[::-1])); d.rectangle((86,y,146,y+36),fill=tuple(int(v) for v in m2[::-1]))
    d.text((160,y+4),f'{nm}  ΔE {de:.1f}',font=f2,fill=(30,30,30)); y+=46
os.makedirs(os.path.join(HERE,'../design'),exist_ok=True)
can.save(os.path.join(HERE,'../design/追加原画と基準原画の比較.png'))
