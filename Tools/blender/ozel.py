"""Özel yapılar: 17 model -> Assets/Models/Sehir/ozl_<id>.fbx + Tools/harita/ozel.json
Üret   : /root/almanci_kaynak/bl.sh -b -P Tools/blender/ozel.py -- [id ...]
Önizle : ('+' ile zincirlenir: -- hepsi + oniz ... + oniz ...) ... -- oniz <çıktı.jpg> kx ky kz bx by bz odak id:x:y[:rz] ...   (üretilmiş .blend'lerden)
Önce python3 Tools/blender/ozel_doku.py çalışmalı. Orijin: ön cephenin ortası, yerde; ön -Y, yapı +Y'ye uzanır.
Köşe rengi 'Renk' = boya rengi x AO x kir; FBX'e doğrusal yazılır (gölgelendirici doğrudan çarpar)."""
import bpy, bmesh, os, sys, json, math, random
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
KOK=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..')); DOKU=KOK+'/Assets/Textures/ozl/'; CIK=KOK+'/Assets/Models/Sehir/'; GEC='/root/almanci_kaynak/ozl_blend/'
B=json.load(open(KOK+'/Tools/blender/ozel_bolge.json')); MAL=dict(atlas='ozl_atlas',isik='ozl_vitrin_isik',yaprak='ozl_yaprak_kes')
DUV=dict(siva=(5.2,5.9),tugla=(4.0,4.0),tas=(2.6,2.6),beton=(4.8,4.8),mozaik=(2.3,2.3),ahsap=(1.75,1.75))      # döşenen dokular: metre
GER={'boya','branda','pirinc','kabin_ic'}                       # uzayınca bozulmayan bölgeler
def hx(c): return tuple(int(c[i:i+2],16)/255 for i in (1,3,5)) if isinstance(c,str) else c
def dog(c): return tuple((v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in c)
PROF={} if os.environ.get('OZL_PROF') else None; W=(1,1,1); BEY='#f1ece0'; KOYU='#3a342e'
def kirp(P,ek,sinir,buyuk):
    """çokgeni (u,v) ekseninde tek sınırla kırpar"""
    o=[]; ic=lambda p:(p[ek]>=sinir-1e-7) if buyuk else (p[ek]<=sinir+1e-7)
    for i,q in enumerate(P):
        p=P[i-1]
        if ic(p)!=ic(q): t=(sinir-p[ek])/(q[ek]-p[ek]); o.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
        if ic(q): o.append(q)
    return o
class F:
    """cephe çerçevesi: o köken, U yatay yön; dışa bakan N. nokta(u,z,d)"""
    def __init__(s,ox,oy,ux,uy,z=0): s.o=V((ox,oy,z)); l=math.hypot(ux,uy); s.U=V((ux/l,uy/l,0)); s.N=V((uy/l,-ux/l,0))
    def p(s,u,z,d=0): return s.o+s.U*u+s.N*d+V((0,0,z))
    def kay(s,d,u=0,z=0): f=F(0,0,s.U.x,s.U.y); f.o=s.o+s.N*d+s.U*u+V((0,0,z)); return f
class M:
    def __init__(s,ad,g,d): s.ad,s.g,s.d=ad,g,d; s.Y=[]; s.r=random.Random(sum(map(ord,ad))); s.nok={}; s.tab=[]; s.on=F(0,0,1,0); s.sag=F(g/2,0,0,1); s.sol=F(-g/2,0,0,-1); s.arka=F(0,d,-1,0)
    def ham(s,P,uv,mal,renk,yum=False):
        if PROF is not None:                                      # OZL_PROF=1: üçgen dökümü
            f=sys._getframe(1); a=[]
            while f and f.f_code.co_name!='kur': a.append(f.f_code.co_name); f=f.f_back
            a=[q for q in a if q[0]!='<']; k='/'.join(a[::-1][:2]); PROF[k]=PROF.get(k,0)+len(P)-2
        s.Y.append((P,uv,mal,dog(hx(renk)),yum))
    def yuz(s,P,reg,renk=W,uv0=None,yum=False,cift=False,don=0,ayna=False):
        """dışbükey düzlemsel çokgen; ilk kenar U ekseni. reg: döşenen duvar, metreli bölge ya da nesne bölgesi"""
        P=[V(p) for p in P]; n=V((0,0,0))
        for i in range(1,len(P)-1): n+=(P[i]-P[0]).cross(P[i+1]-P[0])
        if n.length<1e-7: return
        n.normalize(); U=(P[1]-P[0]).normalized(); Q=n.cross(U)
        if cift: o_=n*-.005; s.yuz([p+o_ for p in [P[1],P[0]]+P[:1:-1]],reg,renk,uv0,yum)
        if reg in DUV:
            m=DUV[reg]; a=uv0 or (s.r.random()*m[0],s.r.random()*m[1]); s.ham(P,[(((p-P[0]).dot(U)+a[0])/m[0],((p-P[0]).dot(Q)+a[1])/m[1]) for p in P],'ozl_'+reg,renk,yum); return
        b=B[reg]; S=b['s']; x,y,w,h=b['k']; mt=b['m']; X0,X1,Y0,Y1=(x+.7)/S,(x+w-.7)/S,1-(y+h-.7)/S,1-(y+.7)/S
        K=[((p-P[0]).dot(U),(p-P[0]).dot(Q)) for p in P]; u0,u1=min(k[0] for k in K),max(k[0] for k in K); v0,v1=min(k[1] for k in K),max(k[1] for k in K); at=lambda i,j:(X0+(X1-X0)*i,Y0+(Y1-Y0)*j)
        if not mt:
            q=[((k[0]-u0)/(u1-u0),(k[1]-v0)/(v1-v0)) for k in K]
            if ayna: q=[(1-a_,b_) for a_,b_ in q]
            if don: q=[(b_,1-a_) for a_,b_ in q]
            s.ham(P,[at(*k) for k in q],MAL[b['a']],renk,yum); return
        mu,mv=mt
        if reg in('silme','bezeme'): mv=max(mv,v1-v0)+1e-6 if v1-v0>mv else v1-v0; 
        if reg[:5]=='ahsap' and min(u1-u0,v1-v0)<.3: mu,mv=max(mu,min(u1-u0,4.7)),max(mv,min(v1-v0,4.7))   # ince kiriş: damar uzar, bölünmez
        if reg in GER or u1-u0<=mu+1e-6: ku=[(u0,u1)]; eu=max(mu,u1-u0); au=s.r.random()*(eu-(u1-u0)) if uv0 is None else 0
        else: ku=None
        if reg in GER or v1-v0<=mv+1e-6: kv=[(v0,v1)]; ev=max(mv,v1-v0); av=s.r.random()*(ev-(v1-v0)) if uv0 is None else 0
        else: kv=None
        if ku is None: n_=math.ceil((u1-u0)/mu-.02); eu=mu if (u1-u0)/mu>n_-.5 else (u1-u0)/n_; eu=max(eu,(u1-u0)/n_); au=0; ku=[(u0+i*eu,min(u1,u0+(i+1)*eu)) for i in range(n_)]
        if kv is None: n_=math.ceil((v1-v0)/mv-.02); ev=max(mv,(v1-v0)/n_); av=0; kv=[(v0+i*ev,min(v1,v0+(i+1)*ev)) for i in range(n_)]
        for a in ku:
            for c in kv:
                k=K
                if len(ku)>1: k=kirp(kirp(k,0,a[0],True),0,a[1],False)
                if len(kv)>1 and k: k=kirp(kirp(k,1,c[0],True),1,c[1],False)
                k=[q for i,q in enumerate(k) if abs(q[0]-k[i-1][0])+abs(q[1]-k[i-1][1])>1e-5]
                if len(k)>2: s.ham([P[0]+U*q[0]+Q*q[1] for q in k],[at(min(1,max(0,(q[0]-a[0]+au)/eu)),min(1,max(0,(q[1]-c[0]+av)/ev))) for q in k],MAL[b['a']],renk,yum)
    def dk(s,f,u0,u1,z0,z1,d,reg,renk=W,**k): s.yuz([f.p(u0,z0,d),f.p(u1,z0,d),f.p(u1,z1,d),f.p(u0,z1,d)],reg,renk,**k)
    def kutu(s,f,u0,u1,z0,z1,d0,d1,reg,renk=W,atla='a',ust=None):
        """d: dışa doğru. yüz harfleri o ön, a arka, s sol, g sağ, u üst, t alt"""
        p=f.p
        for h,P in dict(o=(p(u0,z0,d1),p(u1,z0,d1),p(u1,z1,d1),p(u0,z1,d1)),a=(p(u1,z0,d0),p(u0,z0,d0),p(u0,z1,d0),p(u1,z1,d0)),s=(p(u0,z0,d0),p(u0,z0,d1),p(u0,z1,d1),p(u0,z1,d0)),g=(p(u1,z0,d1),p(u1,z0,d0),p(u1,z1,d0),p(u1,z1,d1)),u=(p(u0,z1,d1),p(u1,z1,d1),p(u1,z1,d0),p(u0,z1,d0)),t=(p(u0,z0,d0),p(u1,z0,d0),p(u1,z0,d1),p(u0,z0,d1))).items():
            if h not in atla: s.yuz(P,ust if ust and h=='u' else reg,renk)
    def boru(s,a,b,r,reg='boya',renk=W,n=5,r2=None,kapak=False,yum=True):
        a,b=V(a),V(b); e=(b-a).normalized(); x=e.orthogonal().normalized(); y=e.cross(x); r2=r if r2 is None else r2; c=[x*math.cos(2*math.pi*i/n)+y*math.sin(2*math.pi*i/n) for i in range(n)]
        for i in range(n): j=(i+1)%n; s.yuz([a+c[i]*r,a+c[j]*r,b+c[j]*r2,b+c[i]*r2] if r2>1e-4 else [a+c[i]*r,a+c[j]*r,b],reg,renk,yum=yum)
        if kapak: s.yuz([b+c[i]*r2 for i in range(n)],reg,renk)
    def egri(s,L,r,reg,renk,n=4): [s.boru(L[i],L[i+1],r,reg,renk,n) for i in range(len(L)-1)]
    def donel(s,cx,cy,prof,n,reg,renk=W,yum=True,a0=0,dik=0,aci=360):
        """dönel gövde: prof [(r,z)...] alttan üste; dik: çokgeni yarım adım döndür"""
        t=[math.radians(a0+aci*(i+dik)/n) for i in range(n+1)]
        for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
            for i in range(n):
                q=[V((cx+r*math.cos(a),cy+r*math.sin(a),z)) for r,a,z in ((r0,t[i],z0),(r0,t[i+1],z0),(r1,t[i+1],z1),(r1,t[i],z1))]
                if r1<1e-4: q=q[:3]
                if r0<1e-4: q=[q[0],q[2],q[3]]; q=[q[2],q[0],q[1]]
                s.yuz(q,reg,renk,yum=yum)
    # ---------------------------------------------------------------- bileşik parçalar
    def silme(s,f,u0,u1,z,h=.22,c=.16,renk=BEY,reg='silme',yan=True):
        s.kutu(f,u0-(c if yan else 0),u1+(c if yan else 0),z,z+h,0,c,reg,renk,atla='ausg' if not yan else 'au'); s.dk(f.kay(0),0,0,0,0,0,'boya') if 0 else s.yuz([f.p(u0-(c if yan else 0),z+h,c),f.p(u1+(c if yan else 0),z+h,c),f.p(u1,z+h+.05,0),f.p(u0,z+h+.05,0)],'boya',renk)
    def cati(s,x0,x1,y0,y1,z,h,duv,renk,sac=.4,reg='kiremit',crenk=W,kirma=False,on_sac=None):
        """mahya ön cepheye paralel; kirma: dört yana eğimli"""
        os_=sac if on_sac is None else on_sac; ym=(y0+y1)/2; e=h/((y1-y0)/2); a,b,c,d=x0-sac,x1+sac,y0-os_,y1+sac; zo,za=z-os_*e,z-sac*e; k=min((x1-x0)/2,(y1-y0)/2)+sac if kirma else 0; H=z+h
        s.yuz([(a,c,zo),(b,c,zo),(b-k,ym,H),(a+k,ym,H)],reg,crenk); s.yuz([(b,d,za),(a,d,za),(a+k,ym,H),(b-k,ym,H)],reg,crenk)
        if kirma: s.yuz([(b,c,zo),(b,d,za),(b-k,ym,H)],reg,crenk); s.yuz([(a,d,za),(a,c,zo),(a+k,ym,H)],reg,crenk); [s.boru(p,q,.09,'boya','#b5653f',4) for p,q in (((a,c,zo),(a+k,ym,H)),((b,c,zo),(b-k,ym,H)))]
        else:
            s.yuz([(x1,y0,z),(x1,y1,z),(x1,ym,H-.02)],duv,renk); s.yuz([(x0,y1,z),(x0,y0,z),(x0,ym,H-.02)],duv,renk)
            for q0,q1 in (((a,c,zo),(a,ym,H)),((a,ym,H),(a,d,za)),((b,ym,H),(b,c,zo)),((b,d,za),(b,ym,H))): s.yuz([V(q0)-V((0,0,.14)),V(q1)-V((0,0,.14)),q1,q0],'boya','#6a5240',cift=True)
        s.boru((a+k,ym,H+.02),(b-k,ym,H+.02),.11,'boya','#b5653f',5)
        s.yuz([(a,c,zo-.14),(b,c,zo-.14),(b,c,zo),(a,c,zo)],'boya','#6a5240'); s.yuz([(b,d,za-.14),(a,d,za-.14),(a,d,za),(b,d,za)],'boya','#6a5240')
        s.yuz([(a,y0,z-.10),(b,y0,z-.10),(b,c,zo-.14),(a,c,zo-.14)],'ahsap_gri','#b0a48e'); s.boru((a,c-.05,zo-.05),(b,c-.05,zo-.05),.07,'boya','#8a8f8e',5)
        if kirma: s.yuz([(a,d,za-.14),(a,c,zo-.14),(a,c,zo),(a,d,za)],'boya','#6a5240'); s.yuz([(b,c,zo-.14),(b,d,za-.14),(b,d,za),(b,c,zo)],'boya','#6a5240'); [s.yuz(q,'ahsap_gri','#b0a48e') for q in ([(a,c,zo-.14),(a,d,za-.14),(x0,y1,z-.1)][::-1],[(a,c,zo-.14),(x0,y1,z-.1),(x0,y0,z-.1)][::-1],[(b,d,za-.14),(b,c,zo-.14),(x1,y0,z-.1)][::-1],[(b,d,za-.14),(x1,y0,z-.1),(x1,y1,z-.1)][::-1])]
    def teras(s,x0,x1,y0,y1,z,duv,renk,h=.7,ust='beton_k'):
        s.yuz([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],ust,'#b8b0a2'); t=.16
        for f,a,b in ((F(x0,y0,1,0),0,x1-x0),(F(x1,y0,0,1),0,y1-y0),(F(x1,y1,-1,0),0,x1-x0),(F(x0,y1,0,-1),0,y1-y0)):
            s.kutu(f,a,b,z-.02,z+h,-t,0,duv,renk,atla='sgut'); s.dk(F(*f.p(b,0,-t).xy,-f.U.x,-f.U.y),0,b-a,z,z+h,0,duv,renk) if 0 else None; s.kutu(f,a-.05,b+.05,z+h,z+h+.08,-t-.04,.06,'boya','#cfc8b8',atla='t'); s.yuz([f.p(b,z,-t),f.p(a,z,-t),f.p(a,z+h,-t),f.p(b,z+h,-t)],duv,renk)
    def tente(s,f,u0,u1,z,cik=1.3,dus=.55,reg='tente_kirmizi',renk=W,sacak=.24):
        a,b,c,d=f.p(u0,z-dus,cik),f.p(u1,z-dus,cik),f.p(u1,z,.05),f.p(u0,z,.05); s.yuz([a,b,c,d],reg,renk); s.yuz([b,a,d,c],'branda',tuple(v*.75 for v in hx(renk)) if reg=='branda' else '#a8a090')
        n=max(3,round((u1-u0)/.36)); w=(u1-u0)/n; bb=B[reg]; 
        s.yuz([a-V((0,0,sacak*.6)),b-V((0,0,sacak*.6)),b,a],reg,renk,cift=True)
        for i in range(n): p=f.p(u0+w*i,z-dus-sacak*.6,cik); q=f.p(u0+w*(i+1),z-dus-sacak*.6,cik); s.yuz([p,(p+q)/2-V((0,0,sacak*.5)),q],reg if reg=='branda' else 'branda',renk if reg=='branda' else ('#b02422' if i%2 else '#ece2cc'),cift=True)
        for u,g in ((u0,0),(u1,1)): P=[f.p(u,z-dus,cik),f.p(u,z,.05),f.p(u,z-dus-.1,.05)]; s.yuz(P,'branda',renk if reg=='branda' else '#c9b8a0',cift=True); s.boru(f.p(u+(.06 if not g else -.06),z-dus-.55,.03),f.p(u+(.06 if not g else -.06),z-dus-.03,cik-.05),.018,'boya','#9a9c98',3)
        s.kutu(f,u0,u1,z-.07,z+.04,0,.14,'boya','#8a8c88',atla='a')
    def klima(s,f,u,z,boru=True): 
        s.kutu(f,u-.42,u+.42,z,z+.58,.06,.36,'boya','#d6d2c6',atla='ao'); s.dk(f,u-.42,u+.42,z,z+.58,.36,'klima'); [s.boru(f.p(u+k,z-.03,.0),f.p(u+k,z-.03,.38),.02,'boya','#6a6c6a',3) for k in (-.3,.3)]
        if boru: s.boru(f.p(u+.46,z+.12,.05),f.p(u+.46,z-.9,.05),.03,'boya','#e2ddcf',4)
    def canak(s,x,y,z,r=.42,yon=200):
        a=math.radians(yon); n=V((math.cos(a),math.sin(a),.55)).normalized(); c=V((x,y,z+.75)); e=n.orthogonal().normalized(); q=n.cross(e); k=[e*math.cos(i*math.pi/4)+q*math.sin(i*math.pi/4) for i in range(8)]
        for i in range(8): j=(i+1)%8; s.yuz([c+k[i]*r+n*.12,c+k[j]*r+n*.12,c],'boya','#d8d6cc',cift=True)
        s.boru((x,y,z),c,.03,'boya','#7a7c7a',4); s.boru(c+k[2]*-r+n*.12,c+n*.5,.012,'boya','#6a6c6a',3); s.kutu(F(c.x+n.x*.5,c.y+n.y*.5,1,0,c.z+n.z*.5),-.05,.05,-.05,.05,-.05,.05,'boya','#e4e0d2',atla='')
    def yagmur(s,f,u,z1,z0=.0,renk='#a8aaa4'): s.boru(f.p(u,z0,.09),f.p(u,z1,.09),.055,'boya',renk,5); [s.kutu(f,u-.08,u+.08,z,z+.05,0,.15,'boya',renk,atla='aut') for z in (z0+.8,(z0+z1)/2,z1-.4)]
    def baca(s,x,y,z0,z1,g=.5,reg='tugla_k'): f=F(x,y-g/2,1,0); s.kutu(f,-g/2,g/2,z0,z1,-g,0,reg,W,atla='t'); s.kutu(f,-g/2-.06,g/2+.06,z1,z1+.1,-g-.06,.06,'beton_k',W,atla=''); s.kutu(f,-g/4,g/4,z1+.1,z1+.35,-g*.75,-g*.25,'boya','#b5653f',atla='t')
    def korkuluk(s,f,u0,u1,z,d,h=.95,ara=.13,renk='#34383a',yan=True,gobek=False):
        """demir korkuluk: önde ve yanlarda çubuk"""
        K=[(f.kay(d),u0,u1)]
        if yan: K+=[(F(*f.p(u0,0,0).xy,*f.N.xy),0,d),(F(*f.p(u1,0,d).xy,*(-f.N).xy),0,d)]
        for g,a,b in K:
            z_=z; s.kutu(g,a,b,z_+h-.05,z_+h,-.025,.025,'boya',renk,atla=''); s.kutu(g,a,b,z_+.08,z_+.12,-.015,.015,'boya',renk,atla='sg'); n=max(2,round((b-a)/ara))
            for i in range(n+1):
                u=a+(b-a)*i/n; w=.022 if i in(0,n) else .011
                if gobek: [s.yuz([g.p(u-w,a_,d0),g.p(u+w,a_,d0),g.p(u+w,b_,d1),g.p(u-w,b_,d1)],'boya',renk,cift=True) for a_,b_,d0,d1 in ((z_+.1,z_+.34,0,.13),(z_+.34,z_+h-.05,.13,0))]
                else: s.dk(g,u-w,u+w,z_+.1,z_+h-.05,0,'boya',renk,cift=True)
    def saksi(s,x,y,z,r=.14,h=.24,bitki=True,renk='#b0603c',cicek='#c8304a'):
        s.donel(x,y,[(r*.7,z),(r,z+h*.8),(r*1.12,z+h*.8),(r*1.12,z+h)],6,'boya',renk,yum=False); 
        if bitki: s.kume((x,y,z+h+r*.75),r*1.7,dik=True,n=13,cicek=cicek)
    def kume(s,c,r,dik=False,n=12,cicek=None,yon=(0,-1,.35)):
        """tek tek yapraklardan küme; yapraklar dışa (yon) bakar"""
        c=V(c); y0=V(yon).normalized(); b=B['yaprak_tek']; x,y,w,h=b['k']; S=b['s']
        for i in range(n):
            q=V((s.r.gauss(0,.42),s.r.gauss(0,.22),s.r.gauss(0,.36)))*r; N_=(y0+V((s.r.gauss(0,.5),s.r.gauss(0,.3),s.r.gauss(0,.4)))+q*(.8/r)).normalized(); up=V((s.r.gauss(0,.5),0,-1 if not dik else 1)); X=up.cross(N_).normalized(); Y=N_.cross(X); g=r*s.r.uniform(.5,.8); o=c+q+y0*.03*i/n; t=.62+.5*i/n; ck=cicek and i>=n*.68
            L=((0,-.42),(.52,-.26),(.44,.24),(0,.62),(-.44,.24),(-.52,-.26)); g=g*.5 if ck else g; P=[o+X*(a*g)+Y*(b_*g) for a,b_ in L]
            if ck: s.yuz(P[1:5],'boya',cicek)
            else: s.ham(P,[((x+w*(.5+a*.85))/S,1-(y+h*(.52-b_*.72))/S) for a,b_ in L],'ozl_atlas',(min(1,t*s.r.uniform(.9,1.15)),min(1,t),min(1,t*.9)))
    def yaprak(s,P,reg='asma',renk=W): s.yuz(P,reg,renk)                 # _kes gölgelendirici çift yüzlü
    def kasa(s,x,y,z,mal,renk='mavi',g=.5,d=.36,h=.24,rz=0,egim=0):
        a=math.radians(rz); f=F(x-math.sin(a)*-d/2*1,y-math.cos(a)*d/2,math.cos(a),math.sin(a),z); s.kutu(f,-g/2,g/2,0,h,-d,0,'kasa_'+renk,W,atla='ut'); q=[f.p(-g/2+.02,h-.03,-.02),f.p(g/2-.02,h-.03,-.02),f.p(g/2-.02,h+.05,-d+.02),f.p(-g/2+.02,h+.05,-d+.02)]; s.yuz(q,'mal_'+mal)
    def camasir(s,a,b,sark=.18,n=5):
        a,b=V(a),V(b); L=[a+(b-a)*t-V((0,0,sark*4*t*(1-t))) for t in [i/6 for i in range(7)]]; s.egri(L,.008,'boya','#e8e4d8',3); bl=B['camasir']; x,y,w,h=bl['k']; S=bl['s']; t=.05; e=(b-a).normalized(); top=(b-a).length
        for i in range(n):
            g=s.r.uniform(.35,.62)/top; u=s.r.uniform(.4,.75); 
            if t+g>.97: break
            q=lambda k:a+(b-a)*k-V((0,0,sark*4*k*(1-k))); k=s.r.choice((0,1,2,3)); y_=V((-e.y,e.x,0))*s.r.uniform(-.05,.05); P=[q(t)-V((0,0,u))+y_,q(t+g)-V((0,0,u*s.r.uniform(.94,1.03)))+y_,q(t+g),q(t)]; U0,U1=(x+w*k/4+2)/S,(x+w*(k+1)/4-2)/S; V0,V1=1-(y+h-1)/S,1-(y+1)/S; uv=[(U0,V0),(U1,V0),(U1,V1),(U0,V1)]
            s.ham(P,uv,'ozl_atlas',W); s.ham([p+V((e.y,-e.x,0))*-.006 for p in P[::-1]],uv[::-1],'ozl_atlas',W); t+=g+s.r.uniform(.01,.04)
    def tabela(s,yazi,f,u,z,g,h,renk,d=.0,kutu=.12,kr='#4a4c4c',cift=False):
        """arkasına kasa koyar; yazı düzlemi kasa yüzünde"""
        if kutu: s.kutu(f,u-g/2-.05,u+g/2+.05,z-h/2-.05,z+h/2+.05,d,d+kutu,'boya',kr)
        p=f.p(u,z,d+kutu); s.tab.append(dict(yazi=yazi,x=round(p.x,3),y=round(p.y,3),z=round(p.z,3),ry=round(math.degrees(math.atan2(f.U.y,f.U.x)),1),g=g,h=h,renk=renk))
    def bayrak_tabela(s,yazi,f,u,z,g,h,renk,kr='#4a4c4c'):
        """cepheye dik, iki yüzlü tabela"""
        c=f.p(u,0,.25+g/2); q=F(c.x,c.y,f.N.x,f.N.y); s.kutu(q,-g/2-.03,g/2+.03,z-h/2-.03,z+h/2+.03,-.035,.035,'boya',kr,atla=''); [s.boru(f.p(u,z+k,0),f.p(u,z+k,.26),.02,'boya','#5a5c5a',3) for k in (-h*.3,h*.3)]
        for k in (1,-1): a=q if k==1 else F(c.x,c.y,-f.N.x,-f.N.y); s.tab.append(dict(yazi=yazi,x=round(c.x,3),y=round(c.y,3),z=round(z,3),ry=round(math.degrees(math.atan2(a.U.y,a.U.x)),1),g=g,h=h,renk=renk))
    def basamak(s,f,u0,u1,n,h,d=.3,reg='mermer',renk='#c8c0b0'):
        for i in range(n): s.kutu(f,u0-(n-1-i)*.0,u1,h*i/n,h*(i+1)/n,0,(n-i)*d,reg,renk,atla='at')
class C:
    """delikli cephe yüzeyi: pencere/kapı ekle, bitir() ile duvarı örer"""
    def __init__(s,m,f,u0,u1,z0,z1,reg,renk,kir=True): s.m,s.f,s.a,s.b,s.z0,s.z1,s.reg,s.renk=m,f,u0,u1,z0,z1,reg,renk; s.D=[]; s.kir=kir
    def delik(s,u0,u1,z0,z1,yay=0,derin=0,ic=None,n=6): 
        """yay: kemer yüksekliği (üstte), derin: içe söve"""
        s.D.append((u0,u1,z0,z1)); f,m=s.f,s.m; ic=ic or BEY; sp=z1-yay; w=(u1-u0)/2; c=(u0+u1)/2; A=[(c-w*math.cos(math.pi*i/n),sp+yay*math.sin(math.pi*i/n)) for i in range(n+1)] if yay else [(u0,z1),(u1,z1)]
        if yay:
            uv0=lambda p:p; 
            for i in range(n):
                (a,za),(b,zb)=A[i],A[i+1]; P=[(a,za),(b,zb),(b,z1),(a,z1)]; P=[q for j,q in enumerate(P) if abs(q[0]-P[j-1][0])+abs(q[1]-P[j-1][1])>1e-5]
                if len(P)>2: s.par(P)
        if derin:
            m.yuz([f.p(u0,z0,-derin),f.p(u0,z0,0),f.p(u0,sp,0),f.p(u0,sp,-derin)][::-1] if 0 else [f.p(u0,z0,0),f.p(u0,z0,-derin),f.p(u0,sp,-derin),f.p(u0,sp,0)],'boya',ic); m.yuz([f.p(u1,z0,-derin),f.p(u1,z0,0),f.p(u1,sp,0),f.p(u1,sp,-derin)],'boya',ic); m.yuz([f.p(u0,z0,0),f.p(u1,z0,0),f.p(u1,z0,-derin),f.p(u0,z0,-derin)],'boya',ic)
            for (a,za),(b,zb) in zip(A,A[1:]): m.yuz([f.p(a,za,-derin),f.p(b,zb,-derin),f.p(b,zb,0),f.p(a,za,0)],'boya',ic)
        return A
    def par(s,P):
        """duvar parçası: UV cephe koordinatından"""
        m,f=s.m,s.f; p=[f.p(*q) for q in P]
        if s.reg in DUV: k=DUV[s.reg]; m.ham(p,[((q[0]+f.o.x*.37+f.o.y*.53+m.d)/k[0],(q[1])/k[1]) for q in P],'ozl_'+s.reg,s.renk)
        else: m.yuz(p,s.reg,s.renk,uv0=0)
    def pen(s,u,z,g,h,reg,derin=.14,yay=0,sove=None,sg=.11,cik=.05,denizlik=True,parmak=False,ic=None,renk=W,n=6,kilit=False):
        """u orta, z alt"""
        u0,u1=u-g/2,u+g/2; m,f=s.m,s.f; A=s.delik(u0,u1,z,z+h,yay,derin,ic or sove,n); m.dk(f,u0,u1,z,z+h,-derin,reg,renk)
        if denizlik: m.kutu(f,u0-.09,u1+.09,z-.07,z,-.02,.10,'boya',sove or '#d8d2c4')
        if sove:
            sp=z+h-yay; m.kutu(f,u0-sg,u0,z,sp,0,cik,'boya',sove,atla='autg'); m.kutu(f,u1,u1+sg,z,sp,0,cik,'boya',sove,atla='auts')
            if yay:
                w=g/2; c=u; q=lambda r,i:(c-(w+r)*math.cos(math.pi*i/n),sp+(yay+r)*math.sin(math.pi*i/n))
                for i in range(n): a,b,e,d=q(0,i),q(0,i+1),q(sg,i+1),q(sg,i); m.yuz([f.p(*a,cik),f.p(*b,cik),f.p(*e,cik),f.p(*d,cik)],'boya',sove); None if n<6 else m.yuz([f.p(*d,cik),f.p(*e,cik),f.p(*e,0),f.p(*d,0)],'boya',sove)
            else: m.kutu(f,u0-sg-.04,u1+sg+.04,z+h,z+h+sg*1.25,0,cik+.05,'boya',sove)
            if kilit: m.kutu(f,u-.11,u+.11,z+h-.04,z+h+sg*1.6,0,cik+.07,'boya',sove)
        if parmak:
            k=max(3,round(g/.22)); [m.kutu(f,u0+g*i/k-.012,u0+g*i/k+.012,z-.02,z+h+.02,.06,.085,'boya','#2f3334',atla='autg' if i<k/2 else 'auts') for i in range(k+1)]; [m.kutu(f,u0-.05,u1+.05,z+h*q-.018,z+h*q+.018,.0,.09,'boya','#2f3334',atla='asgt') for q in (.12,.5,.88)]
    def kapi(s,u,g,h,reg,z=0,derin=.2,sove=None,sg=.16,renk=W,yay=0):
        s.delik(u-g/2,u+g/2,z,z+h,yay,derin,sove or '#b8b0a0'); s.m.dk(s.f,u-g/2,u+g/2,z,z+h-(yay*.0),-derin,reg,renk)
        if sove: f=s.f; [s.m.kutu(f,a,b,z,z+h,0,.07,'boya',sove,atla='aut') for a,b in ((u-g/2-sg,u-g/2),(u+g/2,u+g/2+sg))]; s.m.kutu(f,u-g/2-sg-.06,u+g/2+sg+.06,z+h,z+h+sg*1.2,0,.14,'boya',sove)
    def bitir(s):
        """satır satır, delikler arası dolu parçalar"""
        Z={s.z0,s.z1}|{q for d in s.D for q in d[2:]}
        if s.kir and s.z0<.2 and s.z1>1.4: Z.add(s.z0+.7)
        if s.z1-s.z0>2.5: Z.add(s.z1-.45)
        Z=sorted(Z); Z=[q for i,q in enumerate(Z) if i==0 or q-Z[i-1]>1e-3]
        for c,d in zip(Z,Z[1:]):
            y=(c+d)/2; u=s.a
            for a,b in sorted((q[0],q[1]) for q in s.D if q[2]<y<q[3])+[(s.b,s.b)]:
                if a-u>1e-3:
                    n=max(1,round((a-u)/5)); [s.par([(u+(a-u)*i/n,c),(u+(a-u)*(i+1)/n,c),(u+(a-u)*(i+1)/n,d),(u+(a-u)*i/n,d)]) for i in range(n)]
                u=max(u,b)
def dukkan(m,c,u0,u1,h,ic_reg,cer='#3a4a40',derin=1.5,kapi=.5,kg=1.0,taban=.55,bol=2,zem='karo',duv='#c9bfa6',ust=.5,kapi_ac=True,creg='boya',z=.08):
    """sığ derinlikli dükkân: oda + camekân doğraması. kapi: 0..1 kapı ortası. Döner: kapı u"""
    f=c.f; w=u1-u0; c.D.append((u0,u1,z,h)); p=f.p; k=u0+kg/2+.12+(w-kg-.24)*kapi; d=-derin
    m.yuz([p(u0,z,0),p(u1,z,0),p(u1,z,d),p(u0,z,d)],zem,'#d8d0c0'); m.yuz([p(u0,h,d),p(u1,h,d),p(u1,h,0),p(u0,h,0)],'boya','#e2dccb'); m.yuz([p(u0,z,0),p(u0,z,d),p(u0,h,d),p(u0,h,0)],'boya',duv); m.yuz([p(u1,z,d),p(u1,z,0),p(u1,h,0),p(u1,h,d)],'boya',duv); m.dk(f,u0,u1,z,h,d,ic_reg)
    m.kutu(f,u0,u1,-.02,z,-.02,.16,'mermer','#b9b1a2',atla='at'); T=.07; g=lambda a,b,s,e,o=.02:m.kutu(f,a,b,s,e,-.09,o,creg,cer,atla='')
    zt=h-ust if ust else h
    g(u0,u0+T,z,h); g(u1-T,u1,z,h); g(u0,u1,h-T,h)
    if ust: g(u0,u1,zt-T/2,zt+T/2)
    for a,b in ((u0+T,k-kg/2),(k+kg/2,u1-T)):
        if b-a<.15: continue
        g(b if b<k else a-T,b+T if b<k else a,z,zt) if 0 else None
        if taban: m.kutu(f,a,b,z,z+taban,-.10,.03,creg,cer,atla=''); n=max(1,round((b-a)/.8)); [m.kutu(f,a+(b-a)*i/n+.09,a+(b-a)*(i+1)/n-.09,z+.1,z+taban-.1,.02,.055,creg,tuple(min(1,v*1.18) for v in hx(cer))) for i in range(n)] if taban>.35 else None
        n=max(1,bol if b-a>1.2 else 1)
        for i in range(1,n): q=a+(b-a)*i/n; g(q-.03,q+.03,z+taban,h)
    g(k-kg/2-.05,k-kg/2+.02,z,h); g(k+kg/2-.02,k+kg/2+.05,z,h)
    if kapi_ac:                                                  # içeri açık kanat: doğrama çerçevesi
        e=k-kg/2+.03; q=F(*p(e,0,-.05).xy,*(-f.N*math.cos(.35)+f.U*math.sin(.35)).xy); L=kg-.08
        for a,b,s_,t in ((0,.1,z+.02,zt-.05),(L-.1,L,z+.02,zt-.05),(.1,L-.1,zt-.15,zt-.05),(.1,L-.1,z+.02,z+.75)): m.kutu(q,a,b,s_,t,-.02,.02,creg,cer,atla='')
        m.kutu(q,L-.14,L-.05,1.0,1.12,.02,.07,'pirinc')
    c.k=k; c.z=z; return k
# ===================================================================== yapılar
YAP={}
def yapi(ad,g,d): 
    def s(fn): YAP[ad]=(g,d,fn); return fn
    return s
def dort_cephe(m,z0,z1,reg,renk,yan_renk=None,arka=True,sol=True,sag=True,x0=None,x1=None,y1=None):
    g,d=m.g,m.d; y=yan_renk or renk; R=dict(on=C(m,m.on,-g/2,g/2,z0,z1,reg,renk),sag=C(m,m.sag,0,d,z0,z1,reg,y),sol=C(m,m.sol,-d,0,z0,z1,reg,y),arka=C(m,m.arka,-g/2,g/2,z0,z1,reg,y)); return R
def arka_pencere(m,R,katlar,reg=('p_pvc_tul','p_kahve_tul','p_pvc_stor'),yan=1,arka=2,parmak0=True):
    """yan ve arka cepheler boş kalmasın: seyrek, düzensiz pencereler"""
    r=m.r
    for i,z in enumerate(katlar):
        for k in range(arka): R['arka'].pen(-m.g/2+m.g*(k+.5)/arka+r.uniform(-.25,.25),z+.9,r.choice((.9,1.1)),r.choice((1.2,1.35)),'p_ahsap_bos' if r.random()<.2 else r.choice(reg),sove=None,parmak=i==0 and parmak0)
        if i and yan:
            for f,sg in (('sag',1),('sol',-1)): R[f].pen(sg*(m.d*(.32 if (i+(f=='sag'))%2 else .68)+r.uniform(-.4,.4)),z+1.0,.8,1.15,r.choice(reg))
def cumba(m,u0,u1,z0,z1,cik,reg,renk,trim=BEY,alt='boya',dirsek=2,db=1.):
    """öne çıkma; ön ve yan C döner"""
    f=m.on; q=f.kay(cik); on=C(m,q,u0,u1,z0,z1,reg,renk,False); s=C(m,F(*f.p(u0,0,0).xy,*f.N.xy),0,cik,z0,z1,reg,renk,False); g=C(m,F(*f.p(u1,0,cik).xy,*(-f.N).xy),0,cik,z0,z1,reg,renk,False); m.yuz([f.p(u0,z0,0),f.p(u1,z0,0),f.p(u1,z0,cik),f.p(u0,z0,cik)],'ahsap_gri','#b8ac96'); m.kutu(q,u0-.05,u1+.05,z0-.12,z0+.12,-.06,.06,'boya',trim,atla='')
    for i in range(dirsek):                                      # profilli eliböğründe
        u=u0+.18+(u1-u0-.36)*i/max(1,dirsek-1); P=[(0,z0-.12-cik*.95*db),(.12,z0-.12-cik*.95*db),(cik*.45,z0-.12-cik*.5*db),(cik*.92,z0-.12-.1*db),(cik*.92,z0-.12),(0,z0-.12)]
        for k,w in ((-.07,0),(.07,1)): L=[f.p(u+k,z,d) for d,z in P]; [m.yuz([L[0]]+[L[j],L[j+1]][::(1 if w==0 else -1)],'boya',trim,cift=True) for j in range(1,5)]
        for (a,za),(b,zb) in zip(P[1:4],P[2:5]): m.yuz([f.p(u-.07,za,a),f.p(u+.07,za,a),f.p(u+.07,zb,b),f.p(u-.07,zb,b)],'boya',trim)
    return on,s,g
def sokul(m,f,u,z,b=.05): pass

@yapi('hala_apartmani',11,10)
def hala(m):
    K=[.55,3.6,6.65,9.7]; H=12.75; r='#e6b48e'; k2='#f0e4cc'; R=dort_cephe(m,0,H,'siva',r,'#d2ae92'); o=R['on']; f=m.on
    # zemin: mermer kaplama kuşağı, demir kapı, parmaklıklı eski ahşap pencereler
    m.kutu(f,-5.5,-1.35,0,1.0,0,.05,'mermer','#cdbfa8'); m.kutu(f,1.15,5.5,0,1.0,0,.05,'mermer','#cdbfa8')
    o.kapi(-.1,1.9,2.55,'kapi_demir',z=.5,derin=.35,sove='#d9d2c2',sg=.22); m.basamak(f,-1.25,1.05,3,.5,.28); m.kutu(f,-1.3,1.1,3.38,3.5,0,1.0,'beton_k','#cfc6b4'); m.nok['kapi']=(-.1,-.9,0)
    m.kutu(f,1.32,1.58,1.55,2.05,0,.05,'boya','#8a8c8a',atla='ao'); m.dk(f,1.32,1.58,1.55,2.05,.05,'diafon'); m.kutu(f,1.75,2.55,.45,1.25,.05,.24,'boya','#9a9c96',atla='ao'); m.dk(f,1.75,2.55,.45,1.25,.24,'sayac')
    o.pen(-3.9,1.45,1.5,1.35,'p_kahve_tul',parmak=True); o.pen(-2.1,1.45,.9,1.35,'p_kahve_tul',parmak=True); o.pen(3.9,1.45,1.6,1.35,'p_ahsap_kadife',parmak=True)
    m.tabela('HUZUR APARTMANI',f,-.1,3.62,2.0,.34,'krem',kutu=.05)
    # sol çıkma: 1-3. kat
    q,s,g=cumba(m,-5.5,-1.5,3.45,H,.9,'siva',k2,dirsek=0,trim='#c98f6c')
    for i,(a,b) in enumerate((('p_pvc_cicek','p_pvc_tul'),('p_ahsap_kadife','p_kahve_tul'),('p_pvc_uclu',None))):
        z=K[i+1]+.95
        if b: q.pen(-4.45,z,1.35,1.45,a); q.pen(-2.55,z,1.35,1.45,b)
        else: q.pen(-3.5,z,2.5,1.45,a)
        m.kutu(q.f,-5.5,-1.5,K[i+1]-.22,K[i+1],0,.06,'boya','#c98f6c'); g.pen(.45,z,.5,1.45,'p_pvc_tul'); s.pen(.45,z,.5,1.45,'p_kahve_tul')
    m.klima(q.f,-3.5,K[1]+.3); m.klima(q.f,-4.7,K[3]+.18)
    for i,z in enumerate(K[1:]): o.pen(-.1,z+.2,.8,1.0,'p_pvc_stor',denizlik=False)          # merdiven boşluğu
    # sağ balkonlar: 1. kat Müjgan (demir korkuluk), 2. kat kâgir, 3. kat sonradan PVC'yle kapatılmış
    a,b=1.3,5.4; cik=1.25
    for i,z in enumerate(K[1:]):
        o.pen(2.1,z,.95,2.2,'p_balkon' if i!=1 else 'p_balkon_ahsap',denizlik=False,derin=.12); o.pen(4.05,z+.9,1.5,1.35,('p_pvc_cicek','p_ahsap_tul','p_pvc_tul')[i]); m.kutu(f,a,b,z-.2,z,0,cik,'boya',k2,ust='karo')
        if i==0: m.korkuluk(f,a+.04,b-.04,z,cik-.05,gobek=True,ara=.15)
        elif i==1: m.kutu(f,a,b,z,z+.85,cik-.12,cik,'siva',k2,atla='t'); m.yuz([f.p(b,z,cik-.12),f.p(a,z,cik-.12),f.p(a,z+.85,cik-.12),f.p(b,z+.85,cik-.12)],'boya',k2); m.kutu(F(*f.p(a,0,0).xy,*f.N.xy),0,cik,z,z+.85,-.12,0,'siva',k2,atla='st'); m.kutu(F(*f.p(b,0,cik).xy,*(-f.N).xy),0,cik,z,z+.85,-.12,0,'siva',k2,atla='gt'); m.kutu(f,a-.02,b+.02,z+.85,z+.91,cik-.16,cik+.05,'mermer','#d8d0c0',atla='')
        else:
            m.kutu(f,a,b,z,z+.95,cik-.1,cik,'siva',k2,atla='t'); [m.dk(f,a+(b-a)*j/3,a+(b-a)*(j+1)/3,z+.95,z+2.75,cik-.03,('p_pvc_tul','p_pvc_stor','p_pvc_tul')[j]) for j in range(3)]
            for x,uu,rr in ((a,F(*f.p(a,0,0).xy,*f.N.xy),'p_pvc_tul'),(b,F(*f.p(b,0,cik).xy,*(-f.N).xy),'p_pvc_tul')): m.dk(uu,0,cik,z,z+.95,0,'siva',k2); m.dk(uu,0,cik,z+.95,z+2.75,0,rr)
            m.kutu(f,a-.05,b+.05,z+2.75,z+2.9,0,cik+.06,'boya','#e8e4da')
    z=K[1]; y=-cik+.02; [m.saksi(x,-cik-.1,z+.62,.11,.2) for x in (1.75,2.35,4.75)]; m.kutu(f,1.55,2.55,z+.56,z+.62,cik-.06,cik+.2,'boya','#34383a'); m.kutu(f,4.55,4.95,z+.56,z+.62,cik-.06,cik+.2,'boya','#34383a'); m.nok['balkon']=(3.4,-.62,round(z,2))
    z=K[2]; [m.boru(f.p(u,z+.9,cik-.02),f.p(u,z+1.05,cik+.55),.018,'boya','#5a5c5a',3) for u in (a+.2,b-.2)]; [m.camasir(f.p(a+.2,z+1.02+.0*k,cik+.12+.18*k),f.p(b-.2,z+1.02,cik+.12+.18*k),.05,8) for k in (0,2)]
    m.canak(5.0,-cik+.1,K[2]+.9,.4,250); arka_pencere(m,R,K,arka=3); [c.bitir() for c in (*R.values(),q,s,g)]
    m.yuz([(-5.5,-.9,H),(-1.5,-.9,H),(-1.5,0,H),(-5.5,0,H)],'beton_k'); m.silme(m.on,-1.5,5.5,H-.25,.25,.14,'#c98f6c',yan=False); m.kutu(q.f,-5.55,-1.45,H-.02,H+.1,-.9,.08,'boya','#c98f6c',atla=''); m.teras(-5.5,5.5,0,10,H,'siva',r,.75)
    # çatı: su depoları, çanaklar, merdiven kulesi
    t=F(-1.6,4.2,1,0); m.kutu(t,0,3,H,H+2.4,-3,0,'siva','#d2ae92',atla='t',ust='beton_k'); m.dk(t,.4,1.3,H+.02,H+2,.02,'kapi_sac'); [m.donel(x,8.1,[(.55,H+.3),(.55,H+1.5),(.2,H+1.7),(0,H+1.7)],8,'boya',c) for x,c in ((3.4,'#e8e6de'),(4.6,'#3c6aa0'))]; m.kutu(F(4,7.5,1,0),-1.3,1.3,H,H+.3,-1.2,0,'beton_k'); m.canak(-4.6,.7,H,.5,240); m.canak(2.2,.6,H,.42,220); m.canak(4.6,.7,H,.45,250); m.yagmur(f,1.02,H,.1); m.baca(-4.4,8.6,H,H+1.6)
@yapi('kahvehane',9,10)
def kahve(m):
    H1,H=3.75,7.0; r='#e6bd7c'; R=dort_cephe(m,0,H,'siva',r,'#dcb27a'); o=R['on']; f=m.on; y='#44705e'
    k=dukkan(m,o,-4.1,4.1,3.0,'i_kahve',cer=y,derin=1.7,kapi=.52,kg=1.5,taban=.75,bol=2,kapi_ac=False); m.nok['kapi']=(round(k,2),-.7,0)
    for a,b in ((-4.03,k-.75),(k+.75,4.03)):                     # buğulu camlar (alt sıra), üst sıra açık
        w=(b-a)/2; [m.yuz([f.p(q_,z_,-.03) for q_,z_ in ((a+w*i+.03,.83),(a+w*(i+1)-.03,.83),(a+w*(i+1)-.03,2.5),(a+w*i+.03,2.5))],'bugu','#fff6e4',ayna=i) for i in (0,1)]
    for u,ac in ((k-.72,1),(k+.72,-1)):                           # açık çift kanat
        q=F(*f.p(u,0,.02).xy,*(f.N*.92+f.U*-.38*ac).xy) if ac==1 else F(*(f.p(u,0,.02)+(f.N*.92+f.U*.38)*.7).xy,*(-(f.N*.92+f.U*.38)).xy); m.kutu(q,0,.7,.1,.85,-.025,.025,'boya',y,atla=''); m.kutu(q,0,.7,2.35,2.48,-.025,.025,'boya',y,atla=''); m.kutu(q,0,.09,.85,2.35,-.025,.025,'boya',y,atla=''); m.kutu(q,.61,.7,.85,2.35,-.025,.025,'boya',y,atla=''); m.dk(q,.09,.61,.85,2.35,.0,'bugu',cift=True)
    for u in (-4.32,4.32): m.kutu(f,u-.18,u+.18,0,3.05,0,.1,'boya',y); m.kutu(f,u-.22,u+.22,0,.35,0,.14,'boya','#24443a')
    m.silme(f,-4.5,4.5,3.62,.2,.18,'#3a6353'); m.tabela('FISTIKLI KIRAATHANESİ',f,0,3.34,6.6,.44,'yesil_koyu',kutu=.1,kr='#6a4a2c'); m.tente(f,-4.3,4.3,3.02,1.7,.55)
    # üst kat: ahşap pencereler; ortada küçük balkon; soba borusu
    for u,p in ((-3.35,'p_ahsap_tul'),(-1.75,'p_kahve_tul'),(1.75,'p_ahsap_kadife'),(3.35,'p_kahve_tul')): o.pen(u,4.75,1.05,1.5,p,sove='#efe3c6',kilit=True)
    o.pen(0,3.92,1.1,2.3,'p_balkon_ahsap',sove='#efe3c6',denizlik=False); m.kutu(f,-1.0,1.0,3.82,3.94,0,.85,'boya','#e2d4b4'); m.korkuluk(f,-.95,.95,3.94,.8,gobek=False,ara=.14); m.saksi(-.7,-.62,3.94,.13,.22); m.saksi(.72,-.62,3.94,.13,.22)
    m.klima(f,-2.55,3.95)
    # çay ocağı bacası: sac boru, dirsekli, çatıyı aşar
    s=m.sag; m.egri([s.p(1.6,2.6,0),s.p(1.6,2.6,.32),s.p(1.6,8.9,.32)],.14,'boya','#b8bcbc',7); m.donel(m.g/2+.32,1.6,[(.26,8.95),(0,9.2)],7,'boya','#8a8e8e'); [m.kutu(s,1.42,1.78,z,z+.06,0,.48,'boya','#5a5c5a') for z in (3.6,5.4,6.8)]; m.donel(m.g/2+.32,1.6,[(.15,8.6),(.15,8.95)],7,'boya','#6a4a34')
    m.egri([f.p(2.55,6.45,0),f.p(2.55,6.45,.35),f.p(2.55,6.85,.35)],.07,'boya','#8e9290',6); m.kutu(m.sag,5.6,8.2,.4,2.2,0,.02,'afisler',atla='autsg') if 0 else m.dk(m.sag,5.6,7.6,.9,2.4,.02,'afisler')
    # asma: köşede gövde, saçak altında yaprak kümeleri
    L=[(-4.75,-.35,0),(-4.62,-.32,1.2),(-4.8,-.3,2.4),(-4.6,-.28,3.5),(-3.2,-.25,3.62),(-1.4,-.3,3.7)]; m.egri(L,.05,'ahsap_gri','#8a7458',4)
    for i in range(17): t=i/16; q=V(L[1]).lerp(V(L[3]),t*2.4) if t<.42 else V(L[3]).lerp(V(L[5]),(t-.42)*1.72); m.kume(q+V((m.r.gauss(0,.08),-.1,m.r.uniform(.0,.16))),.3 if i<14 else .22,n=8)
    m.kutu(F(-4.75,-.6,1,0),-.3,.3,0,.45,-.6,0,'boya','#4a6a8a',atla='t'); m.kume((-4.75,-.35,.6),.3,dik=True,n=10)
    R['arka'].kapi(2.6,.95,2.1,'kapi_sac'); arka_pencere(m,R,[.2,3.75]); [c.bitir() for c in R.values()]; m.cati(-4.5,4.5,0,10,H,2.5,'siva','#cf9f62',.45); m.baca(2.6,6.6,H+1.2,H+3.2); m.canak(-3,3.2,H+1.4,.42,240); m.yagmur(f,4.62-.2,6.9,3.9)
    m.nok.update(masa_1=(-2.7,-1.6,0),masa_2=(2.7,-1.6,0))
@yapi('doviz',5,8)
def doviz(m):
    H1=3.5; K=[H1,6.4,9.3]; H=12.2; r='#b8c8ce'; R=dort_cephe(m,0,H,'mozaik',r); o=R['on']; f=m.on; g='#23272b'
    m.kutu(f,-2.5,-2.2,0,H1,0,.08,'mermer','#4c5054'); m.kutu(f,2.2,2.5,0,H1,0,.08,'mermer','#4c5054'); k=dukkan(m,o,-2.2,2.2,2.75,'i_doviz',cer='#b9bdbf',derin=1.5,kapi=1,kg=1.0,taban=.35,bol=1,zem='mermer',ust=0); m.nok['kapi']=(round(k,2),-.7,0)
    m.kutu(f,-2.02,-.62,.95,2.6,-.06,.08,'boya','#5a5e62',atla='o'); m.dk(f,-2.02,-.62,.95,2.6,.085,'kur'); m.nok['kur_panosu']=(-1.32,-.09,1.78)
    m.kutu(f,-2.5,2.5,2.78,3.5,0,.2,'boya','#12386a'); m.tabela('KOMİSYONSUZ DÖVİZ*',f,0,3.14,4.5,.6,'mavi',d=.2,kutu=.06,kr='#c9a23c'); m.bayrak_tabela('DÖVİZ',f,2.2,4.35,.75,.75,'sari')
    [m.dk(f,-2.1+i*1.4,-1.0+i*1.4,2.6,2.7,.03,'beyaz_isik') for i in range(0)]
    for i,z in enumerate(K):
        o.pen(-1.1,z+.85,1.9,1.5,('p_pvc_uclu','p_pvc_tul','p_pvc_uclu')[i],derin=.12); o.pen(1.35,z+.85,1.2,1.5,('p_pvc_stor','p_kahve_tul','p_pvc_cicek')[i],derin=.12); m.kutu(f,-2.5,2.5,z-.02,z+.22,0,.10,'boya','#dcdcd4'); 
        for u in (-2.32,.12+.1,2.32): m.kutu(f,u-.1,u+.1,z+.22,z+2.9,0,.07,'boya','#c6cccc',atla='aut')
    m.klima(f,-.35,K[0]+.24,False); m.klima(f,1.4,K[2]+.24); m.klima(f,-1.7,K[1]+.24); arka_pencere(m,R,[.2]+K,yan=1); [c.bitir() for c in R.values()]; m.teras(-2.5,2.5,0,8,H,'mozaik',r,.6); m.canak(-1.7,.8,H,.45,250); m.canak(1.2,1.0,H,.4,220); m.donel(1.4,6.5,[(.5,H),(.5,H+1.3),(0,H+1.5)],8,'boya','#e6e4dc'); m.yagmur(m.sag,.3,H)
    for i in range(3): m.boru(f.p(-2.3+.1*i,3.6,.12),f.p(-2.3+.1*i,H-.3,.12),.014,'boya','#22242a',3)
@yapi('bakkal',6,9)
def bakkal(m):
    H1=3.4; H=9.6; r='#9cc0c2'; R=dort_cephe(m,0,H,'siva',r,'#9fb0a8'); o=R['on']; f=m.on; y='#8c3a2a'
    k=dukkan(m,o,-2.7,2.7,2.75,'i_bakkal',cer=y,derin=1.8,kapi=.5,kg=1.15,taban=.45,bol=2,ust=.45); m.nok['kapi']=(round(k,2),-1.1,0); m.silme(f,-3,3,3.32,.16,.14,'#c8b89a'); m.tabela('BİZİM BAKKAL',f,0,3.04,5.2,.46,'kirmizi',kutu=.1,kr='#d8c8a0'); m.tente(f,-2.8,2.8,2.74,1.25,.38,'branda','#3f7a52')
    # basamaklı kasa tezgâhları
    M_=['domates','portakal','patlican','biber','marul','patates','karpuz','simit']; Rk=['mavi','yesil','kirmizi']; n=0
    for x0 in (-2.62,):
        for j in range(2):
            for i in range(3 if j==0 else 3): m.kasa(x0+.28+i*.54,-.95+j*.4,.32+j*.26,M_[n%7],Rk[(n*2)%3],rz=m.r.uniform(-3,3)); n+=1
        m.kutu(F(x0,-1.16,1,0),0,1.66,0,.31,-.44,0,'ahsap_gri'); m.kutu(F(x0,-.74,1,0),0,1.66,0,.57,-.42,0,'ahsap_gri')
    m.kasa(.98,-1.0,0,'karpuz','yesil',.55,.45,.3,5); m.kasa(.98,-.42,0,'patates','kirmizi',.52,.38,.26,-3); m.kasa(.98,-.42,.27,'marul','mavi',.52,.38,.24,4)
    m.nok['dondurma_dolabi']=(2.1,-.62,0)
    q=f.kay(.12,2.82-.0); m.kutu(f,2.72,3.0,0,3.2,0,.06,'boya','#c8b89a') ; m.kutu(f,-3.0,-2.72,0,3.2,0,.06,'boya','#c8b89a'); m.dk(f,1.5,2.62,1.05,1.75,.09,'gazete'); m.kutu(f,1.46,2.66,1.0,1.8,.03,.085,'boya','#4a4c4a')       # gazete askısı
    [m.boru(f.p(-2.4+i*.32,2.36,.55),f.p(-2.4+i*.32,1.98-.05*(i%3),.55),.05,'boya',c,5,.03,True) for i,c in enumerate(('#c83a2a','#d8a82a','#3a7ac0','#e86a9a','#d8a82a'))]                         # asılı toplar/sucuk
    # tüp gazlar
    [ (m.donel(-3.0+.0+x,-.35,[(.0,.02),(.15,.02),(.16,.1),(.16,.42),(.07,.54),(.07,.62),(0,.62)],8,'boya',c)) for x,c in ((5.75,'#3a6ab0'),)]
    # cumba: iki kat ahşap doğramalı
    a,s,g=cumba(m,-1.7,1.7,3.75,8.9,.75,'siva','#a5c2c0',trim='#e8dfca',dirsek=3,db=.36)
    for z,p in ((4.55,('p_ahsap_tul','p_ahsap_kadife','p_ahsap_tul')),(7.1,('p_ahsap_yesil','p_ahsap_tul','p_ahsap_yesil'))):
        [a.pen(u,z,.82,1.5,q_,sove='#e8dfca',sg=.08) for u,q_ in zip((-1.1,0,1.1),p)]; s.pen(.38,z,.42,1.5,p[1]); g.pen(.38,z,.42,1.5,p[1])
    for u in (-2.35,2.35): o.pen(u,4.55,.75,1.45,'p_kahve_tul',sove='#e8dfca',sg=.08); o.pen(u,7.1,.75,1.45,'p_ahsap_bos',sove='#e8dfca',sg=.08)
    m.kutu(a.f,-1.75,1.75,6.35,6.55,0,.07,'boya','#e8dfca'); m.kutu(a.f,-1.85,1.85,8.9,9.05,-.8,.12,'boya','#e8dfca',atla=''); m.yuz([a.f.p(-1.9,9.05,.15),a.f.p(1.9,9.05,.15),f.p(1.9,9.45,0),f.p(-1.9,9.45,0)],'kiremit')
    m.camasir((-1.7,-1.05,6.9),(1.7,-1.05,6.9),.08,6); [m.boru((x,-.75,6.75),(x,-1.1,6.9),.015,'boya','#5a5c5a',3) for x in (-1.7,1.7)]; m.klima(f,2.35,3.72); arka_pencere(m,R,[.2,3.6,6.6]); [c.bitir() for c in (*R.values(),a,s,g)]; m.cati(-3,3,0,9,H,2.1,'siva','#9fb0a8',.35); m.baca(-1.6,5.8,H+1.2,H+2.8,.45); m.canak(1.6,2.6,H+1.15,.4,230); m.yagmur(f,-2.92+.1,9.4,3.5)
@yapi('berber',5,8)
def berber(m):
    H1=3.4; H=9.3; R=dort_cephe(m,0,H,'tugla','#e8d0c0','#e0ccc0'); o=R['on']; f=m.on; y='#9a2a26'
    k=dukkan(m,o,-2.15,2.15,2.7,'i_berber',cer=y,derin=1.6,kapi=0,kg=1.0,taban=.6,bol=2,ust=.42); m.nok['kapi']=(round(k,2),-.7,0)
    for u in (-2.33,2.33): m.kutu(f,u-.17,u+.17,0,3.0,0,.09,'boya','#efe8d8'); m.kutu(f,u-.2,u+.2,0,.4,0,.13,'boya','#7a2220'); m.kutu(f,u-.2,u+.2,2.9,3.05,0,.14,'boya','#efe8d8')
    m.silme(f,-2.5,2.5,3.28,.18,.2,'#efe8d8'); m.tabela('MAKAS NURİ ERKEK BERBERİ',f,0,3.0-.0,4.3,.46,'beyaz',kutu=.1,kr='#9a2a26')
    # berber direği: camlı silindir, iki ucu pirinç
    x,y_=2.33,-.32; bb=B['berber_serit']; X,Y,w,h=bb['k']; S=bb['s']; n=8
    for i in range(n):
        a0,a1=2*math.pi*i/n,2*math.pi*(i+1)/n; P=[V((x+.12*math.cos(a),y_+.12*math.sin(a),z)) for a,z in ((a0,1.35),(a1,1.35),(a1,2.35),(a0,2.35))]; m.ham(P,[((X+1+(w-2)*u)/S,1-(Y+h*(1-v))/S) for u,v in ((i/n,.02),((i+1)/n,.02),((i+1)/n,.98),(i/n,.98))],'ozl_atlas',W,True)
    [m.donel(x,y_,p,8,'boya','#d8d8d4') for p in ([(0,1.18),(.08,1.2),(.15,1.3),(.15,1.36)],[(.15,2.34),(.15,2.4),(.08,2.5),(0,2.55)])]; [m.boru((x,-.05,z),(x,y_,z),.03,'boya','#8a8c8a',4) for z in (1.27,2.44)]
    m.bayrak_tabela('BERBER',f,-2.2,4.25,.8,.55,'kirmizi'); m.dk(f,.95,1.75,.85,1.45,.0,'afisler') if 0 else None
    # üst katlar: kemerli pencereler + taş söve; ortada fransız balkon
    for z,ps in ((4.35,('p_giyotin','p_balkon','p_giyotin2')),(7.05,('p_ahsap_tul','p_ahsap_tul','p_ahsap_kadife'))):
        for u,p in zip((-1.6,0,1.6),ps):
            if p=='p_balkon': o.pen(u,3.75,1.0,2.3,p,sove='#efe8d8',yay=.3,denizlik=False,kilit=True); m.kutu(f,-.72,.72,3.6,3.72,0,.5,'boya','#efe8d8'); m.korkuluk(f,-.66,.66,3.72,.45,gobek=True,ara=.13)
            else: o.pen(u,z,.95,1.7,p,sove='#efe8d8',yay=.3,kilit=True)
    m.kutu(f,-2.5,2.5,6.4,6.58,0,.08,'boya','#efe8d8'); m.silme(f,-2.5,2.5,H-.3,.3,.28,'#efe8d8'); [m.kutu(f,u-.06,u+.06,H-.5,H-.28,0,.2,'boya','#efe8d8') for u in [-2.3+i*.46 for i in range(11)]]
    m.klima(f,-.85,6.62,False); arka_pencere(m,R,[.2,3.6,6.5]); [c.bitir() for c in R.values()]; m.cati(-2.5,2.5,0,8,H+.05,1.8,'tugla','#e0ccc0',.2); m.baca(1.3,5,H+.9,H+2.5,.45); m.canak(-1.4,2,H+.9,.4,240); m.yagmur(m.sag,.25,H)
    m.saksi(-1.0+.0,-.35,0,.2,.34); 
@yapi('emlakci',5,8)
def emlak(m):
    H1=3.4; H=9.9; r='#cf7556'; R=dort_cephe(m,0,H,'ahsap',r,'#b58c74'); o=R['on']; f=m.on; y='#e9dcc0'
    k=dukkan(m,o,-2.2,2.2,2.72,'i_emlak',cer='#4a2f22',derin=1.6,kapi=1,kg=1.0,taban=.5,bol=2,zem='ahsap_sari',ust=0); m.nok['kapi']=(round(k,2),-.7,0)
    m.dk(f,-2.08,-.62,.72,2.18,-.015,'ilanlar'); m.kutu(f,-2.1,-.6,.70,2.2,-.05,-.02,'boya','#5a4632',atla='o'); m.dk(f,-.5,.0+.35,1.3,2.1,-.02,'ilanlar')
    for u in (-2.35,2.35): m.kutu(f,u-.15,u+.15,0,H-.3,0,.1,'boya',y)
    m.kutu(f,-2.5,2.5,2.78,3.42,0,.12,'boya','#4a2f22'); m.silme(f,-2.5,2.5,3.42,.16,.2,y); m.tabela('KESİN DÖNÜŞ EMLAK',f,0,3.08,4.2,.5,'sari',d=.12,kutu=.05,kr='#2a201a')
    a,s,g=cumba(m,-1.75,1.75,3.8,9.55,.85,'ahsap','#d88064',trim=y,dirsek=3,db=.3)
    for z in (4.65,7.35):
        [a.pen(u,z,.86,1.75,p,sove=y,sg=.09,denizlik=True) for u,p in zip((-1.12,0,1.12),('p_giyotin','p_ahsap_tul','p_giyotin') if z<5 else ('p_ahsap_tul','p_giyotin','p_ahsap_kadife'))]; s.pen(.43,z,.46,1.75,'p_giyotin',sove=y,sg=.05); g.pen(.43,z,.46,1.75,'p_giyotin',sove=y,sg=.05)
    for u in (-1.75,1.75): m.kutu(a.f,u-.09,u+.09,3.8,9.5,-.05,.05,'boya',y,atla='ut')
    m.kutu(a.f,-1.8,1.8,6.62,6.85,0,.08,'boya',y); m.kutu(a.f,-2.0,2.0,9.5,9.68,-.9,.22,'boya',y,atla=''); [m.kutu(a.f,u-.05,u+.05,9.3,9.5,0,.16,'boya',y) for u in (-1.5,-.9,-.3,.3,.9,1.5)]
    # kafesli panjurlar
    for z in (4.65,7.35):
        for u in (-1.12-.49,1.12+.49): m.kutu(a.f,u-.0-.17,u+.17,z,z+1.75,.05,.09,'kepenk','#5d7a62') if 0 else None
    arka_pencere(m,R,[.2,3.6,6.7],reg=('p_ahsap_tul','p_giyotin','p_ahsap_bos')); [c.bitir() for c in (*R.values(),a,s,g)]
    P=[(-1.95,-1.05,9.68),(1.95,-1.05,9.68),(1.95,0,9.75),(-1.95,0,9.75)]; m.yuz(P,'kursun'); m.cati(-2.5,2.5,0,8,H,1.9,'ahsap','#b58c74',.4); m.baca(-1.2,5.6,H+1,H+2.6,.45); m.yagmur(m.sol,-.25,H); m.klima(m.sag,1.2,3.9); m.egri([f.p(-2.35,7.9,.1),f.p(-2.35,7.9,.8)],.02,'boya','#3a3c3a',4)
    m.saksi(1.0-.9+.45,-.32,0,.19,.32)
@yapi('lokanta',9,10)
def lokanta(m):
    H1=3.9; H=10.6; r='#d88a64'; y='#f4ead6'; R=dort_cephe(m,0,H,'siva',r,'#c08466'); o=R['on']; f=m.on
    for u in (-4.3,4.3,): m.kutu(f,u-.2,u+.2,0,3.2,0,.12,'mermer','#d8cbb4')
    k=dukkan(m,o,-4.1,4.1,3.0,'i_lokanta',cer='#7a2a1e',derin=1.9,kapi=.72,kg=1.3,taban=.5,bol=3,ust=.5); m.nok['kapi']=(round(k,2),-.7,0)
    # camekân önü yemek vitrini: cam arkasında eğik tepsiler
    a,b=-3.95,k-.75; q=[f.p(a,1.02,-.12),f.p(b,1.02,-.12),f.p(b,1.24,-.75),f.p(a,1.24,-.75)]; w=(b-a)/2; [m.yuz([q[0].lerp(q[1],i/2),q[0].lerp(q[1],(i+1)/2),q[3].lerp(q[2],(i+1)/2),q[3].lerp(q[2],i/2)],'vitrin_yemek') for i in (0,1)]; m.kutu(f,a,b,.1,1.02,-.78,-.1,'boya','#c4c8c8'); [m.kutu(f,a+(b-a)*i/6-.02,a+(b-a)*i/6+.02,2.3,2.34,-.4,-.36,'lamba',atla='') for i in range(1,6)]; m.kutu(f,a,b,2.28,2.36,-.45,-.32,'lamba',atla='')
    m.silme(f,-4.5,4.5,3.72,.24,.26,y); m.tabela('DOYMADAN KALKMA LOKANTASI',f,0,3.38,7.0,.58,'bordo',kutu=.12,kr='#c9a23c'); m.tente(f,-4.05,k-.75,2.98,1.0,.4,'branda','#8a2a22')
    m.kutu(f,k+.9,4.0,.95,1.75,-.06,.07,'boya','#6a4224') if 0 else None; x=3.45; [m.boru((x+d,-.95+e,0),(x+d*.7,-.95+.12,1.25),.025,'ahsap_sari',W,4) for d,e in ((-.42,0),(.42,0),(0,.45))]; m.yuz([(x-.45,-.99,.42),(x+.45,-.99,.42),(x+.45,-.86,1.1),(x-.45,-.86,1.1)],'menu_tahta',cift=False); m.yuz([(x+.45,-.96,.42),(x-.45,-.96,.42),(x-.45,-.83,1.1),(x+.45,-.83,1.1)],'ahsap_koyu')
    # üst: pilastrlı, alçı bezemeli 2 kat, ortada uzun balkon
    for u in (-4.3,-1.55,1.55,4.3): m.kutu(f,u-.2,u+.2,3.98,H-.5,0,.1,'boya',y,atla='aut'); m.kutu(f,u-.27,u+.27,H-.75,H-.5,0,.17,'boya',y); m.kutu(f,u-.26,u+.26,3.98,4.3,0,.15,'boya',y)
    for z,yy in ((4.75,0),(7.75,.4)):
        for u,p in ((-3.55,'p_giyotin'),(-2.3,'p_ahsap_tul'),(2.3,'p_pvc_tul'),(3.55,'p_giyotin')): o.pen(u,z,.95,1.75,p,sove=y,yay=yy,kilit=True); 
    o.pen(-.72,4.0,.95,2.4,'p_balkon_ahsap',sove=y,denizlik=False); o.pen(.72,4.0,.95,2.4,'p_balkon_ahsap',sove=y,denizlik=False); [o.pen(u,7.75,.95,1.75,'p_giyotin',sove=y,yay=.4,kilit=True) for u in (-.72,.72)]
    m.kutu(f,-1.5,1.5,3.86,4.0,0,1.0,'boya',y); m.korkuluk(f,-1.45,1.45,4.0,.95,gobek=True,ara=.16); [m.saksi(x,-.72,4.0,.15,.26) for x in (-1.15,1.1)]; [m.kutu(f,u-.09,u+.09,3.7,3.86,0,.7,'boya',y) for u in (-1.2,1.2)]
    m.dk(f,-4.5,4.5,7.0,7.4,.05,'bezeme',y); m.kutu(f,-4.5,4.5,6.94,7.0,0,.1,'boya',y); m.kutu(f,-4.5,4.5,7.4,7.46,0,.1,'boya',y); m.silme(f,-4.5,4.5,H-.45,.4,.36,y)
    m.klima(f,3.0,6.3,False) if 0 else m.klima(m.sag,1.4,4.3); m.klima(m.sag,2.7,4.3); m.egri([m.sag.p(6,2.7,0),m.sag.p(6,2.7,.4),m.sag.p(6,H+1.9,.4)],.2,'boya','#b4b8b8',7); m.donel(m.g/2+.4,6,[(.34,H+1.95),(0,H+2.25)],7,'boya','#9a9e9e'); [m.kutu(m.sag,5.75,6.25,z,z+.07,0,.62,'boya','#5a5c5a') for z in (4,7,10)]
    R['arka'].kapi(-2.8,1.0,2.1,'kapi_sac'); arka_pencere(m,R,[.2,3.9,7.0]); [c.bitir() for c in R.values()]; m.teras(-4.5,4.5,0,10,H,'siva',r,.55); [m.kutu(f,u-.2,u+.2,H+.6,H+.95,-.3,.05,'boya',y,atla='t') for u in (-4.25,-1.55,1.55,4.25)]; m.canak(-3.2,2,H,.45,240); m.canak(2.8,3,H,.42,225); m.kutu(F(0,5,1,0),-1.2,1.2,H,H+2.2,-2.6,0,'siva','#c08466',atla='t',ust='beton_k'); m.yagmur(m.sol,-.3,H)
@yapi('kuyumcu',5,8)
def kuyumcu(m):
    H1=3.7; H=12.9; r='#ecdcb8'; y='#fbf4e2'; R=dort_cephe(m,0,H,'siva',r,'#d9c9a8'); o=R['on']; f=m.on; s='#1e1a1c'
    k=dukkan(m,o,-2.1,2.1,2.7,'i_kuyumcu',cer='#c49a3a',derin=1.3,kapi=1,kg=.95,taban=.7,bol=2,zem='mermer',duv='#6a1a24',ust=0,creg='boya'); m.nok['kapi']=(round(k,2),-.7,0)
    b=k-.52; m.kutu(f,-2.03,b,.1,.92,-.75,-.1,'boya','#5c1420'); [m.yuz([f.p(-2.03+(b+2.03)*i/3,.93,-.12),f.p(-2.03+(b+2.03)*(i+1)/3,.93,-.12),f.p(-2.03+(b+2.03)*(i+1)/3,1.25,-.75),f.p(-2.03+(b+2.03)*i/3,1.25,-.75)],'altin_tepsi') for i in range(3)]; m.kutu(f,-2.03,b,2.5,2.58,-.3,-.18,'lamba',atla='')
    [m.kutu(f,u-.05,u+.05,1.0,1.0,0,0,'boya') for u in ()]
    for u in (-2.3,2.3): m.kutu(f,u-.2,u+.2,0,3.55,0,.1,'mermer','#3a3436'); m.kutu(f,u-.23,u+.23,0,.3,0,.14,'pirinc'); m.kutu(f,u-.23,u+.23,2.62,2.74,0,.14,'pirinc'); m.kutu(f,u-.07,u+.07,1.75,2.05,.1,.24,'lamba',atla='')
    m.kutu(f,-2.1,2.1,2.7,3.55,0,.06,'mermer','#3a3436'); m.tabela('SON KURUŞ KUYUMCULUK',f,0,3.12,3.95,.62,'siyah',d=.06,kutu=.1,kr='#c49a3a'); m.silme(f,-2.5,2.5,3.6,.26,.3,y)
    K=[3.9,6.9,9.9]
    for i,z in enumerate(K):
        yy=(.0,.35,.45)[i]; o.pen(0,z+.05,1.25,2.35,('p_balkon_ahsap','p_balkon_ahsap','p_giyotin2')[i],sove=y,yay=yy,denizlik=False,kilit=True); [o.pen(u,z+.75,.85,1.65,('p_giyotin','p_giyotin2','p_ahsap_tul')[i],sove=y,yay=yy*.8,kilit=True) for u in (-1.6,1.6)]
        m.kutu(f,-1.0,1.0,z-.1,z+.04,0,.75,'boya',y); m.korkuluk(f,-.95,.95,z+.04,.7,gobek=True,ara=.15); [m.kutu(f,u-.08,u+.08,z-.28,z-.1,0,.5,'boya',y) for u in (-.75,.75)]
        if i<2: m.dk(f,-2.5,2.5,z+2.62,z+2.9,.04,'bezeme',y); m.kutu(f,-2.5,2.5,z+2.9,z+2.99,0,.12,'boya',y)
        for u in (-1.6,1.6): m.dk(f,u-.3,u+.3,z+.2,z+.5,.03,'bezeme',y)
    for u in (-2.35,2.35): m.kutu(f,u-.15,u+.15,3.86,H-.4,0,.08,'boya',y,atla='aut')
    m.silme(f,-2.5,2.5,H-.42,.42,.42,y); arka_pencere(m,R,[.2]+K); [c.bitir() for c in R.values()]; m.teras(-2.5,2.5,0,8,H,'siva',r,.5); 
    P=[(-1.1,H+.58),(1.1,H+.58),(1.1,H+.9),(.55,H+1.35),(0,H+1.5),(-.55,H+1.35),(-1.1,H+.9)]; L=[f.p(a,b,.06) for a,b in P]; m.yuz(L,'boya',y); m.yuz([p+V((0,.25,0)) for p in L][::-1],'boya',y); [m.yuz([L[i],L[i]+V((0,.25,0)),L[(i+1)%7]+V((0,.25,0)),L[(i+1)%7]],'boya',y) for i in range(1,7)]; m.dk(f,-.45,.45,H+.7,H+1.2,.075,'okul_levha') if 0 else m.dk(f,-.8,.8,H+.68,H+1.02,.075,'bezeme',y)
    m.canak(1.4,2.2,H,.42,240); m.canak(-1.4,3,H,.4,220); m.yagmur(m.sag,.3,H); m.klima(m.sag,1.3,4.3)
@yapi('oto_yikama',14,10)
def yikama(m):
    f=m.on; H=4.3; mv='#2b6cae'; m.yuz([(-7,0,.06),(7,0,.06),(7,10,.06),(-7,10,.06)],'beton','#d4d0c6'); m.kutu(f,-7,7,0,.06,-.1,0,'beton_k')
    for x in (-3.1,3.1): m.kutu(F(x,2.2,1,0),-.12,.12,.062,.07,-5,0,'oluklu','#5a5c5c',atla='a')             # ızgaralı gider
    a=C(m,F(-7,9.7,1,0),0,14,.06,3.9,'beton','#d8d2c4'); a.bitir(); b=C(m,m.arka,-7,7,0,3.9,'beton','#b8b2a6'); b.bitir(); m.kutu(F(-7,9.7,1,0),0,14,3.9,4.0,-.35,.05,'beton_k',atla='')
    m.dk(F(-7,9.7,1,0),3.4,14,1.0,1.9,.02,'boya',mv); m.dk(F(-7,9.7,1,0),3.4,14,1.95,2.05,.02,'boya','#e8c22c')
    sf=F(-7,9.7,0,-1); s=C(m,F(-7,10,0,-1),0,6,0,3.9,'beton','#c8c2b4'); s.bitir(); s2=C(m,F(-6.8,4,0,1),0,5.7,.06,3.9,'beton','#d0cabc'); s2.bitir(); m.kutu(F(-7,4,1,0),0,.2,0,4,-.01,.0,'beton_k')
    # büro: PVC camlı kulübe
    q=F(-6.8,6.6,1,0); c=C(m,q,0,3.2,.06,3.0,'boya','#e6dfcc'); c.kapi(2.55,.9,2.1,'kapi_celik',z=.06,derin=.08); c.pen(1.1,1.0,1.7,1.3,'p_pvc_uclu'); c.bitir(); g=C(m,F(-3.6,6.6,0,1),0,3.1,.06,3.0,'boya','#dcd4c0'); g.pen(1.5,1.1,1.3,1.2,'p_pvc_stor'); g.bitir(); m.kutu(F(-6.8,6.5,1,0),0,3.3,3.0,3.12,-3.2,.15,'beton_k',atla='a'); m.nok['kapi']=(-4.25,5.9,.06)
    m.tabela('YIKAMA-YAĞLAMA',q,1.6,2.66,2.4,.4,'sari',kutu=.04)
    # taşıyıcı: 3+3 çelik dikme, makas, oluklu sac çatı
    for x in (-6.7,0,6.7):
        for y in (.5,): m.kutu(F(x,y,1,0),-.11,.11,.06,H,-.22,0,'boya',mv,atla='tu'); m.kutu(F(x,y,1,0),-.2,.2,.06,.2,-.3,.08,'beton_k'); m.kutu(F(x,y,1,0),-.13,.13,.5,1.1,-.24,.02,'taksi_seridi',atla='aut')
        A,Z=(x,.2,H+.0),(x,9.9,H+.9-.4); m.boru((x,.2,H+.05),(x,9.9,4.05),.07,'boya',mv,4); m.boru((x,.2,H+.55),(x,9.9,4.5),.06,'boya',mv,4); n=9; [m.boru((x,.2+9.7*i/n,H+.05-.25*i/n),(x,.2+9.7*(i+1)/n,H+.55-.5*(i+1)/n if i%2==0 else H+.05),.03,'boya',mv,3) for i in range(0,n,1)]
    P=[(-7.2,-.5,H+.72),(7.2,-.5,H+.72),(7.2,10.1,4.6),(-7.2,10.1,4.6)]; m.yuz(P,'oluklu','#d2d6d6'); m.yuz([(p[0],p[1],p[2]-.05) for p in (P[1],P[0],P[3],P[2])],'oluklu','#a8acac'); [m.boru((-7.1,y,H+.62-.105*y*.4),(7.1,y,H+.62-.105*y*.4),.05,'boya','#8a8e90',4) for y in (.4,3.4,6.6,9.6)]
    m.kutu(F(0,-.5,1,0),-7.2,7.2,H+.05,H+1.05,-.06,.06,'boya',mv,atla=''); m.tabela('PIRIL OTO YIKAMA',F(0,-.5,1,0),-.6,H+.55,9.0,.78,'mavi',d=.06,kutu=.05,kr='#e8c22c'); m.kutu(F(0,-.5,1,0),-7.2,7.2,H-.02,H+.05,-.02,.08,'beyaz_isik',atla='')
    # donanım: basınçlı yıkama, hortumlar, fıçılar, lastikler, süpürge
    w=F(-7,9.7,1,0); m.dk(w,4.2,6.0,2.2,3.4,.03,'fiyat_yikama'); m.kutu(F(-1.2,9.1,1,0),0,.9,.06,.95,-.5,0,'boya','#d8a020',atla=''); m.kutu(F(-1.2,9.1,1,0),.1,.8,.95,1.15,-.4,-.1,'boya','#2a2c2e'); [m.donel(-1.05+.6*i,9.05,[(0,.06),(.14,.06),(.14,.34),(0,.34)],6,'boya','#22242a') for i in (0,1)]
    for x in (1.6,5.2):
        m.kutu(w,x+7-.2,x+7+.2,2.0,2.5,0,.15,'boya','#c03020'); [m.donel_yan(w,x+7,2.2,.36-.05*i,.03,.16+.07*i) for i in range(3)]; m.egri([w.p(x+7,1.9,.2),w.p(x+7.1,1.0,.25),w.p(x+7.25,.35,.4),w.p(x+7.1,.12,1.0),w.p(x+6.4,.1,1.6),w.p(x+5.6,.1,1.5)],.028,'boya','#c03020',5)
    for x,c_ in ((2.9,'#2c6cb0'),(3.55,'#c8b8a0'),(3.2,'#a03828')): m.donel(x,9.25-(.55 if x==3.2 else 0),[(.27,.06),(.29,.1),(.29,.3),(.31,.33),(.29,.36),(.29,.62),(.31,.65),(.29,.68),(.29,.92),(0,.92)],9,'boya',c_)
    for i in range(4): m.donel(6.3,8.9,[(.2,.06+.2*i),(.32,.07+.2*i),(.34,.16+.2*i),(.32,.25+.2*i),(.2,.26+.2*i)],10,'boya','#2a2a2c')
    [m.saksi(x,.0+.25,.06,.24,.4,renk='#7a7e80') for x in (-5.8,6.0)]; m.kutu(F(4.4,9.55,1,0),0,.9,.9,1.6,-.2,.0,'boya','#e8e4d8') if 0 else None
    L=[V((-7,-.55,H-.05)),V((0,-.55,H-.05)),V((7,-.55,H-.05))]
    for i in range(24): u=-6.9+i*.6; c_=('#c8282a','#e8c22c','#2c6cb0','#f0ece0')[i%4]; m.yuz([(u,-.6,H-.05),(u+.2,-.6,H-.42),(u+.4,-.6,H-.05)],'branda',c_,cift=True)
    m.nok.update(arac_1=(-3.1+.0,4.3,.06),arac_2=(3.1,4.6,.06))
def _dy(s,f,u,z,r,k,d,renk='#c03020',n=10):
    P=[(u+r*math.cos(2*math.pi*i/n),z+r*math.sin(2*math.pi*i/n)) for i in range(n+1)]; s.egri([f.p(a,b,d) for a,b in P],k,'boya',renk,4)
M.donel_yan=_dy
@yapi('dugun_salonu',20,16)
def dugun(m):
    H=8.2; r='#f3e9dc'; al='#e0b45a'; R=dort_cephe(m,0,H,'boya',r,'#dcc8ba'); o=R['on']; f=m.on; yz=.75
    # ana giriş: geniş açık lobi, kırmızı halılı merdiven
    m.yuz([(-10,0,0),(10,0,0),(10,.02,0)],'boya'); o.delik(-3.2,3.2,yz,4.3,1.1,.5,al,10); d=-2.6
    m.dk(f,-3.2,3.2,yz,4.3,d,'i_dugun'); m.yuz([f.p(-3.2,yz,0),f.p(3.2,yz,0),f.p(3.2,yz,d),f.p(-3.2,yz,d)],'mermer'); [m.yuz(q,'boya','#8a2f48') for q in ([f.p(-3.2,yz,-.5),f.p(-3.2,yz,d),f.p(-3.2,4.3,d),f.p(-3.2,4.3,-.5)],[f.p(3.2,yz,d),f.p(3.2,yz,-.5),f.p(3.2,4.3,-.5),f.p(3.2,4.3,d)])]; m.yuz([f.p(-3.2,4.3,d),f.p(3.2,4.3,d),f.p(3.2,4.3,-.5),f.p(-3.2,4.3,-.5)],'boya','#f0dcc0')
    n=5
    for i in range(n): m.kutu(f,-4.2,4.2,yz*i/n,yz*(i+1)/n,0,(n-i)*.32,'mermer','#e2dace',atla='at'); m.kutu(f,-1.1,1.1,yz*i/n+.0,yz*(i+1)/n+.012,0,(n-i)*.32+.012,'boya','#a81a26',atla='at')
    m.yuz([f.p(-1.1,yz+.012,0),f.p(1.1,yz+.012,0),f.p(1.1,yz+.012,d),f.p(-1.1,yz+.012,d)],'boya','#a81a26'); m.nok['kapi']=(0,-2.2,0)
    # sütunlar: yivli gövde, altın başlık; giriş saçağı (alınlık)
    for u in (-3.9,-2.75-.0,3.9,2.75): 
        if abs(u)<3: continue
    for u in (-4.0,4.0,-2.2,2.2):
        y=-1.25 if abs(u)>3 else -1.25; x=u; m.kutu(F(x,y-.32,1,0),-.32,.32,.0,yz+.25,-.64,0,'mermer','#efe6d6',atla='t'); n=12; pr=[(.24,yz+.25),(.27,yz+.32),(.22,yz+.4),(.2,4.55),(.26,4.62)]; m.donel(x,y,pr,n,'boya','#f6efe2',yum=True); m.donel(x,y,[(.24,4.6),(.34,4.86),(.34,4.95)],8,'pirinc',W,yum=False)
    g=F(0,-1.7,1,0); m.kutu(g,-4.6,4.6,4.95,5.5,-1.7,0,'boya','#f6efe2',atla='a'); m.dk(g,-4.6,4.6,5.02,5.42,.01,'bezeme',al); T=[g.p(-4.8,5.5,.1),g.p(4.8,5.5,.1),g.p(0,7.2,.1)]; m.yuz(T,'boya','#fbf3e4'); m.yuz([T[0],T[2],T[2]+V((0,1.8,0)),T[0]+V((0,1.8,0))],'kursun',cift=True); m.yuz([T[2],T[1],T[1]+V((0,1.8,0)),T[2]+V((0,1.8,0))],'kursun',cift=True)
    for a,b in ((T[0],T[1]),(T[1],T[2]),(T[2],T[0])): m.boru(a+V((0,-.05,0)),b+V((0,-.05,0)),.09,'pirinc',W,4); m.boru(a+V((0,-.16,.0)),b+V((0,-.16,0)),.035,'neon_pembe',W,4)
    K=[(0.95*16*math.sin(t)**3/17,(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))/17*.95) for t in [2*math.pi*i/14 for i in range(15)]]; [m.egri([g.p(sx+a*.52,6.02+b*.52,.2) for a,b in K],.03,'neon_kirmizi',W,4) for sx in (-.28,.28)]
    # aynalı cam kuleleri iki yanda
    for x0,x1 in ((-9.6,-5.0),(5.0,9.6)):
        o.D.append((x0,x1,.9,6.9)); nx,nz=4,4; w,h=(x1-x0)/nx,1.5
        for i in range(nx):
            for j in range(nz): e=.05*((i+j)%2); m.dk(f,x0+w*i,x0+w*(i+1),.9+h*j,.9+h*(j+1),-.08+e,'ayna_cam',tuple(m.r.uniform(.88,1.0) for _ in range(1))*3)
        m.kutu(f,x0-.12,x1+.12,.78,.92,0,.16,'pirinc'); m.kutu(f,x0-.12,x1+.12,6.88,7.02,0,.16,'pirinc'); [m.kutu(f,u-.09,u+.09,.9,6.9,0,.14,'pirinc',atla='aut') for u in (x0,x1)]; [m.boru(f.p(u,1,.2),f.p(u,6.8,.2),.035,'neon_mavi',W,4) for u in (x0-.0,x1)]
        for i in range(3): u=x0+w*(i+1); m.boru(f.p(u,.95,.02),f.p(u,6.85,.02),.045,'pirinc',W,4)
        c=(x0+x1)/2; m.kutu(f,x0,x1,0,.78,0,.12,'mermer','#d8cbb8')
    for u in (-9.85,9.85,-4.75,4.75): m.kutu(f,u-.15,u+.15,0,H,0,.2,'boya','#fbf3e4',atla='aut'); m.kutu(f,u-.22,u+.22,H-.55,H-.3,0,.28,'pirinc')
    m.dk(f,-10,10,7.2,7.7,.05,'bezeme',al); m.silme(f,-10,10,H-.4,.42,.4,'#fbf3e4')
    # ortadan yükselen tabela panosu + neon çerçeve
    m.kutu(f,-6.2,6.2,H,H+2.0,-.4,.1,'boya','#6a1430',atla='t'); m.tabela('ŞATAFAT DÜĞÜN SALONU',f,0,H+1.0,11.4,1.5,'bordo',d=.1,kutu=.12,kr='#e0b45a'); q=[f.p(-6.2,H+.03,.3),f.p(6.2,H+.03,.3),f.p(6.2,H+2.0,.3),f.p(-6.2,H+2.0,.3)]; [m.boru(q[i],q[(i+1)%4],.045,'neon_sari',W,4) for i in range(4)]
    [m.boru((x,.5,H+.1),(x,.5,H+3.2),.03,'boya','#c8c8c4',4) for x in (-8.4,8.4)]; [m.yuz([(x,.5,H+2.3),(x+1.25,.45,H+2.25),(x+1.25,.45,H+3.08),(x,.5,H+3.15)],'bayrak',W,cift=True) for x,c_ in ((-8.4,'#c8202c'),(8.4,'#c8202c'))]
    m.dk(m.sag,2.5,5.0,1.0,2.9,.02,'afisler'); R['sag'].kapi(9,1.8,2.3,'kapi_sac',z=.1); [R['sag'].pen(u,5.0,1.6,1.4,'p_pvc_stor') for u in (4,8,12)]; [R['sol'].pen(-u,5.0,1.6,1.4,'p_pvc_tul') for u in (3,7,11,14)]; R['arka'].kapi(5,1.6,2.3,'kapi_sac',z=.1); [R['arka'].pen(u,5.2,1.5,1.2,'p_pvc_stor') for u in (-7,-3,1,7)]; [c.bitir() for c in R.values()]; [m.klima(m.sag,u,3.4) for u in (6.4,7.6,12.5)]; m.teras(-10,10,0,16,H,'boya',r,.4); [m.kutu(F(x,9,1,0),0,2.4,H,H+1.1,-1.3,0,'oluklu','#c8cccc',atla='t') for x in (-6,2.5)]
