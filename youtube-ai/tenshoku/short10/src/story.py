# 短尺S10に連動するストーリー(Instagramストーリーズ・TikTokストーリー)の画像3枚を作る。
# 絵は、承認済みの30秒紹介(script30.json)のコマを render.py で描いたもの(字幕の無い瞬間)。新しい顔・体は描かない。
# 二択アンケートのスタンプは投稿するときにアプリで置く(画像の中に描かない)。置く場所を空けてある(y 1560〜1680 の目安。文字の下)。
# 使い方:python3 story.py → ../story/S10_ストーリー_1〜3.png
import subprocess, os, tempfile
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); SRC=os.path.normpath(os.path.join(HERE,'../../anime_v3/src')); OUT=os.path.join(HERE,'../story')
F='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; NAVY=(29,39,51); RED=(214,36,40); CREAM=(255,252,240)
FR=[  # (ファイル名, 30秒紹介の時刻, 上の文字, 小さい文字)
 ('S10_ストーリー_1_前日.png',0.0,['「3年は続けろ」って','言われたこと、ある?'],'明日、おっちゃんが答えるけぇ'),
 ('S10_ストーリー_2_当日.png',4.01,['「最低3年」って','絶対?'],'今日の動画で、ちょい待ち'),
 ('S10_ストーリー_3_翌日.png',26.72,['続けたら・離れたら','1つずつ、書けた?'],'書けた人も、まだの人も大丈夫')]
os.makedirs(OUT,exist_ok=True); tmp=tempfile.mkdtemp()
for name,t,rows,small in FR:
    p=f'{tmp}/f.png'
    subprocess.run(['python3',os.path.join(SRC,'render.py'),'9x16',p,str(t),'--script','script30.json'],cwd=SRC,check=True,stdout=subprocess.DEVNULL)
    im=Image.open(p).convert('RGB'); d=ImageDraw.Draw(im)
    f=ImageFont.truetype(F,72); fs=ImageFont.truetype(F,40)
    h=len(rows)*96+110; y0=1290   # 人物の顔にかけない(下の赤い帯の上)。上の約250px・下の約250pxはアプリの表示
    d.rounded_rectangle((60,y0,1020,y0+h),36,fill=CREAM,outline=NAVY,width=6)
    for i,r in enumerate(rows): d.text((540,y0+70+i*96),r,font=f,fill=NAVY,anchor='mm')
    d.text((540,y0+h-36),small,font=fs,fill=RED,anchor='mm')
    im.save(os.path.join(OUT,name)); print(name)
