"""Descarrega guias publicos com mais dias do que a origem principal, para a pasta extra/.
Tudo aqui e opcional: se um site falhar, avisa e segue; o EPG e construido na mesma com o que houver.
Uso: python3 fontes_extra.py [--dias 6]"""
import argparse, concurrent.futures as cf, datetime as dt, gzip, os, shutil, urllib.request
ap=argparse.ArgumentParser(); ap.add_argument('--dias',type=int,default=6); ap.add_argument('--pasta',default='extra'); A=ap.parse_args()
shutil.rmtree(A.pasta,ignore_errors=True); os.makedirs(A.pasta)
hoje=dt.datetime.now(dt.timezone.utc).date()
F=[]
# 1) um ficheiro por pais e por dia (o nome do grupo junta os dias do mesmo pais). Espanha fica de fora: tem alguns canais com a data trocada
WW='https://github.com/worldwide-tv-logos/epg/releases/download/{}/{}.xml.gz'
for p in 'pt fr de at ch it nl be pl uk ie us ca au'.split():
    for d in range(A.dias):
        x=hoje+dt.timedelta(days=d); F.append((f'ww-{p}__{x}.xml.gz',WW.format(x,p)))
# 2) operadores, cerca de 6 dias
RV='https://raw.githubusercontent.com/riverpso/epg/main/epg-{}.xml.gz'
for o in 'nos.pt vodafone.pt m3upt.pt movistar.es orange.es sky.uk virgin-media.uk directv.us xfinity.us claro.br sky.br vivo.br'.split():
    F.append((f'rv-{o}.xml.gz',RV.format(o)))
for n,u in (('talk-us','US_guide'),('talklocal-us','US_local_guide'),('talkfree-us','FreeTV_guide'),('talksport-us','Sports_guide'),('talk-mx','Latino_guide')): F.append((n+'.xml.gz',f'https://raw.githubusercontent.com/acidjesuz/EPGTalk/master/{u}.xml.gz'))
F.append(('dm-es.xml.gz','https://raw.githubusercontent.com/davidmuma/EPG_dobleM/master/guiatv.xml'))
# 3) paises sem as fontes acima
for p in 'al ba bg cz dk fi gr hr hu me mk no ro rs se si tr'.split():
    F.append((f'org-{p}.xml.gz',f'https://iptv-epg.org/files/epg-{p}.xml.gz'))
def puxa(f):
    nome,url=f; dst=os.path.join(A.pasta,nome)
    for tentativa in (1,2):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0 (EPG)'}),timeout=90) as r, open(dst,'wb') as o: dados=r.read(); o.write(dados if dados[:2]==b'\x1f\x8b' else gzip.compress(dados,1))
            with gzip.open(dst) as g:
                while g.read(1<<20): pass
            return nome,os.path.getsize(dst),''
        except Exception as ex: erro=f'{type(ex).__name__}: {ex}'
    if os.path.exists(dst): os.remove(dst)
    return nome,0,erro
with cf.ThreadPoolExecutor(8) as ex: R=list(ex.map(puxa,F))
print('fontes extra:',sum(1 for r in R if r[1]),'de',len(R),f'({sum(r[1] for r in R)/1e6:.0f} MB)')
for n,t,e in R:
    if not t: print('  sem',n,'->',e[:90])