@yapi('insaat',12,12)
def insaat(m):
    h=3.1; X=(-5.6,-1.9,1.9,5.6); Y=(.5,4.2,8.0,11.6); b='#d2ccbe'; r=m.r
    m.yuz([(-6,0,.05),(6,0,.05),(6,12,.05),(-6,12,.05)],'beton_k','#b9ad98')
    for k in range(4):
        z=.05+k*h
        if k: 
            m.kutu(F(0,.2,1,0),-5.95,5.95,z-.28,z,-11.7,.0,'beton',b,atla='') if k<3 else m.kutu(F(0,.2,1,0),-5.95,2.1,z-.28,z,-11.7,.0,'beton',b,atla='')
            [m.kutu(F(0,y-.15,1,0),-5.9,5.9 if k<3 else 2.05,z-.5,z-.28,-.3,0,'beton',b,atla='u') for y in Y]
        if k<3:
            for i,x in enumerate(X):
                for y in Y: 
                    if k==2 and i==3: hh=1.2
                    else: hh=h-.28
                    m.kutu(F(x,y-.18,1,0),-.18,.18,z,z+hh,-.36,0,'beton',b,atla='t'+('' if hh<2 else 'u'))
                    if hh<2 or (k==2 and i==3): [m.boru((x+a,y+c,z+hh-.1),(x+a+r.uniform(-.05,.05),y+c,z+hh+r.uniform(.7,1.1)),.014,'pasli',W,3) for a in (-.11,.11) for c in (-.11,.11)]
        else:
            for x in X[:3]:
                for y in Y: [m.boru((x+a,y+c,z-.05),(x+a*1.4+r.uniform(-.08,.08),y+c*1.3,z+r.uniform(.8,1.2)),.014,'pasli',W,3) for a in (-.1,.1) for c in (-.1,.1)]
    # delikli tuğla dolgu duvarlar (yarım kalmış)
    z=.05; q=F(0,.45,1,0); s=F(5.7,0,0,1); t=F(-5.7,0,0,-1); T='#efe6da'
    c=C(m,q,-5.42,-2.08,z,z+h-.5,'tuglaci',T); c.delik(-4.4,-3.0,z+.95,z+2.2); c.bitir(); m.yuz([q.p(-2.08,z,-.18),q.p(-5.42,z,-.18),q.p(-5.42,z+h-.5,-.18),q.p(-2.08,z+h-.5,-.18)],'tuglaci',T) if 0 else None
    def orme(f,u0,u1,z0,boy):                                      # basamaklı yarım duvar
        n=len(boy); w=(u1-u0)/n
        for i,bh in enumerate(boy): m.kutu(f,u0+w*i,u0+w*(i+1),z0,z0+bh,-.19,0,'tuglaci',T,atla='t')
    orme(q,2.08,5.42,z,(2.6,1.9,1.1,.5)); orme(s,.7,4.0,z,(2.6,2.6,2.6)); orme(s,4.4,7.8,z,(2.6,2.2,1.5,.7)); orme(q,-1.72,1.72,z+h,(2.6,2.6,1.6)); orme(q,-5.42,-2.08,z+h,(2.6,2.6,2.6,2.6)); orme(t,-7.8,-4.4,z,(1.2,2.0,2.6)); orme(t,-4.0,-.7,z+h,(2.6,2.6)); orme(F(0,11.8,-1,0),-5.4,-2.1,z,(2.6,2.6)); orme(F(0,11.8,-1,0),2.1,5.4,z+h,(1.4,2.6)); orme(s,8.2,11.4,z+h,(1.0,1.9,2.6))
    # merdiven
    for k in range(2):
        for i in range(10): y=5+i*.29; zz=.05+k*h+h*i/10; m.kutu(F(.0,y,1,0),-1.5,1.5-.1,zz,zz+h/10,-.29,0,'beton_k',atla='at')
        m.yuz([(1.4,5,.05+k*h-.0),(-1.5,5,.05+k*h),(-1.5,7.9,.05+k*h+h),(1.4,7.9,.05+k*h+h)],'beton_k','#a89f90')
    # ahşap dikmeler (kalıp payandası), iskele, branda, el arabası, malzeme
    for x in (2.6,3.4,4.2,5.0):
        for y in (1.6,3.0): m.boru((x,y,.05+h),(x+r.uniform(-.08,.08),y,2*h-.45),.05,'ahsap_sari',W,4)
    for x in (-5.7,-3.7,-1.7,.3): [m.boru((x,y,.02),(x,y,8.2),.028,'boya','#c8882a',4) for y in (-.95,-.15)]; [m.boru((x,-1.05,zz),(x,0,zz),.025,'boya','#c8882a',3) for zz in (2.0,4.4,6.8)]
    for zz in (2.0,4.4,6.8): [m.boru((-5.9,y,zz+d_),(.5,y,zz+d_),.025,'boya','#c8882a',3) for y,d_ in ((-.95,0),(-.95,.95),(-.15,0))]; m.kutu(F(0,-.98,1,0),-5.8,.4,zz+.03,zz+.08,-.8,0,'ahsap_gri',W,atla='')
    [m.boru((-5.7+2*i,-1.0,2.0 if i%2 else 4.4),(-3.7+2*i,-1.0,4.4 if i%2 else 2.0),.02,'boya','#c8882a',3) for i in range(3)]
    P=[V((-5.8,-1.06,4.6)),V((-1.8,-1.06,4.5)),V((-1.8,-1.02,7.7)),V((-5.8,-1.02,7.75))]; n=12; [m.yuz([P[0].lerp(P[1],i/n)+V((0,-.09*(i%2),0)),P[0].lerp(P[1],(i+1)/n)+V((0,-.09*((i+1)%2),0)),P[3].lerp(P[2],(i+1)/n)-V((0,0,.12*((i+1)%2))),P[3].lerp(P[2],i/n)-V((0,0,.12*(i%2)))],'branda','#7fb48c',cift=True) for i in range(n)]
    # tahta perde + levha, malzeme
    for i in range(16): u=1.0+i*.31; hh=1.9+r.uniform(-.1,.12); m.kutu(F(0,-.1,1,0),u,u+.29,.0,hh,-.03,0,'ahsap_gri' if i%4 else 'ahsap_sari',W,atla='t')
    m.kutu(F(0,-.13,1,0),2.2,3.7,.55,1.8,0,.03,'boya','#c8c8c0',atla='o'); m.dk(F(0,-.13,1,0),2.2,3.7,.55,1.8,.035,'insaat_levha')
    m.kutu(F(-3.6,1.6,1,0),-.6,.6,.05,.85,-.9,0,'tuglaci',W,atla='t'); [m.kutu(F(-.3,2+.0,1,0),-.35+.05*(i%2),.35+.05*(i%2),.05+.16*i,.2+.16*i,-.5,0,'branda','#b9b2a2',atla='') for i in range(4)]; m.donel(3.6,2.4,[(1.0,.05),(.7,.35),(.25,.62),(0,.68)],9,'beton_k','#d8b98a',yum=True)
    m.kutu(F(4.1,6,1,0),0,.8,.05,1.0,-.9,0,'boya','#d89020',atla=''); m.donel(4.5,5.6,[(.2,1.1),(.42,1.35),(.42,1.75),(.22,2.05)],9,'boya','#d86a20'); m.nok.update(giris=(.4,-1.0,0),kapi=(.4,.6,.05))
    m.tabela('DÖNMEZ APARTMANI',F(0,-.1,1,0),4.95,2.75,3.6,.7,'sari',kutu=.05); [m.boru((x,-.12,0),(x,-.12,3.1),.05,'ahsap_gri',W,4) for x in (3.4,6.0-.05)]; m.tabela('TESLİM: 2017  2019  2023  YAKINDA',F(0,.2,1,0),3.0,2*h-.6,5.2,.75,'beyaz',kutu=.05)
