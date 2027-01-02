import json, collections, subprocess, gzip, re, sys, datetime as dt, argparse
ap=argparse.ArgumentParser(description='Constroi o EPG ajustado a playlist (nao altera a M3U)')
ap.add_argument('--epg',required=True,help='EPG de origem (.xml.gz)')
ap.add_argument('--saida',default='EPG_playlist1.xml.gz')
ap.add_argument('--inicio',default=None,help='AAAA-MM-DD (por defeito: hoje)')
ap.add_argument('--anterior',default=None,help='EPG publicado antes: preenche com programas reais as horas que a origem ja apagou')
ap.add_argument('--dias',type=int,default=10,help='dias de guia (hoje incluido); cada canal vai ate onde as fontes chegarem')
ap.add_argument('--dias-reserva',type=int,default=3,help='dias de reserva nos canais sem guia nenhum')
ap.add_argument('--extra',default=None,help='pasta com guias de mais dias (fontes_extra.py); so prolongam canais cujo horario coincide')
ap.add_argument('--agora',default=None,help='AAAA-MM-DDTHH:MM em UTC, so para testes')
ARGS=ap.parse_args()
INICIO=dt.datetime.strptime(ARGS.inicio,'%Y-%m-%d') if ARGS.inicio else dt.datetime.combine(dt.date.today(),dt.time())
from xml.sax.saxutils import escape, quoteattr
from ph3 import strip_name, category, event_info, fixb
from translit import tr, ANY
from categorias import cat
ch={c['id']:c for c in json.load(open('epg_ch.json'))}
logo={}
for r in json.load(open('all.json')):
    if r['logo']:
        for k in (r['id'],r['name']):
            if k: logo.setdefault(k,r['logo'])
out={}
pt=json.load(open('match.json')); ok=[x for x in pt if not x['skip'] and x['ok']]
votes=collections.defaultdict(collections.Counter)
for x in ok:
    if x['id']: votes[x['id']][x['epg']]+=1
for k,v in votes.items():
    e=v.most_common(1)[0][0]; out[k]=(e,[next(x['name'] for x in ok if x['id']==k and x['epg']==e)])
for x in ok:
    if x['name'] and x['name'] not in out: out[x['name']]=(x['epg'],[x['name']])
M34=json.load(open('match3.json'))+json.load(open('match4.json'))
EXN=set(json.load(open('extra_map.json')).get('none',[]))
for x in M34:
    if x['name'] in EXN: x['epg']=None
for x in M34:
    if x['name']=='PRIME| SPORTDIGITAL DE ᴿᴬᵂ': x['epg']='sportdigital.Fussball.de'
MA=json.load(open('match_all.json'))
v2=collections.defaultdict(collections.Counter); nm2={}
for src in (M34,MA):
    tmp=collections.defaultdict(collections.Counter)
    for x in src:
        if not x.get('epg'): continue
        for k in ([x['id']] if x['id'] else [])+([x['name']] if not x['id'] and x['name'] else []):
            if k in out: continue
            tmp[k][x['epg']]+=1; nm2.setdefault(k,x['name'])
    for k,v in tmp.items(): out[k]=(v.most_common(1)[0][0],[nm2[k]])
# canais sem tvg-id com nome igual a outro canal já tratado: também por nome
for x in M34+MA:
    if x.get('epg') and x['id'] and x['name'] and x['name'] not in out and x['id'] not in out: out[x['name']]=(x['epg'],[x['name']])
