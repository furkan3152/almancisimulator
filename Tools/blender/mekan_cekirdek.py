"""Dokulu iç mekân çekirdeği: örgü kurucu, atlas UV'leri, ışık/AO pişirme (ışın atma), FBX ve önizleme. mekanlar.py kullanır."""
import bpy, os, sys, json, math, random
import numpy as np
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
from contextlib import contextmanager
KOK=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..')); IS='/root/almanci_kaynak/ic'; DOKU=os.path.join(KOK,'Assets/Textures/ic'); ONIZ='/root/almanci_kaynak/oniz'
pi=math.pi; sin,cos=math.sin,math.cos; R=math.radians
UVJ=json.load(open(f'{IS}/uv.json')); NOKTA={m['ad']:{n['ad']:n for n in m['noktalar']} for m in json.load(open(os.path.join(KOK,'Assets/Resources/Data/ic_noktalar.json')))['mekanlar']}
class Orgu:
    def __init__(s,ad,pivot): s.ad=ad; s.p=V(pivot); s.v=[]; s.f=[]; s.uv=[]; s.m=[]; s.pis=[]
NES={}; AK=[None]; T=[M.Identity(4)]; W=[{}]; ODA=['']; G=random.Random(1)
def nes(ad,pivot=(0,0,0)):
    if ad not in NES: NES[ad]=Orgu(ad,pivot)
    AK[0]=NES[ad]
@contextmanager
def yer(x=0,y=0,z=0,rz=0,s=1,rx=0,ry=0):
    T.append(T[-1]@M.Translation((x,y,z))@M.Rotation(R(rz),4,'Z')@M.Rotation(R(ry),4,'Y')@M.Rotation(R(rx),4,'X')@M.Scale(s,4))
    try: yield
    finally: T.pop()
@contextmanager
def nesne(ad,pivot=(0,0,0)):
    e=AK[0]; nes(ad,pivot)
    try: yield
    finally: AK[0]=e
def N(ad): n=NOKTA[ODA[0]][ad]; return -n['x'],-n['z'],n['y'],-n['ry']
# ------------------------------------------------ hücre
def hucre(ad):
    """'koyu' -> ic_esya; 'kes:..', 'isik:..', 'oda:..' -> ilgili atlas. (malzeme, hücre, atlas boyu)"""
    g,_,k=ad.rpartition(':'); m={'':'ic_esya','kes':'ic_kes','isik':'ic_isik','oda':ODA[0] if ODA[0]!='sahne_sinir' else 'ic_sinir'}[g]; return m,UVJ[m][k],UVJ[m]['_boy']
def huv(h,b,s,t):
    if h['r']: x=h['x']+(1-t)*h['w']; y=h['y']+(1-s)*h['h']
    else: x=h['x']+s*h['w']; y=h['y']+(1-t)*h['h']
    return (x/b,1-y/b)
def yeni(): W[0]={}
def yuz(pts,mat,st,pis=True):
    """st: hücre içi (0..1) köşe adresleri."""
    o=AK[0]; m,h,b=hucre(mat); idx=[]; uv=[]
    for p,q in zip(pts,st):
        w=T[-1]@V(p)-o.p; k=(round(w.x,5),round(w.y,5),round(w.z,5))
        if k not in W[0]: W[0][k]=len(o.v); o.v.append(w)
        if W[0][k] not in idx: idx.append(W[0][k]); uv.append(huv(h,b,*q))
    if len(idx)>2: o.f.append(idx); o.uv.append(uv); o.m.append(m); o.pis.append(pis)
def fiz(pts,mat,kay=None,tane=None):
    """Kutu izdüşümü: metreyi hücreye oturtur; uzun kenar (ya da tane ekseni) damar yönü."""
    P=[V(p) for p in pts]; n=(P[1]-P[0]).cross(P[2]-P[0]) if len(P)==3 else (P[2]-P[0]).cross(P[3]-P[1]); a=max(range(3),key=lambda i:abs(n[i])); e=[i for i in range(3) if i!=a]; L=[max(p[i] for p in P)-min(p[i] for p in P) for i in range(3)]
    if tane in e: u=tane; v=[i for i in e if i!=tane][0]
    elif tane is not None and tane!=a: u,v=e
    else: u,v=(e if L[e[0]]>=L[e[1]]*.98 else e[::-1])
    S=hucre(mat)[1]['fiz'][0]; r=kay or (G.random(),G.random()); o=[]
    f=lambda x,i,k:(x-min(p[i] for p in P))/L[i] if L[i]>S else ((x-min(p[i] for p in P))+k*(S-L[i]))/S
    for p in P: o.append((f(p[u],u,r[0]),f(p[v],v,r[1])))
    return o