@yapi('otel',9,10)
def otel(m):
    H1=4.0; K=[4.25,7.35]; H=10.5; r='#5f959a'; y='#f2ead6'; f=m.on; R=dort_cephe(m,H1,H,'ahsap',r,'#6f8c8c'); o=R['on']
    z=C(m,f,-4.5,4.5,0,H1,'tas_k','#f0e6d2'); A=[C(m,m.sag,0,10,0,H1,'tas_k','#e4d8c2'),C(m,m.sol,-10,0,0,H1,'tas_k','#e4d8c2'),C(m,m.arka,-4.5,4.5,0,H1,'tas_k','#e4d8c2')]
    # taş zemin: kemerli kapı + iki kemerli vitrin (sığ derinlik)
    for u,g in ((-2.95,1.75),(2.95,1.75)):
        z.delik(u-g/2,u+g/2,.55,3.2,.6,.35,'#e8dcc4',8); m.dk(f,u-g/2,u+g/2,.55,3.2,-.9,'i_genel'); m.kutu(f,u-g/2,u+g/2,.4,.55,-.9,.12,'boya','#d8ccb4'); [m.kutu(f,u+q-.025,u+q+.025,.55,3.2,-.3,-.25,'boya','#2a3436',atla='') for q in (-g/2+.03,-.29,.29,g/2-.03)]; [m.kutu(f,u-g/2,u+g/2,q-.025,q+.025,-.3,-.25,'boya','#2a3436',atla='') for q in (.6,2.6)]; [m.yuz(q,'boya','#b8a88c') for q in ([f.p(u-g/2,.55,-.35),f.p(u-g/2,.55,-.9),f.p(u-g/2,3.2,-.9),f.p(u-g/2,3.2,-.35)],[f.p(u+g/2,.55,-.9),f.p(u+g/2,.55,-.35),f.p(u+g/2,3.2,-.35),f.p(u+g/2,3.2,-.9)])]
        m.kutu(f,u-.9,u+.9,.18,.42,.1,.4,'boya','#7a4a30',atla='ua'); [m.kume((u-.7+.35*i,-.27,.55),.3,dik=True,n=6) for i in range(4)]
    z.kapi(0,1.7,3.05,'kapi_ahsap',z=.3,derin=.4,yay=.55,renk='#dff0ec'); m.basamak(f,-1.2,1.2,2,.3,.32,'tas_k','#e8dcc4'); m.nok['kapi']=(0,-1.0,0); 
    for u in (-1.35,1.35): m.boru(f.p(u,2.75,0),f.p(u,2.75,.32),.02,'boya','#22282a',4); m.kutu(f.kay(.3,u),-.1,.1,2.32,2.66,-.1,.1,'lamba',W,atla='ut'); m.kutu(f.kay(.3,u),-.13,.13,2.66,2.74,-.13,.13,'boya','#22282a',atla=''); m.kutu(f.kay(.3,u),-.12,.12,2.28,2.32,-.12,.12,'boya','#22282a',atla='')
    [m.saksi(x,-.55,0,.24,.5,renk='#5a6a6a') for x in (-1.55,1.55)]; m.silme(f,-4.5,4.5,H1-.12,.26,.18,'#e8dcc4'); m.tabela('OTEL MİSAFİRPERVER',f,0,3.66,3.6,.36,'siyah',kutu=.06,kr='#b8923c'); 
    # iki cumba + orta pencereler
    ek=[]
    for u0,u1 in ((-4.2,-1.4),(1.4,4.2)):
        a,s,g=cumba(m,u0,u1,H1+.35,H-.25,.9,'ahsap','#6aa2a8',trim=y,dirsek=2,db=.5); c=(u0+u1)/2; ek+=[a,s,g]
        for zz in K: [a.pen(c+q,zz+.75,.78,1.8,'p_giyotin',sove=y,sg=.07) for q in (-.88,0,.88)]; s.pen(.45,zz+.75,.5,1.8,'p_giyotin'); g.pen(.45,zz+.75,.5,1.8,'p_giyotin')
        [m.kutu(a.f,u-.08,u+.08,H1+.35,H-.2,-.04,.05,'boya',y,atla='ut') for u in (u0+.02,u1-.02)]; m.kutu(a.f,u0,u1,K[1]-.12,K[1]+.12,0,.07,'boya',y); m.dk(a.f,u0+.15,u1-.15,H-.75,H-.4,.03,'bezeme',y); m.kutu(a.f,u0-.1,u1+.1,H-.3,H-.1,-.9,.14,'boya',y,atla='')
        m.kutu(a.f,c-1.1,c+1.1,K[0]+.42,K[0]+.66,.05,.28,'boya','#7a4a30',atla='ua'); [m.kume(tuple(a.f.p(c-.9+.45*i,K[0]+.78,.17)),.29,dik=True,n=6) for i in range(4)]
    o.pen(0,K[0]+.0+.05,1.2,2.4,'p_balkon_ahsap',sove=y,denizlik=False,kilit=True); o.pen(0,K[1]+.75,1.2,1.8,'p_giyotin',sove=y,kilit=True); m.kutu(f,-1.2,1.2,K[0]-.1,K[0]+.05,0,.85,'boya',y); m.korkuluk(f,-1.15,1.15,K[0]+.05,.8,gobek=True,ara=.15)
    [c.pen(u,1.1,1.0,1.7,'p_giyotin2',parmak=True) for c,u in ((A[0],2.5),(A[0],6.5),(A[1],-2.5),(A[1],-6.5),(A[2],-2.4))]; A[2].kapi(1.8,1.0,2.2,'kapi_celik'); [R[k].pen(sg*u,zz+.75,.9,1.7,'p_giyotin',denizlik=False) for k,sg in (('sag',1),('sol',-1)) for u in (2.4,6.6) for zz in K]; [R['arka'].pen(u,zz+.75,.9,1.6,'p_giyotin',denizlik=False) for u in (-2.6,2.6) for zz in K]
    [c.bitir() for c in (*R.values(),*A,z,*ek)]; [m.kutu(m.on,u-.12,u+.12,H1,H,0,.06,'boya',y,atla='aut') for u in (-4.38,4.38)]; m.silme(f,-4.5,4.5,H-.28,.28,.3,y); m.cati(-4.5,4.5,0,10,H,2.3,'ahsap',r,.55,kirma=True,on_sac=1.15); m.baca(2.4,6.4,H+.9,H+3.2,.55); m.baca(-2.4,6.4,H+.9,H+3.2,.55)
    m.boru(f.p(0,5.6+1.6,0),f.p(0,8.3,1.5),.03,'boya','#e8e4d8',4) if 0 else None; m.bayrak_tabela('OTEL',f,4.36,4.9-.35,.85,.6,'siyah','#b8923c')