OVK={'CA| BENFICA TV': 'BTV1.HD.pt', 'ziggosport.nl': 'Ziggo.Sport.1.nl', 'ZiggoSport.nl': 'Ziggo.Sport.1.nl', 'ziggosportvoetbal.nl': 'Ziggo.Sport.2.nl', 'ziggosportgolf.nl': 'Ziggo.Sport.3.nl', 'ziggosportracing.nl': 'Ziggo.Sport.3.nl', 'ziggosporttennis.nl': 'Ziggo.Sport.4.nl', 'ziggosportdocu.nl': 'Ziggo.Sport.5.nl', 'ziggotv.nl': 'Ziggo.TV.nl', 'NL| ZIGGO SPORT HD': 'Ziggo.Sport.1.nl', 'NL| ZIGGO SPORT 1 HD': 'Ziggo.Sport.1.nl', 'NL| ZIGGO SPORT LQ': 'Ziggo.Sport.1.nl', 'T2| ZIGGO SPORT ᴿᴬᵂ': 'Ziggo.Sport.1.nl', 'NL| ZIGGO SPORT TOTTAL ᴿᴬᵂ': 'Ziggo.Sport.Totaal.nl', 'NL| ZIGGO SPORT TOTTAL ᵁᴸᵀᴿᴬ ᴿᴬᵂ': 'Ziggo.Sport.Totaal.nl', 'NL| ZIGGO SPORT 2 HD': 'Ziggo.Sport.2.nl', 'NL| ZIGGO SPORT 2 LQ': 'Ziggo.Sport.2.nl', 'T2| ZIGGO SPORT 2 ᴿᴬᵂ': 'Ziggo.Sport.2.nl', 'NL| ZIGGO SPORT 3 HD': 'Ziggo.Sport.3.nl', 'NL| ZIGGO SPORT 3 LQ': 'Ziggo.Sport.3.nl', 'T2| ZIGGO SPORT 3 ᴿᴬᵂ': 'Ziggo.Sport.3.nl', 'NL| ZIGGO SPORT 4 HD': 'Ziggo.Sport.4.nl', 'NL| ZIGGO SPORT 4 LQ': 'Ziggo.Sport.4.nl', 'T2| ZIGGO SPORT 4 ᴿᴬᵂ': 'Ziggo.Sport.4.nl', 'NL| ZIGGO SPORT 5 HD': 'Ziggo.Sport.5.nl', 'NL| ZIGGO SPORT 5 LQ': 'Ziggo.Sport.5.nl', 'T2| ZIGGO SPORT 5 ᴿᴬᵂ': 'Ziggo.Sport.5.nl', 'NL| ZIGGO SPORT 6 HD': 'Ziggo.Sport.6.nl', 'NL| ZIGGO SPORT 6 LQ': 'Ziggo.Sport.6.nl', 'T2| ZIGGO SPORT 6 ᴿᴬᵂ': 'Ziggo.Sport.6.nl'}
for k,e in OVK.items(): out[k]=(e,[k])
EX=json.load(open('extra_map.json'))
for k,e in EX['bbc'].items(): out[k]=(e,[k])
for k,e in EX.get('bein',{}).items(): out[k]=(e,[k])
for k,e in EX.get('es',{}).items(): out[k]=(e,[k])
for k,e in EX['cand'].items():
    if k not in out: out[k]=(e,[k])
for r in json.load(open('all.json')):
    if r['id'] and r['id'] not in out and r['name'] in out and r['id']!='OutTV.ca': out[r['id']]=(out[r['name']][0],[r['name']])
# canais que perderam o tvg-id ou mudaram de nome: recupera a associacao pelo numero do stream
import os
_mapa=json.load(open('mapa_streams.json')) if os.path.exists('mapa_streams.json') else {}
_rec=0
for r in json.load(open('all.json')):
    k=r['id'] or r['name']; e=_mapa.get(r.get('sid',''))
    if k and e and e in ch and k not in out and not (r['id'] and r['id'] in out):
        out[k]=(e,[r['name'] or k]); _rec+=1
print('associacoes recuperadas pelo numero do stream',_rec)
for k in EX.get('drop',[]): out.pop(k,None)
# correcoes verificadas (mandam sobre tudo o resto); valor null = sem guia, fica com reserva
_nome={}
for r in json.load(open('all.json')): _nome.setdefault(r['id'] or r['name'],r['name'])
for k,e in EX.get('fix',{}).items():
    if e and e in ch: out[k]=(e,[_nome.get(k) or k])
    elif not e: out.pop(k,None)
# canais ainda sem guia: procura o mesmo nome, no mesmo pais, na origem e nas fontes extra (ligar.py)
import glob
def grupos_extra():
    G=collections.defaultdict(list)
    for f in sorted(glob.glob(os.path.join(ARGS.extra,'*.gz'))): G[os.path.basename(f).split('__')[0].replace('.xml.gz','')].append(f)
    return G
