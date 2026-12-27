"""Mahalle planı: OSM + yükselti (terrarium DEM) -> yollar, parseller, bina taban izleri, zemin sınıfları, kot ızgarası.
Unity koordinatı kullanılır: x doğu, z kuzey, y yukarı; merkez = OSM metre (130,-50). Gerekir: numpy, scipy, shapely.
Çıktı: Tools/harita/mahalle_plan.pkl (mahalle.py ve mahalle_yerles.py okur)."""
import os, sys, math, random, pickle, heapq, xml.etree.ElementTree as ET
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, box
from shapely.ops import unary_union
from shapely import affinity
from shapely.strtree import STRtree
from shapely.prepared import prep
from scipy import ndimage as nd, sparse as sp
from scipy.sparse.linalg import spsolve
KOK=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..')); HAR=os.path.join(KOK,'Tools/harita/'); CIKTI=HAR+'mahalle_plan.pkl'
C0=(130.,-50.); YAR=190.; HALKA=48.; R=random.Random(1453)
K=math.cos(math.radians(41.031))*111320
def m2(lon,lat): return ((lon-28.9487)*K-C0[0],(lat-41.0311)*111130-C0[1])
def L_(P): return [(x-C0[0],y-C0[1]) for x,y in P]
np.set_printoptions(suppress=True)

