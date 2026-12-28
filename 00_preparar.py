"""Passo 1 - le o EPG de origem e a playlist M3U e cria os ficheiros de apoio.
Uso: python3 00_preparar.py --epg epg_origem.xml.gz --m3u playlist1.m3u
Cria: epg_ch.json, prog_counts.txt, all.json (sem URLs nem credenciais),
      pt.json, s.json, s4.json, w.json (listas usadas pelos scripts de associacao)."""
import argparse, gzip, json, re, collections, html
ap=argparse.ArgumentParser(); ap.add_argument('--epg',required=True); ap.add_argument('--m3u',default=None,help='playlist .m3u (se faltar, usa o all.json guardado)'); A=ap.parse_args()
# EPG: canais e numero de programas por canal
ch={}; cnt=collections.Counter(); cur=None
for l in gzip.open(A.epg,'rt',encoding='utf-8',errors='replace'):
    if '<channel ' in l:
        m=re.search(r'id="([^"]*)"',l)
        if not m: cur=None; continue
        cur=html.unescape(m.group(1)); ch[cur]={'id':cur,'names':[],'icons':[]}
    elif cur and '<display-name' in l:
        m=re.search(r'>(.*?)</display-name>',l); m and ch[cur]['names'].append(html.unescape(m.group(1)))
    elif cur and '<icon' in l:
        m=re.search(r'src="([^"]*)"',l); m and ch[cur]['icons'].append(html.unescape(m.group(1)))
    elif '</channel>' in l: cur=None
    elif '<programme' in l:
        m=re.search(r'channel="([^"]*)"',l); m and cnt.update([html.unescape(m.group(1))])
json.dump(list(ch.values()),open('epg_ch.json','w'),ensure_ascii=False)
open('prog_counts.txt','w').write(''.join(f'{n:7d} {k}\n' for k,n in sorted(cnt.items())))
# Playlist (a M3U nunca e alterada)
import os, sys
if not A.m3u or not os.path.exists(A.m3u) or os.path.getsize(A.m3u)<1000 or '#EXTINF' not in open(A.m3u,encoding='utf-8',errors='replace').read(5000):
    if A.m3u: print('Aviso: playlist invalida ou vazia, a usar o all.json guardado')
    print('canais EPG',len(ch),'| playlist: all.json guardado'); sys.exit(0)
L=open(A.m3u,encoding='utf-8',errors='replace').read().splitlines(); rows=[]
for i,l in enumerate(L):
    if l.startswith('#EXTINF'):
        a=dict(re.findall(r'([\w-]+)="([^"]*)"',l))
        s=re.search(r'/(\d+)(?:\.\w+)?\s*$',L[i+1]) if i+1<len(L) else None   # so o numero do stream, sem credenciais
        rows.append(dict(id=a.get('tvg-id',''),name=a.get('tvg-name',''),title=l.rsplit(',',1)[-1].strip(),group=a.get('group-title',''),logo=a.get('tvg-logo',''),sid=s.group(1) if s else ''))
json.dump(rows,open('all.json','w'),ensure_ascii=False)
base=lambda r:{k:r[k] for k in ('id','name','title','group')}
S1=('4K','US|','NA|','24/7','CA|','ES|'); S4=('DE|','AT|','IT|','NL|')
json.dump([base(r) for r in rows if r['group'].startswith('PT|')],open('pt.json','w'),ensure_ascii=False)
json.dump([base(r) for r in rows if r['group'].startswith(S1) or r['group'] in ('WORLD LIVE SPORTS','UK| SKY STORE')],open('s.json','w'),ensure_ascii=False)
json.dump([base(r) for r in rows if r['group'].startswith(S4) or (r['group'].startswith('CH|') and 'CHINA' not in r['group'])],open('s4.json','w'),ensure_ascii=False)
W=('4K UHD 3840P','WORLD LIVE SPORTS','US|','UK|','CA|','ES|','DE|','AT|','CH|','IT|','NL|','EU|','BE|','IR|','PL|','GR|','CY|','AM|','MT|','BEE|','SWEDEN','DENMARK','NORWAY','FI|','FINLAND','AL|','RO|','AU|','BR|','LAT|','FR|')
w=[]
for r in rows:
    for p in W:
        if r['group'].startswith(p): w.append(dict(base(r),pfx=p)); break
json.dump(w,open('w.json','w'),ensure_ascii=False)
print('canais EPG',len(ch),'| linhas playlist',len(rows))
