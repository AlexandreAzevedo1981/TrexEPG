import json, re, unicodedata, collections
rows=json.load(open('w.json')); ch=json.load(open('epg_ch.json'))
cnt={}
for l in open('prog_counts.txt'):
    n,i=l.split(None,1); cnt[i.strip()]=int(n)
byid={c['id']:c for c in ch}
def cc_of(i): return i.rsplit('.',1)[-1].lower()
SKIPG=re.compile(r'PPV|24/7|RADIO|REPLAY|REPETICI|PACKAGE|ESPN PLUS|FLO NETWORK|NETFLIX|SERIES|SKY STORE|STORE|MC VIDEO|TUBI|PLUTO|EVENT|MOVIES & SERIES|MAGENTA FILME|SKY GO FILME|SKY GO KINO|CINE\+ PREMIUM|M\+ CINE|PELICULA|IRAN MOVIES|ON AIR|TEAM PPV|FANATIZ|LUXPLAY|PREMIUM PLAY|PLAY\+|MATCH|CUP GAMES|CHAMPIONSHIP|LEAGUE ONE|LEAGUE TWO|NATIONAL LEAGUE|SCOTTISH FOOTBALL|UEFA|BBCIPLAYER|RED BUTTON',re.I)
def countries(r):
    g=r['group'].upper(); p=r['pfx']
    if p=='CH|': return ['hk','cn'] if 'CHINA' in g else ['ch']
    if p=='IR|': return ['ie'] if 'IRELAND' in g else ['ir']
    if p=='EU|': return ['lu'] if 'LUX' in g else ['nl']
    if p=='LAT|':
        m={'ARG':'ar','CHILE':'cl','COLOMBIA':'co','COSTA RICA':'cr','ECUADOR':'ec','EL SALVADOR':'sv','GUATEMALA':'gt','HONDURAS':'hn','MEXICO':'mx','NICARAGUA':'ni','PANAMA':'pa','PERU':'pe','PUERTO RICO':'pr','DOMINICANA':'do','URUGUAY':'uy','VENEZUELA':'ve'}
        for k,v in m.items():
            if k in g: return [v]
        return ['mx','ar','co','cl','pe','us','us2']
    if p=='FR|' and 'CARIBBEAN' in g: return ['fr']
    return {'US|':['us','us2','us_locals1'],'UK|':['uk','ie'],'CA|':['ca','ca2'],'ES|':['es'],'DE|':['de'],'AT|':['at','de'],'IT|':['it'],'NL|':['nl'],
     'BE|':['be','nl'],'PL|':['pl'],'GR|':['gr','cy'],'CY|':['cy','gr'],'AM|':['am'],'MT|':['mt'],'BEE|':['bein','ae','sa'],'SWEDEN':['se'],'DENMARK':['dk'],
     'NORWAY':['no'],'FI|':['fi'],'FINLAND':['fi'],'AL|':['al'],'RO|':['ro'],'AU|':['au'],'BR|':['br'],'FR|':['fr']}.get(p,None)
Q=r'\b(uhd|fhd|hd|sd|lq|4k|8k|hevc|h265|h264|raw|1080p?|720p?|50fps|60fps|vip|gold|backup|alt|exclusive|super|bk|multi|audio|orig|east|west|ott|na|live)\b'
SUP=dict.fromkeys(map(ord,'ᴴᴰᴿᴬᵂᴳᴼᴸᵁˢᶠᵖ⁶⁰ᶜᶦᵗʸⱽᴵᴾᵘᵉʳ³²¹'),None)
def norm(s):
    s=s.translate(SUP); s=unicodedata.normalize('NFKD',s); s=''.join(c for c in s if not unicodedata.combining(c)).lower()
    s=re.sub(r'\[.*?\]|\(.*?\)','',s); s=s.replace('+',' plus ').replace('&',' and ')
    s=re.sub(Q,' ',s); return re.sub(r'[^a-z0-9]','',s)
def clean(n):
    n=n.strip()
    m=re.match(r'^[^|]{1,16}\|\s*',n)
    if m: n=n[m.end():]
    n=re.sub(r'^[A-Z0-9+]{2,5}\s*\d*\s*:\s*','',n)
    for _ in range(2): n=re.sub(r'^\s*([A-Z]{2,4}\s*[:\-]\s+|4K\s*[|:]\s*)','',n)
    return n
