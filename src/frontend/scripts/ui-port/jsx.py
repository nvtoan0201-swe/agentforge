import os
import re,sys,json
from html.parser import HTMLParser
P=os.environ.get('BOARDS','../../docs/analysis-and-design/ui-design/boards/')
VOID={'img','br','input','hr','meta','link','path','rect','stop','circle','line','polyline','polygon','ellipse'}
ATTR={'class':'className','for':'htmlFor','tabindex':'tabIndex','viewbox':'viewBox','preserveaspectratio':'preserveAspectRatio','onclick':'onClick'}
def camel(a):
    if a.startswith('aria-') or a.startswith('data-'): return a
    if a in ATTR: return ATTR[a]
    return re.sub(r'-([a-z])',lambda m:m.group(1).upper(),a)
LOOPVARS=set()
def ex(name):
    name=name.strip()
    if name.split('.')[0] in LOOPVARS: return name
    return 'v.'+name
def textconv(t):
    out=[];i=0
    for m in re.finditer(r'\{\{\s*([\w.]+)\s*\}\}',t):
        out.append(esc(t[i:m.start()])); out.append('{'+ex(m.group(1))+'}'); i=m.end()
    out.append(esc(t[i:])); return ''.join(out)
def esc(s): return s.replace('{','&#123;').replace('}','&#125;')
def stylelit(s):
    d={}
    for decl in s.split(';'):
        if ':' not in decl: continue
        k,v=decl.split(':',1);k=k.strip();v=v.strip()
        if not k: continue
        key=k if k.startswith('--') else re.sub(r'-([a-z])',lambda m:m.group(1).upper(),k)
        d[key]=v
    return 'style={'+json.dumps(d)+(' as CSSProperties' if any(k.startswith('--') for k in d) else '')+'}'
def attrconv(k,v):
    if k.startswith('hint-'): return None
    if v is None: return camel(k)
    holes=re.findall(r'\{\{\s*([\w.]+)\s*\}\}',v)
    if k=='style':
        if holes: return 'style={css('+ex(holes[0])+')}'
        return stylelit(v)
    if holes:
        if re.fullmatch(r'\s*\{\{\s*[\w.]+\s*\}\}\s*',v): return camel(k)+'={'+ex(holes[0])+'}'
        tpl=re.sub(r'\{\{\s*([\w.]+)\s*\}\}',lambda m:'${'+ex(m.group(1))+'}',v)
        return camel(k)+'={`'+tpl+'`}'
    return camel(k)+'='+json.dumps(v)
class C(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=False); s.o=[]
    def handle_starttag(s,tag,attrs):
        if tag=='sc-if':
            v=dict(attrs)['value']; s.o.append('{'+ex(re.search(r'\{\{\s*([\w.]+)',v).group(1))+' && (<>'); return
        if tag=='sc-for':
            a=dict(attrs); lst=re.search(r'\{\{\s*([\w.]+)',a['list']).group(1); LOOPVARS.add(a['as'])
            s.o.append('{'+ex(lst)+'.map(('+a['as']+') => (<Fragment key={'+a['as']+'.name}>'); return
        if tag=='dc-import':
            s.o.append('<'+dict(attrs)['name']+'Slot />'); return
        at=[x for x in (attrconv(k,v) for k,v in attrs) if x]
        s.o.append('<'+tag+(' '+' '.join(at) if at else '')+(' />' if tag in VOID else '>'))
    def handle_startendtag(s,tag,attrs):
        s.handle_starttag(tag,attrs)
        if tag not in VOID and tag not in('sc-if','sc-for','dc-import'): s.o.append('</'+tag+'>')
    def handle_endtag(s,tag):
        if tag=='sc-if': s.o.append('</>)}'); return
        if tag=='sc-for': s.o.append('</Fragment>))}'); return
        if tag=='dc-import' or tag in VOID: return
        s.o.append('</'+tag+'>')
    def handle_data(s,d): s.o.append(textconv(d))
    def handle_entityref(s,n): s.o.append('&'+n+';')
    def handle_charref(s,n): s.o.append('&#'+n+';')
f=sys.argv[1]; s=open(P+f).read()
body=s[s.find('</helmet>')+9:s.find('</x-dc>')]
c=C(); c.feed(body)
out=''.join(c.o).replace('./mascot/','/mascot/')
open(sys.argv[2],'w').write(out)
