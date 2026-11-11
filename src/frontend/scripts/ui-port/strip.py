import os
import re,sys
P=os.environ.get('BOARDS','../../docs/analysis-and-design/ui-design/boards/')
for f in sys.argv[1:]:
    s=open(P+f+'.dc.html').read()
    b=s[s.find('</helmet>')+9:s.find('</x-dc>')]
    i=b.find('<div class="pc">')
    if i>=0: b=b[i:]
    b=re.sub(r'<svg.*?</svg>','<svg/>',b,flags=re.S)
    b=re.sub(r'<span class="fox s-(\w+)[^"]*" style="--fh: (\d+)px"[^>]*>(<img[^>]*>)+</span>',r'<FOX \1 \2/>',b)
    b=re.sub(r'<script.*','',b,flags=re.S)
    print('=====',f,len(b)); print(b)