@yapi('cami',16,18)
def cami(m):
    t='#efe3cc'; s2='#e2d5bb'; f=m.on
    # avlu: alçak duvar, taç kapı, taş döşeme
    m.yuz([(-8,0,.08),(8,0,.08),(8,18,.08),(-8,18,.08)],'tas','#c4b8a2')
    def alcak(q,a,b): m.kutu(q,a,b,0,1.35,-.35,0,'tas',s2,atla='t'); m.yuz([q.p(b,0,-.35),q.p(a,0,-.35),q.p(a,1.35,-.35),q.p(b,1.35,-.35)],'tas',s2); m.kutu(q,a-.03,b+.03,1.35,1.5,-.42,.07,'boya','#d8cab0',atla='')
    alcak(f,-8,-1.5); alcak(f,1.5,8); alcak(m.sag,.35,6.4); alcak(m.sol,-6.4,-.35)
    for u0,u1 in ((-7.6,-1.9),(1.9,7.6)):
        n=int((u1-u0)/.3)
        for i in range(n): u=u0+(u1-u0)*(i+.5)/n; m.dk(f,u-.012,u+.012,1.5,2.25,-.17,'boya','#3a4442',cift=True)
        m.kutu(f,u0,u1,2.18,2.24,-.2,-.14,'boya','#3a4442',atla='')
    [m.kutu(f,u-.45,u+.45,0,3.5,-.6,.12,'tas',t,atla='t') for u in (-1.5,1.5)]; c=C(m,f.kay(.12),-1.05,1.05,0,3.5,'tas',t); c.delik(-1.05,1.05,0,3.2,.95,.72,t,8); c.bitir(); c=C(m,F(0,.6,-1,0),-1.05,1.05,0,3.5,'tas',t); c.delik(-1.05,1.05,0,3.2,.95,0,t,8); c.bitir(); m.kutu(f,-2.1,2.1,3.5,3.75,-.75,.27,'boya','#e6dac2',atla=''); m.dk(f,-.8,.8,3.55-.0,3.55,.2,'boya') ; m.kutu(f,-1.9,1.9,3.75,4.3,-.5,0.02,'tas',t,atla='t'); m.dk(f,-.95,.95,3.8,4.25,.03,'kitabe'); m.yuz([f.p(-2,4.3,.1),f.p(2,4.3,.1),f.p(2,4.55,-.24),f.p(-2,4.55,-.24)],'kursun'); m.yuz([f.p(2,4.3,-.6),f.p(-2,4.3,-.6),f.p(-2,4.55,-.24),f.p(2,4.55,-.24)],'kursun'); m.nok['kapi']=(0,-.9,0)
    # harim: kare gövde, iki sıra pencere, sekizgen kasnak, kubbe
    a,y0,y1=5.2,7.6,17.8; H=6.6; hm=dict(on=F(0,y0,1,0),sag=F(a,y0,0,1),sol=F(-a,y1,0,-1),arka=F(0,y1,-1,0)); L=y1-y0
    for k,q in hm.items():
        u0,u1=(-a,a) if k in('on','arka') else (0,L); c=C(m,q,u0,u1,.08,H,'tas',t if k=='on' else s2); w=u1-u0; us=[u0+w*x for x in (.2,.5,.8)]
        if k=='on': c.kapi(0,1.6,2.7,'kapi_ahsap',z=.38,derin=.35,sove='#ece2cc'); us=[us[0]-.1,us[2]+.1]
        for u in us:
            c.pen(u,1.25,1.0,1.75,'p_giyotin2',sove=None if k=='arka' else '#ece2cc',parmak=k!='arka',derin=.28,denizlik=False,sg=.14)
            if k!='on': c.pen(u,4.0,.95,1.9,'p_cami',sove='#ece2cc',yay=.45,derin=.28,denizlik=False,sg=.1,n=4); 
        if k!='on': c.bitir()
        else: c.bitir()
        m.silme(q,u0,u1,H-.05,.3,.22,'#e6dac2'); 
    m.yuz([(-a,y0,H+.28),(a,y0,H+.28),(a,y1,H+.28),(-a,y1,H+.28)],'kursun'); cx,cy=0,(y0+y1)/2; r0=4.75
    n=8; ra=r0/math.cos(math.pi/8)
    for i in range(n):                                          # kasnak
        t0,t1=math.pi*2*(i+.5)/n,math.pi*2*(i+1.5)/n; p0,p1=V((cx+ra*math.cos(t0),cy+ra*math.sin(t0),0)),V((cx+ra*math.cos(t1),cy+ra*math.sin(t1),0)); q=F(p0.x,p0.y,*(p1-p0).xy); w=(p1-p0).length; c=C(m,q,0,w,H+.28,H+2.0,'tas',t,False); [c.pen(w*x,H+.6,.62,1.05,'p_cami',yay=.3,derin=.2,denizlik=False,n=4) for x in (.28,.72)]; c.bitir(); m.kutu(q,-.05,w+.05,H+1.95,H+2.12,-.1,.12,'boya','#e6dac2'); m.boru((p0.x,p0.y,H+.28),(p0.x,p0.y,H+2.3),.24,'boya','#e6dac2',6); m.donel(p0.x,p0.y,[(.3,H+2.3),(.24,H+2.55),(0,H+2.85)],6,'kursun')
    kb=[(4.85*math.cos(x),H+2.1+4.45*math.sin(x)) for x in [math.pi/2*i/7 for i in range(8)]]; kb[-1]=(0,kb[-1][1]); m.donel(cx,cy,kb,18,'kursun','#e8eef0'); 
    def alem(x,y,z,k=1.): m.donel(x,y,[(.1*k,z-.1),(.05*k,z+.15*k),(.17*k,z+.35*k),(.05*k,z+.52*k),(.11*k,z+.68*k),(.02*k,z+1.0*k)],6,'pirinc'); c=V((x,y,z+1.28*k)); R_=.24*k; P=[c+V((R_*math.cos(v),0,R_*math.sin(v))) for v in [math.radians(110+320*i/10) for i in range(11)]]; P=[c+V((R_*math.cos(v),0,R_*math.sin(v))) for v in [math.radians(130+280*i/7) for i in range(8)]]; Q=[c+V((R_*.72*math.cos(v)+0,0,R_*.72*math.sin(v)+R_*.18)) for v in [math.radians(130+280*i/7) for i in range(8)]]; [m.yuz([P[i],P[i+1],Q[i+1],Q[i]],'pirinc',cift=True) for i in range(7)]
    alem(cx,cy,kb[-1][1])
    # son cemaat yeri: 3 kemerli revak, 3 küçük kubbe
    z0=.38; m.kutu(F(0,4.6,1,0),-5.2,5.2,.08,z0,-3.0,0,'mermer','#d8ccb6',atla='at'); m.kutu(F(0,4.6,1,0),-1.5,1.5,.08,.22,0,.3,'mermer','#d8ccb6',atla='at'); q=F(0,4.75,1,0); hr=4.35
    for dy,ff in ((0,q),(1,F(0,5.15,-1,0))):
        c=C(m,ff,-5.2,5.2,2.55,hr,'tas',t,False); [c.delik(u-1.45,u+1.45,2.55,4.0,1.35,.4 if dy==0 else 0,t,8) for u in (-3.35,0,3.35)]; c.bitir(); 
    for ux in (F(5.2,4.75,0,1),F(-5.2,7.6,0,-1)):
        c=C(m,ux,0,2.85,2.55,hr,'tas',s2,False); c.delik(.35,2.5,2.55,4.0,1.0,.4,t,8); c.bitir()
    for u in (-5.02,-1.68,1.68,5.02): m.donel(u,4.95,[(.27,z0),(.27,z0+.2),(.19,z0+.28),(.17,2.2),(.3,2.55)],8,'mermer','#eee4d0'); m.kutu(F(u,4.72,1,0),-.26,.26,2.5,2.62,-.46,0,'boya','#e6dac2',atla='')
    m.yuz([(-5.2,7.6,hr-.05),(5.2,7.6,hr-.05),(5.2,4.75,hr-.05),(-5.2,4.75,hr-.05)],'boya','#e8dcc4'); m.silme(q,-5.2,5.2,hr-.1,.24,.2,'#e6dac2'); m.yuz([(-5.3,4.65,hr+.18),(5.3,4.65,hr+.18),(5.3,7.6,hr+.45),(-5.3,7.6,hr+.45)],'kursun')
    for u in (-3.35,0,3.35): m.donel(u,6.15,[(1.4*math.cos(x),hr+.22+1.05*math.sin(x)) for x in [math.pi/2*i/4 for i in range(4)]]+[(0,hr+1.27)],12,'kursun','#e8eef0'); m.donel(u,6.15,[(.05,hr+1.2),(.09,hr+1.42),(.02,hr+1.7)],5,'pirinc')
    m.dk(hm['on'],-4.95,-1.1,3.2,3.75,.03,'cini') if 0 else [m.dk(hm['on'],a_,b_,3.15,3.7,.04,'cini') for a_,b_ in ((-4.9,-1.2),(1.2,4.9))]
    # minare: kare kürsü, pabuç, çokgen gövde, mukarnaslı şerefe, kurşun külah
    x,y=6.45,8.6; k=F(x,y-1.1,1,0); m.kutu(k,-1.1,1.1,.08,5.2,-2.2,0,'tas',t,atla='t'); m.kutu(k,-1.18,1.18,5.1,5.3,-2.28,.08,'boya','#e6dac2',atla=''); c=k; m.dk(k,-.4,.4,.4,2.1,.03,'kapi_celik'); n=12
    m.donel(x,y,[(1.12,5.3),(.78,7.2)],n,'tas',t,yum=False); m.donel(x,y,[(.84,7.2),(.84,7.4),(.74,7.45)],n,'boya','#e6dac2'); m.donel(x,y,[(.74,7.45),(.68,15.2)],n,'tas',t,yum=False); m.donel(x,y,[(.68,15.2),(.8,15.4),(.78,15.55),(.98,15.8),(.96,15.92),(1.22,16.2),(1.25,16.35)],n,'boya','#efe6d2',yum=False); m.donel(x,y,[(1.25,16.35),(0,16.35)],n,'mermer'); [m.donel(x,y,[(r_,16.35),(r_,17.25)] if i==0 else [(r_,17.25),(r_,16.35)],n,'boya','#efe6d2',yum=False) for i,r_ in enumerate((1.25,1.15))]; m.donel(x,y,[(1.15,17.25),(1.28,17.25)],n,'boya','#efe6d2') if 0 else m.donel(x,y,[(1.27,17.2),(1.27,17.3),(1.13,17.3)],n,'boya','#efe6d2',yum=False)
    m.donel(x,y,[(.58,16.35),(.56,18.9)],n,'tas',t,yum=False); m.donel(x,y,[(.56,18.9),(.7,19.05),(.72,19.2)],n,'boya','#efe6d2'); m.donel(x,y,[(.76,19.15),(.3,21.6),(0,22.6)],n,'kursun','#dfe6e8'); alem(x,y,22.5,.9); [m.kutu(F(x+.0+1.3*math.cos(v),y+1.3*math.sin(v),-math.sin(v),math.cos(v)),-.14,.14,17.35,17.65,-.1,.18,'boya','#c4c6c2',atla='') for v in (-1.2,2.4)]
    # şadırvan
    x,y=-4.6,2.7; m.donel(x,y,[(1.05,.08),(1.05,.85),(1.12,.9),(1.12,1.0),(.95,1.0),(.95,.8),(0,.8)],8,'mermer','#e6dcc8',yum=False); [m.boru((x+1.05*math.cos(v),y+1.05*math.sin(v),.72),(x+1.2*math.cos(v),y+1.2*math.sin(v),.68),.03,'pirinc',W,4) for v in [math.pi/8+i*math.pi/4 for i in range(8)]]; [m.kutu(F(x+1.6*math.cos(v),y+1.6*math.sin(v),-math.sin(v),math.cos(v)),-.17,.17,.08,.45,-.3,0,'mermer','#cfc4ae',atla='t') for v in [math.pi/8+i*math.pi/4 for i in range(8)]]
    for v in [i*math.pi/4 for i in range(8)]: m.boru((x+1.45*math.cos(v),y+1.45*math.sin(v),.08),(x+1.45*math.cos(v),y+1.45*math.sin(v),2.75),.07,'ahsap_koyu',W,4)
    m.donel(x,y,[(1.5,2.65),(1.5,2.9)],8,'boya','#7a4a30',yum=False); m.donel(x,y,[(0,2.7),(2.05,2.72)],8,'ahsap_sari',W,yum=False) if 0 else m.donel(x,y,[(2.05,2.8),(0,2.78)][::-1],8,'boya','#a8845c',yum=False); m.donel(x,y,[(2.05,2.8),(2.05,2.92),(.9,3.45),(0,3.95)],8,'kursun','#dfe6e8',yum=False); m.donel(x,y,[(.05,3.85),(.1,4.05),(.01,4.35)],5,'pirinc')
    m.nok.update(sadirvan=(-4.6,2.7,0),harim=(0,6.9,.38)); m.kutu(F(4.3,2.4,1,0),-1.0,1.0,.08,.5,-.5,0,'mermer','#cfc4ae',atla='t')                 # musalla taşı
