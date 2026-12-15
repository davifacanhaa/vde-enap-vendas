import sys,re
from bs4 import BeautifulSoup
s=BeautifulSoup(open('/Users/davifacanha/vde-enap-vendas/ref/stripped.html').read(),'html.parser')
which=sys.argv[1]
if which=='header': el=s.find('header')
elif which=='footer': el=s.find('footer')
elif which=='marquee': el=s.body.find('div').find_next('div')
else: el=s.find('main').find_all(recursive=False)[int(which)]
h=str(el)
h=re.sub(r'<svg.*?</svg>','<svg/>',h,flags=re.S)
h=re.sub(r'class="([^"]*)"', lambda m: 'c="'+m.group(1)[:int(sys.argv[3]) if len(sys.argv)>3 else 40]+'"', h)
h=re.sub(r' (style|aria-[a-z]+|data-[a-z-]+|decoding|loading|width|height)="[^"]*"','',h)
lim=int(sys.argv[2]) if len(sys.argv)>2 else 6000
print(h[:lim])