idx=collections.defaultdict(list)
CW=re.compile(r'(?i)\b(norway|norge|denmark|danmark|sweden|sverige|finland|suomi|deutschland|germany|austria|osterreich|österreich|schweiz|switzerland|espana|españa|spain|france|italia|italy|polska|poland|greece|hellas|cyprus|brasil|brazil|mexico|méxico|usa|canada|são paulo/sp|sao paulo/sp|rio de janeiro/rj|dummy|inflow)\b')
W={'zwei':'2','uno':'1','dos':'2','tres':'3','due':'2','tre':'3','eins':'1','drei':'3','one':'1','two':'2','three':'3'}
def NUM(v): return re.sub(r'(?i)\b(zwei|uno|dos|tres|due|tre|eins|drei)\b',lambda m:W[m.group(1).lower()],v)
for c in ch:
    if cnt.get(c['id'],0)==0: continue
    for nm in set(c['names']+[c['id'].rsplit('.',1)[0].replace('.',' ')]):
        for v in {nm, CW.sub(' ',nm)}:
            k=norm(NUM(v))
            if k: idx[k].append(c)
def pick(cands,ccs,nm=''):
    if ccs is not None: cands=[c for c in cands if cc_of(c['id']) in ccs]
    if not cands: return None
    west=bool(re.search(r'(?i)west|pacific',nm))
    pr=lambda c:(ccs.index(cc_of(c['id'])) if ccs and cc_of(c['id']) in ccs else 99, (bool(re.search(r'(?i)west|pacific',c['id']))!=west), -cnt.get(c['id'],0))
    return sorted(cands,key=pr)[0]
res=[]; stat=collections.Counter()
for r in rows:
    nm=r['name'] or r['title']
    if SKIPG.search(r['group']) or '#####' in nm or re.search(r'\bvs\.?\b| @ |\bx\b.*\d{2}:\d{2}|NO EVENT|^\s*(Live|Next)\s*\|',nm,re.I) or re.search(r'-{3,}|={3,}|★',nm):
        r['skip']=True; stat['skip']+=1; res.append(r); continue
    r['skip']=False; ccs=countries(r)
    # 1) direct tvg-id
    if r['id'] and cnt.get(r['id'],0)>0:
        r['epg']=r['id']; r['how']='id'; stat['id']+=1; res.append(r); continue
    k=norm(NUM(clean(nm))); r['norm']=k; c=None
    if r['pfx'] in ('4K UHD 3840P','WORLD LIVE SPORTS'):
        m=re.match(r'^\s*([A-Z]{2,3})\s*[|:]',nm)
        P={'US':['us','us2'],'UK':['uk','ie'],'CA':['ca','ca2'],'ES':['es'],'DE':['de','at'],'IT':['it'],'FR':['fr'],'NL':['nl','be'],'PL':['pl'],'GR':['gr','cy'],'PT':['pt'],'BR':['br'],'AR':['bein','ae','sa'],'TR':['tr'],'RO':['ro'],'AU':['au'],'BG':['bg'],'RS':['rs','ba','hr'],'HR':['hr','rs','ba'],'CZ':['cz','sk'],'SK':['sk','cz'],'HU':['hu'],'SE':['se'],'DK':['dk'],'NO':['no'],'FI':['fi'],'MX':['mx'],'BE':['be','nl'],'CH':['ch'],'AT':['at','de'],'AL':['al'],'IN':['in','in2'],'NZ':['nz'],'ZA':['za']}
        ccs=P.get(m.group(1)) if m else (['us','us2','uk'] if r['pfx'].startswith('4K') else None)
    if k and k in idx:
        c=pick(idx[k],ccs,nm)
        if c is None and r['pfx'] in ('4K UHD 3840P','WORLD LIVE SPORTS'): c=pick(idx[k],None,nm)
    if c is None and r['id']:
        k2=norm(r['id'].rsplit('.',1)[0].replace('.',' '))
        if k2 in idx: c=pick(idx[k2],ccs,nm)
    if c: r['epg']=c['id']; r['how']='nome'; stat['nome']+=1
    else: r['epg']=None; stat['sem']+=1
    res.append(r)
json.dump(res,open('match2.json','w'),ensure_ascii=False)
print(stat, 'considerados',len(rows)-stat['skip'])
# Sky só nos países onde existe
for x in res:
    if not x.get('skip') and x.get('epg') and re.search(r'(?i)\bsky\b',x['name'] or '') and cc_of(x['epg']) not in ('uk','ie','de','at','it','ch','nl','se','dk','no','fi','pl','es','pt'):
        x['epg']=None
    if not x.get('skip') and x.get('epg') and 'LIVE-EVENT' in (x['name'] or '').upper(): x['epg']=None
json.dump(res,open('match2.json','w'),ensure_ascii=False)
