import json, re, unicodedata
pt=json.load(open('pt.json')); ch=json.load(open('epg_ch.json'))
cnt={}
for l in open('prog_counts.txt'):
    n,i=l.strip().split(' ',1); cnt[i]=int(n)
Q=r'\b(uhd|fhd|hd|sd|4k|8k|hevc|h265|h264|raw|1080p?|720p?|50fps|60fps|vip|gold|backup|alt|exclusive|plus\+?)\b'
SUP=dict.fromkeys(map(ord,'ᴴᴰᴿᴬᵂᴳᴼᴸᵁˢᶠᵖ⁶⁰'),None)
def norm(s):
    s=s.translate(SUP)
    s=unicodedata.normalize('NFKD',s); s=''.join(c for c in s if not unicodedata.combining(c)).lower()
    s=re.sub(r'\[.*?\]|\(.*?\)','',s)
    s=s.replace('+',' plus ')
    s=re.sub(Q,' ',s)
    return re.sub(r'[^a-z0-9]','',s)
def clean_m3u(n):
    n=re.sub(r'^[A-Z]{2,4}\s*[|:]\s*','',n.strip())
    return n
ALIAS={'rtp3':'rtpnoticias','rtpnoticias':'rtpnoticias','eleven':'dazn','sportv':'sporttv','tvi24':'cnnportugal',
 'sporttvplus':'sporttvplus','rtpi':'rtpinternacional','sicinternational':'sicinternacional','tvcinetop':'tvcinetop',
 'tvcine1':'tvcinetop','tvcine2':'tvcineedition','tvcine3':'tvcineemotion','tvcine4':'tvcineaction','foxlife':'starlife',
 'fox':'starchannel','foxmovies':'starmovies','foxcrime':'starcrime','foxcomedy':'starcomedy','historia':'canalhistoria',
 'history':'canalhistoria','ngc':'nationalgeographic','natgeo':'nationalgeographic','natgeowild':'nationalgeographicwild',
 'mtv':'mtvportugal','sporting':'sportingtv','benficatv':'btv1','btv':'btv1','canalpanda':'canalpanda','panda':'canalpanda',
 'tvireality':'tvireality','sicmulher':'sicmulher','abola':'abolatv','idinvestigation':'idinvestigationdiscovery','investigationdiscovery':'idinvestigationdiscovery',
 'discoverychannel':'discovery','e':'eentertainment','eentertainment':'eentertainment','syfy':'syfy','tcv':'tcvinternacional','tcvinternacional':'tcvinternacional',
 'ftv':'ftv','fashiontv':'ftv','zapviva':'zapviva','tpa':'tpanoticias','canal11':'canal11','11':'canal11','tviinternational':'tviinternacional','rtpint':'rtpinternacional','tveinternational':'tvei',
 'caceaepesca':'cacaepesca','cacavision':'cacaepesca','afromusic':'afromusicchannel','recordeuropa':'record','tvrecord':'record',
 'globointernational':'globo','globomeo':'globo','tcvcabo':'tcvinternacional','tcvnacional':'tcvinternacional','tcvnews':'tcvinternacional',
 'ksic':'sick','food':'foodnetwork','nautical':'nauticalchannel','dwnews':'dw','tvcalicia':'tvgalicia','canalporto':'portocanal',
 '180music':'canal180','parlamento':'artv','cancaonovaaovivo':'cancaonova','tvirealitymosaico':'tvireality','tvirealitycamera1':'tvireality',
 'tvirealitycamera2':'tvireality','tvirealitycamera3':'tvireality','tvirealitycamera4':'tvireality','rtp3madeira':'rtpmadeira',
 'tviinternacional':'tviinternacional','tvificcao':'tvificcao','lollykids':'lollykids','tpa1':'tpa1','tpainternatiocal':'tpainternacional'}
# index EPG
idx={}
for c in ch:
    for nm in set(c['names']+[c['id'].rsplit('.',1)[0].replace('.',' ')]):
        k=norm(nm)
        if k: idx.setdefault(k,[]).append(c)
def score(c):
    cc=c['id'].rsplit('.',1)[-1].lower()
    return (cnt.get(c['id'],0)>0, (cc=='pt')*4+(cc in('cv','ao','br'))*1, cnt.get(c['id'],0), bool(c['icons']))
