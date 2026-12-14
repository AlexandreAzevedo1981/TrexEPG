import re, json
SUP=dict.fromkeys(map(ord,'ᴴᴰᴿᴬᵂᴳᴼᴸᵁˢᶠᵖ⁶⁰ᶜᶦᵗʸⱽᴵᴾᵘᵉʳ³²¹ⁿ'),None)
UP=set('TV HD UHD IRIB KINO NESN US USA UK NBA NFL NHL MLB MLS WWE UFC AEW CBS NBC ABC FOX CW PBS ESPN BBC CNN MSNBC HBO AMC TNT TBS USA BET MTV VH1 CMT TLC HGTV DIY ION QVC HSN NHK RT DW CNBC FX FXX FXM IFC SEC ACC BTN B1G NCAA NCAAF NCAAB WNBA MILB AHL OHL WHL QMJHL CBC CTV TSN TVA RDS SN SN1 TVE TV3 ETB DAZN M+ F1 GP II III IV LA NY DC AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY PPV UEFA FIFA NASCAR PGA LPGA ATP WTA AFL NRL CNN TYC ID OWN WGN KTLA BYU UFL NWSL IBJJF ESPN+ SN+ TSN+ P+ FLSP EWTN TBN TYT NPR AXS PPV'.split())-set('DE IN ME OR LA OK HI CO OH MA'.split())
LOW=set('of the and a an in on at for to de del la las los el y e da do dos das vs'.split())
COMMON=set('AIR THE AND ONE TWO SIX TEN BOX MAX FUN ART NEW OUR MY ALL BIG RED SKY GO JOY SUN STAR MIX HIT HITS TOP POP OLD GOD WAR LIFE DE LA EL LOS LAS DA DO DI DU LE ET EN UND DER DIE DAS VON VAN DEN HET UNA UNO DOS TRE ZEE YES ON TO OF IN AT BY AN IS IT NO SI JA NA MI TU SU TE HER HIS KID KIDS CAR DOG CAT MOM DAD LOVE AMO MAS MÁS PER CON SIN SUR NOR OST WEST EST ZON ZONE GOLD KINO FILM HUB LAB CUP AUTO RAI RIA'.split())
def tcase(s):
    if re.search(r'[a-z]',s): return s
    out=[]
    for i,w in enumerate(s.split()):
        core=re.sub(r'[^A-Z0-9+&\-]','',w)
        if core in UP or re.fullmatch(r'[KW][A-Z]{2,3}(-[A-Z0-9]+)?',core) or re.search(r'\d',core) and len(core)<=5: out.append(w)
        elif i>0 and w.lower() in LOW: out.append(w.lower())
        elif re.fullmatch(r'[A-Z]{2,3}',core) and core not in COMMON: out.append(w)
        else:
            lw=w.lower(); i0=next((j for j,ch_ in enumerate(lw) if ch_.isalpha()),0); out.append(lw[:i0]+lw[i0:i0+1].upper()+lw[i0+1:])
    return ' '.join(out)
def fixb(t): return re.sub(r'(?i)\bbein\b','beIN',t)
def strip_name(n):
    n=n.translate(SUP).replace('_',' ')
    if '|' in n: n=n.rsplit('|',1)[1]                 # US| / PRIME| / UT| CIDADE|
    n=re.sub(r'^\s*[A-Z]{2,3}\s*:\s*','',n)
    n=re.sub(r'(?i)\b(UHD|FHD|HD|SD|LQ|HEVC|H265|RAW|VIP|4K|8K|3840P|1920P|1080P|720P|60FPS|50FPS|\(D\)|\(NA\))\b','',n)
    n=re.sub(r'(?i)^24/7\s*','',n); n=re.sub(r'(?i)^XXX\s*-\s*','',n); n=re.sub(r'(?i)\b(UHD|4K|HDR|NM)\b','',n); n=re.sub(r'(\s*/)+\s*(?=$|\s)',' ',n); n=re.sub(r'\s*\[[^\]]*\]','',n); n=re.sub(r'\s*/\s*\+?\s*$','',n)
    n=re.sub(r'\s{2,}',' ',n).strip(' -|:')
    return fixb(tcase(n))