# ------------------------------------------------ yükselti
def dem():
    f=HAR+'dem_fener.npy'
    if os.path.exists(f): return np.load(f)
    from PIL import Image; import subprocess
    n=2**15; T={}; g=np.arange(-240.,241.); A=np.zeros((481,481),np.float32); kls=os.environ.get('DEM_KLS','/root/almanci_kaynak/mahalle/dem'); os.makedirs(kls,exist_ok=True)
    for j,z in enumerate(g):
        lat=41.0311+(z+C0[1])/111130; r=math.radians(lat); Y=(1-math.asinh(math.tan(r))/math.pi)/2*n
        for i,x in enumerate(g):
            X=(28.9487+(x+C0[0])/K+180)/360*n; k=(int(X),int(Y))
            if k not in T:
                p=f'{kls}/{k[0]}_{k[1]}.png'
                if not os.path.exists(p): subprocess.run(['curl','-sf','-o',p,f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/15/{k[0]}/{k[1]}.png'],check=True)
                q=np.asarray(Image.open(p).convert('RGB')).astype(np.float64); T[k]=q[...,0]*256+q[...,1]+q[...,2]/256-32768
            A[j,i]=T[k][int(Y%1*256),int(X%1*256)]
    A=nd.gaussian_filter(A,5); np.save(f,A.astype(np.float32)); return A
G0,GN=-240.,481
def oku(A,x,z):
    x=np.clip(np.asarray(x,float)-G0,0,GN-1.001); z=np.clip(np.asarray(z,float)-G0,0,GN-1.001); i=x.astype(int); j=z.astype(int); fx=x-i; fz=z-j
    return (A[j,i]*(1-fx)+A[j,i+1]*fx)*(1-fz)+(A[j+1,i]*(1-fx)+A[j+1,i+1]*fx)*fz

# ------------------------------------------------ OSM
def osm():
    r=ET.parse(HAR+'fener_balat.osm').getroot(); N={n.get('id'):m2(float(n.get('lon')),float(n.get('lat'))) for n in r.iter('node')}; W=[]
    for w in r.iter('way'): W.append(([a.get('ref') for a in w.findall('nd') if a.get('ref') in N],{t.get('k'):t.get('v') for t in w.findall('tag')}))
    return N,W
KIYI=L_([(30,240),(60,185),(83,148),(92,135),(120,100),(140,68),(158,41),(197,13),(213,11),(278,-16),(296,-4),(306,-3),(316,-16),(330,-32),(352,-62),(420,-120)])
# taşıt yolları: ad, duraklar (OSM metre), yarı genişlik, kaldırım
ARABA=[('Sahil Caddesi',[(83,135),(136,60),(180,-7),(225,-75),(262,-133),(335,-245)],3.9,2.2),
 ('Ayvansaray Caddesi',[(-10,126),(60,50),(120,-28),(150,-56),(170,-71),(225,-112),(255,-131)],3.5,2.0),
 ('Kuzey Bağlantı',[(-10,126),(40,121),(90,125)],3.3,1.6),
 ('Vodina Caddesi',[(-22,113),(27,17),(100,-68),(122,-92)],3.2,1.8),
 ('Yıldırım Caddesi',[(-22,113),(20,52),(50,25),(118,-52),(160,-85),(205,-120),(240,-155)],3.2,1.7),
 ('Çarşı Geçidi',[(100,-68),(118,-52)],3.0,1.5),('Meydan Geçidi',[(160,-85),(170,-71)],3.0,1.5),
 ('Sancaktar Yokuşu',[(122,-92),(101,-115),(100,-160),(118,-178),(145,-190),(180,-197)],3.05,1.5),
 ('Camcı Çeşmesi',[(180,-197),(181,-178),(200,-125)],3.05,1.5),('Fener Bağlantısı',[(240,-155),(262,-133)],3.0,1.5)]
MERDIVEN=[('Merdivenli Mektep',None,1.75),('Meydan Merdiveni',[(60.4,-73.2),(59.4,-90),(61.2,-103),(61,-116.4)],2.1),('Okul Merdiveni',None,1.7)]
ad_say={}
class Yol: pass
def yollar(N,W):
    H=[(w,t) for w,t in W if 'highway' in t and t['highway'] not in('proposed','construction')]; kom={}
    for w,t in H:
        for a,b in zip(w,w[1:]):
            d=math.dist(N[a],N[b]); kom.setdefault(a,[]).append((b,d,t['highway'])); kom.setdefault(b,[]).append((a,d,t['highway']))
    dug=[a for a in kom]; DP=np.array([N[a] for a in dug])
    def yakin(p,yasak=()): 
        for i in np.argsort(np.hypot(*(DP-p).T)):
            if any(h not in('footway','steps','cycleway','path') for _,_,h in kom[dug[i]]): return dug[i]
    def git(a,b):
        q=[(0,a,None)]; g={}
        while q:
            d,x,o=heapq.heappop(q)
            if x in g: continue
            g[x]=o
            if x==b: break
            for y,e,h in kom[x]:
                if y not in g and h not in('footway','steps','cycleway','path'): heapq.heappush(q,(d+e,y,x))
        P=[b]
        while g[P[-1]] is not None: P.append(g[P[-1]])
        return P[::-1]
    Y=[]; kul=set()
    for ad,D,hw,sw in ARABA:
        I=[yakin(p) for p in L_(D)]; P=[I[0]]
        if ad=='Kuzey Bağlantı': y=Yol(); y.ad,y.hw,y.sw,y.tip,y.P=ad,hw,sw,'araba',[N[I[0]]]+L_([(22,121.5),(58,122)])+[N[I[-1]]]; Y.append(y); continue
        for a,b in zip(I,I[1:]): P+=git(a,b)[1:]
        i=0                                           # geri dönüş dikenlerini temizle
        while i+2<len(P):
            if P[i]==P[i+2]: del P[i+1:i+3]; i=max(0,i-1)
            else: i+=1
        y=Yol(); y.ad,y.hw,y.sw,y.tip,y.P=ad,hw,sw,'araba',[N[a] for a in P]; Y.append(y); kul|={frozenset(e) for e in zip(P,P[1:])}
    pb=box(-YAR-HALKA,-YAR-HALKA,YAR+HALKA,YAR+HALKA); taban=unary_union([LineString(y.P).buffer(y.hw+1.5) for y in Y])
    for w,t in H:
        h=t['highway']; par=[]; c=[w[0]]
        for a,b in zip(w,w[1:]):
            if frozenset((a,b)) in kul:
                if len(c)>1: par.append(c)
                c=[b]
            else: c.append(b)
        if len(c)>1: par.append(c)
        for c in par:
            P=[N[a] for a in c]; l=LineString(P)
            if not l.intersects(pb): continue
            tip={'steps':'merdiven','footway':'yaya','path':'yaya','cycleway':None}.get(h,'parke')
            if h in('primary','secondary','tertiary','trunk','primary_link','secondary_link','tertiary_link','service','unclassified'): tip=None      # çift şeridin öbür kolu, otopark yolları
            if h=='living_street': tip='parke'
            if tip is None or l.length<4: continue
            if tip!='merdiven' and l.intersection(taban).length>.8*l.length: continue
            y=Yol(); y.ad=t.get('name') or {'merdiven':'Merdiven','yaya':'Park Yolu'}.get(tip,'Sokak'); y.tip=tip; y.hw={'merdiven':1.75,'yaya':1.15,'parke':2.25}[tip]; y.sw=0; y.P=P; y.ek=h; Y.append(y)
    y=Yol(); y.ad,y.tip,y.hw,y.sw,y.P='Renkli Merdiven','merdiven',1.9,0,L_(MERDIVEN[1][1]); Y.append(y)
    # bölge dışını kırp, 2 m'de bir örnekle
    out=[]
    for y in Y:
        g=LineString(y.P).intersection(pb)
        for p in (g.geoms if hasattr(g,'geoms') else [g]):
            if p.is_empty or p.length<3: continue
            z=Yol(); z.__dict__.update(y.__dict__); q=p.simplify(.4); n=max(1,round(p.length/2.)); s=np.linspace(0,p.length,n+1)
            c=np.array([p.interpolate(v).coords[0] for v in s])
            if y.tip in('araba','parke') and len(c)>6:                 # köşeleri yumuşat, uçlar sabit
                for _ in range(6): c[1:-1]=.5*c[1:-1]+.25*(c[:-2]+c[2:])
            z.P=c; z.s=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]; z.L=z.s[-1]; z.cizgi=LineString(c); out.append(z)
    return out

# ------------------------------------------------ özel parseller
def V(s,d): return (27+.652*s-.759*d-C0[0],17-.759*s-.652*d-C0[1])
VT=(.652,-.759); VG=(-.759,-.652); VK=(.759,.652)
def _k(p,f): return (p[0]-C0[0],p[1]-C0[1]),f
OLCU=dict(hala_apartmani=(11,10),kahvehane=(9,10),doviz=(5,8),bakkal=(6,9),berber=(5,8),emlakci=(5,8),lokanta=(9,10),kuyumcu=(5,8),oto_yikama=(14,10),dugun_salonu=(20,16),insaat=(12,12),otel=(9,10),cami=(16,18),kirmizi_okul=(34,20),iskele=(14,8),taksi_duragi=(3,3),cay_bahcesi=(14,12))
eks=lambda f:(-f[0],-f[1])
PARSEL=dict(cami=(V(55.5,20.5),VT),kahvehane=(V(98.6,12),eks(VT)),otel=(V(98.6,24.2),eks(VT)),lokanta=(V(67,35.2),VK),bakkal=(V(75.6,35.2),VK),berber=(V(82.2,35.2),VK),
 taksi_duragi=(V(61.5,6.6),VK),doviz=(V(66,-5.15),VG),kuyumcu=(V(76.2,-5.15),VG),emlakci=(V(88,-5.15),VG),hala_apartmani=(V(127,7.6),VK),dugun_salonu=(V(17,8.5),VK),
 insaat=_k((94.6,-135),(1,0)),oto_yikama=_k((96.4,14.8),(-.8,-.6)),iskele=_k((233.5,-3.2),(.384,.923)),cay_bahcesi=_k((258.5,-14.8),(.384,.923)),kirmizi_okul=_k((64,-187),(.54,.842)))
def parsel(id,pay=0.):
    (x,z),f=PARSEL[id]; f=np.array(f)/math.hypot(*f); w,d=OLCU[id]; s=np.array([f[1],-f[0]]); p=np.array([x,z]); return Polygon([p+s*(a*(w/2+pay))-f*b for a,b in((-1,-pay),(1,-pay),(1,d+pay),(-1,d+pay))])
def ry_(f): return math.degrees(math.atan2(f[0],f[1]))%360
MEYDAN=Polygon([V(56,4.),V(98.6,4.),V(98.6,35.2),V(56,35.2)])
CEPLER=[('hala',V(127,4.4),VT,2.6,7.),('kahve',V(91,4.4),VT,2.6,3.4)]          # park cebi: ad, orta, yön, derinlik/2.. (dikdörtgen yarı boy)

def cepler(Y):
    """park cepleri: (ad, yol, konum, taraf, araç sayısı); yol kenarına paralel"""
    T=[('hala','Vodina Caddesi',V(126,5),2),('kahve','Vodina Caddesi',V(91.5,5),2),('oto','Ayvansaray Caddesi',(97-130,-3+50),0)]
    ek=[('p1','Ayvansaray Caddesi',(20,102),3),('p2','Ayvansaray Caddesi',(78,40),3),('p3','Sahil Caddesi',(156,40),3),('p4','Sahil Caddesi',(200,-22),3),('p5','Sahil Caddesi',(250,-100),3),('p6','Ayvansaray Caddesi',(142,-38),3)]
    out={}
    for ad,ya,p,n in T+[(a,y,(q[0]+50 and q[0]-C0[0],q[1]-C0[1]),n) for a,y,q,n in ek]:
        if n==0: continue
        y=[y for y in Y if y.ad==ya]; y=min(y,key=lambda y:y.cizgi.distance(Point(p))); s=y.cizgi.project(Point(p)); q=np.array(y.cizgi.interpolate(s).coords[0]); a=np.array(y.cizgi.interpolate(max(0,s-3)).coords[0]); b=np.array(y.cizgi.interpolate(min(y.L,s+3)).coords[0]); t=(b-a)/np.linalg.norm(b-a); d=np.array([t[1],-t[0]])
        yan=1 if (np.array(p)-q)@d>0 else -1; d=d*yan; m=q+d*(y.hw+1.05); boy=n*5.7+.8; pol=Polygon([m+t*sx*(boy/2+(.0 if sz>0 else 1.6))+d*sz*(1.1 if sz>0 else 1.35) for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1))])
        yon=t if yan>0 else -t                                             # sağ taraf: yol yönünde
        out[ad]=dict(m=m,t=yon,d=d,n=n,pol=pol,yer=[(m+yon*(i-(n-1)/2)*5.7,ry_(yon)) for i in range(n)],yol=y.ad,kal=affinity.scale(pol,1,1).buffer(1.7,join_style=2))
    return out

