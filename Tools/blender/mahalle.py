"""Mahalle üretici (Fener–Balat planından). Kullanım (Blender):  bl.sh -b --factory-startup -P Tools/blender/mahalle.py -- <adım...>
 adımlar: plan | zemin | bina | yerlestir | ek (kablo+yol çizgisi) | sus (korkuluk, bayrak, sarmaşık) | ufuk | hepsi | render [ad...]
 'plan' ve 'yerlestir' Blender'sız da çalışır: python3 Tools/blender/mahalle.py -- yerlestir   (ozel.json gelince yalnız bu + ek yeter)
 Dokular: mahalle_doku.py. shapely ve scipy gerekir (Blender python için: pip install --no-deps --target $SEH_PYEK shapely scipy)."""
import os, sys, math, random, json, time
BU=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[BU]; sys.path.append(os.environ.get('SEH_PYEK','/root/almanci_kaynak/mahalle/pyek')) if 'bpy' in sys.modules or sys.version_info[:2]==(3,11) else None
import numpy as np
import mahalle_plan as mp
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
KOK=mp.KOK; SEH=os.path.join(KOK,'Assets/Models/Sehir/'); DOK=os.path.join(KOK,'Assets/Textures/'); HAR=mp.HAR; os.makedirs(SEH,exist_ok=True); T0=time.time()
def log(*a): print('[%5.1fs]'%(time.time()-T0),*a,flush=True)
ATLAS=json.load(open(HAR+'mahalle_atlas.json')); CEP_=ATLAS['cephe']; BANT=ATLAS['bant']; PEN=ATLAS['pen']; DEM=ATLAS['demir']
def hx(s): return np.array([int(s[i:i+2],16) for i in(1,3,5)])/255.

class Orgu:
    """Unity koordinatında (x, y yukarı, z) yüz toplar; Blender'a (-x,-z,y) çevirir. n: istenen dış yön."""
    def __init__(s,ad,ork=(0,0,0)): s.ad=ad; s.o=np.array(ork,float); s.v=[]; s.f=[]; s.uv=[]; s.c=[]; s.m=[]; s.mat=[]
    def mi(s,m):
        if m not in s.mat: s.mat.append(m)
        return s.mat.index(m)
    def yuz(s,P,U,C,mat,n=None):
        P=[np.asarray(p,float)-s.o for p in P]; U=list(U); C=[C]*len(P) if np.ndim(C[0])==0 else list(C)
        if n is not None:
            b=[np.array([-p[0],-p[2],p[1]]) for p in P]; k=np.zeros(3)
            for i in range(1,len(b)-1): k+=np.cross(b[i]-b[0],b[i+1]-b[0])
            if k@np.array([-n[0],-n[2],n[1]])<0: P=P[::-1]; U=U[::-1]; C=C[::-1]
        i=len(s.v); s.v+=[(-p[0],-p[2],p[1]) for p in P]; s.f.append(tuple(range(i,i+len(P)))); s.uv+=U; s.c+=C; s.m.append(s.mi(mat))
    def ucgen(s): return sum(len(f)-2 for f in s.f)
    def nesne(s):
        import bpy
        me=bpy.data.meshes.new(s.ad); me.from_pydata(s.v,[],s.f); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',np.array(s.uv,np.float32).ravel()); c=me.color_attributes.new('Renk','BYTE_COLOR','CORNER'); q=np.ones((len(s.c),4),np.float32); q[:,:3]=np.clip(np.array(s.c,np.float32),0,1); q[:,:3]=np.where(q[:,:3]<=.04045,q[:,:3]/12.92,((q[:,:3]+.055)/1.055)**2.4); c.data.foreach_set('color',q.ravel()); me.color_attributes.active_color=c
        for m in s.mat: me.materials.append(malzeme(m))
        me.polygons.foreach_set('material_index',s.m); me.update(); o=bpy.data.objects.new(s.ad,me); bpy.context.scene.collection.objects.link(o); return o
MALZ={}
def doku_yolu(m):
    for k,_,f in os.walk(DOK):
        if m+'.png' in f: return os.path.join(k,m+'.png')
def malzeme(ad):
    import bpy
    m=bpy.data.materials.get(ad)
    if m: return m
    m=bpy.data.materials.new(ad); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.9; b.inputs['Specular IOR Level'].default_value=.2
    if ad=='Su': b.inputs[0].default_value=(.05,.16,.19,1); b.inputs['Roughness'].default_value=.12; return m
    y=doku_yolu(ad)
    if not y: return m
    t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(y,check_existing=True); v=nt.nodes.new('ShaderNodeVertexColor'); v.layer_name='Renk'; x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; nt.links.new(t.outputs[0],x.inputs[6]); nt.links.new(v.outputs[0],x.inputs[7]); nt.links.new(x.outputs[2],b.inputs[0])
    if ad.endswith('_kes'): nt.links.new(t.outputs[1],b.inputs['Alpha'])
    return m
def bosalt():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
def fbx(o):
    import bpy
    ob=o.nesne(); bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active=ob
    bpy.ops.export_scene.fbx(filepath=SEH+o.ad+'.fbx',use_selection=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=True,use_mesh_modifiers=True,add_leaf_bones=False,bake_anim=False,path_mode='STRIP',mesh_smooth_type='OFF',colors_type='SRGB'); bpy.data.objects.remove(ob); return o.ucgen()
def sil(on):
    for f in os.listdir(SEH):
        if f.startswith(on) and f.endswith('.fbx'): os.remove(SEH+f)

# ================================================================= zemin
OLC=dict(asfalt=8.,parke=4.4,kaldirim=4.,cim=6.,avlu=8.,kum=7.,kumic=7.); MAT=dict(kum='seh_avlu',kumic='seh_avlu',asfalt='seh_asfalt',parke='seh_parke',kaldirim='seh_kaldirim',cim='seh_cim',avlu='seh_avlu'); BORD=.13
def doseme(P):
    """kullanım izleri: oyun alanı kumu, aşınmış masa altı ve patika (kum), spor aleti altı ve meydanda taş kuşak (kaldirim)"""
    J=json.load(open(KOK+'/Assets/Resources/Data/yerlesim.json')); L=J['esya']; r=random.Random(9); kum=[]; tas=[]; cim=P['Z']['cim']; sert=P['Z']['kaldirim']
    def leke(x,z,a,b=None): f=r.uniform(0,6.3); return Polygon([(x+(a*math.cos(t))*(1+.16*math.sin(3*t+f)+.09*math.sin(5*t+2*f)),z+((b or a)*math.sin(t))*(1+.16*math.sin(3*t+f)+.09*math.sin(5*t+2*f))) for t in np.linspace(0,2*math.pi,15)[:-1]])
    oy=unary_union([Point(e['x'],e['z']).buffer(3.6) for e in L if e['m'] in('salincak','kaydirak')]).buffer(2.5).buffer(-2.5); oy=[g.convex_hull.simplify(.4).intersection(cim.buffer(-.6)) for g in(oy.geoms if hasattr(oy,'geoms') else [oy])]
    for e in L:
        if not cim.contains(Point(e['x'],e['z'])): continue
        if e['m']=='piknik_masa': kum.append(leke(e['x'],e['z'],1.75))
        elif e['m']=='kamelya': kum.append(leke(e['x'],e['z'],3.0))
        elif e['m'].startswith('agac') and r.random()<.6: kum.append(leke(e['x'],e['z'],r.uniform(.9,1.5)))
        elif e['m']=='bank': n=(math.sin(math.radians(e['ry'])),math.cos(math.radians(e['ry']))); kum.append(leke(e['x']+n[0]*.4,e['z']+n[1]*.4,1.05,.8))
    sp=unary_union([Point(e['x'],e['z']).buffer(1.7,cap_style=3) for e in L if e['m']=='spor_aleti']); tas+=[g.minimum_rotated_rectangle for g in(sp.buffer(.6).geoms if hasattr(sp.buffer(.6),'geoms') else [sp.buffer(.6)]) if not g.is_empty]
    for g in oy+[Point(e['x'],e['z']).buffer(2) for e in L if e['m']=='kamelya']:      # en yakın taş yola ayak izi patika
        a=g.centroid; d=a.distance(sert)
        if g.is_empty or not 4<d<34: continue
        from shapely.ops import nearest_points
        b=nearest_points(a,sert)[1]; v=np.array([b.x-a.x,b.y-a.y]); n=np.array([-v[1],v[0]])/d; q=r.uniform(-1.6,1.6); kum.append(LineString([np.array([a.x,a.y])+v*t+n*q*math.sin(t*math.pi)*math.cos(t*4) for t in np.linspace(0,1.03,9)]).buffer(.55,cap_style=2))
    N={q['ad']:q for q in J['noktalar']}; m=mp.V(77,19); ic=P['meydan'].buffer(-1.2).difference(P['asf'].buffer(2.6)); eks=[mp.V(77+a*30,19+b*30) for a,b in((-1,0),(1,0),(0,-1),(0,1))]; mr=Point(m); k=[mr.buffer(4.6,16).difference(mr.buffer(4.1,16)),mr.buffer(9.6,24).difference(mr.buffer(9.1,24))]
    for i in range(8): a=2*math.pi*i/8+math.atan2(eks[1][1]-m[1],eks[1][0]-m[0]); u=(math.cos(a),math.sin(a)); k.append(LineString([(m[0]+u[0]*4.4,m[1]+u[1]*4.4),(m[0]+u[0]*(9.3 if i%2 else 34),m[1]+u[1]*(9.3 if i%2 else 34))]).buffer(.26,cap_style=2))
    c=next((e for e in L if e['m']=='cesme'),None); k+=[Point(c['x'],c['z']).buffer(3.1,10).difference(Point(c['x'],c['z']).buffer(2.7,10))] if c else []
    oy=[g for g in oy if not g.is_empty]; return dict(kum=unary_union(kum+oy),oyun=oy,tas=unary_union(tas),kusak=unary_union(k).intersection(ic))
