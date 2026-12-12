import re
def bein_map(g,nm):
    G=g.upper(); N=re.sub(r'[ᴀ-ᶿ⁰-₟²³¹]','',nm).upper()
    if not (G.startswith(('AR|','BEE|','WORLD','4K')) ): return None
    if re.search(r'\bHUB\b|AFC|\bFR\||^FR',N) or N.startswith(('FR|','US|','UK|','ES|','TR|')): return None
    m=re.search(r'AL ?KASS ([1-8])\b',N)
    if m and 'SHOOF' not in N: return f'Alkass_{m.group(1)}_AR.bein'
    if 'BEIN' not in N: return None
    if re.search(r'\bNEWS\b',N): return 'NEWS_DIGITAL_Mono_AR.bein'
    m=re.search(r'XTRA\s*0?(\d)\b',N)
    if m:
        n=int(m.group(1))
        return {1:'beIN_SPORTS_XTRA1_Digital_Mono_AR.bein',2:'beIN_SPORTS_XTRA2_Digital_Mono_AR.bein',3:'logos-_beINSPORTSXTRA3_AR.bein',4:'beIN_SPORTS_XTRA_04_bein.com_AR.bein',5:'beIN_SPORTS_XTRA_05_bein.com_AR.bein',6:'beIN_SPORTS_XTRA_06_bein.com_AR.bein',7:'beIN_SPORTS_XTRA_07_bein.com_AR.bein',8:'beIN_SPORTS_XTRA_08_Bein.com_AR.bein',9:'beIN_SPORTS_XTRA_Digital_09_Bein.com_AR.bein'}.get(n)
    m=re.search(r'MAX\s*0?(\d)\b',N)
    if m:
        n=int(m.group(1)); return {1:'beIN_SPORTS_MAX1_DIGITAL_Mono_AR.bein',2:'beIN_SPORTS_MAX2_DIGITAL_Mono_AR.bein',3:'beIN_SPORTS_MAX3_DIGITAL_Mono_AR.bein',4:'beIN_SPORTS_MAX4_DIGITAL_Mono_AR.bein',5:'NEW_beIN-SPORTS-MAX-05_AR.bein',6:'NEW_beIN-SPORTS-MAX-06_AR.bein'}.get(n)
    m=re.search(r'BEIN SPORTS? 0?(\d)\b',N)
    if m:
        n=int(m.group(1))
        if re.search(r'\bEN\b|ENGLISH',N) and n in (1,2): return f'beIN_SPORTS{n}_ENGLISH_Digital_Mono_EN.bein'
        return {1:'beIN_SPORTS1_DIGITAL_Mono_AR.bein',2:'beIN_SPORTS2_DIGITAL_Mono_AR.bein',3:'beIN_SPORTS3_DIGITAL_Mono_AR.bein',4:'beIN_SPORTS4_DIGITAL_Mono_AR.bein',5:'beIN_SPORTS5_DIGITAL_Mono_AR.bein',6:'beIN_SPORTS6_DIGITAL_Mono-d-1_AR.bein',7:'beIN_SPORTS7_DIGITAL_Mono_AR.bein',8:'logos-_beINSPORTS8_AR.bein',9:'logos-_beINSPORTS9_AR.bein'}.get(n)
    if re.search(r'4K|UHD|3840',N): return '4k_DIGITAL_Mono_AR.bein'
    return None
