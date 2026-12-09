# 台本の点検(描画を始める前に実行する)。描画はしない。
# 使い方:python3 validate.py script30.json [結果.json]   → 問題があれば終了コード1
# どんな誤りでも、プログラムが途中で例外で止まらず、「どこが・なぜ」違うかをエラーの一覧で返す。
# 点検すること:
#   A 台本の形:必須の項目/尺>0・fps>0・尺×fpsが整数/台詞IDの重複/話し手/知らない演出・重ねる絵の種類
#   B 音声:ファイルがある/WAV(16bit PCM)/長さ=尺(1コマ以内)/sha256が台本の指定と同じ/承認済みの音声の一覧(approved_audio.json)にある
#   C 台詞・字幕:時間の順・重なり・尺の中/口の形データ/声の始まり・終わりが台詞の時間と合う/台詞の外に声が無い
#   D カット:縦横それぞれ、必須のレイアウト項目/全コマがちょうど1つのカット/カットの開始<終了/人物の原画・部品・配置・演技
#   E 演出・重ねる絵の時刻:尺の中・開始<終了/指定したカットがある
#   F 縦(Shorts):字幕・文字の四角が、上の表示・右の操作ボタン・下のタイトル欄にかからない(字幕はエラー、ほかは注意)
import json, os, sys, wave, hashlib, traceback
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.normpath(os.path.join(HERE,'../..'))
ZONES={'上の表示':(0,0,1080,200),'右の操作ボタン':(936,960,1080,1695),'下のタイトル欄':(0,1500,1080,1920)}
EFFECTS={'flash','bang','namecard','logo'}                        # render.py が描ける演出
OVERLAYS={'text','cards','memo','next','panel'}                    # overlays.py が描ける重ねる絵
LAYOUT_KEYS=['size','order','place','shots','band','sub','namecard','bang','logo','leaves']
SHOT_KEYS=['id','s','e','z0','z1','c','to']

class ScriptError(Exception): pass
def load_script(path):
    p=path if os.path.isabs(path) else os.path.join(HERE,path)
    if not os.path.exists(p): raise ScriptError(f'台本ファイルが無い:{path}')
    try: S=json.load(open(p,encoding='utf-8'))
    except ValueError as e: raise ScriptError(f'台本がJSONとして読めない:{path}({e})')
    for m,f in S.get('layout_files',{}).items():
        fp=os.path.join(HERE,f)
        if not os.path.exists(fp): raise ScriptError(f'レイアウトのファイルが無い:{m} {f}')
        try: S.setdefault('layout',{})[m]=json.load(open(fp,encoding='utf-8'))
        except ValueError as e: raise ScriptError(f'レイアウトがJSONとして読めない:{f}({e})')
    return S
def wav(path):
    w=wave.open(path); sr=w.getframerate(); ch=w.getnchannels(); sw=w.getsampwidth()
    if sw!=2: raise ScriptError(f'WAVが16bitでない({sw*8}bit)')
    a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
    if ch>1: a=a.reshape(-1,ch).mean(1)
    return a,sr,ch
def inter(a,b): return not(a[2]<=b[0] or b[2]<=a[0] or a[3]<=b[1] or b[3]<=a[1])
def num(x): return isinstance(x,(int,float)) and not isinstance(x,bool) and np.isfinite(x)