# ------------------------------------------------ yol kotları
def yol_kot(Y,D,sabit):
    """ağdaki bütün örnek noktaları için kot: DEM'e yakın, yumuşak, eğim sınırlı"""
    P=[];ix={};E=[];S=[]
    def dg(p):
        k=(round(p[0]*2),round(p[1]*2))
        for a in(-1,0,1):
            for b in(-1,0,1):
                if (k[0]+a,k[1]+b) in ix: return ix[(k[0]+a,k[1]+b)]
        ix[k]=len(P); P.append(p); return ix[k]
    for y in Y:
        y.ix=[dg(p) for p in y.P]; sn={'araba':.105,'parke':.20,'merdiven':.5,'yaya':.2}[y.tip]
        for a,b in zip(y.ix,y.ix[1:]):
            if a!=b: E.append((a,b)); S.append(sn*math.dist(P[a],P[b]))
    # başka yola değen uçlar (T kavşak) ortak kot alsın
    P=np.array(P); ek=[]
    for y in Y:
        for u in(0,-1):
            for z in Y:
                if z is not y and z.cizgi.distance(Point(y.P[u]))<1.6: j=int(np.argmin(np.hypot(*(z.P-y.P[u]).T))); ek.append((y.ix[u],z.ix[j]))
    E=np.array(E); S=np.array(S); h0=oku(D,P[:,0],P[:,1]).astype(float); h0=np.maximum(h0,1.75); W=np.full(len(P),.03)
    for pol,k,kotv in sabit:
        for i,p in enumerate(P):
            if pol.contains(Point(p)): h0[i]=kotv; W[i]=1.
    n=len(P); m=len(E); r=np.arange(m); B=sp.csr_matrix((np.r_[np.ones(m),-np.ones(m)],(np.r_[r,r],np.r_[E[:,0],E[:,1]])),(m,n)); Lp=B.T@B; ek=[e for e in ek if e[0]!=e[1]]
    A=sp.diags(W)+Lp*1.+ (Lp@Lp)*2.; 
    if ek: q=np.arange(len(ek)); e=np.array(ek); B2=sp.csr_matrix((np.r_[np.ones(len(ek)),-np.ones(len(ek))],(np.r_[q,q],np.r_[e[:,0],e[:,1]])),(len(ek),n)); A=A+B2.T@B2*50
    h=spsolve(A.tocsc(),W*h0)
    for it in range(6000):                                                    # eğim sınırı (iki uçtan eşit düzeltme)
        d=h[E[:,0]]-h[E[:,1]]; f=np.sign(d)*np.maximum(0,np.abs(d)-S*.97)
        if np.abs(f).max()<.002: break
        sayi=np.bincount(E.ravel(),minlength=n); du=np.bincount(E[:,0],-f*.5,n)+np.bincount(E[:,1],f*.5,n); h+=du/np.maximum(1,sayi*.5)
        for a,b in ek: o=(h[a]+h[b])/2; h[a]=h[b]=o
    for y in Y: y.h=h[np.array(y.ix)]
    eg={y.ad:round(float(np.abs(np.diff(y.h)/np.maximum(.5,np.diff(y.s))).max()),3) for y in Y if y.tip=='araba'}; print('taşıt yolu en büyük eğim:',eg)
