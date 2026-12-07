# 比較画像の共通部品(見出し付け・横並べ・縦並べ)
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def font(n): return ImageFont.truetype(F,n,index=0)
def label(img,txt,fs=30,h=56):
    im=Image.new('RGB',(img.shape[1],img.shape[0]+h),(255,255,255)); im.paste(Image.fromarray(cv2.cvtColor(img,cv2.COLOR_BGR2RGB)),(0,h))
    ImageDraw.Draw(im).text((10,10),txt,font=font(fs),fill=(30,30,30)); return cv2.cvtColor(np.asarray(im),cv2.COLOR_RGB2BGR)
def pad_h(ims,gap=16):
    H=max(i.shape[0] for i in ims); out=[]
    for i in ims: out+= [np.vstack([i,np.full((H-i.shape[0],i.shape[1],3),255,np.uint8)]),np.full((H,gap,3),255,np.uint8)]
    return np.hstack(out[:-1])
def pad_v(ims,gap=16):
    W=max(i.shape[1] for i in ims); out=[]
    for i in ims: out+= [np.hstack([i,np.full((i.shape[0],W-i.shape[1],3),255,np.uint8)]),np.full((gap,W,3),255,np.uint8)]
    return np.vstack(out[:-1])

