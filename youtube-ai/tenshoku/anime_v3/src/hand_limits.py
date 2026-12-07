# 手を動かしたときに「原画に絵がない部分(手の下)」がどれだけ見えるかを数える。
# 見える量が小さい範囲だけを、手の動きとして使う(無理に塗りつぶした部分を見せないため)。
import cv2, numpy as np, json, os
HERE=os.path.dirname(os.path.abspath(__file__)); P=os.path.join(HERE,'../parts/')
R=json.load(open(os.path.join(HERE,'rig.json'),encoding='utf-8'))['chars']['oji']
hand=cv2.imread(P+'oji_hand.png',cv2.IMREAD_UNCHANGED)[...,3].astype(np.float32)/255
cov=cv2.imread(P+'oji_hand_covered.png',0)>0
under=np.maximum(cv2.imread(P+'oji_head.png',cv2.IMREAD_UNCHANGED)[...,3],cv2.imread(P+'oji_body.png',cv2.IMREAD_UNCHANGED)[...,3])>128
head_cov=cov&(cv2.imread(P+'oji_head.png',cv2.IMREAD_UNCHANGED)[...,3]>128)
px,py=R['hand_pivot']; h,w=hand.shape
def reveal(ang,sc):
    M=cv2.getRotationMatrix2D((px,py),-ang,sc); m=cv2.warpAffine(hand,M,(w,h))
    r=cov&(m<0.5)&under; rh=head_cov&(m<0.5)
    return int(r.sum()),int(rh.sum())
out={}
for ang in [-2,-1,0,1,2,3,4,5,6]:
    for sc in [0.98,1.0,1.02,1.04,1.06,1.08]:
        out[f'{ang},{sc}']=reveal(ang,sc)
json.dump(out,open(os.path.join(HERE,'../audit/手の動き_見える補完量.json'),'w'),ensure_ascii=False,indent=0)
print('角度(度,時計回り+) 拡大率 -> 見える補完(全体px, うち顔・髪px)')
for k,v in out.items(): print(k,v)
