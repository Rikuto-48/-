# 台本の点検(書き出しの前に実行する)。描画はしない。
# 使い方:python3 validate.py script30.json [結果.json]   → 問題があれば終了コード1
# 点検すること:
#   尺とコマ数(秒×fps が整数か)/音声ファイルの長さが尺と同じか(1コマ以内)
#   台詞:時間の順・重なり・尺の中か・口の形データがあるか/声の始まりが台詞の時間と合うか・台詞の外に声が無いか
#   カット:縦・横それぞれ、全部のコマがどれか1つのカットに入るか(すき間・重なりなし)/出す人物の原画・配置があるか
#   縦(Shorts):字幕・文字が、右の操作ボタン列・下のタイトル欄・上の表示にかからないか(short01 と同じ目安)
import json, os, sys, wave, hashlib
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__))
# Shortsの目安(1080×1920。short01/check/セーフゾーン確認.png と同じ):上 y<200、右 x>936 かつ 960<y<1695、下 y>1500
ZONES={'上の表示':(0,0,1080,200),'右の操作ボタン':(936,960,1080,1695),'下のタイトル欄':(0,1500,1080,1920)}

def load_script(path):
    S=json.load(open(path if os.path.isabs(path) else os.path.join(HERE,path),encoding='utf-8'))
    for m,f in S.get('layout_files',{}).items(): S.setdefault('layout',{})[m]=json.load(open(os.path.join(HERE,f),encoding='utf-8'))
    return S
def wav(path):
    w=wave.open(path); sr=w.getframerate(); ch=w.getnchannels()
    a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    if ch>1: a=a.reshape(-1,ch).mean(1)
    return a,sr
def inter(a,b): return not(a[2]<=b[0] or b[2]<=a[0] or a[3]<=b[1] or b[3]<=a[1])

