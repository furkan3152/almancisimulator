"""Mahalle süsü: rıhtım korkuluğu ve babalar, bayrak ve ampul dizileri, mor salkım, sarmaşık. Tek örgüye toplanır: zemin_s_<parça>.fbx
mahalle.py -- sus   (yerlestir adımının yazdığı mahalle_sus.json'u okur)"""
import json, math, random
import numpy as np
import mahalle_plan as mp
from shapely.geometry import LineString, Point
from shapely.ops import unary_union
def sus(M):
    M.bosalt(); P=mp.yukle(); S=json.load(open(mp.HAR+'mahalle_sus.json')); H=P['H']; E=json.load(open(mp.KOK+'/Tools/blender/esy_atlas.json')); Y=json.load(open(mp.HAR+'mahalle_yesil.json')); G={}; Cm='seh_cephe'; Kes='seh_yesil_kes'; r=random.Random(5); bir=np.ones(3)
    def o_(x,z): k=(int((x+240)//160),int((z+240)//160)); return G.setdefault(k,M.Orgu('zemin_s_%d%d'%k))
    ec=lambda ad,p=.12:(lambda k:(k['d'],k['u0']+(k['u1']-k['u0'])*p,k['v0']+(k['v1']-k['v0'])*p,k['u1']-(k['u1']-k['u0'])*p,k['v1']-(k['v1']-k['v0'])*p))(E[ad]); y_=lambda q:float(mp.oku(H,*q))+M.BORD
    def dort(o,Q,R,c,mat,n): o.yuz(Q,[(R[0],R[1]),(R[2],R[1]),(R[2],R[3]),(R[0],R[3])][:len(Q)],c,mat,n)
    def cubuk(o,a,b,w,R,c,mat,yuz=4,dn=None):                               # a-b arası kare/üçgen kesitli çubuk
        a,b=np.array(a,float),np.array(b,float); t=(b-a)/np.linalg.norm(b-a); p=np.cross(t,[0,1,0]) if abs(t[1])<.9 else np.array([1,0,0]) if dn is None else dn; p=p/np.linalg.norm(p); q=np.cross(p,t); K=[(p*math.cos(k*2*math.pi/yuz+math.pi/yuz)+q*math.sin(k*2*math.pi/yuz+math.pi/yuz))*w*.707 for k in range(yuz)]
        for k in range(yuz): c0,c1=K[k],K[(k+1)%yuz]; m=c0+c1; dort(o,[a+c0,a+c1,b+c1,b+c0],R,c*(.72+.28*max(0,m[1])/np.linalg.norm(m)+.12*(m[1]>-1e-6)),mat,m)
    # rıhtım: 10 m korkuluk, 1.8 m açıklıkta demir baba
    kiy=LineString(P['kiyi']); bos=unary_union([P['ozel'][k]['pol'].buffer(1.2) for k in('iskele',) if k in P['ozel']]); dm=M.CEP_['demir']; ga=(dm[0]+.004,dm[1]+.004,dm[2]-.004,dm[3]-.004); boya=np.array([.42,.55,.60]); nr=nb=0
    def at(s,ic): a=np.array(kiy.interpolate(s).coords[0]); b=np.array(kiy.interpolate(min(kiy.length,s+.6)).coords[0]); t=(b-a)/np.linalg.norm(b-a); n=np.array([t[1],-t[0]]); n=n if P['kara'].contains(Point(a+n*2)) else -n; return a+n*ic,n
    s=0
    while s<kiy.length-12:
        q,n=at(s+5,.4)
        if max(abs(q))<192:
            D=[at(s+2.*k,.4)[0] for k in range(6)]; ok=[not bos.contains(Point(d)) for d in D]
            for k in range(6):
                if not ok[k]: continue
                d=D[k]; y=y_(d); o=o_(*d); cubuk(o,(d[0],y-.05,d[1]),(d[0],y+1.02,d[1]),.075,ga,boya*2.,Cm,4,np.array([n[0],0,n[1]])); nr+=1
                if k<5 and ok[k+1]:
                    e=D[k+1]; ye=y_(e)
                    for h,w in((1.0,.07),(.66,.035),(.34,.035)): cubuk(o,(d[0],y+h,d[1]),(e[0],ye+h,e[1]),w,ga,boya*2.,Cm,4 if h>.9 else 3)
            q,n=at(s+10.9,.45)
            if not bos.contains(Point(q)):                                 # baba: mantar başlı döküm
                y=y_(q); o=o_(*q); nb+=1
                for (r0,h0),(r1,h1) in zip([(.17,0),(.12,.10),(.12,.36),(.21,.42),(.19,.52)],[(.12,.10),(.12,.36),(.21,.42),(.19,.52),(0,.56)]):
                    for k in range(7): a0,a1=2*math.pi*k/7,2*math.pi*(k+1)/7; Q=[(q[0]+a*math.sin(b),y+h,q[1]+a*math.cos(b)) for a,h,b in((r0,h0,a0),(r0,h0,a1),(r1,h1,a1),(r1,h1,a0))]; m=(a0+a1)/2; dort(o,Q[:3] if r1==0 else Q,ga,bir*(.62 if h0<.4 else .85)*1.3,Cm,(math.sin(m),(r0-r1)/max(.05,h1-h0),math.cos(m)))
        s+=11.8
    ip=M.CEP_['koyu']; ig=(ip[0]+.005,ip[1]+.005,ip[2]-.005,ip[3]-.005)
    def zincir(k,ara,cizer):
        a,b,sr=np.array(k[:3]),np.array(k[3:6]),k[6]; L=np.linalg.norm(b-a); f=lambda u:a+(b-a)*u-np.array([0,sr*4*u*(1-u),0]); n=max(4,int(L/2.2)); X=[f(i/n) for i in range(n+1)]; o=o_((a[0]+b[0])/2,(a[2]+b[2])/2); t=(b-a)/L
        for p,q in zip(X,X[1:]): cubuk(o,p,q,.018,ig,bir,Cm,3)
        m=int(L/ara); [cizer(o,f((i+.5)/m),t,i) for i in range(m)]
    by=E['bayrak']; BR=(by['u0'],by['v0'],by['u1'],by['v1']); al=[(ec('boya_kirmizi'),bir),(ec('saten'),bir),(ec('boya_mavi'),bir),(ec('boya_sari'),bir),(ec('boya_yesil') if 'boya_yesil' in E else ec('boya_turkuaz'),bir)]
    def bayrak(o,p,t,i):
        th=np.array([t[0],0,t[2]]); th/=np.linalg.norm(th); n=np.array([th[2],0,-th[0]]); e=n*r.uniform(-.07,.07)
        for sg in(1,-1):
            if i%4==0: w,h=.27,.36; Q=[p-th*w*sg-[0,h,0]+e,p+th*w*sg-[0,h,0]+e,p+th*w*sg,p-th*w*sg]; dort(o,[q+n*sg*.006 for q in Q],BR,bir,by['d'],n*sg)
            else: (d,*R),c=al[1 if i%2 else 0]; dort(o,[p-th*.15,p+th*.15,p-[0,.34,0]+e],R,c,d,n*sg)
    def ampul(o,p,t,i):
        d,*R=ec('ampul'); p=p-np.array([0,.09,0]); w=.05; V=[p+np.array(v)*w for v in((0,1.3,0),(1,0,0),(0,0,1),(-1,0,0),(0,0,-1),(0,-1.3,0))]
        for a,b in((1,2),(2,3),(3,4),(4,1)): m=(V[a]+V[b])/2-p; dort(o,[V[a],V[b],V[0]],R,bir,d,m+[0,.03,0]); dort(o,[V[a],V[b],V[5]],R,bir,d,m-[0,.03,0])
    [zincir(k,.78,bayrak) for k in S['bayrak']]; [zincir(k,.85,ampul) for k in S['ampul']]
    BZ=[('havlu',.50,.72),('saten',.44,.58),('basma',.95,1.15),('kot',.42,.92),('pl_mavi',.46,.60),('carsaf',1.35,1.25),('havlu',.42,.62),('pl_kirmizi',.44,.58),('ekose',.50,.66),('saten',1.2,1.2),('kot',.40,.88)]
    for k in S['ip']:                                                      # karşılıklı çamaşır: ip + tek parça bezler
        a,b,sr=np.array(k[:3]),np.array(k[3:6]),k[6]; L=np.linalg.norm(b-a); f=lambda u:a+(b-a)*u/L-np.array([0,sr*4*u/L*(1-u/L),0]); o=o_((a[0]+b[0])/2,(a[2]+b[2])/2); n=max(4,int(L/1.6)); X=[f(L*i/n) for i in range(n+1)]; th=(b-a)/L; nn=np.array([th[2],0,-th[0]]); nn/=np.linalg.norm(nn); [cubuk(o,p,q,.016,ig,bir,Cm,3) for p,q in zip(X,X[1:])]; u=r.uniform(.5,1.1); i=r.randrange(len(BZ))
        while u<L-.9:
            ad,w,h=BZ[i%len(BZ)]; w=min(w,L-.5-u); d,*R=ec(ad,.03); m=2 if w<.7 else 3; e=[nn*.07*math.sin(j*2.1+i) for j in range(m+1)]; T=[f(u+w*j/m) for j in range(m+1)]; c=np.ones(3)*r.uniform(.88,1.)
            for j in range(m):
                Q=[T[j]-[0,h,0]+e[j],T[j+1]-[0,h,0]+e[j+1],T[j+1],T[j]]; RR=(R[0]+(R[2]-R[0])*j/m,R[1],R[0]+(R[2]-R[0])*(j+1)/m,R[3])
                for sg in(1,-1): dort(o,Q,RR,c*(1-.10*(j%2)),d,nn*sg)
            u+=w+r.uniform(.08,.26)+(.7 if r.random()<.12 else 0); i+=r.choice((1,1,2))
    yn=lambda ry:(np.array([math.sin(math.radians(ry)),0,math.cos(math.radians(ry))]),np.array([-math.cos(math.radians(ry)),0,math.sin(math.radians(ry))]))
    for x,y,z,ry,w in S['salkim']:                                         # kapı üstü salkım: iki katlı kart
        n,s_=yn(ry); p=np.array([x,y,z]); o=o_(x,z); h=w*.52
        for d,e,g,k in((.10,.16,1.,1),(.24,.34,.92,.86)): a=p+n*d; b=p+n*e-[0,h*k,0]; W=s_*w/2*g; dort(o,[b-W,b+W,a+W,a-W],Y['salkim'],bir*(.82 if k==1 else 1.),Kes,n)
        a=p+[0,.05,0]; dort(o,[a-s_*w/2+n*.38-[0,.12,0],a+s_*w/2+n*.38-[0,.12,0],a+s_*w/2,a-s_*w/2],[*Y['salkim'][:1],Y['salkim'][3]-.09,Y['salkim'][2],Y['salkim'][3]],bir*.95,Kes,(0,1,0))
    for k in S['cicek']:                                                   # çiçek çelengi: erguvan kartları
        a,b,sr=np.array(k[:3]),np.array(k[3:6]),k[6]; n,s_=yn(k[7]); L=np.linalg.norm(b-a); m=max(3,int(L/.30)); o=o_(a[0],a[2])
        for i in range(m+1):
            u=i/m; p=a+(b-a)*u-np.array([0,sr*4*u*(1-u),0])+n*r.uniform(0,.07); w=r.uniform(.24,.33); g=math.radians(r.uniform(-70,70)); U,W=(s_*math.cos(g)+np.array([0,math.sin(g),0]))*w,(np.array([0,math.cos(g),0])-s_*math.sin(g))*w*.85; dort(o,[p-U-W,p+U-W,p+U+W,p-U+W],Y['erg%d'%(i%2+1)],[bir,np.array([1,.86,.92]),np.array([.92,.66,.78])][i%3],Kes,n)
    for x,y,z,ry,w,h in S['afis']: n,s_=yn(ry); p=np.array([x,y,z]); e=E['mutluluklar']; o=o_(x,z); [dort(o,[q+n*sg*.012 for q in(p-s_*sg*w/2,p+s_*sg*w/2,p+s_*sg*w/2+[0,h,0],p-s_*sg*w/2+[0,h,0])],(e['u0'],e['v0'],e['u1'],e['v1']),bir,e['d'],n*sg) for sg in(1,-1)]; [cubuk(o,p+s_*sg*w/2+[0,h,0],p+s_*sg*w/2+[0,h+.42,0],.02,ig,bir,Cm,3) for sg in(1,-1)]
    for x,y,z,ry,w,h in S['levha']:                                        # levha askısı: duvardan çıkan kol + ince kasa
        n,s_=yn(ry); p=np.array([x,y,z]); o=o_(x,z); cubuk(o,p+[0,h/2+.05,0],p+n*(w+.05)+[0,h/2+.05,0],.035,ig,bir,Cm,4)
        for q,a,b in((n*.05,s_*.03,1),(n*w,s_*.03,-1)): c=p+q; dort(o,[c-a-[0,h/2,0],c+a-[0,h/2,0],c+a+[0,h/2,0],c-a+[0,h/2,0]],ig,bir,Cm,-n*b)
    for i,k in enumerate(S['sarmasik']):
        n,s_=yn(k['ry']); o=o_(k['x'],k['z']); m=max(1,round(k['g']/3.4)); w=k['g']/m
        for j in range(m): c=np.array([k['x'],k['y'],k['z']])+s_*(-k['g']/2+w*(j+.5))+n*(.05+.02*(j%2)); h=min(k['h'],w*r.uniform(.9,1.35)); R=list(Y['sarmasik%d'%((i+j)%2+1)]); R=[R[2],R[1],R[0],R[3]] if r.random()<.5 else R; dort(o,[c-s_*w*.54,c+s_*w*.54,c+s_*w*.54+[0,h,0],c-s_*w*.54+[0,h,0]],R,[bir*.72,bir*.72,bir,bir],Kes,n)
    # park: oyun alanı bordürü, yol kenarı ve ağaç dibinde ot öbekleri
    d=M.doseme(P); J=json.load(open(mp.KOK+'/Assets/Resources/Data/yerlesim.json')); kt=M.CEP_['duz']; kg=(kt[0]+.004,kt[1]+.004,kt[2]-.004,kt[3]-.004); no=0
    for g in d['oyun']:
        for q in(g.geoms if hasattr(g,'geoms') else [g]):
            K=[np.array(c) for c in q.exterior.segmentize(2.2).coords]
            for i,(a,b) in enumerate(zip(K,K[1:])): cubuk(o_(*a),(a[0],y_(a)+.06,a[1]),(b[0],y_(b)+.06,b[1]),.17,kg,[np.array([.78,.30,.22]),np.array([.86,.82,.72])][i%2],Cm,4)
    ci=P['Z']['cim'].difference(d['kum'].buffer(.12)).difference(d['tas']).buffer(-.12); X=[]
    from shapely.prepared import prep
    pc=prep(ci); hat=[g for g in(ci.boundary.geoms if hasattr(ci.boundary,'geoms') else [ci.boundary])]
    for l in hat:
        s=r.uniform(0,2)
        while s<l.length: q=np.array(l.interpolate(s).coords[0])+[r.uniform(-.3,.3),r.uniform(-.3,.3)]; X.append((q,r.uniform(.6,1.05))); s+=r.choice((.35,.5,.7,.9,2.2,4.))
    for e in J['esya']:
        if e['m'].startswith('agac') or e['m'] in('bank','cali','tarh','piknik_masa'):
            for _ in range(2): b=r.uniform(0,6.3); m=1.9 if e['m']=='tarh' else r.uniform(.6,1.2); X.append((np.array([e['x']+m*math.cos(b),e['z']+m*math.sin(b)]),r.uniform(.7,1.1)))
    for _ in range(340):                                                   # açık çimde serbest öbek
        c=np.array([r.uniform(-150,186),r.uniform(-186,186)])
        if pc.contains(Point(c)): ck=r.random()<.45; X+=[(c+[r.gauss(0,.8),r.gauss(0,.8)],r.uniform(.7,1.25),ck) for _ in range(r.randint(4,8))]
    for q,b,*ck in X:
        if max(abs(q))>189 or not pc.contains(Point(q)): continue
        a=r.uniform(0,math.pi); w=.30*b; h=.22*b; y=y_(q)-.03; o=o_(*q); R=Y['ot2' if r.random()<(.85 if ck and ck[0] else .16) else 'ot1']; no+=1; t=bir*r.uniform(.82,1.)
        for k in(0,1): u=np.array([math.cos(a+k*1.5),0,math.sin(a+k*1.5)])*w; p=np.array([q[0],y,q[1]]); dort(o,[p-u,p+u,p+u+[0,h,0],p-u+[0,h,0]],R,[t*.84,t*.84,t,t],Kes,(u[2],0,-u[0]))
    M.log('ot öbeği',no); M.sil('zemin_s_'); T=[(o.ad,M.fbx(o),len(o.mat)) for o in G.values()]; M.log('zemin_s',len(T),'üçgen',sum(t[1] for t in T),'çizim',sum(t[2] for t in T),'korkuluk dikmesi',nr,'baba',nb,{k:len(v) for k,v in S.items()})
