import json, re, collections
from mlib import *
rows=[r for r in json.load(open('all.json'))]
done=set()
for f in ('match3.json','match4.json'):
    for x in json.load(open(f)): done.add((x['group'],x['name'],x['id']))
PTG=lambda g:g.startswith('PT|')
EVENTG=re.compile(r'PPV|PACKAGE|ESPN PLUS|ESPN\+|FLO NETWORK|LIVE EVENTS|SKY STORE|REPLAY|REPETICI|TEAM|EVENT|C MORE EVENT|TELIA PLAY|PLAY\+|PREMIUM PLAY|DIREKTE|RIKSTOTO|EPL PREMIER|CHAMPIONSHIP|LEAGUE ONE|LEAGUE TWO|NATIONAL LEAGUE|SCOTTISH FOOTBALL|CUP GAMES|WORLD SPORTS|FA PLAYER|RED BUTTON|EUROSPORT XTRA|EUROSPORTS 360|LIGUE 1\+|L\'EQUIPE LIVE|CANAL PLAY|LUXPLAY|9NOW|COUPANG|VISION\+|VIDIO|SKY SPORT\+ VIP|ONBOARDS|FORMULA 1 \+|AMAZON PRIME \+|TVN PLAYER|ESPN PLAY',re.I)
VODG=re.compile(r'24/7|SERIES|NETFLIX|SHAHID|WATCHBOX|ITUNES|MAJESTIC|ACTORS|BOX OFFICE|SHOOF|CINE 24|NOOR PLAY|SDAROT|ONDEMAND|PRIME VIDEO|STARZ ?PLAY|WEYYAK|DIZILER|REDBOX|KURDCINEMA|SKYMIX|REALITY SHOW|MC VIDEO|MUSIC CONCERTS|FOR ADULTS|YUPP TV|WORLD OF COOKING|CHEF OMAR|ANGHAMI|BEIN CINEMA|CINE\+ PREMIUM|SKY KIDS|BALKAN SKY|IRAN MOVIES|PELICULA',re.I)
RADIOG=re.compile(r'RADIO',re.I)
LATM={'ARGENTINA':['ar','uy'],'ARG ':['ar'],'CHILE':['cl'],'COLOMBIA':['co'],'COSTA RICA':['cr'],'ECUADOR':['ec'],'EL SALVADOR':['sv'],'GUATEMALA':['gt','sv'],'HONDURAS':['hn','sv'],'MEXICO':['mx','us2'],'NICARAGUA':['ni','cr'],'PANAMA':['pa'],'PERU':['pe'],'PUERTO RICO':['pr','us2','us'],'DOMINICANA':['do'],'URUGUAY':['uy'],'VENEZUELA':['ve'],'VIX':['mx','us2']}
def ccs_for(g,nm):
    G=g.upper(); p=re.split(r'\s*\|',G)[0].strip() if '|' in G else G.split()[0]
    if p=='LAT':
        for k,v in LATM.items():
            if k in G: return v
        return ['mx','ar','co','cl','pe','uy','cr','pa','ec','do','us2']
    if p=='AR':
        if 'BEIN' in G: return ['bein','ae','sa']
        return ['ae','sa','bein']
    if p=='IR': return ['ie','uk'] if 'IRELAND' in G or 'PPV' in G else []
    if p=='CH': return ['hk'] if 'CHINA' in G else ['ch']
    if p=='EU': return ['lu','be','fr'] if 'LUX' in G else ['nl','be']
    if p=='BE': return ['be','fr','lu'] if 'WALLON' in G or 'TELESAT' in G else ['be','nl']
    if p=='FR': return ['fr','be','lu','ch']
    if p=='CRB': return ['jm','bb','do','us','us2']
    if p=='AFR': return ['za','ke','ng'] if 'CANAL' not in G else ['fr']
    if p=='ASIA':
        if 'PAKISTAN' in G: return ['in','in2','ae']
        if 'ENGLISH' in G: return ['in','in2','uk','us','us2','sg','my']
        return ['in','in2']
    if p in ('WC',): return ['uk','in','au','za','nz']
    if p=='HR' and 'HORSE' in G: return ['uk','ie','au','us','us2']
    if p=='FORMULA': return ['uk','ie']
    M={'US':['us','us2','us_locals1','plex','distro','peacock'],'NA':['us','us2','ca','ca2'],'UK':['uk','ie'],'CA':['ca','ca2','us','us2'],'ES':['es'],'DE':['de','at','ch'],'AT':['at','de'],'IT':['it'],'NL':['nl','be'],
       'PL':['pl'],'GR':['gr','cy'],'CY':['cy','gr'],'AM':['am'],'MT':['mt'],'BEE':['bein','ae','sa'],'SWEDEN':['se'],'DENMARK':['dk'],'NORWAY':['no'],'FI':['fi'],'FINLAND':['fi'],'ICELAND':['is'],
       'AL':['al'],'KO':['al','rs'],'SL':['si','hr','rs'],'BH':['ba','rs','hr'],'RS':['rs','ba','hr'],'HR':['hr','rs','ba'],'MK':['mk','rs'],'CG':['rs','ba','hr'],'EXYU':['rs','hr','ba'],
       'LT':['lt'],'LA':['lv'],'EST':['ee'],'HU':['hu'],'CZ':['cz','sk'],'RO':['ro'],'BG':['bg'],'RU':['ru','ua'],'BY':['ua','ru'],'UKR':['ua'],'GE':['ge'],'KA':['kz'],
       'AU':['au'],'NZ':['nz'],'BR':['br'],'TR':['tr'],'IS':['il'],'SG':['sg'],'HK':['hk'],'SK':['kr'],'ID':['id'],'TH':['th'],'TAI':['tw'],'VT':['vn'],'MY':['my'],'JP':['jp'],'PH':['ph'],
       'BAN':['in'],'NP':['in'],'SU':[],'KU':[],'AZ':[],'UZ':[],'TJ':[],'AFG':[],'18':[],'MU':[]}
    return M.get(p,[])