def yf(pts,mat,kay=None,tane=None): yuz(pts,mat,fiz(pts,mat,kay,tane))
def kutu(x,y,z,sx,sy,sz,mat,r=0,rz=0,alt=False,ust=None,tane=None,on=None,arka=True):
    """Taban ortası x,y,z. r: pah. ust/on: farklı malzeme. on='oda:..' ön yüze tam baskı."""
    yeni(); ust=ust or mat; d=(sx,sy,sz); tane=max(range(3),key=lambda i:d[i]) if tane is None else tane; k=(G.random(),G.random())
    with yer(x,y,z,rz):
        a,b=sx/2,sy/2; r=min(r,a*.9,b*.9,sz*.45)
        if r<=0: h=[[(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0)],[(-a,-b,sz),(a,-b,sz),(a,b,sz),(-a,b,sz)]]
        else:
            c=lambda q,e,z:[(-a+e,-b+q,z),(-a+q,-b+e,z),(a-q,-b+e,z),(a-e,-b+q,z),(a-e,b-q,z),(a-q,b-e,z),(-a+q,b-e,z),(-a+e,b-q,z)]; h=[c(r,0,0),c(r,0,sz-r),c(r*1.6,r,sz)]
        n=len(h[0])
        for i in range(len(h)-1):
            for j in range(n):
                q=[h[i][j],h[i][(j+1)%n],h[i+1][(j+1)%n],h[i+1][j]]; onyuz=(j==0 if n==4 else j==1)
                if not arka and (j==2 if n==4 else j==5): continue
                if on and onyuz and i==0: yuz(q,on,[(0,0),(1,0),(1,1),(0,1)])
                else: yf(q,mat,k,tane)
        yf(h[-1],ust,k,tane if tane<2 else None)
        if alt: yf(h[0][::-1],mat,k,tane if tane<2 else None)
def torna(x,y,z,prof,mat,n=10,kapak=None,ger=False,a0=0,sx=1,sy=1,tek=1):
    """prof: (yarıçap,yükseklik) alttan üste. ger: dokuyu yükseklik boyunca tam ger. kapak: son halka ortası için disk baskı."""
    yeni(); L=[0]
    for a,b in zip(prof,prof[1:]): L.append(L[-1]+math.dist(a,b))
    rm=max(p[0] for p in prof); k=(G.random(),G.random())
    with yer(x,y,z,a0):
        h=[[(r*cos(2*pi*j/n)*sx,r*sin(2*pi*j/n)*sy,q) for j in range(n)] for r,q in prof]
        for i in range(len(h)-1):
            m=mat[i] if isinstance(mat,(list,tuple)) else mat; r0,r1=prof[i][0],prof[i+1][0]; S=hucre(m)[1]['fiz'][0]; cu=min(1,2*pi*rm/S) if not ger else tek; kv=min(1,L[-1]/S)
            sv=(lambda t:t/L[-1]) if ger else (lambda t:(t/L[-1]*kv+k[1]*(1-kv)))
            if (r1<1e-5 or r0<1e-5) and kapak and i==len(h)-2:
                for j in range(n): a,b=2*pi*j/n,2*pi*(j+1)/n; yuz([h[i][j],h[i][(j+1)%n],h[i+1][0]],kapak,[(.5+.48*cos(a),.5+.48*sin(a)),(.5+.48*cos(b),.5+.48*sin(b)),(.5,.5)])
                continue
            if r1<1e-5 and abs(prof[i][1]-prof[i+1][1])<1e-4: yf(h[i],m,k); continue
            if r0<1e-5 and abs(prof[i][1]-prof[i+1][1])<1e-4: yf(h[i+1][::-1],m,k); continue
            for j in range(n):
                u0,u1=j/n*cu+k[0]*(1-cu)*(not ger),(j+1)/n*cu+k[0]*(1-cu)*(not ger); a,b=sv(L[i]),sv(L[i+1])
                if tek>1 and ger: u0,u1=(j*tek/n)%1,((j+1)*tek/n-1e-6)%1
                yuz([h[i][j],h[i][(j+1)%n],h[i+1][(j+1)%n],h[i+1][j]],m,[(u0,a),(u1,a),(u1,b),(u0,b)])
