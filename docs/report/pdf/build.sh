set -e
cd "$(dirname "$0")"
python3 assemble.py ../tp .
pandoc ThermoPlace_final.md -f markdown+tex_math_dollars+raw_html -t html5 --standalone --mathml --css style.css --metadata pagetitle="ThermoPlace" -o ThermoPlace_final.html
python3 -c "
import re;p='ThermoPlace_final.html';s=open(p).read();s=re.sub(r'<colgroup>.*?</colgroup>','',s,flags=re.S);open(p,'w').write(s)"
node render.js "$PWD/ThermoPlace_final.html" "$PWD/ThermoPlace_final.pdf"
rm -rf pg && mkdir pg && pdftoppm -r 45 -png ThermoPlace_final.pdf pg/p
python3 - <<'PY'
from PIL import Image
import glob
fs=sorted(glob.glob('pg/p-*.png')); ims=[Image.open(f) for f in fs]; w,h=ims[0].size; cols=7
for k in range(0,len(ims),14):
    ch=ims[k:k+14]; rows=(len(ch)+cols-1)//cols
    sh=Image.new('RGB',(w*cols,h*rows),'white')
    for i,im in enumerate(ch): sh.paste(im,((i%cols)*w,(i//cols)*h))
    sh.save(f'pg/sheet{k//14}.png')
print('pages',len(fs))
PY
