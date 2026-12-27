"""Yerleşim: plan + bina kancaları + (varsa) ozel.json -> Assets/Resources/Data/yerlesim.json ve kablo listesi. Blender gerekmez.
python3 Tools/blender/mahalle.py -- yerlestir   ardından   bl.sh -b -P mahalle.py -- ek   ve   python3 Tools/blender/mahalle_test.py"""
import os, json, math, random
import numpy as np
import mahalle_plan as mp
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely.prepared import prep
JY=os.path.join(mp.KOK,'Assets/Resources/Data/yerlesim.json'); BORD=.13
r3=lambda v:round(float(v),3)
yon=lambda ry:np.array([math.sin(math.radians(ry)),math.cos(math.radians(ry))]); sag=lambda ry:np.array([math.cos(math.radians(ry)),-math.sin(math.radians(ry))])
aci=lambda v:math.degrees(math.atan2(v[0],v[1]))%360
def engel(P):
    """bahçe duvarları ve merdiven korkulukları"""
    f=mp.HAR+'mahalle_kanca.json'; D=json.load(open(f)).get('duvar',[]) if os.path.exists(f) else []; E=[LineString([q[:2],q[2:]]).buffer(.17,cap_style=2) for q in D]; mz=P['Z']['merdiven'].buffer(.3)
    for y in P['Y']:
        if y['tip']!='merdiven': continue
        l=LineString(y['P'])
        k=l.buffer(y['hw']+.26,cap_style=2).difference(l.buffer(y['hw']+.02,cap_style=2)).intersection(mz); E+=[g for g in (k.geoms if hasattr(k,'geoms') else [k]) if g.geom_type=='Polygon' and g.area>.02]
    return E
class Yer:
    """zemin yüksekliği ve doluluk sorguları"""
    def __init__(s,P):
        s.P=P; s.asf=prep(P['asf']); s.asfg=P['asf']; s.par=prep(P['Z']['parke']); s.M=[(LineString(y['P']),y) for y in P['Y'] if y['tip']=='merdiven']; s.mz=prep(P['Z']['merdiven'].buffer(.05)); s.B=[b['p'] for b in P['B']]+[o['pol'] for o in P['ozel'].values()]+engel(P); s.T=STRtree(s.B)
    def y(s,x,z):
        p=Point(x,z); h=float(mp.oku(s.P['H'],x,z))
        if s.mz.contains(p):
            l,y=min(s.M,key=lambda q:q[0].distance(p)); t=l.project(p); k=float(y['h'][0])
            for a,_,b in y['bas']: k=b if t>=a else k
            return k+BORD
        if s.asf.contains(p): return h
        if s.par.contains(p): return h+BORD*min(1,p.distance(s.asfg)/2.2)
        return h+BORD
    def bina(s,x,z,pay=0.): p=Point(x,z).buffer(pay) if pay else Point(x,z); return any(s.B[i].intersects(p) for i in s.T.query(p))
    def acik(s,a,b,pay=.18): l=LineString([a,b]).buffer(pay); return not any(s.B[i].intersects(l) for i in s.T.query(l))