def merdiven_profil(y):
    """basamak kümeleri: 0.17 rıht × 0.34 basamak, kalan boy sahanlık"""
    H=y.h[-1]-y.h[0]; yon=1 if H>0 else -1; n=max(1,round(abs(H)/.17)); r=abs(H)/n; kume=max(1,math.ceil(n/11)); sah=(y.L-n*.34)/(kume+1) if y.L>n*.34 else 0; bas=.34 if sah>0 else y.L/n; K=[(0.,y.h[0])]; s=0;h=float(y.h[0]); BAS=[]; k0=0
    for k in range(kume):
        s+=sah; m=n//kume+(1 if k<n%kume else 0)
        for i in range(m): BAS.append((s,h,h+yon*r)); h+=yon*r; s+=bas
    y.bas=BAS; y.basd=bas; y.rih=r*yon; prs=[0.]; prh=[y.h[0]]
    for i,(s,a,b) in enumerate(BAS): prs+=[s]; prh+=[(a+b)/2]
    prs+=[y.L]; prh+=[y.h[-1]]; y.ps=np.array(prs); y.ph=np.array(prh); y.h=np.interp(y.s,y.ps,y.ph)

# ------------------------------------------------ binalar
def temiz(p):
    if p.is_empty: return None
    p=p.buffer(-.9,join_style=2).buffer(.9,join_style=2,mitre_limit=2.5)
    if p.geom_type=='MultiPolygon': p=max(p.geoms,key=lambda q:q.area)
    if p.is_empty or p.geom_type!='Polygon': return None
    p=Polygon(p.exterior).simplify(.45); r=p.minimum_rotated_rectangle; a=min(math.dist(r.exterior.coords[0],r.exterior.coords[1]),math.dist(r.exterior.coords[1],r.exterior.coords[2]))
    if p.area<24 or a<3.6: return None
    if p.area/r.area>.93 and len(p.exterior.coords)>5: p=r
    return Polygon(p.exterior.coords) if p.exterior.is_ccw else Polygon(list(p.exterior.coords)[::-1])
