import os
import re,sys
P=os.environ.get('BOARDS','../../docs/analysis-and-design/ui-design/boards/')
def getcss(f):
    s=open(P+f).read(); h=s[:s.find('</helmet>')]
    return '\n'.join(re.findall(r'<style>(.*?)</style>',h,re.S))
def strip_comments(c): return re.sub(r'/\*.*?\*/','',c,flags=re.S)
def blocks(c):
    # yield (prelude, body) top-level
    i=0;n=len(c);out=[]
    while i<n:
        j=c.find('{',i)
        if j<0: break
        pre=c[i:j].strip()
        d=1;k=j+1
        while d and k<n:
            if c[k]=='{': d+=1
            elif c[k]=='}': d-=1
            k+=1
        out.append((pre,c[j+1:k-1])); i=k
    return out
ROOT='.af-landing'
def pref(sel):
    res=[]
    for s in split_sel(sel):
        s=s.strip()
        if not s: continue
        if s in ('body','html'): return None
        if s.startswith('.scrolly'): res.append(ROOT+'.scrolly'+s[len('.scrolly'):]); continue
        res.append(ROOT+' '+s)
    return ','.join(res) if res else None
def split_sel(sel):
    parts=[];d=0;cur=''
    for ch in sel:
        if ch in '([': d+=1
        if ch in ')]': d-=1
        if ch==',' and d==0: parts.append(cur);cur=''
        else: cur+=ch
    parts.append(cur); return parts
def conv(c,kp,names):
    out=[];kf=[]
    for pre,body in blocks(c):
        if pre.startswith('@keyframes'):
            nm=pre.split()[1]; kf.append('@keyframes %s%s{%s}'%(kp,nm,body))
        elif pre.startswith('@media') or pre.startswith('@supports'):
            inner,k2=conv(body,kp,names); kf+=k2
            if inner.strip(): out.append(pre+'{'+inner+'}')
        else:
            p=pref(pre)
            if p: out.append(p+'{'+renanim(body,kp,names)+'}')
    return '\n'.join(out),kf
def renanim(body,kp,names):
    def fix(m):
        v=m.group(2)
        v=re.sub(r'(?<![\w-])('+'|'.join(map(re.escape,sorted(names,key=len,reverse=True)))+r')(?![\w-])',lambda x:kp+x.group(1),v)
        return m.group(1)+v
    return re.sub(r'(animation(?:-name)?\s*:)([^;}]*)',fix,body)