def yerlestir():
    P=mp.yukle(); K=json.load(open(mp.HAR+'mahalle_kanca.json')); R=random.Random(1961); Z=Yer(P); oz=json.load(open(mp.HAR+'ozel.json')) if os.path.exists(mp.HAR+'ozel.json') else {}; print('ozel.json:',len(oz),'kayıt' if oz else 'yok, varsayılan kapılar')
    BIN=[{k:b[k] for k in('m','x','y','z','ry')} for b in K['binalar']]; TAB=[dict(yazi=t['yazi'],x=r3(t['x']),y=r3(t['y']),z=r3(t['z']),ry=r3(t['ry']),g=r3(t['g']),h=r3(t['h']),renk=t['renk']) for t in K['tabela']]; ES=[]; NK={}; PARK=[]; KAB=[]; DIR=[]
    yollar={}; [yollar.setdefault(y['ad'],[]).append(y) for y in P['Y']]; Yy=P['Y']; cz=[LineString(y['P']) for y in Yy]; ic=box(-186,-186,186,186); snr=Polygon(P['sinir'])
    dolu=[]                                                                # (x,z,yarıçap)
    bosmu=lambda x,z,r:all((x-a)**2+(z-b)**2>(r+c)**2 for a,b,c in dolu)
    def es(m,x,z,ry=0,y=None,s=0,yar=0): 
        if y is None and m!='bariyer' and Z.asf.contains(Point(x,z)): return None
        e=dict(m=m,x=r3(x),y=r3(Z.y(x,z) if y is None else y),z=r3(z),ry=r3(ry%360)); (e.update(s=r3(s)) if s else None); ES.append(e); (dolu.append((x,z,yar)) if yar else None); return e
    def nk(ad,x,z,ry,y=None): NK[ad]=dict(ad=ad,x=r3(x),y=r3(Z.y(x,z) if y is None else y),z=r3(z),ry=r3(ry%360)); dolu.append((x,z,1.1))
    def boya(y,s,d):                                                       # yol boyunca s, sağa d
        l=LineString(y['P']); s=min(max(0,s),l.length); a=np.array(l.interpolate(max(0,s-.8)).coords[0]); b=np.array(l.interpolate(min(l.length,s+.8)).coords[0]); t=(b-a)/np.linalg.norm(b-a); q=np.array(l.interpolate(s).coords[0]); n=np.array([t[1],-t[0]]); return q+n*d,t,n
    # ---- özel yapılar
    O={}
    def dny(o,bx,by): return np.array([o['x'],o['z']])+sag(o['ry'])*(-bx)+yon(o['ry'])*(-by)
    for id,o in P['ozel'].items():
        y=o['kot']+BORD; O[id]=o; BIN.append(dict(m='ozl_'+id,x=r3(o['x']),y=r3(y),z=r3(o['z']),ry=r3(o['ry']))); o['y']=y; k=oz.get(id,{})
        for t in k.get('tabelalar',[]):
            q=dny(o,t['x'],t['y']); TAB.append(dict(yazi=t['yazi'],x=r3(q[0]),y=r3(y+t['z']),z=r3(q[1]),ry=r3((o['ry']-t.get('ry',0))%360),g=r3(t['g']),h=r3(t['h']),renk=t.get('renk','#1F4E79')))
        o['nk']=k.get('noktalar',{})
    def kapi(id,uz=1.2): o=O[id]; k=o['nk'].get('giris') or o['nk'].get('kapi',[0,0,0]); return dny(o,k[0],min(k[1],-uz)),o['ry']
    for ad,id,uz in(('hala_kapi','hala_apartmani',1.2),('kahvehane_kapi','kahvehane',1.2),('doviz_kapi','doviz',1.),('bakkal_kapi','bakkal',1.2),('berber_kapi','berber',1.2),('emlakci_kapi','emlakci',1.),('lokanta_kapi','lokanta',1.2),('kuyumcu_kapi','kuyumcu',1.),('otel_kapi','otel',1.2),('dugun_kapi','dugun_salonu',1.8),('insaat','insaat',1.4),('iskele','iskele',1.6),('cay_bahcesi','cay_bahcesi',1.2),('taksi_duragi','taksi_duragi',1.2),('turist_1','cami',2.2)):
        q,ry=kapi(id,uz); nk(ad,*q,ry)
    nk('turist_2',-30.,-112.,32.673)                                      # okulu gören yol kenarı; avluya araba sığmıyor
    o=O['oto_yikama']; q=dny(o,0,-3.2); nk('oto_yikama',*q,o['ry']+180); o=O['hala_apartmani']; b=o['nk'].get('balkon') or o['nk'].get('balkon_mujgan') or [0,-.6,3.7]; q=dny(o,b[0],b[1]); nk('balkon_mujgan',*q,o['ry'],o['y']+b[2])
    C=P['CEP']; ayr={}
    for ad,c,i in(('hala_park','hala',0),('kahvehane_park','kahve',0),*[('park_%d'%k,'p%d'%k,1) for k in range(1,7)]): (m,ry)=C[c]['yer'][min(i,C[c]['n']-1)]; nk(ad,*m,ry); ayr[(c,min(i,C[c]['n']-1))]=1
    y=yollar['Sahil Caddesi'][0]; 
    if y['P'][0][1]<y['P'][-1][1]: gs=lambda s:s; 
    l=LineString(y['P']); kz=y['P'][0][1]>0; s=l.length-42 if kz else 42.
    while not(-176<boya(y,s,0)[0][1]<-150): s+=-2 if kz else 2
    q,t,n=boya(y,s,-1.9 if kz else 1.9); nk('giris_araba',*q,aci(-t if kz else t))
    VT=np.array(P['V']['t']); VK=np.array([.759,.652]); V=lambda s,d:np.array(mp.V(s,d)); mc=V(77,19)
    nk('meydan',*V(74.5,12.2),aci(VK)); m=[y for y in Yy if y['ad']=='Renkli Merdiven'][0]; q=m['P'][0]-(m['P'][2]-m['P'][0])/np.linalg.norm(m['P'][2]-m['P'][0])*2.; nk('turist_3',*q,aci(q-m['P'][3]))
    kiy=LineString(P['kiyi']); 
    def kiyi(x,ic_): s=min(np.arange(0,kiy.length,1),key=lambda s:abs(kiy.interpolate(s).x-x)+(1000 if kiy.interpolate(s).y>150 else 0)); a=np.array(kiy.interpolate(s).coords[0]); b=np.array(kiy.interpolate(s+1).coords[0]); t=b-a; n=np.array([t[1],-t[0]]); n=n if P['kara'].contains(Point(a+n*2)) else -n; return a+n*ic_,n
    q,n=kiyi(84,4.6); nk('bufe_yeri',*q,aci(n)); q,n=kiyi(128,2.6); nk('turist_4',*q,aci(-n))
    # teslimat kapıları
    kp=[k for k in K['kanca'] if k['t']=='kapi' and k['on'] and abs(k['x'])<172 and abs(k['z'])<172 and snr.contains(Point(k['x'],k['z'])) and not Z.bina(k['x'],k['z'],.3)]
    for i,h in enumerate(((-120,110),(-150,20),(-60,60),(40,-60),(-20,-120),(95,-110))):
        k=min(kp,key=lambda k:math.hypot(k['x']-h[0],k['z']-h[1])); kp.remove(k); nk('koli_%d'%(i+1),k['x'],k['z'],k['ry'])
    nk('simit_1',*V(62,28),aci(VT)); q,n=kiyi(100,3.4); nk('simit_2',*q,aci(n)); yy=max(yollar['Yıldırım Caddesi'],key=lambda y:y['L'])
    for s in np.arange(60,yy['L']-20,3):
        q,t,n=boya(yy,s,yy['hw']+.75)
        if not Z.bina(*q,.9) and not Z.asf.contains(Point(q)) and bosmu(*q,2): nk('simit_3',*q,aci(-t)); break
    for i in(1,2,3): n=NK['simit_%d'%i]; v=yon(n['ry'])*1.25; es('simit_arabasi',n['x']+v[0],n['z']+v[1],n['ry']+180,yar=1.)
    # ---- meydan
    es('agac_cinar',*mc,30,s=1.35,yar=1.2); es('agac_cinar',*V(62.5,14),110,yar=.8)
    for a in range(0,360,60): v=yon(a+20); es('bank',*(mc+v*2.9),a+20,yar=.9)
    for s,d in((89,9.5),(66,27.5),(86,28)):
        q=V(s,d)
        if bosmu(*q,1.4) and not Z.bina(*q,2.6): es('agac_cinar',*q,R.uniform(0,360),s=R.uniform(.8,.95),yar=.7); [es('bank',*(q+yon(a)*1.9),a,yar=.9) for a in(40,220)]
    for s,d in((71,9),(83,8),(70.5,26),(90,24),(61,20)): q=V(s,d); (es('saksi',*q,R.uniform(0,360),s=1.6,yar=.4) if bosmu(*q,.6) else None)
    for s,d in((69,31.2),(73,31.),(64.6,31.4)):                              # lokanta önü masaları
        q=V(s,d)
        if bosmu(*q,1.): es('kahve_masa',*q,R.uniform(0,90),yar=.7); [es('kahve_sandalye',*(q+yon(a+R.uniform(-8,8))*.85),a+180) for a in(20,140,250)]
    o=O['kahvehane']
    for i,(a,b) in enumerate(((-3.2,3.4),(-.2,5.0),(3.0,3.6),(-3.4,6.4),(3.1,6.6))):
        q=dny(o,a,-b); 
        if not bosmu(*q,.6): continue
        es('kahve_masa',*q,R.uniform(0,90),yar=.7)
        for k in range(4 if i%2 else 3): v=yon(90*k+45*(i%2)+R.uniform(-9,9)); es('kahve_sandalye' if i!=2 else 'tabure',*(q+v*.85),aci(-v))
    for s,d in((96.5,33),(57.5,33.4),(58,5.2)): es('saksi',*V(s,d),R.uniform(0,360),yar=.3)
    es('cop_konteyner',*V(93.6,6.),aci(VK),yar=.9); o=O['bakkal']; q=dny(o,1.7,-.95); es('meyve_tezgahi',*q,o['ry'],yar=1.) if np.hypot(*(q-np.array([NK['bakkal_kapi']['x'],NK['bakkal_kapi']['z']])))>1.7 else None
    # inşaat
    o=O['insaat']
    for m_,a,b in(('tugla_yigini',-2.6,1.5),('cimento_torba',4.4,1.),('el_arabasi',2.6,2.4),('demir_filiz',5.2,2.6)): q=dny(o,a,-b); (es(m_,*q,o['ry']+R.uniform(-25,25),yar=.8) if not Z.asf.contains(Point(q)) else None)
    # çay bahçesi masaları (yapı masasız gelir)
    o=O['cay_bahcesi']
    for i in range(6):
        k=o['nk'].get('masa_%d'%(i+1)); 
        if k is None: continue
        q=dny(o,k[0],k[1]); es('kahve_masa',*q,R.uniform(0,90),y=o['y'],yar=.7)
        for k in range(3): v=yon(120*k+R.uniform(0,40)); es('tabure' if i%2 else 'kahve_sandalye',*(q+v*.85),aci(-v),y=o['y'])
    # ---- yol kenarı: lamba (asfalt), direk + kablo (parke ve yokuş)
    tepe=lambda e:(e['x'],e['y']+7.75,e['z'])
    for y in Yy:
        if y['tip'] not in('araba','parke') or y['L']<14: continue
        gen=y['hw']+y['sw']; ara=24 if y['tip']=='araba' else 22; on=None; yan=1; buyuk=y['ad'] in('Sahil Caddesi','Ayvansaray Caddesi','Kuzey Bağlantı')
        for s in np.arange(8,y['L']-6,ara):
            e=None
            for ds in(0,2,-2,4,-4,6):
                for yn in(yan,-yan):
                    q,t,n=boya(y,s+ds,yn*(y['hw']+.42 if y['tip']=='araba' else y['hw']-.12)); p=Point(q)
                    if not ic.contains(p) or not snr.contains(p) or Z.bina(*q,.22) or Z.asf.contains(p.buffer(.22)) or Z.mz.contains(p) or not bosmu(*q,.8): continue
                    if any(abs(c.distance(p))<Yy[j]['hw']-.3 for j,c in enumerate(cz) if Yy[j] is not y and Yy[j]['tip'] in('parke','araba')): continue
                    e=es('sokak_lambasi' if buyuk or (y['tip']=='araba' and int(s/ara)%2==0) else 'elektrik_diregi',*q,aci(-n*yn),yar=.5); break
                if e: break
            if buyuk: yan=-yan; on=None; continue
            if e and e['m']=='elektrik_diregi':
                DIR.append(e)
                if on and math.hypot(on['x']-e['x'],on['z']-e['z'])<62:
                    a,b=np.array(tepe(on)),np.array(tepe(e)); d=(b-a)[[0,2]]; d/=np.linalg.norm(d); k=np.array([d[1],0,-d[0]])
                    for f,dy in((-.6,0),(-.25,0),(.3,.0),(.62,-.6)): KAB.append([*(a+k*f+[0,dy,0]),*(b+k*f+[0,dy,0]),.045*np.linalg.norm(b-a)])
                on=e
    # direkten evlere ve karşıdan karşıya kablolar
    H=[k for k in K['kanca'] if k['t'] in('klima','pencere') and ic.contains(Point(k['x'],k['z']))]
    for e in DIR:
        U=sorted((k for k in H if 3<math.hypot(k['x']-e['x'],k['z']-e['z'])<17),key=lambda k:abs(k['y']-e['y']-6)+R.random()*4)[:4]
        for k in U:
            n=yon(k['ry']); a=np.array([k['x']+n[0]*.05,k['y']+1.5,k['z']+n[1]*.05]); b=np.array([e['x'],e['y']+7.2+R.uniform(-.8,.5),e['z']])
            if (b-a)[[0,2]]@n>.2 and a[1]>Z.y(a[0]+n[0],a[2]+n[1])+3.6: KAB.append([*a,*b,.05*np.linalg.norm(b-a)+R.uniform(0,.3)])
    ipler=0
    for k in H:                                                            # karşılıklı cephe: kablo ya da çamaşır ipi
        if R.random()>.34 or k['t']!='klima': continue
        n=yon(k['ry']); a=np.array([k['x'],k['z']])+n*.06; l=LineString([a+n*.3,a+n*11]); en=None
        for j in Z.T.query(l):
            g=Z.B[j].intersection(l)
            if not g.is_empty and j<len(P['B']): d=g.distance(Point(a)); en=(d,j) if en is None or d<en[0] else en
        if not en or en[0]<3.4: continue
        b=a+n*en[0]; j=en[1]; y0=k['y']+R.uniform(.9,1.6); ust=K['tepe'][j]['ust'] if K['tepe'][j]['no']==j else 0
        if y0>ust-.5: continue
        yer=max(Z.y(*(a+n)),Z.y(*(b-n)),Z.y(*((a+b)/2)))
        if en[0]<6.4 and y0-yer>4.3 and ipler<34 and not any(P['asf'].intersects(l_) for l_ in [LineString([a,b])]): ipler+=1; q=(a+b)/2; sc=(en[0]-.05)/4.; es('camasir_ipi',*q,aci(n)+90,y=y0-1.62*sc,s=sc)
        elif y0-yer>4.6: KAB.append([a[0],y0,a[1],b[0],y0+R.uniform(-.4,.4),b[1],.06*en[0]+.1])
    # ---- cephe eşyaları
    for k in K['kanca']:
        icde=ic.contains(Point(k['x'],k['z']))
        if not icde: continue
        t=k['t']; z=R.random()
        if t=='klima' and z<.42: es('klima',k['x'],k['z'],k['ry'],y=k['y'])
        elif t=='pencere' and z<.26: n=yon(k['ry'])*.0; es('saksi',k['x']+n[0],k['z']+n[1],k['ry'],y=k['y']+.0,s=.62)
        elif t=='canak' and z<.4: es('canak_anten',k['x'],k['z'],k['ry'],y=k['y'])
        elif t=='balkon':
            if z<.5: es('camasir_ipi',k['x'],k['z'],k['ry'],y=k['y'],s=min(.62,(k['g']-.2)/4.))
            elif z<.85: q=sag(k['ry'])*(k['g']/2-.3); es('saksi',k['x']+q[0],k['z']+q[1],k['ry'],y=k['y']); es('kahve_sandalye',k['x']-q[0]*.6,k['z']-q[1]*.6,k['ry'],y=k['y']) if z<.7 else None
        elif t=='teras' and z<.5 and k['g']>6: es('camasir_ipi',k['x'],k['z'],k['ry'],y=k['y'],s=.8)
        elif t=='saksi' and z<.3 and bosmu(k['x'],k['z'],.25) and not Z.bina(k['x'],k['z'],.12): es('saksi',k['x'],k['z'],k['ry'],yar=.2)
        elif t=='duk':
            n=yon(k['ry']); s=sag(k['ry']); q=np.array([k['x'],k['z']])+n*.62; 
            if k['tur']=='manav' or (k['tur'] in('bakkal','kuruyemis') and z<.4): (es('meyve_tezgahi',*q,k['ry'],yar=1.) if bosmu(*q,1.) and not Z.asf.contains(Point(q+n*.7)) and any(P['asf'].distance(Point(q))>1.2 for _ in[0]) else None)
            elif k['tur']=='lokal' and z<.8: q=q+s*1.2; (es('tabure',*q,k['ry'],yar=.4),es('tabure',*(q-s*.7),k['ry']+30)) if bosmu(*q,.6) and not Z.bina(*q,.3) and not Z.bina(*(q-s*.7),.3) else None
    # ---- park etmiş araçlar, çöp, trafik ışığı, durak
    AR=['hatchback_a','sedan_b','eski_sedan','hatchback_a','sedan_b','kamyonet','minibus']
    for ad,c in C.items():
        for i,(m,ry) in enumerate(c['yer']):
            if (ad,i) in ayr or R.random()<.12: continue
            PARK.append(dict(m=R.choice(AR),x=r3(m[0]),y=r3(Z.y(*m)),z=r3(m[1]),ry=r3(ry))); dolu.append((*m,2.4))
    o=O['taksi_duragi']; ys=LineString(yollar['Vodina Caddesi'][0]['P'])
    for y in Yy:                                                           # dar sokakta duvara yaslı tek tük araba
        if y['tip']!='parke' or y['L']<30: continue
        for s in np.arange(14,y['L']-12,31):
            if R.random()<.35: continue
            q,t,n=boya(y,s,y['hw']-1.02); g=box(-.95,-2.35,.95,2.35); from shapely import affinity as af; g=af.translate(af.rotate(g,-aci(t),origin=(0,0)),*q); eg=abs(Z.y(*(q+t*2))-Z.y(*(q-t*2)))/4
            if eg>.09 or not ic.contains(g) or not snr.contains(g) or any(Z.B[i].intersects(g) for i in Z.T.query(g)) or P['asf'].distance(g)<2 or not bosmu(*q,2.3) or P['Z']['merdiven'].distance(g)<2.: continue
            PARK.append(dict(m=R.choice(AR[:5]),x=r3(q[0]),y=r3(Z.y(*q)),z=r3(q[1]),ry=r3(aci(t)))); dolu.append((*q,2.4))
    n_=0
    for y in Yy:
        if y['tip'] not in('araba','parke') or y['L']<40: continue
        for s in np.arange(22,y['L']-15,75):
            for ds in range(0,20,2):
                q,t,n=boya(y,s+ds,(y['hw']+.95 if y['tip']=='araba' else y['hw']-.5)*(1 if n_%2 else -1))
                if ic.contains(Point(q)) and snr.contains(Point(q)) and not Z.bina(*q,.75) and not Z.asf.intersects(Point(q).buffer(.6)) and bosmu(*q,1.2) and P['Z']['merdiven'].distance(Point(q))>2: es('cop_konteyner',*q,aci(-n*(1 if n_%2 else -1)),yar=1.); n_+=1; break
    kav=[]                                                                 # taşıt kavşakları
    for i,a in enumerate(Yy):
        for b in Yy[i+1:]:
            if a['tip']==b['tip']=='araba':
                for p in(a['P'][0],a['P'][-1],b['P'][0],b['P'][-1]):
                    if LineString(a['P']).distance(Point(p))<1 and LineString(b['P']).distance(Point(p))<1 and all(np.hypot(*(p-q))>10 for q in kav): kav.append(p)
    for p in kav:
        if not ic.contains(Point(p)): continue
        for y in Yy:
            if y['tip']!='araba' or R.random()<.35: continue
            l=LineString(y['P']); 
            if l.distance(Point(p))>1: continue
            s0=l.project(Point(p)); s=s0-7.5 if s0>9 else s0+7.5; q,t,n=boya(y,s,(y['hw']+.4)*(1 if s<s0 else -1))
            if not Z.bina(*q,.2) and not Z.asf.contains(Point(q).buffer(.15)) and bosmu(*q,.8): es('trafik_isigi',*q,aci(-t if s<s0 else t),yar=.4)
    for ad,uz in(('Ayvansaray Caddesi',.35),('Sahil Caddesi',.62)):
        y=yollar[ad][0]
        for s in np.arange(y['L']*uz,y['L']*uz+40,2):
            q,t,n=boya(y,s,y['hw']+1.35)
            if bosmu(*q,2.3) and not Z.bina(*q,1.) and P['asf'].distance(Point(q))>.75: es('durak',*q,aci(-n),yar=2.); break
    # ---- sahil ve park
    s=6.
    while s<kiy.length-4:
        a=np.array(kiy.interpolate(s).coords[0]); b=np.array(kiy.interpolate(s+1).coords[0]); t=b-a; n=np.array([t[1],-t[0]]); n=n if P['kara'].contains(Point(a+n*2)) else -n; q=a+n*4.; k=int(s/9)
        if ic.contains(Point(q)) and not Z.asf.contains(Point(q).buffer(.8)) and not Z.bina(*q,1.2) and bosmu(*q,1.1): es(['bank','sokak_lambasi','bank','agac_cinar'][k%4],*(q+n*(.3 if k%4==3 else 0)),aci(-n),yar=.9)
        if R.random()<.32 and abs(a[0])<200 and abs(a[1])<200: q=a-n*R.uniform(1.7,2.6); es('kayik',*q,aci(t)+R.uniform(-14,14),y=0.)
        if R.random()<.16 and ic.contains(Point(a)): q=a+n*.6; es('marti',*q,R.uniform(0,360))
        s+=9
    yes=P['Z']['cim'].buffer(-1.6); avl=P['Z']['avlu'].buffer(-1.2); yp=prep(yes); ap=prep(avl); n=0; ag=[]
    for _ in range(5200):
        x,z=R.uniform(-186,186),R.uniform(-186,186); p=Point(x,z); yk=yp.contains(p); 
        if not yk and not ap.contains(p): continue
        if any((x-a)**2+(z-b)**2<(7.2 if yk else 6.)**2 for a,b in ag) or not bosmu(x,z,1.5) or Z.bina(x,z,1.9 if yk else 1.5) or not snr.contains(p): continue
        if len(ag)>330: break
        ag.append((x,z)); m_=R.choice(('agac_cinar','agac_cinar','agac_cinar','agac_servi','cali') if yk else ('agac_cinar','agac_servi','cali','cali','agac_cinar')); es(m_,x,z,R.uniform(0,360),s=R.uniform(.8,1.25) if m_!='cali' else R.uniform(.9,1.5),yar=.8 if m_!='cali' else .5)
    for y in Yy:
        if y['tip']!='yaya': continue
        for s in np.arange(5,y['L']-3,17): q,t,n=boya(y,s,y['hw']+.7); (es('bank',*q,aci(-n),yar=.9) if bosmu(*q,1.) and ic.contains(Point(q)) and not Z.asf.contains(Point(q).buffer(.7)) and not Z.bina(*q,.9) else None)
    # kedi, köpek, güvercin
    nk_=[k for k in K['kanca'] if k['t'] in('kapi','saksi') and ic.contains(Point(k['x'],k['z'])) and not Z.bina(k['x'],k['z'],.25)]
    for k in R.sample(nk_,26):
        if bosmu(k['x'],k['z'],.35): es('kedi' if R.random()<.85 else 'kopek',k['x'],k['z'],k['ry']+R.uniform(-50,50),yar=.3)
    for i in range(9): q=mc+yon(R.uniform(0,360))*R.uniform(3.8,6.5); (es('guvercin',*q,R.uniform(0,360)) if bosmu(*q,.2) else None)
    # mahalle sınırında yol bariyerleri
    for y in Yy:
        if y['tip'] not in('araba','parke'): continue
        l=LineString(y['P'])
        for g in (lambda x:(x.geoms if hasattr(x,'geoms') else [x]))(l.intersection(snr.exterior)):
            if g.is_empty or g.geom_type!='Point' or P['kara'].boundary.distance(g)<4: continue
            s=l.project(g); ng=max(1,round(2*y['hw']/2.2))
            for i in range(ng): q,t,n=boya(y,s,(i-(ng-1)/2)*2.2); q=q+(np.array([0,0])-q)/np.linalg.norm(q)*1.1; es('bariyer',*q,aci(t))
    # ---- grafikler
    yol=yol_graf(P,Z); kal=yaya_graf(P,Z,NK,boya)
    bol=[dict(ad=a,x=r3(x),z=r3(z),y=0,r=r) for a,(x,z),r in(('Meydan',mc,30),('Sahil',(100,20),70),('Çarşı',V(77,-12),30),('Yokuş',(-30,-95),45),('Okul',(-70,-140),40))]
    yaz=lambda L:sorted(L,key=lambda e:e['m'])
    J=dict(binalar=BIN,esya=yaz(ES),tabelalar=TAB,park=PARK,noktalar=list(NK.values()),yol=yol,kaldirim=kal,sinir=[dict(x=r3(a),y=0,z=r3(b)) for a,b in P['sinir']],bolgeler=bol)
    os.makedirs(os.path.dirname(JY),exist_ok=True); json.dump(J,open(JY,'w'),ensure_ascii=False,separators=(',',':')); json.dump(KAB,open(mp.HAR+'mahalle_kablo.json','w'))
    import collections; print('yerlesim:',{k:(len(v) if isinstance(v,list) else (len(v['dugum']),len(v['kenar']))) for k,v in J.items()},'kablo',len(KAB)); print(collections.Counter(e['m'] for e in ES))