def bol(p):
    """uzun yapıları bitişik nizam dilimlere böl"""
    r=list(p.minimum_rotated_rectangle.exterior.coords); a,b=math.dist(r[0],r[1]),math.dist(r[1],r[2]); o,u,v=(r[0],r[1],r[3]) if a>=b else (r[1],r[2],r[0]); a,b=max(a,b),min(a,b)
    if a<13.5: return [p]
    n=max(2,round(a/7.6)); k=2 if b>19 else 1; U=np.array(u)-o; W=np.array(v)-o; ks=[0]; [ks.append(ks[-1]+R.uniform(.8,1.25)) for _ in range(n)]; ks=np.array(ks)/ks[-1]; ks[0]-=.02; ks[-1]+=.02; out=[]
    for i in range(n):
        for j in range(k): q=p.intersection(Polygon([np.array(o)+U*ks[i+x]+W*((j+y)/k+(y*.02-(1-y)*.02)*(k==1)) for x,y in((0,0),(1,0),(1,1),(0,1))])); out+=list(q.geoms) if hasattr(q,'geoms') else [q]
    return [q for q in out if q.geom_type=='Polygon']
def planla():
    D=dem(); N,W=osm(); Y=yollar(N,W); kara=Polygon(KIYI+[(420,-420),(-420,-420),(-420,420),KIYI[0]]).buffer(0); bolge=box(-YAR,-YAR,YAR,YAR); genis=box(-YAR-HALKA,-YAR-HALKA,YAR+HALKA,YAR+HALKA)
    CEP=cepler(Y); ozel={i:parsel(i) for i in PARSEL}; ozU=unary_union([parsel(i,.02) for i in PARSEL])
    Y=[y for y in Y if y.tip in('araba','merdiven') or not(y.cizgi.intersection(ozU).length>1.2)]
    # kıyı ve park dışına taşan patikaları ayıkla
    Y=[y for y in Y if y.tip!='yaya' or y.cizgi.within(kara.buffer(-4))]
    kot0=lambda p:float(oku(D,*p))
    vk=[ (y,y.cizgi.project(Point(V(77,0)))) for y in Y if y.ad=='Vodina Caddesi'][0]; meyk=kot0(V(77,2))
    yol_kot(Y,D,[(MEYDAN.buffer(1),1,meyk),(LineString([V(50,0),V(112,0)]).buffer(2),1,meyk)])
    for y in Y:
        if y.tip=='merdiven': merdiven_profil(y); print('merdiven',y.ad,'boy %.0f m, kot %.1f→%.1f, %d basamak'%(y.L,y.h[0],y.h[-1],len(y.bas)))
    A=[y for y in Y if y.tip=='araba']; bu=lambda y,r:y.cizgi.buffer(r,cap_style=2 if y.tip!='araba' else 1,join_style=1)
    asf=unary_union([bu(y,y.hw) for y in A]+[c['pol'] for c in CEP.values()]).buffer(1.2).buffer(-1.2)          # kavşak pahları
    kal=unary_union([bu(y,y.hw+y.sw) for y in A]+[c['kal'] for c in CEP.values()]).buffer(1.).buffer(-1.)
    par=unary_union([y.cizgi.buffer(y.hw) for y in Y if y.tip=='parke']); mer=unary_union([y.cizgi.buffer(y.hw+.25,cap_style=2) for y in Y if y.tip=='merdiven']); yay=unary_union([y.cizgi.buffer(y.hw) for y in Y if y.tip=='yaya'])
    kor=unary_union([kal,par,mer]);
    av=[y for y in A if y.ad=='Ayvansaray Caddesi'][0].P; sc=[y for y in A if y.ad=='Sahil Caddesi'][0].P; uc=sc[int(np.argmin(np.hypot(*(sc-av[-1]).T))):]
    if np.hypot(*(uc[-1]-av[-1]))<5: uc=uc[::-1]
    park=Polygon([tuple(p) for p in av]+[tuple(p) for p in uc]+[(400,-300),(400,400),(-60,400)]).buffer(0).intersection(kara)
    # bina taban izleri
    ham=[]
    for w,t in W:
        if 'building' not in t or len(w)<4: continue
        p=Polygon([N[a] for a in w]).buffer(0)
        if not p.centroid.within(genis): continue
        ham.append((p,t))
    bos=unary_union([kor.buffer(.05),ozU.buffer(.02),MEYDAN,yay.buffer(.3)]); B=[]; pb=prep(bolge)
    okul=parsel('kirmizi_okul',9)
    for p,t in ham:
        if not p.within(kara.buffer(-6)): continue
        if p.centroid.within(park) and p.area>60 and R.random()<.75: continue
        if p.intersection(okul).area>.2*p.area: continue
        if p.intersection(ozU).area>.45*p.area: continue
        for q in bol(p):
            q=q.difference(bos); q=max(q.geoms,key=lambda g:g.area) if hasattr(q,'geoms') and len(q.geoms) else q
            q=temiz(q) if q.geom_type=='Polygon' else None
            if q is not None: B.append(dict(p=q,kat=t.get('building:levels')))
    # çakışanları kırp
    tut=[]
    for b in sorted(B,key=lambda b:-b['p'].area):
        q=b['p']
        for c in tut:
            if q.intersects(c['p']) and q.intersection(c['p']).area>.05: q=q.difference(c['p'].buffer(.01))
        q=temiz(q) if not q.is_empty and q.geom_type=='Polygon' else (temiz(max(q.geoms,key=lambda g:g.area)) if hasattr(q,'geoms') and len(q.geoms) else None)
        if q is not None and all(q.intersection(c['p']).area<.6 for c in tut if q.intersects(c['p'])): b['p']=q; tut.append(b)
    B=tut; n0=len(B)
    # boş cepheleri dolgu evlerle kapat
    U=unary_union([b['p'] for b in B]+[bos]); yes=unary_union([park,parsel('kirmizi_okul',14),parsel('cami',4),parsel('dugun_salonu',3)]); 
    for y in Y:
        if y.tip not in('araba','parke','merdiven') or y.ad in('Kuzey Bağlantı','Meydan Geçidi','Sahil Caddesi'): continue
        for yan in(-1,1):
            s=3.
            while s<y.L-3:
                w=R.uniform(5.2,8.6); d=R.uniform(7.5,10.5); q=np.array(y.cizgi.interpolate(s+w/2).coords[0]); a=np.array(y.cizgi.interpolate(max(0,s)).coords[0]); c=np.array(y.cizgi.interpolate(min(y.L,s+w)).coords[0]); t=(c-a)/max(.1,np.linalg.norm(c-a)); f=np.array([t[1],-t[0]])*yan; r0=y.hw+y.sw+(.3 if y.tip=='merdiven' else .08); o=q+f*r0
                p=Polygon([o-t*w/2,o+t*w/2,o+t*w/2+f*d,o-t*w/2+f*d]); r=p.difference(U); r=max(r.geoms,key=lambda g:g.area) if hasattr(r,'geoms') and len(r.geoms) else r
                if p.within(genis) and r.geom_type=='Polygon' and r.area>.86*p.area and p.intersection(yes).area<1 and p.within(kara.buffer(-8)) and R.random()<.9:
                    r=temiz(r)
                    if r is not None: B.append(dict(p=r,kat=None,ek=1)); U=U.union(r); s+=w+(0 if R.random()<.8 else R.uniform(1,4)); continue
                s+=1.2
    print('bina: OSM',n0,'dolgu',len(B)-n0)
    sokak=unary_union([kor,MEYDAN]+[parsel(i,3) for i in('kirmizi_okul',)]); T=STRtree([b['p'] for b in B]+list(ozel.values())); G=T.geometries
    for i,b in enumerate(B):
        p=b['p']; C=list(p.exterior.coords)[:-1]; b['C']=np.array(C); b['no']=i; b['ic']=pb.contains(p.centroid); K_=[]
        for a,c in zip(C,C[1:]+C[:1]):
            a=np.array(a); c=np.array(c); L=np.linalg.norm(c-a); t=(c-a)/max(L,1e-6); nn=np.array([t[1],-t[0]]); kn=[]        # CCW: dışa normal
            for u in np.linspace(.12,.88,5): pt=Point(a+t*L*u+nn*.35); kn.append(next((int(j) for j in T.query(pt) if j!=i and G[j].contains(pt)),-1))
            bit=sum(k>=0 for k in kn)/5; m=a+t*L/2; l=LineString([m+nn*.1,m+nn*4.5]); s=l.intersection(sokak); on=0
            if bit<.5 and not s.is_empty:
                uz=s.distance(Point(m)); l2=LineString([m+nn*.1,m+nn*max(.2,uz)]); on=0 if any(j!=i and G[j].intersects(l2) for j in T.query(l2)) else 1
            K_.append(dict(L=L,on=on,bit=bit,kom=max(set(kn),key=kn.count)))
        b['K']=K_
    # ------------ kot ızgarası
    gx,gz=np.meshgrid(np.arange(GN)+G0,np.arange(GN)+G0); Q=np.stack([gx.ravel(),gz.ravel()],1); hed=np.maximum(D.ravel().astype(float),1.6); w=np.full(len(Q),.006); tw=np.zeros(len(Q)); th=np.zeros(len(Q)); ic=np.zeros(len(Q),bool)
    from scipy.spatial import cKDTree
    for y in Y:
        s=np.linspace(0,y.L,int(y.L/.5)+2); P=np.stack([np.interp(s,y.s,y.P[:,0]),np.interp(s,y.s,y.P[:,1])],1); h=np.interp(s,y.s,y.h) if y.tip!='merdiven' else np.interp(s,y.ps,y.ph); d,i=cKDTree(P).query(Q,distance_upper_bound=y.hw+y.sw+3.2); m=d<y.hw+y.sw+1.1+(.6 if y.tip=='merdiven' else 0); k=1/(np.maximum(0,d[m]-y.hw)**2*2+.05+(d[m]/8)**2)**1.5*(1. if y.tip!='yaya' else .02); tw[m]+=k; th[m]+=k*h[i[m]]; ic|=m
    m=tw>0; hed[m]=th[m]/tw[m]; w[m]=2.; kk,_=cKDTree(np.array(LineString(KIYI).segmentize(1.).coords)).query(Q); m2_=(kk<5)&~m; hed[m2_]=1.55; w[m2_]=1.
    from shapely import contains_xy
    y=[y for y in Y if y.ad=='Vodina Caddesi'][0]
    pad={}
    def dolu(pol,h,g=3.): m=contains_xy(pol,Q[:,0],Q[:,1])&~contains_xy(asf,Q[:,0],Q[:,1]); hed[m]=h; w[m]=g
    dolu(MEYDAN.buffer(.5),meyk)
    for i in PARSEL:
        (x,z),f=PARSEL[i]; f=np.array(f)/math.hypot(*f); on=np.array([x,z])+f*1.6; g=cKDTree(Q).query(on)[1]
        h={'iskele':1.55,'cay_bahcesi':1.6,'kirmizi_okul':None}.get(i,0)
        if h==0: h=hed[g] if ic[g] or i in('kahvehane','otel','lokanta','bakkal','berber','cami') else kot0(on); 
        if h is None: h=kot0((x,z))-.6
        pad[i]=float(h); dolu(parsel(i,1.2 if i not in('kirmizi_okul',) else 5.5),h)
    dolu(MEYDAN.buffer(.5),meyk)
    n=GN; I=np.arange(n*n).reshape(n,n); e=np.concatenate([np.stack([I[:,:-1].ravel(),I[:,1:].ravel()],1),np.stack([I[:-1].ravel(),I[1:].ravel()],1)]); r=np.arange(len(e)); Bm=sp.csr_matrix((np.r_[np.ones(len(e)),-np.ones(len(e))],(np.r_[r,r],np.r_[e[:,0],e[:,1]])),(len(e),n*n)); 
    from scipy.sparse.linalg import cg
    M=(sp.diags(w)+.12*(Bm.T@Bm)).tocsr(); H,_=cg(M,w*hed,x0=hed,rtol=1e-7,maxiter=3000,M=sp.diags(1/M.diagonal())); H=H.reshape(n,n)
    # yerinden oynayan sabitlemeleri raporla
    for i in pad: q=parsel(i).centroid; pad[i]=float(oku(H,PARSEL[i][0][0]+PARSEL[i][1][0]*.8,PARSEL[i][0][1]+PARSEL[i][1][1]*.8))
    # ------------ zemin sınıfları (öncelik sırası)
    binaU=unary_union([b['p'] for b in B]+list(ozel.values())); dar=kor.union(MEYDAN).buffer(2.6,join_style=2).buffer(-.0)
    kara2=kara.intersection(genis); Z={}; kalan=kara2
    def al(ad,g): 
        nonlocal kalan
        g=g.intersection(kalan).buffer(0); Z[ad]=g; kalan=kalan.difference(g).buffer(0)
    al('merdiven',mer.difference(asf).difference(kal)); al('asfalt',asf); al('parke',par.difference(kal).union(MEYDAN.difference(kal).difference(Point(0,0).buffer(0))))
    riht=LineString(KIYI).buffer(5.2).intersection(kara); al('kaldirim',unary_union([kal,riht,yay.intersection(kara),parsel('cay_bahcesi',1.5),parsel('iskele',3),parsel('kirmizi_okul',5),parsel('oto_yikama',2.5),parsel('dugun_salonu',2),dar.difference(park).difference(binaU.buffer(-.3))])); al('cim',park); al('avlu',kalan)
    sinir=kara.buffer(-1.0).intersection(box(-YAR+2,-YAR+2,YAR-2,YAR-2)).simplify(.8)
    if sinir.geom_type!='Polygon': sinir=max(sinir.geoms,key=lambda g:g.area)
    PL=dict(Y=[dict(ad=y.ad,tip=y.tip,hw=y.hw,sw=y.sw,P=y.P,s=y.s,h=y.h,L=y.L,**({'bas':y.bas,'basd':y.basd,'rih':y.rih} if y.tip=='merdiven' else {})) for y in Y],B=B,H=H.astype(np.float32),Z=Z,CEP=CEP,ozel={i:dict(x=PARSEL[i][0][0],z=PARSEL[i][0][1],ry=ry_(PARSEL[i][1]),kot=pad[i],pol=ozel[i],w=OLCU[i][0],d=OLCU[i][1]) for i in PARSEL},meydan=MEYDAN,meyk=meyk,park=park,kara=kara,kiyi=KIYI,sinir=[tuple(p) for p in sinir.exterior.coords][:-1],asf=asf,kal=kal,kor=kor,mer=mer,yay=yay,V={'t':VT})
    pickle.dump(PL,open(CIKTI,'wb')); print('plan yazıldı',{k:round(v.area) for k,v in Z.items()}); return PL