def check(path):
    E=[]; W=[]; R={'台本':os.path.basename(str(path)),'コマ数':0}
    def fin():
        R['エラー']=E; R['注意']=W; R['合格']=not E; return R
    def section(name,fn):
        try: fn()
        except ScriptError as e: E.append(f'{name}:{e}')
        except Exception as e: E.append(f'{name}:台本の形が想定と違う({type(e).__name__}: {e})')
    try: S=load_script(path)
    except ScriptError as e: E.append(str(e)); return fin()
    except Exception as e: E.append(f'台本を読めない({type(e).__name__}: {e})'); return fin()
    st={}
    # A 台本の形
    def A():
        for k in ('duration','lines','acting','effects','layout'):
            if k not in S: E.append(f'必須の項目が無い:{k}')
        fps=S.get('fps',30); dur=S.get('duration')
        if not num(fps) or fps<=0: E.append(f'fps が0以下か数でない:{fps!r}'); return
        if not num(dur) or dur<=0: E.append(f'尺(duration)が0以下か数でない:{dur!r}'); return
        nf=dur*fps
        if abs(nf-round(nf))>1e-6: E.append(f'尺×fps が整数でない:{nf}'); return
        st['fps']=fps; st['dur']=dur; st['N']=int(round(nf)); R['尺']=dur; R['fps']=fps; R['コマ数']=st['N']
        ids=[x.get('id') for x in S.get('lines',[])]
        d=sorted({i for i in ids if ids.count(i)>1})
        if d: E.append(f'台詞IDが重複している:{d}')
        for k in S.get('effects',{}):
            if k not in EFFECTS: E.append(f'知らない演出の種類:{k}(使えるのは {sorted(EFFECTS)})')
        for o in S.get('overlays',[]):
            if o.get('type') not in OVERLAYS: E.append(f"知らない重ねる絵の種類:{o.get('id')} {o.get('type')!r}(使えるのは {sorted(OVERLAYS)})")
        oid=[o.get('id') for o in S.get('overlays',[])]; d=sorted({i for i in oid if oid.count(i)>1})
        if d: E.append(f'重ねる絵のIDが重複している:{d}')
        need=S.get('modes',['9x16','16x9'])
        for m in need:
            if m not in S.get('layout',{}): E.append(f'必須のレイアウトが無い:{m}')
    section('台本の形',A)
    if 'N' not in st: return fin()
    fps,dur,N=st['fps'],st['dur'],st['N']; T=[i/fps for i in range(N)]
    # B 音声
    voice=[None]
    def B():
        AU={'voice':'../audio/voice10.wav','mix':'../audio/mix10.wav',**S.get('audio',{})}; R['音声']={}
        decl=S.get('audio_sha256',{})
        ap=json.load(open(os.path.join(HERE,'approved_audio.json'),encoding='utf-8'))['音声']; ok={x['sha256']:x['ファイル'] for x in ap}
        for k in ('voice','mix'):
            fp=os.path.normpath(os.path.join(HERE,AU[k]))
            if not os.path.exists(fp): E.append(f'音声ファイルが無い:{k} {AU[k]}'); continue
            h=hashlib.sha256(open(fp,'rb').read()).hexdigest()
            try: a,sr,ch=wav(fp)
            except ScriptError as e: E.append(f'音声 {k}:{e}'); continue
            except Exception as e: E.append(f'音声 {k}:WAVとして読めない({type(e).__name__}: {e})'); continue
            L=len(a)/sr
            R['音声'][k]={'ファイル':os.path.relpath(fp,ROOT),'長さ(秒)':round(L,4),'サンプリング':sr,'チャンネル':ch,'sha256':h,'承認済み':h in ok}
            if k in decl and decl[k]!=h: E.append(f'音声のSHA-256が台本の指定と違う:{k} 指定 {decl[k][:12]}… / 実際 {h[:12]}…')
            if h not in ok: E.append(f'承認済みの音声と違うWAV:{k} {os.path.relpath(fp,ROOT)}(sha256 {h[:12]}… は approved_audio.json に無い)')
            elif ok[h]!=os.path.relpath(fp,ROOT): W.append(f'音声 {k} は承認済みの {ok[h]} と同じ中身の別ファイル')
            if abs(L-dur)>1/fps: E.append(f'音声の長さが尺と違う:{k} {L:.3f}秒 / 尺 {dur}秒')
            if k=='voice': voice[0]=(a,sr)
    section('音声',B)
    # C 台詞・字幕
    lines=[x for x in S.get('lines',[]) if isinstance(x,dict)]
    def C():
        vp=S.get('visemes','../../anime/src/visemes.json')
        if not os.path.exists(os.path.join(HERE,vp)): raise ScriptError(f'口の形データのファイルが無い:{vp}')
        VIS=json.load(open(os.path.join(HERE,vp)))
        prev=-1
        for x in lines:
            i=x.get('id'); s,e=x.get('s'),x.get('e')
            if not num(s) or not num(e): E.append(f'台詞の時間が数でない:{i}'); continue
            if s>=e: E.append(f'台詞の開始が終了より後:{i} {s}〜{e}')
            if s<prev: E.append(f'台詞の順番・重なり:{i}(前の台詞の終わり {prev} より前に始まる)')
            prev=max(prev,e)
            if not(0<=s and e<=dur): E.append(f'台詞が尺の外:{i} {s}〜{e}')
            if e+0.08>dur: W.append(f'字幕の消える時刻が尺の最後に近い:{i}')
            if i not in VIS: E.append(f'口の形データが無い:{i}')
            if x.get('who') not in ('oji','waka'): E.append(f"話し手が不明:{i} {x.get('who')!r}")
            if not x.get('txt'): E.append(f'字幕の文が無い:{i}')
        if voice[0]:
            a,sr=voice[0]; hop=int(sr*0.02); rms=np.array([np.sqrt((a[k:k+hop]**2).mean()) for k in range(0,len(a)-hop,hop)])
            th=max(0.02*rms.max(),1e-4); on=rms>th; tt=np.arange(len(rms))*0.02; R['声と台詞の照合']=[]
            for x in lines:
                if not(num(x.get('s')) and num(x.get('e'))): continue
                m=(tt>=x['s']-0.1)&(tt<=x['e']+0.1)&on
                if not m.any(): E.append(f"台詞の時間に声が無い:{x.get('id')} {x['s']}〜{x['e']}"); continue
                s0=float(tt[m][0]); e0=float(tt[m][-1]+0.02)
                R['声と台詞の照合'].append({'台詞':x.get('id'),'台本の時間':[x['s'],x['e']],'声のある時間':[round(s0,2),round(e0,2)]})
                if abs(s0-x['s'])>0.12 or abs(e0-x['e'])>0.15: W.append(f"声の始まり・終わりが台詞の時間と0.1秒以上ずれる:{x.get('id')}")
            inside=np.zeros(len(tt),bool)
            for x in lines:
                if num(x.get('s')) and num(x.get('e')): inside|=(tt>=x['s']-0.15)&(tt<=x['e']+0.15)
            out=on&~inside; R['台詞の外の声(20msの数)']=int(out.sum())
            if out.sum()>2: E.append(f"台詞の時間の外に声がある:{[round(float(v),2) for v in tt[out][:5]]}…(字幕・台詞の時間と音声が合っていない)")
    section('台詞・字幕',C)
    # D カット
    def D():
        RIG=json.load(open(os.path.join(HERE,'rig.json'),encoding='utf-8'))['chars']; P=os.path.join(HERE,'../parts/'); R['カット']={}
        for mode,L in S['layout'].items():
            miss=[k for k in LAYOUT_KEYS if k not in L]
            if miss: E.append(f'{mode}:必須のレイアウト項目が無い {miss}'); continue
            sh=L['shots']; R['カット'][mode]=len(sh); ids=[x.get('id') for x in sh]
            d=sorted({i for i in ids if ids.count(i)>1})
            if d: E.append(f'{mode}:カットIDが重複している {d}')
            for x in sh:
                mk=[k for k in SHOT_KEYS if k not in x]
                if mk: E.append(f"{mode}:カット {x.get('id')} に必須の項目が無い {mk}"); continue
                if x['s']>=x['e']: E.append(f"{mode}:カット {x['id']} の開始 {x['s']} が終了 {x['e']} 以後")
            if any(k for x in sh for k in SHOT_KEYS if k not in x): continue
            for i in range(1,len(sh)):
                if abs(sh[i]['s']-sh[i-1]['e'])>1e-6: E.append(f"{mode}:カットのすき間・重なり {sh[i-1]['id']}({sh[i-1]['e']})→{sh[i]['id']}({sh[i]['s']})")
            none=[k for k,t in enumerate(T) if not any(x['s']<=t<x['e'] for x in sh)]
            if none: E.append(f"{mode}:どのカットにも入らないコマ {len(none)}個(最初 {none[0]}番 = {none[0]/fps:.3f}秒)")
            many=[k for k,t in enumerate(T) if sum(x['s']<=t<x['e'] for x in sh)>1]
            if many: E.append(f'{mode}:2つ以上のカットに入るコマ {len(many)}個(最初 {many[0]}番)')
            for x in sh:
                for n in x.get('cast',L['order']):
                    if n not in RIG: E.append(f"{mode}:カット {x['id']} の人物 {n} の原画の設定が rig.json に無い"); continue
                    if not os.path.exists(P+f'{n}_body.png'): E.append(f'{mode}:人物 {n} の部品が無い(segment.py を実行)')
                    if n not in L['place']: E.append(f'{mode}:人物 {n} の配置が無い')
                    if n not in S['acting']: E.append(f'{mode}:人物 {n} の演技の設定が無い')
            st[mode]=set(ids)
    section('カット',D)
    # E 演出・重ねる絵の時刻
    def Ef():
        def tcheck(name,s,e):
            if not(num(s) and num(e)): E.append(f'{name}:時刻が数でない'); return
            if s>=e: E.append(f'{name}:開始 {s} が終了 {e} 以後')
            if s<0 or e>dur+1/fps: E.append(f'{name}:時刻 {s}〜{e} が尺の外')
        ef=S.get('effects',{})
        for t in ef.get('flash',[]):
            if not num(t) or not(0<=t<dur): E.append(f'演出 flash の時刻が尺の外か数でない:{t}')
        for k in ('bang','namecard','logo'):
            for ev in ef.get(k,[]):
                tcheck(f'演出 {k}',ev[0],ev[1])
                if k in ('bang','logo'):
                    for mode in S['layout']:
                        if mode in st and ev[2] not in st[mode]: E.append(f'演出 {k}:カット {ev[2]} が {mode} に無い')
        for o in S.get('overlays',[]):
            tcheck(f"重ねる絵 {o.get('id')}",o.get('s'),o.get('e'))
            for mode in S['layout']:
                if mode in st:
                    for sid in o.get('shot',[]):
                        if sid not in st[mode]: E.append(f"重ねる絵 {o.get('id')}:カット {sid} が {mode} に無い")
                    if o.get('id') not in S['layout'][mode].get('ov',{}): W.append(f"{mode}:重ねる絵 {o.get('id')} の位置が無い(この向きでは出さない)")
            if o.get('type')=='cards':
                for it in o.get('items',[]):
                    if not num(it.get('t')) or not(o['s']<=it['t']<=o['e']): E.append(f"重ねる絵 {o.get('id')}:カードの出る時刻 {it.get('t')} がその絵の時間の外")
    section('演出の時刻',Ef)
    # F 縦のセーフゾーン
    def F():
        if '9x16' not in S['layout'] or 'sub' not in S['layout']['9x16']: return
        L=S['layout']['9x16']; boxes=[]
        for x in lines:
            rows=str(x.get('txt','')).split('\n'); h=len(rows)*68+44; bw=840
            cx,cy=L['sub'][0],L['sub'][1]-10; ih=h+60; iw=bw+20; x0=cx-iw/2; y0=cy-ih/2
            boxes.append((f"字幕 {x.get('id')}",(x0+10,y0+12,x0+10+bw,y0+40+h)))
        import overlays
        for o in S.get('overlays',[]):
            p=L.get('ov',{}).get(o.get('id'))
            if not p or o.get('type') not in OVERLAYS or o['type']=='panel': continue
            if o['type']=='text': im=overlays.text(o['rows'],o.get('fs',64),tuple(o.get('fill',overlays.WHITE)),tuple(o.get('stroke',overlays.NAVY)),o.get('sw',8),tuple(o['box']) if o.get('box') else None)
            elif o['type']=='cards': im=overlays.card('①','x','check',True)
            elif o['type']=='memo': im=overlays.memo(o,0)
            else: im=overlays.nextcard(o)
            h,w=im.shape[:2]; sc=p[2]
            if o['type']=='cards':
                vert=len(p)>3 and p[3]=='v'; gap=p[4] if len(p)>4 else 330
                for i in range(len(o['items'])):
                    cx=p[0]+(0 if vert else (i-1)*gap); cy=p[1]+((i-1)*gap if vert else 0)
                    boxes.append((f"{o['id']}{i+1}",(cx-w*sc/2,cy-h*sc/2,cx+w*sc/2,cy+h*sc/2)))
            else: boxes.append((o['id'],(p[0]-w*sc/2,p[1]-h*sc/2,p[0]+w*sc/2,p[1]+h*sc/2)))
        boxes.append(('ロゴ',(L['logo'][0]-410,L['logo'][1]-50,L['logo'][0]+410,L['logo'][1]+L['logo'][2]+90)))
        R['セーフゾーン(縦)']=[]
        for name,b in boxes:
            hit=[z for z,zb in ZONES.items() if inter(b,zb)]
            R['セーフゾーン(縦)'].append({'もの':name,'四角':[int(v) for v in b],'かかる場所':hit})
            if hit and name.startswith('字幕'): E.append(f'字幕がShortsの表示にかかる:{name} {hit}')
            elif hit: W.append(f'文字がShortsの表示にかかる:{name} {hit}')
    section('セーフゾーン',F)
    return fin()

if __name__=='__main__':
    R=check(sys.argv[1])
    if len(sys.argv)>2: json.dump(R,open(sys.argv[2],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
    print(json.dumps({k:R.get(k) for k in ('台本','尺','コマ数','カット','エラー','注意','合格')},ensure_ascii=False,indent=1))
    sys.exit(0 if R['合格'] else 1)
