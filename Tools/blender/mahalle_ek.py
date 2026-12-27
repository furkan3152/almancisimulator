"""Mahalle ekleri: zemin_ek (sarkan kablolar, yol çizgileri, yaya geçitleri) ve ufuk_* (karşı yaka, cami silueti, kule, arka mahalle)."""
import json, math, random
import numpy as np
import mahalle_plan as mp
from shapely.geometry import LineString, Point, Polygon
def ek(M):
    import bpy
    M.bosalt(); P=mp.yukle(); K=json.load(open(mp.HAR+'mahalle_kablo.json')); H=P['H']; Cm='seh_cephe'; R=M.CEP_['koyu']; uv=[(R[0]+.005,R[1]+.005),(R[2]-.005,R[1]+.005),(R[2]-.005,R[3]-.005),(R[0]+.005,R[3]-.005)]; G={}
    for k in K:
        a,b,s=np.array(k[:3]),np.array(k[3:6]),k[6]; m=(a+b)/2; o=G.setdefault((int((m[0]+192)//128),int((m[2]+192)//128)),M.Orgu('zemin_ek_%d%d'%(int((m[0]+192)//128),int((m[2]+192)//128)))); L=np.linalg.norm(b-a); n=max(4,min(8,int(L/4))); t=(b-a)[[0,2]]; t/=max(1e-6,np.linalg.norm(t)); q=np.array([t[1],0,-t[0]]); rr=.014; X=[a+(b-a)*u-np.array([0,s*4*u*(1-u),0]) for u in np.linspace(0,1,n+1)]; K3=[q*rr+[0,rr*.6,0],-q*rr+[0,rr*.6,0],np.array([0,-rr*1.2,0])]
        for i in range(n):
            for j in range(3): c,d=K3[j],K3[(j+1)%3]; nn=(c+d); o.yuz([X[i]+c,X[i]+d,X[i+1]+d,X[i+1]+c],uv,np.ones(3)*.9,Cm,nn/np.linalg.norm(nn))
    ck=M.Orgu('zemin_ek_cizgi'); B=M.CEP_['duz']; asf=P['asf']; kv=[p for y in P['Y'] if y['tip']=='araba' for p in(y['P'][0],y['P'][-1])]; z=lambda p:float(mp.oku(H,*p))+.022
    def serit(p,q,w,r=1.):
        t=(q-p)/np.linalg.norm(q-p); n=np.array([t[1],-t[0]])*w/2; C=[p-n,p+n,q+n,q-n]
        if not all(asf.contains(Point(c)) for c in C): return
        ck.yuz([(c[0],z(c),c[1]) for c in C],[(B[0],B[1]),(B[2],B[1]),(B[2],B[3]),(B[0],B[3])],np.ones(3)*r,Cm,(0,1,0))
    for y in P['Y']:
        if y['tip']!='araba': continue
        l=LineString(y['P']); at=lambda s:np.array(l.interpolate(s).coords[0])
        if y['ad'] in('Sahil Caddesi','Ayvansaray Caddesi','Kuzey Bağlantı'):
            for s in np.arange(4,l.length-6,7.5):
                if min(np.hypot(*(np.array(kv)-at(s)).T))>9: serit(at(s),at(s+2.8),.13,.93)
        for s in [15.]+list(np.arange(75,l.length-30,85))+[l.length-15]:       # yaya geçidi
            if s<8 or s>l.length-8: continue
            a,b=at(s-.5),at(s+.5); t=b-a; t/=np.linalg.norm(t); n=np.array([t[1],-t[0]]); m=(a+b)/2; w=y['hw']-.35
            for k in np.arange(-w,w,.92): serit(m+n*(k+.22)-t*1.4,m+n*(k+.22)+t*1.4,.46,.97)
    M.sil('zemin_ek'); G['c']=ck; M.log('zemin_ek',len(G),'üçgen',sum(M.fbx(o) for o in G.values()),'kablo',len(K))
def ufuk(M):
    import bpy
    M.bosalt(); A=M.ATLAS['ufuk']; m='seh_ufuk'; P=mp.yukle(); R=random.Random(8); rn=np.random.default_rng(8); gur=lambda n,s:np.convolve(np.r_[(r:=rn.standard_normal(n)),r[:s]],np.hanning(s)/s*2,'same')[:n]
    # karşı yaka: basamaklı yamaç, her basamak bir ev sırası şeridi (dik yüz + eğimli dam)
    o=M.Orgu('ufuk_karsi'); n=64; az=np.radians(np.linspace(-38,128,n+1)); c=np.array([40.,40.]); ru=[470,500,545,600,665,740]; hu=[1.2,13,29,46,62,76]; g=[gur(n+1,9)*(2+4*k) for k in range(6)]; uc=np.clip(np.minimum(np.arange(n+1),np.arange(n+1)[::-1])/15,0,1); egri=(.55+.45*np.sin(np.linspace(.35,2.75,n+1)))*uc*uc*(3-2*uc)-.06*(1-uc)   # iki uçta suya iner
    v0,v1=A['evler'][1]+.004,A['evler'][3]-.004
    for k in range(5):
        for i in range(n):
            q=[]; 
            for j,kk in((i,k),(i+1,k),(i+1,k+1),(i,k+1)): d=np.array([math.sin(az[j]),math.cos(az[j])]); p=c+d*(ru[kk]+(g[kk][j]*2 if kk else 0)); h=hu[kk]*egri[j]+(g[kk][j]*uc[j] if kk else 0); q.append((p[0],h,p[1]))
            va,vb=v0+(v1-v0)*(4+2*k)/15,v0+(v1-v0)*(6+2*k)/15; d=c-np.array([q[0][0],q[0][2]]); o.yuz(q,[((i+k*7)/22.,va),((i+1+k*7)/22.,va),((i+1+k*7)/22.,vb),((i+k*7)/22.,vb)],np.array([.72,.79,.88])*(.94+.02*k),m,(d[0],300,d[1]))
    # kıyı duvarı
    T=A['tas']; K_=A['kursun']; D=A['duz']
    for i in range(n): a=[c+np.array([math.sin(az[j]),math.cos(az[j])])*ru[0] for j in(i,i+1)]; o.yuz([(a[0][0],-1,a[0][1]),(a[1][0],-1,a[1][1]),(a[1][0],1.3*egri[i+1],a[1][1]),(a[0][0],1.3*egri[i],a[0][1])],[(D[0],D[1]),(D[2],D[1]),(D[2],D[3]),(D[0],D[3])],np.ones(3)*.8,m,(*(c-a[0])[:1],0,(c-a[0])[1]))
    yer=lambda a,r:(c+np.array([math.sin(math.radians(a)),math.cos(math.radians(a))])*r,float(np.interp(r,ru,hu)*np.interp(math.radians(a),az,egri)))
    def donel(p,y,PR,n_,bol,ton=1.,faz=0):
        for (r0,h0),(r1,h1) in zip(PR,PR[1:]):
            for i in range(n_):
                a0,a1=[2*math.pi*(i+e+faz)/n_ for e in(0,1)]; q=[(p[0]+r*math.sin(a),y+h,p[1]+r*math.cos(a)) for r,h,a in((r0,h0,a0),(r0,h0,a1),(r1,h1,a1),(r1,h1,a0))]; am=(a0+a1)/2; U=[bol[0]+(bol[2]-bol[0])*x for x in(i/n_,(i+1)/n_)]; f=lambda h:bol[1]+(bol[3]-bol[1])*min(1,max(0,h/max(1,PR[-1][1]))); q=q[:3] if r1<.02 else q; o.yuz(q,[(U[0],f(h0)),(U[1],f(h0)),(U[1],f(h1)),(U[0],f(h1))][:len(q)],np.ones(3)*ton*(.88+.12*math.cos(am-3.9)),m,(math.sin(am),(r0-r1)/max(.3,abs(h1-h0)),math.cos(am)))
    def kutu(p,y,w,d,h,ry,bol,ton=1.):
        s=np.array([math.cos(ry),-math.sin(ry)]); f=np.array([math.sin(ry),math.cos(ry)]); C=[p+s*w/2*a+f*d/2*b for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]
        for i in range(4): a,b=C[i],C[(i+1)%4]; mm=(a+b)/2-p; o.yuz([(a[0],y,a[1]),(b[0],y,b[1]),(b[0],y+h,b[1]),(a[0],y+h,a[1])],[(bol[0],bol[1]),(bol[0]+(bol[2]-bol[0])*.8,bol[1]),(bol[0]+(bol[2]-bol[0])*.8,bol[3]),(bol[0],bol[3])],np.ones(3)*ton*(1 if i%2 else .85),m,(mm[0],0,mm[1]))
        o.yuz([(q[0],y+h,q[1]) for q in C],[(K_[0],K_[1]),(K_[2],K_[1]),(K_[2],K_[3]),(K_[0],K_[3])],np.ones(3),m,(0,1,0))
    def minare(p,y,h): donel(p,y,[(1.5,0),(1.35,h*.62),(2.1,h*.64),(2.1,h*.665),(1.1,h*.67),(1.05,h*.82)],6,D,1.02); donel(p,y+h*.82,[(1.35,0),(0,h*.18)],6,K_,.75)
    def cami(a,r,s,nm):
        p,y=yer(a,r); y-=3; ry=math.radians(a); kutu(p,y,30*s,30*s,13*s,ry,T); donel(p,y+13*s,[(12.6*s,0),(12.6*s,2.6*s)],12,T); donel(p,y+15.6*s,[(12.2*s,0),(11.2*s,4*s),(8.4*s,7.6*s),(4.3*s,9.8*s),(.0,10.6*s)],12,K_,.95); f=np.array([math.sin(ry),math.cos(ry)]); q=np.array([f[1],-f[0]])
        for w in(-1,1): donel(p+q*w*15*s,y+10*s,[(6.5*s,0),(5.4*s,3.4*s),(0,5.4*s)],8,K_,.92); donel(p+f*w*15*s,y+10*s,[(6.5*s,0),(5.4*s,3.4*s),(0,5.4*s)],8,K_,.92)
        for sx,sz in((-1,-1),(1,-1),(1,1),(-1,1))[:nm]: minare(p+(q*sx+f*sz)*17.5*s,y,46*s)
    cami(28,640,1.25,4); cami(66,585,.8,2); cami(4,600,.62,1); cami(96,625,.7,1); p,y=yer(48,655); donel(p,y-2,[(8.4,0),(8.2,30),(9.6,31),(9.6,33),(7.6,33.2),(7.4,42)],14,A['tas'],.98); donel(p,y+40,[(8.6,0),(.0,17)],14,K_,.8)       # taş kule
    u1=M.fbx(o)
    # arka mahalle: haritanın kara kenarlarında iki kat silüet perdesi
    o=M.Orgu('ufuk_arka'); g=P['kara']; H=P['H']; S=[(238,-238),(-238,-238),(-238,238),(-60,238)]; L=LineString(S); U=np.linspace(0,L.length,57)
    for k,(kt,al,us) in enumerate(((1.17,-4,12),(1.42,2,20))):
        j=gur(57,5)*5
        for i in range(56):
            q=[]
            for w in(i,i+1): p=np.array(L.interpolate(U[w]).coords[0]); h=float(mp.oku(H,*p)); q.append((p*kt,h+al-5,h+us+j[w]))
            (a,y0,y1),(b,z0,z1)=q; o.yuz([(a[0],y0,a[1]),(b[0],z0,b[1]),(b[0]*1.06,z1,b[1]*1.06),(a[0]*1.06,y1,a[1]*1.06)],[(i/20.+k*.4,.504+k*.13),((i+1)/20.+k*.4,.504+k*.13),((i+1)/20.+k*.4,.6+k*.13),(i/20.+k*.4,.6+k*.13)],np.array([.78,.84,.90])*(1-.05*k),m,(-a[0],60,-a[1]))
    M.log('ufuk üçgen',u1,M.fbx(o))
