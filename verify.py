"""Offline verifier for saved results or freshly parsed samples. Python 3.10+."""
import collections, hashlib, json, re, sys
from pathlib import Path
root=Path(__file__).resolve().parent/'evidence'
def load(p):
    return json.loads(p.read_text('utf-8-sig'))
def normalized(t):
    return re.sub(r'(?<=\d) +(?=\d)','\x1f',t).replace(' ','')
def norm(v):
    if isinstance(v,str):return normalized(v)
    if isinstance(v,list):return [norm(x) for x in v]
    return v
def require(ok,msg):
    if not ok:raise ValueError(msg)
source=Path(sys.argv[1]) if len(sys.argv)>1 else root/'原始结果'
meta=load(root/'样例来源.json')
for x in meta:
    require(hashlib.sha256((root/x['path']).read_bytes()).hexdigest()==x['sha256'],x['name'])
total=collections.Counter()
for f in sorted((root/'标准结果').glob('*.json')):
    name=f.stem
    gold=load(f)['items']
    result=load(source/f.name)
    actual=result['items']
    ids={a['id']:a for a in actual}
    require(len(ids)==len(actual),name+' duplicate ID')
    expected={g['id'] for g in gold}
    c=collections.Counter(files=1,items=len(actual),missing=len(expected-ids.keys()),extra=len(ids.keys()-expected),alerts=len(result['unparsed']))
    for e in result['unparsed']:
        require(e['file']==name and e.get('location') and e.get('reason'),name+' issue location')
    for r in actual:
        require({'quote','source','type','status','content'}<=r.keys(),r['id'])
        s=r['source']
        require(s['file']==name and (s.get('page') or s.get('layer')),r['id'])
        require(r['type'] in ('text','table','layer_info') and r['status'] in ('confirmed','needs_review'),r['id'])
        c[r['status']]+=1
        if r['type']=='table':
            m=r['content']
            require(m and all(isinstance(row,list) and len(row)==len(m[0]) for row in m),r['id'])
            c['tables']+=1
            c['symbols']+=len(s.get('symbol_images',[]))
    for g in gold:
        r=ids.get(g['id'])
        if not r:continue
        loc=all(g['source'].get(k)==r['source'].get(k) for k in ('file','page','layer','bbox','xy','xyz','handle','offset','symbol_images'))
        content=all(norm(r[k])==norm(g[k]) for k in ('quote','content','type'))
        if not loc or not content:
            c['wrong_'+r['status']]+=1
            print('difference',r['id'])
        elif g['quote']!=r['quote']:c['spacing']+=1
        if g['source'].get('input_limit'):c['clipped']+=1
    print(name,c['items'],c['needs_review'],c['alerts'])
    total.update(c)
print(json.dumps(dict(sorted(total.items())),indent=2))
print('needs_review %.2f%%'%(100*total['needs_review']/max(total['items'],1)))
for k in ['missing','extra','wrong_confirmed','wrong_needs_review']:print(k,total[k])
require(total['files']==20 and not any(total[k] for k in ('missing','extra','wrong_confirmed','wrong_needs_review')),'See differences above')
print('PASS against the supplied reference only. Inspect original drawings independently for omissions.')