def kind_of(r):
    nm=r['name'] or r['title']; g=r['group']
    if re.search(r'#{3,}',nm) or re.search(r'^[\s\-=#*]+$|-{3,}|={3,}',nm): return 'cabecalho'
    if RADIOG.search(g): return 'radio'
    if re.search(r'\bvs\.?\b| @ |NO EVENT|^\s*:|^\s*(Live|Next|Upcoming)\s*\||\d{1,2}:\d{2}',nm,re.I): return 'evento'
    if VODG.search(g) or re.search(r'24/7',nm): return '247'
    if EVENTG.search(g): return 'evento'
    return 'canal'
# índice extra por tvg-id normalizado (camelcase)
def idkey(i):
    b=re.sub(r'^loc\.','',i).rsplit('.',1)[0]
    b=re.sub(r'(?<=[a-z])(?=[A-Z0-9])|(?<=[0-9])(?=[A-Za-z])',' ',b).replace('.',' ').replace('_',' ')
    return [norm(NUM(b)), norm(NUM(re.sub(r'(?i)\s(en|ar|hd|fhd|tv)$','',b)))]
res=[]; st=collections.Counter()
for r in rows:
    g=r['group']; nm=r['name'] or r['title']
    if PTG(g) or (g,r['name'],r['id']) in done: continue
    r['kind']=kind_of(r); r['epg']=None; r['how']=None
    if r['kind']=='cabecalho': res.append(r); continue
    if r['id'] and cnt.get(r['id'],0)>0: r['epg']=r['id']; r['how']='id'
    if not r['epg'] and r['kind']=='canal':
        ccs=ccs_for(g,nm)
        if ccs:
            cn=clean(nm); cn=re.sub(r'(?i)\b(suomi|sverige|danmark)\b','',cn)
            if 'ESPN' in cn.upper(): cn=re.sub(r'(?i)\bziggo\b','',cn)
            c=None
            for k in [norm(NUM(cn))]+(idkey(r['id']) if r['id'] else []):
                if not k: continue
                if k not in idx and re.search(r'[a-z]1$',k) and k[:-1] in idx: k=k[:-1]
                if k in idx:
                    c=pick(idx[k],ccs,nm)
                    if c: break
            if c and re.search(r'(?i)\bsky\b',nm) and cc_of(c['id']) not in ('uk','ie','de','at','it','nz') and not re.search(r'(?i)showtime|skyshowtime',nm+c['id']): c=None
            if c and len(norm(cn))<=1: c=None
            if c: r['epg']=c['id']; r['how']='nome'
    st[(r['kind'],r['how'] or 'sem')]+=1
    res.append(r)
OV2={'PRIME| SPORTDIGITAL DE ᴿᴬᵂ':'sportdigital.Fussball.de'}
for r in res:
    if r['name'] in OV2: r['epg']=OV2[r['name']]; r['how']='manual'
m2={(x['group'],x['name'],x['id']):x.get('epg') for x in json.load(open('match2.json'))}
for r in res:
    if r['kind']=='canal' and not r['epg'] and m2.get((r['group'],r['name'],r['id'])): r['epg']=m2[(r['group'],r['name'],r['id'])]; r['how']='anterior'; st[('canal','anterior')]+=1
json.dump(res,open('match_all.json','w'),ensure_ascii=False)
for k,v in sorted(st.items(),key=str): print(k,v)
