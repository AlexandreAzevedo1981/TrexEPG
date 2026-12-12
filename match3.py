import json, re, collections
from mlib import *
rows=json.load(open('s.json'))
EVENTG=re.compile(r'PPV|PACKAGE|ESPN PLUS|ESPN\+|FLO NETWORK|FLO |MARCH MADNESS|LIVE EVENTS|HOCKEY LEAGUE|AHL|OHL|WHL|QMJHL|TEAM|TENNIS CHANNEL PLUS|NFL NETWORK HULU|MLS NETWORK|ESPN PLAY|NBA NETWORK VIP|SKY STORE|REPETICI|REPLAY|NETFLIX|DAZN LALIGA|M\+ LIGA|LIGA DE CAMPEONES|M\+ VAMOS|M\+ BALONCESTO|DAZN BALONCESTO|CLUB PPV|M\+ CINE|ESTRENOS|SERIES|PRIME VIDEO|RAKUTEN|TOROS|CANAL PLAY|VIX',re.I)
# índice de indicativos (call signs) dos EUA
cs=collections.defaultdict(list)
for c in ch:
    if cnt.get(c['id'],0)==0: continue
    if cc_of(c['id']) in ('us_locals1','us','us2'):
        for nm in c['names']+[c['id'].rsplit('.',1)[0]]:
            m=re.match(r'^\s*([KW][A-Z]{2,3})(?:-(DT|TV|CD|LD|HD|DT\d?))?\b',nm)
            if m: cs[m.group(1)].append(c)
def callsign(r):
    for s in (r['name'],r['id'],r['title']):
        for m in re.finditer(r'\(([KW][A-Z]{2,3})(?:-[A-Z0-9]+)?\)',s or ''):
            return m.group(1)
        m=re.search(r'\b([KW][A-Z]{2,3})-(?:DT|CD|LD|TV)\b',s or '')
        if m: return m.group(1)
    return None
def ccs3(g):
    if g.startswith('US|') or g.startswith('NA|'): return ['us','us2','us_locals1','plex','distro','PEACOCK']
    if g.startswith('CA|'): return ['ca','ca2','us','us2']
    if g.startswith('ES|'): return ['es']
    if g.startswith('UK|'): return ['uk']
    return None
res=[]; st=collections.Counter()
for r in rows:
    nm=r['name'] or r['title']; g=r['group']
    r['kind']='canal'
    if re.search(r'#{3,}',nm) or re.search(r'^[\s\-=#*]+$|-{3,}|={3,}',nm): r['kind']='cabecalho'
    elif g.startswith('24/7') or '24/7' in g or re.search(r'24/7',nm): r['kind']='247'
    elif EVENTG.search(g) or re.search(r'\bvs\.?\b| @ |NO EVENT|^\s*(Live|Next|Upcoming)\s*\||\d{1,2}:\d{2}',nm,re.I): r['kind']='evento'
    r['epg']=None; r['how']=None
    if r['kind'] in ('cabecalho','247'): res.append(r); st[r['kind']]+=1; continue
    if r['id'] and cnt.get(r['id'],0)>0: r['epg']=r['id']; r['how']='id'
    if not r['epg'] and g.startswith(('US|','NA|')):
        c=callsign(r)
        if c and c in cs:
            best=sorted(cs[c],key=lambda x:(cc_of(x['id'])!='us_locals1',-cnt.get(x['id'],0)))[0]
            r['epg']=best['id']; r['how']='indicativo'
    if not r['epg'] and r['kind']=='canal':
        ccs=ccs3(g)
        if g.startswith(('4K','WORLD')):
            m=re.match(r'^\s*([A-Z]{2,3})\s*[|:]',nm)
            P={'US':['us','us2'],'UK':['uk','ie'],'CA':['ca','ca2'],'ES':['es'],'DE':['de','at'],'IT':['it'],'FR':['fr'],'NL':['nl','be'],'PL':['pl'],'GR':['gr','cy'],'PT':['pt'],'BR':['br'],'TR':['tr'],'RO':['ro'],'AU':['au'],'BG':['bg'],'RS':['rs','ba','hr'],'SR':['rs','ba','hr'],'HR':['hr','rs','ba'],'BH':['ba','rs','hr'],'SI':['si'],'CZ':['cz','sk'],'SK':['sk','cz'],'HU':['hu'],'SE':['se'],'DK':['dk'],'NO':['no'],'FI':['fi'],'FL':['fi'],'LV':['lv'],'LT':['lt'],'EE':['ee'],'MX':['mx'],'CL':['cl'],'AR':['ae','sa'],'BE':['be','nl'],'CH':['ch'],'AT':['at','de'],'AL':['al'],'IL':['il'],'IN':['in','in2'],'ZA':['za'],'NZ':['nz'],'IE':['ie','uk']}
            ccs=(P.get(m.group(1),[]) if m else ['us','us2','uk','ie'])
        cn=clean(nm); cn=re.sub(r'\bM\.\s*','M+ ',cn)
        if g.startswith(('4K','WORLD')):
            mm=re.search(r'\b(CA|ES|FR|RU|HK|UK|US|PL|IT|DE|NL)\b(?=\s*(UHD|HDR|4K|$))',cn)
            if mm:
                ccs={'CA':['ca','ca2'],'ES':['es'],'FR':['fr'],'RU':['ru','ua'],'HK':['hk'],'UK':['uk','ie'],'US':['us','us2'],'PL':['pl'],'IT':['it'],'DE':['de'],'NL':['nl']}[mm.group(1)]
                cn=cn[:mm.start()]+cn[mm.end():]
        cn=re.sub(r'(?i)\b(ziggo|suomi)\b','',cn)
        k=norm(NUM(cn))
        c=None
        if k not in idx and re.search(r'[a-z]1$',k) and k[:-1] in idx: k=k[:-1]
        if k in idx:
            c=pick(idx[k],ccs,nm)
            if c is None and g.startswith(('4K','WORLD')) and not (m:=re.match(r'^\s*([A-Z]{2,3})\s*[|:]',nm)): c=pick(idx[k],None,nm)
        if c is None and r['id']:
            k2=norm(re.sub(r'^loc\.','',r['id']).rsplit('.',1)[0].replace('.',' '))
            if k2 in idx: c=pick(idx[k2],ccs,nm)
        if c and re.search(r'(?i)\bsky\b',nm) and cc_of(c['id']) not in ('uk','ie','de','at','it'): c=None
        if c and re.search(r'(?i)\[(live-)?event\]',nm): c=None
        if c: r['epg']=c['id']; r['how']='nome'
    st[(r['kind'],r['how'] or 'sem')]+=1
    res.append(r)
json.dump(res,open('match3.json','w'),ensure_ascii=False)
for k,v in sorted(st.items(),key=str): print(k,v)
OVR={'CL| ESPN 1':'Canal.ESPN.(Chile).cl','CL| ESPN 2':'Canal.ESPN.2.(Chile).cl','CL| ESPN 3':'Canal.ESPN.3.(Chile).cl','ES| M.LALIGA':'M+.LALIGA.TV.es'}
for x in res:
    if x['name'] in OVR and cnt.get(OVR[x['name']],0): x['epg']=OVR[x['name']]; x['how']='manual'
json.dump(res,open('match3.json','w'),ensure_ascii=False)
