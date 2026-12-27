"""Ortak hareket kitaplığı: CMU mocap'ten yeniden hedeflenen + elle yazılan 22 klip → Assets/Models/Karakter/animasyon.fbx
Çalıştırma: blender -b -P Tools/blender/hareket.py [-- klip ...] ; önizleme: -- [klip ...] --onizle kisi.blend klasör [--aci 72]
Klipler ortak iskelette 'dünya dönüşü farkı' olarak üretilir (insan.py: herkesin kemik yönü aynı, boyu farklı). Yalnız dönüş + Kalca konumu yazılır.
Mocap: mocap.cs.cmu.edu (CMU Graphics Lab; NSF EIA-0196217 desteğiyle), B. Hahne'nin BVH çevirisi, github.com/una-dinosauria/cmu-mocap. Eksik dosyalar kendiliğinden iner (MOCAP klasörü)."""
import sys
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import numpy as np, math, os
# ───────────── dördey (w,x,y,z) ─────────────
rad=math.radians
def V(*a): return np.array(a,float)
def bir(v): v=np.asarray(v,float); return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def qc(a,b):
    a,b=np.broadcast_arrays(a,b); w,x,y,z=np.moveaxis(a,-1,0); W,X,Y,Z=np.moveaxis(b,-1,0)
    return np.stack([w*W-x*X-y*Y-z*Z,w*X+x*W+y*Z-z*Y,w*Y-x*Z+y*W+z*X,w*Z+x*Y-y*X+z*W],-1)
def qt(a): return a*np.array([1,-1,-1,-1.])
def qv(q,v):
    v=np.asarray(v,float); u=q[...,1:]; t=2*np.cross(u,np.broadcast_to(v,np.broadcast_shapes(u.shape,v.shape))); return v+q[...,:1]*t+np.cross(u,t)
def qe(eks,der):
    """Eksen + derece → dördey."""
    a=np.radians(np.asarray(der,float))/2; e=bir(eks); return np.concatenate([np.cos(a)[...,None],np.sin(a)[...,None]*e],-1)
def qeu(x,y=0,z=0):
    """Dünya eksenli eğim: x öne, y yana, z dönüş (derece)."""
    x,y,z=np.broadcast_arrays(*(np.asarray(i,float) for i in(x,y,z))); return qc(qe((0,0,1),z),qc(qe((0,1,0),y),qe((1,0,0),x)))
def qara(a,b):
    """a yönünü b yönüne götüren en kısa dönüş."""
    a,b=np.broadcast_arrays(bir(a),bir(b)); w=1+(a*b).sum(-1,keepdims=True); return bir(np.concatenate([np.maximum(w,1e-6),np.cross(a,b)],-1))
def qs(a,b,t):
    a,b=np.broadcast_arrays(a,b); t=np.asarray(t,float); t=t[...,None] if t.ndim else t; d=(a*b).sum(-1,keepdims=True); b=np.where(d<0,-b,b); d=np.minimum(np.abs(d),1); o=np.arccos(d); s=np.sin(o); k=s<1e-4
    s=np.where(k,1,s); return bir(np.where(k,a*(1-t)+b*t,(np.sin((1-t)*o)*a+np.sin(t*o)*b)/s))
def surekli(q):
    q=q.copy()
    for i in range(1,len(q)): q[i]=np.where((q[i]*q[i-1]).sum(-1,keepdims=True)<0,-q[i],q[i])
    return q
def yumusat(a,s,dongu=False):
    """Zaman ekseninde Gauss (kare)."""
    if s<=0: return a
    r=int(math.ceil(s*3)); g=np.exp(-.5*(np.arange(-r,r+1)/s)**2); g/=g.sum(); n=len(a); i=np.arange(-r,n+r)
    if dongu: p=a[i%n]
    else:
        p=a[np.clip(i,0,n-1)].copy(); m=min(r,n-1)
        for k in range(1,m+1): p[r-k]=2*a[0]-a[k]; p[n-1+r+k]=2*a[-1]-a[-1-k]
    return sum(g[k]*p[k:k+n] for k in range(2*r+1))
def qyumusat(q,s,dongu=False): 
    q=surekli(q)
    if dongu and (q[0]*q[-1]).sum()<0 and q.ndim==2: 
        n=len(q); u=np.concatenate([q,-q,q]); return bir(yumusat(u,s))[n:2*n]*-1
    return bir(yumusat(q,s,dongu and q.ndim==2))