def kure(x,y,z,r,mat,n=8,m=5,sz=1,**k): torna(x,y,z,[(r*sin(pi*i/m) if 0<i<m else 0,-r*sz*cos(pi*i/m)) for i in range(m+1)],mat,n,**k)
def boru(pts,r,mat,n=6,uc=False):
    yeni(); P=[V(p) for p in pts]; h=[]; ref=None; L=0; k=(G.random(),G.random()); S=hucre(mat)[1]['fiz'][0]; U=[0]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized()
        if ref is None: ref=V((1,0,0)) if abs(d.x)<.8 else V((0,1,0))
        u=(ref-d*ref.dot(d)).normalized(); w=d.cross(u); ref=u; q=r[i] if isinstance(r,(list,tuple)) else r; h.append([p+(u*cos(2*pi*j/n+pi/n)+w*sin(2*pi*j/n+pi/n))*q for j in range(n)]); i and U.append(U[-1]+(p-P[i-1]).length)
    ku=min(1,U[-1]/S); f=lambda t:t/U[-1]*ku+k[0]*(1-ku); rr=max(r) if isinstance(r,(list,tuple)) else r; kv=min(.9,2*pi*rr/S)
    for i in range(len(h)-1):
        for j in range(n): a,b=k[1]*(1-kv)+j/n*kv,k[1]*(1-kv)+(j+1)/n*kv; yuz([h[i][j],h[i][(j+1)%n],h[i+1][(j+1)%n],h[i+1][j]],mat,[(f(U[i]),a),(f(U[i]),b),(f(U[i+1]),b),(f(U[i+1]),a)])
    if uc: yf(h[-1],mat); yf(h[0][::-1],mat)
def yastik(x,y,z,sx,sy,sz,mat,rz=0,rx=0,k=3,us=.42,sis=0,kes=()):
    """Yumuşak kutu (minder, puf). Merkez x,y,z."""
    yeni(); r0=(G.random(),G.random())
    with yer(x,y,z,rz,rx=rx):
        def n(p):
            u=[max(-1,min(1,c)) for c in p]; q=V(u); b=q/q.length; y=q*(1-us)+b*us*1.15
            for i in range(3): y[i]*=1+sis*(1-min(1,abs(u[(i+1)%3])))*(1-min(1,abs(u[(i+2)%3])))
            return (y.x*sx/2,y.y*sy/2,y.z*sz/2)
        S=hucre(mat)[1]['fiz'][0]
        for ad,e,a,b,la,lb in (('ust',(0,0,1),(1,0,0),(0,1,0),sx,sy),('alt',(0,0,-1),(0,1,0),(1,0,0),sy,sx),('on',(0,-1,0),(1,0,0),(0,0,1),sx,sz),('arka',(0,1,0),(0,0,1),(1,0,0),sz,sx),('sag',(1,0,0),(0,1,0),(0,0,1),sy,sz),('sol',(-1,0,0),(0,0,1),(0,1,0),sz,sy)):
            if ad in kes: continue
            e,a,b=V(e),V(a),V(b); g=[[n(e+a*(2*i/k-1)+b*(2*j/k-1)) for i in range(k+1)] for j in range(k+1)]; ka,kb=min(1,la/S),min(1,lb/S); st=lambda i,j:(i/k*ka+r0[0]*(1-ka),j/k*kb+r0[1]*(1-kb))
            for j in range(k):
                for i in range(k): yuz([g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]],mat,[st(i,j),st(i+1,j),st(i+1,j+1),st(i,j+1)])
