# Normaliza as categorias (qualquer língua) para um conjunto curto em português
import re, unicodedata
R=[('Desporto',r'sport|spor\b|spor |deport|futbol|football|soccer|fudbal|nogomet|fussball|fußball|calcio|basket|tennis|tenis|hockey|golf|racing|motor|nba\b|nfl\b|ufc|boxe|boxing|ciclis|cycling|athlet|atletism|olymp|\bski|darts|rugby|cricket|urheilu|idrott|sportif|wrestl|mma\b|f1\b|formula|voleib|volley|handball|andebol|futsal|equestr|horse|jockey|surf|fishing|pesca|caza|caca'),
 ('Notícias',r'enimer|news|notic|nieuws|nachricht|\binfo|informa|actualit|journal|telediario|vijest|haber|wiadomo|uutiset|nyheter|novost|eidiseis|politi|current affairs|weather|meteo'),
 ('Infantil',r'animow|kid|child|infant|kinder|jeunesse|animat|anima|cartoon|desene|dessin|b[øo]rn|barn\b|lapset|dziec|bajk|detsk|babies|baby|junior|preschool|family|famil'),
 ('Documentários',r'docu|dokum|nature|natur|explore|histor|wildlife|ci[eê]nc|science|ntokimanter|travel|viag|reportag'),
 ('Filmes',r'movie|film|cine|kino|tainia|pelicul|elokuva|thriller|western|horror|terror'),
 ('Séries',r'serijal|series|s[eé]rie|serial|sarja|dizi|telenovel|novela|soap|sitcom|drama|crime|comed'),
 ('Música',r'music|m[uú]sica|muzi|muzy|musik|concert|clip|radio|r[aá]dio'),
 ('Religião',r'relig|church|faith|gospel|igreja|spiritual|islam|quran|christ'),
 ('Entretenimento',r'entertain|entreten|show|reality|magazin|talk|game|lifestyle|food|cozinh|cook|culin|consumer|shopping|varied|varied|zabav|divert|humor|quiz|special|special|leisure|style|mode|fashion|daytime|culture|cultur|arts?\b|general|program')]
_cache={}
def cat(s):
    if s in _cache: return _cache[s]
    t=unicodedata.normalize('NFKD',s.lower()); t=''.join(c for c in t if not unicodedata.combining(c))
    r=''
    if not re.fullmatch(r'[\d\s.,-]*',t):
        for name,p in R:
            if re.search(p,t): r=name; break
    _cache[s]=r; return r