def adim(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
# ───────────── iskelet (Orhan ölçüsü; dönüşler dünya farkı olduğu için her kişide çalışır) ─────────────
KOLAC=rad(27); KD={'L':V(math.sin(KOLAC),0,-math.cos(KOLAC)),'R':V(-math.sin(KOLAC),0,-math.cos(KOLAC))}
J0=dict(Kok=(0,0,0),Kalca=(0,.0051,.9805),Bel=(0,.0263,1.0328),Gogus=(0,.0347,1.1621),Boyun=(0,-.0114,1.4986),Kafa=(0,-.042,1.5893),OmuzL=(.0228,-.0255,1.4231),UstKolL=(.1784,-.0147,1.3959),OnKolL=(.2894,-.0147,1.178),ElL=(.4009,-.0147,.9592),UylukL=(.1138,.0051,.9305),BaldirL=(.1138,.0051,.527),AyakL=(.1138,.0051,.0901))
ATA=dict(Kok=None,Kalca='Kok',Bel='Kalca',Gogus='Bel',Boyun='Gogus',Kafa='Boyun')
for y in'LR': ATA.update({'Omuz'+y:'Gogus','UstKol'+y:'Omuz'+y,'OnKol'+y:'UstKol'+y,'El'+y:'OnKol'+y,'Uyluk'+y:'Kalca','Baldir'+y:'Uyluk'+y,'Ayak'+y:'Baldir'+y})
for k in list(J0):
    if k[-1]=='L' and k!='Kok': J0[k[:-1]+'R']=(-J0[k][0],)+J0[k][1:]
B=list(ATA); I={k:i for i,k in enumerate(B)}; J={k:np.array(v,float) for k,v in J0.items()}
class Hr:
    """Hareket: D[kare,kemik,4] dünya dönüş farkı, h[kare,3] kalça konumu."""
    def __init__(s,D,h): s.D=np.array(D,float); s.h=np.array(h,float)
    @staticmethod
    def bos(n,h=None): D=np.zeros((n,len(B),4)); D[...,0]=1; return Hr(D,np.tile(J['Kalca'] if h is None else h,(n,1)))
    def __len__(s): return len(s.D)
    def kop(s): return Hr(s.D,s.h)
    def __getitem__(s,i): return Hr(s.D[i],s.h[i])
    def L(s):
        """Yerel fark (ata dönüşü çıkarılmış)."""
        r=s.D.copy()
        for k,a in ATA.items():
            if a: r[:,I[k]]=qc(qt(s.D[:,I[a]]),s.D[:,I[k]])
        return r
    @staticmethod
    def yerel(L,h):
        D=L.copy()
        for k,a in ATA.items():
            if a: D[:,I[k]]=qc(D[:,I[a]],L[:,I[k]])
        return Hr(D,h)
    def fk(s,j=None):
        j=j or J; P={'Kok':np.zeros_like(s.h),'Kalca':s.h}
        for k,a in ATA.items():
            if k not in P: P[k]=P[a]+qv(s.D[:,I[a]],j[k]-j[a])
        return P
    def don(s,k,q,ust=True):
        """Kemiği dünya dönüşüyle çevir; çocuklar birlikte döner."""
        L=s.L(); L[:,I[k]]=qc(qt(s.D[:,I[ATA[k]]]),qc(q,s.D[:,I[k]])); s.D=Hr.yerel(L,s.h).D; return s
    def ekle(s,k,q):
        """Yerel (ata eksenli) ek dönüş."""
        L=s.L(); L[:,I[k]]=qc(q,L[:,I[k]]); s.D=Hr.yerel(L,s.h).D; return s
def karis(a,b,w,kem=None):
    """w: 0→a, 1→b (kare başına). kem verilirse yalnız o kemikler (yerel uzayda)."""
    w=np.broadcast_to(np.asarray(w,float),(len(a),)); La,Lb=a.L(),b.L(); m=np.array([1. if kem is None or k in kem else 0. for k in B]); L=qs(La,Lb,w[:,None]*m[None]); return Hr.yerel(L,a.h*(1-w[:,None])+b.h*w[:,None] if kem is None or 'Kalca' in kem else a.h)
# ───────────── ters kinematik ─────────────
UZ={'UstKol':np.linalg.norm(J['OnKolL']-J['UstKolL']),'OnKol':np.linalg.norm(J['ElL']-J['OnKolL']),'Uyluk':np.linalg.norm(J['BaldirL']-J['UylukL']),'Baldir':np.linalg.norm(J['AyakL']-J['BaldirL'])}
def _iki(S,T,a,b,kutup,azami=.998):
    d=T-S; u=np.linalg.norm(d,axis=-1,keepdims=True); c=np.clip(u,abs(a-b)+.01,(a+b)*azami); e=d/np.maximum(u,1e-6); x=(a*a-b*b+c*c)/(2*c); r=np.sqrt(np.maximum(a*a-x*x,0)); k=kutup-(kutup*e).sum(-1,keepdims=True)*e; k=bir(k); M=S+e*x+k*r; return M,S+e*c
def bacak_ik(s,y,T,ayak=None,kutup=None):
    P=s.fk(); S=P['Uyluk'+y]; du=s.D[:,I['Uyluk'+y]]; k0=P['Baldir'+y]-(S+P['Ayak'+y])/2+.08*qv(s.D[:,I['Kalca']],V(0,-1,0)) if kutup is None else np.broadcast_to(kutup,S.shape); M,E=_iki(S,T,UZ['Uyluk'],UZ['Baldir'],k0)
    a=s.D[:,I['Ayak'+y]].copy(); f=qv(du,V(0,-1,0)); u=bir(M-S); q1=qc(qara(qv(du,V(0,0,-1)),u),du)
    # dizin öne bakması: burulmayı diz düzlemine çevir
    pl=M-(S+E)/2; pn=np.linalg.norm(pl,axis=-1,keepdims=True); on=qv(q1,V(0,-1,0)); on=bir(on-(on*u).sum(-1,keepdims=True)*u); hed=bir(pl-(pl*u).sum(-1,keepdims=True)*u); w=np.clip(pn[...,0]/.06,0,1); q1=qs(q1,qc(qara(on,hed),q1),w)
    s.D[:,I['Uyluk'+y]]=q1; s.D[:,I['Baldir'+y]]=qc(qara(qv(q1,V(0,0,-1)),E-M),q1); s.D[:,I['Ayak'+y]]=a if ayak is None else ayak; return s
def el_yonu(y,parmak,avuc):
    """Parmak yönü ve avuç içi yönünden elin dünya dönüşü."""
    i=1 if y=='L' else -1; p0=KD[y]; a0=bir(np.cross(V(0,-1,0),p0))*i; a0=a0 if a0[0]*i<0 else -a0
    p=bir(parmak); a=np.asarray(avuc,float); a=bir(a-(a*p).sum(-1,keepdims=True)*p); p,a=np.broadcast_arrays(p,a)
    R=np.stack([p,a,np.cross(p,a)],-1)@np.stack([p0,a0,np.cross(p0,a0)],-1).T; return mat_q(R)
def mat_q(R):
    t=np.trace(R,axis1=-2,axis2=-1); q=np.stack([1+t,1+R[...,0,0]-R[...,1,1]-R[...,2,2],1-R[...,0,0]+R[...,1,1]-R[...,2,2],1-R[...,0,0]-R[...,1,1]+R[...,2,2]],-1); k=q.argmax(-1); r=np.empty(R.shape[:-2]+(4,))
    a,b,c=R[...,2,1]-R[...,1,2],R[...,0,2]-R[...,2,0],R[...,1,0]-R[...,0,1]; d,e,f=R[...,0,1]+R[...,1,0],R[...,0,2]+R[...,2,0],R[...,1,2]+R[...,2,1]
    S=[np.stack([q[...,0],a,b,c],-1),np.stack([a,q[...,1],d,e],-1),np.stack([b,d,q[...,2],f],-1),np.stack([c,e,f,q[...,3]],-1)]
    for i in range(4): r=np.where((k==i)[...,None],S[i],r) if i else S[0].copy()
    return bir(r)
def kol_ik(s,y,T,dirsek,el=None,w=1.):
    """Bileği T'ye götür; dirsek: dirseğin baktığı dünya yönü; el: elin dünya dönüşü; w: mevcutla karışım."""
    P=s.fk(); S=P['UstKol'+y]; T=np.broadcast_to(T,S.shape); M,E=_iki(S,T,UZ['UstKol'],UZ['OnKol'],np.broadcast_to(np.asarray(dirsek,float),S.shape),.995); g=s.D[:,I['Gogus']]
    q1=qc(qara(qv(g,KD[y]),M-S),g); f=E-M; q2=qc(qara(qv(q1,KD[y]),f),q1); eski=s.kop(); e=eski.D[:,I['El'+y]] if el is None else np.broadcast_to(el,q1.shape)
    q3=qc(qara(qv(e,KD[y]),f),e); u=bir(f); fr=qc(q3,qt(q2)); bur=2*np.degrees(np.arctan2((fr[...,1:]*u).sum(-1),fr[...,0])); bur=np.degrees(np.unwrap(np.radians(bur))); bur-=360*np.round(np.median(bur)/360); q2=qc(qe(u,.6*bur),q2)   # el burulmasının çoğu ön kola
    if el is None: e=q2
    s.D[:,I['UstKol'+y]],s.D[:,I['OnKol'+y]],s.D[:,I['El'+y]]=q1,q2,e
    if np.any(np.asarray(w)<1): s.D=karis(eski,s,w,['UstKol'+y,'OnKol'+y,'El'+y]).D
    return s
# ───────────── CMU BVH ─────────────
MOCAP=os.environ.get('MOCAP','/root/almanci_kaynak/hareket/cmu')
ES=dict(Kalca='Hips',Bel='Spine',Gogus='Spine1',Boyun='Neck1',Kafa='Head')
for y,a in(('L','Left'),('R','Right')): ES.update({'Omuz'+y:a+'Shoulder','UstKol'+y:a+'Arm','OnKol'+y:a+'ForeArm','El'+y:a+'Hand','Uyluk'+y:a+'UpLeg','Baldir'+y:a+'Leg','Ayak'+y:a+'Foot'})
UCU=dict(UstKol='OnKol',OnKol='El',Uyluk='Baldir',Baldir='Ayak')
_bel={}
def bvh(ad):
    """120 fps BVH → bizim iskelette 30 fps Hr (dünya dönüşü farkı; T duruşu ilk kare)."""
    if ad in _bel: return _bel[ad].kop()
    yol=f'{MOCAP}/{ad}.bvh'
    if not os.path.exists(yol):
        import subprocess; os.makedirs(MOCAP,exist_ok=True); subprocess.run(['curl','-sf','-o',yol,f"https://raw.githubusercontent.com/una-dinosauria/cmu-mocap/master/data/{int(ad.split('_')[0]):03d}/{ad}.bvh"],check=True)
    t=open(yol,errors='replace').read().split('MOTION'); yig=[]; ek=[]; son=None
    for s in t[0].split('\n'):
        w=s.split()
        if not w: continue
        if w[0] in('ROOT','JOINT'): ek.append([w[1],yig[-1] if yig else None,None,0]); son=len(ek)-1
        elif w[0]=='End': son=None
        elif w[0]=='{': yig.append(son)
        elif w[0]=='}': yig.pop()
        elif w[0]=='OFFSET' and son is not None: ek[son][2]=np.array(w[1:4],float)
        elif w[0]=='CHANNELS': ek[son][3]=int(w[1])
    s=t[1].strip().split('\n'); X=np.array(' '.join(s[2:]).split(),float).reshape(int(s[0].split()[1]),-1); G,P,ix={},{},0; X=np.concatenate([X[:1],X[1::4]])
    for ad2,a,o,n in ek:
        c=X[:,ix:ix+n]; ix+=n; r=c[:,-3:]; q=qc(qc(qe((0,0,1),r[:,0]),qe((0,1,0),r[:,1])),qe((1,0,0),r[:,2]))
        if a is None: G[ad2],P[ad2]=q,c[:,:3]
        else: u=ek[a][0]; G[ad2]=qc(G[u],q); P[ad2]=P[u]+qv(G[u],o)
    ce=lambda v: np.stack([v[...,0],-v[...,2],v[...,1]],-1); G={k:np.concatenate([q[:,:1],ce(q[:,1:])],-1) for k,q in G.items()}; P={k:ce(p) for k,p in P.items()}
    m=len(X)-1; r=Hr.bos(m)
    for k,b in ES.items():
        D=qc(G[b][1:],qt(G[b][0]))
        if k[:-1] in UCU: u=UCU[k[:-1]]+k[-1]; D=qc(D,qara(J[u]-J[k],P[ES[u]][0]-P[b][0]))
        if k[:-1]=='El': D=qc(D,qara(KD[k[-1]],V(1 if k[-1]=='L' else -1,0,0)))
        r.D[:,I[k]]=D
    bac=np.linalg.norm(P['LeftLeg'][0]-P['LeftUpLeg'][0])+np.linalg.norm(P['LeftFoot'][0]-P['LeftLeg'][0]); r.s=(UZ['Uyluk']+UZ['Baldir'])/bac
    m0=(P['LeftUpLeg'][1:]+P['RightUpLeg'][1:])/2*r.s; r.h=m0-qv(r.D[:,I['Kalca']],(J['UylukL']+J['UylukR'])/2-J['Kalca']); r.D=surekli(r.D); _bel[ad]=r; z=r.kop(); return z
def yonel(s,yon=None):
    """Yüzü -Y'ye çevir (yon: verilen yürüyüş yönü yerine kalça ortalaması), başı orijine al."""
    if yon is None: f=qv(s.D[:,I['Kalca']],V(0,-1,0)).mean(0)+qv(s.D[:,I['Gogus']],V(0,-1,0)).mean(0)
    else: f=yon
    q=qara(V(f[0],f[1],0),V(0,-1,0)); s.D=surekli(qc(q,s.D)); s.D[:,0]=V(1,0,0,0); s.h=qv(q,s.h); return s
KOK=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../..'))
TUM=[k for k in B if k!='Kok']; GOVDE=['Bel','Gogus','Boyun','Kafa','OmuzL','OmuzR']; KOL=lambda y:['Omuz'+y,'UstKol'+y,'OnKol'+y,'El'+y]
DUR={'L':(V(.128,-.035,.0901),9),'R':(V(-.122,.03,.0901),-11)}   # ortak ayakta duruş: bütün ayakta klipler aynı yere basar
TOPUK,TABAN,BURUN=V(0,.055,-.0901),V(0,-.13,-.0901),V(0,-.195,-.0890)
NOT={}   # klip → denetim bilgisi (hız, temas...)
# ───────────── yardımcılar ─────────────
def ornek(s,n,dongu=False):
    """n kareye yeniden örnekle (döngüde son kare = ilk kareden bir önce)."""
    m=len(s); t=np.arange(n)*(m/n if dongu else (m-1)/(n-1)); i=np.floor(t).astype(int); f=t-i; j=(i+1)%m if dongu else np.minimum(i+1,m-1); return Hr(qs(s.D[i],s.D[j],f[:,None]*np.ones((1,len(B)))),s.h[i]*(1-f[:,None])+s.h[j]*f[:,None])
def ayna(s):
    r=s.kop(); 
    for k in B: r.D[:,I[k]]=s.D[:,I[k[:-1]+{'L':'R','R':'L'}[k[-1]] if k[-1] in'LR' and k!='Kok' else k]]*V(1,1,-1,-1)
    r.h=s.h*V(-1,1,1); return r
def _oz(s):
    P=s.fk(); F=np.concatenate([(P[k]-s.h*V(1,1,0))*(1.6 if k[:2]=='El' else 1) for k in TUM],1); return np.concatenate([F,np.gradient(F,axis=0)*7],1)
def kapat(s,a,n,g=12):
    """a..a+n penceresini, başından önceki karelere çapraz geçişle dikişsiz döngü yapar."""
    g=min(g,a); r=s[slice(a,a+n)]
    if g>1: w=np.zeros(n); w[n-g:]=adim(0,1,(np.arange(g)+1)/(g+1)); o=Hr(np.concatenate([r.D[:n-g],s.D[a-g:a]]),np.concatenate([r.h[:n-g],s.h[a-g:a]])); r=karis(r,o,w)
    return r
def dongu(ad,a,b,lo,hi,g=14,ay=False,duz=1.):
    """a..b arasında en iyi kapanan pencere."""
    s=yonel(bvh(ad)); s=ayna(s) if ay else s; s.D=np.stack([qyumusat(s.D[:,i],duz) for i in range(len(B))],1); s.h=yumusat(s.h,duz); F=_oz(s); e=[(np.sqrt(((F[i]-F[i+n])**2).mean()),i,n) for i in range(max(a,g),b-lo) for n in range(lo,min(hi,b-i-1)+1)]; e=min(e); NOT.setdefault('_kaynak',{})[ad]=(e[1],e[2],round(e[0],4)); return yonel(kapat(s,e[1],e[2],g))
def iz(kare,n,dng=False):
    """{kare:değer} → n karelik yumuşak eğri (tekdüze kübik; aynı değerli komşu anahtarlar tam sabit kalır)."""
    t=np.array(sorted(kare),float); y=np.array([np.atleast_1d(np.asarray(kare[k],float)) for k in sorted(kare)])
    if dng: t=np.concatenate([t[-2:]-n,t,t[:2]+n]) if len(t)>1 else np.array([-n,0,n],float); y=np.concatenate([y[-2:],y,y[:2]]) if len(y)>1 else np.repeat(y,3,0)
    if len(t)==1: return np.repeat(y,n,0)
    h=np.diff(t)[:,None]; d=np.diff(y,axis=0)/h; m=np.zeros_like(y); w1,w2=2*h[1:]+h[:-1],h[1:]+2*h[:-1]; ay=d[:-1]*d[1:]>0; m[1:-1]=np.where(ay,(w1+w2)/(w1/np.where(ay,d[:-1],1)+w2/np.where(ay,d[1:],1)),0)
    x=np.arange(n,dtype=float); i=np.clip(np.searchsorted(t,x,'right')-1,0,len(t)-2); u=np.clip((x-t[i])/h[i,0],0,1)[:,None]; H=h[i]; return (2*u**3-3*u*u+1)*y[i]+(u**3-2*u*u+u)*H*m[i]+(-2*u**3+3*u*u)*y[i+1]+(u**3-u*u)*H*m[i+1]
def egim(kare,n,dng=False): e=iz(kare,n,dng); return qeu(e[:,0],e[:,1],e[:,2])
def gog(s,p,k='Gogus'):
    """Dinlenme duruşu koordinatındaki noktayı kemikle birlikte taşı."""
    P=s.fk(); return P[k]+qv(s.D[:,I[k]],np.asarray(p,float)-J[k])
def kafa_duz(s,egik=0,k=1.):
    """Baş ortalama karşıya baksın (oyunda bakış kodla ekleniyor)."""
    f=qv(s.D[:,I['Kafa']],V(0,-1,0)).mean(0); u=qv(s.D[:,I['Kafa']],V(0,0,1)).mean(0); q=mat_q(np.stack([np.cross(bir(u-bir(f)*(u@bir(f))),-bir(f))*-1,-bir(f),bir(u-bir(f)*(u@bir(f)))],-1)); q=qt(q); q=qs(V(1,0,0,0),q,k)
    s.D[:,I['Boyun']]=qc(qs(V(1,0,0,0),q,.5),s.D[:,I['Boyun']]); s.D[:,I['Kafa']]=qc(qc(qeu(egik),q),s.D[:,I['Kafa']]); return s
def uzan(s,y,T,dirsek,el,w,yay=0.):
    """Kolu bulunduğu yerden hedefe elin izlediği yol üzerinden götür (dönüş karışımı kolu savurmasın). yay: yol ortasında yükselme."""
    n=len(s); w=np.broadcast_to(np.asarray(w,float),(n,)); P=s.fk(); A=P['El'+y]; T=np.broadcast_to(T,A.shape); u=w[:,None]; d0=bir(P['OnKol'+y]-(P['UstKol'+y]+A)/2+1e-4*V(0,1,0)); hed=A*(1-u)+T*u+V(0,-.6,.8)*(yay*np.sin(np.pi*u)); e=qs(s.D[:,I['El'+y]],np.broadcast_to(el,(n,4)),w); r=kol_ik(s.kop(),y,hed,bir(d0*(1-u)+bir(np.broadcast_to(dirsek,A.shape))*u),e); s.D=karis(s,r,adim(0,.22,w),KOL(y)).D; return s
_nf=None
def nefes(n,siddet=1.,tur=None,faz=0):
    """Mocap ayakta durma kaydından gövde salınımı + solunum: {kemik: yerel fark}, kalça kayması."""
    global _nf
    if _nf is None: _nf=dongu('77_02',14,230,140,175,g=20,duz=1.5)
    s=ornek(_nf,n,True); L=np.roll(s.L(),faz,0); r={}
    for k in GOVDE+['Kalca']: q=L[:,I[k]]; o=bir((q*np.sign((q*q[:1]).sum(-1,keepdims=True))).mean(0)); r[k]=qs(V(1,0,0,0),qc(qt(o),q),siddet*np.ones(n))
    tur=tur or max(1,round(n/105)); f=2*np.pi*(np.arange(n)/n*tur); so=(np.sin(f)+.25*np.sin(2*f))*.5
    r['Gogus']=qc(qeu(-1.3*so),r['Gogus']); r['Kafa']=qc(qeu(.9*so),r['Kafa'])
    for y,i in(('L',1),('R',-1)): r['Omuz'+y]=qc(qeu(0,-1.6*i*so,0),r['Omuz'+y])
    h=np.roll(s.h-s.h.mean(0),faz,0)*siddet; return r,h
def nefesle(s,siddet=1.,kem=GOVDE,faz=0):
    r,h=nefes(len(s),siddet,faz=faz); L=s.L()
    for k in kem: L[:,I[k]]=qc(L[:,I[k]],r[k])
    return Hr.yerel(L,s.h+h*V(.6,.6,.3)*(1 if 'Kalca' in kem else 0))
def dur(s,ayak=None,z=-.016,kx=1.,ky=1.,oy=0.):
    """Ayakları ortak duruşa çivile; kalça mocap'teki ağırlık aktarımını sürdürsün."""
    P=s.fk(); f=(P['AyakL']+P['AyakR'])/2; h=(s.h-f); h=h-h.mean(0); a=ayak or DUR; m=(a['L'][0]+a['R'][0])/2; s.h=np.stack([m[0]+h[:,0]*kx,m[1]+.012+oy+h[:,1]*ky,J['Kalca'][2]+z+h[:,2]],-1); return bas(s,a)
def bas(s,a,yer=None):
    """Ayak hedeflerine bacak IK; ulaşılmıyorsa kalçayı yumuşakça indir. a[y]=(ayak bileği konumu/izi, yön derece | dönüş)."""
    n=len(s); acik=np.zeros(n)
    for y in'LR':
        S=s.fk()['Uyluk'+y]; T=np.broadcast_to(a[y][0],S.shape); d=T-S; yat=np.linalg.norm(d[:,:2],axis=1); L=(UZ['Uyluk']+UZ['Baldir'])*.992; acik=np.maximum(acik,np.sqrt(np.maximum(d[:,2]**2,0))-np.sqrt(np.maximum(L*L-yat**2,.01)))
    acik=np.maximum(acik,0)
    if acik.max()>0: 
        dn=getattr(s,'dng',True); g=np.max([np.roll(acik,i) if dn else acik[np.clip(np.arange(n)+i,0,n-1)] for i in range(-2,3)],0); s.h[:,2]-=np.maximum(yumusat(g[:,None],1.5,dn)[:,0],acik)
    for y in'LR':
        q=a[y][1]; q=np.broadcast_to(qeu(0,0,q) if np.ndim(q)==0 else q,(n,4)); bacak_ik(s,y,np.broadcast_to(a[y][0],(n,3)),q)
    return s
def _zarf(s,p,pay):
    """Noktayı göğüs/göbek elipsinin dışına itme vektörü."""
    P=s.fk(); K,G=I['Kalca'],I['Gogus']; a=qv(qt(s.D[:,K]),p-P['Kalca'])+J['Kalca']; b=qv(qt(s.D[:,G]),p-P['Gogus'])+J['Gogus']; w=adim(1.02,1.24,b[:,2]); q=a[:,:2]*(1-w[:,None])+b[:,:2]*w[:,None]; z=a[:,2]*(1-w)+b[:,2]*w
    alt=adim(.92,.78,z); rx=.198*(1-w)+.178*w+pay; ry=(.185*(1-alt)+.135*alt)*(1-w)+.130*w+pay; c=np.stack([0*w,(-.062*(1-alt)-.02*alt)*(1-w)-.022*w],-1); d=q-c; f=np.sqrt((d[:,0]/rx)**2+(d[:,1]/ry)**2); it=np.where(((f<1)&(z<1.44)&(z>.62))[:,None],d*(1/np.maximum(f,.15)-1)[:,None],0); it=np.concatenate([it,0*it[:,:1]],1); return qv(s.D[:,K],it)*(1-w[:,None])+qv(s.D[:,G],it)*w[:,None]
def ayir(s,y,ek=0.,dng=True,pay=(.052,.05,.05)):
    """Dirsek/bilek/el gövdeye girmesin: üst kolu yana aç, bileği dışarı it. ek: sabit yana açma (derece)."""
    i=1 if y=='L' else -1; n=len(s)
    if ek: P=s.fk(); al=1-adim(-.75,-.2,bir(P['OnKol'+y]-P['UstKol'+y])[:,2]); s.don('UstKol'+y,qe(qv(s.D[:,I['Gogus']],V(0,1,0)),-i*ek*al))
    for _ in range(3):
        P=s.fk(); d=_zarf(s,P['OnKol'+y],pay[0]); 
        if np.abs(d).max()>1e-4: d=yumusat(d,1.5,dng)*1.15; s.don('UstKol'+y,qara(P['OnKol'+y]-P['UstKol'+y],P['OnKol'+y]+d-P['UstKol'+y]))
        P=s.fk(); el=P['El'+y]+qv(s.D[:,I['El'+y]],KD[y]*.09); d=_zarf(s,P['El'+y],pay[1]); e=_zarf(s,el,pay[2]); u=np.where((np.linalg.norm(e,axis=1)>np.linalg.norm(d,axis=1))[:,None],e,d)
        if np.abs(u).max()>1e-4:
            u=yumusat(u,1.5,dng)*1.15; T=P['El'+y]+u; dy=P['OnKol'+y]-(P['UstKol'+y]+P['El'+y])/2+.03*V(i,.5,0); h=s.D[:,I['El'+y]].copy(); kol_ik(s,y,T,dy,h)
    return s
AV={y:qv(el_yonu(y,KD[y],V(1,0,0)*(1 if y=='R' else -1)),V(0,0,0))+bir(np.cross(np.cross(KD[y],V(1 if y=='R' else -1,0,0)),KD[y])) for y in'LR'}   # dinlenmede avuç içi yönü
def el_canli(s,y,geri=22,don=.55,hedef=None,azami=70,dng=True):
    """Kaldırılmış elin bileğini diriltir (mocap'te parmak yok, el sarkık kalıyor) ve avucu yarı içe/yukarı çevirir."""
    i=1 if y=='L' else -1; h=I['El'+y]; o=I['OnKol'+y]; P=s.fk(); f=bir(P['El'+y]-P['OnKol'+y]); w=adim(-.80,-.15,f[:,2]); a=qv(s.D[:,h],AV[y]); m=np.broadcast_to(V(-i*.75,-.25,.75) if hedef is None else V(*hedef),a.shape)
    a1=bir(a-(a*f).sum(-1,keepdims=True)*f); m1=bir(m-(m*f).sum(-1,keepdims=True)*f); ac=np.degrees(np.arctan2((np.cross(a1,m1)*f).sum(-1),(a1*m1).sum(-1))); ac=np.clip(yumusat(np.clip(ac,-150,150)[:,None],2,dng)[:,0]*don,-azami,azami)*w
    s.D[:,h]=qc(qe(f,ac),s.D[:,h]); s.D[:,o]=qc(qe(f,ac*.55),s.D[:,o]); p=qv(s.D[:,h],KD[y]); a=qv(s.D[:,h],AV[y]); s.D[:,h]=qc(qe(np.cross(p,-a),geri*w),s.D[:,h]); return s
def son(s,dng=True,sig=.6):
    for i in range(len(B)): s.D[:,i]=qyumusat(s.D[:,i],sig,dng) if dng is not None else s.D[:,i]
    return s
# ───────────── yürüyen bant ─────────────
def bant(s,n,hiz,ad,egik=0,tepe=0.,esik=.055,adimkat=None):
    """Tek çevrimlik mocap → n karede verilen hızda yerinde yürüyüş; basan ayak bantta kaymaz."""
    m=len(s); yol=s.yol; v0=np.linalg.norm(yol)*30/m; q=qara(V(yol[0],yol[1],0),V(0,-1,0)); s.D=qc(q,s.D); s.D[:,0]=V(1,0,0,0); s.h=qv(q,s.h); y=np.arange(m)[:,None]/m*qv(q,V(yol[0],yol[1],0)); s.h=s.h-y; s.h[:,:2]-=s.h[:,:2].mean(0); s=ornek(s,n,True); dt=1/30; v0=v0*m/n
    P=s.fk(); r={}; kat=hiz/v0; bilgi={}; zem=min(P['AyakL'][:,2].min(),P['AyakR'][:,2].min())
    for y_ in'LR':
        i=I['Ayak'+y_]; D=s.D[:,i]; A=P['Ayak'+y_].copy(); A[:,1]*=kat; f=qv(D,V(0,-1,0)); yon=np.degrees(np.arctan2(f[:,0],-f[:,1])); fi=np.degrees(np.arcsin(np.clip(-f[:,2],-1,1)))
        sol=[A+qv(D,t) for t in(TOPUK,TABAN)]; z=np.minimum(sol[0][:,2],sol[1][:,2]); z=z-np.sort(z)[:3].mean(); ok=np.zeros(n,bool)
        for t in sol: vy=(np.roll(t[:,1],-1)-np.roll(t[:,1],1))/(2*dt); ok|=(np.abs(vy-hiz)<.42*hiz)&(t[:,2]-min(sol[0][:,2].min(),sol[1][:,2].min())<esik)
        # en uzun çevrimsel aralık
        en=(0,0)
        for a in range(n):
            if ok[a] and not ok[a-1]:
                u=0
                while u<n and (ok[(a+u)%n] or (u<n-1 and ok[(a+u+1)%n])): u+=1
                en=max(en,(u,a))
        u,a=en; k=(a+np.arange(u))%n; F0=np.median(fi[k][int(u*.35):int(u*.6)+1]) if u>4 else 0; fi=fi-F0; Fi=fi.copy(); fk=np.sign(fi)*np.maximum(np.abs(fi)-2.,0); fk[k[int(u*.3):max(int(u*.3)+1,int(u*.55))]]*=.0; fk=yumusat(fk[:,None],.8,True)[:,0]; yk=np.mean(yon[k]); xk=np.mean(A[k,0]); t=np.arange(u)*dt
        def konum(fd,yy):
            """Eğik basan ayakta bilek: topuk ya da taban yerde."""
            piv=np.where((fd>0)[:,None],BURUN*V(1,1,0)+TABAN*V(0,0,1)*.99,TOPUK); Q=qc(qeu(0,0,-yy if False else yk*1.),qeu(fd)); Yq=qeu(0,0,yk); return qv(Yq,piv)-qv(Q,piv)+V(0,0,.0901)*0,Q
        of,Qk=konum(fk[k],yk); p0=np.mean((A[k,1]-of[:,1]-hiz*t)[int(u*.15):max(int(u*.15)+1,int(u*.85))]); T=np.empty((n,3)); Q=qc(qeu(0,0,0*yk),qc(D,qeu(-F0))); H=np.stack([np.full(u,xk),p0+hiz*t,np.full(u,.0901)],-1)+of
        A[:,2]+=.0901-np.median(A[k,2]-of[:,2]); T[:]=A; T[k]=H; d0=H[0]-A[k[0]]; d1=H[-1]-A[k[-1]]; b=n-u; g=adim(0,1,(np.arange(b)+1)/(b+1))[:,None]; sk=(a+u+np.arange(b))%n; T[sk]=A[sk]+d1*(1-g)+d0*g
        wq=np.zeros(n); wq[k]=1; e0=min(4,b//3)
        for j in range(e0): wq[sk[j]]=wq[sk[-1-j]]=adim(0,1,1-(j+1)/(e0+1))
        Q2=np.empty((n,4)); fq=fk; Q2=qc(qeu(0,0,yk),qeu(fi)); Q2[k]=Qk; Q=qs(Q,Q2,wq)
        for _ in range(2):
            zz=np.min([(T+qv(Q,t))[:,2] for t in(TOPUK,TABAN,BURUN)],0); T[:,2]+=np.where(wq>=1,0,np.maximum(.004-zz,0)+np.where((zz<.02)&(wq<1),0,0))
        r[y_]=(T,Q); bilgi[y_]=(int(a),int(u))
    s.h[:,2]+=J['Kalca'][2]-.022+tepe-s.h[:,2].mean(); s.h[:,1]+=J['Kalca'][1]; s.dng=True; bas(s,r); kafa_duz(s,egik,.8); NOT[ad]=dict(hiz=hiz,temas=bilgi,kare=n,cevrim=round(n/30,3)); return s
def cevrim(ad,a,n,duz=.7):
    """Yürüyüş/koşu kaydından bir tam çevrim; artık hatayı çevrime yay, yolu sakla."""
    s=yonel(bvh(ad)); s.D=np.stack([qyumusat(s.D[:,i],duz) for i in range(len(B))],1); yol=(s.h[a+n]-s.h[a]); r=s[slice(a,a+n)]; e=qc(s.D[a],qt(s.D[a+n])); t=np.arange(n)/n; r.D=qc(qs(np.broadcast_to(V(1,0,0,0),(n,len(B),4)),e[None],(t[:,None]*np.ones((1,len(B))))),r.D); r.h[:,2]-=yol[2]*t; r.yol=yol*V(1,1,0); return r
def yuru():
    s=bant(cevrim('07_02',35,33),35,1.30,'yuru',tepe=.004)
    s.ekle('Gogus',qeu(-2.5)); s.ekle('Bel',qeu(-1.5)); s.ekle('Kafa',qeu(3))   # dayı yürüyüşü: göğüs hafif geride
    for y in'LR': ayir(s,y,9)
    return son(s)
def kos():
    s=bant(cevrim('16_45',5,21,.5),18,5.4,'kos',tepe=.0,esik=.09)
    for y in'LR': ayir(s,y,4)
    return son(s,True,.4)
def tasi():
    s=bant(cevrim('08_01',18,30),24,2.4,'tasi',tepe=-.02); s.ekle('Bel',qeu(-4)); s.ekle('Gogus',qeu(-4)); s.ekle('Kafa',qeu(6)); f=np.arange(24)/24*2*np.pi
    for k,o in(('Bel',.5),('Gogus',.35)): L=s.L(); q=L[:,I[k]]; m=bir(q.mean(0)); L[:,I[k]]=qs(m,q,o*np.ones(24)); s=Hr.yerel(L,s.h)
    for y,i in(('L',1),('R',-1)): s.ekle('Omuz'+y,qeu(0,0,0)); kol_ik(s,y,V(i*.205,-.325,.945),V(i*.75,.75,-.35),el_yonu(y,V(-i*.22,-1,.05),V(0,-.05,1)))   # koli kodla (0,.98,.5)'e sabitleniyor: eller altından tutar
    NOT['tasi']['not']='koli sabit'; return s
# ───────────── ayakta ─────────────
def temel(n,siddet=1.,faz=0):
    """Mocap bekleme duruşu, n karelik döngü."""
    nefes(30); s=ornek(_nf,n,True); s.D=np.roll(s.D,faz,0); s.h=np.roll(s.h,faz,0); s=kafa_duz(s,-3)
    f=2*np.pi*np.arange(n)/n*max(1,round(n/105)); so=(np.sin(f)+.25*np.sin(2*f))*.5; s.ekle('Gogus',qeu(-1.3*so)); s.ekle('Kafa',qeu(.9*so))
    for y,i in(('L',1),('R',-1)): s.ekle('Omuz'+y,qeu(0,-1.8*i*so,0))
    s.D[:,I['Kalca']]=qs(V(1,0,0,0),s.D[:,I['Kalca']],.7*np.ones(n)); return dur(s,kx=1.6,ky=.8)
def idle():
    s=temel(160)
    for y in'LR': ayir(s,y,8)
    return son(s)
def konus1(): s=dur(kafa_duz(dongu('80_14',235,433,110,170))); [(ayir(s,y,8 if y=='L' else 3),el_canli(s,y)) for y in'LR']; return son(s)
def konus2(): s=dur(kafa_duz(dongu('19_08',30,300,110,170))); [(ayir(s,y,3),el_canli(s,y)) for y in'LR']; return son(s)
def konus_heyecan(): s=dur(kafa_duz(dongu('80_48',80,262,90,150,duz=1.3))); [(ayir(s,y,4),el_canli(s,y,20,.5)) for y in'LR']; return son(s)
def gul(): s=dur(kafa_duz(dongu('80_44',36,215,80,150,duz=1.7),-4,.8)); [(ayir(s,y,3),el_canli(s,y,12,.35)) for y in'LR']; return son(s)
def el_salla():
    s=dur(kafa_duz(dongu('143_25',26,100,36,72,ay=True))); [ayir(s,y,8 if y=='L' else 0) for y in'LR']; el_canli(s,'R',24,.85,(.15,-1,.1)); return son(s)
def telefon():
    s=dur(kafa_duz(dongu('80_14',235,433,120,170,ay=True))); n=len(s); s.ekle('Kafa',qeu(3,-5,0)); s.ekle('Kafa',egim({0:(0,0,0),30:(2,0,4),62:(-1,0,-3),95:(3,1,2)},n,True)); s.ekle('OmuzR',qeu(0,9,0))
    k=gog(s,V(-.150,-.105,1.525),'Kafa'); kol_ik(s,'R',k,V(-.75,-.35,-.8),qc(s.D[:,I['Kafa']],el_yonu('R',V(.10,.35,1),V(1,.15,-.05)))); ayir(s,'L',8); el_canli(s,'L'); return son(s)
def omuz_silk():
    a=yonel(bvh('141_21')); a.D=np.stack([qyumusat(a.D[:,i],.8) for i in range(len(B))],1); a=kafa_duz(a); m=len(a); t=np.concatenate([np.linspace(6,27,20),np.full(22,27.)+np.sin(np.linspace(0,3.1,22))*2.5,np.linspace(27,min(56,m-1),34)]); i=np.floor(t).astype(int); f=t-i; a=Hr(qs(a.D[i],a.D[np.minimum(i+1,m-1)],f[:,None]*np.ones((1,len(B)))),a.h[i]); n=112; b=temel(n,faz=0); p=len(t); c=b.kop(); c.D[10:10+p]=a.D; c.D[10+p:]=a.D[-1:]; a=dur(c); w=adim(0,16,np.arange(n))*(1-adim(82,106,np.arange(n))); a.dng=False; b.dng=False
    s=karis(b,a,w); e=iz({0:0,14:0,26:1,44:.9,60:0},n)[:,0]
    for y,i in(('L',1),('R',-1)): s.ekle('Omuz'+y,qeu(0,-13*i*e,0))
    s.ekle('Kafa',qeu(-4*e,9*e,0)); P=s.fk()
    for y,i in(('L',1),('R',-1)): uzan(s,y,gog(s,V(i*.40,-.27,1.17)),V(i*.5,.6,-.6),el_yonu(y,V(i*.55,-.8,.05),V(i*.15,-.25,1)),e*.85)
    s.dng=False; bas(s,DUR); [ayir(s,y,8,False) for y in'LR']; return son(s,False)
def sasir():
    n=112; s=temel(n); s.dng=False; e=lambda k: egim(k,n)
    s.ekle('Kalca',e({0:(0,0,0),3:(2,0,0),10:(-4,0,3),30:(-3,0,3),70:(0,0,0)})); s.ekle('Bel',e({0:(0,0,0),3:(3,0,0),10:(-8,0,3),26:(-6,0,3),60:(3,0,0),95:(0,0,0)})); s.ekle('Gogus',e({0:(0,0,0),3:(4,0,0),10:(-9,0,4),28:(-6,0,4),60:(4,0,-2),95:(0,0,0)}))
    s.ekle('Boyun',e({0:(0,0,0),4:(-5,0,0),12:(6,0,-4),40:(4,0,0),95:(0,0,0)})); s.ekle('Kafa',e({0:(0,0,0),4:(-6,0,0),12:(7,0,-5),30:(5,0,-4),42:(2,0,9),50:(2,0,-9),58:(2,0,7),66:(3,0,-5),80:(0,0,0)}))
    s.h+=iz({0:(0,0,0),3:(0,0,-.012),10:(0,.045,-.03),28:(0,.035,-.02),70:(0,0,0)},n); om=iz({0:0,3:0,9:1,30:.8,60:0},n)[:,0]
    for y,i in(('L',1),('R',-1)): s.ekle('Omuz'+y,qeu(0,-15*i*om,0))
    P=s.fk(); tit=np.sin(np.arange(n)*1.25)*.008*om
    for y,i in(('L',1),('R',-1)):
        ge=0 if y=='R' else 2; w=iz({0:0,2+ge:0,11+ge:1,32:1,(96 if y=='R' else 58):0},n)[:,0]; hed=gog(s,V(i*.27,-.36,1.36)); hed[:,2]+=tit; el=np.broadcast_to(el_yonu(y,V(i*.18,-.35,.95),V(-i*.1,-1,-.25)),(n,4))
        if y=='R':   # sağ el sonra başa gider: "vay be"
            g=iz({0:0,34:0,48:1,70:1,92:.4,100:0},n)[:,0:1]; bas_=gog(s,V(-.165,-.150,1.66),'Kafa'); hed=hed*(1-g)+bas_*g; el=qs(el,qc(s.D[:,I['Kafa']],el_yonu('R',V(.62,-.05,.75),V(.65,.55,-.45))),g[:,0])
        uzan(s,y,hed,V(i*.8,.35,-.55),el,w)
    bas(s,DUR); [ayir(s,y,8,False) for y in'LR']; return son(s,False,.5)
def alkis():
    n=64; k=8; s=temel(n); s.ekle('Gogus',egim({0:(3,0,3),20:(1,1,-2),42:(4,-1,-3)},n,True)); s.ekle('Kalca',egim({0:(1,1,1),32:(1,-1,-1)},n,True)); s.ekle('Kafa',egim({0:(-2,2,-4),32:(-4,-2,5)},n,True)); bas(s,DUR)
    f=(np.arange(n)%k)/k; gen=np.array([1,.85,1.1,.95,.8,1.05,.9,1.0])[np.arange(n)//k]; ac=np.where(f<.62,np.sin(np.clip(f/.62,0,1)*np.pi/2)**.8,1-(np.maximum(f-.62,0)/.38)**1.6)*gen; ac=np.where(f==0,0,ac); yk=.012*np.sin(np.arange(n)/n*4*np.pi)
    s.h[:,2]+=.004*np.cos(2*np.pi*np.arange(n)/n*4)-.004; bas(s,DUR); s.ekle('Kafa',qeu(1.5*np.cos(2*np.pi*np.arange(n)/n*4)))
    c=V(0,-.43,1.25); 
    for y,i in(('L',1),('R',-1)):
        el=el_yonu(y,bir(V(-i*.30,-1,.50) if y=='L' else V(-i*.42,-.95,.30)),bir(V(-1,.05,.42)*1 if y=='L' else V(1,.0,-.42))); av=qv(el,KD[y])*.075; no=np.array([-1,0,.42]) if y=='L' else np.array([1,0,-.42]); no=bir(no); ge=(.030+.085*ac*(1.25 if y=='R' else .75))
        T=gog(s,c)-av-no*ge[:,None]+V(0,0,1)*yk[:,None]; kol_ik(s,y,T,V(i*1.,.15,-.55),el)
    return s
def hava_at():
    """Göbek önde, bel geride, sol el kemerde, sağ elde anahtar şıngırdatma. Baş sonu aynı: istenirse döngü olur."""
    n=120; s=temel(n); d=lambda k: egim(k,n,True); s.ekle('Kalca',qeu(-9)); s.ekle('Bel',qeu(-6)); s.ekle('Gogus',qeu(-3)); s.ekle('Boyun',qeu(7)); s.ekle('Kafa',qeu(3))
    s.ekle('Kalca',d({0:(0,0,0),30:(-1,2,5),75:(0,-2,-5)})); s.ekle('Gogus',d({0:(0,0,2),34:(-2,0,7),78:(-1,0,-6)})); s.ekle('Kafa',d({0:(-2,0,0),18:(-5,2,14),44:(-3,3,18),62:(-4,0,-4),84:(-6,-3,-16),104:(-3,-2,-12)}))
    s.h+=V(0,-.072,0)+iz({0:(0,0,0),30:(.022,-.008,0),75:(-.026,.004,0)},n,True); f=np.arange(n)/30*2*np.pi; hz=1.5
    kemer=gog(s,V(.262,-.105,1.06),'Kalca'); kol_ik(s,'L',kemer,V(1,.55,.05),qc(s.D[:,I['Kalca']],el_yonu('L',V(-.62,-.62,-.50),V(-.75,.55,.15)))); s.ekle('OmuzL',qeu(0,-4,0))
    salla=np.sin(f*hz); q=el_yonu('R',np.stack([.12+.10*salla,-.60+0*f,.62+.10*np.cos(f*hz)],-1),np.stack([.75+.25*salla,.0*f+.15,-.3+.2*np.cos(f*hz)],-1)); T=gog(s,V(-.275,-.325,1.235))+np.stack([.018*np.cos(f*hz),.0*f,.016*np.sin(f*hz)],-1)+iz({0:(0,0,0),40:(-.02,-.01,.035),85:(.02,.01,-.02)},n,True)
    s.ekle('OmuzR',qeu(0,3,0)); kol_ik(s,'R',T,V(-.55,.35,-1),q); bas(s,DUR); return son(s,True,.4)
def yaslan():
    """Kollar göğüs altında kavuşturulmuş, ağırlık tek bacakta, hafif öne yaslı: korkuluğa dirsek dayamış da görünür, kapı önünde de durur."""
    n=150; s=temel(n); a={'L':(V(.175,-.115,.0901),26),'R':(V(-.085,.03,.0901),-10)}; s.h+=V(-.055,.030,-.018); s.ekle('Kalca',qeu(4,-6,4)); s.ekle('Bel',qeu(3,4,0)); s.ekle('Gogus',qeu(4,4,-4)); s.ekle('Boyun',qeu(-4)); s.ekle('Kafa',qeu(-6,-2,0)); s.ekle('Kafa',egim({0:(0,0,0),40:(1,0,12),70:(0,1,9),105:(2,0,-11),132:(1,0,-5)},n,True))
    kol_ik(s,'R',gog(s,V(-.030,-.250,1.205)),V(-1,.12,-.42),qc(s.D[:,I['Gogus']],el_yonu('R',V(1,.02,.10),V(-.05,1,-.1)))); kol_ik(s,'L',gog(s,V(.020,-.305,1.232)),V(1,.12,-.42),qc(s.D[:,I['Gogus']],el_yonu('L',V(-1,.16,-.10),V(-.1,1,.25)))); return son(bas(s,a),True,.4)
def el_op():
    """Eğil, eli al, öp (~.8 sn), alna koy (~1.3 sn), doğrul (1.9 sn)."""
    n=72; s=temel(n); s.dng=False; e=lambda k: egim(k,n)
    s.ekle('Kalca',e({0:(0,0,0),12:(14,0,0),24:(30,0,0),40:(26,0,0),58:(2,0,0),66:(0,0,0)})); s.ekle('Bel',e({0:(0,0,0),12:(8,0,0),24:(19,0,0),40:(15,0,0),58:(1,0,0),66:(0,0,0)})); s.ekle('Gogus',e({0:(0,0,0),12:(5,0,0),24:(15,0,0),40:(12,0,0),58:(1,0,0),66:(0,0,0)}))
    s.ekle('Boyun',e({0:(0,0,0),12:(-8,0,0),24:(8,0,0),34:(12,0,0),44:(10,0,0),58:(0,0,0)})); s.ekle('Kafa',e({0:(0,0,0),12:(-10,0,0),23:(-4,0,0),28:(2,0,0),36:(16,0,0),44:(14,0,0),58:(0,0,0)})); s.h+=iz({0:(0,0,0),12:(0,.02,-.01),24:(0,.085,-.045),40:(0,.075,-.035),60:(0,0,0)},n)
    dud=gog(s,V(0,-.215,1.545),'Kafa'); aln=gog(s,V(0,-.205,1.685),'Kafa'); al=np.broadcast_to(V(-.02,-.52,.98),(n,3)); g=iz({0:0,10:0,21:1,60:1},n); g2=iz({0:0,27:0,36:1,60:1},n); hed=al*(1-g)+dud*g; hed=hed*(1-g2)+aln*g2
    kd=s.D[:,I['Kafa']]; w=iz({0:0,3:0,13:1,44:1,62:0},n)[:,0]; E=lambda y,i: qs(np.broadcast_to(el_yonu(y,V(-i*.25,-1,-.05),V(-i*.2,-.1,1)),(n,4)),qc(kd,el_yonu(y,V(-i*.95,-.45,.05),V(i*.1,.25,1))),g[:,0]); el=E('R',-1); T=hed-qv(el,KD['R'])*.095
    s.ekle('OmuzR',e({0:(0,0,0),14:(0,2,8),44:(0,2,8),60:(0,0,0)})); uzan(s,'R',T,V(-.9,.25,-.65),el,w)
    elL=E('L',1); TL=hed-qv(elL,KD['L'])*.115+V(.015,0,-.028); wl=iz({0:0,6:0,17:1,42:1,60:0},n)[:,0]; uzan(s,'L',TL,V(.9,.25,-.65),elL,wl)
    bas(s,DUR); [ayir(s,y,8,False) for y in'LR']; return son(s,False,.5)
def el_uzat():
    """Avuç yukarı ikram: uzat, "al al" diye iki kez dürt, uzatılmış halde bekle."""
    n=120; s=temel(n); s.dng=False; e=lambda k: egim(k,n); it=iz({0:0,28:0,34:1,42:.2,50:1,60:.1,84:.1,91:.9,101:.15,119:.15},n)[:,0]; g=iz({0:0,3:0,20:1},n)[:,0]
    s.ekle('Kalca',qeu(5*g+1.5*it,0,4*g)); s.ekle('Bel',qeu(5*g+2*it)); s.ekle('Gogus',qeu(5*g+2*it,0,7*g)); s.ekle('Boyun',qeu(-5*g)); s.ekle('Kafa',qeu(-13*g-2*it,6*g*(.6+.4*it),-8*g)); s.h[:,1]-=.03*g+.012*it; s.ekle('OmuzR',qeu(0,2*g,9*g+3*it))
    el=el_yonu('R',np.stack([.10+0*g,-1+0*g,-.22+.10*it],-1),V(.18,-.25,1)); T=gog(s,V(-.13,-.02,1.19)); T=np.stack([T[:,0],-.525-.055*it,1.09+.035*it],-1); uzan(s,'R',T,V(-.55,.3,-1),el,g)
    uzan(s,'L',gog(s,V(.115,-.290,1.165)),V(.95,.2,-.5),qc(s.D[:,I['Gogus']],el_yonu('L',V(-1,-.02,.18),V(-.05,1,.1))),iz({0:0,6:0,26:1},n)[:,0],.05); bas(s,DUR); [ayir(s,y,8,False) for y in'LR']; return son(s,False,.5)
# ───────────── oturan ─────────────
SEK=dict(kalca=V(0,.055,.585),ayak={'L':(V(.150,-.385,.0901),10),'R':(V(-.160,-.36,.0901),-13)})
def oturus(n,siddet=1.,faz=0,geri=-5,bel=9):
    s=Hr.bos(n,SEK['kalca']); s.ekle('Kalca',qeu(geri-6)); s.ekle('Bel',qeu(bel)); s.ekle('Gogus',qeu(6)); s.ekle('Boyun',qeu(2)); s.ekle('Kafa',qeu(-5)); s=nefesle(s,siddet,faz=faz); m=dongu('14_31',352,440,60,84,g=10,duz=2.) if False else None
    s.ekle('Bel',egim({0:(0,0,0),n*.3:(1,1.2,1.5),n*.65:(-.8,-1,-1.5)},n,True)); return s
def otur_bas(s): return bas(s,SEK['ayak'])
DIZ={'L':(V(.190,-.215,.697),V(-.05,-1,-.16),V(-.12,.10,-1),V(1,.55,.1)),'R':(V(-.200,-.190,.697),V(.10,-1,-.16),V(.12,.10,-1),V(-1,.55,.1))}
def dizde(s,y,w=1.): T,p,a,d=DIZ[y]; return kol_ik(s,y,T,d,el_yonu(y,p,a),w)
def otur():
    n=160; s=oturus(n,1.2); s.ekle('Kafa',egim({0:(0,0,0),35:(1,0,9),70:(0,1.5,11),100:(2,0,-6),130:(1,-1,-9)},n,True)); otur_bas(s); [dizde(s,y) for y in'LR']; return son(s,True,.4)
def otur_cay():
    """İnce belliyi iki parmakla tutar, üfler, yudumlar, indirir."""
    n=165; s=oturus(n,1.); g=iz({0:0,38:0,56:1,84:1,104:0},n,True)[:,0]; s.ekle('Bel',qeu(2*g)); s.ekle('Gogus',qeu(3*g)); s.ekle('Kafa',egim({0:(0,0,-6),30:(3,0,-2),50:(9,0,0),60:(6,0,0),70:(-6,0,0),82:(-7,0,0),96:(2,0,3),130:(0,0,8)},n,True)); otur_bas(s); dizde(s,'L')
    agz=gog(s,V(0,-.215,1.525),'Kafa'); alt=gog(s,V(-.125,-.375,1.14)); ust=iz({0:(0,0,0),20:(0,0,.008),130:(0,-.01,-.006)},n,True); u=g[:,None]; hed=(alt+ust)*(1-u)+agz*u; hed[:,2]+=.03*np.sin(np.pi*g)
    tilt=iz({0:0,58:0,70:1,82:1,92:0},n,True)[:,0:1]; pr=bir(V(.55,-.62,.30)*(1-u)+(V(.80,-.10,.45)+V(.05,.25,.25)*tilt)*u); av=bir(V(.62,.55,-.15)*(1-u)+(V(.40,.85,-.35)+V(-.1,.1,-.5)*tilt)*u); el=el_yonu('R',pr,av); s.ekle('OmuzR',qeu(0,3*g,0)); kol_ik(s,'R',hed-qv(el,KD['R'])*.105,V(-1,.15,-.65),el); return son(s,True,.5)
def zar_at():
    """Avuçta salla (0-.45), .55 sn'de tavlaya bırak, bak, elini dizine indir."""
    n=90; s=oturus(n,1.); s.dng=False; e=lambda k: egim(k,n); s.ekle('Kalca',e({0:(0,0,0),12:(2,0,0),18:(9,0,0),40:(8,0,0),75:(0,0,0)})); s.ekle('Bel',e({0:(0,0,0),12:(-1,0,-3),18:(8,0,6),42:(7,0,3),75:(0,0,0)})); s.ekle('Gogus',e({0:(0,0,0),12:(-1,0,-6),18:(8,0,10),42:(6,0,4),75:(0,0,0)})); s.ekle('Kafa',e({0:(0,0,0),10:(4,0,3),18:(4,0,-10),30:(8,0,-6),44:(7,0,-4),50:(2,0,-3),56:(8,0,-3),62:(1,0,-2),75:(0,0,0)}))
    otur_bas(s); dizde(s,'L'); t=np.arange(n); sl=np.exp(-((t-8)/5.)**4); f=2*np.pi*t/4.2; el0=s.kop(); av1=gog(s,V(-.16,-.36,1.20))+np.stack([.012*np.sin(f)*sl,.02*np.cos(f)*sl,.032*np.sin(f)*sl],-1); at=np.broadcast_to(V(-.05,-.53,.865),(n,3)); g=iz({0:0,12:0,18:1,90:1},n); hed=av1*(1-g)+at*g+V(0,0,1)*iz({0:0,12:0,15:.05,18:0,24:.01,30:0},n)*.7
    pr=bir(V(.45,-.70,.45)*(1-g)+V(.10,-1,-.05)*g); av=bir(V(.80,.35,.25)*(1-g)+V(.35,-.35,-.75)*g); el=el_yonu('R',pr,av); el=qc(qe(V(0,1,0),16*np.sin(f+.6)*sl),el); dizde(s,'R'); w=iz({0:0,6:1,40:1,66:0},n)[:,0]; uzan(s,'R',hed-qv(el,KD['R'])*.05,V(-.9,.2,-.7),el,w)
    P=s.fk(); T=P['ElR'].copy(); T[:,2]=np.maximum(T[:,2],.697+np.sin(np.pi*np.clip(w,0,1))*.05); kol_ik(s,'R',T,V(-.95,.35,-.4),s.D[:,I['ElR']].copy()); return son(s,False,.4)
def direksiyon():
    """Araba koltuğu: kök, KoltukYeri'nde. Direksiyon göbeği yaklaşık (-.02,-.39,.54), yarıçap .18, eğim 62°."""
    n=150; s=Hr.bos(n,V(0,.115,.355)); s.ekle('Kalca',qeu(-20)); s.ekle('Bel',qeu(6)); s.ekle('Gogus',qeu(7)); s.ekle('Boyun',qeu(3)); s.ekle('Kafa',qeu(3)); s=nefesle(s,.8); c=V(-.02,-.39,.54); d=iz({0:0,22:5,45:-4,70:0,95:-7,118:3},n,True)[:,0]
    s.ekle('Gogus',qeu(0,0,-.3*d)); s.ekle('Kafa',egim({0:(0,0,0),20:(-1,0,3),48:(0,0,-2),66:(-2,1,22),76:(-2,1,20),92:(0,0,-3),125:(1,0,4)},n,True)); bas(s,{'L':(V(.135,-.60,.115),qc(qeu(0,0,8),qeu(-22))),'R':(V(-.115,-.635,.125),qc(qeu(0,0,-6),np.broadcast_to(qeu(1),(n,4))*1))})
    s.D[:,I['AyakR']]=qc(qeu(0,0,-6),qeu(iz({0:-30,40:-26,80:-32,115:-27},n,True)[:,0]))
    for y,a0 in(('L',72),('R',-38)):
        a=np.radians(a0+d); R=.18; yon=np.stack([np.sin(a),-.469*np.cos(a),.883*np.cos(a)],-1); g=c+R*yon; no=V(0,.883,.469); te=np.stack([np.cos(a),.469*np.sin(a),-.883*np.sin(a)],-1); i=1 if y=='L' else -1
        pr=bir(yon*.55-no*.75); av=bir(-no*.65-yon*.55); el=el_yonu(y,pr,av); kol_ik(s,y,g-pr*.070+no*.030+yon*.012,V(i*.8,.15,-.8) if y=='L' else V(i*.9,.1,-.5),el)
    return son(s,True,.4)
# ───────────── halay ─────────────
def halay():
    """8 vuruş, 118 bpm (122 kare): sağa bas-yanına çek-bas-sol tekme, sola bas-çek-bas-sağ tekme. Eller omuz hizasında yan komşuyla (.44 m) kenetli."""
    n=122; b=n/8; s=Hr.bos(n); s=nefesle(s,.5); t=np.arange(n); f=t/b; z0=.0901; g=.10
    # x yönü: karakterin sağı -X
    def ayak(yol): return iz({k*b+o:p for k,o,p in yol},n,True)
    r=-1; ax,cx,mx=.12,.34,.02
    R=ayak([(0,0,(-.12-.20,0,z0)),(0,.9*b,(-.32,0,z0)),(1.5,0,(-.32,0,z0)),(2,-1,(-.44,-.01,z0)),(2,4,(-.44,-.01,z0)),(4,.55*b-b,(-.44,-.01,z0)),(4.8,0,(-.44,-.01,z0)),(5,2,(-.20,.01,z0)),(5.9,0,(-.20,.01,z0)),(6.15,0,(-.20,.01,z0)),(6.6,0,(-.18,-.02,z0+.13)),(7,0,(-.14,-.36,z0+.21)),(7.45,0,(-.16,-.10,z0+.11))]) if False else None
    # açık anahtarlar: (vuruş, x, y, yükseklik); her vuruş başı bası
    def tr(k): return iz({v*b:(x,y,z0+h) for v,x,y,h in k},n,True)
    R=tr([(0,-.26,.0,0),(1.62,-.26,.0,0),(1.80,-.33,-.02,.07),(2,-.40,.0,0),(4.0,-.40,.0,0),(4.62,-.40,.0,0),(4.80,-.30,-.02,.06),(5,-.14,.0,0),(6.10,-.14,.0,0),(6.55,-.13,-.06,.15),(7.0,-.10,-.40,.22),(7.42,-.13,-.14,.13),(7.72,-.21,-.02,.07)])
    L=tr([(0,.06,.02,0),(.62,.06,.02,0),(.80,-.02,-.01,.06),(1,-.15,.02,0),(2.10,-.15,.02,0),(2.55,-.16,-.05,.15),(3.0,-.19,-.40,.22),(3.42,-.15,-.14,.13),(3.72,-.09,-.02,.07),(4,-.02,.02,0),(5.62,-.02,.02,0),(5.80,.04,-.02,.07),(6,.12,.0,0),(7.62,.12,.0,0),(7.82,.09,-.01,.05)]); 
    L[:,0]=np.where(L[:,0]<0,L[:,0],L[:,0]); cx=iz({0:-.20,b:-.23,2*b:-.33,3*b:-.37,4*b:-.12,5*b:-.10,6*b:.035,7*b:.075},n,True)[:,0]; ort=(cx.max()+cx.min())/2; cx=cx-ort; R[:,0]-=ort; L[:,0]-=ort
    zip_=.5-.5*np.cos(2*np.pi*(f-.12)); s.h=np.stack([cx,np.full(n,.012)+iz({0:0,2.4*b:0,3*b:.035,3.7*b:0,6.4*b:0,7*b:.035,7.7*b:0},n,True)[:,0],J['Kalca'][2]-.052+.032*zip_],-1)
    e=lambda k: egim({q*b:v for q,v in k.items()},n,True); s.ekle('Kalca',e({0:(1,-3,-5),1:(1,1,-2),2:(1,-4,-6),3:(-4,3,-4),4:(1,3,5),5:(1,-1,2),6:(1,4,6),7:(-4,-3,4)})); s.ekle('Bel',e({0:(2,2,2),2:(2,3,3),3:(-3,-2,2),4:(2,-2,-2),6:(2,-3,-3),7:(-3,2,-2)})); s.ekle('Gogus',e({0:(1,2,2),2:(1,2,3),3:(-3,0,1),4:(1,-2,-2),6:(1,-2,-3),7:(-3,0,-1)})); s.ekle('Kafa',e({0:(0,0,-10),2:(-2,-2,-13),3:(-4,0,-6),4:(0,0,9),6:(-2,2,13),7:(-4,0,6)})); s.ekle('Kafa',qeu(2.2*np.cos(2*np.pi*f)))
    def don(p,k):   # tekmede ayak ucu yukarı
        h=np.clip((p[:,2]-z0)/.22,0,1); return qc(qeu(0,0,k),qeu(-22*h*adim(.05,-.30,p[:,1])+16*h*adim(-.12,.0,p[:,1])))
    s.dng=True; bas(s,{'L':(L,don(L,10)),'R':(R,don(R,-10))}); kal=np.sin(2*np.pi*(f-.1))
    for y,i in(('L',1),('R',-1)): s.ekle('Omuz'+y,qeu(0,-(4+2*kal)*i,0)); T=np.stack([cx+i*.415,-.165+.018*np.cos(2*np.pi*f),1.345+.040*kal],-1); kol_ik(s,y,T,V(i*.55,.45,-1),el_yonu(y,V(i*.28,-.35,.9),V(-i*.15,-1,-.2)))
    NOT['halay']=dict(vurus=118,adim=dict(L=L,R=R)); return son(s,True,.4)
SIRA='idle yuru kos otur otur_cay konus1 konus2 konus_heyecan telefon el_salla halay hava_at el_op el_uzat tasi zar_at yaslan direksiyon sasir gul omuz_silk alkis'.split()
DONGU=set('idle yuru kos otur otur_cay konus1 konus2 konus_heyecan telefon el_salla halay tasi yaslan direksiyon alkis gul hava_at'.split())
def uret(ad):
    s=globals()[ad](); s.D=surekli(s.D); return s
# ───────────── Blender tarafı ─────────────
def iskelet_kur():
    """Küçük taşıyıcı ağ + 'Kemik' armatürü (insan.py ile aynı ad, yön, roll)."""
    import bpy
    from mathutils import Vector
    from insan import KEMIKLER
    j={k:Vector(v) for k,v in J.items()}; j.update(Cene=Vector((0,-.0578,1.5967)),KasSol=Vector((.0543,-.1268,1.6347)),KasSag=Vector((-.0543,-.1268,1.6347)),KapakSol=Vector((.0292,-.1251,1.6279)),KapakSag=Vector((-.0292,-.1251,1.6279)))
    ar=bpy.data.armatures.new('Kemik'); a=bpy.data.objects.new('Kemik',ar); bpy.context.scene.collection.objects.link(a); bpy.context.view_layer.objects.active=a; bpy.ops.object.mode_set(mode='EDIT'); coc=dict(Kalca='Bel',Bel='Gogus',Gogus='Boyun'); 
    for k,u,d in KEMIKLER:
        b=ar.edit_bones.new(k); y=k[-1]; n={'Kok':.15,'Boyun':.06,'Kafa':.2,'Cene':.08}.get(k) or ((j[coc[k]]-j[k]).length if k in coc else {'Omuz':.1,'UstKol':UZ['UstKol'],'OnKol':UZ['OnKol'],'El':.09,'Uyluk':UZ['Uyluk'],'Baldir':UZ['Baldir'],'Ayak':.13}.get(k[:-1],.03)); b.head=j[k]; b.tail=j[k]+d*n; b.align_roll(Vector((0,-1,0)) if abs(d[1])<.5 else Vector((0,0,1)))
        if u: b.parent=ar.edit_bones[u]
    bpy.ops.object.mode_set(mode='OBJECT'); me=bpy.data.meshes.new('Tasiyici'); r=.001; me.from_pydata([(0,0,0),(r,0,0),(0,r,0),(0,0,r)],[],[(0,1,2),(0,3,1),(1,3,2),(0,2,3)]); o=bpy.data.objects.new('Tasiyici',me); bpy.context.scene.collection.objects.link(o); o.vertex_groups.new(name='Kok').add([0,1,2,3],1,'REPLACE'); o.parent=a; m=o.modifiers.new('Kemik','ARMATURE'); m.object=a; return a,o
def yaz(a,ad,s,oran=None):
    """Hr → Blender eylemi. Kemik başına yalnız dönüş; konum yalnız Kalca'da. Cene/Kas/Kapak (kod sürüyor) ve Kok anahtarsız.
    oran: başka boydaki kişide önizleme için kalça oranı (Karakter.cs'nin yaptığı)."""
    import bpy
    ac=bpy.data.actions.new(ad); ac.use_fake_user=True; a.animation_data_create(); sl=ac.slots.new('OBJECT',a.name); a.animation_data.action=ac; a.animation_data.action_slot=sl; cb=ac.layers.new('Katman').strips.new(type='KEYFRAME').channelbag(sl,ensure=True); n=len(s); fr=np.arange(n,dtype=float)
    def egri(yol,i,v,g): f=cb.fcurves.new(yol,index=i); f.keyframe_points.add(n); f.keyframe_points.foreach_set('co',np.stack([fr,v],1).ravel()); f.keyframe_points.foreach_set('interpolation',[1]*n); f.update()
    L=s.L()
    for k in B:
        if k=='Kok': continue
        b=a.pose.bones[k]; b.rotation_mode='QUATERNION'; r=np.array(b.bone.matrix_local.to_quaternion()); q=surekli(qc(qc(qt(r),L[:,I[k]]),r))
        for i in range(4): egri(f'pose.bones["{k}"].rotation_quaternion',i,q[:,i],k)
        if k=='Kalca':
            k0=np.array(b.bone.head_local); h=s.h-J['Kalca'] if oran is None else (s.h-J['Kalca'])*oran; v=qv(qt(r),h)
            for i in range(3): egri(f'pose.bones["{k}"].location',i,v[:,i],k)
    ac.use_frame_range=True; ac.frame_start=0; ac.frame_end=n-1; ac.use_cyclic=ad in DONGU; return ac
def disa(a,o,yol):
    """Eski dışa aktarım ayarları; klip adı yalın, ölçek ve Kalca dışı konum eğrileri atılır."""
    import bpy
    from io_scene_fbx import export_fbx_bin as E
    asil=E.fbx_animations_do
    def yalin(*x,**y):
        r=asil(*x,**y)
        if not r: return r
        key,an,lay,ad,f0,f1=r; tut=set(B)-{'Kok'}
        for ok in list(an):
            d=an[ok][1]; isim=repr(ok).split('|')[-1].split('#')[-1].strip("'")   # B..#Kemik|B..#Kalca
            if isim not in tut: del an[ok]; continue
            for g in list(d):
                if 'Rotation' not in str(g) and not(isim=='Kalca' and 'Translation' in str(g)): del d[g]
            if not d: del an[ok]
        if len(an)<len(tut)-6: raise RuntimeError(f'{ad}: eğri eksik ({len(an)})')
        return key,an,lay,ad.split(b'|')[-1],f0,f1
    E.fbx_animations_do=yalin
    try:
        os.makedirs(os.path.dirname(yol),exist_ok=True); a.animation_data.action=None
        for b in a.pose.bones: b.matrix_basis.identity()
        bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); a.select_set(True); o.select_set(True); bpy.context.scene.render.fps=30
        bpy.ops.export_scene.fbx(filepath=yol,use_selection=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=False,mesh_smooth_type='OFF',use_armature_deform_only=False,add_leaf_bones=False,use_tspace=False,bake_anim=True,bake_anim_use_all_actions=True,bake_anim_use_all_bones=True,bake_anim_use_nla_strips=False,bake_anim_force_startend_keying=True,bake_anim_step=1,bake_anim_simplify_factor=.0,path_mode='STRIP')
    finally: E.fbx_animations_do=asil
# ───────────── denetim ─────────────
def olcum(ad,s,j=None,oran=1.):
    """Ayak kayması/zemin/dikiş/sarsıntı. j: başka kişinin eklemleri (kısa boy sınaması)."""
    j=j or J; h=j['Kalca']+(s.h-J['Kalca'])*oran; r=Hr(s.D,h); P=r.fk(j); n=len(s); v=NOT.get(ad,{}).get('hiz',0)*oran; dng=ad in DONGU; kay=[]; zem=9.; an=[]
    for y in'LR':
        bz=j['Ayak'+y][2]/J['Ayak'+y][2]; T=np.stack([P['Ayak'+y]+qv(s.D[:,I['Ayak'+y]],t*V(oran,oran,bz)) for t in(TOPUK,TABAN,BURUN)],1); zem=min(zem,T[...,2].min(),(P['Ayak'+y]+qv(s.D[:,I['Ayak'+y]],BURUN*V(oran,oran,bz)))[:,2].min())
        for t in(0,1,2):   # yerdeki her kesintisiz temas aralığında noktanın gezindiği mesafe
            p=T[:,t]; yer=p[:,2]<.006+(0 if oran==1 else max(0,T[...,2].min()))
            if v: a,u=NOT[ad]['temas'][y]; m=np.zeros(n,bool); m[(a+np.arange(u))%n]=1; yer&=m
            if ad=='halay': yer&=NOT['halay']['adim'][y][:,2]<.0915
            k=np.arange(n); i=0
            while i<n:
                if yer[i]:
                    e=i
                    while e+1<n and yer[e+1]: e+=1
                    q=p[i:e+1,:2]-V(0,v)*(k[i:e+1,None]/30); kay.append(np.linalg.norm(q-q[0],axis=1).max()); i=e+1
                else: i+=1
    w=2*np.degrees(np.arccos(np.clip(np.abs((s.D[1:]*s.D[:-1]).sum(-1)),0,1))); dik=2*np.degrees(np.arccos(np.clip(np.abs((s.D[0]*s.D[-1]).sum(-1)),0,1))) if dng else np.zeros(1); return dict(kayma=round(max(kay or[0])*100,2),zemin=round(zem*100,2),dikis=round(float(dik.max()/max(w.max(),1e-6)),2),enhizli=round(float(w.max()),1),kalca=round(float(h[:,2].min()),3))
def girinti(a,o,s,adim_=4):
    """Giydirilmiş ağda el/ön kol köşelerinin gövde ve bacağa girme derinliği (cm) + yere batma."""
    import bpy
    from mathutils.bvhtree import BVHTree
    g={v.index:v.name for v in o.vertex_groups}; bk=np.array([I.get(g[max(v.groups,key=lambda q:q.weight).group],I['Kafa']) if v.groups else 0 for v in o.data.vertices]); o.data.calc_loop_triangles(); tr=[tuple(t.vertices) for t in o.data.loop_triangles]; gv={I[k] for k in('Kalca','Bel','Gogus','UylukL','UylukR','BaldirL','BaldirR')}; tg=[t for t in tr if all(bk[i] in gv for i in t)]; tk=[t for t in tr if all(bk[i]==I['Kafa'] for i in t)]; el=[i for i in range(len(bk)) if B[bk[i]] in('ElL','ElR')]; kl=[i for i in range(len(bk)) if B[bk[i]] in('OnKolL','OnKolR')]; ay=[i for i in range(len(bk)) if B[bk[i]][:4]=='Ayak']; r=dict(el=(0,0),kol=(0,0),bas=(0,0),yer=(9,0)); S=bpy.context.scene
    for f in range(0,len(s),adim_):
        S.frame_set(f); e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=e.to_mesh(); c=[e.matrix_world@v.co for v in me.vertices]; bg=BVHTree.FromPolygons(c,tg); bs=BVHTree.FromPolygons(c,tk)
        for ad,ix,t in(('el',el,bg),('kol',kl,bg),('bas',el,bs)):
            for i in ix:
                q=t.find_nearest(c[i],.12)
                if q[0] is None or (c[i]-q[0]).dot(q[1])>=0: continue
                # gerçekten içeride mi: iki yönde de yüzeye çarpmalı
                if t.ray_cast(c[i],q[1],.4)[0] is None or t.ray_cast(c[i],-q[1],.6)[0] is None: continue
                if q[3]>r[ad][0]: r[ad]=(q[3],f)
        z=min(c[i].z for i in ay); r['yer']=min(r['yer'],(z,f)); e.to_mesh_clear()
    return {k:(round(v[0]*100,1),v[1]) for k,v in r.items()}
def serit(a,o,ad,s,yol,kare=6,aci=28,w=1500,h=530,orn=8,esya=None):
    """Film şeridi: kareler tek sahnede yan yana, tek render."""
    import bpy
    from mathutils import Vector
    S=bpy.context.scene; ek=[]; n=len(s); o.hide_render=True; ar=.92; fr=[int(round(i*(n-1)/(kare-1))) for i in range(kare)] if ad not in DONGU else [int(i*n/kare) for i in range(kare)]; r=rad(aci); c,si=math.cos(r),math.sin(r)
    for i,f in enumerate(fr):
        S.frame_set(f); d=bpy.context.evaluated_depsgraph_get(); m=bpy.data.meshes.new_from_object(o.evaluated_get(d),depsgraph=d); q=bpy.data.objects.new(f'_{i}',m); S.collection.objects.link(q); u=(i-(kare-1)/2)*ar; q.location=(u*c,u*si,0); ek.append(q)
        if esya: q=bpy.data.objects.new(f'_e{i}',esya); S.collection.objects.link(q); q.location=(u*c,u*si,0); ek.append(q)
    S.render.engine='CYCLES'; S.cycles.samples=orn; S.cycles.use_denoising=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.resolution_x,S.render.resolution_y=w,h
    if not S.world or S.world.name!='_W':
        W=bpy.data.worlds.new('_W'); W.use_nodes=True; W.node_tree.nodes['Background'].inputs[0].default_value=(.62,.74,.92,1); W.node_tree.nodes['Background'].inputs[1].default_value=.9; S.world=W; l=bpy.data.objects.new('_L',bpy.data.lights.new('_L','SUN')); l.data.energy=4; l.data.color=(1,.92,.8); l.data.angle=.03; l.rotation_euler=(.75,.1,-.35+0*r); S.collection.objects.link(l); me=bpy.data.meshes.new('_z'); me.from_pydata([(-9,-9,0),(9,-9,0),(9,9,0),(-9,9,0)],[],[(0,1,2,3)]); S.collection.objects.link(bpy.data.objects.new('_z',me)); k=bpy.data.objects.new('_K',bpy.data.cameras.new('_K')); S.collection.objects.link(k); S.camera=k; k.data.type='ORTHO'
    k=S.camera; k.data.ortho_scale=kare*ar; H=kare*ar*h/w; ge=Vector((si,-c,0)); k.location=ge*8+Vector((0,0,H/2-.12+8*math.tan(rad(6)))); k.rotation_euler=(rad(84),0,r); S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=88; S.render.filepath=yol; bpy.ops.render.render(write_still=True)
    for q in ek:
        m=q.data; bpy.data.objects.remove(q)
        if m.users==0: bpy.data.meshes.remove(m)
    o.hide_render=False
def ana():
    """-- [klipler] [--disa] [--onizle kisi.blend klasör [--aci d] [--kare n]] ; seçeneksiz: üret, ölç, FBX yaz."""
    import bpy
    ar=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; sec=lambda k,n=1: ar[ar.index(k)+1:ar.index(k)+1+n] if k in ar else None; kl=[x for x in ar if x in SIRA] or SIRA
    if '--onizle' in ar:
        yol,klas=sec('--onizle',2); bpy.ops.wm.open_mainfile(filepath=yol); a=bpy.data.objects['Kemik']; o=bpy.data.objects['Govde']; kisi=os.path.basename(yol)[:-6]; os.makedirs(klas,exist_ok=True); jj={k:np.array(a.data.bones[k].head_local) for k in B}; oran=float(np.linalg.norm(jj['Kalca'])/np.linalg.norm(J['Kalca']))
        for ad in kl:
            s=uret(ad); yaz(a,'_'+ad,s,oran); m=olcum(ad,s,jj,oran); g=girinti(a,o,s,max(1,len(s)//24)); print('OLCUM',kisi,ad,m,g,flush=True)
            aci=float(sec('--aci')[0]) if '--aci' in ar else (72 if ad in('yuru','kos','tasi','otur','otur_cay','direksiyon','el_op','zar_at') else 28)
            if '--olc' not in ar: serit(a,o,ad,s,f'{klas}/{kisi}_{ad}.jpg',int((sec('--kare') or [6])[0]),aci)
        return
    bpy.ops.wm.read_factory_settings(use_empty=True); a,o=iskelet_kur(); kot=[]
    for ad in kl:
        s=uret(ad); yaz(a,ad,s); m=olcum(ad,s); print('KLIP %-14s %3d kare %.2f sn %s'%(ad,len(s),len(s)/30,m)); 
        if m['kayma']>3 or m['zemin']<-1 or m['dikis']>1.6 or not 25<=len(s)<=180 and ad not in('kos','tasi'): kot.append(ad)
    print('DENETIM','hepsi geçti' if not kot else 'KALAN: '+' '.join(kot)); disa(a,o,KOK+'/Assets/Models/Karakter/animasyon.fbx'); print('YAZILDI',len(kl),'klip')
if __name__=='__main__': ana()