def zemin():
    import bpy, shapely
    from mathutils.geometry import delaunay_2d_cdt
    from mathutils import Vector
    P=mp.yukle(); H=P['H']; Z=dict(P['Z']); d=doseme(P); ci=Z['cim'].buffer(-.25); tas=d['tas'].intersection(ci); kum=d['kum'].difference(tas).intersection(ci).buffer(-.05).buffer(.05); ku=d['kusak'].intersection(Z['parke']); Z['cim']=Z['cim'].difference(kum).difference(tas); Z['parke']=Z['parke'].difference(ku); Z['kaldirim']=unary_union([Z['kaldirim'],tas,ku]); oy=unary_union(d['oyun']); Z['kumic']=kum.buffer(-.38).union(oy.intersection(kum)); Z['kum']=kum.difference(Z['kumic']); ad=[k for k in Z]; G=[Z[k] for k in ad]; bosalt()
    par=[];cl=[]
    for k,g in zip(ad,G):
        for q in (g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type=='Polygon' and q.area>.02: par.append(q); cl.append(k)
    par=list(shapely.set_precision(np.array(par),.01)); ok=[(p,c) for p,c in zip(par,cl) if not p.is_empty and p.geom_type=='Polygon' or hasattr(p,'geoms')]; par=[p for p,_ in ok]; cl=[c for _,c in ok]
    try: par=list(shapely.coverage_simplify(np.array(par),.16))
    except Exception as e: log('coverage_simplify atlandı',e)
    V=[];E=[];ix={}
    def dg(x,y):
        k=(round(x*50),round(y*50))
        if k not in ix: ix[k]=len(V); V.append(Vector((x,y)))
        return ix[k]
    for p in par:
        for q in (p.geoms if hasattr(p,'geoms') else [p]):
            for r in [q.exterior]+list(q.interiors):
                C=list(r.coords); I=[]
                for a,b in zip(C,C[1:]):
                    if a>b: a_,b_=b,a
                    else: a_,b_=a,b
                    n=max(1,int(math.ceil(math.dist(a,b)/5.))); S=[(a_[0]+(b_[0]-a_[0])*i/n,a_[1]+(b_[1]-a_[1])*i/n) for i in range(n+1)]; J=[dg(*s) for s in S]; E+=[(i,j) for i,j in zip(J,J[1:]) if i!=j]
    E=list({tuple(sorted(e)) for e in E}); kara=P['kara']; tum=unary_union(par); nb=len(V); D=np.array([tuple(v) for v in V]); from scipy.spatial import cKDTree; kt=cKDTree(D)
    for x in np.arange(-236,237,5.):
        for z in np.arange(-236,237,5.):
            if (abs(x)>195 or abs(z)>195) and (round((x+236)/5)%2 or round((z+236)/5)%2): continue
            if kt.query((x,z))[0]>1.6 and kara.contains(Point(x,z)): V.append(Vector((x,z)))
    log('CDT',len(V),len(E)); v2,_,f2,*_=delaunay_2d_cdt(V,E,[],0,1e-4,False); v2=np.array([tuple(v) for v in v2]); F=np.array([f for f in f2 if len(f)==3]); log('üçgen',len(F))
    M=v2[F].mean(1); ar=np.cross(v2[F[:,1]]-v2[F[:,0]],v2[F[:,2]]-v2[F[:,0]]); sn=np.full(len(F),-1); from shapely import contains_xy
    for i,p in enumerate(par): m=contains_xy(p,M[:,0],M[:,1])&(sn<0); sn[m]=ad.index(cl[i])
    y0=mp.oku(H,v2[:,0],v2[:,1]); asf=Z['asfalt']; dA=shapely.distance(shapely.points(v2),asf); binaU=unary_union([b['p'] for b in P['B']]+[o['pol'] for o in P['ozel'].values()]); dB=shapely.distance(shapely.points(v2),binaU); rn=np.random.default_rng(3).random(len(v2))
    def yuk(k,i):
        if k=='asfalt': return y0[i]
        if k in('parke',): return y0[i]+BORD*min(1,dA[i]/2.2)
        return y0[i]+BORD
    lo=np.minimum(1,.66+.34*np.minimum(1,dB/1.1))*(.90+.12*rn); ca,sa=math.cos(.861),math.sin(.861)
    def uv(k,i): x,z=v2[i]; o=OLC[k]; return ((x*ca-z*sa)/o,(x*sa+z*ca)/o)
    gur=lambda x,z:.5+.25*math.sin(x*.083+1.7*math.sin(z*.061))+.25*math.sin(z*.117+1.3*math.sin(x*.049+2)); kr,yk=np.array([1.,.93,.66]),np.array([.60,.84,.46])      # çim: güneş yanığı ve gür yeşil öbekler
    kn_=(shapely.distance(shapely.points(v2),kum.boundary)<.06)&(shapely.distance(shapely.points(v2),oy)>.2)      # leke kenarı çime karışır
    def ton_(k,j):
        if kn_[j]: return np.array([.74,.86,.52]) if k in('kum','kumic') else np.array([.93,.88,.62])
        return np.array([.80,.92,.62]) if k=='avlu' else np.array([1.,.94,.80]) if k in('kum','kumic') else kr+(yk-kr)*min(1,max(0,gur(*v2[j])*1.3-.12+.25*(rn[j]-.5))) if k=='cim' else np.ones(3)
    PRC={}
    def parca(x,z,k): h=(int((x+240)//96),int((z+240)//96),'a' if k in('asfalt','parke','kaldirim') else 'b'); return PRC.setdefault(h,Orgu('zemin_%s_%d%d'%(h[2],h[0],h[1])))
    kom={}
    for i,(f,s) in enumerate(zip(F,sn)):
        if s<0 or ad[s]=='merdiven': 
            if s<0 : continue
        k=ad[s]
        for a,b in((0,1),(1,2),(2,0)): kom.setdefault(tuple(sorted((int(f[a]),int(f[b])))),[]).append(i)
        if k=='merdiven': continue
        o=parca(*M[i],k); o.yuz([(v2[j][0],yuk(k,j),v2[j][1]) for j in f],[uv(k,j) for j in f],[ton_(k,j)*lo[j] for j in f],MAT[k],(0,1,0))
    kn=0
    for (a,b),t in kom.items():                                              # farklı yükseklikteki komşu sınıflar arasına bordür yüzü
        if len(t)!=2 or sn[t[0]]==sn[t[1]]: continue
        k1,k2=ad[sn[t[0]]],ad[sn[t[1]]]
        if 'merdiven' in(k1,k2): continue
        h1=(yuk(k1,a)+yuk(k1,b)); h2=(yuk(k2,a)+yuk(k2,b))
        if abs(h1-h2)<.02: continue
        if h1<h2: k1,k2=k2,k1; t=t[::-1]
        n=M[t[1]]-M[t[0]]; kn+=1; o=parca(*M[t[1]],'asfalt'); L=float(np.linalg.norm(v2[a]-v2[b])); o.yuz([(v2[a][0],yuk(k2,a),v2[a][1]),(v2[b][0],yuk(k2,b),v2[b][1]),(v2[b][0],yuk(k1,b),v2[b][1]),(v2[a][0],yuk(k1,a),v2[a][1])],[(0,.02),(L/4,.02),(L/4,.06),(0,.06)],[np.ones(3)*.72]*2+[np.ones(3)]*2,MAT['kaldirim'],(n[0],0,n[1]))
    # rıhtım duvarı
    K=np.array(LineString(P['kiyi']).segmentize(12.).coords); K=K[(np.abs(K[:,0])<245)&(K[:,1]<245)&(K[:,1]>-245)]
    for a,b in zip(K,K[1:]):
        t=b-a; n=np.array([-t[1],t[0]]); n=n if not kara.contains(Point((a+b)/2+n/np.linalg.norm(n)*.5)) else -n; L=np.linalg.norm(t); ya,yb=[float(mp.oku(H,*p))+BORD for p in(a,b)]; o=parca(*((a+b)/2-n/np.linalg.norm(n)*.3),'kaldirim'); o.yuz([(a[0],-2,a[1]),(b[0],-2,b[1]),(b[0],yb,b[1]),(a[0],ya,a[1])],[(0,0),(L/4,0),(L/4,.9),(0,.9)],[np.ones(3)*.35]*2+[np.ones(3)*.95]*2,MAT['kaldirim'],(n[0],0,n[1]))
    sil('zemin_a'); sil('zemin_b'); top=sum(fbx(o) for o in PRC.values()); log('zemin parça',len(PRC),'üçgen',top,'bordür',kn)
    # merdivenler
    o=Orgu('zemin_merdiven'); mz=Z['merdiven']; ren=[hx(c) for c in('#D9483B','#E98A3A','#EBC443','#6FA85A','#3F8FB5','#6A5BA6','#C2608F')]
    for y in P['Y']:
        if y['tip']!='merdiven': continue
        c=LineString(y['P']); w=y['hw']; B=[(0,float(y['h'][0]),float(y['h'][0]))]+list(y['bas'])+[(y['L'],float(y['h'][-1]),float(y['h'][-1]))]
        def kes(s): a=np.array(c.interpolate(max(0,s-.6)).coords[0]); b=np.array(c.interpolate(min(y['L'],s+.6)).coords[0]); t=(b-a)/np.linalg.norm(b-a); q=np.array(c.interpolate(s).coords[0]); return q,np.array([t[1],-t[0]]),t
        for i in range(len(B)-1):
            s0,_,h=B[i]; s1=B[i+1][0]; h=h+BORD; n=max(1,math.ceil((s1-s0)/2.5))
            for k in range(n):
                a,na,_=kes(s0+(s1-s0)*k/n); b,nb_,_=kes(s0+(s1-s0)*(k+1)/n); m=(a+b)/2
                if not mz.buffer(.3).contains(Point(m)): continue
                g=.93 if i%2 else 1.; o.yuz([(a-na*w)[[0,1]].tolist() and (*(a-na*w)[:1],h,(a-na*w)[1]),((a+na*w)[0],h,(a+na*w)[1]),((b+nb_*w)[0],h,(b+nb_*w)[1]),((b-nb_*w)[0],h,(b-nb_*w)[1])],[(0,s0/4+(s1-s0)*k/n/4),(w/2,s0/4+(s1-s0)*k/n/4),(w/2,s0/4+(s1-s0)*(k+1)/n/4),(0,s0/4+(s1-s0)*(k+1)/n/4)],np.ones(3)*g,MAT['kaldirim'],(0,1,0))
                for sx in(-1,1):                                            # yan duvar (koltuk)
                    e0=a+na*sx*w; e1=b+nb_*sx*w; d0=a+na*sx*(w+.27); d1=b+nb_*sx*(w+.27); hh0=float(mp.oku(H,*d0))+.42; hh1=float(mp.oku(H,*d1))+.42; hh0=max(hh0,h+.25,B[i-1][2]+BORD+.25 if k==0 and i else 0); hh1=max(hh1,h+.25,B[i+1][2]+BORD+.25 if k==n-1 else 0); L=float(np.linalg.norm(b-a)); g=np.ones(3)
                    o.yuz([(e0[0],h-.6,e0[1]),(e1[0],h-.6,e1[1]),(e1[0],hh1,e1[1]),(e0[0],hh0,e0[1])],[(0,0),(L/4,0),(L/4,.25),(0,.25)],g*.8,MAT['kaldirim'],(*(-na*sx)[:1],0,(-na*sx)[1])); uc_=[(e0,d0,hh0,-1)] if i==k==0 else [(e1,d1,hh1,1)] if i==len(B)-2 and k==n-1 else []; tt_=np.array([-na[1],na[0]]); [o.yuz([(p[0],h-1.2,p[1]),(q[0],h-1.2,q[1]),(q[0],hq,q[1]),(p[0],hq,p[1])],[(0,0),(.07,0),(.07,.3),(0,.3)],g*.9,MAT['kaldirim'],(tt_[0]*sg,0,tt_[1]*sg)) for p,q,hq,sg in uc_]; [o.yuz([(p[0],h-.9,p[1]),(c_[0],h-.9,c_[1]),(c_[0],h,c_[1]),(p[0],h,p[1])],[(0,0),(.5,0),(.5,.2),(0,.2)],g*.85,MAT['kaldirim'],(tt_[0]*sg,0,tt_[1]*sg)) for p,q,hq,sg in uc_ for c_ in[a if sg<0 else b]]; o.yuz([(e0[0],hh0,e0[1]),(e1[0],hh1,e1[1]),(d1[0],hh1,d1[1]),(d0[0],hh0,d0[1])],[(0,.02),(L/4,.02),(L/4,.09),(0,.09)],g,MAT['kaldirim'],(0,1,0)); o.yuz([(d0[0],hh0-1.6,d0[1]),(d1[0],hh1-1.6,d1[1]),(d1[0],hh1,d1[1]),(d0[0],hh0,d0[1])],[(0,0),(L/4,0),(L/4,.4),(0,.4)],g*.85,MAT['kaldirim'],((na*sx)[0],0,(na*sx)[1]))
            if i+1<len(B)-1:
                s,h0,h1=B[i+1]; a,na,t=kes(s); 
                if not mz.buffer(.3).contains(Point(a)): continue
                l,r=a-na*w,a+na*w; yo=-1 if h1>h0 else 1; x0,x1=min(h0,h1)+BORD,max(h0,h1)+BORD; rk=y['ad']=='Renkli Merdiven'; du=CEP_['duz'] if rk else (0,.02,w/2,.07)
                o.yuz([(l[0],x0,l[1]),(r[0],x0,r[1]),(r[0],x1,r[1]),(l[0],x1,l[1])],[(du[0],du[1]),(du[2],du[1]),(du[2],du[3]),(du[0],du[3])],ren[i%7] if rk else np.ones(3)*.72,'seh_cephe' if rk else MAT['kaldirim'],(t[0]*yo,0,t[1]*yo))
    log('merdiven',fbx(o)); o=Orgu('su'); 
    for i in range(10):
        for j in range(10):
            x,z=-330+i*120,-420+j*120; o.yuz([(x,0,z),(x+120,0,z),(x+120,0,z+120),(x,0,z+120)],[(0,0),(1,0),(1,1),(0,1)],np.ones(3),'Su',(0,1,0))
    fbx(o)

# ================================================================= binalar
RENK=dict(siva=['#E2B24C','#D9826B','#8FB0B5','#E8C9A0','#DCC9A0','#9DB08A','#E6D9BE','#C7D0C4','#D9AE7C','#7FA0B8','#D7A58E','#BFA7B8','#E3C27A','#A8BDA6','#F0E0B8','#EFE6D2'],ahsap=['#8A5D3C','#6E4A32','#A9B7A4','#B5543F','#DDD2BC','#7F97A3','#C79A56','#5F6B5A'],tugla=['#FFFFFF','#F0DCD2','#FFE9DA','#E4D0CA'],btb=['#FFFFFF','#E9D9C2','#BFD3D6','#D9C1B4','#CFE0CF'],soluk=['#D8D0C0','#CFC7B4','#C8CCC8','#DDD3C6','#C9BBA6','#E0D8C8'])
TUR=dict(ahsap=dict(bant='ahsap',ren='ahsap',pen=['giyotin_beyaz','giyotin_kahve','kanat_beyaz'],kat=(2,3),cum=.8,cat='kiremit',sac=.5,kapi=['ahsap','yesil','rum']),
 rum=dict(bant='tugla',ren='tugla',pen=['rum'],kat=(3,3),cum=.6,cat='kiremit',sac=.35,kapi=['rum'],alt='tas',korn=1,kem=1),
 cumbali=dict(bant='siva',ren='siva',pen=['kanat_beyaz','kanat_mavi','kanat_yesil','giyotin_beyaz','giyotin_kahve'],kat=(2,4),cum=.92,cat='kiremit',sac=.45,kapi=['ahsap','yesil','mavi','rum'],lent=1),
 dokuk=dict(bant='dokuk',ren='siva',pen=['giyotin_kahve','giyotin_beyaz','kanat_yesil'],kat=(2,3),cum=.35,cat='kiremit',sac=.35,kapi=['yesil','mavi','ahsap','celik'],panjur=.75),
 apart=dict(bant='siva',ren='siva',pen=['pima2','alu','pima2'],kat=(3,5),cum=0,balk=.9,cat='karma',sac=.25,kapi=['demir','celik'],bant2=1),
 btb=dict(bant='btb',ren='btb',pen=['pima3','alu','pima2'],kat=(4,5),cum=1,tam=1,cat='karma',sac=.15,kapi=['demir']),
 ekkat=dict(bant='siva',ren='soluk',pen=['pima2','pima1','alu'],kat=(2,4),cum=.3,cat='karma',sac=.2,kapi=['celik','demir'],ek=1),
 neo=dict(bant='siva',ren='soluk',pen=['rum','kanat_beyaz'],kat=(3,4),cum=.45,cat='kiremit',sac=.35,kapi=['rum','demir'],alt='tas',korn=1,lent=1,balk=.5))
AGIR=dict(eski=[('ahsap',2),('rum',3),('cumbali',5),('dokuk',4),('apart',1),('btb',.6),('ekkat',1),('neo',2)],yeni=[('ahsap',.6),('rum',1.),('cumbali',2.5),('dokuk',2),('apart',3),('btb',2),('ekkat',2.5),('neo',1)])
DUK=['bakkal','kumas','hirdavat','firin','kasap','manav','berber','zuccaciye','ayakkabi','emlak','kuruyemis','lokal']
TABAD=dict(bakkal=['EMMİOĞLU MARKET','HESAPLI BAKKALİYE','ÜMİT GIDA','ALTI KARDEŞLER BAKKALİYESİ'],kumas=['NUR ÇEYİZ & PERDE','GELİNİM TUHAFİYE','İPEK MANİFATURA','ÇİÇEK YÜN & İPLİK'],hirdavat=['ÖZ KARDEŞLER HIRDAVAT','ANAHTARCI TAMAM ABİ','KARDEŞLERİN ÖZÜ HIRDAVAT','USTA NALBURİYE'],firin=['ÇITIR EKMEK FIRINI','TAŞ FIRIN','SICACIK SİMİT FIRINI','HALİÇ PASTANESİ'],kasap=['VELİ AMCA KASABI','KUZU ET PAZARI','BEREKET KASABI','SAKATATÇI RECEP'],manav=['BAHÇEDEN MANAV','YEŞİLLİK MANAVI','BOSTAN MANAVI','TURŞUCU BABA'],berber=['BERBER HAYRİ','KUAFÖR AYNALI','SALON FIRÇA','BERBER ŞENER'],zuccaciye=['HESAPLI ZÜCCACİYE','NE ALIRSAN DÜKKÂNI','İKİNCİ EL EŞYA','AVİZECİ NURİ'],ayakkabi=['KUNDURACI ŞÜKRÜ','ÖZEN AYAKKABI TAMİRİ','ALAMANYA PAZARI','TERLİKÇİ HACI'],emlak=['YUVA EMLAK','ANADOLU EMLAK','ANAHTAR EMLAK','DENİZ GÖREN EMLAK'],kuruyemis=['ÇITIR KURUYEMİŞ','KAVRUK KURUYEMİŞ','BERLİN KURUYEMİŞ','AKTAR ZEHRA'],lokal=['HEMŞEHRİ DERNEĞİ LOKALİ','EMEKLİLER LOKALİ','ÇINARALTI KIRAATHANESİ','YOKUŞ ÇAY OCAĞI'])
TRENK=['kirmizi','mavi','yesil_koyu','bordo','siyah','sari','krem','beyaz']
D_='seh_duvar'; Cm='seh_cephe'; Is='seh_vitrin_isik'; Km='seh_demir_kes'

class Bina:
    """tek binayı örer. o: gövde Orgu, d: demir Orgu, kan: eşya kancaları"""
    sade=0                                                          # 1: ışıklı göz ve denizlik yok, 2: derinlik de yok (üçgen tavanı için)
    def __init__(s,b,P,r,kan,tab): s.b=b; s.P=P; s.r=r; s.kan=kan; s.tab=tab
    def zem(s,p): return float(mp.oku(s.P['H'],p[0],p[1]))+BORD
    def tarif(s,P,merkez):
        b,r=s.b,s.r; C=b['C']; K=b['K']; on=[i for i in range(len(C)) if K[i]['on']]; L=max([K[i]['L'] for i in on],default=0); uz=np.linalg.norm(C.mean(0)-merkez); ag=AGIR['eski' if uz<150 else 'yeni']
        t=r.choices([a for a,_ in ag],[w for _,w in ag])[0]
        if L<4.2 and t in('btb','apart'): t='cumbali'
        s.t=t; s.T=TUR[t]; k0,k1=s.T['kat']; s.n=r.randint(k0,k1); 
        try: s.n=min(5,max(s.n,int(float(b['kat'])))) if b['kat'] and r.random()<.5 else s.n
        except ValueError: pass
        if b['p'].area<34: s.n=min(s.n,3)
        s.ren=hx(r.choice(RENK[s.T['ren']]))*r.uniform(.93,1.0); s.pen=r.choice(s.T['pen']); s.h0=r.uniform(3.05,3.5); s.h=[s.h0]+[r.uniform(2.75,3.05) if t not in('rum','neo') else r.uniform(3.0,3.3) for _ in range(s.n-1)]
        F=on or list(range(len(C))); g=[s.zem(C[i]+(C[(i+1)%len(C)]-C[i])*u) for i in F for u in(0,.5,1)]; s.gmin=min(s.zem(c) for c in C); ust=max(g); s.y0=ust-.22 if ust-min(g)<1.6 else ust-.9; s.yb=min(s.gmin,min(g))-.7; s.gon={}
        s.Y=[s.y0]; [s.Y.append(s.Y[-1]+h) for h in s.h]; s.ust=s.Y[-1]; c=s.T['cat']; s.cat='kiremit' if c=='kiremit' or r.random()<.45 else 'teras'
        if len(C)>4 and not Polygon(C).convex_hull.area<b['p'].area*1.03: s.cat='teras'
        if len(C)>7: s.cat='teras'
        s.sivar=s.ren if s.T['ren'] not in('tugla','btb') else hx(r.choice(RENK['soluk'])); s.u0=r.random()*12; s.trim=hx('#EFE9DB') if r.random()<.7 else s.ren*.78; s.tepe=s.ust+(1.8 if s.cat=='kiremit' else .9)
    # ---- temel yüzler
    def pt(s,F,u,y,d=0.): A,t,n=F; q=A+t*u+n*d; return (q[0],y,q[1])
    def ao(s,y,k=1.): g=min(1.,.62+.38*max(0,(y-s.gy))/1.5); e=1-.16*max(0,1-(s.ust-y)/.5) if y<=s.ust else 1; return g*e*k
    def bq(s,o,F,u0,u1,y0,y1,bant,ren,yt=None,h=None,d=0.,k=1.,mat=D_):
        """bant dokulu dikdörtgen; yt: kat tabanı"""
        if u1-u0<.004 or y1-y0<.004: return
        B=BANT[bant]; yt=y0 if yt is None else yt; h=h or max(y1-yt,.1); sc=max(1.,h/B['m']); f=lambda y:B['v0']+min(1,max(0,(y-yt)/(B['m']*sc)))*(B['v1']-B['v0']); g=lambda u:(u+s.u0)*B['u']/sc
        o.yuz([s.pt(F,u0,y0,d),s.pt(F,u1,y0,d),s.pt(F,u1,y1,d),s.pt(F,u0,y1,d)],[(g(u0),f(y0)),(g(u1),f(y0)),(g(u1),f(y1)),(g(u0),f(y1))],[ren*s.ao(y0,k),ren*s.ao(y0,k),ren*s.ao(y1,k),ren*s.ao(y1,k)],mat,(F[2][0],0,F[2][1]))
    def aq(s,o,P,ad,ren=None,n=None,mat=Cm,alt=None,tek=None):
        """atlas dörtgeni P: sol alt, sağ alt, sağ üst, sol üst; alt: (x0,y0,x1,y1) hücre içi oran"""
        R=CEP_[ad]; x0,y0,x1,y1=alt or(0,0,1,1); a,b,c,d=R[0]+(R[2]-R[0])*x0,R[1]+(R[3]-R[1])*y0,R[0]+(R[2]-R[0])*x1,R[1]+(R[3]-R[1])*y1
        if mat==Is: b=b*2-1; d=d*2-1
        o.yuz(P,[(a,b),(c,b),(c,d),(a,d)][:len(P)],np.ones(3) if ren is None else ren,mat,n)
    def kutu(s,o,F,u0,u1,y0,y1,d0,d1,ad,ren=None,yuz='onaysu',k=1.,mat=Cm):
        """duvardan çıkan kutu. yuz: o ön, n yanlar, a alt, y üst"""
        ren=np.ones(3) if ren is None else ren; N=(F[2][0],0,F[2][1]); t=F[1]; p=lambda u,y,d:s.pt(F,u,y,d); w=min(1.,(u1-u0)/3.5); g=s.ao((y0+y1)/2,k)
        if 'o' in yuz: s.aq(o,[p(u0,y0,d1),p(u1,y0,d1),p(u1,y1,d1),p(u0,y1,d1)],ad,ren*g,N,mat,(0,0,w,1))
        if 'n' in yuz: s.aq(o,[p(u0,y0,d0),p(u0,y0,d1),p(u0,y1,d1),p(u0,y1,d0)],ad,ren*g*.85,(-t[0],0,-t[1]),mat,(0,0,.1,1)); s.aq(o,[p(u1,y0,d1),p(u1,y0,d0),p(u1,y1,d0),p(u1,y1,d1)],ad,ren*g*.85,(t[0],0,t[1]),mat,(0,0,.1,1))
        if 'a' in yuz: s.aq(o,[p(u0,y0,d0),p(u1,y0,d0),p(u1,y0,d1),p(u0,y0,d1)],ad,ren*.55,(0,-1,0),mat,(0,0,w,1))
        if 'y' in yuz: s.aq(o,[p(u0,y1,d1),p(u1,y1,d1),p(u1,y1,d0),p(u0,y1,d0)],ad,ren*g*1.05,(0,1,0),mat,(0,.6,w,1))
    # ---- açıklıklar
    def pencere(s,o,F,u0,u1,y0,y1,tip,d=0.,der=.17,ren=None,kem=False,denizlik=True,isik=True):
        isik=isik and not s.sade; denizlik=denizlik and not s.sade; der=0 if s.sade>1 else der; r=s.r; der=max(.0,der); N=(F[2][0],0,F[2][1]); t=F[1]; ren=s.ren if ren is None else ren; p=lambda u,y,q:s.pt(F,u,y,d+q); g=s.ao(y0); v='t' if r.random()<.55 else 'k'; hc=tip+'_'+v; ys=y1
        if der>0:
            R=ren*g; s.aq(o,[p(u0,y0,0),p(u0,y0,-der),p(u0,y1,-der),p(u0,y1,0)],'sivak',R*.72,(t[0],0,t[1]),alt=(0,0,.15,1)); s.aq(o,[p(u1,y0,-der),p(u1,y0,0),p(u1,y1,0),p(u1,y1,-der)],'sivak',R*.86,(-t[0],0,-t[1]),alt=(0,0,.15,1)); s.aq(o,[p(u0,y1,-der),p(u1,y1,-der),p(u1,y1,0),p(u0,y1,0)],'sivak',R*.5,(0,-1,0),alt=(0,0,1,.1))
            if not denizlik: s.aq(o,[p(u0,y0,0),p(u1,y0,0),p(u1,y0,-der),p(u0,y0,-der)],'mermer',np.ones(3)*g,(0,1,0),alt=(0,0,.6,.3))
        W=u1-u0; HH=y1-y0; Q=lambda a,b,c,e,q:[p(u0+W*a,y0+HH*b,q),p(u0+W*c,y0+HH*b,q),p(u0+W*c,y0+HH*e,q),p(u0+W*a,y0+HH*e,q)]
        if isik and r.random()<.42:                                        # gece yanan: gözler ışıklı, çerçeve sade
            G=[(a,1-e,c,1-b) for a,b,c,e in PEN[tip]['goz']]; X=sorted({0,1}|{round(v,4) for q in G for v in(q[0],q[2])}); Y_=sorted({(round(q[1],4),round(q[3],4)) for q in G}); al=0
            for a,b in Y_:
                s.aq(o,Q(0,al,1,a,-der),hc,np.ones(3)*g,N,alt=(0,al,1,a)); al=b
                for i in range(len(X)-1): c=X[i],X[i+1]; ic=any(abs(q[0]-c[0])<.001 for q in G); s.aq(o,Q(c[0],a,c[1],b,-der-(.03 if ic else 0)),hc,np.ones(3)*g,N,Is if ic else Cm,alt=(c[0],a,c[1],b))
            s.aq(o,Q(0,al,1,1,-der),hc,np.ones(3)*g,N,alt=(0,al,1,1))
        else: s.aq(o,Q(0,0,1,1,-der),hc,np.ones(3)*g,N)
        if denizlik: s.kutu(o,F,u0-.07,u1+.07,y0-.07,y0,d-der,d+.09,'mermer',None,'oy')
    def panjur(s,o,F,u0,u1,y0,y1,d,ad,kap):
        N=(F[2][0],0,F[2][1]); w=(u1-u0)/2; p=lambda u,y,q=.045:s.pt(F,u,y,d+q); g=np.ones(3)*s.ao(y0)
        for a,b in (((u0,u0+w),(u1-w,u1)) if kap else ((u0-w-.02,u0-.02),(u1+.02,u1+w+.02))): s.aq(o,[p(a,y0),p(b,y0),p(b,y1),p(a,y1)],'panjur_'+ad,g,N); s.aq(o,[p(b,y0),p(b,y0,0),p(b,y1,0),p(b,y1)],'panjur_'+ad,g*.6,(F[1][0],0,F[1][1]),alt=(0,0,.12,1))
    def sira(s,o,F,u0,u1,y0,y1,ac,bant,ren,yt,h,d=0.,kem=False):
        """kat duvarı: açıklıklar (a,b,ya,yb) dışındaki yüzler; kem: üstü kemerli"""
        u=u0
        for a,b,ya,yb in sorted(ac):
            s.bq(o,F,u,a,y0,y1,bant,ren,yt,h,d); s.bq(o,F,a,b,y0,ya,bant,ren,yt,h,d)
            if not kem: s.bq(o,F,a,b,yb,y1,bant,ren,yt,h,d)
            else:
                B=BANT[bant]; sc=max(1.,h/B['m']); f=lambda y:B['v0']+min(1,max(0,(y-yt)/(B['m']*sc)))*(B['v1']-B['v0']); g=lambda x:(x+s.u0)*B['u']/sc; m=6; w=(b-a)/2; r=w*.62; X=[a+(b-a)*i/m for i in range(m+1)]; Yk=[yb-r+r*math.sqrt(max(0,1-((x-a-w)/w)**2)) for x in X]
                for i in range(m): q=[(X[i],Yk[i]),(X[i+1],Yk[i+1]),(X[i+1],y1),(X[i],y1)]; o.yuz([s.pt(F,*z,d) for z in q],[(g(x),f(y)) for x,y in q],[ren*s.ao(y) for _,y in q],D_,(F[2][0],0,F[2][1]))
            u=b
        s.bq(o,F,u,u1,y0,y1,bant,ren,yt,h,d)
    def diz(s,u0,u1,tip,sik=1.75,kn=.28):
        w=PEN[tip]['w']; L=u1-u0-2*kn
        if L<w: return []
        n=max(1,int((L+w*(sik-1))/(w*sik))); ar=(L-n*w)/n; return [(u0+kn+ar/2+i*(w+ar),u0+kn+ar/2+i*(w+ar)+w) for i in range(n)]
    # ---- cephe
    def on(s,o,d,i,ana):
        b,r,T=s.b,s.r,s.T; C=b['C']; a=C[i]; c=C[(i+1)%len(C)]; L=b['K'][i]['L']; t=(c-a)/L; F=(a,t,np.array([t[1],-t[0]])); N=F[2]; ry=math.degrees(math.atan2(N[0],N[1]))%360; g0,g1=s.zem(a+N*.3),s.zem(c+N*.3); s.gy=min(g0,g1); gz=lambda u:g0+(g1-g0)*u/L; s.gy_=gz
        bz=T['bant']; pen=s.pen; ph=PEN[pen]['h']; tt=T.get('alt'); zb,zr=(tt,hx(r.choice(['#FFFFFF','#EFE6D6','#E4DCCB']))) if tt else (bz,s.ren)
        if bz=='btb': zb,zr='siva',s.sivar
        # --- zemin kat
        y1=s.Y[1]; ac=[]; sub=s.y0+.55; duk=ana and s.dukkan and abs(g1-g0)<.75 and L>3.4; h=s.h[0]
        if duk:
            n=max(1,min(3,int((L-1.5)/2.9))); kw=1.02; vw=min(3.3,(L-.5-kw-.2*(n))/n); kul=n*vw+kw+.18*n; u=(L-kul)/2; kpos=r.randrange(n+1); y0=max(g0,g1)+.10; vt=min(y1-.72,y0+2.55); tur=s.dtur; s.sira(o,F,0,u,s.yb,y1,[],zb,zr,s.yb,y1-s.yb); ub=u
            kapali=r.random()<.17; kp=r.choice(['gri','mavi','yesil','pas'])
            for q in range(n+1):
                w=kw if q==kpos else vw
                if q==kpos: s.aq(o,[s.pt(F,u,y0,-.32),s.pt(F,u+w,y0,-.32),s.pt(F,u+w,vt,-.32),s.pt(F,u,vt,-.32)],'kapi_dukkan' if r.random()<.5 else 'kapi_dukkan2',np.ones(3)*.9,(N[0],0,N[1])); der=.32
                elif kapali: s.aq(o,[s.pt(F,u,y0,-.12),s.pt(F,u+w,y0,-.12),s.pt(F,u+w,vt,-.12),s.pt(F,u,vt,-.12)],'kepenk_'+kp,None,(N[0],0,N[1])); der=.12
                else: s.aq(o,[s.pt(F,u,y0,-.2),s.pt(F,u+w,y0,-.2),s.pt(F,u+w,vt,-.2),s.pt(F,u,vt,-.2)],'vit_'+(tur if q!=n or n<2 else r.choice(DUK) if 0 else tur),None,(N[0],0,N[1]),Is if r.random()<.85 else Cm); der=.2
                for x,sg in((u,1),(u+w,-1)): s.aq(o,[s.pt(F,x,y0,-der),s.pt(F,x,y0,0),s.pt(F,x,vt,0),s.pt(F,x,vt,-der)],'sivak',zr*.6,(t[0]*sg,0,t[1]*sg),alt=(0,0,.1,1))
                s.aq(o,[s.pt(F,u,vt,-der),s.pt(F,u+w,vt,-der),s.pt(F,u+w,vt,0),s.pt(F,u,vt,0)],'sivak',zr*.45,(0,-1,0),alt=(0,0,1,.1)); s.aq(o,[s.pt(F,u,y0,0),s.pt(F,u+w,y0,0),s.pt(F,u+w,y0,-der),s.pt(F,u,y0,-der)],'mermer',None,(0,1,0))
                s.bq(o,F,u,u+w,s.yb,y0,'tas',np.ones(3)*.9,s.yb); s.bq(o,F,u,u+w,vt,y1,zb,zr,s.yb,y1-s.yb); u+=w
                if q<n: s.bq(o,F,u,u+.18,s.yb,y1,zb,zr,s.yb,y1-s.yb); u+=.18
            s.sira(o,F,u,L,s.yb,y1,[],zb,zr,s.yb,y1-s.yb); th=min(.62,y1-vt-.10); m=a+t*(ub+u)/2+N*.10; s.tab.append(dict(yazi=s.dad,x=m[0],y=vt+.06+th/2,z=m[1],ry=ry,g=min(u-ub,L-.3,6.2),h=th,renk=TRENK[sum(map(ord,s.dad))%8]))
            gg=min(u-ub,L-.3,6.2); s.kutu(o,F,(ub+u-gg)/2-.04,(ub+u+gg)/2+.04,vt+.02,vt+.10+th,0,.09,'koyu',np.ones(3)*2,'onay')
            if r.random()<.62 and not kapali:                              # tente
                rt=r.choice(['kirmizi','yesil','mavi']); q0,q1=ub,u; z0,z1=vt-.02,vt-.52; dd=1.15; p=s.pt; al=(0,.0,min(1,(q1-q0)/3.6),1)
                for sg in(1,-1): s.aq(o,[p(F,q0,z1,dd),p(F,q1,z1,dd),p(F,q1,z0,.11),p(F,q0,z0,.11)],'tente_'+rt,np.ones(3)*(1 if sg>0 else .6),(N[0]*.4*sg,sg,N[1]*.4*sg),alt=al)
                for sg in(1,-1): s.aq(o,[p(F,q0,z1-.24,dd),p(F,q1,z1-.24,dd),p(F,q1,z1,dd),p(F,q0,z1,dd)],'tente_'+rt,np.ones(3)*(.95 if sg>0 else .55),(N[0]*sg,0,N[1]*sg),alt=(0,0,al[2],.3))
            s.kan.append(dict(t='duk',x=float(m[0]),z=float(m[1]),y=y0,ry=ry,u=L,tur=tur))
        else:
            kw=1.05 if L<5.5 else 1.2; kapv=ana or r.random()<.25; W=[]
            if kapv and L>2.2:
                tar=1 if g1<g0 else 0                                   # kapı aşağı uca yakın: basamak azalır
                ku=.45 if (r.random()<.5)==(tar==0) else L-.45-kw
                if L>7 and r.random()<.4: ku=L/2-kw/2
                kg=max(gz(ku),gz(ku+kw))+.16; kt=min(kg+2.45,y1-.25); ac.append((ku,ku+kw,kg,kt)); W=[(0,ku-.05),(ku+kw+.05,L)]
            else: W=[(0,L)]
            pz=pen if pen!='pima3' else 'pima2'; wy=max(s.y0+1.05,max(g0,g1)+.95); wh=min(PEN[pz]['h'],y1-.35-wy); pw=[]
            for x0,x1 in W: pw+=[(q0,q1,wy,wy+wh) for q0,q1 in s.diz(x0,x1,pz,1.9,.35)]
            if r.random()<.12: pw=pw[:-1]
            tum=ac+pw; ks=bool(T.get('kem')) and not kapv
            # alt taş/sıva şerit + üst: kapı şeridi böler
            sb='tas' if (tt or r.random()<.45) else zb; sr=np.ones(3)*.92 if sb=='tas' else zr*.72; yk=max(max(g0,g1)+.5,s.y0+.5); u=0
            for q in ac: s.bq(o,F,u,q[0],s.yb,yk,sb,sr); s.bq(o,F,q[0],q[1],s.yb,min(q[2],yk),sb,sr); u=q[1]
            s.bq(o,F,u,L,s.yb,yk,sb,sr); s.sira(o,F,0,L,yk,y1,[(q[0],q[1],max(yk,q[2]),q[3]) for q in tum],zb,zr,yk,y1-yk)
            for q in ac:
                kd=.22; A=[s.pt(F,q[0],q[2],-kd),s.pt(F,q[1],q[2],-kd),s.pt(F,q[1],q[3],-kd),s.pt(F,q[0],q[3],-kd)]; s.aq(o,A,'kapi_'+r.choice(T['kapi']),np.ones(3)*.95,(N[0],0,N[1]))
                for x,sg in((q[0],1),(q[1],-1)): s.aq(o,[s.pt(F,x,q[2],-kd),s.pt(F,x,q[2],0),s.pt(F,x,q[3],0),s.pt(F,x,q[3],-kd)],'sivak',zr*.6,(t[0]*sg,0,t[1]*sg),alt=(0,0,.1,1))
                s.aq(o,[s.pt(F,q[0],q[3],-kd),s.pt(F,q[1],q[3],-kd),s.pt(F,q[1],q[3],0),s.pt(F,q[0],q[3],0)],'sivak',zr*.45,(0,-1,0),alt=(0,0,1,.1)); gl=min(gz(q[0]),gz(q[1])); s.kutu(o,F,q[0]-.12,q[1]+.12,gl-.3,q[2],-kd,.34,'mermer',None,'ony')
                if T.get('korn') or T.get('lent'): s.kutu(o,F,q[0]-.12,q[1]+.12,q[3]+.04,q[3]+.2,0,.13,'kornis',s.trim,'ona')
                m=a+t*(q[0]+q[1])/2+N*1.2; s.kan.append(dict(t='kapi',x=float(m[0]),z=float(m[1]),ry=ry,on=ana)); m=a+t*(q[1]+.45 if q[1]+.9<L else q[0]-.45)+N*.3; s.kan.append(dict(t='saksi',x=float(m[0]),z=float(m[1]),ry=ry))
            for q in pw:
                s.pencere(o,F,q[0],q[1],q[2],q[3],pz,ren=zr)
                if r.random()<.6: w=(q[1]-q[0]); R=DEM['pencere']; d.yuz([s.pt(F,q[0]-.05,q[2]-.05,.05),s.pt(F,q[1]+.05,q[2]-.05,.05),s.pt(F,q[1]+.05,q[3]+.02,.05),s.pt(F,q[0]-.05,q[3]+.02,.05)],[(R[0],R[1]),(R[2],R[1]),(R[2],R[3]),(R[0],R[3])],np.ones(3),Km,(N[0],0,N[1]))
        # --- kat silmesi
        ks=T.get('korn') or bz=='btb' or T.get('bant2') or r.random()<.35
        if ks: s.kutu(o,F,0,L,y1-.02,y1+.16,0,.10,'kornis' if T.get('korn') else 'beton',s.trim if T.get('korn') else None,'oay')
        # --- üst katlar
        cd=0.;c0=c1=0.;kk=s.n
        if ana and s.n>1 and L>3.3 and r.random()<T.get('cum',0):
            cd=r.uniform(.55,.8)
            if T.get('tam'): c0,c1=.0,L
            else: cw=min(L-.5,r.choice([2.3,2.7,3.2,3.8]) if L<9 else r.uniform(3.4,5.)); c0=r.choice([.25,(L-cw)/2,L-cw-.25,(L-cw)/2]); c1=c0+cw; kk=s.n if r.random()<.6 or s.n<3 else s.n-1
        balk=T.get('balk',0) if ana and cd==0 and L>4 else 0; bu=r.random() if balk else 0; s.cum=(cd,c0,c1,kk,F)
        for k in range(1,s.n):
            y0,y1=s.Y[k],s.Y[k+1]; h=y1-y0; bt,rn=bz,s.ren
            if T.get('ek') and k==s.n-1 and s.n>2: bt,rn='tugla',np.ones(3)*.95
            wy=y0+(.95 if 'pima' in pen or pen=='alu' else .72); wh=min(ph,h-.35-(wy-y0)); kem=bool(T.get('kem') or (s.t=='neo' and pen=='rum'))
            ara=[(0,c0),(c1,L)] if cd and k<kk else [(0,L)]
            for x0,x1 in ara:
                if x1-x0<.03: continue
                Q=s.diz(x0,x1,pen,1.75 if s.t!='btb' else 1.35); ac=[(q0,q1,wy,wy+wh) for q0,q1 in Q]; bk=None
                if balk and Q and k>0 and (k+int(bu*2))%1==0 and bu<balk: bk=int(bu*7)%len(Q); q=ac[bk]; ac[bk]=(q[0],q[1],y0+.10,wy+wh)
                s.sira(o,F,x0,x1,y0,y1,ac,bt,rn,y0,h,kem=kem)
                for j,q in enumerate(ac):
                    s.pencere(o,F,*q,pen,ren=rn,kem=kem,denizlik=j!=bk)
                    if T.get('lent') and not kem: s.kutu(o,F,q[0]-.1,q[1]+.1,q[3]+.03,q[3]+.17,0,.09,'kornis',s.trim,'oa')
                    if j==bk:
                        bw=(q[0]+q[1])/2; b0,b1=max(.1,bw-1.35),min(L-.1,bw+1.35); s.kutu(o,F,b0,b1,y0-.08,y0+.08,0,.95,'beton',None,'onay'); R=DEM['korkuluk']
                        for (p0,e0),(p1,e1) in(((b0+.04,.0),(b0+.04,.91)),((b0+.04,.91),(b1-.04,.91)),((b1-.04,.91),(b1-.04,.0))): W=(abs(p1-p0)+abs(e1-e0))/2.4; d.yuz([s.pt(F,p0,y0+.08,e0),s.pt(F,p1,y0+.08,e1),s.pt(F,p1,y0+1.02,e1),s.pt(F,p0,y0+1.02,e0)],[(R[0],R[1]),(R[0]+W,R[1]),(R[0]+W,R[3]),(R[0],R[3])],np.ones(3),Km,None)
                        m=a+t*(b0+b1)/2+N*.62; s.kan.append(dict(t='balkon',x=float(m[0]),y=y0+.08,z=float(m[1]),ry=ry,g=b1-b0))
                    elif s.T.get('panjur',0)>r.random() and (q[1]-q[0])<1.2 and (j==0 or q[0]-ac[j-1][1]>1.15): s.panjur(o,F,*q,0,s.pj,r.random()<.28)
                    else:
                        z=(ac[j+1][0] if j+1<len(ac) else x1)-q[1]
                        if z>.95: m=a+t*(q[1]+z/2)+N*.02; s.kan.append(dict(t='klima',x=float(m[0]),y=wy+.1,z=float(m[1]),ry=ry,k=k))
                        if r.random()<.25: m=a+t*(q[0]+q[1])/2+N*.06; s.kan.append(dict(t='pencere',x=float(m[0]),y=wy,z=float(m[1]),ry=ry))
            if cd and k<kk:
                G=(F[0]+N*cd,t,N); Q=s.diz(c0,c1,pen,1.3 if s.t!='btb' else 1.35,.16); ac=[(q0,q1,wy,wy+wh) for q0,q1 in Q]; s.sira(o,G,c0,c1,y0,y1,ac,bt,rn,y0,h,kem=kem)
                for q in ac: s.pencere(o,G,*q,pen,ren=rn,der=.12,kem=kem); (s.kutu(o,G,q[0]-.08,q[1]+.08,q[3]+.03,q[3]+.15,0,.07,'kornis',s.trim,'oa') if T.get('lent') and not kem else None)
                for x,sg in((c0,-1),(c1,1)):
                    S=(F[0]+t*x+(N*cd if sg>0 else 0*N),-N*sg,t*sg) if sg>0 else (F[0]+t*x,N,-t); s.bq(o,S,0,cd,y0,y1,bt,rn*.86,y0,h)
                if k==1:
                    p=s.pt; s.aq(o,[p(F,c0,y0,0),p(F,c1,y0,0),p(F,c1,y0,cd),p(F,c0,y0,cd)],'sacak' if s.t not in('btb','apart') else 'beton',np.ones(3)*.62,(0,-1,0),alt=(0,0,min(1,(c1-c0)/3),1)); s.kutu(o,G,c0-.03,c1+.03,y0-.10,y0+.08,-cd,.04,'boya' if s.t!='rum' else 'kornis',s.trim,'on')
                    if s.t in('ahsap','cumbali','dokuk'):                  # eliböğründe
                        for x in(c0+.12,c1-.12): p0,p1,p2=s.pt(F,x,y0-.1,cd*.92),s.pt(F,x,y0-.95,.0),s.pt(F,x,y0-.72,.0); [o.yuz([s.pt(F,x+.05*e,y0-.1,cd*.95),s.pt(F,x+.05*e,y0-.1,cd*.72),s.pt(F,x+.05*e,y0-.95,0),s.pt(F,x+.05*e,y0-.72,0)][::1],[(CEP_['sacak'][0],CEP_['sacak'][1]),(CEP_['sacak'][0]+.02,CEP_['sacak'][1]),(CEP_['sacak'][0]+.02,CEP_['sacak'][3]),(CEP_['sacak'][0],CEP_['sacak'][3])],np.ones(3)*.8,Cm,(t[0]*e,0,t[1]*e)) for e in(-1,1)]; s.aq(o,[s.pt(F,x-.05,y0-.95,0),s.pt(F,x+.05,y0-.95,0),s.pt(F,x+.05,y0-.1,cd*.95),s.pt(F,x-.05,y0-.1,cd*.95)],'sacak',np.ones(3)*.7,(N[0],-.5,N[1]),alt=(0,0,.05,1))
                if k==kk-1 and kk<s.n:                                    # cumba üstü küçük çatı
                    p=s.pt; B=BANT['kiremit']; o.yuz([p(F,c0-.08,y1+.02,cd+.15),p(F,c1+.08,y1+.02,cd+.15),p(F,c1,y1+.42,0),p(F,c0,y1+.42,0)],[(c0*B['u'],B['v0']),(c1*B['u'],B['v0']),(c1*B['u'],B['v0']+.05),(c0*B['u'],B['v0']+.05)],np.ones(3),D_,(N[0],1,N[1])); [o.yuz([p(F,x,y1+.02,cd+.15),p(F,x,y1+.02,0),p(F,xx,y1+.42,0)],[(CEP_['boya'][0],CEP_['boya'][1])]*3,s.trim*.8,Cm,(t[0]*g,0,t[1]*g)) for x,xx,g in((c0-.08,c0,-1),(c1+.08,c1,1))]; s.kutu(o,F,c0-.08,c1+.08,y1-.08,y1+.02,0,cd+.15,'boya',s.trim,'oa')
        # köşe tahtaları (ahşap) / yağmur borusu
        if s.t=='ahsap':
            for x in(0,L-.16): s.kutu(o,F,x,x+.16,s.Y[1]+.16,s.ust-.02,0,.035,'boya',s.trim,'on')
        elif r.random()<.7: x=.08 if r.random()<.5 else L-.17; s.kutu(o,F,x,x+.09,s.gy+.15,s.ust,0,.09,'demir',np.ones(3)*1.6,'on') if not(cd and c0<=x<=c1) else None
    def yan(s,o,i,TB):
        """komşuya bakan ya da arka yüz: komşunun üstünde kalan kısım"""
        b=s.b; C=b['C']; a=C[i]; c=C[(i+1)%len(C)]; k_=b['K'][i]; L=k_['L']; t=(c-a)/L; F=(a,t,np.array([t[1],-t[0]])); s.gy=min(s.zem(a),s.zem(c)); y=s.yb
        if k_['bit']>=.6 and k_['kom']>=0: y=max(y,TB[k_['kom']]-.4 if k_['kom']<len(TB) else s.y0+4.)
        if y>=s.ust: return
        bt='dokuk' if s.t in('dokuk','ahsap') else 'siva'; rn=s.sivar*.93
        if s.T.get('ek') or s.r.random()<.10: bt,rn='tugla',np.array([1,.96,.92])
        ac=[] ; pn='pima1' if s.t in('btb','apart','ekkat') else 'giyotin_kahve'
        for k in range(s.n):
            y0=s.yb if k==0 else s.Y[k]; y1=s.Y[k+1]
            if y1<=y+.1: continue
            yy=max(y0,y); Q=[]
            if k_['bit']<.3 and L>3 and b['ic'] and k>0: Q=[(q0,q1,s.Y[k]+.9,min(y1-.3,s.Y[k]+.9+PEN[pn]['h'])) for q0,q1 in s.diz(.3,L-.3,pn,3.2)]
            Q=[q for q in Q if s.r.random()<.75 and q[2]>yy+.1]; s.sira(o,F,0,L,yy,y1,Q,bt,rn,y0,y1-y0)
            for q in Q: s.pencere(o,F,*q,pn,ren=rn,der=0,denizlik=False,isik=False)
    def sagir(s,o,i,TB,gorunur,kalan,sar):
        """sokaktan görünen ama penceresi olmayan yüze ucuz cephe: 2 üçgenlik pencere/kapı/kepenk/yazı; kendi zarı var, öteki seçimleri kaydırmaz"""
        b=s.b; C=b['C']; a=C[i]; c=C[(i+1)%len(C)]; k_=b['K'][i]; L=k_['L']; t=(c-a)/L; F=(a,t,np.array([t[1],-t[0]])); N3=(F[2][0],0,F[2][1]); s.gy=min(s.zem(a),s.zem(c)); q=random.Random(b['no']*131+i*17+5); n0=o.ucgen()
        if L<2.2 or kalan<4: return
        kom=lambda u,y:next((TB[j] for j in s.kt.query(Point(a+t*u+F[2]*.55),predicate='within') if j!=s.sno and TB[j]>y),None) is None; var=k_['bit']<.3 and L>3 and b['ic']; pn='pima1' if s.t in('btb','apart','ekkat') else 'giyotin_kahve' if b['ic'] else s.pen; d=.035
        if s.t=='rum' and not b['ic']: pn='rum'
        def tak(ad,u0,u1,y0,y1,ren=None,alt=None,dd=d): s.aq(o,[s.pt(F,u0,y0,dd),s.pt(F,u1,y0,dd),s.pt(F,u1,y1,dd),s.pt(F,u0,y1,dd)],ad,(np.ones(3) if ren is None else ren)*s.ao(y0),N3,alt=alt)
        if not var:                                                        # üst katlar
            for k in range(1,s.n):
                w=s.Y[k]+.9; h=min(PEN[pn]['h'],s.Y[k+1]-.3-w)
                for q0,q1 in s.diz(.3,L-.3,pn,2.3):
                    if q.random()<.80 and kom(q0-.1,w-.3) and kom(q1+.1,w-.3) and gorunur(a+t*(q0+q1)/2+F[2]*6) and o.ucgen()-n0<kalan-6: tak(pn+'_'+q.choice('tk'),q0,q1,w,w+h)
        g=lambda u:s.zem(a+t*u+F[2]*.3)                                    # zemin kat
        if gorunur(a+t*L/2+F[2]*2.2) and kom(L/2,s.Y[0]+.5):
            u=.45; dz=[]; yazi=0; kapi=not any(k['on'] for k in b['K'])
            while u<L-.8:
                z=q.random(); kat=s.Y[1]; e=kat-g(u)
                if e<1.7: u+=1.5; continue
                if (z<.20 or kapi) and e>2.75 and L-u>1.5: w=1.05; y=max(g(u),g(u+w))+.10; tak('kapi_'+q.choice(s.T['kapi']),u,u+w,y,y+2.3); s.kutu(o,F,u-.12,u+w+.12,min(g(u),g(u+w))-.3,y,0,.3,'mermer',None,'oy'); kapi=False; dz.append((u,u+w))
                elif z<.34 and e>2.7 and L-u>3.2: w=2.6; y=max(g(u),g(u+w))+.06; tak('kepenk_'+q.choice(['gri','mavi','yesil','pas']),u,u+w,y,y+2.35); dz.append((u,u+w))
                elif z<.50 and L-u>2.6 and not yazi: yazi=1; w=q.uniform(1.9,2.4); y=max(g(u),g(u+w))+1.15; tak('ilan_%d'%q.choice([0,1,2,3,4]),u,u+w,y,y+w*.31)
                elif z<.74 and L-u>2.4: w=min(L-u-.2,q.uniform(2.6,4.8)); m=a+t*(u+w/2); sar.append(dict(x=float(m[0]),y=min(g(u),g(u+w))-.05,z=float(m[1]),ry=math.degrees(math.atan2(N3[0],N3[2]))%360,g=w,h=min(s.ust-g(u)-.2,q.uniform(3.,5.4))))
                elif e>2.5: w=.8; y=max(g(u),g(u+w))+1.25; w=min(PEN[pn]['w'],1.1); h=min(1.3,kat-.25-y); (tak(pn+'_'+q.choice('tk'),u,u+w,y,y+h),dz.append((u,u+w))) if h>.7 else None
                else: w=.6
                u+=w+q.uniform(.7,1.9)
                if o.ucgen()-n0>kalan-16: break
    def cati(s,o):
        b,r=s.b,s.r; C=b['C']; n=len(C); K=b['K']; sac=s.T['sac']; y=s.ust; s.gy=-99
        def genis(ds):
            """her kenarı ds kadar dışa ötele, köşeleri kesiştir"""
            Q=[]
            for i in range(n):
                p0,p1,p2=C[i-1],C[i],C[(i+1)%n]; t1=(p1-p0)/np.linalg.norm(p1-p0); t2=(p2-p1)/np.linalg.norm(p2-p1); n1=np.array([t1[1],-t1[0]]); n2=np.array([t2[1],-t2[0]]); a=p1+n1*ds[i-1]; c=p1+n2*ds[i]; q=t1[0]*t2[1]-t1[1]*t2[0]
                if abs(q)<.15: Q.append((a+c)/2); continue
                u=((c-a)[0]*t2[1]-(c-a)[1]*t2[0])/q; Q.append(a+t1*u)
            return np.array(Q)
        cd,c0,c1,kk,F=getattr(s,'cum',(0,0,0,0,None)); tam=cd and c1-c0>.7*(np.linalg.norm(C[1]-C[0]) if F is None else np.linalg.norm(C[s.anai]-C[(s.anai+1)%n])) and kk==s.n
        ds=[(sac if K[i]['on'] else .22) if K[i]['bit']<.6 else 0. for i in range(n)]
        if cd and kk==s.n: ds[s.anai]=cd+(.3 if s.cat=='kiremit' else .04)
        if s.cat=='kiremit':
            E=genis(ds); r_=Polygon(E).minimum_rotated_rectangle.exterior.coords; e0=np.array(r_[1])-r_[0]; e1=np.array(r_[2])-r_[1]; u=e0 if np.linalg.norm(e0)>=np.linalg.norm(e1) else e1; en=min(np.linalg.norm(e0),np.linalg.norm(e1)); m=E.mean(0)
            if s.anai>=0 and n==4: q=C[(s.anai+1)%n]-C[s.anai]; u=q/np.linalg.norm(q)*np.ptp(E@(q/np.linalg.norm(q))); en=np.ptp(E@np.array([-q[1],q[0]])/np.linalg.norm(q))
            uz=np.linalg.norm(u); u=u/uz; hr=y+min(2.6,en*.5*r.uniform(.46,.6)); besik=n==4 and (K[s.anai-1]['bit']>.4 or K[(s.anai+1)%n]['bit']>.4 or r.random()<.4) and s.anai>=0; B=BANT['kiremit']; rn=np.ones(3)*r.uniform(.82,1.05)*np.array([1,r.uniform(.92,1.04),r.uniform(.88,1.05)]); P3=lambda p,h:(p[0],h,p[1]); ye=y+.10
            if besik:                                                      # beşik çatı: mahya ön cepheye paralel
                i=s.anai; f0,f1,b1,b0=E[i],E[(i+1)%4],E[(i+2)%4],E[(i+3)%4]; m0=(f0+b0)/2; m1=(f1+b1)/2; YZ=[(f0,f1,m1,m0),(b1,b0,m0,m1)]; w0=(C[i]+C[(i+3)%4])/2; w1=(C[(i+1)%4]+C[(i+2)%4])/2
                for (p,q,z,x) in((C[i],C[(i+3)%4],m0,-1),(C[(i+1)%4],C[(i+2)%4],m1,1)):
                    T_=(C[(i+1)%4]-C[i]); T_=T_/np.linalg.norm(T_)*x; bb=BANT['siva' if s.t!='rum' else 'tugla']; L=np.linalg.norm(q-p); z=(p+q)/2; o.yuz([P3(p,y),P3(q,y),P3(z,hr-.05)],[(0,bb['v0']),(L*bb['u'],bb['v0']),(L/2*bb['u'],bb['v0']+(bb['v1']-bb['v0'])*.8)],(s.sivar if s.t!='rum' else np.ones(3))*.9,D_,(T_[0],0,T_[1]))
                s.mah=[(m0+m1)/2,hr,u]
            else:
                rb=max(0,uz-en)/2; r0,r1=m-u*rb,m+u*rb; YZ=[]; s.mah=[m,hr,u]
                for i in range(n): p,q=E[i],E[(i+1)%n]; kp=r0 if (p-m)@u<0 else r1; kq=r0 if (q-m)@u<0 else r1; YZ.append((p,q,kq,kp) if rb>.05 and np.linalg.norm(kq-kp)>.01 else (p,q,kq))
            for Q in YZ:
                p,q=Q[0],Q[1]; L=np.linalg.norm(q-p); 
                if L<.05: continue
                tt=(q-p)/L; nn=np.array([tt[1],-tt[0]]); H_=[ye,ye]+[hr]*(len(Q)-2); sl=max(math.hypot((z-p)@-nn,hr-ye) for z in Q[2:]); sc=max(1.,sl/B['m']); o.yuz([P3(z,h) for z,h in zip(Q,H_)],[(((z-p)@tt+s.u0)*B['u']/sc,B['v0']+(0 if h==ye else (B['v1']-B['v0'])*.98*min(1,math.hypot((z-p)@-nn,hr-ye)/(B['m']*sc)))) for z,h in zip(Q,H_)],[rn*.86,rn*.86]+[rn]*(len(Q)-2),D_,(nn[0],1.2,nn[1]))
            for i in range(n):                                             # saçak altı + alın
                p,q=E[i],E[(i+1)%n]; 
                if ds[i]<.05: continue
                L=np.linalg.norm(q-p); tt=(q-p)/L; nn=(tt[1],0,-tt[0]); w=min(1,L/3.); s.aq(o,[P3(C[i],y-.02),P3(C[(i+1)%n],y-.02),P3(q,y-.02),P3(p,y-.02)],'sacak' if s.t!='rum' else 'boya',np.ones(3)*.6,(0,-1,0),alt=(0,0,w,1)); s.aq(o,[P3(p,y-.03),P3(q,y-.03),P3(q,ye+.02),P3(p,ye+.02)],'boya',s.trim*.85,nn,alt=(0,0,w,.3))
            for _ in range(r.choice([1,1,2])):
                k=r.uniform(-.32,.32)*uz; p=s.mah[0]+u*k+np.array([-u[1],u[0]])*r.uniform(-.5,.5); s.blok(o,p,u,.32,.24,hr-.6,hr+r.uniform(.55,1.),'tuglak' if r.random()<.6 else 'sivak')
            q=s.mah[0]+u*uz*r.uniform(-.3,.3); s.kan.append(dict(t='canak',x=float(q[0]),y=hr-.05,z=float(q[1]),ry=r.uniform(100,200)))
        else:
            E=genis([d if d<.5 or (cd and i==s.anai) else .06 for i,d in enumerate([0 if K[i]['bit']>=.6 else (ds[i] if (cd and i==s.anai) else .05) for i in range(n)])]); ph=r.uniform(.55,1.); w=.2; I=genis([-w]*n) if not cd else np.array([q+(C.mean(0)-q)/np.linalg.norm(C.mean(0)-q)*.28 for q in E]); g=s.sivar
            for i in range(n):
                p,q,pi,qi=E[i],E[(i+1)%n],I[i],I[(i+1)%n]; L=np.linalg.norm(q-p); 
                if L<.05: continue
                tt=(q-p)/L; nn=(tt[1],0,-tt[0]); a=(0,0,min(1,L/5),.4); Z=lambda z,h:(z[0],h,z[1]); s.aq(o,[Z(p,y-.12),Z(q,y-.12),Z(q,y+ph),Z(p,y+ph)],'sivak',g*.93,nn,alt=a); s.aq(o,[Z(p,y+ph),Z(q,y+ph),Z(qi,y+ph),Z(pi,y+ph)],'beton',None,(0,1,0),alt=(0,0,1,.1)); s.aq(o,[Z(qi,y),Z(pi,y),Z(pi,y+ph),Z(qi,y+ph)],'sivak',g*.7,(-nn[0],0,-nn[2]),alt=a)
                if cd and i==s.anai: s.aq(o,[Z(C[i],y-.12),Z(C[(i+1)%n],y-.12),Z(q,y-.12),Z(p,y-.12)],'beton',np.ones(3)*.5,(0,-1,0))
            R=CEP_['beton']; m=C.mean(0); from shapely import constrained_delaunay_triangles as cdt
            for q in cdt(Polygon(I)).geoms: V=list(q.exterior.coords)[:3]; o.yuz([(v[0],y+.04,v[1]) for v in V],[(R[0]+(R[2]-R[0])*(.5+(v[0]-m[0])/26),R[1]+(R[3]-R[1])*(.5+(v[1]-m[1])/26)) for v in V],np.ones(3)*.92,Cm,(0,1,0))
            if b['p'].area>45: t=C[1]-C[0]; t=t/np.linalg.norm(t); q=np.array(b['p'].representative_point().coords[0]); s.blok(o,q,t,2.1,2.3,y,y+2.2,'sivak',g); s.kan.append(dict(t='canak',x=float(q[0]),y=y+2.2,z=float(q[1]),ry=r.uniform(100,200)))
            q=m+r.uniform(-1,1); 
            if r.random()<.5: s.kan.append(dict(t='teras',x=float(m[0]),y=y+.04,z=float(m[1]),ry=r.uniform(0,360),g=math.sqrt(b['p'].area)))
        s.tepe=y
    def blok(s,o,p,u,a,b,y0,y1,ad,ren=None):
        ren=np.ones(3)*.95 if ren is None else ren; v=np.array([-u[1],u[0]]); K=[p-u*a/2-v*b/2,p+u*a/2-v*b/2,p+u*a/2+v*b/2,p-u*a/2+v*b/2]
        for i in range(4): x,z=K[i],K[(i+1)%4]; m=(x+z)/2-p; s.aq(o,[(x[0],y0,x[1]),(z[0],y0,z[1]),(z[0],y1,z[1]),(x[0],y1,x[1])],ad,ren*(.85 if i%2 else 1),(m[0],0,m[1]),alt=(0,0,min(1,a/1.6),min(1,(y1-y0)/1.6)))
        s.aq(o,[(k[0],y1,k[1]) for k in K],'beton' if ren is None or a>1 else 'koyu',np.ones(3),(0,1,0),alt=(0,0,.5,.5))
def bina_uret():
    import bpy, shapely.prepared
    P=mp.yukle(); B=P['B']; bosalt(); merkez=np.array(P['meydan'].centroid.coords[0]); kan=[]; tab=[]; L=[]; car=[(y['P'],y['hw']+y['sw']) for y in P['Y'] if y['tip']=='araba' and y['ad'] not in('Sahil Caddesi','Ayvansaray Caddesi','Kuzey Bağlantı')]; sayac=0
    yk=shapely.prepared.prep(P['kor'].union(P['meydan'])); ekc=0             # sokağa bakan ama sağır kalan yüzler de cephe olsun
    for b in B:
        C=b['C']
        for i,k in enumerate(b['K']):
            if k['on'] or not b['ic'] or k['L']<2.8 or k['bit']>.12: continue
            q=C[(i+1)%len(C)]-C[i]; t=q/k['L']; m=C[i]+q/2+np.array([t[1],-t[0]])*1.7
            if yk.contains(Point(m)): k['on']=1; ekc+=1
    log('ek cephe',ekc)
    for b in B:
        r=random.Random(b['no']*7919+13); s=Bina(b,P,r,kan,tab); s.tarif(P,merkez); on=[i for i,k in enumerate(b['K']) if k['on']]; s.anai=max(on,key=lambda i:b['K'][i]['L']) if on else -1; s.pj=r.choice(['yesil','beyaz','kahve','mavi','bordo']); s.dukkan=False
        if on and b['ic']:
            a=b['C'][s.anai]; c=b['C'][(s.anai+1)%len(b['C'])]; m=(a+c)/2; u=min(float(np.hypot(*(p-m).T).min())-w for p,w in car); mz=np.linalg.norm(m-merkez); s.dukkan=r.random()<(.66 if u<2.5 and mz<130 else .35 if u<2.5 else .22 if mz<110 else .05)
            if s.dukkan: s.dtur=DUK[sayac%12]; s.dad=TABAD[s.dtur][(sayac//12)%4]; sayac+=1
        L.append(s)
    TB=[s.ust+(.9 if s.cat=='teras' else .0) for s in L]; G={}; DG={}; HG={}; us=[]; sar=[]; ns=0; KT=shapely.STRtree([b['p'] for b in B]); gk=shapely.prepared.prep(unary_union([P['kor'],P['meydan'],P['asf'],P['Z']['cim'],P['Z']['kaldirim'],P['Z']['parke'],P['Z']['merdiven']]).buffer(1.5)); gor=lambda p:gk.contains(Point(p))
    for s in L:
        b=s.b; c=b['C'].mean(0)
        if b['ic']: k=(int((c[0]+192)//48),int((c[1]+192)//48)); o=G.setdefault(k,Orgu('bina_b%d%d'%k,(k[0]*48-168,0,k[1]*48-168))); k=(int((c[0]+192)//96),int((c[1]+192)//96)); d=DG.setdefault(k,Orgu('bina_d%d%d'%k,(k[0]*96-144,0,k[1]*96-144)))
        else: k=(int((c[0]+240)//120),int((c[1]+240)//120)); o=HG.setdefault(k,Orgu('bina_h%d%d'%k,(k[0]*120-180,0,k[1]*120-180))); d=Orgu('x')
        n0=o.ucgen()+d.ucgen(); boy=lambda:[len(x) for q in(o,d) for x in(q.v,q.f,q.uv,q.c,q.m)]+[len(kan),len(tab)]; im,du=boy(),s.r.getstate()
        for sd in(0,1,2):
            if sd:                                                          # tavanı aştı: geri sar, sade ör
                for x,u in zip([x for q in(o,d) for x in(q.v,q.f,q.uv,q.c,q.m)]+[kan,tab],im): del x[u:]
                s.r.setstate(du); s.sade=sd
            for i in range(len(b['C'])):
                if b['K'][i]['L']<.05: continue
                if b['K'][i]['on'] and b['ic']: s.on(o,d,i,i==s.anai)
                elif b['K'][i]['on']: s.halka_on(o,i)
                else: s.yan(o,i,TB)
            s.cati(o); u=o.ucgen()+d.ucgen()-n0
            if u<=1200: break
        sg0=o.ucgen(); s.sno=len(us); s.kt=KT; [s.sagir(o,i,TB,gor,1200-u-(o.ucgen()-sg0),sar) for i in range(len(b['C'])) if b['K'][i]['L']>.05 and not b['K'][i]['on']]; us.append(u+o.ucgen()-sg0); ns+=o.ucgen()-sg0
    # bahçe duvarları: sokakla avlu arasındaki açıklıklar
    dz=P['Z']['avlu'].buffer(0).boundary.intersection(P['kor'].union(P['meydan']).buffer(3.1)).intersection(box(-186,-186,186,186)); dz=dz.difference(unary_union([b['p'].buffer(.25) for b in B]+[o['pol'].buffer(1.) for o in P['ozel'].values()]+[y for y in [P['Z']['merdiven'].buffer(.6)]])).simplify(.3); nd_=0; DV=[]
    yn_=lambda o:np.array([math.sin(math.radians(o['ry'])),math.cos(math.radians(o['ry']))]); dz=dz.difference(unary_union([LineString([(o['x'],o['z']),np.array([o['x'],o['z']])+yn_(o)*26]).buffer(2.6) for o in P['ozel'].values()]))   # özel yapıların önü açık
    for l in (dz.geoms if hasattr(dz,'geoms') else [dz]):
        if l.geom_type!='LineString' or l.length<1.2: continue
        q=np.array(l.segmentize(6.).coords); rr=random.Random(int(abs(q[0][0]*31+q[0][1]*17))); bt=rr.choice(['tas','tas','dokuk','tugla']); rn=np.ones(3)*.95 if bt!='dokuk' else hx(rr.choice(RENK['soluk'])); hh=rr.uniform(1.1,1.9)
        for a,c in zip(q,q[1:]):
            W=np.linalg.norm(c-a)
            if W<.15: continue
            m=(a+c)/2; k=(int((m[0]+192)//48),int((m[1]+192)//48)); o=G.get(k)
            if o is None: o=G[k]=Orgu('bina_b%d%d'%k,(k[0]*48-168,0,k[1]*48-168))
            t=(c-a)/W; n=np.array([t[1],-t[0]]); bb=BANT[bt]; ya,yc=[float(mp.oku(P['H'],*p))+BORD for p in(a,c)]; nd_+=1; DV.append([*map(float,a),*map(float,c)]); u0=float(a@t)
            for sg in(1,-1): e0,e1=a+n*sg*.13,c+n*sg*.13; v=lambda h:bb['v0']+(bb['v1']-bb['v0'])*min(1,(h+.6)/max(bb['m'],hh+.6)); o.yuz([(e0[0],ya-.6,e0[1]),(e1[0],yc-.6,e1[1]),(e1[0],yc+hh,e1[1]),(e0[0],ya+hh,e0[1])],[(u0*bb['u'],v(-.6)),((u0+W)*bb['u'],v(-.6)),((u0+W)*bb['u'],v(hh)),(u0*bb['u'],v(hh))],[rn*.6,rn*.6,rn,rn],D_,(n[0]*sg,0,n[1]*sg))
            f0,f1=a-n*.17,c-n*.17; e0,e1=a+n*.17,c+n*.17; R=CEP_['beton']; o.yuz([(e0[0],ya+hh,e0[1]),(e1[0],yc+hh,e1[1]),(f1[0],yc+hh,f1[1]),(f0[0],ya+hh,f0[1])],[(R[0],R[1]),(R[2],R[1]),(R[2],R[1]+.01),(R[0],R[1]+.01)],np.ones(3),Cm,(0,1,0))
    log('bahçe duvarı parça',nd_); sil('bina_b'); sil('bina_d'); sil('bina_h'); BL=[]; tt=0
    for q in list(G.values())+list(DG.values())+list(HG.values()):
        if not q.f: continue
        u=fbx(q); tt+=u; BL.append(dict(m=q.ad,x=float(q.o[0]),y=0.,z=float(q.o[2]),ry=0.,uc=u))
    us=np.array(us); ic=np.array([s.b['ic'] for s in L]); log('sağır yüz üçgeni',ns,'sarmaşık',len(sar)); json.dump(dict(sarmasik=sar,duvar=DV,binalar=BL,kanca=kan,tabela=tab,tepe=[dict(no=s.b['no'],ust=s.ust,y0=s.y0,t=s.t) for s in L]),open(HAR+'mahalle_kanca.json','w'))
    import collections; log('blok',len(BL),'üçgen',tt,'iç bina ort/en çok',us[ic].mean().round(),us[ic].max(),'1200 üstü',int((us>1200).sum()),'halka ort',us[~ic].mean().round(),collections.Counter(s.t for s in L if s.b['ic']),'dükkân',sayac)
def halka_on(s,o,i):
    """bölge dışı fon binaları: derinliksiz ama dokulu cephe"""
    b=s.b; C=b['C']; a=C[i]; c=C[(i+1)%len(C)]; L=b['K'][i]['L']; t=(c-a)/L; F=(a,t,np.array([t[1],-t[0]])); s.gy=min(s.zem(a),s.zem(c)); bt=s.T['bant']
    for k in range(s.n):
        y0=s.yb if k==0 else s.Y[k]; y1=s.Y[k+1]; w=s.Y[k]+.85; Q=[(q0,q1,w,min(y1-.3,w+PEN[s.pen]['h'])) for q0,q1 in s.diz(0,L,s.pen)]; s.sira(o,F,0,L,y0,y1,Q,bt if k or bt!='btb' else 'siva',s.ren,y0,y1-y0)
        for q in Q: s.pencere(o,F,*q,s.pen,der=0,denizlik=False,isik=False)
Bina.halka_on=halka_on

if __name__=='__main__':
    ar=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]; ar=ar or ['hepsi']
    if ar[0]=='hepsi': ar=['plan','zemin','bina','yerlestir','ek','sus','ufuk']
    ren=None
    if 'render' in ar: i=ar.index('render'); ren=ar[i+1:]; ar=ar[:i]
    for a in ar:
        if a=='plan': mp.planla()
        elif a=='zemin': zemin()
        elif a=='bina': bina_uret()
        elif a=='yerlestir': import mahalle_yerles as my; my.yerlestir()
        elif a in('ek','ufuk'): import mahalle_ek as me; getattr(me,a)(sys.modules['__main__'])
        elif a=='sus': import mahalle_sus as ms; ms.sus(sys.modules['__main__'])
        else: print('bilinmeyen adım',a)
    if ren is not None: import mahalle_onizle as mo; mo.calistir(sys.modules['__main__'],ren)