def yuzey(f,nu,nv,mat,cift=False,uv=None,tu=1,tv=1):
    """f(u,v)->nokta, u,v 0..1. tu,tv: hücre tekrar sayısı (nu,nv buna bölünür)."""
    assert nu%tu==0 and nv%tv==0,('doku tekrarı bölünmüyor',nu,tu,nv,tv,mat)
    P=[[f(i/nu,j/nv) for i in range(nu+1)] for j in range(nv+1)]; uv=uv or (lambda u,v:(u,v)); da,db=tu/nu,tv/nv
    for ters in ((0,1) if cift else (0,)):
        yeni()
        if ters:                                                       # arka yüz 4 mm geride: çakışan yüz kararması olmasın
            K=lambda j,i:V(P[min(nv,max(0,j))][min(nu,max(0,i))]); P=[[tuple(K(j,i)-((K(j,i+1)-K(j,i-1)).cross(K(j+1,i)-K(j-1,i))).normalized()*.004) for i in range(nu+1)] for j in range(nv+1)]
        for j in range(nv):
            for i in range(nu):
                a,b=(i/nu*tu+1e-9)%1,(j/nv*tv+1e-9)%1; q=[P[j][i],P[j][i+1],P[j+1][i+1],P[j+1][i]]; s=[uv(a,b),uv(a+da,b),uv(a+da,b+db),uv(a,b+db)]; yuz(q[::-1] if ters else q,mat,s[::-1] if ters else s)
def duz(x,y,z,w,d,mat,rz=0,nu=1,nv=1,**k):
    with yer(x,y,z,rz): yuzey(lambda u,v:((u-.5)*w,(v-.5)*d,0),nu,nv,mat,**k)
def dik(x,y,z,w,h,mat,rz=0,rx=0,nu=1,nv=1,**k):
    """-Y'ye bakan düşey yüz, merkezde."""
    with yer(x,y,z,rz,rx=rx): yuzey(lambda u,v:((u-.5)*w,0,(v-.5)*h),nu,nv,mat,**k)
def levha(mat,x,y,z,w=None,rz=0,rx=0,kal=.03,yan='koyu'):
    """Duvara asılı baskı: ön yüz tam hücre, yanlar ince kasa."""
    h=hucre(mat)[1]['fiz']; w=w or h[0]; q=w*h[1]/h[0]; a,b=w/2,q/2
    with yer(x,y,z,rz,rx=rx):
        yeni(); yuz([(-a,-kal,-b),(a,-kal,-b),(a,-kal,b),(-a,-kal,b)],mat,[(0,0),(1,0),(1,1),(0,1)])
        for p in ([(-a,0,b),(-a,-kal,b),(a,-kal,b),(a,0,b)],[(-a,-kal,-b),(-a,0,-b),(a,0,-b),(a,-kal,-b)],[(-a,0,-b),(-a,-kal,-b),(-a,-kal,b),(-a,0,b)],[(a,-kal,-b),(a,0,-b),(a,0,b),(a,-kal,b)]): yf(p,yan)
def yuvarlak(mat,x,y,z,r,rz=0,rx=0,n=16,kal=.03,yan='koyu'):
    """-Y'ye bakan disk (saat, nazarlık)."""
    with yer(x,y,z,rz,rx=rx+90): torna(0,0,0,[(r,0),(r,kal),(0,kal)],[yan,yan],n,kapak=mat)
def dantel(x,y,z,w,d=None,sark=None,rz=0,mat='kes:dantel',n=6):
    """Örtü; sark=(yarı en, yarı derinlik) dışına taşan kısım sarkar."""
    d=d or w
    def f(u,v):
        p=[(u-.5)*w,(v-.5)*d]; Z=0
        if sark:
            for i in (0,1):
                if abs(p[i])>sark[i]: Z-=abs(p[i])-sark[i]; p[i]=math.copysign(sark[i]+.008,p[i])
        return (p[0],p[1],Z+.006)
    with yer(x,y,z,rz): yuzey(f,n if sark else 2,n if sark else 2,mat)
def yaprak(mat,x,y,z,w,h,rz=0,egim=0,cift=True):
    """Dipten yukarı alfa kart."""
    with yer(x,y,z,rz,rx=egim): yuzey(lambda u,v:((u-.5)*w,.12*h*v*v,v*h),1,2,mat,cift)
@contextmanager
def duvarda(yon,X,Y):
    """Yerel: x duvar boyunca, -Y oda içi, y=0 duvar yüzü."""
    with yer(*dict(arka=(0,Y,0,0),sag=(X,0,0,-90),sol=(-X,0,0,90),on=(0,-Y,0,180))[yon]): yield (X if yon in('arka','on') else Y)
