"""Yerleşim sınaması (Blender gerekmez): python3 Tools/blender/mahalle_test.py"""
import os, sys, json, math, heapq
import numpy as np
import mahalle_plan as mp
from mahalle_yerles import Yer, JY
from shapely.geometry import Point, LineString, Polygon
GER='giris_araba hala_park hala_kapi kahvehane_kapi kahvehane_park doviz_kapi bakkal_kapi berber_kapi emlakci_kapi lokanta_kapi kuyumcu_kapi oto_yikama dugun_kapi insaat iskele cay_bahcesi taksi_duragi meydan balkon_mujgan otel_kapi'.split()+['%s_%d'%(a,i) for a,n in(('turist',4),('koli',6),('simit',3),('park',6)) for i in range(1,n+1)]+['bufe_yeri']
HAVA={'klima','canak_anten','camasir_ipi','camasir_balkon','saksi','saksi_kil','kahve_sandalye','kayik'}   # duvar/balkon/su eşyası: zemine oturması beklenmez
P=mp.yukle(); Z=Yer(P); J=json.load(open(JY)); hata=[]; uyari=[]
def den(k,*a): 
    if not k: hata.append(' '.join(map(str,a)))
N={n['ad']:n for n in J['noktalar']}; S=Polygon([(q['x'],q['z']) for q in J['sinir']]); den(S.is_valid,'sınır çokgeni bozuk')
for a in GER: den(a in N,'nokta yok',a)
for a,n in N.items():
    p=(n['x'],n['z']); den(S.contains(Point(p)),'sınır dışında',a)
    if a=='balkon_mujgan': den(2.5<n['y']-Z.y(*p)<6,'balkon yüksekliği',n['y']-Z.y(*p)); continue
    den(abs(n['y']-Z.y(*p))<.05,'zeminde değil',a); 
    if a in('oto_yikama','iskele'): continue
    den(not Z.bina(*p,.3),'bina içinde',a)
    den(P['kara'].contains(Point(p)),'suda',a)
    if a!='giris_araba' and 'park' not in a: den(not Z.asf.contains(Point(p)),'araç yolunda',a)
def graf(ad):
    g=J[ad]; D=[(q['x'],q['y'],q['z']) for q in g['dugum']]; K={i:[] for i in range(len(D))}
    for e in g['kenar']: d=math.dist(D[e['a']],D[e['b']]); K[e['a']].append((e['b'],d)); K[e['b']].append((e['a'],d))
    y=[0]; gor={0}
    while y:
        for w,_ in K[y.pop()]:
            if w not in gor: gor.add(w); y.append(w)
    den(len(gor)==len(D),ad,'grafiği kopuk',len(gor),len(D)); [den(abs(q[1]-Z.y(q[0],q[2]))<.05,ad,'düğüm zeminde değil',q) for q in D]; return D,K
D,K=graf('yol'); den(all(len(v)>=2 for v in K.values()),'yol çıkmaz uç',[D[i] for i,v in K.items() if len(v)<2][:4])
for a in K:
    for b,d in K[a]:
        if a<b and d>2: e=abs(D[a][1]-D[b][1])/d; den(e<=.121,'yol eğimi',round(e,3)); l=LineString([(D[a][0],D[a][2]),(D[b][0],D[b][2])]); den(l.difference(P['asf']).length<.3,'yol asfalt dışında',D[a]); den(not Z.T.query(l.buffer(2.4),predicate='intersects').size,'şerit binaya giriyor',D[a])
boy=sum(d for v in K.values() for _,d in v)/2; tur=len(J['yol']['kenar'])-len(D)+1; den(tur>=1,'kapalı tur yok')
gen=min(2*y['hw'] for y in P['Y'] if y['tip']=='araba'); den(gen>=5,'yol dar',gen)
D2,K2=graf('kaldirim'); X=np.array([(q[0],q[2]) for q in D2]); dik=0; kes=0
for a in K2:
    for b,d in K2[a]:
        if a<b: kes+=not Z.acik((D2[a][0],D2[a][2]),(D2[b][0],D2[b][2]),.05); dik+=abs(D2[a][1]-D2[b][1])>max(1.,.75*math.hypot(D2[a][0]-D2[b][0],D2[a][2]-D2[b][2]))
den(kes==0,'kaldırım kenarı bina kesiyor',kes); den(dik==0,'kaldırım kenarı çok dik',dik)
for a,n in N.items():
    if a in('balkon_mujgan',): continue
    d=np.hypot(X[:,0]-n['x'],X[:,1]-n['z']).min(); den(d<(12 if a in('giris_araba',) or 'park' in a or a=='oto_yikama' else 1.5),'yaya grafiğine uzak',a,round(float(d),1))
for e in J['esya']:
    h=e['y']-Z.y(e['x'],e['z'])
    if e['m'] in HAVA: den(h>-.35 or e['m']=='kayik',e['m'],'yerin altında',e); continue
    den(abs(h)<.06,e['m'],'zeminde değil',round(h,2),e['x'],e['z'])
    if Z.bina(e['x'],e['z']) and not P['ozel']['cay_bahcesi']['pol'].buffer(.5).contains(Point(e['x'],e['z'])): uyari.append((e['m'],'bina içinde',e['x'],e['z']))
    if e['m'] not in('bariyer',) and Z.asf.contains(Point(e['x'],e['z'])): uyari.append((e['m'],'araç yolunda',e['x'],e['z']))
SEH=mp.KOK+'/Assets/Models/'; tr=json.load(open(mp.HAR+'mahalle_kanca.json'))['binalar']
for b in J['binalar']: den(os.path.exists(SEH+'Sehir/'+b['m']+'.fbx'),'fbx yok',b['m'])
for k,L in(('Esya',J['esya']),('Arac',J['park'])):
    y={e['m'] for e in L if not os.path.exists(SEH+k+'/'+e['m']+'.fbx')}; uyari+=[(k,'henüz yok',y)] if y else []
print('yol: %d düğüm, %.0f m, %d bağımsız tur, en dar %.1f m'%(len(D),boy,tur,gen)); print('kaldırım: %d düğüm %d kenar'%(len(D2),len(J['kaldirim']['kenar']))); print('eşya',len(J['esya']),'tabela',len(J['tabelalar']),'park',len(J['park']))
print('UYARI',len(uyari)); [print('  ',u) for u in uyari[:15]]; print('HATA',len(hata)); [print('  ',h) for h in hata[:40]]; sys.exit(bool(hata))
