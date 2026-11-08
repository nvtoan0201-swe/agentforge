import re,json,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from csslib import blocks,split_sel
OUT=os.environ.get('OUT','./out')
os.makedirs(OUT+'/pages',exist_ok=True)
d=json.load(open(OUT+'/split.json'))
KF=set()
for rs in [d['common']]+list(d['extra'].values()):
    for p,b in rs:
        KF|=set(re.findall(r'@keyframes\s+([\w-]+)',p+' '+b))
        if p.startswith('@keyframes'): KF.add(p.split()[1])
TW={'spin','pulse','ping','bounce'}
SCOPE=['']
def pre1(s):
    s=s.strip()
    if s in('body','html'): return None
    m=re.match(r'\.af(?![\w-])',s)
    if m: return ('.af '+SCOPE[0]+s[3:]) if SCOPE[0] else s
    return '.af '+(SCOPE[0]+' ' if SCOPE[0] else '')+s
def scope(rules,kf,depth=0):
    out=[]
    for pre,body in rules:
        if pre.startswith('@keyframes'):
            nm='bd-'+pre.split()[1]
            kf.append('@keyframes %s { %s }'%(nm,body)); continue
        if pre.startswith('@media') or pre.startswith('@supports'):
            inner=scope([(p.strip(),b) for p,b in blocks(body)],kf,depth+1)
            if inner: out.append(pre+' {\n'+inner+'\n}')
            continue
        sels=[x for x in (pre1(s) for s in split_sel(pre)) if x]
        if not sels: continue
        body=re.sub(r'(animation(?:-name)?\s*:)([^;}]*)',lambda m:m.group(1)+re.sub(r'(?<![\w-])('+'|'.join(sorted(KF,key=len,reverse=True))+r')(?![\w-])',r'bd-\1',m.group(2)),body)
        out.append(', '.join(sels)+' { '+body+' }')
    return '\n'.join(out)
def build(rules,header):
    kf=[]; body=scope(rules,kf)
    return header+'\n'+'\n'.join(kf)+'\n@layer components {\n'+body+'\n}\n'
open(OUT+'/board.css','w').write(build([tuple(r) for r in d['common']],'/* Shared screen styles from the design boards (shell, cards, lists, badges, facts, fox tips).\n   Scoped under .af (set on AppLayout and auth pages). In @layer components, so Tailwind utilities still win. */'))
for b,rules in d['extra'].items():
    SCOPE[0]='.pg-'+b.lower()
    if rules: open(OUT+'/pages/%s.css'%b,'w').write(build([tuple(r) for r in rules],'/* %s screen styles, from the "%s" design board. Scoped under .af .pg-%s (set on the page). */'%(b,b,b.lower())))
print('wrote',OUT)
