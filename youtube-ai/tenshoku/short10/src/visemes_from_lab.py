# 短尺S10の口の形データを作る(anime/src/visemes_from_lab.py と同じ処理。入力:src/timeline.json と lab/、出力:visemes.json)
import re,json
import os; os.chdir(os.path.dirname(os.path.abspath(__file__))+'/..'); TL=json.load(open('src/timeline.json'))
out={}
for L in TL['lines']:
    txt=open(f'lab/{L["id"]}.lab',encoding='utf-8').read()
    ph=[]
    for m in re.finditer(r'(\d+) (\d+) \S+?\^\S+?-(\S+?)\+',txt.split('[Output label]')[1]):
        ph.append((int(m.group(1))/1e7,int(m.group(2))/1e7,m.group(3)))
    core=[p for p in ph if p[2] not in('sil',)]
    a,b=core[0][0],core[-1][1]
    k=(L['e']-L['s'])/(b-a)
    seq=[]
    for s,e,p in core:
        v=p if p in 'aiueo' else ('o' if p=='O' else ('a' if p=='A' else ('i' if p=='I' else ('u' if p=='U' else ('e' if p=='E' else '_')))))
        if v=='_': v='c'
        if p in ('N','pau','cl'): v='_'
        if p in ('m','b','p','my','by','py'): v='m'
        seq.append([round(L['s']+(s-a)*k,3),round(L['s']+(e-a)*k,3),v])
    out[L['id']]=seq
json.dump(out,open('visemes.json','w'))
print({k:len(v) for k,v in out.items()})
