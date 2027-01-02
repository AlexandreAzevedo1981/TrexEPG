"""Liga canais ainda sem guia a um guia do MESMO PAIS com o MESMO NOME, na origem principal e nas fontes extra.
Regras prudentes: pais obrigatorio, nome igual depois de limpo; sem parecencas. Devolve {chave: [(fonte, id, nivel), ...]}, fonte '' = origem principal."""
import re, html, gzip, glob, os, unicodedata, collections
from translit import tr
SUP=dict.fromkeys(map(ord,'ᴴᴰᴿᴬᵂᴳᴼᴸᵁˢᶠᵖ⁶⁰ᶜᶦᵗʸⱽᴵᴾᵘᵉʳ³²¹ⁿʰᵛ'),None)
PFX={'GR':'gr','IT':'it','NL':'nl','T2':'nl','BG':'bg','RU':'ru','US':'us','PRIME':'us','TV':'us','GOLD':'us','GO':'us','DE':'de','ES':'es','ES-AV':'es','ES-C':'es','TY':'es','IS':'il','ISR':'il','UK':'uk','UK-NOWTV':'uk','FR':'fr',
 'ALB':'al','TR':'tr','CA':'ca','RS':'rs','EXYU':'rs','BE':'be','BR':'br','PL':'pl','PL-VIP':'pl','AZ':'az','VN':'vn','TH':'th','MK':'mk','HR':'hr','NOR':'no','PH':'ph','HINDI':'in','IN-NEWS':'in','TAMIL':'in','GUJARATI':'in','MALAYALAM':'in','PUNJABI':'in',
 'ID':'id','RO':'ro','SA':'za','SWE':'se','BA':'ba','CR':'cr','AT':'at','HU':'hu','ARG':'ar','AU':'au','SI':'si','RD':'do','CO':'co','SKR':'kr','HK':'hk','UGA':'ug','VZ':'ve','NZ':'nz','FIN':'fi','FI':'fi','EC':'ec','UA':'ua','MY':'my','SG':'sg','JP':'jp','LV':'lv','CZ':'cz','SK':'sk','MT':'mt',
 'PT':'pt','MXC':'mx','HN':'hn','DNK':'dk','CHL':'cl','TWN':'tw','LT':'lt','BY':'by','GE':'ge','ARM':'am','AM':'am','CH':'ch','PE':'pe','UY':'uy','PA':'pa','GT':'gt','SV':'sv','NI':'ni','BO':'bo','PY':'py','CY':'cy','IE':'ie','GHA':'gh','CG':'me','ME':'me','AR':'arab','BEE':'arab','OSN':'arab','MBC':'arab','PAK':'pk','PK':'pk'}
GRP=[('BULGARIA','bg'),('GR\\|','gr'),('BOSNIA','ba'),('MACEDONIA','mk'),('CROATIA','hr'),('MONTENEGRO','me'),('SLOVENIA','si'),('SERBIA','rs'),('KOSOVO','al'),('ALBANIA','al'),('AUSTRIA|^AT\\|','at'),('SWITZERLAND','ch'),('PERU','pe'),('URUGUAY','uy'),('PANAMA','pa'),('CHILE','cl'),('COLOMBIA','co'),('IRELAND','ie')]
SUF={'us2':'us','us_locals1':'us','ca2':'ca','in2':'in','ae':'arab','sa':'arab','eg':'arab','bein':'arab','gb':'uk'}
def pais(r):
    n=(r['name'] or '').strip(); g=r['group'].upper()
    for p,c in GRP:
        if re.search(p,g): return c
    m=re.match(r'^([A-Z0-9\-]{2,9})\s*\|',n)
    return PFX.get(m[1]) if m else None
Q=re.compile(r'\b(uhd|fhd|qhd|hd|sd|lq|4k|8k|hdr|hevc|h265|h264|raw|1080p?|720p?|3840p|1920p|50fps|60fps|vip|bk|backup|orig|ott|na|nm|poland|polska|polsat(?= raw)|deutschland|germany|italia(?= raw)|schweiz|osterreich|turk|hebrew)\b')
ROM={'ii':'2','iii':'3','iv':'4','zwei':'2','eins':'1','drei':'3','uno':'1','dos':'2','due':'2','tre':'3','one':'1','two':'2','three':'3'}
GEN=set('tv channel kanal kanali canal the television televizija televizija ch programme program east sport sports'.split())
ALIAS={'uk':{'dave':'u and dave','drama':'u and drama','yesterday':'u and yesterday','w':'u and w','eden':'u and eden','alibi':'u and alibi','horror channel':'legend','horror channel plus 1':'legend plus 1','thats tv':'thats tv'}}
def toks(n,cc=''):
    n=html.unescape(n).translate(SUP)
    n=re.sub(r'^[^|]{1,16}\|\s*','',n.strip()); n=tr(n,cc in('rs','ba','hr','mk','me'))
    s=unicodedata.normalize('NFKD',n); s=''.join(c for c in s if not unicodedata.combining(c)).lower().replace('đ','d').replace('ł','l').replace('ı','i').replace('ø','o')
    s=re.sub(r'\[.*?\]|\(.*?\)',' ',s).replace('&',' and ').replace('+1',' plus 1').replace('+',' plus ').replace('!',' ').replace("'",'').replace('’','').replace('`','')
    s=re.sub(r'[^a-z0-9]+',' ',s); s=Q.sub(' ',s)
    s=re.sub(r'(?<=[a-z])(?=\d)|(?<=\d)(?=[a-z])',' ',s)
    return [ROM.get(t,t) for t in s.split()]
