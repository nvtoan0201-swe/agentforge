import re,sys,json,os
sys.path.insert(0,os.path.dirname(__file__))
from csslib import blocks,strip_comments
P=os.environ.get('BOARDS','../../docs/analysis-and-design/ui-design/boards/')
def rules(f):
    s=open(P+f+'.dc.html').read(); h=s[:s.find('</helmet>')]
    c=strip_comments('\n'.join(re.findall(r'<style>(.*?)</style>',h,re.S)))
    return [(pre.strip(),re.sub(r'\s+',' ',body.strip())) for pre,body in blocks(c)]
gen=['Auth','Forgot','Account','BuilderProfileEdit','BuilderPublic','MyRequests','NewRequest','RequestDetail','CompareProposals','MyProjects','SendProposal','MyProposals','SkillLibrary','Documents','TestChat','Delivery','Report','PublicChat','AdminBuilders','AdminUsers','AdminReports','AdminTemplates','AdminTransactions']
allb=gen+['Feed','Project','Wallet','Editor']
R={b:rules(b) for b in allb}
common=[r for r in R['MyRequests'] if all(r in R[g] for g in gen)]
cs=set(common)
print('common',len(common),sum(len(a)+len(b) for a,b in common))
extra={}
for b in allb:
    e=[r for r in R[b] if r not in cs]
    extra[b]=e
    print(b,len(e),sum(len(x)+len(y) for x,y in e))
os.makedirs(os.environ.get('OUT','./out'),exist_ok=True)
json.dump({'common':common,'extra':extra},open(os.environ.get('OUT','./out')+'/split.json','w'))