def check(path):
    S=load_script(path); E=[]; W=[]; R={'台本':os.path.basename(path)}
    fps=S.get('fps',30); dur=S['duration']; nf=dur*fps
    R['尺']=dur; R['fps']=fps; R['コマ数']=int(round(nf))
    if abs(nf-round(nf))>1e-6: E.append(f'尺×fps が整数でない:{nf}')
    N=int(round(nf)); T=[i/fps for i in range(N)]
    # 音声
    AU={'voice':'../audio/voice10.wav','mix':'../audio/mix10.wav',**S.get('audio',{})}; R['音声']={}
    voice=None
    for k,p in AU.items():
        fp=os.path.normpath(os.path.join(HERE,p))
        if not os.path.exists(fp): E.append(f'音声ファイルが無い:{p}'); continue
        a,sr=wav(fp); L=len(a)/sr
        R['音声'][k]={'ファイル':p,'長さ(秒)':round(L,4),'sha256':hashlib.sha256(open(fp,'rb').read()).hexdigest()}
        if abs(L-dur)>1/fps: E.append(f'音声の長さが尺と違う:{k} {L:.3f}秒 / 尺 {dur}秒')
        if k=='voice': voice=(a,sr)
    # 台詞
    VIS=json.load(open(os.path.join(HERE,'../../anime/src/visemes.json')))
    lines=S['lines']; prev=-1
    for x in lines:
        if x['s']<prev: E.append(f"台詞の順番・重なり:{x['id']}")
        prev=x['e']
        if not(0<=x['s']<x['e']<=dur): E.append(f"台詞が尺の外:{x['id']}")
        if x['e']+0.08>dur: W.append(f"字幕の消える時刻が尺の最後に近い:{x['id']}")
        if x['id'] not in VIS: E.append(f"口の形データが無い:{x['id']}")
        if x['who'] not in ('oji','waka'): E.append(f"話し手が不明:{x['id']} {x['who']}")
        if not x.get('txt'): E.append(f"字幕の文が無い:{x['id']}")
    # 声と台詞の時間の照合(20ミリ秒ごとの音量)
    if voice:
        a,sr=voice; hop=int(sr*0.02); rms=np.array([np.sqrt((a[i:i+hop]**2).mean()) for i in range(0,len(a)-hop,hop)])
        th=max(0.02*rms.max(),1e-4); on=rms>th; tt=np.arange(len(rms))*0.02
        R['声と台詞の照合']=[]
        for x in lines:
            m=(tt>=x['s']-0.1)&(tt<=x['e']+0.1)&on
            if not m.any(): E.append(f"台詞の時間に声が無い:{x['id']}"); continue
            s0=tt[m][0]; e0=tt[m][-1]+0.02
            R['声と台詞の照合'].append({'台詞':x['id'],'台本の時間':[x['s'],x['e']],'声のある時間':[round(s0,2),round(e0,2)]})
            if abs(s0-x['s'])>0.12 or abs(e0-x['e'])>0.15: W.append(f"声の始まり・終わりが台詞の時間と0.1秒以上ずれる:{x['id']} 台本{x['s']}〜{x['e']} 声{s0:.2f}〜{e0:.2f}")
        inside=np.zeros(len(tt),bool)
        for x in lines: inside|=(tt>=x['s']-0.15)&(tt<=x['e']+0.15)
        out=on&~inside
        if out.sum()>2: E.append(f"台詞の時間の外に声がある:{[round(float(v),2) for v in tt[out][:5]]}…")
        R['台詞の外の声(20msの数)']=int(out.sum())
    # カットと人物
    RIG=json.load(open(os.path.join(HERE,'rig.json'),encoding='utf-8'))['chars']; P=os.path.join(HERE,'../parts/')
    R['カット']={}
    for mode,L in S['layout'].items():
        sh=L['shots']; R['カット'][mode]=len(sh)
        for i in range(1,len(sh)):
            if abs(sh[i]['s']-sh[i-1]['e'])>1e-6: E.append(f"{mode}:カットのすき間・重なり {sh[i-1]['id']}→{sh[i]['id']}")
        miss=[k for k,t in enumerate(T) if not any(x['s']<=t<x['e'] for x in sh)]
        if miss: E.append(f"{mode}:どのカットにも入らないコマ {len(miss)}個(最初 {miss[0]})")
        many=[k for k,t in enumerate(T) if sum(x['s']<=t<x['e'] for x in sh)>1]
        if many: E.append(f"{mode}:2つ以上のカットに入るコマ {len(many)}個")
        for x in sh:
            for n in x.get('cast',L['order']):
                if n not in RIG: E.append(f'{mode}:原画の設定が無い {n}')
                elif not os.path.exists(P+f'{n}_body.png'): E.append(f'{mode}:部品が無い(segment.pyを実行) {n}')
                if n not in L['place']: E.append(f'{mode}:配置が無い {n}')
                if n not in S['acting']: E.append(f'{mode}:演技の設定が無い {n}')
        ids={x['id'] for x in sh}
        for k in ('bang','logo'):
            for ev in S['effects'].get(k,[]):
                if ev[2] not in ids: W.append(f'{mode}:{k} のカット {ev[2]} が無い')
        for o in S.get('overlays',[]):
            if o['id'] not in L.get('ov',{}): W.append(f"{mode}:重ねる絵 {o['id']} の位置が無い(この向きでは出さない)")
    # 縦のセーフゾーン(字幕・文字の四角)
    if '9x16' in S['layout']:
        L=S['layout']['9x16']; boxes=[]
        for x in lines:
            rows=x['txt'].split('\n'); h=len(rows)*68+44; bw=840
            cx,cy=L['sub'][0],L['sub'][1]-10; ih=h+60; iw=bw+20
            x0=cx-iw/2; y0=cy-ih/2
            boxes.append((f"字幕 {x['id']}",(x0+10,y0+12,x0+10+bw,y0+40+h)))
        import overlays
        for o in S.get('overlays',[]):
            p=L.get('ov',{}).get(o['id'])
            if not p or o['type']=='panel': continue
            if o['type']=='text': im=overlays.text(o['rows'],o.get('fs',64),tuple(o.get('fill',overlays.WHITE)),tuple(o.get('stroke',overlays.NAVY)),o.get('sw',8),tuple(o['box']) if o.get('box') else None)
            elif o['type']=='cards': im=overlays.card('①','x','check',True);
            elif o['type']=='memo': im=overlays.memo(o,0)
            elif o['type']=='next': im=overlays.nextcard(o)
            h,w=im.shape[:2]; sc=p[2]
            if o['type']=='cards':
                vert=len(p)>3 and p[3]=='v'; gap=p[4] if len(p)>4 else 330
                for i in range(len(o['items'])):
                    cx=p[0]+(0 if vert else (i-1)*gap)*1; cy=p[1]+((i-1)*gap if vert else 0)
                    boxes.append((f"{o['id']}{i+1}",(cx-w*sc/2,cy-h*sc/2,cx+w*sc/2,cy+h*sc/2)))
            else: boxes.append((o['id'],(p[0]-w*sc/2,p[1]-h*sc/2,p[0]+w*sc/2,p[1]+h*sc/2)))
        if 'logo' in L:
            boxes.append(('ロゴ',(L['logo'][0]-410,L['logo'][1]-50,L['logo'][0]+410,L['logo'][1]+L['logo'][2]+90)))
        R['セーフゾーン(縦)']=[]
        for name,b in boxes:
            hit=[z for z,zb in ZONES.items() if inter(b,zb)]
            R['セーフゾーン(縦)'].append({'もの':name,'四角':[int(v) for v in b],'かかる場所':hit})
            if hit and name.startswith('字幕'): E.append(f'字幕がShortsの表示にかかる:{name} {hit}')
            elif hit: W.append(f'文字がShortsの表示にかかる:{name} {hit}')
    R['エラー']=E; R['注意']=W; R['合格']=not E
    return R

if __name__=='__main__':
    R=check(sys.argv[1])
    if len(sys.argv)>2: json.dump(R,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(json.dumps({k:R[k] for k in ('台本','尺','コマ数','カット','エラー','注意','合格')},ensure_ascii=False,indent=1))
    sys.exit(0 if R['合格'] else 1)
