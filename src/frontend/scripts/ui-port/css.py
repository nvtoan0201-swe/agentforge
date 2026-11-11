from csslib import *
res=[]
for f,kp in [('Main.dc.html','lp-'),('Demo.dc.html','ld-')]:
    c=strip_comments(getcss(f))
    names=set(re.findall(r'@keyframes\s+([\w-]+)',c))
    rules,kf=conv(c,kp,names)
    res.append('/* ---- %s ---- */\n'%f.replace('.dc.html','')+'\n'.join(kf)+'\n'+rules)
open(sys.argv[1],'w').write(
'/* Landing page styles, ported 1:1 from the design boards (Main and Demo).\n   Everything is scoped under .af-landing; keyframes are prefixed lp- and ld-. */\n'+'\n\n'.join(res)+'\n')