@yapi('kirmizi_okul',34,20)
def okul(m):
    r='#ffffff'; ta='#ddd0b4'; f=m.on; K=[1.0,5.2,9.4]; H=13.4; g=17
    # kanatlar geride (y=2.2), orta kütle öne çıkar
    c_arka=[None]
    def pencereler(c,us,kat,yay=True,sade=False,w=1.15):
        for u in us:
            for z in kat: 
                if sade: c is not c_arka[0] and c.m.dk(c.f,u-w/2-.1,u+w/2+.1,z+.78,z+3.35,.025,'boya',ta); c.m.dk(c.f,u-w/2,u+w/2,z+.9,z+3.25,.04,'p_okul')
                else: c.pen(u,z+.9,w,2.45,'p_okul',derin=.25,yay=.58,sove=ta,sg=.13,n=4,denizlik=False); c.m.kutu(c.f,u-w/2-.18,u+w/2+.18,z+.78,z+.9,0,.14,'boya',ta,atla='asg')
    def kusak(q,a,b,z,h=.3,d=.09): m.kutu(q,a,b,z,z+h,0,d,'boya',ta)
    def mazgal(q,a,b,z,h=.75,w=.95): 
        n=max(2,round((b-a)/w)); s=(b-a)/n
        for i in range(0,n,2): m.kutu(q,a+s*i,a+s*(i+1),z,z+h,-.35,0,'tugla',r,atla='at',ust='tas_k')
    for sg,(a,b) in ((-1,(-g,-6)),(1,(6,g))):
        q=F(0,2.2,1,0); c=C(m,q,a,b,0,H,'tugla',r); us=[a+(b-a)*(i+.5)/4 for i in range(4)] if sg<0 else [a+(b-a)*(i+.5)/4 for i in range(4)]; pencereler(c,us,K); c.bitir(); kusak(q,a,b,.0,.95,.12); [kusak(q,a,b,z-.05,.28) for z in K[1:]]; kusak(q,a,b,H-.7,.22); m.dk(q,a,b,H-.45,H-.02,.06,'bezeme',ta); kusak(q,a,b,H-.05,.2,.2); mazgal(q,a+.9,b,H+.15)
        for u in [a+(b-a)*i/4 for i in range(1,4)]: m.kutu(q,u-.22,u+.22,.95,H-.7,0,.14,'tugla','#f0e4dc',atla='aut')
    for q,sg in ((m.sag,1),(m.sol,-1)):
        c=C(m,q,*(sorted((sg*2.2,sg*20))),0,H,'tugla','#f0e6e0'); pencereler(c,[sg*(4.4+3.4*i) for i in range(5)],K,sade=True); c.bitir(); u=sorted((sg*2.2,sg*20)); kusak(q,*u,0,.95,.12); [kusak(q,*u,z-.05,.28) for z in K[1:]]; kusak(q,*u,H-.05,.2,.2); mazgal(q,*u,H+.15,w=1.9)
    c=C(m,m.arka,-g,g,0,H,'tugla','#e8dcd6'); c_arka[0]=c; pencereler(c,[-13.6+5.44*i for i in range(6)],K[1:],sade=True); c.kapi(-3,1.8,2.6,'kapi_sac',z=.1); c.bitir(); kusak(m.arka,-g,g,H-.05,.2,.2)
    # orta kütle (12 m, 1 kat daha yüksek)
    H2=17.6; q=F(0,0,1,0); c=C(m,q,-6,6,0,H2,'tugla',r); pencereler(c,(-4.1,4.1),K+[13.6]); 
    c.delik(-1.7,1.7,1.0,5.0,1.6,.9,ta,8); m.dk(q,-1.7,1.7,1.0,5.0,-.9,'kapi_ahsap'); m.dk(q,-1.1,1.1,3.95,4.95,-.88,'p_okul') if 0 else None      # taç kapı
    for z in (5.2,9.4): c.pen(-1.25,z+.9,1.0,2.9,'p_okul',derin=.3,yay=.5,sove=ta,sg=.13,n=5,denizlik=False); c.pen(1.25,z+.9,1.0,2.9,'p_okul',derin=.3,yay=.5,sove=ta,sg=.13,n=5,denizlik=False); 
    c.pen(0,13.9,2.6,2.7,'tas_kemer_dolgu',derin=.3,yay=1.3,sove=ta,sg=.2,n=10); c.bitir(); [m.kutu(q,u-.3,u+.3,.95,H2-.9,0,.22,'tugla','#f0e4dc',atla='aut') for u in (-5.7,-2.35,2.35,5.7)]
    for z in (5.0,9.2,13.4): kusak(q,-6,6,z,.32,.26)
    kusak(q,-6,-1.9,0,.95,.28); kusak(q,1.9,6,0,.95,.28); m.dk(q,-6,6,H2-.85,H2-.35,.24,'bezeme',ta); m.kutu(q,-6,6,H2-.9,H2-.3,0,.23,'boya',ta,atla='aut'); kusak(q,-6.1,6.1,H2-.3,.32,.36); mazgal(q,-6,6,H2,.9,1.0); m.dk(q,-1.0,1.0,5.25+.05,5.25+.9,.3,'okul_levha') if 0 else m.kutu(q,-1.15,1.15,5.32,5.95,.2,.3,'boya',ta,atla='ao'); m.dk(q,-1.15,1.15,5.32,5.95,.3,'okul_levha')
    for q2,y0,y1 in ((F(6,0,0,1),0,9),(F(-6,9,0,-1),0,9)): 
        c=C(m,q2,y0,y1,0,H2,'tugla','#f0e6e0'); us=[4.5+(2 if q2.o.x>0 else -2)]; pencereler(c,us,[13.6],sade=True); c.bitir(); kusak(q2,y0,y1,H2-.3,.32,.36); mazgal(q2,y0,y1,H2,.9,1.1)
    c=C(m,F(0,9,-1,0),-6,6,H,H2,'tugla','#e8dcd6'); c.bitir(); m.yuz([(-6,0,H2),(6,0,H2),(6,9,H2),(-6,9,H2)],'kursun','#b8bcbc')
    # merdiven
    for i in range(6): m.kutu(q,-2.9,2.9,1.0*i/6,1.0*(i+1)/6,0,(6-i)*.32,'mermer','#d2c6b0',atla='at')
    [ (m.kutu(q,u-.25,u+.25,0,1.35,0,2.2,'tas_k',ta,atla='at'),m.donel(u,-1.9,[(.2,1.35),(.24,1.5),(.24,1.75),(0,2.0)],8,'boya',ta)) for u in (-3.15,3.15)]; m.nok['kapi']=(0,-2.4,0)
    # köşe kuleleri: ön kanat uçlarında sekizgen, mazgallı
    for u in (-g+.35,g-.35):
        x,y=u,2.55; m.donel(x,y,[(1.15,0),(1.15,H+2.4)],8,'tugla',r,yum=False,dik=.5); [m.donel(x,y,[(1.27,z),(1.27,z+.3),(1.15,z+.3)],8,'boya',ta,yum=False,dik=.5) for z in (5.1,9.3,H+2.2)]; m.donel(x,y,[(1.3,H+2.45),(.75,H+3.4),(.2,H+4.4),(0,H+4.7)],8,'kursun','#c8d0d0',yum=False,dik=.5); m.donel(x,y,[(.05,H+4.6),(.12,H+4.85),(.02,H+5.3)],5,'pirinc')
        for i in range(8): v=2*math.pi*(i+1)/8; e=F(x+1.07*math.cos(v),y+1.07*math.sin(v),-math.sin(v),math.cos(v)); math.sin(v)<.5 and m.dk(e,-.2,.2,H+.75,H+1.9,.03,'p_okul')
    # kubbeli büyük kule: orta kütlenin arkasında
    x,y=0,5.2; b=3.5; zt=H2+4.6
    for e in (F(0,y-b,1,0),F(b,y-b,0,1),F(0,y+b,-1,0),F(-b,y+b,0,-1)):
        a0,a1=(-b,b) if abs(e.U.x)>.5 else (0,2*b); mid=(a0+a1)/2; c=C(m,e,a0,a1,H2,zt,'tugla',r); [c.pen(mid+k,H2+1.1,1.1,2.6,'p_okul',derin=.3,yay=.55,sove=ta,sg=.14,n=5) for k in (-1.4,1.4)] if e.U.x<.5 else None
        if e.U.x>.5: c.D.append((-1.15,1.15,H2+1.3,H2+3.6)); m.dk(e,-1.15,1.15,H2+1.3,H2+3.6,.0,'tas_kemer_dolgu'); m.yuz([e.p(1.36*math.cos(v),H2+2.45+1.36*math.sin(v),.08) for v in [2*math.pi*i/16 for i in range(16)]],'boya',ta); P=[e.p(1.12*math.cos(v),H2+2.45+1.12*math.sin(v),.13) for v in [2*math.pi*i/16 for i in range(16)]]; sb=B['saat']; X,Y,w,h=sb['k']; S=sb['s']; m.ham(P,[((X+w*(.5+.5*math.cos(v)))/S,1-(Y+h*(.5-.5*math.sin(v)))/S) for v in [2*math.pi*i/16 for i in range(16)]],'ozl_atlas',W)
        c.bitir(); [m.kutu(e,u-.3,u+.3,H2,zt-.1,0,.16,'tugla','#f0e4dc',atla='aut') for u in (a0+.3,a1-.3)]; kusak(e,a0-.1,a1+.1,zt-.35,.4,.3); mazgal(e,a0,a1,zt+.05,.8,1.0)
    m.yuz([(x-b,y-b,zt),(x+b,y-b,zt),(x+b,y+b,zt),(x-b,y+b,zt)],'kursun','#b8bcbc'); m.donel(x,y,[(2.9,zt),(2.9,zt+1.5),(3.05,zt+1.55),(3.05,zt+1.7)],12,'tugla',r,yum=False); m.donel(x,y,[(3.02*math.cos(v),zt+1.7+3.1*math.sin(v)) for v in [math.pi/2*i/7 for i in range(7)]]+[(0,zt+4.8)],20,'kursun','#d8e0e0'); m.donel(x,y,[(.35,zt+4.7),(.35,zt+5.3),(.45,zt+5.4),(0,zt+6.1)],8,'boya',ta); m.donel(x,y,[(.04,zt+6.0),(.1,zt+6.3),(.02,zt+7.0)],5,'pirinc')
    m.boru((-3.9,1.0,H2),(-3.9,1.0,H2+4.2),.05,'boya','#d8d8d4',5); m.yuz([(-3.9,1.0,H2+3.0),(-2.1,.9,H2+2.95),(-2.1,.9,H2+4.12),(-3.9,1.0,H2+4.2)],'bayrak',W,cift=True)
    # kanat çatıları
    for a,b_ in ((-g,-6),(6,g)): m.yuz([(a,2.2,H),(b_,2.2,H),(b_,11.1,H+1.6),(a,11.1,H+1.6)],'kiremit','#d8b8a8'); m.yuz([(b_,20,H),(a,20,H),(a,11.1,H+1.6),(b_,11.1,H+1.6)],'kiremit','#d8b8a8')
    m.yuz([(6,20,H),(-6,20,H),(-6,9,H+1.6),(6,9,H+1.6)],'kiremit','#d8b8a8'); m.yuz([(g,2.2,H),(g,20,H),(g,11.1,H+1.6)],'boya','#8a4a38'); m.yuz([(-g,20,H),(-g,2.2,H),(-g,11.1,H+1.6)],'boya','#8a4a38')