def oda(X,Y,H,tepe='krem_boya'):
    """Pişirilecek kabuk: zemin + duvarlar tek yüz; köşe rengi beyaz, ışık dokuda."""
    nes('Govde'); yeni(); q=[(0,0),(1,0),(1,1),(0,1)]; yuz([(-X,-Y,0),(X,-Y,0),(X,Y,0),(-X,Y,0)],'oda:zemin',q,False)
    for y in ('arka','sag','sol','on'):
        nes('DuvarOn' if y=='on' else 'Govde')
        with duvarda(y,X,Y) as L: yeni(); yuz([(-L,0,0),(L,0,0),(L,0,H),(-L,0,H)],'oda:'+y,q,False); yeni(); yf([(-L-.14,0,H),(L+.14,0,H),(L+.14,.14,H),(-L-.14,.14,H)],tepe)
    nes('Tavan'); yeni(); yf([(-X,-Y,H),(-X,Y,H),(X,Y,H),(X,-Y,H)],'beyaz_boya'); nes('Esya')
# ------------------------------------------------ ışık pişirme
def yonler(n):
    o=[]
    for i in range(n): r=math.sqrt((i+.5)/n); a=i*2.39996; o.append((r*cos(a),r*sin(a),math.sqrt(1-r*r)))
    return o
class Isik:
    """lamba: (konum, (r,g,b) güç, yarıçap). Işın atarak AO + yumuşak lamba ışığı."""
    def __init__(s,lamba,ort=(.50,.49,.50),mes=1.5,isin=36,taban=.30):
        v,f=[],[]
        for o in NES.values():
            b=len(v); v+=[tuple(p+o.p) for p in o.v]; f+=[[b+i for i in q] for q,m in zip(o.f,o.m) if m not in('ic_kes','ic_isik')]
        s.b=BVHTree.FromPolygons(v,f); s.L=lamba; s.o=ort; s.d=mes; s.y=yonler(isin); s.t=taban; s.on={}
    def __call__(s,p,n):
        k=(round(p.x,2),round(p.y,2),round(p.z,2),round(n.x,1),round(n.y,1),round(n.z,1))
        if k in s.on: return s.on[k]
        p=p+n*.012; t=n.orthogonal().normalized(); b=n.cross(t); A=0; rc=s.b.ray_cast
        for a,c,e in s.y:
            h=rc(p,t*a+b*c+n*e,s.d); A+=1 if h[0] is None else min(1,h[3]/s.d)**.7
        A=(A/len(s.y))**1.25; q=[s.o[i]*A for i in range(3)]
        for P,g,r in s.L:
            for j in range(3):
                d=V((P[0]+r*cos(2.1*j),P[1]+r*sin(2.1*j),P[2]))-p; u=d.length; d/=u; c=max(0,n.dot(d)*.75+.25)
                if c>0 and rc(p,d,u-.03)[0] is None:
                    for i in range(3): q[i]+=g[i]*c/(1+(u/2.2)**2)/3
        q=[min(1,s.t+(1-s.t)*v) for v in q]; s.on[k]=q; return q
def kabuk_pisir(ad,X,Y,H,I,ad2=None):
    """Kabuk + baskı atlası: ham dokunun zemin/duvar bölgelerini ışıkla çarpar, Assets'e yazar."""
    im=bpy.data.images.load(f'{IS}/ham_{ad}.png'); B=im.size[0]; a=np.empty(B*B*4,'f4'); im.pixels.foreach_get(a); a=a.reshape(B,B,4)[::-1].copy(); U=UVJ[ad]
    lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srg=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,None)**(1/2.4)-.055)
    def bol(k,L,D,f):
        g=.07; nu,nv=int(L/g)+1,int(D/g)+1; m=np.zeros((nv,nu,3),'f4')
        for j in range(nv):
            for i in range(nu): m[j,i]=I(*f((i+.5)/nu,(j+.5)/nv))
        for _ in range(2): m=(m+np.pad(m,((1,1),(1,1),(0,0)),'edge')[2:,1:-1]+np.pad(m,((1,1),(1,1),(0,0)),'edge')[:-2,1:-1]+np.pad(m,((1,1),(1,1),(0,0)),'edge')[1:-1,2:]+np.pad(m,((1,1),(1,1),(0,0)),'edge')[1:-1,:-2])/5
        h=U[k]; w_,h_=(h['h'],h['w']) if h['r'] else (h['w'],h['h']); x=np.clip((np.arange(w_)+.5)/w_*nu-.5,0,nu-1.001); y=np.clip((np.arange(h_)+.5)/h_*nv-.5,0,nv-1.001); i,j=x.astype(int),y.astype(int); fx,fy=(x-i)[None,:,None],(y-j)[:,None,None]; J=lambda q,r:m[np.ix_(q,r)]; z=(J(j,i)*(1-fx)+J(j,i+1)*fx)*(1-fy)+(J(j+1,i)*(1-fx)+J(j+1,i+1)*fx)*fy; z=z[::-1]
        if h['r']: z=np.rot90(z)
        p=3; z=np.pad(z,((p,p),(p,p),(0,0)),'edge'); s=np.s_[h['y']-p:h['y']+h['h']+p,h['x']-p:h['x']+h['w']+p]; a[s][...,:3]=srg(lin(a[s][...,:3])*z)
    bol('zemin',2*X,2*Y,lambda u,v:(V((-X+2*X*u,-Y+2*Y*v,0)),V((0,0,1))))
    bol('arka',2*X,H,lambda u,v:(V((-X+2*X*u,Y,H*v)),V((0,-1,0)))); bol('sag',2*Y,H,lambda u,v:(V((X,Y-2*Y*u,H*v)),V((-1,0,0)))); bol('sol',2*Y,H,lambda u,v:(V((-X,-Y+2*Y*u,H*v)),V((1,0,0)))); bol('on',2*X,H,lambda u,v:(V((X-2*X*u,-Y,H*v)),V((0,1,0))))
    yaz_png(a,f'{DOKU}/{ad}.png')
