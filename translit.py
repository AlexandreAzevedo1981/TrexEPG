import re
from unidecode import unidecode
GR_D=[('ου','ou'),('Ου','Ou'),('ΟΥ','OU'),('αι','ai'),('ΑΙ','AI'),('Αι','Ai'),('ει','ei'),('ΕΙ','EI'),('Ει','Ei'),('οι','oi'),('ΟΙ','OI'),('Οι','Oi'),
 ('μπ','b'),('ΜΠ','B'),('Μπ','B'),('ντ','nt'),('ΝΤ','NT'),('Ντ','Nt'),('γγ','ng'),('ΓΓ','NG'),('γκ','gk'),('ΓΚ','GK'),('Γκ','Gk'),('τσ','ts'),('ΤΣ','TS'),('Τσ','Ts'),('τζ','tz'),('ΤΖ','TZ'),('Τζ','Tz')]
GR={'α':'a','β':'v','γ':'g','δ':'d','ε':'e','ζ':'z','η':'i','θ':'th','ι':'i','κ':'k','λ':'l','μ':'m','ν':'n','ξ':'x','ο':'o','π':'p','ρ':'r','σ':'s','ς':'s','τ':'t','υ':'y','φ':'f','χ':'ch','ψ':'ps','ω':'o'}
import unicodedata
def greek(s):
    s=unicodedata.normalize('NFD',s); s=''.join(c for c in s if unicodedata.category(c)!='Mn'); s=unicodedata.normalize('NFC',s)
    for a,b in GR_D: s=s.replace(a,b)
    out=[]
    for c in s:
        l=c.lower()
        if l in GR:
            v=GR[l]; out.append(v.capitalize() if c!=l else v)
        else: out.append(c)
    return ''.join(out)
CYR=re.compile('[Ѐ-ӿ]'); GRK=re.compile('[Ͱ-Ͽἀ-῿]')
def tr(s):
    if GRK.search(s): s=greek(s)
    if CYR.search(s): s=''.join(unidecode(ch) if CYR.match(ch) else ch for ch in s)
    return s
SRB={'а':'a','б':'b','в':'v','г':'g','д':'d','ђ':'đ','е':'e','ж':'ž','з':'z','и':'i','ј':'j','к':'k','л':'l','љ':'lj','м':'m','н':'n','њ':'nj','о':'o','п':'p','р':'r','с':'s','т':'t','ћ':'ć','у':'u','ф':'f','х':'h','ц':'c','ч':'č','џ':'dž','ш':'š','ѓ':'gj','ќ':'kj','ѕ':'dz','й':'j','ы':'y','э':'e','ю':'ju','я':'ja','щ':'št','ъ':'','ь':'','і':'i','ї':'ji','є':'je','ґ':'g','ё':'jo'}
def _srb(s):
    o=[]
    for c in s:
        l=c.lower()
        if l in SRB: v=SRB[l]; o.append(v[:1].upper()+v[1:] if c!=l else v)
        else: o.append(c)
    return ''.join(o)
def _mp(s):
    s=re.sub(r'(?<![\w])Μπ','B',s); s=re.sub(r'(?<![\w])ΜΠ','B',s); s=re.sub(r'(?<![\w])μπ','b',s)
    return s.replace('μπ','mp').replace('ΜΠ','MP')
_greek_old=greek
def greek(s): return _greek_old(_mp(s)).replace('΄','\'').replace('΅','')
def tr(s,srb=False):
    if GRK.search(s): s=greek(s)
    if CYR.search(s): s=_srb(s) if srb else ''.join(unidecode(ch) if CYR.match(ch) else ch for ch in s)
    return s
OTHER=re.compile('[԰-֏؀-ۿ܀-ࣿऀ-෿฀-໿ༀ-࿿က-႟Ⴀ-ჿᄀ-ᇿሀ-፿ក-៿぀-ヿ㄀-㆏㐀-䶿一-鿿ꥠ-꥿가-힯豈-﫿יִ-﷿ﹰ-﻿＀-￯]+')
_tr2=tr
def tr(s,srb=False):
    s=_tr2(s,srb)
    if OTHER.search(s):
        s=OTHER.sub(lambda m:' '+re.sub(r'\s+',' ',unidecode(m.group(0))).strip()+' ',s)
        s=re.sub(r'[ \t]{2,}',' ',s).replace(' <','<').replace('> ','>').strip()
    return s
ANY=re.compile('[Ͱ-Ͽἀ-῿Ѐ-ӿ]|'+OTHER.pattern)
import unicodedata as _ud
def _nonlatin(c):
    if ord(c)<0x250: return False
    if 0x0590<=ord(c)<=0x05FF or 0xFB1D<=ord(c)<=0xFB4F: return False   # hebraico fica no original
    if not _ud.category(c).startswith('L'): return False
    return not _ud.name(c,'').startswith('LATIN')
_tr_cg=tr
def tr(s,srb=False):
    s=_tr_cg(s,srb)
    if any(_nonlatin(c) for c in s):
        o=[]
        for c in s:
            if _nonlatin(c):
                u=unidecode(c)
                if u and o and u[0].isalnum() and o[-1] and o[-1][-1:].isalnum() and _ud.category(c).startswith('Lo') and ord(c)>=0x2E80: u=' '+u if False else u
                o.append(u)
            else: o.append(c)
        s=re.sub(r'\s{2,}',' ',''.join(o)).strip()
    return s