@yapi('iskele',14,8)
def iskele(m):
    r='#f0e4c8'; ta='#e0d4ba'; mv='#3a7f96'; H=5.15; f=m.on; z0=.45
    m.kutu(F(0,0,1,0),-7,7,0,z0,-8,0,'tas_k',ta,atla='at',ust='tas_k'); m.kutu(m.sag,0,8,0,z0,-.1,.01,'tas_k',ta,atla='uat'); m.kutu(m.sol,-8,0,0,z0,-.1,.01,'tas_k',ta,atla='uat'); m.kutu(m.arka,-7,7,0,z0,-.1,.01,'tas_k',ta,atla='uat')
    # orta: açık yolcu holü (üç kemer); iki yanda bilet gişesi ve bekleme
    q=F(0,.6,1,0); c=C(m,q,-6.7,6.7,z0,H,'siva',r); [c.delik(u-1.05,u+1.05,z0,3.75,1.0,.4,mv,8) for u in (-2.5,0,2.5)]; [c.pen(u,1.35,1.3,2.0,'p_kemer',yay=.6,sove=mv,sg=.12,kilit=True) for u in (-5.3,5.3)]; c.bitir()
    y1=4.6; p=lambda x,y,z:(x,y,z); m.dk(F(0,y1,1,0),-3.8,3.8,z0,H-.1,0,'i_genel') if 0 else None
    b=C(m,F(0,y1,1,0),-3.8,3.8,z0,H-.2,'siva','#e4d8bc'); b.kapi(-2.3,1.5,2.5,'kapi_ahsap',z=z0); b.pen(.2,1.5,1.3,1.2,'i_genel',sove=mv,sg=.1,derin=.35); b.pen(2.4,1.5,1.5,1.5,'afisler',derin=.03,sove='#7a4a30',sg=.06,denizlik=False); b.bitir(); m.dk(F(0,y1,1,0),-3.8,3.8,z0+.0,z0+.9,.02,'cini') ; m.tabela('GİŞE',F(0,y1,1,0),.2,3.15,1.0,.3,'mavi',kutu=.04)
    [m.yuz(P,'siva','#e4d8bc') for P in ([(-3.8,1.0,z0),(-3.8,y1,z0),(-3.8,y1,H),(-3.8,1.0,H)],[(3.8,y1,z0),(3.8,1.0,z0),(3.8,1.0,H),(3.8,y1,H)])]; m.yuz([(-3.8,y1,H-.2),(3.8,y1,H-.2),(3.8,1.0,H-.2),(-3.8,1.0,H-.2)],'ahsap_sari','#d8c8a8'); m.yuz([(-3.8,.6,z0+.005),(3.8,.6,z0+.005),(3.8,y1,z0+.005),(-3.8,y1,z0+.005)],'karo')
    for x in (-3.3,3.3): m.kutu(F(x,3.6,1,0),-.22,.22,z0+.4,z0+.46,-0.0-1.0,1.4,'ahsap_sari',W,atla=''); [m.kutu(F(x,y,1,0),-.18,.18,z0,z0+.4,-.06,0,'boya','#2a3436',atla='ut') for y in (2.4,4.3)]
    for q_,rng in ((F(6.7,.6,0,1),(0,6.8)),(F(-6.7,7.4,0,-1),(0,6.8))): d=C(m,q_,*rng,z0,H,'siva',r); [d.pen(u,1.35,1.2,2.0,'p_kemer',yay=.55,sove=mv,sg=.12) for u in (1.5,5.2)]; d.bitir(); m.kutu(q_,*rng,z0,z0+.7,0,.05,'mermer',ta); m.dk(q_,*rng,4.3,4.75,.03,'cini')
    e=F(0,7.4,-1,0); d=C(m,e,-6.7,6.7,z0,H,'siva',r); [d.pen(u,1.35,1.2,2.0,'p_kemer',yay=.55,sove=mv,sg=.12) for u in (-5.2,-2.4,2.6,5.2)]; d.kapi(.1,1.6,2.6,'kapi_ahsap',z=z0,sove=mv); d.bitir(); m.kutu(e,-6.7,6.7,z0,z0+.7,0,.05,'mermer',ta) if 0 else None; m.nok['kapi']=(0,-.8,0); m.nok['arka_kapi']=(-.1,8.4,0)
    [m.kutu(q,a,b_,z0,z0+.7,0,.05,'mermer',ta) for a,b_ in ((-6.7,-3.55),(3.55,6.7))]; [m.dk(q,a,b_,4.2,4.64,.03,'cini') for a,b_ in ((-6.5,-4.1),(4.1,6.5))]; [m.kutu(q,u-.16,u+.16,z0,H-.1,0,.1,'boya',mv,atla='aut') for u in (-6.54,-3.85,3.85,6.54)]; m.tabela('FISTIKLI İSKELESİ',q,0,4.32,6.2,.56,'mavi',kutu=.08,kr='#e8dcc0'); m.kutu(q,-6.7,6.7,4.64,4.8,0,.08,'boya','#f6eeda')
    m.cati(-6.7,6.7,.6,7.4,H,1.7,'siva',r,.85,kirma=True); [m.kutu(q,u-.05,u+.05,H-.75,H-.18,0,.75,'boya',mv,atla='a') if 0 else m.boru(q.p(u,H-1.1,.03),q.p(u,H-.56,.72),.05,'boya',mv,4) for u in (-6.54,-3.85,3.85,6.54)]
    # saatli küçük kule
    g=F(0,3.1,1,0); m.kutu(g,-.9,.9,H+1.1,H+3.1,-1.8,0,'siva',r,atla='t'); m.kutu(g,-1.0,1.0,H+3.05,H+3.2,-1.9,.1,'boya',mv,atla=''); sb=B['saat']; X,Y,w,h=sb['k']; S=sb['s']; V_=[2*math.pi*i/16 for i in range(16)]; m.ham([g.p(.6*math.cos(v),H+2.35+.6*math.sin(v),.03) for v in V_],[((X+w*(.5+.5*math.cos(v)))/S,1-(Y+h*(.5-.5*math.sin(v)))/S) for v in V_],'ozl_atlas',W); m.donel(0,4.0,[(1.5,H+3.2),(.55,H+3.95),(0,H+5.0)],4,'kursun','#d0dada',yum=False,dik=.5); m.donel(0,4.0,[(.05,H+4.9),(.1,H+5.15),(.02,H+5.6)],5,'pirinc')
    # rıhtım donanımı: babalar, can simidi, usturmaça lastikleri, fener
    for x in (-6.2,-4.0,4.0,6.2): m.donel(x,.3,[(.16,z0),(.12,z0+.12),(.12,z0+.38),(.2,z0+.45),(.18,z0+.55),(0,z0+.58)],8,'boya','#2a3032')
    m.dk(q,-4.25,-3.55,1.5,2.2,.13,'can_simidi') if 0 else m.dk(q,-4.62,-4.02,1.55,2.15,.03,'can_simidi'); [m.donel_yan(F(0,0,1,0),x,.22,.2,.07,.08,'#222426',8) for x in (-5.2,-2.8,-.6,1.8,4.9)]; [ (m.boru((x,.25,z0),(x,.25,z0+2.7),.045,'boya','#2a4a4e',6), m.kutu(F(x,.12,1,0),-.13,.13,z0+2.7,z0+3.05,-.26,0,'lamba',atla='ut'), m.donel(x,.25,[(.22,z0+3.05),(0,z0+3.3)],4,'boya','#2a4a4e',yum=False,dik=.5)) for x in (-3.3,3.3)]