TEM_EXTRA=bool(ARGS.extra and os.path.isdir(ARGS.extra)); NOVAS={}
if TEM_EXTRA:
    try:
        from ligar import ligar
        from tipos import kind_of
        _cont={}
        for l in open('prog_counts.txt'):
            a_,i_=l.split(None,1); _cont[i_.strip()]=int(a_)
        _sem=[r for r in json.load(open('all.json')) if not (r['id'] in out or r['name'] in out) and kind_of(r)=='canal']
        _fora=EXN|set(EX.get('drop',[]))|{k for k,e in EX.get('fix',{}).items() if not e}
        _ag=(ARGS.agora or dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M')); _ag=re.sub(r'\D','',_ag)[:12]
        _nm={}
        for r in _sem: _nm.setdefault(r['id'] or r['name'],r['name'])
        for k,v in ligar(_sem,ch,_cont,grupos_extra(),_ag,_fora).items():
            g_,i_,_=v[0]; NOVAS[k]=[_nm[k],g_ or 'origem',i_]; out[k]=(f'@{g_}|{i_}' if g_ else i_,[_nm[k]])
        json.dump(NOVAS,open('ligacoes_novas.json','w'),ensure_ascii=False,indent=0)
    except Exception as ex: print('AVISO: ligacao por nome ignorada:',type(ex).__name__,ex)
    print('canais ligados por nome e pais',len(NOVAS),dict(collections.Counter(v[1] for v in NOVAS.values())))
PH=[]; used=set(out)
def cat2(g,n):
    if g.startswith('18|'): return 'Adultos'
    return category(g,n)
def addph(r,kind,title,sub,cat):
    for k in ([r['id']] if r['id'] else [])+([r['name']] if r['name'] else []):
        if k in used: continue
        used.add(k); PH.append((k,r['name'] or title,kind,title,sub,cat))
for x in pt:
    if (not x['skip'] and not x['ok']) or x['skip']=='canal 24/7':
        addph(x,'canal',strip_name(x['name'] or x['title']),'24/7' if x['skip']=='canal 24/7' else '',category(x['group'],x['name'] or ''))
    elif x['skip']=='evento PPV':
        t,s=event_info(x['name'] or x['title']); addph(x,'evento',fixb(t),fixb(s),'Desporto')
for x in M34+MA:
    if x.get('epg') or x['kind']=='cabecalho': continue
    nm=x['name'] or x['title']
    if x['kind']=='evento':
        t,s=event_info(nm); addph(x,'evento',fixb(t),fixb(s),'Desporto' if re.search(r'(?i)\bvs\b|PPV|SPORT|LEAGUE|PLAY|EVENT|FOOTBALL|SOCCER',x['group']+' '+nm+' '+t) and not x['group'].startswith('18|') else cat2(x['group'],nm))
    elif x['kind']=='radio':
        addph(x,'canal',strip_name(nm),'Rádio','Rádio')
    else:
        addph(x,'canal',strip_name(nm),'24/7' if x['kind']=='247' else '',cat2(x['group'],nm))
json.dump({k:v[0] for k,v in out.items()},open('real_keys.json','w'),ensure_ascii=False)
for k in EX.get('drop',[]):
    if k not in used: used.add(k); PH.append((k,k,'canal',strip_name(k),'',category('',k)))
# canais novos ou com nome mudado desde a ultima associacao: reserva automatica
from tipos import kind_of
_nv=collections.Counter()
for r in json.load(open('all.json')):
    k=r['id'] or r['name']
    if not k or k in used or (r['id'] and r['id'] in out) or r['name'] in out or r['name'] in used: continue
    kd=kind_of(r); nm=r['name'] or r['title']
    if kd=='cabecalho': continue
    if kd=='evento':
        t,s=event_info(nm); addph(r,'evento',fixb(t),fixb(s),'Desporto' if re.search(r'(?i)\bvs\b|PPV|SPORT|LEAGUE|PLAY|EVENT|FOOTBALL|SOCCER',r['group']+' '+nm+' '+t) and not r['group'].startswith('18|') else cat2(r['group'],nm))
    elif kd=='radio': addph(r,'canal',strip_name(nm),'Rádio','Rádio')
    else: addph(r,'canal',strip_name(nm),'24/7' if kd=='247' else '',cat2(r['group'],nm))
    _nv[kd]+=1
print('reservas para canais novos/renomeados',dict(_nv))
HDRS=0
for r in json.load(open('all.json')):
    nm=r['name'] or r['title'] or ''
    if re.search(r'#{3,}',nm) and nm not in used:
        lab=re.sub(r'[#\s]+',' ',nm).strip()
        if not lab: continue
        used.add(nm); PH.append((nm,nm,'canal','━━━ '+lab+' ━━━','',category(r['group'],lab))); HDRS+=1
print('cabecalhos',HDRS)
_rows=json.load(open('all.json')); _ids=set(r['id'] for r in _rows if r['id']); _nm=collections.defaultdict(list)
for r in _rows: _nm[r['name']].append(r)
_all=set(out)|set(p[0] for p in PH)
_keep=set(EX.get('fix',{}))|set(OVK)|set(EX.get('bbc',{}))|set(EX.get('es',{}))|set(EX.get('bein',{}))
def _redund(k): return k not in _keep and k not in _ids and (k not in _nm or all(r['id'] and r['id'] in _all for r in _nm[k]))
_n0=len(out)+len(PH)
out={k:v for k,v in out.items() if not _redund(k)}; PH=[p for p in PH if not _redund(p[0])]
print('chaves redundantes removidas',_n0-len(out)-len(PH))
need=collections.defaultdict(list)
for k,(e,_) in out.items(): need[e].append(k)
# a origem pode retirar canais de um dia para o outro: nao para, esses ficam com reserva ate voltarem
_falta=sorted(set(e for e,_ in out.values() if e not in ch and e[:1]!='@'))
if _falta: print('AVISO:',len(_falta),'canais ja nao existem na origem (ficam com reserva):',', '.join(_falta[:60]))
print('canais com EPG real',len(out),'| reservas',len(PH),collections.Counter(p[2] for p in PH))
fix=lambda u:re.sub(r'(format=image/png)\.pt$',r'\1',u)
w=gzip.open(ARGS.saida,'wt',encoding='utf-8',compresslevel=9)
w.write('<?xml version="1.0" encoding="UTF-8"?>\n<tv generator-info-name="EPG playlist1">\n')
for k,(e,names) in sorted(out.items(),key=lambda t:t[0].lower()):
    c=ch.get(e) or {'names':[],'icons':[]}; x=f'<channel id={quoteattr(k)}>'
    # o display-name tem de ser igual ao tvg-name da playlist (o Televizo associa por ele); a versao em letras latinas vai a seguir
    for n in dict.fromkeys([k]+list(names)+[tr(n) for n in names]): x+=f'<display-name>{escape(n)}</display-name>'
    ic=fix(c['icons'][0]) if c['icons'] and c['icons'][0] else logo.get(k)
    if ic: x+='<icon src='+quoteattr(ic)+'/>'
    w.write(x+'</channel>\n')
for k,disp,*_ in sorted(PH,key=lambda p:p[0].lower()):
    x=f'<channel id={quoteattr(k)}>'+''.join(f'<display-name>{escape(n)}</display-name>' for n in dict.fromkeys([k,disp,tr(disp)]))
    if logo.get(k): x+='<icon src='+quoteattr(logo[k])+'/>'
    w.write(x+'</channel>\n')
CUT=b'20261212000000'
p=subprocess.Popen(['zcat',ARGS.epg],stdout=subprocess.PIPE,bufsize=1<<20)
rx=re.compile(rb'\bchannel="([^"]*)"'); RS=re.compile(rb'\bstart="([^"]*)"'); RE_=re.compile(rb'\bstop="([^"]*)"')
import html, unicodedata
def utc(s):
    s=s.decode(); d=dt.datetime.strptime(s[:14],'%Y%m%d%H%M%S'); o=s[14:].strip()
    if o: d-=dt.timedelta(hours=int(o[:3]),minutes=int(o[0]+o[3:5]))
    return d
CUTD=INICIO
from zoneinfo import ZoneInfo
LIS=ZoneInfo('Europe/Lisbon')
def lis(s):
    d=utc(s).replace(tzinfo=dt.timezone.utc).astimezone(LIS)
    return d.strftime('%Y%m%d%H%M%S ')+d.strftime('%z')
TT=re.compile(rb'<title[^>]*>(.*?)</title>',re.S); SB=re.compile(rb'<sub-title[^>]*>(.*?)</sub-title>',re.S); CT=re.compile(rb'<category[^>]*>(.*?)</category>',re.S); DS=re.compile(rb'<desc[^>]*>(.*?)</desc>',re.S)
needb={k.encode():[quoteattr(x).encode() for x in v] for k,v in need.items()}
def corpo_de(blk,srb):
    t=TT.search(blk); s=SB.search(blk); c=CT.search(blk)
    tt=t.group(1).strip() if t else b''; ss=s.group(1).strip() if s else b''; so=tt
    if ss and ss.lower()!=tt.lower() and ss.lower() not in tt.lower(): tt=(tt+b' \xc2\xb7 '+ss) if tt else ss
    def _fx(x):
        x=x.decode('utf-8','replace')
        if ANY.search(x): x=escape(tr(html.unescape(x),srb))
        return x
    body='<title>'+re.sub(r'\s+',' ',_fx(tt)).strip()+'</title>'
    if c:
        cg=cat(html.unescape(c.group(1).strip().decode('utf-8','replace')))
        if cg: body+='<category>'+cg+'</category>'
    return body,impressao(_fx(so or ss))
def impressao(t):
    # titulo reduzido (sem acentos, sinais nem maiusculas) para comparar guias diferentes
    t=unicodedata.normalize('NFKD',html.unescape(t)).lower().split(' \u00b7 ')[0]
    return re.sub(r'[^a-z0-9]','',t)[:10]
PROG=collections.defaultdict(list)
buf=None; n=0; drop=0; _mau=0; wrote=set(); IV=collections.defaultdict(list); TI=collections.defaultdict(dict)
DESVIO={k.encode():v for k,v in EX.get('desvio',{}).items()}
TRX=re.compile('[\u0370-\uFFFF]')
for raw in p.stdout:
    if buf is None:
        if b'<programme' not in raw: continue
        m=rx.search(raw)
        if not m: continue
        cid=m.group(1)
        if b'&' in cid: cid=html.unescape(cid.decode()).encode()
        if cid not in needb: continue
        a=RS.search(raw); b=RE_.search(raw)
        if not a or not b: _mau+=1; continue
        a=a.group(1); b=b.group(1)
        # erros de hora da propria origem: .lu e parte dos .rs (os marcados +0100) vem 1 h atrasados; DESVIO = casos isolados (minutos a somar)
        dv=-60 if cid.endswith(b'.lu') or (cid.endswith(b'.rs') and b'+0000' not in a) else DESVIO.get(cid,0)
        if dv:
            try: a,b=[(utc(z)+dt.timedelta(minutes=dv)).strftime('%Y%m%d%H%M%S +0000').encode() for z in (a,b)]
            except Exception: _mau+=1; continue
        srb=cid.endswith((b'.rs',b'.ba',b'.hr',b'.mk',b'.me'))
        try: skip=utc(b)<=CUTD-dt.timedelta(days=1) or utc(a)>=INICIO+dt.timedelta(days=ARGS.dias+1) or utc(b)<=utc(a)   # 1 dia de folga p/ corrigir guias com a data trocada
        except Exception: _mau+=1; continue      # horario invalido na origem
        if skip: drop+=1
        buf=[raw]; keys=needb[cid]
        if b'</programme>' not in raw: continue
    else:
        buf.append(raw)
        if b'</programme>' not in raw: continue
    if not skip:
        body,tit=corpo_de(b''.join(buf),srb)
        ua=utc(a); ub=utc(b)
        if ub-ua>dt.timedelta(hours=10): ub=ua+dt.timedelta(hours=3)
        PROG[cid].append((ua,ub,body,tit))
    buf=None
S=INICIO; END=INICIO+dt.timedelta(days=ARGS.dias)
AGORA=dt.datetime.strptime(ARGS.agora,'%Y-%m-%dT%H:%M') if ARGS.agora else dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
# ---- mais dias: cada canal das fontes extra so e usado se o horario E os titulos coincidirem com os do guia que ja temos ----
CHX=re.compile(rb'<channel[^>]*\bid="([^"]*)"[^>]*>(.*?)</channel>',re.S); DNX=re.compile(rb'<display-name[^>]*>(.*?)</display-name>',re.S)
def nomec(t):
    t=unicodedata.normalize('NFKD',html.unescape(t)).lower().replace('+','plus')
    return re.sub(r'[^a-z0-9]','',re.sub(r'\b(uhd|fhd|hd|sd|4k)\b','',re.sub(r'[._]',' ',t)))
Q15=dt.timedelta(minutes=15); EPOCA=dt.datetime(2020,1,1)
def le_extra(fs,so=None):
    P=collections.defaultdict(dict); NM=collections.defaultdict(set)
    for f in fs:
        try:
            with gzip.open(f) as h:
                resto=b''
                while True:
                    z=h.read(1<<22); resto+=z; ps=resto.split(b'</programme>'); resto=ps.pop()
                    for q in ps:
                        if b'<channel' in q:
                            for c,z2 in CHX.findall(q):
                                for y2 in DNX.findall(z2): NM[c].add(nomec(y2.decode('utf-8','replace')))
                        i=q.find(b'<programme')
                        if i<0: continue
                        q=q[i:]; cab=q[:q.find(b'>')]; c=rx.search(cab); a=RS.search(cab); b=RE_.search(cab)
                        if not (c and a and b) or (so is not None and c.group(1) not in so): continue
                        try: x,y=utc(a.group(1)),utc(b.group(1))
                        except Exception: continue
                        if y<=S or x>=END or y<=x or y-x>dt.timedelta(hours=10): continue
                        P[c.group(1)][x]=(y,q)
                    if not z: break
        except Exception as ex: print('AVISO: fonte extra ignorada:',f,ex)
    return P,NM
def data_trocada():
    """Guias que a origem publica com a data errada em 1 dia (ex.: canais .es em janeiro de 2027, 1 dia atrasados).
    So conta a comparacao com guias de operadores (rv, dm, talk); quando a origem se corrige, isto deixa de atuar sozinho."""
    T=collections.defaultdict(list); M={}; D1=dt.timedelta(days=1); TOL=dt.timedelta(minutes=5)
    for e,v in PROG.items():
        for x,_,_,t in v:
            if t: T[((x-EPOCA)//Q15,t)].append((e,x))
    for g,fs in grupos_extra().items():
        if not g.startswith(('rv-','dm-','talk')): continue
        for c,pr in le_extra(fs)[0].items():
            C=collections.defaultdict(set)
            for y,(_,q) in pr.items():
                t=impressao((TT.search(q) or SB.search(q) or [b'',b''])[1].decode('utf-8','replace'))
                if not t: continue
                for sh in (-1,0,1):
                    x=y-sh*D1; b=(x-EPOCA)//Q15
                    for j in (b-1,b,b+1):
                        for e,x2 in T.get((j,t),()):
                            if abs(x2-x)<=TOL: C[(e,sh)].add(x2)
            for (e,sh),z in C.items():
                m=M.setdefault(e,{-1:0,0:0,1:0}); m[sh]=max(m[sh],len(z))
    R={}; cc=lambda e:e.rsplit(b'.',1)[-1]; tot=collections.Counter(); mal=collections.Counter()
    for lim in ('pais','canal'):
        for e,m in M.items():
            sh=max((-1,1),key=lambda z:m[z]); k=m[sh]; dias=max(1,len(PROG[e]))
            if max(k,m[0])<10 or max(k,m[0])<.3*dias: continue
            if lim=='pais': tot[(cc(e))]+=1; mal[(cc(e),sh)]+=k>1.6*m[0]
            elif mal[(cc(e),sh)]>.25*tot[cc(e)] and tot[cc(e)]>=10:      # erro geral do pais
                if k>1.1*m[0]: R[e]=sh
            elif k>3*m[0] and k>.5*dias: R[e]=sh                          # canal isolado: so com prova muito forte
    return R
def estende():
    grupos=grupos_extra()
    IDX=collections.defaultdict(list); FIM={}; INIC={}; NOME=collections.defaultdict(set)
    for e,v in TI.items():
        for x,t in v.items():
            if t: IDX[((x-EPOCA)//Q15,t)].append((e,x))
        FIM[e]=max(y for _,y in IV[e]); INIC[e]=min(v)
        es=e.decode('utf-8','replace'); base,_,cc=es.rpartition('.'); cc=re.sub(r'(_locals)?\d*$','',cc); zs=[base]+ch.get(es,{}).get('names',[])
        if es[:1]=='@': cc=re.split(r'[-.]',es[1:].split('|')[0])[-1]; zs=[strip_name(z) for z in out[need[es][0]][1]]
        for z in zs: NOME[e].add((cc,nomec(z)))
    TOL=dt.timedelta(minutes=12); BEST={}
    for g,fs in grupos.items():
        P,NM=le_extra(fs); usados=0; pais=re.split(r'[-.]',g)[-1]
        for c,pr in P.items():
            imp={x:impressao((TT.search(q) or SB.search(q) or [b'',b''])[1].decode('utf-8','replace')) for x,(y,q) in pr.items()}
            ini=min(imp); fim=max(y for y,_ in pr.values()); V=collections.Counter(); EX0=collections.Counter(); DIF=collections.defaultdict(set)
            for x,t in imp.items():
                if not t: continue
                b=(x-EPOCA)//Q15; viu={}
                for j in (b-1,b,b+1):
                    for e,x2 in IDX.get((j,t),()):
                        if abs(x2-x)<=TOL: viu[e]=viu.get(e) or x2==x
                for e,cert in viu.items():
                    V[e]+=1; DIF[e].add(t)
                    if cert: EX0[e]+=1
            nomes=NM.get(c,())
            for e,v in V.items():
                if v<5 or len(DIF[e])<3 or fim<=FIM[e]+dt.timedelta(hours=1): continue
                com=sum(1 for x in imp if INIC[e]<=x<FIM[e]); meus=sum(1 for x in TI[e] if ini<=x<fim); base=max(com,meus)
                igual=any((pais,z) in NOME[e] for z in nomes if z)
                # mesmo canal = 65% dos titulos a mesma hora; com o mesmo nome e pais chega 35%
                if v<(.35 if igual else .65)*base: continue
                nota=(round(v/base,1),min(fim,END),EX0[e]/base)
                if e not in BEST or nota>BEST[e][0]: BEST[e]=(nota,[(x,y,q) for x,(y,q) in sorted(pr.items()) if y>FIM[e]],g); usados+=1
        print(f'  {g}: {len(P)} canais, {usados} aproveitaveis')
        del P
    nx=0; U=collections.Counter()
    for e,(nota,pr,g) in BEST.items():
        cur=FIM[e]; srb=srb_de(e); novo=False
        for x,y,q in pr:
            x=max(x,cur)
            if y-x<dt.timedelta(minutes=3): continue
            body,_=corpo_de(q,srb)
            if body.startswith('<title></title>'): continue
            A,B=[d.replace(tzinfo=dt.timezone.utc).astimezone(LIS).strftime('%Y%m%d%H%M%S %z') for d in (x,y)]
            for k in needb[e]: w.write(f'<programme start="{A}" stop="{B}" channel={k.decode()}>{body}</programme>\n'); nx+=1
            IV[e].append((x,y)); cur=y; novo=True
        if novo: U[g]+=1
    print('canais prolongados',sum(U.values()),'| programas acrescentados',nx,'|',dict(U))
# programas dos canais ligados por nome a uma fonte extra
def srb_de(e): return e.endswith((b'.rs',b'.ba',b'.hr',b'.mk',b'.me')) or bool(re.match(rb'@[a-z0-9]+-(rs|ba|hr|mk|me)\|',e))
if NOVAS:
    _g=collections.defaultdict(set)
    for e in needb:
        if e[:1]==b'@': a_,_,b_=e[1:].partition(b'|'); _g[a_.decode()].add(b_)
    for g_,ids in _g.items():
        for c,pr in le_extra(grupos_extra()[g_],ids)[0].items():
            e=b'@'+g_.encode()+b'|'+c; cur=None
            for x,(y,q) in sorted(pr.items()):
                if cur and x<cur: x=cur
                if y-x<dt.timedelta(minutes=2): continue
                body,tit=corpo_de(q,srb_de(e))
                if not body.startswith('<title></title>'): PROG[e].append((x,y,body,tit)); cur=y
TROCA=data_trocada() if TEM_EXTRA else {}
if TROCA: print('guias com a data errada em 1 dia na origem, corrigidos:',len(TROCA),dict(collections.Counter((e.rsplit(b'.',1)[-1].decode(),v) for e,v in TROCA.items())))
fl=lambda d:d.replace(tzinfo=dt.timezone.utc).astimezone(LIS).strftime('%Y%m%d%H%M%S %z')
for cid,v in PROG.items():
    d=dt.timedelta(days=TROCA.get(cid,0))
    for ua,ub,body,tit in v:
        ua+=d; ub+=d
        if ub<=CUTD or ua>=END: continue
        IV[cid].append((ua,ub)); TI[cid][ua]=tit; A=fl(ua); B=fl(ub)
        for k in needb[cid]: w.write(f'<programme start="{A}" stop="{B}" channel={k.decode()}>{body}</programme>\n'); n+=1
PROG.clear()
if TEM_EXTRA: estende()
m=0
for k,disp,kind,t,s,c in PH:
    ka=quoteattr(k); body=f'<title>{escape(tr(t+(" · "+s if s and s.lower() not in t.lower() else "")))}</title><category>{escape(c)}</category>'
    for d in range(ARGS.dias_reserva):
        a=S+dt.timedelta(days=d); b=a+dt.timedelta(days=1)
        w.write(f'<programme start="{a:%Y%m%d%H%M%S} +0000" stop="{b:%Y%m%d%H%M%S} +0000" channel={ka}>{body}</programme>\n'); m+=1
MIN=dt.timedelta(minutes=30); g=0
# 1) falhas de cada canal com guia real
FAL={}; RES={}
for k,(e,names) in out.items():
    nm=tr(strip_name(names[0] or k))
    RES[k]=f'<title>{escape(nm)}</title><category>{escape(category("",names[0] or k))}</category>'
    cur=S; gaps=[]
    for x,y in sorted(IV.get(e.encode(),[])):
        if x-cur>=MIN: gaps.append((cur,x))
        if y>cur: cur=y
    if END-cur>=MIN: gaps.append((cur,END))
    if gaps: FAL[k]=gaps
# 2) memoria: programas reais da edicao anterior que caem nessas falhas
MEM={}; rec=0
if ARGS.anterior and os.path.exists(ARGS.anterior):
    ok={}; tot={}
    PL=re.compile(r'<programme start="([^"]+)" stop="([^"]+)" channel="([^"]*)">(.*?)</programme>')
    try:
        with gzip.open(ARGS.anterior,'rt',encoding='utf-8') as fa:
            for l in fa:
                for pa,pb,pk,corpo in PL.findall(l):
                    k=html.unescape(pk)
                    if k not in FAL or out[k][0].encode() in TROCA: continue
                    x=utc(pa.encode()); y=utc(pb.encode())
                    if y<=S or corpo.split('</title>')[0]==RES[k].split('</title>')[0]: continue      # antigo ou reserva
                    if any(x<b and y>a for a,b in FAL[k]): MEM.setdefault(k,[]).append((x,y,corpo))
                    else:
                        tot[k]=tot.get(k,0)+1
                        if TI.get(out[k][0].encode(),{}).get(x)==impressao(corpo[7:].split('</title>')[0]): ok[k]=ok.get(k,0)+1
        # se o canal mudou de guia, os horarios antigos nao batem certo: nao se aproveita
        for k in list(MEM):
            if tot.get(k,0)>=3 and ok.get(k,0)<.5*tot[k]: del MEM[k]
    except Exception as ex: print('AVISO: edicao anterior ignorada:',ex); MEM={}
# 3) escreve: primeiro a memoria, depois a reserva no que ainda faltar
for k,gaps in FAL.items():
    ka=quoteattr(k); body=RES[k]; resto=[]; ant=sorted(MEM.get(k,()),key=lambda z:z[:2])
    for a,b in gaps:
        cur=a
        for x,y,corpo in ant:
            x=max(x,cur); y=min(y,b)
            if y-x<dt.timedelta(minutes=3): continue
            if x-cur>=MIN: resto.append((cur,x))
            w.write(f'<programme start="{x:%Y%m%d%H%M%S} +0000" stop="{y:%Y%m%d%H%M%S} +0000" channel={ka}>{corpo}</programme>\n'); rec+=1; cur=y
        if b-cur>=MIN: resto.append((cur,b))
    for a,b in resto:
        # reserva so nas proximas 24 h: o leitor guarda o que ja recebeu, e uma reserva longa tapava depois os programas verdadeiros
        a=max(a,AGORA.replace(minute=0,second=0,microsecond=0)); b=min(b,AGORA+dt.timedelta(hours=24))
        while a<b:
            nxt=min(b,dt.datetime(a.year,a.month,a.day)+dt.timedelta(days=1))
            w.write(f'<programme start="{a:%Y%m%d%H%M%S} +0000" stop="{nxt:%Y%m%d%H%M%S} +0000" channel={ka}>{body}</programme>\n'); m+=1; g+=1
            a=nxt
print('programas recuperados da edicao anterior',rec,'em',len(MEM),'canais')
print('blocos de preenchimento',g,'| programas com horario invalido ignorados',_mau)
w.write('</tv>\n'); w.close(); print('programas reais',n,'(antigos removidos',drop,') | reserva',m)