def find(name):
    k=norm(clean_m3u(name))
    for key in (k, ALIAS.get(k,k)):
        if key in idx:
            return key, sorted(idx[key],key=score,reverse=True)[0]
    # numbered sport tv: "sporttv1" etc fine; try without trailing 'portugal'/'pt'
    for key in (re.sub(r'(portugal|pt)$','',k),):
        if key and key in idx: return key, sorted(idx[key],key=score,reverse=True)[0]
    return k, None
res=[]
for r in pt:
    title=r['name'] or r['title']
    skip=None
    if '#####' in title: skip='cabeçalho'
    elif 'DAZN PPV' in r['group']: skip='evento PPV'
    elif r['group']=='PT| 24/7': skip='canal 24/7'
    key=r['id'] or r['name']
    if skip: res.append(dict(r,key=key,skip=skip,epg=None)); continue
    k,c=find(title)
    if c is None and r['title'] and r['title']!=r['name']: k,c=find(r['title'])
    ok = c is not None and cnt.get(c['id'],0)>0
    res.append(dict(r,key=key,skip=None,norm=k,epg=c['id'] if c else None,progs=cnt.get(c['id'],0) if c else 0,icon=(c['icons'] or [None])[0] if c else None,ok=ok))
json.dump(res,open('match.json','w'),ensure_ascii=False,indent=0)
m=[x for x in res if not x['skip']]
print('total',len(res),'considerados',len(m),'match c/ programas',sum(x['ok'] for x in m),'match sem programas',sum(1 for x in m if x['epg'] and not x['ok']),'sem match',sum(1 for x in m if not x['epg']))
print('--- sem match'); [print('  ',x['name'],'|',x['norm']) for x in m if not x['epg']]
print('--- match sem programas'); [print('  ',x['name'],'->',x['epg']) for x in m if x['epg'] and not x['ok']]

# ---- correções manuais (nome normalizado do canal -> id EPG; None = sem EPG fiável)
OV={'v':'V+TVI.pt','vplus':'V+TVI.pt','vplustvi':'V+TVI.pt','rtp3':'RTP.Notícias.HD.pt','benficatv':'BTV1.HD.pt','btv':'BTV1.HD.pt',
 'eurosport':'Eurosport.1.HD.pt','hollywood':'Canal.Hollywood.HD.pt','star':'Star.Channel.HD.pt','tva':None,'discoverychannel':'Discovery.HD.pt',
 'historia':'Canal.História.HD.pt','id':'ID.Investigation.Discovery.pt','natgeo':'National.Geographic.HD.pt','natgeowild':'National.Geographic.WILD.HD.pt',
 'boomerang':'Boomerang.HD.uk','lollykids':None,'cbsreality':None,'mtv00s':'MTV.00s.es','panda':'Canal.Panda.HD.pt','tvificcao':None,
 'fashiontv':'FTV.HD.pt','kisstv':None,'vh1':None,'24h':'TVE.24h.pt','disneyjr':'Disney.Junior.HD.pt','e':'E!.Entertainment.HD.pt',
 'localvisao':'Localvisão.TV.HD.pt','mtv':'MTV.Portugal.HD.pt','musictv':None,'nhkworld':'NHK.World.TV.pt','now':'NewsNOW.pt',
 'tpa':'TPA.Notícias.pt','viva':'ZAP.Viva.HD.pt','sicinternational':'SIC.International.br'}
byid={c['id']:c for c in ch}
for x in res:
    if x['skip']: continue
    k=x.get('norm')
    if k in OV:
        t=OV[k]; c=byid.get(t) if t else None
        x['epg']=t; x['progs']=cnt.get(t,0) if t else 0; x['icon']=(c['icons'] or [None])[0] if c else None
    x['ok']=bool(x['epg']) and x['progs']>0
    if x['epg'] and not x['ok']: x['epg']=None
json.dump(res,open('match.json','w'),ensure_ascii=False,indent=0)
m=[x for x in res if not x['skip']]
print('FINAL considerados',len(m),'com EPG',sum(x['ok'] for x in m),'sem EPG',sum(not x['ok'] for x in m))
