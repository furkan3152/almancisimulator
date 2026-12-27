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
    def egim(s,m,x,z,ry):
        """eşya tabanı eğimde havada kalıyor mu"""
        if m not in AYAK: return False
        w,d,k=AYAK[m]; a,b=sag(ry)*w/2,yon(ry)*d/2; H=[s.y(x+u*a[0]+v*b[0],z+u*a[1]+v*b[1]) for u in(-1,0,1) for v in(-1,1)]; return max(H)-min(H)>k
    def acik(s,a,b,pay=.18): l=LineString([a,b]).buffer(pay); return not any(s.B[i].intersects(l) for i in s.T.query(l))
NKB=2.5                                                                    # nokta çevresinde boş kalan yarıçap
GOZ=[((104,48.3),285,470,160),((129,36.3),285,470,160),((82,56.4),285,470,160),((179,-158),338,368,125),((179,-158),326,338,60)]   # deniz ve köprü açık kalsın: göz, açı aralığı, uzaklık
AYAK=dict(tarh=(3.9,1.7,.44),bank=(1.5,.5,.13),piknik_masa=(1.7,1.5,.15),kamelya=(3.8,3.8,.20),saksi_grup=(1.2,.5,.14),cali=(.8,.8,.25),kaydirak=(.9,2.8,.18),salincak=(2.6,1.6,.18),spor_aleti=(1.1,.6,.10),masa_cay=(1.4,1.4,.10),masa_kahve=(1.7,1.7,.10),meyve_tezgahi=(1.7,.8,.22),kapi_onu=(1.5,.8,.16),cop_konteyner=(1.2,.8,.16),durak=(3,1.2,.2))    # taban genişliği, derinliği, altındaki en büyük kot farkı
def gorus(x,z): return not any(a<=u<=b for (gx,gz),a,b,m in GOZ if math.hypot(x-gx,z-gz)<m for u in[math.degrees(math.atan2(x-gx,z-gz))%360+q for q in(0,360)])
def yerlestir():
    P=mp.yukle(); K=json.load(open(mp.HAR+'mahalle_kanca.json')); R=random.Random(1961); Z=Yer(P); oz=json.load(open(mp.HAR+'ozel.json')) if os.path.exists(mp.HAR+'ozel.json') else {}; print('ozel.json:',len(oz),'kayıt' if oz else 'yok, varsayılan kapılar')
    BIN=[{k:b[k] for k in('m','x','y','z','ry')} for b in K['binalar']]; TAB=[dict(yazi=t['yazi'],x=r3(t['x']),y=r3(t['y']),z=r3(t['z']),ry=r3(t['ry']),g=r3(t['g']),h=r3(t['h']),renk=t['renk']) for t in K['tabela']]; ES=[]; NK={}; PARK=[]; KAB=[]; DIR=[]
    yollar={}; [yollar.setdefault(y['ad'],[]).append(y) for y in P['Y']]; Yy=P['Y']; cz=[LineString(y['P']) for y in Yy]; ic=box(-186,-186,186,186); snr=Polygon(P['sinir'])
    dolu=[]                                                                # (x,z,yarıçap)
    bosmu=lambda x,z,r:all((x-a)**2+(z-b)**2>(r+c)**2 for a,b,c in dolu)
    def es(m,x,z,ry=0,y=None,s=0,yar=0): 
        if y is None and m!='bariyer' and Z.asf.contains(Point(x,z)): return None
        e=dict(m=m,x=r3(x),y=r3(Z.y(x,z) if y is None else y),z=r3(z),ry=r3(ry%360)); (e.update(s=r3(s)) if s else None); ES.append(e); (dolu.append((x,z,yar)) if yar else None); return e
    def nk(ad,x,z,ry,y=None): NK[ad]=dict(ad=ad,x=r3(x),y=r3(Z.y(x,z) if y is None else y),z=r3(z),ry=r3(ry%360)); dolu.append((x,z,NKB if 'park' not in ad else 1.1))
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
    nk('turist_2',-30.,-112.,32.673,21.53)                                      # okulu gören yol kenarı; avluya araba sığmıyor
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
    sus=dict(levha=[],ip=[],cicek=[],afis=[],bayrak=[],ampul=[],salkim=[],sarmasik=K.get('sarmasik',[]))
    ES_=json.load(open(JY))['kaldirim'] if os.path.exists(JY) else dict(dugum=[],kenar=[]); YKL=[LineString([(ES_['dugum'][k]['x'],ES_['dugum'][k]['z']) for k in(e['a'],e['b'])]) for e in ES_['kenar']]; YKT=STRtree(YKL)      # yaya grafiği eşyadan bağımsızdır; önceki çıktıdaki çizgiler açık bırakılır
    yolda=lambda x,z,r:len(YKT.query(Point(x,z).buffer(r+.22),predicate='intersects'))>0
    def koy(m,x,z,ry=0,yar=.8,boy=None,**k):                               # dolu, bina, asfalt ve yaya çizgisi denetimli
        if not bosmu(x,z,yar) or Z.bina(x,z,boy or yar) or Z.asf.intersects(Point(x,z).buffer(yar)) or yolda(x,z,yar*.8) or Z.egim(m,x,z,ry): return None
        return es(m,x,z,ry,yar=yar,**k)
    acik=P['kor'].union(P['meydan']).union(P['asf']); ac_u=lambda q:acik.distance(Point(q)); R2=random.Random(77)      # sokağa bakan bahçe duvarlarına yer yer sarmaşık
    for a0,b0,a1,b1 in K['duvar']:
        q=np.array([(a0+a1)/2,(b0+b1)/2]); t=np.array([a1-a0,b1-b0]); L=np.linalg.norm(t)
        if L<2.2 or R2.random()>.40 or not ic.contains(Point(q)) or abs(Z.y(a0,b0)-Z.y(a1,b1))>.45: continue
        n=np.array([t[1],-t[0]])/L; n=n if ac_u(q+n)<ac_u(q-n) else -n
        if ac_u(q+n)<3.3: u=q+n*.14; sus['sarmasik'].append(dict(x=float(u[0]),y=min(Z.y(a0,b0),Z.y(a1,b1))-.12,z=float(u[1]),ry=aci(n),g=min(L-.2,R2.uniform(2.4,5.)),h=R2.uniform(1.25,1.6)))
    # ---- meydan: çınar altı kahve, çeşme, çiçekçi, lokanta önü
    ac_=lambda v:aci(VT)+v                                                  # meydan eksenine göre açı
    es('agac_cinar',*mc,30,s=1.35,yar=1.3); koy('agac_cinar',*V(62.5,14),110,1.)
    for a in(120,180,240,300): v=yon(ac_(a)); koy('bank',*(mc+v*2.9),ac_(a),.8)      # çınarın meydana bakan yanı
    for s,d in((81.6,15.6),(82.6,20.4),(85.6,12.6),(86.4,17.6),(86.,22.8),(90.2,10.2)): koy('masa_kahve',*V(s,d),R.uniform(-14,14)+aci(VT),1.15)
    q=V(67.5,21.5); koy('cesme',*q,aci(np.array([NK['meydan']['x'],NK['meydan']['z']])-q),1.5)
    for v,r in((yon(ac_(150))*2.3,20),(yon(ac_(330))*2.3,-30)): koy('saksi_grup',*(q+v),aci(v)+r,.6)
    next((1 for s,d,r in((61.,24.2,aci(VT)),(66.,27.,aci(VK)),(74.5,29.,aci(VT)),(58.,12.,aci(VT)),(92.,8.,aci(VT)+180),(94.5,12.5,aci(-VT)),(94.5,23.,aci(-VT)),(73.,7.5,aci(VK))) if math.dist(V(s,d),(NK['turist_1']['x'],NK['turist_1']['z']))>8.5 and math.dist(V(s,d),(NK['simit_1']['x'],NK['simit_1']['z']))>5. and koy('cicekci',*V(s,d),r,1.35)),0) or print('çiçekçi sığmadı')
    for s,d in((89,28.4),(68.4,28.6)):
        q=V(s,d)
        if koy('agac_erguvan' if s>80 else 'agac_cinar',*q,R.uniform(0,360),.8,s=.92): [koy('bank',*(q+yon(ac_(a))*1.9),ac_(a),.75) for a in(0,180)]
    for s,d in((69.6,31.2),(64.6,31.4)): koy('masa_kahve',*V(s,d),aci(VK)+R.uniform(-9,9),1.1)      # lokanta önü
    o=O['kahvehane']
    for i,(a,b) in enumerate(((-3.3,3.2),(3.1,3.3),(-3.4,6.0),(-.2,6.2),(3.1,6.1))): koy('masa_kahve',*dny(o,a,-b),o['ry']+R.uniform(-9,9),1.45)
    for s,d,r in((96.9,33.2,aci(-VT)),(57.4,33.6,aci(VK)),(58,5.4,aci(VT)),(97.,17.9,aci(-VT)),(97.,5.6,aci(-VT))): koy('saksi_grup',*V(s,d),r,.55)
    koy('cop_konteyner',*V(93.6,6.),aci(VK),.9)
    ust=lambda id,h:O[id]['y']+h; cin=np.array([mc[0],Z.y(*mc)+5.3,mc[1]])
    for id,x,h in(('kahvehane',-3.6,6.6),('otel',0.,6.8),('lokanta',2.6,6.9),('berber',0.,6.6),('bakkal',-1.,6.6)): q=dny(O[id],x,-.12); sus['bayrak' if id not in('kahvehane',) else 'ampul'].append([q[0],ust(id,h),q[1],*cin,1.])
    q=dny(O['kahvehane'],3.6,-.12); sus['ampul'].append([q[0],ust('kahvehane',6.5),q[1],*(cin+[0,-.3,0]),1.2]); q=dny(O['kahvehane'],0.,-.12); sus['bayrak'].append([q[0],ust('kahvehane',7.4),q[1],*(cin+[0,.5,0]),1.])
    # inşaat
    o=O['insaat']
    for m_,a,b in(('tugla_yigini',-3.4,1.5),('cimento_torba',4.4,1.),('el_arabasi',3.6,2.6),('demir_filiz',5.2,2.6)): q=dny(o,a,-b); (es(m_,*q,o['ry']+R.uniform(-25,25),yar=.8) if not Z.asf.contains(Point(q)) else None)
    # çay bahçesi masaları (yapı masasız gelir)
    o=O['cay_bahcesi']
    for i in range(6):
        k=o['nk'].get('masa_%d'%(i+1)); 
        if k is None: continue
        q=dny(o,k[0],k[1]); es('masa_cay' if i%2 else 'masa_kahve',*q,R.uniform(0,90),y=o['y'],yar=.9)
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
    ipler=[]
    for k in sorted(H,key=lambda k:math.hypot(k['x']+45,k['z']+5)):                                                            # karşılıklı cephe: kablo ya da çamaşır ipi
        if R.random()>.46 or k['t']!='klima': continue
        n=yon(k['ry']); a=np.array([k['x'],k['z']])+n*.06; l=LineString([a+n*.3,a+n*11]); en=None
        for j in Z.T.query(l):
            g=Z.B[j].intersection(l)
            if not g.is_empty and j<len(P['B']): d=g.distance(Point(a)); en=(d,j) if en is None or d<en[0] else en
        if not en or en[0]<3.4: continue
        b=a+n*en[0]; j=en[1]; y0=k['y']+R.uniform(.9,1.6); ust=K['tepe'][j]['ust'] if K['tepe'][j]['no']==j else 0
        if y0>ust-.5: continue
        yer=max(Z.y(*(a+n)),Z.y(*(b-n)),Z.y(*((a+b)/2)))
        if en[0]<11.5 and y0-yer>(5.4 if P['asf'].intersects(LineString([a,b])) else 4.6) and len(ipler)<46 and all(math.hypot(a[0]-u,a[1]-v)>7 for u,v in ipler): ipler.append(tuple(a)); sus['ip'].append([a[0],y0,a[1],b[0],y0+R.uniform(-.25,.25),b[1],.03*en[0]+.08])
        elif y0-yer>4.6: KAB.append([a[0],y0,a[1],b[0],y0+R.uniform(-.4,.4),b[1],.06*en[0]+.1])
    # ---- cephe eşyaları
    for k in K['kanca']:
        icde=ic.contains(Point(k['x'],k['z']))
        if not icde: continue
        t=k['t']; z=R.random()
        if t=='klima' and z<.34: es('klima',k['x'],k['z'],k['ry'],y=k['y'])
        elif t=='pencere' and z<.20: n=yon(k['ry'])*.0; es('saksi',k['x']+n[0],k['z']+n[1],k['ry'],y=k['y']+.0,s=.62)
        elif t=='canak' and z<.15: es('canak_anten',k['x'],k['z'],k['ry'],y=k['y'])
        elif t=='balkon':
            if z<.5: es('camasir_balkon',k['x'],k['z'],k['ry'],y=k['y'])
            elif z<.85: q=sag(k['ry'])*(k['g']/2-.3); es('saksi',k['x']+q[0],k['z']+q[1],k['ry'],y=k['y']); es('kahve_sandalye',k['x']-q[0]*.6,k['z']-q[1]*.6,k['ry'],y=k['y']) if z<.7 else None
        elif t=='saksi' and z<.12 and bosmu(k['x'],k['z'],.25) and not Z.bina(k['x'],k['z'],.12): es('saksi',k['x'],k['z'],k['ry'],yar=.2)
        elif t=='duk':
            n=yon(k['ry']); s=sag(k['ry']); q=np.array([k['x'],k['z']])+n*.62; 
            if k['tur']=='manav' or (k['tur'] in('bakkal','kuruyemis') and z<.4): (es('meyve_tezgahi',*q,k['ry'],yar=1.) if bosmu(*q,1.) and not Z.egim('meyve_tezgahi',*q,k['ry']) and not Z.asf.contains(Point(q+n*.7)) and any(P['asf'].distance(Point(q))>1.2 for _ in[0]) else None)
            elif k['tur']=='lokal' and z<.8: q=q+s*1.2; koy('masa_cay',*(q+n*.5),k['ry'],.95) if not any(l.distance(Point(q+n*.5))<1.5 for l,y in zip(cz,Yy) if y['tip']=='parke') else None
    # ---- esnaf: kapı yanında iskemle, bakkalda dondurma dolabı; vitrin önünde duvara yakın
    for i,k in enumerate(k for k in K['kanca'] if k['t']=='duk' and ic.contains(Point(k['x'],k['z']))):
        n=yon(k['ry']); s=sag(k['ry']); dn=k['tur'] in('bakkal','kuruyemis'); q0=np.array([k['x'],k['z']])
        for u in(1.5,-1.5,2.1,-2.1):
            q=q0+n*(.50 if dn else .30)+s*u
            if any(e['m']=='meyve_tezgahi' and math.hypot(e['x']-q[0],e['z']-q[1])<1.7 for e in ES) or abs(Z.y(*(q+s*.4))-Z.y(*(q-s*.4)))>.09: continue
            if bosmu(*q,.4) and not Z.asf.intersects(Point(q).buffer(.6)) and not Z.bina(*q,.24) and not yolda(*q,.30 if dn else .10): es('buzdolabi_dondurma' if dn else 'kahve_sandalye',*q,k['ry']+(0 if dn else R.uniform(-22,22)),yar=.5); break
    # ---- kapı önleri: iskemleli sohbet yalnız parke sokak ve merdiven başında, saksı her yerde; yürüme çizgisi açık
    KP=[k for k in K['kanca'] if k['t']=='kapi' and k['on'] and ic.contains(Point(k['x'],k['z'])) and snr.contains(Point(k['x'],k['z']))]; KP.sort(key=lambda k:math.hypot(k['x']+63,k['z']-2)); sohbet=[]; grup=[]; tek=[]
    yaya_=unary_union([c.buffer(.42) for c,y in zip(cz,Yy) if y['tip'] in('parke','yaya','merdiven')]+[c.buffer(y['hw']+y['sw']*.5+.42).difference(c.buffer(y['hw']+y['sw']*.5-.22)) for c,y in zip(cz,Yy) if y['tip']=='araba']); from shapely import affinity as af
    def duvarda(k,m,w,dr,yn,ara,L):                                        # duvara yaslı, kapının yanında; yn: sağ/sol
        n=yon(k['ry']); v=sag(k['ry']); q=np.array([k['x'],k['z']])-n*(1.2-dr/2-.06)+v*yn*(.75+w/2); g=af.translate(af.rotate(box(-w/2,-dr/2,w/2,dr/2),-k['ry'],origin=(0,0)),*q)
        if any(math.hypot(*(q-p))<ara for p in L) or g.intersects(yaya_) or Z.asf.intersects(g.buffer(.15)) or P['Z']['merdiven'].intersects(g) or any(Z.B[i].intersects(g) for i in Z.T.query(g)) or not bosmu(*q,w*.42): return None
        if not all(Z.bina(*(q+v*u-n*(dr/2+.22))) for u in(-w*.4,w*.4)) or Z.egim(m,*q,k['ry']): return None
        L.append(q); return es(m,*q,k['ry'],yar=w*.45)
    for k in KP:
        yn=R.choice((-1,1)); e=len(sohbet)<20 and (duvarda(k,'kapi_onu',1.56,.92,yn,16,sohbet) or duvarda(k,'kapi_onu',1.56,.92,-yn,16,sohbet))
        if e and R.random()<.7: q=np.array([e['x'],e['z']])+sag(e['ry'])*1.15*yn+yon(e['ry'])*.1; (es('kedi',*q,e['ry']+R.uniform(-60,60),yar=.3) if not Z.bina(*q,.2) and bosmu(*q,.1) else None)
        if len(grup)<46: duvarda(k,'saksi_grup',1.32,.58,-yn if e else yn,9,grup) or duvarda(k,'saksi_grup',1.32,.58,yn if e else -yn,9,grup)
        if len(sus['salkim'])<9 and R.random()<.5 and all(math.hypot(k['x']-a[0],k['z']-a[2])>24 for a in sus['salkim']): n=yon(k['ry'])*1.14; sus['salkim'].append([k['x']-n[0],Z.y(k['x'],k['z'])+3.75,k['z']-n[1],k['ry'],R.uniform(2.3,3.)])
        if len(tek)<62 and all(math.hypot(k['x']-a,k['z']-b)>7.5 for a,b in tek) and all(math.hypot(k['x']-a,k['z']-b)>4 for a,b in grup): tek.append((k['x'],k['z']))
        else: continue
        for yn_ in(1,-1):                                                  # basamağın iki yanında saksı
            n=yon(k['ry']); v=sag(k['ry'])*yn_
            for u in((.86,1.28) if yn_==yn else (.86,)):
                q=np.array([k['x'],k['z']])-n*.98+v*u
                if bosmu(*q,.16) and not Z.bina(*q,.13) and Z.bina(*(q-n*.45)) and not Z.asf.intersects(Point(q).buffer(.3)) and not P['Z']['merdiven'].contains(Point(q)) and not yolda(*q,.05): es('saksi' if R.random()<.6 else 'saksi_kil',*q,R.uniform(0,360),s=R.uniform(.95,1.3),yar=.16)
    for y in Yy:                                                           # merdiven koltuk duvarında teneke saksılar
        if y['tip']!='merdiven': continue
        B=[(0,float(y['h'][0]),float(y['h'][0]))]+list(y['bas'])+[(y['L'],float(y['h'][-1]),float(y['h'][-1]))]; yn=1; son=-9; sik=4. if y['ad']=='Renkli Merdiven' else 6.5
        for i in range(len(B)-1):
            s0,h=B[i][0],B[i][2]+BORD; s1=B[i+1][0]; n_=max(1,math.ceil((s1-s0)/2.5)) 
            for j in range(n_):
                m_=s0+(s1-s0)*(j+.5)/n_
                if m_-son<sik or m_<.8 or m_>y['L']-.8: continue
                def ust(s_,ek): q,t,n=boya(y,s_,yn*(y['hw']+.27)); return max(float(mp.oku(P['H'],*q))+.42,h+.25,ek)
                a_=ust(s0+(s1-s0)*j/n_,B[i-1][2]+BORD+.25 if j==0 and i else 0); b_=ust(s0+(s1-s0)*(j+1)/n_,B[i+1][2]+BORD+.25 if j==n_-1 else 0); q,t,n=boya(y,m_,yn*(y['hw']+.135))
                if not ic.contains(Point(q)) or abs(a_-b_)>.12 or Z.bina(*q,.12): continue
                es('saksi' if yn>0 else 'saksi_kil',*q,R.uniform(0,90),y=(a_+b_)/2,s=.78); son=m_; yn=-yn
    # ---- düğün salonu önü: çelenkler, çiçekli tak, ampul dizileri
    o=O['dugun_salonu']
    for a in(-8.6,-7.2,-5.8,-4.4,4.4,5.8,7.2,8.6): next((1 for b in(-.75,-1.1,-1.6,-2.2,-3.1) if koy('celenk',*dny(o,a,b),o['ry']+a*1.2,.5,.42)),0)
    U=lambda a,b,h:[*(lambda q:(float(q[0]),o['y']+h,float(q[1])))(dny(o,a,-b))]      # revak: sütun ekseni ±2.1 ve ±3.85, başlık altı 4.5 m; yerde ayak yok, kapı önü açık
    for a,b,sr in((-3.85,-2.1,.30),(-2.1,2.1,.42),(2.1,3.85,.30)): sus['cicek'].append([*U(a,1.72,4.62),*U(b,1.72,4.62),sr,o['ry']])
    for a in(-2.1,2.1): sus['cicek'].append([*U(a,1.52,.95),*U(a,1.52,4.55),0.,o['ry']])
    sus['afis'].append([*U(0,1.62,3.36),o['ry'],3.0,.64])
    for a,b in((-9.6,-3.9),(9.6,3.9)): sus['ampul'].append([*U(a,.12,6.6),*U(b,1.6,4.75),.5])
    # ---- çarşı ve yokuşlarda cepheden cepheye bayrak ipi
    Tb=STRtree([b['p'] for b in P['B']])
    for ad,ist,ara in(('Vodina Caddesi',7,17),('Yıldırım Caddesi',6,19),('Sancaktar Yokuşu',3,15),('Camcı Çeşmesi',2,20)):
        y=max(yollar[ad],key=lambda y:y['L']); son=-99; say=0
        for s in np.arange(8,y['L']-6,2.):
            if say>=ist or s-son<ara: continue
            q,t,n=boya(y,s,0); U=[]
            if not ic.contains(Point(q)): continue
            for w_ in(1,-1):
                l=LineString([q,q+n*w_*13]); U.append(min(((P['B'][i]['p'].intersection(l).distance(Point(q)),i) for i in Tb.query(l,predicate='intersects')),default=None))
            if None in U: continue
            ta=min(K['tepe'][i]['ust'] for _,i in U)-.7; h=min(Z.y(*q)+6.4+.5*math.sin(s),ta)
            if h<Z.y(*q)+5.5: continue
            a,b=q+n*(U[0][0]-.03),q-n*(U[1][0]-.03); sus['bayrak'].append([a[0],h,a[1],b[0],h,b[1],.6]); son=s; say+=1
    # ---- park etmiş araçlar, çöp, trafik ışığı, durak
    AR=['hatchback_a','sedan_b','eski_sedan','hatchback_a','sedan_b','kamyonet','minibus']
    for ad,c in C.items():
        for i,(m,ry) in enumerate(c['yer']):
            if (ad,i) in ayr or R.random()<.05 or any(math.hypot(n['x']-m[0],n['z']-m[1])<4.4 for a,n in NK.items() if 'park' not in a and a!='balkon_mujgan'): continue      # kapı önüne araba bırakılmaz
            PARK.append(dict(m=R.choice(AR),x=r3(m[0]),y=r3(Z.y(*m)),z=r3(m[1]),ry=r3(ry))); dolu.append((*m,2.4))
    o=O['taksi_duragi']; ys=LineString(yollar['Vodina Caddesi'][0]['P'])
    for y in Yy:                                                           # dar sokakta duvara yaslı tek tük araba
        if y['tip']!='parke' or y['L']<30: continue
        son_=-99
        for s in np.arange(12,y['L']-10,5.5):
            if s-son_<(24 if y['L']>70 else 17) or len(PARK)>=30: continue
            q,t,n=boya(y,s,(y['hw']-1.02)*(1 if int(s/29)%2 else -1)); g=box(-.95,-2.35,.95,2.35); from shapely import affinity as af; g=af.translate(af.rotate(g,-aci(t),origin=(0,0)),*q); eg=abs(Z.y(*(q+t*2))-Z.y(*(q-t*2)))/4
            if eg>.09 or not ic.contains(g) or not snr.contains(g) or any(Z.B[i].intersects(g) for i in Z.T.query(g)) or P['asf'].distance(g)<2 or not bosmu(*q,2.3) or P['Z']['merdiven'].distance(g)<2.: continue
            PARK.append(dict(m=R.choice(AR[:5]),x=r3(q[0]),y=r3(Z.y(*q)),z=r3(q[1]),ry=r3(aci(t)))); dolu.append((*q,2.4)); son_=s
    n_=0
    for y in Yy:
        if y['tip'] not in('araba','parke') or y['L']<40: continue
        for s in np.arange(22,y['L']-15,75):
            for ds in range(0,40,2):
                q,t,n=boya(y,s+ds,(y['hw']+.95 if y['tip']=='araba' else y['hw']-.5)*(1 if n_%2 else -1))
                if ic.contains(Point(q)) and snr.contains(Point(q)) and not Z.bina(*q,.75) and not Z.asf.intersects(Point(q).buffer(.6)) and bosmu(*q,1.2) and s+ds<y['L']-8 and not yolda(*q,.62) and not Z.egim('cop_konteyner',*q,aci(n)) and P['Z']['merdiven'].distance(Point(q))>2: es('cop_konteyner',*q,aci(-n*(1 if n_%2 else -1)),yar=1.); n_+=1; break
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
    # ---- rıhtım: kenarda olta ve babalar, ortada yürüyüş, içeride lamba-bank ritmi, çimde ağaç sırası
    def rihtim(s): a=np.array(kiy.interpolate(s).coords[0]); b=np.array(kiy.interpolate(min(kiy.length,s+1)).coords[0]); t=(b-a)/np.linalg.norm(b-a); n=np.array([t[1],-t[0]]); n=n if P['kara'].contains(Point(a+n*2)) else -n; return a,t,n
    IC=[s for s in np.arange(4,kiy.length-4,1.) if ic.contains(Point(rihtim(s)[0]))]; xs=lambda x:min(IC,key=lambda s:abs(rihtim(s)[0][0]-x)); s0,s1=IC[0],IC[-1]
    for x in(112.6,116.2,119.8,137.2,140.8): a,t,n=rihtim(xs(x)); koy('masa_cay',*(a+n*3.75),aci(t),.95)      # çay bahçesinin rıhtım masaları
    a,t,n=rihtim(xs(143.5)); koy('guneslik_masa',*(a+n*4.),aci(t),1.3)
    for x in(58.,61.5,64.5,73.,91.,122.,125.,146.5,152.,156.,-8.,-3.,14.,31.): a,t,n=rihtim(xs(x)); koy('balikci_olta',*(a+n*1.0),aci(-n)+R.uniform(-8,8),.45)
    for i,x in enumerate((66.5,69.3,72.1,74.9)): a,t,n=rihtim(xs(x)); es('kayik',*(a-n*2.7),aci(n)+R.uniform(-5,5),y=0.,yar=.5)      # yan yana bağlı sandallar
    for i,s in enumerate(np.arange(s0+3,s1-2,7.)):
        a,t,n=rihtim(s); m_=('sokak_lambasi','bank','bank')[i%3]; q=a+n*(4.55 if i%3==0 else 4.35)
        if not Z.asf.intersects(Point(q).buffer(.7)): koy(m_,*q,aci(-n),.8)
        if i%2==0: q=a+n*7.3; (koy('tarh',*q,aci(t),1.4) if P['Z']['cim'].contains(Point(q).buffer(1.2)) else None)
        if i%5==3: q=a+n*R.uniform(.9,1.3); (es('marti',*q,R.uniform(0,360)) if bosmu(*q,.3) else None)
        if i%6==1 and R.random()<.6: q=a-n*R.uniform(1.8,2.8); (es('kayik',*q,aci(t)+R.uniform(-9,9),y=0.) if bosmu(*q,3.2) else None)
    cimg=P['Z']['cim']; ci=prep(cimg.buffer(-1.1)); ag=[]
    egik=lambda x,z:np.ptp([Z.y(x+.8*math.cos(t),z+.8*math.sin(t)) for t in np.arange(0,6.2,.8)])>.20      # çınarın taş çanağı yalnız düz yere
    def agac(m,x,z,ara=6.,s=(.85,1.15),yar=.9):
        if not ci.contains(Point(x,z)) or not ic.contains(Point(x,z)) or not snr.contains(Point(x,z)) or not gorus(x,z) or any((x-a)**2+(z-b)**2<ara**2 for a,b in ag) or not bosmu(x,z,yar) or Z.bina(x,z,2.2): return
        if m=='agac_cinar' and egik(x,z): m='agac_erguvan'
        ag.append((x,z)); return es(m,x,z,R.uniform(0,360),s=R.uniform(*s),yar=yar)
    for i,s in enumerate(np.arange(s0+6,s1,13.)): a,t,n=rihtim(s); agac(('agac_erguvan','agac_cam','agac_erguvan','agac_cinar')[i%4],*(a+n*R.uniform(7.6,9.)))
    # cadde boyu ağaç sırası (çimen tarafı), aralarda çiçekli çalı
    for ad,TR,ar_ in(('Sahil Caddesi',('agac_cinar','agac_cinar','agac_erguvan'),15.),('Ayvansaray Caddesi',('agac_cinar','agac_cam'),17.),('Kuzey Bağlantı',('agac_cinar',),16.)):
        for y in yollar[ad]:
            for yn in(-1,1):
                for i,s in enumerate(np.arange(9,y['L']-6,ar_)):
                    q,t,n=boya(y,s,yn*(y['hw']+y['sw']+1.7)); agac(TR[i%len(TR)],*q,ara=8.); q,t,n=boya(y,s+ar_/2,yn*(y['hw']+y['sw']+1.5)); (koy('cali',*q,aci(t),.8,s=R.uniform(.8,1.1)) if ci.contains(Point(q)) and ic.contains(Point(q)) and i%2==0 else None)
    # giriş çimi: köprü manzarası açık kalsın, zemin boş kalmasın: cadde boyunca tarh ve denize dönük bank; sınır dışında çam ve erguvan öbekleri
    y=yollar['Sahil Caddesi'][0]
    for i,s in enumerate(np.arange(16,y['L']-10,5.5)):
        for yn in(-1,1):
            q,t,n=boya(y,s,yn*(y['hw']+y['sw']+(2.1 if i%2==0 else 1.2))); 
            if cimg.contains(Point(q).buffer(1.)) and q[0]>120: koy('tarh' if i%2==0 else 'bank',*q,aci(t) if i%2==0 else aci(n*yn),1.4 if i%2==0 else .8) or (i%2==0 and [koy('cali',*(q+t*u),R.uniform(0,360),.5,s=v) for u,v in((-.9,.8),(.5,1.05))])
    for x,z in((174,-116),(164,-92),(178,-90),(154,-70),(186,-122),(170,-66)):      # manzaralı oturma: iki bank, ortada tarh
        if koy('tarh',x,z,R.uniform(0,180),1.4): [koy('bank',x+dx,z-1.9,a_,.8) for dx,a_ in((-1.5,8),(1.5,-8))]; koy('cali',x+3.6,z-.6,R.uniform(0,90),.7,s=.9)
    for x,z,m_,k_ in((206,-128,'agac_cam',5),(222,-100,'agac_erguvan',4),(203,-86,'agac_cam',4),(226,-140,'agac_cinar',4),(212,-60,'agac_erguvan',4),(198,-150,'agac_cinar',2)):
        for k in range(k_):
            q=np.array([x,z])+yon(k*137.5)*(0 if k==0 else R.uniform(5,9))
            if ci.contains(Point(q)) and gorus(*q) and all((q[0]-a)**2+(q[1]-b)**2>25 for a,b in ag): ag.append(tuple(q)); es(m_,*q,R.uniform(0,360),s=R.uniform(.85,1.2),yar=.9)
    # park donanımı: önce amaçlı köşeler
    YP=[(LineString(y['P']),y) for y in Yy if y['tip']=='yaya']
    def kose(m,x,z,ry=0,yar=1.5,**k): return koy(m,x,z,ry,yar,**k) if cimg.contains(Point(x,z).buffer(yar*.8)) else print('köşe sığmadı',m,x,z)
    kose('salincak',146,0,28,2.1); kose('kaydirak',151.5,6,205,2.2); kose('salincak',152,-7,118,2.1); [kose('bank',x,z,r,.8) for x,z,r in((141.5,5.5,115),(157.5,-1,280),(147,-11,10))]; [kose('spor_aleti',136+i*2.8,-15-i*1.5,28,1.1) for i in range(4)]
    kose('kamelya',112,16,200,2.8); kose('kamelya',163,16,190,2.8); kose('kamelya',113,-17,60,2.8); kose('kamelya',31,60,50,2.8); kose('kamelya',-22,101,20,2.8); kose('kamelya',-78,127,140,2.8)
    [kose('piknik_masa',x,z,r,1.3) for x,z,r in((98,14,20),(102,2,75),(94,-6,140),(172,-6,40),(168,-16,95),(176,-20,150),(44,34,30),(50,27,100),(-8,86,20),(-1,78,110),(-60,118,60),(-52,111,130),(74,40,15),(80,31,80))]
    [kose('spor_aleti',-34+i*2.6,86+i*.4,190,1.1) for i in range(3)]; kose('salincak',8,42,120,2.1); kose('kaydirak',14,47,240,2.2); kose('bank',5,49,150,.8)
    KR=[]; TR=('agac_cam','agac_cinar','agac_erguvan','agac_cam','agac_cinar')                       # koru öbekleri: tek tür, arası açık çimen
    for _ in range(1500):
        x,z=R.uniform(-150,186),R.uniform(-186,186)
        if len(KR)<30 and ci.contains(Point(x,z).buffer(5)) and all(math.hypot(x-a,z-b)>27 for a,b in KR) and gorus(x,z): KR.append((x,z)); T_=TR[len(KR)%5]; [agac(T_,*(np.array([x,z])+yon(k*137.5)*(0 if k==0 else R.uniform(4.8,9.))),ara=5.2,s=(.82,1.2)) for k in range(R.randint(4,6))]; koy('cali',*(np.array([x,z])+yon(R.uniform(0,360))*3.),R.uniform(0,360),.7,s=1.2)
    for l,y in YP:                                                         # park yolu: bank + çiçek tarhı
        for i,s in enumerate(np.arange(4,y['L']-3,8.5)):
            yn=1 if i%4<2 else -1; q,t,n=boya(y,s,yn*(y['hw']+.75)); (koy('bank' if i%2==0 else 'cali',*q,aci(-n*yn),.8,**({} if i%2==0 else dict(s=.85))) if ic.contains(Point(q)) and not Z.asf.intersects(Point(q).buffer(1.)) else None)
    # avlular: yalnız sokaktan görünen kuşak
    avl=P['Z']['avlu'].buffer(-1.2).intersection(P['kor'].union(P['meydan']).buffer(13)); ap=prep(avl); n=0
    for _ in range(3600):
        x,z=R.uniform(-186,186),R.uniform(-186,186); p=Point(x,z)
        if not ap.contains(p) or any((x-a)**2+(z-b)**2<49 for a,b in ag) or not bosmu(x,z,1.2) or Z.bina(x,z,1.6) or not snr.contains(p): continue
        ag.append((x,z)); m_=R.choice(('agac_cinar','agac_servi','cali','agac_erguvan','agac_servi','cali')); m_='agac_servi' if m_=='agac_cinar' and egik(x,z) else m_; es(m_,x,z,R.uniform(0,360),s=R.uniform(.7,1.) if m_!='cali' else R.uniform(.9,1.4),yar=.7)
    # cepheden sokağa çıkan küçük levhalar (iki yüzlü; hepsi tek ağda)
    LV=dict(bakkal=['SOĞUK SU','GAZETE'],kumas=['TERZİ','YÜN'],hirdavat=['ANAHTAR','BOYA'],firin=['FIRIN','SİMİT'],kasap=['KASAP'],manav=['MANAV'],berber=['BERBER','KUAFÖR'],zuccaciye=['HER ŞEY VAR'],ayakkabi=['LOSTRA','TAMİR'],emlak=['EMLAK'],kuruyemis=['LEBLEBİ','AKTAR'],lokal=['ÇAY','OKEY']); say=0
    from mahalle import TABAD; tur={a:k for k,v in TABAD.items() for a in v}
    for i,t in enumerate(K['tabela']):
        if t['yazi'] not in tur or not ic.contains(Point(t['x'],t['z'])): continue
        k=tur[t['yazi']]; v=sag(t['ry']); n=yon(t['ry']); q=np.array([t['x'],t['z']])+v*(t['g']/2-.05)*(1 if i%2 else -1)+n*.50; y=t['y']+t['h']/2+.42
        if Z.bina(*q,.3) or y-Z.y(*q)<3.: continue
        yz=LV[k][say%len(LV[k])]; rk=('kirmizi','mavi','yesil_koyu','siyah','bordo','sari')[(say*5+i)%6]; say+=1; sus['levha'].append([q[0]-n[0]*.5,y,q[1]-n[1]*.5,t['ry'],.90,.46])
        for e in(90,-90): TAB.append(dict(yazi=yz,x=r3(q[0]),y=r3(y),z=r3(q[1]),ry=r3((t['ry']+e)%360),g=.80,h=.42,renk=rk))
    # kedi, köpek, güvercin
    nk_=[k for k in K['kanca'] if k['t'] in('kapi','saksi') and ic.contains(Point(k['x'],k['z'])) and not Z.bina(k['x'],k['z'],.25)]
    for k in R.sample(nk_,22):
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
    os.makedirs(os.path.dirname(JY),exist_ok=True); json.dump(J,open(JY,'w'),ensure_ascii=False,separators=(',',':')); json.dump(KAB,open(mp.HAR+'mahalle_kablo.json','w')); json.dump(sus,open(mp.HAR+'mahalle_sus.json','w'))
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