def yaz_png(a,yol):
    h,w=a.shape[:2]; im=bpy.data.images.new('cikti',w,h); im.pixels.foreach_set(a[::-1].astype('f4').ravel()); im.file_format='PNG'; im.filepath_raw=yol; im.save(); bpy.data.images.remove(im)
def malzeme(ad):
    m=bpy.data.materials.get(ad)
    if m: return m
    m=bpy.data.materials.new(ad); m.use_nodes=True; t=m.node_tree; L=t.links.new; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.75; b.inputs['Specular IOR Level'].default_value=.25; yol=f'{DOKU}/{ad}.png'
    i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(yol,check_existing=True); r=t.nodes.new('ShaderNodeVertexColor'); r.layer_name='Renk'; x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L(i.outputs[0],x.inputs[6]); L(r.outputs[0],x.inputs[7]); L(x.outputs[2],b.inputs['Base Color'])
    if ad=='ic_isik': L(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.1
    g=t.nodes.new('ShaderNodeNewGeometry'); q=t.nodes.new('ShaderNodeMath'); q.operation='MULTIPLY'; s=t.nodes.new('ShaderNodeMath'); s.operation='SUBTRACT'; s.inputs[0].default_value=1; L(g.outputs['Backfacing'],s.inputs[1]); L(s.outputs[0],q.inputs[0])   # arka yüz ayıklama benzetimi
    if ad=='ic_kes': e=t.nodes.new('ShaderNodeMath'); e.operation='GREATER_THAN'; e.inputs[1].default_value=.4; L(i.outputs[1],e.inputs[0]); L(e.outputs[0],q.inputs[1])
    else: q.inputs[1].default_value=1
    L(q.outputs[0],b.inputs['Alpha']); return m
def kur(I=None):
    """Örgüleri nesneye çevirir; I varsa köşe rengine ışık pişirir."""
    obs=[]
    for o in NES.values():
        if not o.f: continue
        me=bpy.data.meshes.new(o.ad); me.from_pydata([tuple(v) for v in o.v],[],o.f); ms=sorted(set(o.m)); [me.materials.append(malzeme(m)) for m in ms]; me.uv_layers.new(name='UV'); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.color_attributes.new('Renk','FLOAT_COLOR','CORNER'); me.update(); u=me.uv_layers['UV']; r=me.color_attributes['Renk']     # adla yeniden al: ekleme eski göstergeyi bozar
        for p,uv,m,pi_ in zip(me.polygons,o.uv,o.m,o.pis):
            p.material_index=ms.index(m); c=p.center+o.p; n=p.normal.copy()
            for l,q in zip(p.loop_indices,uv):
                u.data[l].uv=q; w=(1,1,1)
                if I and pi_: w=(.92,.92,.92) if m=='ic_isik' else I((me.vertices[me.loops[l].vertex_index].co+o.p).lerp(c,.1 if p.area<.25 else .04),n)
                r.data[l].color=(*w,1)
        me.set_sharp_from_angle(angle=R(42)); ob=bpy.data.objects.new(o.ad,me); ob.location=o.p; bpy.context.scene.collection.objects.link(ob); w=ob.modifiers.new('N','WEIGHTED_NORMAL'); w.keep_sharp=True; obs.append(ob)
    return obs
def ucgen(): return sum(len(f)-2 for o in NES.values() for f in o.f)
def fbx(ad,obs):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]
    bpy.ops.export_scene.fbx(filepath=os.path.join(KOK,f'Assets/Models/IcMekan/{ad}.fbx'),use_selection=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=True,use_mesh_modifiers=True,add_leaf_bones=False,bake_anim=False,path_mode='STRIP',mesh_smooth_type='OFF',colors_type='SRGB')
