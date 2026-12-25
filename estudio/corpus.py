"""Índice local de subtítulos de VELAS. Elimina las líneas rodantes de YouTube."""
import csv, sys, re, collections
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'VelasWS'/'lab'/'texto'
catalog=list(csv.DictReader((ROOT/'catalogo.csv').open(encoding='utf-8-sig')))

def cues(p):
    prev=[]
    for line in p.read_text(encoding='utf-8-sig').splitlines():
        m=re.match(r'\[(\d+):(\d+):(\d+),(\d+)\] (.*)',line)
        if not m: continue
        h,mi,s,ms=map(int,m.groups()[:4])
        parts=m[5].split()
        k=min(len(prev),len(parts))
        while k and prev[-k:]!=parts[:k]:k-=1
        if k<len(parts):yield (h*3600+mi*60+s,' '.join(parts[k:]))
        prev=parts

def corpus():
    OUT.mkdir(exist_ok=True,parents=True)
    with (OUT.parent/'indice.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        w.writerow(('n','id','título','vídeo','texto','palabras'))
        for i,row in enumerate(catalog,1):
            folder=ROOT/row['section']/row['id']
            files=sorted(folder.glob('*.txt'),key=lambda p:'es-orig' not in p.name)
            mp=next(folder.glob('*.mp4'),None)
            src=files[0] if files else None
            blocks=collections.defaultdict(list)
            if src:
                for t,s in cues(src):blocks[t//20*20].append(s)
                (OUT/f'{i}.txt').write_text(''.join(f'{t//60:02d}:{t%60:02d} '+ ' '.join(s)+'\n' for t,s in blocks.items()),encoding='utf8')
            w.writerow([i,row['id'],row['title'],str(mp.relative_to(ROOT)) if mp else '',str(src.relative_to(ROOT)) if src else '',sum(len(s.split()) for b in blocks.values() for s in b)])

if __name__=='__main__':
    if not sys.argv[1:]:corpus()
    else:
        for n in sys.argv[1].split(','):
            file=OUT/f'{n}.txt'
            if not file.exists():continue
            print('###',n,catalog[int(n)-1]['title'])
            for ln in file.read_text(encoding='utf8').splitlines():
                if len(sys.argv)<3 or re.search(sys.argv[2],ln,re.I):print(ln)
