"""Senaryoyu oyunun okuduğu diyalog.json'a çevirir ve denetler. Kullanım: python3 Tools/senaryo/derle.py"""
import json, re, sys, os
B = os.path.dirname(os.path.abspath(__file__)); K = os.path.join(B, '../..'); CIK = os.path.join(K, 'Assets/Resources/Data/diyalog.json')
KISI = set('orhan emre halime nurten saban rifat nevzat kadir tayfun bulent mujgan sercan dilara cenk polis gumruk melisa krueger ozan elif rustem'.split())
soh, laf, hata, sayac = [], [], [], {}
s = None; secim = None
def h(n, m): hata.append(f'satır {n}: {m}')
for n, ham in enumerate(open(os.path.join(B, 'senaryo.txt'), encoding='utf8'), 1):
    l = ham.strip()
    if not l or l.startswith('//'): continue
    if l.startswith('# '): s = dict(id=l[2:].strip(), adimlar=[]); soh.append(s); secim = None; no = 0; continue
    if l.startswith('= '):
        m = re.match(r'= (\w+) (\w+): (.+)', l)
        if not m or m[2] not in KISI: h(n, l); continue
        sayac[m[1]] = sayac.get(m[1], 0) + 1; i = f'laf_{m[1]}_{sayac[m[1]]:02d}'; laf.append(dict(id=i, k=m[2], grup=m[1], m=m[3], ses=i)); continue
    if l == '?': secim = []; s['adimlar'].append(dict(secim=secim)); continue
    if l.startswith('- '):
        m = re.match(r'- (.+?) > (\w+)(.*)', l)
        if not m or secim is None: h(n, l); continue
        c = dict(m=m[1], git=m[2], bayrak='', hava=0, foya=0, euro=0, tl=0)
        for p in m[3].split():
            if p.startswith('b='): c['bayrak'] = p[2:]
            else: c[dict(h='hava', f='foya', e='euro', t='tl')[p[0]]] = int(p[1:])
        secim.append(c); continue
    secim = None
    if l == '.': s['adimlar'].append(dict(son=True)); continue
    if l.startswith(':'): s['adimlar'].append(dict(etiket=l[1:])); continue
    if l.startswith('> '): s['adimlar'].append(dict(git=l[2:])); continue
    m = re.match(r'(\w+)(?: \[(\w+)(?:>(\w+))?\])?: (.+)', l)
    if not m or m[1] not in KISI: h(n, l); continue
    no += 1; t, _, alt = m[4].partition(' || '); a = dict(k=m[1], m=t.strip(), ses=f"{s['id']}_{no:02d}", anim=m[2] or 'konus1')
    if m[3]:
        if m[3] not in KISI: h(n, l)
        a['kime'] = m[3]
    if alt: a['alt'] = alt.strip()
    if len(t) > 125: h(n, f'uzun söz ({len(t)}): {t}')
    s['adimlar'].append(a)
kim = [x['id'] for x in soh]
for i in set(kim):
    if kim.count(i) > 1: hata.append('iki kez: ' + i)
for x in soh:
    et = {a['etiket'] for a in x['adimlar'] if 'etiket' in a}; git = {a['git'] for a in x['adimlar'] if 'git' in a} | {c['git'] for a in x['adimlar'] for c in a.get('secim', [])}
    if git - et: hata.append(f"{x['id']}: etiket yok {git - et}")
    if et - git - {'bitis', 'cennet', 'rustem', 'araba', 'gec', 'ruhsat'}: hata.append(f"{x['id']}: kullanılmayan etiket {et - git}")
    if not x['adimlar'] or 'son' not in x['adimlar'][-1]: hata.append(f"{x['id']}: bitmiyor")
json.dump(dict(sohbetler=soh, laflar=laf), open(CIK, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(len(soh), 'sohbet', sum('ses' in a for x in soh for a in x['adimlar']), 'söz', len(laf), 'laf', len(hata), 'hata'); print('\n'.join(hata)); sys.exit(bool(hata))