def category(g,n):
    s=(g+' '+n).upper()
    if re.search(r'RADIO|RÁDIO|\bFM\b|\d{2,3}[.,]\d\b',s): return 'Rádio'
    for k,v in ((r'NEWS|NOTICIA|SPECTRUM|NACHRICHTEN|NIEUWS','Notícias'),(r'KIDS|CARTOON|INFANTIL|NI[ÑN]OS|FAMILY|DISNEY JR|NICK|KINDER|BAMBINI','Infantil'),
                (r'LEAGUE|\bEPL\b|\bEFL|\bPL\b|HIGHLIGHTS|CRICKET|RUGBY|HOCKEY|HANDBOLL|INNEBANDY|\bVS\b|SPORT|ESPN|NFL|NBA|WNBA|MLB|MILB|NHL|HOCKEY|SOCCER|FOOTBALL|DAZN|FLO|TENNIS|F1|MOTOGP|FIFA|BTN|B1G|LIGA|DEPORTE|NCAA|MLS|FITE|TRILLER|VICTORY|DIRTVISION|AHL|OHL|WHL|QMJHL|TSN|SPORTSNET|NFHS|STAN|BOXING|UFC|WWE|GOLF|RACING|TOROS|CALCIO|BUNDESLIGA|SERIE A|ZIGGO|SPORT','Desporto'),
                (r'RELIGI|BIBLIC','Religião'),(r'MUSIC|MUSICA','Música'),(r'MOVIE|CINE|AFLAM|PEL[IÍ]CULA|FILM|ESTRENO|PREMIERE|STORE|KINO|PRIMAFILA','Filmes'),
                (r'DOCUMENT|NATURE|RELAX|DOKU','Documentários'),(r'24/7|SERIES|SHOWS|DRAMA|COMEDY|CRIME|REALITY|SCI-FI','Séries')):
        if re.search(k,s): return v
    return 'Entretenimento'
def event_info(name):
    raw=name.translate(SUP)
    m0=re.match(r'^\s*:\s*(.+)$',raw)
    if m0: return 'Sem evento agendado', re.sub(r'\s{2,}',' ',m0.group(1)).strip()
    m1=re.match(r'^(.+?)\s*@\s*[A-Z][a-z]{2}\s+\d+\s+\d{1,2}:\d{2}(?:\s*[AP]M)?\s*:\s*(.+?)\s*$',raw)
    if m1: return clean_ev(m1.group(1)), re.sub(r'\s{2,}',' ',m1.group(2))
    if re.search(r'(?i)no event|\(2098-',raw):
        lab=re.findall(r'[A-Z]{2}:\s*([^|]+?)\s*$',raw) or [x for x in re.findall(r'\(([^)]+)\)',raw) if not re.fullmatch(r'[A-Z]{2}|\d{4}-.*',x)] or [raw.split('|')[0]]
        l=re.sub(r'(?i)\s*-?\s*no event streaming( now)?\s*-?','',re.sub(r'^[A-Z]{2}:\s*','',lab[0])).strip(' -')
        return 'Sem evento agendado', tcase(l)
    me=re.match(r'^\s*ENDED\s*\|\s*([^|]+)',raw,re.I)
    if me: return 'Terminado · '+clean_ev(me.group(1)), ''
    m=re.match(r'^\s*[A-Z]{2}\s*\(([^)]+)\)\s*\|\s*(.+?)\s*(\(\d{4}-\d\d-\d\d[^)]*\))?\s*$',raw)   # US (ESPN+ 056) | title (date)
    if m: return clean_ev(m.group(2)), m.group(1)
    m=re.match(r'^\s*\(([^)]+)\)\s*\|\s*(.+?)\s*(\(\d{4}-\d\d-\d\d[^)]*\))?\s*$',raw)          # (FLSP 021) | title
    if m: return clean_ev(m.group(2)), m.group(1)
    m=re.match(r'^\s*[A-Z]{2}\s*\(([^)]+)\)\s*(.+)$',raw)
    if m: return clean_ev(m.group(2)), m.group(1)
    parts=[p.strip() for p in raw.split('|')]
    if len(parts)>=3:
        keep=[p for p in parts if p and not re.fullmatch(r'(?i)(live|next|upcoming|all|8k exclusive|\d{1,2}-\d{1,2}-\d{4}|\d{4}-\d\d-\d\d|\d{1,2}:\d{2}.*|\(gmt\))',p)]
        lab=[p for p in keep if re.match(r'^[A-Z]{2}:\s',p)]
        body=[p for p in keep if p not in lab]
        if body: return clean_ev(body[0]), (body[1] if len(body)>1 else (re.sub(r'^[A-Z]{2}:\s*','',lab[0]) if lab else ''))
    m=re.match(r'^(.+?)\s*@\s*[A-Z][a-z]{2}\s+\d+.*?:\s*(.+?)\s*$',raw)                              # X vs Y @ Nov 19 4:00 PM :Disney+ USA 76
    if m: return clean_ev(m.group(1)), m.group(2)
    return strip_name(raw), ''
def clean_ev(t):
    t=re.sub(r'\[\d+\]','',t); t=t.replace('_ ',', ').replace('_',' ').replace('`',"'")
    t=re.sub(r'\s{2,}',' ',t).strip(' -|:')
    return tcase(t)
if __name__=='__main__':
    r=json.load(open('match3.json'))
    import random; random.seed(11)
    for x in random.sample([x for x in r if x['kind']=='evento' and not x['epg']],25): print(repr(x['name'][:70]),'=>',event_info(x['name']))
    for x in random.sample([x for x in r if x['kind'] in ('canal','247') and not x['epg']],25): print(repr(x['name'][:60]),'=>',strip_name(x['name']),'|',category(x['group'],x['name']))
