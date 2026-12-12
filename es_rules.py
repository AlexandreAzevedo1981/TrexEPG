import re, unicodedata
SUP=dict.fromkeys(map(ord,'ᴴᴰᴿᴬᵂᴳᴼᴸᵁˢᶠᵖ⁶⁰ᶜᶦᵗʸⱽᴵᴾᵘᵉʳ³²¹ⁿʰᵛᴸᵂ⁴⁸'),None)
def base(nm):
    s=nm.translate(SUP)
    s=s.split('|',1)[-1]
    s=unicodedata.normalize('NFKD',s); s=''.join(c for c in s if not unicodedata.combining(c)).upper()
    s=re.sub(r'\[.*?\]|\(.*?\)?$|\(.*?\)','',s)
    s=re.sub(r'\b(FHD|HD|SD|HEVC|RAW|UHD|4K|LOW|VOS|3840P|INT\.?|SOLO EVENTOS?)\b',' ',s)
    return re.sub(r'\s+',' ',s).strip()
MP={'ACCION':'Acción.por.M+.es','COMEDIA':'Comedia.por.M+.es','DRAMA':'Drama.por.M+.es','ORIGINALES':'Originales.por.M+.es','CLASICOS':'Clásicos.por.M+.es',
 'ESTRENOS':'Estrenos.por.M+.es','CINE N':'Cine.Español.por.M+.es','CINE ESPANOL':'Cine.Español.por.M+.es','INDIE':'Indie.por.M+.es','DOCUMENTALES':'Documentales.por.M+.es',
 'HITS':'Hits.Por.M+.es','PLUS+':'Movistar.Plus+.es','GOLF':'Movistar.Golf.es','GOLF 2':'Movistar.Golf.2.es','DEPORTES':'Movistar.Deportes.1.es','DEPORTES 1':'Movistar.Deportes.1.es',
 'DEPORTES 2':'Movistar.Deportes.2.es','DEPORTES 3':'Movistar.Deportes.3.es','LIGA DE CAMPEONES':'Movistar.Liga.de.Campeones.es','LIGA DE CAMPEONES 1':'Movistar.Liga.de.Campeones.es',
 'LIGA DE CAMPEONES 2':'Movistar.Liga.de.Campeones.2.es','LIGA DE CAMPEONES 3':'Movistar.Liga.de.Campeones.3.es','LIGA DE CAMPEONES 4':'Movistar.Liga.de.Campeones.4.es',
 'LALIGA':'M+.LALIGA.TV.es','LALIGA 1':'M+.LALIGA.TV.es','LALIGA TV':'M+.LALIGA.TV.es','LALIGA 2':'M+.LALIGA.TV.2.es','LALIGA TV 2':'M+.LALIGA.TV.2.es','LALIGA 3':'M+.LALIGA.TV.3.es','LALIGA TV 3':'M+.LALIGA.TV.3.es',
 'VAMOS':'#Vamos.es','#VAMOS':'#Vamos.es'}
OT={'NEOX':'Neox.es','NOVA':'Nova.es','FDF':'FDF.Telecinco.es','FACTORIA DE FICCION':'FDF.Telecinco.es','BEMAD':'Be.Mad.es','TEN':'TEN.es','ENERGY':'Energy.es','DIVINITY':'Divinity.es',
 'MEGA':'Mega.es','DKISS':'DKISS.es','A3 SERIES':'Atreseries.es','A TRES SERIES':'Atreseries.es','TRECE TV':'TRECE.es','TRECETV':'TRECE.es','13 TV':'TRECE.es','24H TVE':'Canal.24.horas.es',
 '24 HORAS':'Canal.24.horas.es','24H':'Canal.24.horas.es','TV3 CATALUNA':'TV3.es','CMM':'Castilla-La.Mancha.Media.es','CMM TV':'Castilla-La.Mancha.Media.es','CMMTV':'Castilla-La.Mancha.Media.es',
 'CASTILLA LA MANCHA':'Castilla-La.Mancha.Media.es','CASTILLA LA MANCHA TV':'Castilla-La.Mancha.Media.es','ARAGON TV':'Aragón.Televisión.es','ARAGONTV':'Aragón.Televisión.es',
 'TVG TV GALICIA':'TVG.es','TVG -TV GALICIA':'TVG.es','TELEVISION DE GALICIA EUROPA':'TVG.Europa.es','TELEMADRID':'Telemadrid.Internacional.es','TV CANARIA':'TelevisiónCanaria.es','TVCANARIA':'TelevisiónCanaria.es',
 'RTVC CANARIAS':'TelevisiónCanaria.es','7 TV REGION MURCIA':'7.Región.de.Murcia.es','7RM':'7.Región.de.Murcia.es','NAVARRA TV':'Navarra.Televisión.es','EXTREMADURA SAT':'Canal.Extremadura.SAT.es',
 'CUBAVISION':'Cubavisión.Internacional.es','DW EN ESPANOL':'Deutsche.Welle.es','ANDALUCIATV':'Andalucía.Televisión.es','324':'3CatInfo.es','LA8MEDITERRANEO':'La.Ocho.mediterráneo.es',
 'ELTORO':'El.Toro.TV.es','CLAN':'Clan.TVE.es','NICK':'Nickelodeon.es','NICK JR':'Nick.Junior.es','NICKJR':'Nick.Junior.es','DISCOVERY':'Discovery.Channel.es','NAT GEO':'National.Geographic.es',
 'NAT GEO WILD':'National.Geographic.Wild.HD.es','SYFY':'SciFi.es','STAR CHANNEL':'FOX.es','AXN':'AXN.es','AXN MOVIES':'AXN.Movies.es','WARNER TV':'Warner.TV.es','TCM':'TCM.es','AMC':'AMC.es',
 'CALLE 13':'Calle.13.es','COCINA':'Canal.Cocina.es','MEZZO':'Mezzo.Español.es','MEZZO LIVE':'Mezzo.Live.Español.es','CLASSICA':'Stingray.Classica.es','MAX AVANCES':'HBO.Max.Avances.es',
 'SKY SHOWTIME 1':'SkyShowtime.es','CNN':'CNN.Internacional.es','CNBC':'CNBC.Europe.es','EUROSPORT':'Eurosport.1.es','GOL':'GOL.PLAY.es','NAUTICATV':'Nautical.Channel.es',
 'R. MADRID TV':'Real.Madrid.TV.es','TVE':'TVEi.pt','SIC INTERNACIONAL':'SIC.International.br','DAZN BAR 1':'DAZN.1.Bar.es','DAZN BAR 2':'DAZN.2.Bar.es','SELEKT':'Amc.Selekt.es'}
def es_map(g,nm):
    if not g.startswith('ES|'): return None
    b=base(nm)
    m=re.match(r'^(M\.|M\+|MOVISTAR\+?|M\. )\s*(.*)$',b)
    if m:
        r=m.group(2).strip().replace('#V','VAMOS')
        if r in MP: return MP[r]
        r2=re.sub(r'^LALIGA DE CAMPEONES','LIGA DE CAMPEONES',r)
        if r2 in MP: return MP[r2]
        if r in OT: return OT[r]
    m=re.match(r'^MLIGACAMPEONEST(\d)$',b)
    if m: return MP.get(f'LIGA DE CAMPEONES {m.group(1)}')
    return OT.get(b)