@yapi('taksi_duragi',3,3)
def taksi(m):
    H=2.75; f=m.on; s='#ece4cc'; m.kutu(f,-1.5,1.5,0,.12,-3,0,'beton_k',atla='t'); a,y0,y1=1.3,.45,2.85; hm=(F(0,y0,1,0),F(a,y0,0,1),F(0,y1,-1,0),F(-a,y1,0,-1)); L=y1-y0
    for i,q in enumerate(hm):
        u0,u1=((-a,a) if i%2==0 else (0,L)); c=C(m,q,u0,u1,.12,H,'boya',s,False); mid=(u0+u1)/2; m.dk(q,u0,u1,.78,1.02,.012,'taksi_seridi'); 
        if i==0: c.delik(.32,1.12,.14,2.2,0,.1,'#8a8c8a'); c.delik(-1.12,.12,1.12,2.2,0,.1,'#8a8c8a'); [m.kutu(q,x-.02,x+.02,1.12,2.2,-.06,-.02,'boya','#d8d8d4',atla='') for x in (-1.1,-.5,.1)]; m.kutu(q,-1.16,.16,1.06,1.12,-.1,.1,'boya','#c8c4b8')
        elif i==2: c.pen(mid,1.2,1.0,.9,'p_pvc_stor',derin=.06)
        else: c.pen(mid,1.12,1.7,1.05,'p_pvc_uclu',derin=.06)
        c.bitir(); m.kutu(q,u0,u1,.12,.32,0,.03,'boya','#4a4c4c')
    # iç
    m.dk(F(0,y1-.09,1,0),-a,a,.14,H-.1,0,'i_genel'); m.yuz([(-a,y0,.14),(a,y0,.14),(a,y1,.14),(-a,y1,.14)],'karo'); m.yuz([(-a+.09,y0,.14),(-a+.09,y1,.14),(-a+.09,y1,H),(-a+.09,y0,H)],'boya','#cfc4a4'); m.yuz([(a-.09,y1,.14),(a-.09,y0,.14),(a-.09,y0,H),(a-.09,y1,H)],'boya','#cfc4a4'); m.yuz([(-a,y1,H-.06),(a,y1,H-.06),(a,y0,H-.06),(-a,y0,H-.06)],'boya','#e2dac4'); m.kutu(F(-.5,1.6,1,0),-.7,.55,.14,.85,-.5,0,'ahsap_sari',W,atla='')
    q=hm[0]; m.kutu(F(0,y0-.0,1,0),-1.5,1.5,H,H+.42,-2.55,.4,'boya','#e0b01c',atla='a',ust='oluklu'); m.kutu(F(0,2.98,-1,0),-1.5,1.5,H,H+.42,0,.02,'boya','#e0b01c'); m.dk(F(0,.05,1,0),-1.5,1.5,H,H+.1,.012,'boya','#1a1a1a'); m.tabela('FISTIKLI TAKSİ',F(0,.05,1,0),0,H+.25,2.6,.3,'sari',kutu=.03,kr='#1a1a1a')
    m.kutu(F(0,1.4,1,0),-.55,.55,H+.42,H+.92,-.3,0,'boya','#2a2a2a',atla='oa'); m.dk(F(0,1.4,1,0),-.55,.55,H+.42,H+.92,0,'taksi_kutu'); m.dk(F(0,1.7,-1,0),-.55,.55,H+.42,H+.92,0,'taksi_kutu'); m.boru((1.1,2.4,H+.4),(1.1,2.4,H+2.0),.02,'boya','#8a8c8a',4); [m.boru((1.1-.3+.05*k,2.4,H+1.5+.15*k),(1.1+.3-.05*k,2.4,H+1.5+.15*k),.01,'boya','#8a8c8a',3) for k in range(3)]
    m.klima(hm[1],1.2,.15,False) if 0 else m.klima(hm[3],1.9,2.15,False); m.kutu(q,-1.2,-.1,.12,.5,.28,.3,'boya','#3a5a7a') if 0 else None; m.kutu(F(-.75,.42,1,0),-.55,.45,.5,.56,-.02,.32,'ahsap_sari',W,atla=''); [m.kutu(F(-.75+k,.1,1,0),-.03,.03,.12,.5,-.28,0,'boya','#2a3436',atla='ut') for k in (-.48,.38)]; m.saksi(1.32,.2,.12,.13,.24); m.nok['kapi']=(.72,-.3,0); m.kutu(q,.12,.28,1.25,1.6,0,.09,'boya','#c03020')