def cek(yol,konum,hedef,dikfov,px=(1120,630),ornek=14,ic=True,lamba=()):
    """Oyundaki ışık düzenine yakın Cycles önizlemesi (Kurucu.cs: 2 nokta ışık + güneş + ortam)."""
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=ornek; s.cycles.use_denoising=True; s.cycles.transparent_max_bounces=12; s.cycles.max_bounces=3; s.render.threads_mode='FIXED'; s.render.threads=2; s.render.resolution_x,s.render.resolution_y=px; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=.62 if ic else -.1
    c=bpy.data.objects.new('_K',bpy.data.cameras.new('_K')); s.collection.objects.link(c); c.location=konum; c.data.sensor_fit='VERTICAL'; c.data.angle=R(dikfov); c.rotation_euler=(V(hedef)-V(konum)).to_track_quat('-Z','Y').to_euler(); s.camera=c
    if not bpy.data.objects.get('_G'):
        l=bpy.data.objects.new('_G',bpy.data.lights.new('_G','SUN')); s.collection.objects.link(l); l.data.angle=.06; w=bpy.data.worlds.new('W'); w.use_nodes=True; s.world=w; n=w.node_tree; bg=n.nodes['Background']
        if ic:
            l.data.energy=1.7; l.data.color=(1,.9,.76); l.rotation_euler=V((-.2,-.425,-.883)).to_track_quat('-Z','Y').to_euler(); lp=n.nodes.new('ShaderNodeLightPath'); mx=n.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(.62,.53,.46,1); mx.inputs[7].default_value=(.02,.014,.016,1); n.links.new(lp.outputs[0],mx.inputs[0]); n.links.new(mx.outputs[2],bg.inputs[0]); bg.inputs[1].default_value=1
        else: l.data.energy=4.2; l.data.color=(1,.93,.82); l.rotation_euler=V((.45,.62,-.62)).to_track_quat('-Z','Y').to_euler(); bg.inputs[0].default_value=(.42,.6,.86,1); bg.inputs[1].default_value=.9
        for p,g in lamba: q=bpy.data.objects.new('_P',bpy.data.lights.new('_P','POINT')); s.collection.objects.link(q); q.location=p; q.data.energy=g; q.data.color=(1,.84,.62); q.data.shadow_soft_size=.25
    s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=92; s.render.filepath=yol; bpy.ops.render.render(write_still=True); bpy.data.objects.remove(c)
def oyun_kamerasi():
    n=NOKTA[ODA[0]]['kamera']; x,y,z=-n['x'],-n['z'],n['y']; a,b=R(n['ry']),R(n['rx']); yon=V((-sin(a)*cos(b),-cos(a)*cos(b),-sin(b))); k=V((x,y,z)); return k,k+yon,n['fov']
def otur_denetle(adlar):
    """Her oturma noktasında minder yüksekliği .45±.03 mü, ayakta noktalar boş mu?"""
    v,f=[],[]
    for o in NES.values():
        if o.ad in('Tavan',): continue
        b=len(v); v+=[tuple(p+o.p) for p in o.v]; f+=[[b+i for i in q] for q in o.f]
    B=BVHTree.FromPolygons(v,f); h=0
    for ad in NOKTA[ODA[0]]:
        if ad=='kamera': continue
        x,y,z,rz=N(ad); q=B.ray_cast(V((x,y,z+1.6)),V((0,0,-1)))[0]; yuk=q.z-z if q else None; iyi=(yuk is not None) and (abs(yuk-.45)<.03 if ad in adlar else abs(yuk)<.05); h+=not iyi; iyi or print('  UYARI',ad,'yükseklik',yuk)
    print('  nokta denetimi:',len(NOKTA[ODA[0]])-1,'nokta,',h,'hata')