def yol_graf(P,Z):
    """yalnız kapalı turlar (çıkmaz uç yok), sınır içinde"""
    D=[];ix={};E=set(); A=[y for y in P['Y'] if y['tip']=='araba']
    def dg(p):
        for i,q in enumerate(D):
            if math.hypot(q[0]-p[0],q[1]-p[1])<2.2: return i
        D.append((float(p[0]),float(p[1]))); return len(D)-1
    uc=[p for y in A for p in(y['P'][0],y['P'][-1])]
    for y in A:
        l=LineString(y['P']); S={0.,l.length}|{l.project(Point(p)) for p in uc if l.distance(Point(p))<1.6}; S=sorted(S); T=[S[0]]
        for a,b in zip(S,S[1:]):
            if b-a<1.5: continue
            n=max(1,round((b-a)/8.)); T+=[a+(b-a)*i/n for i in range(1,n+1)]
        I=[dg(l.interpolate(s).coords[0]) for s in T]; E|={(min(a,b),max(a,b)) for a,b in zip(I,I[1:]) if a!=b}
    E={e for e in E if all(abs(c)<181 for i in e for c in D[i])}
    while 1:
        d={}; [d.__setitem__(i,d.get(i,0)+1) for e in E for i in e]; k={e for e in E if min(d[e[0]],d[e[1]])<2}
        if not k: break
        E-=k
    return cikar(D,E,Z)
