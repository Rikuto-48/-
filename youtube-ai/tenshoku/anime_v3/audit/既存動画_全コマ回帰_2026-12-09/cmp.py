import json,os
import sys; R=(sys.argv[1] if len(sys.argv)>1 else '.')+'/'
for sc,n in [('script30',900),('script10',300),('script10_f',300)]:
    for m in ('9x16','16x9'):
        a=json.load(open(R+f'new_{sc}_{m}.json'))['コマ']; b=json.load(open(R+f'old_{sc}_{m}.json'))['コマ']
        diff=[x[0] for x,y in zip(a,b) if x!=y]
        print(f'| {sc} | {m} | {len(a)}/{n} | {len(b)}/{n} | {len(diff)} |')
