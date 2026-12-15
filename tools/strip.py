import sys,re
from bs4 import BeautifulSoup
src,out=sys.argv[1],sys.argv[2]
s=BeautifulSoup(open(src).read(),'html.parser')
for t in s.find_all(['script','noscript']): t.decompose()
for l in s.find_all('link'):
    if l.get('as')=='script' or 'modulepreload' in (l.get('rel') or []): l.decompose()
open(out,'w').write(str(s))
