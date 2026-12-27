"""Mahalle ekleri: zemin_ek (sarkan kablolar, yol çizgileri, yaya geçitleri); ufuk adımı bogaz.py'yi çağırır."""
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
    """uzak manzara bogaz.py'de: karşı yaka, köprü, ada kulesi, arka mahalle"""
    import bogaz; bogaz.model(("karsi","kopru","kule","arka"))