def yukle(): return pickle.load(open(CIKTI,'rb'))
def ciz(f):
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as p
    P=yukle(); F,a=p.subplots(figsize=(15,15)); R_=dict(merdiven='#d55',asfalt='#777',parke='#a98',kaldirim='#ccc',cim='#8b6',avlu='#dca')
    def dol(g,c,**k):
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type=='Polygon': a.fill(*q.exterior.xy,color=c,**k); [a.fill(*i.xy,color='w') for i in ()]
    from matplotlib.path import Path; from matplotlib.patches import PathPatch
    for ad,g in P['Z'].items():
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type!='Polygon': continue
            v=[];c=[]
            for r in [q.exterior]+list(q.interiors): k=list(r.coords); v+=k; c+=[1]+[2]*(len(k)-2)+[79]
            a.add_patch(PathPatch(Path(v,c),fc=R_[ad],ec='none'))
    for b in P['B']:
        dol(b['p'],'#b63' if not b.get('ek') else '#d96',lw=.4,ec='k'); C=b['C']
        for i,k in enumerate(b['K']):
            if k['on']: q=C[[i,(i+1)%len(C)]]; a.plot(q[:,0],q[:,1],'b',lw=2)
    for i,o in P['ozel'].items(): dol(o['pol'],'#4ad',ec='k'); c=o['pol'].centroid; a.text(c.x,c.y,i+'\n%.1f'%o['kot'],fontsize=7,ha='center')
    for y in P['Y']: 
        for j in range(0,len(y['P']),12): a.text(*y['P'][j],'%.1f'%y['h'][j],fontsize=5,color='k')
    H=P['H']; g=np.arange(GN)+G0; a.contour(g,g,H,levels=range(0,60,2),colors='g',linewidths=.4); s=np.array(P['sinir']+P['sinir'][:1]); a.plot(s[:,0],s[:,1],'m--'); a.set_aspect('equal'); a.set_xlim(-240,240); a.set_ylim(-240,240); F.savefig(f,dpi=75,bbox_inches='tight')
if __name__=='__main__': planla(); [ciz(a) for a in sys.argv[1:]]
