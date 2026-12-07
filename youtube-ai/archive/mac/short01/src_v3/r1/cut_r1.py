# R-1(Editsの書き出し画面)の切り出し。元の録画(画面収録_2026-12-07_7.50.15.mov、2880x1800)はリポジトリに入れていない
# 使い方: python3 cut_r1.py 元の録画.mov  → out/000.png〜071.png(960x521)を作り、19.2〜21.6秒の枠(x60,y490)に重ねる
# 中の動画(他人のYouTube動画の画面)はぼかす
import sys,subprocess,os
from PIL import Image, ImageFilter
F=sys.argv[1]; os.makedirs('raw',exist_ok=True); os.makedirs('out',exist_ok=True)
segs=[(3.2,1.0,24,(900,0,2300,760),[(950,110,1470,1010)]),   # ①画質表示(2K・60fps)
      (6.9,1.0,15,(1700,0,2880,640),[]),                      # ②エクスポートを押す
      (8.2,20.6,33,(760,300,2120,1040),[(1195,470,1695,1330)])]# ③進捗(4%→99%を約19倍速)
n=0
for t0,dur,cnt,crop,blurs in segs:
  for k in range(cnt):
    t=t0+dur*k/(cnt-1); p=f'raw/{n:03d}.png'
    subprocess.run(['ffmpeg','-loglevel','error','-y','-ss',f'{t:.3f}','-i',F,'-frames:v','1',p],check=True)
    im=Image.open(p).convert('RGB')
    for b in blurs: im.paste(im.crop(b).filter(ImageFilter.GaussianBlur(28)),b[:2])
    im.crop(crop).resize((960,521),Image.LANCZOS).save(f'out/{n:03d}.png'); n+=1