@yapi('cay_bahcesi',14,12)
def cayb(m):
    f=m.on; r=m.r; ah='#ffffff'; h=2.95
    m.yuz([(-7,0,.06),(7,0,.06),(7,12,.06),(-7,12,.06)],'karo','#cfc6b4') if 0 else m.yuz([(-7,0,.06),(7,0,.06),(7,12,.06),(-7,12,.06)],'tas_k','#c8bca4'); m.kutu(f,-7,7,0,.06,-.1,0,'tas_k')
    # çardak: dikmeler, başlıklı kirişler, mertekler
    X=(-6.4,-2.15,2.15,6.4); Y=(1.0,4.4,7.8)
    for x in X:
        for y in Y: m.kutu(F(x,y-.08,1,0),-.08,.08,.06,h,-.16,0,'ahsap_koyu',ah,atla='tu'); m.kutu(F(x,y-.14,1,0),-.14,.14,.06,.4,-.28,0,'tas_k',W,atla='t'); [m.boru((x,y,h-.55),(x+d_*.55,y,h-.02),.045,'ahsap_koyu',ah,4) for d_ in (-1,1) if abs(x+d_*.5)<6.6]
        m.kutu(F(x,.4,1,0),-.05,.05,h+.16,h+.3,-8.0,0,'ahsap_koyu',ah,atla='')
    for y in Y: m.kutu(F(0,y-.06,1,0),-6.9,6.9,h,h+.17,-.12,0,'ahsap_koyu',ah,atla='')
    for i in range(12): x=-6.7+i*1.218; m.kutu(F(x,.3,1,0),-.03,.03,h+.3,h+.38,-8.2,0,'ahsap_sari',ah,atla='')
    # asma örtüsü: katmanlı yaprak kartları (alfa kesmeli)
    for i in range(64): x,y=r.uniform(-6.4,6.4),r.uniform(.3,8.4); a=r.random()*6.28; s_=r.uniform(.85,1.3); e=V((math.cos(a),math.sin(a),r.uniform(-.12,.12)))*s_; q=V((-math.sin(a),math.cos(a),r.uniform(-.12,.12)))*s_; c=V((x,y,h+.42+r.uniform(-.05,.22))); m.yaprak([c-e-q,c+e-q,c+e+q,c-e+q],'asma',(r.uniform(.8,1),)*3)
    for x,y in [(x,.35) for x in (-6.0,-4.4,-2.6,-.9,.8,2.7,4.3,5.9)]: s_=r.uniform(.6,.95); c=V((x,y+r.uniform(-.1,.1),h+.25)); m.yaprak([c+V((-s_,0,-s_*1.1)),c+V((s_,0,-s_*1.1)),c+V((s_,-.05,s_*.7)),c+V((-s_,-.05,s_*.7))],'asma')
    for x,y in ((-6.4,1.0),(2.15,1.0),(6.4,7.8)): [m.yaprak([V((x-.5*math.cos(a),y-.5*math.sin(a),.1)),V((x+.5*math.cos(a),y+.5*math.sin(a),.1)),V((x+.5*math.cos(a),y+.5*math.sin(a),h)),V((x-.5*math.cos(a),y-.5*math.sin(a),h))],'sarmasik') for a in (.5,2.07)]; m.kutu(F(x,y-.3,1,0),-.35,.35,.06,.5,-.6,0,'tas_k',W,atla='t')
    # renkli ampul zincirleri
    for y in (2.6,6.0):
        for a,b in zip(X,X[1:]): L=[V((a+(b-a)*t,y,h-.02-.32*4*t*(1-t))) for t in [i/6 for i in range(7)]]; m.egri(L,.01,'boya','#22242a',3); [m.donel(p.x,p.y,[(0,p.z-.13),(.05,p.z-.08),(.03,p.z)],5,('lamba','neon_kirmizi','neon_sari','lamba','neon_mavi')[i%5]) for i,p in enumerate(L[1:-1])]
    # arkada çay ocağı kulübesi
    q=F(0,9.0,1,0); g=2.6; c=C(m,q,-g,g,.06,2.9,'ahsap_sari','#c8a888',False); c.delik(-2.2,1.0,1.1,2.35,0,.12,'#6a4224'); c.kapi(1.85,.85,2.1,'kapi_celik',z=.06,derin=.08); c.bitir(); m.kutu(q,-2.35,1.15,1.02,1.1,-.35,.3,'mermer','#e2dac8',atla=''); m.dk(F(0,10.4,1,0),-2.3,1.1,.9,2.5,0,'i_genel'); m.yuz([q.p(-2.3,1.05,0),q.p(1.1,1.05,0),q.p(1.1,1.05,-1.4),q.p(-2.3,1.05,-1.4)],'ahsap_koyu')
    for ux,L in ((F(g,9,0,1),2.8),(F(-g,11.8,0,-1),2.8),): m.dk(ux,0,L,.06,2.9,0,'ahsap_sari','#b89878')
    m.dk(F(0,11.8,-1,0),-g,g,.06,2.9,0,'ahsap_sari','#b89878'); m.cati(-g,g,9.0,11.8,2.9,1.0,'ahsap_sari','#b89878',.35); m.tabela('ÇAY VAR • ÇAY BİTMEZ',q,-.6,2.62,3.6,.36,'yesil_koyu',kutu=.05,kr='#c8a060'); m.egri([(1.6,10.8,3.3),(1.6,10.8,4.7)],.12,'boya','#b0b4b4',7); m.donel(1.6,10.8,[(.22,4.72),(0,4.95)],7,'boya','#8a8e8e')
    for x in (-1.7,-1.05): m.donel(x,9.0+.02,[(.12,1.1),(.17,1.2),(.17,1.5),(.1,1.62),(.12,1.66),(.13,1.8),(.05,1.9),(0,1.93)],9,'pirinc' if x<-1.5 else 'boya','#f0e0c0' if x<-1.5 else '#d0d4d4')         # semaver + demlik
    for i in range(6): m.donel(-.5+.12*i,8.9,[(.03,1.1),(.022,1.16),(.034,1.21)],5,'boya','#b8401c')
    # çevre: alçak çit + saksılar, giriş takı
    for a,b in ((-7,-1.4),(1.4,7)):
        for k in range(round((b-a)/.28)): u=a+.28*k; m.kutu(f,u+.03,u+.24,.12,.95+.05*(k%2),-.1,-.075,'boya','#3f7a68' if k%5 else '#4a8a78',atla='tsg'); 
        [m.kutu(f,a,b,z,z+.07,-.135,-.1,'boya','#356a5a',atla='') for z in (.3,.75)]
    for q_,(a,b) in ((F(7,0,0,1),(0,12)),(F(-7,12,0,-1),(0,12))):
        m.kutu(q_,a,b,.0,.5,-.4,0,'tas_k','#d8ccb4',atla='u'); m.yuz([q_.p(b,.0,-.4),q_.p(a,.0,-.4),q_.p(a,.5,-.4),q_.p(b,.5,-.4)],'tas_k','#d8ccb4'); [m.yaprak([q_.p(a+u-.55,.35,-.2+d_),q_.p(a+u+.55,.35,-.2-d_),q_.p(a+u+.55,1.35,-.2-d_),q_.p(a+u-.55,1.35,-.2+d_)],'sardunya') for u in [.7+1.18*i for i in range(10)] for d_ in (r.uniform(-.2,.2),)]; m.yuz([q_.p(a,.45,0),q_.p(b,.45,0),q_.p(b,.45,-.4),q_.p(a,.45,-.4)],'boya','#5a4632')
    for x in (-1.3,1.3): m.kutu(F(x,.0,1,0),-.09,.09,.0,3.2,-.18,0,'ahsap_koyu',ah,atla='t')
    m.kutu(F(0,-.02,1,0),-1.7,1.7,3.05,3.2,-.14,.04,'ahsap_koyu',ah,atla=''); m.tabela('MARTI ÇAY BAHÇESİ',F(0,-.0,1,0),0,3.52,3.1,.52,'kirmizi',kutu=.06,kr='#c8a060'); m.nok['kapi']=(0,-.8,0)
    [m.nok.__setitem__('masa_%d'%(i+1),(x,y,.06)) for i,(x,y) in enumerate(((-4.3,2.7),(0,2.7),(4.3,2.7),(-4.3,6.1),(0,6.1),(4.3,6.1)))]; m.nok['ocak']=(-.6,8.3,.06)

# ===================================================================== AO, ağ, dışa aktarım
def ortam(m):
    """köşe AO'su: kısa menzilli ışın; duvar dibinde kir"""
    vs,fs=[],[]
    for P,*_ in m.Y: fs.append(tuple(range(len(vs),len(vs)+len(P)))); vs+=P
    k=len(vs); vs+=[V(p) for p in ((-60,-60,-.01),(60,-60,-.01),(60,60,-.01),(-60,60,-.01))]; fs.append((k,k+1,k+2,k+3)); T=BVHTree.FromPolygons(vs,fs); r=random.Random(3); Y=[]
    for i in range(18): z=(i+.5)/18; a=i*2.39996; q=math.sqrt(1-z); Y.append((q*math.cos(a),q*math.sin(a),math.sqrt(z)))
    R=[]; onb={}
    for P,uv,mal,renk,yum in m.Y:
        c=sum(P,V((0,0,0)))/len(P); n=V((0,0,0)); en=.7 if min((P[1]-P[0]).length,(P[-1]-P[0]).length)>.4 else 1
        for i in range(1,len(P)-1): n+=(P[i]-P[0]).cross(P[i+1]-P[0])
        n.normalize(); e=n.orthogonal().normalized(); q=n.cross(e); L=[]
        for p in P:
            an=(round(p.x,2),round(p.y,2),round(p.z,2),round(n.x,1),round(n.y,1),round(n.z,1),mal,round(en,1))
            if an not in onb:
                d=c-p; o=p+d*min(.4,.16/max(d.length,1e-6))+n*.012; s=0
                for x,y,z in Y:
                    h=T.ray_cast(o,e*x+q*y+n*z,1.6)
                    if h[0] is not None: s+=(1-h[3]/1.6)**.7
                ao=1-(1-max(.38,1-.95*s/len(Y)))*en
                if mal.endswith('_kes'): ao=max(ao,.82)                 # yaprak ışık geçirir
                if mal=='ozl_vitrin_isik': ao=.45+.55*ao
                onb[an]=ao
            ao=onb[an]; kd=1-.24*max(0,1-p.z/.8) if mal!='ozl_yaprak_kes' and abs(n.z)<.7 else 1; L.append((renk[0]*ao*kd,renk[1]*ao**1.05*kd*(.98 if kd<1 else 1),renk[2]*ao**1.12*kd*(.94 if kd<1 else 1),1))
        R.append(L)
    return R
def malzeme(ad):
    if ad in bpy.data.materials: return bpy.data.materials[ad]
    a=bpy.data.materials.new(ad); a.use_nodes=True; a.use_backface_culling=not ad.endswith('_kes'); t=a.node_tree; b=t.nodes['Principled BSDF']; g=t.nodes.new('ShaderNodeTexImage'); g.image=bpy.data.images.load(DOKU+ad+'.png',check_existing=True); c=t.nodes.new('ShaderNodeVertexColor'); c.layer_name='Renk'; x=t.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; t.links.new(g.outputs[0],x.inputs[6]); t.links.new(c.outputs[0],x.inputs[7]); t.links.new(x.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.9; b.inputs['Specular IOR Level'].default_value=.25
    if ad.endswith('_kes'): t.links.new(g.outputs[1],b.inputs['Alpha'])
    return a
def kur(ad):
    g,d,fn=YAP[ad]; m=M(ad,g,d); fn(m); R=ortam(m); me=bpy.data.meshes.new('ozl_'+ad); vs,fs=[],[]
    for P,*_ in m.Y: fs.append(tuple(range(len(vs),len(vs)+len(P)))); vs+=[tuple(p) for p in P]
    me.from_pydata(vs,[],fs); ml=sorted({y[2] for y in m.Y}); [me.materials.append(malzeme(a)) for a in ml]; me.uv_layers.new(name='UVMap'); me.color_attributes.new('Renk','BYTE_COLOR','CORNER'); uv=me.uv_layers['UVMap']; rk=me.color_attributes['Renk']; k=0
    for i,(P,u,mal,_,yum) in enumerate(m.Y):
        me.polygons[i].material_index=ml.index(mal); me.polygons[i].use_smooth=yum
        for j in range(len(P)): uv.data[k].uv=u[j]; rk.data[k].color=R[i][j]; k+=1
    me.color_attributes.active_color_index=0; me.update(); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=list({v for f in bm.faces if f.smooth for v in f.verts}),dist=1e-4)
    for e in bm.edges:
        if len(e.link_faces)==2 and e.calc_face_angle(0)>math.radians(38): e.smooth=False
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(me); bm.free(); me.validate(); o=bpy.data.objects.new('ozl_'+ad,me); bpy.context.scene.collection.objects.link(o)
    uc=sum(len(p.vertices)-2 for p in me.polygons); y=max(v.co.z for v in me.vertices); return o,m,uc,y,ml
def disa(o,yol):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.export_scene.fbx(filepath=yol,use_selection=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=True,use_mesh_modifiers=True,add_leaf_bones=False,bake_anim=False,path_mode='STRIP',mesh_smooth_type='OFF',colors_type='SRGB',object_types={'MESH'})
def uret(L):
    os.makedirs(CIK,exist_ok=True); os.makedirs(GEC,exist_ok=True); yol=KOK+'/Tools/harita/ozel.json'; J=json.load(open(yol)) if os.path.exists(yol) else {}
    for ad in L:
        bpy.ops.wm.read_factory_settings(use_empty=True); o,m,uc,y,ml=kur(ad); disa(o,CIK+'ozl_'+ad+'.fbx'); bpy.ops.wm.save_as_mainfile(filepath=GEC+ad+'.blend',compress=False)
        J[ad]=dict(g=m.g,d=m.d,y=round(y,2),noktalar={k:[round(x,3) for x in v] for k,v in m.nok.items()},tabelalar=m.tab); b=[round(v,2) for v in (*[min(q.co[i] for q in o.data.vertices) for i in range(3)],*[max(q.co[i] for q in o.data.vertices) for i in range(3)])]; PROF is not None and (print('   ',sorted(PROF.items(),key=lambda q:-q[1])[:9]),PROF.clear()); print('OZL',ad,'üçgen',uc,'malzeme',ml,'kutu',b,flush=True)
    J={k:J[k] for k in YAP if k in J}; json.dump(J,open(yol,'w'),ensure_ascii=False,indent=1)
def oniz(a):
    """çıktı, kamera xyz, bakış xyz, odak, yapılar (id:x:y:rz)"""
    cik=a[0]; k=V([float(v) for v in a[1:4]]); b=V([float(v) for v in a[4:7]]); odak=float(a[7]); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; J=json.load(open(KOK+'/Tools/harita/ozel.json')); uvy=KOK+'/Assets/Resources/Data/tabela_uv.json'
    T=json.load(open('/root/almanci_kaynak/ozl_blend/tabela_onizleme.json')) if os.path.exists('/root/almanci_kaynak/ozl_blend/tabela_onizleme.json') else {}
    for q in a[8:]:
        p=q.split(':'); ad=p[0]; x,y=float(p[1]),float(p[2]); rz=math.radians(float(p[3])) if len(p)>3 else 0
        with bpy.data.libraries.load(GEC+ad+'.blend') as (s,h): h.objects=['ozl_'+ad]
        o=h.objects[0]; sc.collection.objects.link(o); o.location=(x,y,0); o.rotation_euler.z=rz
        for i,t in enumerate(J[ad]['tabelalar']):
            u=T.get(ad,[None]*99)[i]
            if not u: continue
            f=F(t['x'],t['y'],math.cos(math.radians(t['ry'])),math.sin(math.radians(t['ry']))); me=bpy.data.meshes.new('t'); me.from_pydata([tuple(f.p(c*t['g']/2,t['z']+e*t['h']/2,.04)) for c,e in ((-1,-1),(1,-1),(1,1),(-1,1))],[],[(0,1,2,3)]); l=me.uv_layers.new(); X,Y,w,h_=u
            for j,(c,e) in enumerate(((0,0),(1,0),(1,1),(0,1))): l.data[j].uv=(X+w*c,Y+h_*e)
            mt=bpy.data.materials.get('Tabela')
            if not mt: mt=bpy.data.materials.new('Tabela'); mt.use_nodes=True; g=mt.node_tree.nodes.new('ShaderNodeTexImage'); g.image=bpy.data.images.load(KOK+'/Assets/Textures/tabela_atlas.png'); mt.node_tree.links.new(g.outputs[0],mt.node_tree.nodes['Principled BSDF'].inputs['Base Color'])
            me.materials.append(mt); to=bpy.data.objects.new('t',me); to.parent=o; sc.collection.objects.link(to)
    for mt in bpy.data.materials:                                # arka yüz ayıklama Unity'deki gibi görünsün
        if mt.name.startswith('ozl_') and not mt.name.endswith('_kes'): t=mt.node_tree; out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL'); s=out.inputs[0].links[0].from_socket; g=t.nodes.new('ShaderNodeNewGeometry'); x=t.nodes.new('ShaderNodeMixShader'); tr=t.nodes.new('ShaderNodeBsdfTransparent'); t.links.new(g.outputs['Backfacing'],x.inputs[0]); t.links.new(s,x.inputs[1]); t.links.new(tr.outputs[0],x.inputs[2]); t.links.new(x.outputs[0],out.inputs[0])
    me=bpy.data.meshes.new('yer'); me.from_pydata([(-80,-80,-.01),(80,-80,-.01),(80,80,-.01),(-80,80,-.01)],[],[(0,1,2,3)]); y=bpy.data.objects.new('yer',me); sc.collection.objects.link(y); mt=bpy.data.materials.new('yer'); mt.use_nodes=True; t=mt.node_tree; g=t.nodes.new('ShaderNodeTexImage'); g.image=bpy.data.images.load(DOKU+'ozl_tas.png'); c=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.6,.6,1); hs=t.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value=.55; hs.inputs['Saturation'].default_value=.5; t.links.new(c.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],g.inputs[0]); t.links.new(g.outputs[0],hs.inputs['Color']); t.links.new(hs.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color']); me.materials.append(mt)
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree.nodes; sk=n.new('ShaderNodeTexSky'); sk.sky_type='NISHITA'; sk.sun_disc=False; sk.sun_elevation=math.radians(42); sk.sun_rotation=math.radians(150); w.node_tree.links.new(sk.outputs[0],n['Background'].inputs[0]); n['Background'].inputs[1].default_value=.16
    l=bpy.data.lights.new('g','SUN'); l.energy=3.6; l.angle=.02; l.color=(1,.93,.82); s=bpy.data.objects.new('g',l); s.rotation_euler=(math.radians(50),0,math.radians(-34)); sc.collection.objects.link(s)
    kc=bpy.data.cameras.new('k'); kc.lens=odak; ko=bpy.data.objects.new('k',kc); ko.location=k; ko.rotation_euler=(b-k).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(ko); sc.camera=ko; sc.render.engine='CYCLES'; sc.cycles.samples=14; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.cycles.transparent_max_bounces=32; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.45
    gx,gy=[int(v) for v in os.environ.get('BOYUT','1100x620').split('x')]; sc.render.resolution_x,sc.render.resolution_y=gx,gy; sc.render.image_settings.file_format='JPEG'; sc.render.image_settings.quality=88; sc.render.filepath=cik; bpy.ops.render.render(write_still=True)
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
G=[[]]
for q in a: G.append([]) if q=='+' else G[-1].append(q)
for i,g in enumerate(G):
    if g and g[0]=='oniz': oniz(g[1:])
    elif g or len(G)==1: uret(list(YAP) if not g or g==['hepsi'] else g)
