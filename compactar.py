# Recomprime um .xml.gz com zopfli (gzip compativel, ~8% mais pequeno), em paralelo por blocos
import sys, gzip, zopfli.gzip as zg
from multiprocessing import Pool
def comp(b): return zg.compress(b,numiterations=1)
if __name__=='__main__':
    src,dst=sys.argv[1],sys.argv[2]
    data=gzip.open(src,'rb').read(); chunks=[]; i=0; N=8_000_000
    while i<len(data):
        j=data.find(b'\n',min(i+N,len(data)-1))
        j=len(data) if j<0 else j+1
        chunks.append(data[i:j]); i=j
    with Pool() as p: out=p.map(comp,chunks)
    open(dst,'wb').write(b''.join(out))
    print('blocos',len(chunks),'| antes',len(open(src,'rb').read()),'| depois',sum(map(len,out)))