PROV=re.compile(r'(?i)^([^|]{1,16}\|)?\s*(yes|hot|cellcom|partner|free ?tv|screen ?tv|tivify|sky (?=rete|rai|tv8)|vodafone|nos)\s+')
def chaves(n,cc):
    """nivel 1 = nome completo; nivel 2 = mesmas palavras sem 'TV', 'Channel', 'Canal'..."""
    out=[]
    for v in dict.fromkeys([n,PROV.sub('',n)]):
        t=toks(v,cc); a=ALIAS.get(cc,{}).get(' '.join(t))
        if a: t=a.split()
        if not t: continue
        c=''.join(t); 
        if len(c)>=2 and not c.isdigit(): out.append((1,c))
        u=sorted(x for x in t if x not in GEN)
        if u and any(len(x)>=3 and not x.isdigit() and x not in ('plus','and','news') for x in u) and not('sport' in t or 'sports' in t): out.append((2,'~'+' '.join(u)))
    return out
CHX=re.compile(r'<channel[^>]*\bid="([^"]*)"[^>]*>(.*?)</channel>',re.S); DNX=re.compile(r'<display-name[^>]*>(.*?)</display-name>',re.S); PX=re.compile(r'<programme\b([^>]*)>'); AT=re.compile(r'\b(channel|stop)="([^"]*)"')
def nomes_extra(fs,agora):
    """id -> nomes, e id -> n. de programas que ainda nao acabaram"""
    N=collections.defaultdict(set); C=collections.Counter()
    for f in fs:
        try:
            with gzip.open(f,'rt',encoding='utf-8',errors='replace') as h:
                resto=''
                while True:
                    z=h.read(1<<22); resto+=z
                    i=max(resto.rfind('</channel>'),resto.rfind('</programme>'))
                    if i<0:
                        if not z: break
                        continue
                    i=resto.index('>',i)+1; b,resto=resto[:i],resto[i:]
                    for c,x in CHX.findall(b): N[c].update(DNX.findall(x))
                    for x in PX.findall(b):
                        d=dict(AT.findall(x))
                        if d.get('stop','')[:12]>agora and 'channel' in d: C[d['channel']]+=1
                    if not z: break
        except Exception as ex: print('AVISO: nomes de',f,'ignorados:',ex)
    return N,C
ORDEM=['rv','dm','zt','m3','gr','nz','talk','ww','fz','org','pw']
def ligar(rows,ch,cont,grupos,agora,excluir=()):
    IDX=collections.defaultdict(list); CALL={}
    def junta(cc,nomes,src,cid,n,base):
        for nm in nomes:
            for nv,k in chaves(nm,cc):
                v=(base,-n,src,cid)
                if v not in IDX[(cc,k)]: IDX[(cc,k)].append(v)
    for c in ch.values():
        i=c['id']; n=cont.get(i,0)
        if n<4: continue
        b,_,s=i.rpartition('.'); cc=SUF.get(s,s)
        if s=='us_locals1':
            m=re.match(r'^([KW][A-Z]{2,3})(-(DT|CD|LD|TV))?\.',i)
            if m and m[1] not in CALL: CALL[m[1]]=i
            continue
        junta(cc,set(c['names'])|{b.replace('.',' ')},'',i,n,0)
    for g,fs in grupos.items():
        cc=re.split(r'[-.]',g)[-1]; cc=SUF.get(cc,cc); N,C=nomes_extra(fs,agora); o=1+next((j for j,p in enumerate(ORDEM) if g.startswith(p)),9)
        for cid,n in C.items():
            if n>=4: junta(cc,N.get(cid) or {re.split(r'[.@]',html.unescape(cid))[0]},g,cid,n,o)
    R={}
    for r in rows:
        k=r['id'] or r['name']; cc=pais(r)
        if not k or k in R or k in excluir or not cc or not r['name']: continue
        oeste=bool(re.search(r'(?i)\b(west|pacific)\b',r['name'])); ach=[]
        for nv,c in chaves(r['name'],cc):
            v=[x for x in IDX.get((cc,c),()) if bool(re.search(r'(?i)west|pacific',x[3]))==oeste or x[2]]
            if nv==2: v=[x for x in v if len({y[3] for y in v if y[2]==x[2]})==1]   # nivel 2 so se nao houver duvida
            for x in sorted(v):
                if (x[2],x[3]) not in [(a,b) for a,b,_ in ach]: ach.append((x[2],x[3],nv))
        if not ach and cc=='us' and not re.search(r'(?i)\bD[2-9]\b|\b\d+\.[2-9]\b|24/7',r['name']):
            m=[z for z in re.findall(r'\b([KW][A-Z]{2,3})\b',re.sub(r'^[^|]*\|','',r['name'])) if z in CALL]
            if len(set(m))==1: ach=[('',CALL[m[0]],1)]
        if ach: ach.sort(key=lambda z:z[2]); R[k]=ach
    return R
