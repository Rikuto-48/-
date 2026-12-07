# 30秒版の絵コンテ画像(カットごとに1コマ+時刻・台詞・使った原画)を作る。動画は作らない。
# 使い方:python3 storyboard30.py → ../design/絵コンテ_30秒_縦.png・絵コンテ_30秒_横.png
#        (縦は Shorts のセーフゾーンの目安を重ねた確認画像 ../design/セーフゾーン確認_30秒_縦.png も作る)
import subprocess, json, os, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
HERE=os.path.dirname(os.path.abspath(__file__)); D=os.path.join(HERE,'../design/')
FONT='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; f=lambda s:ImageFont.truetype(FONT,s,index=0)
S=json.load(open(os.path.join(HERE,'script30.json'),encoding='utf-8'))
NAME={'waka_f':'若手・困り顔','waka_q':'若手・口閉じ','oji_f':'おっちゃん・基本姿勢+口の形','oji_k':'おっちゃん・決めポーズ','two_f':'2人・笑顔'}
# カットごとに見せる時刻(カードの場面は3枚目が出た後)
PICK={'waka':2.0,'oji_kime':4.3,'oji':5.6,'react':7.3,'oji2':10.0,'cards':16.5,'give':18.9,'memo':21.8,'next':24.8,'end':28.5}
tmp=tempfile.mkdtemp()
for mode,(cw,ch,cols) in {'9x16':(360,640,5),'16x9':(640,360,3)}.items():
    L=json.load(open(os.path.join(HERE,S['layout_files'][mode])))
    cells=[]
    for sh in L['shots']:
        t=PICK[sh['id']]; p=f'{tmp}/{mode}_{t}.png'
        subprocess.run(['python3',os.path.join(HERE,'render.py'),mode,p,str(t),'--script','script30.json'],check=True,cwd=HERE)
        said=[x for x in S['lines'] if x['s']<sh['e'] and x['e']>sh['s']]
        cast='・'.join(NAME.get(c,c) for c in sh.get('cast',[])) or '人物なし(メモのアップ)'
        cells.append((sh,t,p,said,cast))
    rows=(len(cells)+cols-1)//cols; th=150
    sheet=Image.new('RGB',(cols*(cw+20)+20,rows*(ch+th+20)+90),'white'); d=ImageDraw.Draw(sheet)
    d.text((20,22),f"30秒チャンネル紹介 絵コンテ({'縦 1080×1920' if mode=='9x16' else '横 1920×1080'})— 台詞・音声は短尺01の確定版と同じ",font=f(30),fill=(29,39,51))
    for i,(sh,t,p,said,cast) in enumerate(cells):
        x=20+(i%cols)*(cw+20); y=80+(i//cols)*(ch+th+20)
        sheet.paste(Image.open(p).resize((cw,ch)),(x,y))
        d.text((x,y+ch+8),f"{i+1}. {sh['s']:.2f}〜{sh['e']:.2f}秒(絵は{t}秒)",font=f(22),fill=(214,36,40))
        d.text((x,y+ch+38),f"原画:{cast}",font=f(18),fill=(29,39,51))
        txt=' / '.join(('若手' if s['who']=='waka' else 'お')+'「'+s['txt'].replace('\n','')+'」' for s in said) or '(台詞なし)'
        lines=[txt[k:k+(18 if mode=='9x16' else 32)] for k in range(0,len(txt),18 if mode=='9x16' else 32)][:4]
        for k,r in enumerate(lines): d.text((x,y+ch+64+k*22),r,font=f(17),fill=(80,80,80))
    sheet.save(D+f"絵コンテ_30秒_{'縦' if mode=='9x16' else '横'}.png")
    if mode=='9x16':   # セーフゾーンの目安を重ねる(字幕のあるカットから4枚)
        zs=[(0,0,1080,200,(255,0,0,70)),(936,960,1080,1695,(0,90,255,70)),(0,1500,1080,1920,(255,210,0,70))]
        picks=[c for c in cells if c[3]][:3]+[cells[-1]]; out=Image.new('RGB',(4*360+50,640+70),'white'); dd=ImageDraw.Draw(out)
        dd.text((10,10),'セーフゾーンの目安(赤=上の表示 y<200、青=右の操作ボタン x>936・y960〜1695、黄=下のタイトル欄 y>1500)',font=f(20),fill=(29,39,51))
        for k,(sh,t,p,said,cast) in enumerate(picks):
            im=Image.open(p).convert('RGBA'); ov=Image.new('RGBA',im.size,(0,0,0,0)); od=ImageDraw.Draw(ov)
            for z in zs: od.rectangle(z[:4],fill=z[4])
            out.paste(Image.alpha_composite(im,ov).convert('RGB').resize((360,640)),(10+k*370,60))
        out.save(D+'セーフゾーン確認_30秒_縦.png')
print('ok')
