import json, re, unicodedata, collections
ch=json.load(open('epg_ch.json'))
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
    s=re.sub(Q,' ',s); s=re.sub(r'[^a-z0-9]','',s); return s.replace('sports','sport').replace('soprt','sport')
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