def cikar(D,E,Z):
    kom={}; [(kom.setdefault(a,[]).append(b),kom.setdefault(b,[]).append(a)) for a,b in E]; gor={}; en=[]
    for i in kom:
        if i in gor: continue
        y=[i]; gor[i]=1; g=[i]
        while y:
            for w in kom[y.pop()]:
                if w not in gor: gor[w]=1; y.append(w); g.append(w)
        en=g if len(g)>len(en) else en
    yn={a:i for i,a in enumerate(sorted(en))}; print('graf: en büyük bileşen',len(en),'/',len(gor)); return dict(dugum=[dict(x=r3(D[a][0]),y=r3(Z.y(*D[a])),z=r3(D[a][1])) for a in sorted(en)],kenar=[dict(a=yn[a],b=yn[b]) for a,b in sorted(E) if a in yn and b in yn])
def yaya_graf(P,Z,NK,boya):
    D=[];E=set(); snr=prep(Polygon(P['sinir']).buffer(-.6)); asf=P['asf']; asp=prep(asf)
    def dg(p): D.append((float(p[0]),float(p[1]))); return len(D)-1
    def kn(a,b): E.add((min(a,b),max(a,b))) if a!=b else None
    Y=P['Y']
    for y in Y:
        ofs=[y['hw']+y['sw']*.5+.1,-y['hw']-y['sw']*.5-.1] if y['tip']=='araba' else [0]
        for o in ofs:
            on=None
            for s in np.linspace(.6,y['L']-.6,max(2,int(y['L']/5.5))):
                q=boya(y,s,o)[0]; p=Point(q)
                if not snr.contains(p) or Z.bina(*q,.25) or (asp.contains(p) and y['tip']!='araba') or (y['tip']=='araba' and asp.contains(p.buffer(.2))): on=None; continue
                a=dg(q)
                if on is not None and Z.acik(D[on],D[a]) : kn(on,a)
                on=a
    from shapely.geometry import MultiPoint
    m=P['meydan']; c=np.array(m.centroid.coords[0])
    def halka(M):
        I=[dg(p) for p in M]; [kn(a,b) for a,b in zip(I,I[1:]+I[:1]) if Z.acik(D[a],D[b])]
    halka([p for p in list(m.buffer(-3.2).exterior.segmentize(6.).coords)[:-1]]); k=P['ozel']['kirmizi_okul']; f=yon(k['ry']); s=sag(k['ry']); [halka([np.array([k['x'],k['z']])+f*3+s*u for u in(-12,-6,0,6,12)]+[np.array([k['x'],k['z']])+f*4.6+s*u for u in(12,0,-12)])]
    kl=LineString(P['kiyi']); on=None
    for s in np.arange(2,kl.length,6.):
        a=np.array(kl.interpolate(s).coords[0]); b=np.array(kl.interpolate(min(kl.length,s+1)).coords[0]); t=b-a; n=np.array([t[1],-t[0]]); n=n if P['kara'].contains(Point(a+n*2)) else -n; q=a+n*2.2
        if not snr.contains(Point(q)) or Z.bina(*q,.3) or asp.contains(Point(q)): on=None; continue
        i=dg(q); (kn(on,i) if on is not None and Z.acik(D[on],D[i]) else None); on=i
    n0=len(D); PX=np.array(D)
    kot=np.array([Z.y(*p) for p in D])
    def bag(i,cap,m,asfalt=False):
        p=np.array(D[i]); X=np.array(D); d=np.hypot(*(X-p).T); k=0; yi=Z.y(*p)
        for j in np.argsort(d)[1:40]:
            j=int(j)
            if d[j]>cap or k>=m: break
            if (min(i,j),max(i,j)) in E: continue
            if not Z.acik(D[i],D[j]): continue
            l=LineString([D[i],D[j]])
            if not asfalt and l.intersection(asf).length>.3: continue
            if abs(yi-Z.y(*D[j]))>max(.9,.55*d[j]): continue
            kn(i,j); k+=1
    der={}; [der.__setitem__(i,der.get(i,0)+1) for e in E for i in e]
    for i in range(n0):
        if der.get(i,0)<2: bag(i,8.5,2)
    # kavşak ve yol boyu yaya geçişleri: karşı kaldırıma bağ
    for y in Y:
        if y['tip']!='araba': continue
        for s in list(np.arange(7,y['L']-5,34))+[y['L']-7]:
            a,b=boya(y,s,y['hw']+y['sw']*.5+.1)[0],boya(y,s,-y['hw']-y['sw']*.5-.1)[0]
            if all(snr.contains(Point(q)) and not Z.bina(*q,.2) for q in(a,b)): i,j=dg(a),dg(b); kn(i,j); bag(i,7,2); bag(j,7,2)
    at=('giris_araba','balkon_mujgan','oto_yikama')
    for n in NK.values():
        if n['ad'] in at or 'park' in n['ad']: continue
        i=dg((n['x'],n['z'])); bag(i,16,2)
        if not any(i in e for e in E): bag(i,40,2,True)
    # kopuk bileşenleri en yakın noktadan bağla
    for _ in range(12):
        kom={i:[] for i in range(len(D))}; [(kom[a].append(b),kom[b].append(a)) for a,b in E]; g=[-1]*len(D); c=0
        for i in range(len(D)):
            if g[i]>=0 or not kom[i]: continue
            y=[i]; g[i]=c
            while y:
                for w in kom[y.pop()]:
                    if g[w]<0: g[w]=c; y.append(w)
            c+=1
        g=np.array(g); 
        if c<2: break
        ana=np.bincount(g[g>=0]).argmax(); X=np.array(D); yap=0; A=np.where(g==ana)[0]
        for k in range(c):
            I=np.where(g==k)[0]
            if k==ana or len(I)<2: continue
            d=np.hypot(X[I][:,None,0]-X[A][None,:,0],X[I][:,None,1]-X[A][None,:,1]); 
            for q in np.argsort(d.ravel())[:30]:
                i,j=I[q//len(A)],A[q%len(A)]
                if d.ravel()[q]<16 and Z.acik(D[i],D[j]) and abs(Z.y(*D[i])-Z.y(*D[j]))<max(.9,.6*d.ravel()[q]): kn(int(i),int(j)); yap=1; break
        if not yap: break
    # hâlâ kopuk nokta varsa 1 m ızgarada yol ara (bina, duvar, asfalt, dik yer kapalı)
    import heapq
    for n in NK.values():
        if n['ad'] in at or 'park' in n['ad']: continue
        kom={i:[] for i in range(len(D))}; [(kom[a].append(b),kom[b].append(a)) for a,b in E]; i=min(range(len(D)),key=lambda i:(D[i][0]-n['x'])**2+(D[i][1]-n['z'])**2)
        def bil(b):
            g={b}; y=[b]
            while y:
                for w in kom[y.pop()]:
                    if w not in g: g.add(w); y.append(w)
            return g
        A=bil(min((j for j in range(n0) if kom[j]),key=lambda j:(D[j][0]-NK['meydan']['x'])**2+(D[j][1]-NK['meydan']['z'])**2))
        if i in A and math.hypot(D[i][0]-n['x'],D[i][1]-n['z'])<1.5: continue
        X=np.array([D[j] for j in A]); J=list(A); bas=(round(n['x']),round(n['z'])); Q=[(0,bas)]; G={bas:0}; on={}; son=None
        while Q and len(G)<9000:
            c_,p=heapq.heappop(Q)
            if c_>G[p]: continue
            d=np.hypot(*(X-p).T); j=int(d.argmin())
            if d[j]<2.5 and Z.acik(p,D[J[j]]): son=(p,J[j]); break
            for dx,dz in((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
                q=(p[0]+dx,p[1]+dz); u=math.hypot(dx,dz)
                if G.get(q,1e9)<=c_+u or Z.bina(*q,.4) or asp.contains(Point(q)) or not snr.contains(Point(q)) or abs(Z.y(*q)-Z.y(*p))>.6*u+.1 or not Z.acik((n['x'],n['z']) if p==bas else p,q,.1): continue
                G[q]=c_+u; on[q]=p; heapq.heappush(Q,(c_+u,q))
        if not son: print('yaya yolu bulunamadı',n['ad'],len(G)); continue
        yol=[son[0]]
        while yol[-1] in on: yol.append(on[yol[-1]])
        yol=yol[:-1]+[(n['x'],n['z'])]; sade=[yol[0]]; k=0                       # görüş hattıyla sadeleştir, en çok 5 m
        while k<len(yol)-1: m=max([k+1]+[m for m in range(k+1,min(k+6,len(yol))) if Z.acik(yol[k],yol[m],.3)]); sade.append(yol[m]); k=m
        I=[son[1]]+[dg(q) for q in sade]; [kn(a,b) for a,b in zip(I,I[1:])]; print('ızgara yolu',n['ad'],len(I))
    return cikar(D,E,Z)
if __name__=='__main__': yerlestir()
