"""İnsan üretici: MakeHuman/MPFB2 anatomisi + kıyafet kitaplığı + kendi eklerimiz (bıyık, zincir, bel çantası, başörtüsü, terlik).
Çalıştırma: /opt/blender/blender -b -P Tools/blender/insan.py -- <id> [--onizle klasör] [--disa]
Sonuç: Assets/Models/Karakter/<id>.fbx + Assets/Textures/Karakter/<id>.png (renk+AO; alfa = saç kesimi). Malzemeler: 'Insan' (opak), 'InsanSac' (alfa kesmeli)."""
import bpy, bmesh, sys, os, glob, math, importlib, random, json
import numpy as np
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
KOK=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..')); sys.path.insert(0,os.path.dirname(__file__))
V3=lambda *a: Vector(a); rad=math.radians
KOLAC=rad(27); KD={'L':V3(math.sin(KOLAC),0,-math.cos(KOLAC)),'R':V3(-math.sin(KOLAC),0,-math.cos(KOLAC))}
Z,X,ON=V3(0,0,1),V3(1,0,0),V3(0,-1,0)
KEMIKLER=[('Kok',None,Z),('Kalca','Kok',Z),('Bel','Kalca',Z),('Gogus','Bel',Z),('Boyun','Gogus',Z),('Kafa','Boyun',Z),('Cene','Kafa',ON),('KasSol','Kafa',ON),('KasSag','Kafa',ON),('KapakSol','Kafa',ON),('KapakSag','Kafa',ON)]
for _y,_x in(('L',1),('R',-1)): KEMIKLER+=[('Omuz'+_y,'Gogus',X*_x),('UstKol'+_y,'Omuz'+_y,KD[_y]),('OnKol'+_y,'UstKol'+_y,KD[_y]),('El'+_y,'OnKol'+_y,KD[_y]),('Uyluk'+_y,'Kalca',-Z),('Baldir'+_y,'Uyluk'+_y,-Z),('Ayak'+_y,'Baldir'+_y,ON)]
def hx(s): s=s.lstrip('#'); return np.array([int(s[i:i+2],16)/255 for i in(0,2,4)],np.float32)
yum=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))

# ───────────── MPFB bağlantısı ─────────────
def mpfb():
    global HS,D
    import addon_utils; addon_utils.enable('bl_ext.user_default.mpfb',default_set=True)
    m=importlib.import_module('bl_ext.user_default.mpfb.services.humanservice'); HS=m.HumanService; D=os.path.join(os.path.dirname(os.path.dirname(m.__file__)),'data')+'/'
def varlik(ad,tur='*'):
    """Kitaplıktaki klasör adından .mhclo yolu."""
    r=glob.glob(f'{D}{tur}/{ad}/*.mhclo'); assert r,f'kitaplıkta yok: {ad}'; return r[0]

# ───────────── görüntü yardımcıları (dizi: alt satır 0) ─────────────
def oku(im,n=1024):
    c=im.copy(); c.scale(n,n); a=np.empty(n*n*4,np.float32); c.pixels.foreach_get(a); bpy.data.images.remove(c); return a.reshape(n,n,4)
def yaz(ad,a):
    im=bpy.data.images.new(ad,a.shape[1],a.shape[0],alpha=True); im.pixels.foreach_set(a.astype(np.float32).ravel()); im.update(); im.pack(); return im
def lum(a): return a[...,0]*.3+a[...,1]*.59+a[...,2]*.11
def gurultu(p,f,t=0):
    """Ucuz 3B değer gürültüsü 0..1."""
    q=p*f+t*7.1; i=np.floor(q); u=q-i; u=u*u*(3-2*u); r=0
    def h(x,y,z): return np.modf(np.abs(np.sin(x*127.1+y*311.7+z*74.7+t)*43758.547))[0]
    for a in(0,1):
        for b in(0,1):
            for c in(0,1): r=r+h(i[...,0]+a,i[...,1]+b,i[...,2]+c)*(u[...,0] if a else 1-u[...,0])*(u[...,1] if b else 1-u[...,1])*(u[...,2] if c else 1-u[...,2])
    return r
def konum(o,n=1024):
    """Her doku noktasının 3B konumu, normali ve doluluğu."""
    me=o.data; me.calc_loop_triangles(); L=len(me.loops); T=len(me.loop_triangles)
    uv=np.empty(L*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2)
    vi=np.empty(L,np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3)
    tl=np.empty(T*3,np.int32); me.loop_triangles.foreach_get('loops',tl); tl=tl.reshape(-1,3); P=np.zeros((n,n,3),np.float32); N=np.zeros((n,n,3),np.float32); M=np.zeros((n,n),bool)
    for t in tl:
        q=(uv[t]%1.0001)*n-.5; a,b,c=q; x0,y0=np.floor(q.min(0)).astype(int)-1; x1,y1=np.ceil(q.max(0)).astype(int)+2; x0,y0=max(x0,0),max(y0,0); x1,y1=min(x1,n),min(y1,n)
        if x1<=x0 or y1<=y0: continue
        d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1])
        if abs(d)<1e-9: continue
        yy,xx=np.mgrid[y0:y1,x0:x1]; w0=((b[1]-c[1])*(xx-c[0])+(c[0]-b[0])*(yy-c[1]))/d; w1=((c[1]-a[1])*(xx-c[0])+(a[0]-c[0])*(yy-c[1]))/d; w2=1-w0-w1; e=-.25 if abs(d)>8 else -1.2
        m=(w0>=e)&(w1>=e)&(w2>=e)
        if not m.any(): continue
        w=np.stack([w0,w1,w2],-1)[m]; v=vi[t]; P[y0:y1,x0:x1][m]=w@co[v]; N[y0:y1,x0:x1][m]=w@no[v]; M[y0:y1,x0:x1][m]=True
    return P,N,M
def doku_dugumu(mat):
    if not mat or not mat.use_nodes: return None
    b=next((n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None); q=[b.inputs['Base Color']] if b else []; g=set()
    while q:
        s=q.pop(0)
        for l in s.links:
            n=l.from_node
            if n.type=='TEX_IMAGE' and n.image: return n.image
            if n.name not in g: g.add(n.name); q+=list(n.inputs)
    r=[n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE' and n.image]; r.sort(key=lambda i:any(k in i.name.lower() for k in('norm','bump','spec','rough','_n.'))); return r[0] if r else None

# ───────────── desenler: f(P,N,L) -> renk; P metre, L kumaşın kendi parlaklığı (ort. 1) ─────────────
def duz(c): c=hx(c); return lambda P,N: np.broadcast_to(c,P.shape).copy()
def serit(zemin,*b,yumus=.0015):
    """Yatay bantlar: (alt z, üst z, renk)."""
    def f(P,N):
        r=duz(zemin)(P,N)
        for a,u,c in b: m=(yum(a-yumus,a+yumus,P[...,2])*(1-yum(u-yumus,u+yumus,P[...,2])))[...,None]; r=r*(1-m)+hx(c)*m
        return r
    return f
def _cevre(P,N): return np.where(np.abs(N[...,0])>.72,P[...,1],P[...,0])
def ekose(zemin,*b,ara=.075):
    """Kareli gömlek: (faz 0-1, kalınlık 0-1, renk, güç)."""
    def f(P,N):
        r=duz(zemin)(P,N); u=_cevre(P,N)/ara
        for a,k,c,g in b:
            for t in(u,P[...,2]/ara): m=((np.abs((t-a+.5)%1-.5)<k/2)*g)[...,None]; r=r*(1-m)+hx(c)*m
        return r
    return f
def dikey(zemin,c,ara=.02,k=.3,g=1): 
    def f(P,N): m=((np.abs((_cevre(P,N)/ara+.5)%1-.5)<k/2)*g)[...,None]; return duz(zemin)(P,N)*(1-m)+hx(c)*m
    return f
def cicekli(zemin,*rk,boy=.035,sik=.62,tohum=1,yaprak='#4d6b3c'):
    """Basma/yazma çiçeği: yüzeye serpilmiş beş yapraklı çiçekler."""
    def f(P,N):
        r=duz(zemin)(P,N); u=np.stack([_cevre(P,N),P[...,2]],-1)/boy; i=np.floor(u); h=lambda k:np.modf(np.abs(np.sin(i[...,0]*(12.9+k)+i[...,1]*(78.2+k*3)+tohum*k)*43758.5))[0]
        q=u-i-.5-np.stack([h(1)-.5,h(2)-.5],-1)*.45; d=np.hypot(q[...,0],q[...,1]); a=np.arctan2(q[...,1],q[...,0])+h(3)*6.28; v=h(4)<sik; R=.20+.12*np.abs(np.cos(a*2.5)); sc=(h(5)*len(rk)).astype(int)
        y=v&(np.abs(np.sin(a*1+1))<.35)&(d<.46)&(d>.2); r[y]=hx(yaprak)
        for j,c in enumerate(rk): r[v&(d<R)&(sc==j)]=hx(c)
        r[v&(d<.07)]=hx('#f0c64a'); return r
    return f
def orgu(c1,c2=None,ara=.012):
    def f(P,N): t=np.sin(_cevre(P,N)/ara*6.28)*.5+.5; z=np.sin(P[...,2]/ara*6.28*1.4+np.sin(_cevre(P,N)/ara*3.14)*2)*.5+.5; m=(t*z)[...,None]; return hx(c1)*(1-m*.45)+hx(c2 or c1)*(m*.45)
    return f

# ───────────── üretici ─────────────
class Insan:
    def __init__(s,id,t): s.id=id; s.t=t; s.parca=[]; s.ras=random.Random(id); s.uret()
    # 1) anatomi, kitaplık giysileri
    def uret(s):
        t=s.t; i=HS._create_default_human_info_dict(); i['phenotype'].update(dict(gender=1.,age=.6,muscle=.5,weight=.6,height=.5,proportions=.5)|t.get('beden',{})); i['phenotype']['race']=t.get('irk',dict(caucasian=.88,asian=.12,african=0.))
        i.update(rig='default',eyes='low-poly.mhclo',eyebrows=t.get('kas','eyebrow001')+'.mhclo',teeth='teeth_base.mhclo',eyelashes=(t['kirpik']+'.mhclo' if t.get('kirpik') else ''),skin_mhmat=t['ten']+'.mhmat',skin_material_type='GAMEENGINE')
        for k,v in t.get('yuz',{}).items():
            for a in ([k] if not k.startswith('*') else ['l'+k[1:],'r'+k[1:]]): i['targets'].append({'target':a,'value':v})
        q=HS.get_default_deserialization_settings(); q.update(subdiv_levels=0,load_clothes=False); b=HS.deserialize_from_dict(i,q); s.rig=b.parent; s.par={}
        s.par['govde']=b
        for o in list(s.rig.children_recursive)+list(b.children_recursive):
            if o.type=='MESH' and o!=b:
                n=o.name.lower(); s.par['kas' if 'eyebrow' in n else 'kirpik' if 'eyelash' in n else 'dis' if 'teeth' in n else 'goz']=o
        for g in t.get('giysi',[]):
            if 'ad' not in g: continue
            y=HS.add_mhclo_asset(varlik(g['ad'],'clothes'),b,asset_type='Clothes',subdiv_levels=0,material_type='GAMEENGINE'); s.par[g.get('k',g['ad'])]=y; y['g']=json.dumps({k:v for k,v in g.items() if isinstance(v,(int,float,str,bool,list))})
        if t.get('sac'): s.par['sac']=HS.add_mhclo_asset(varlik(t['sac'],'hair'),b,asset_type='Hair',subdiv_levels=0,material_type='GAMEENGINE')
        s.durus(); s.dondur(); s.boya(); s.ekler(); s.birlestir()
    # 2) ortak dinlenme duruşu: bütün kişilerin kemik yönleri aynı olmalı
    def durus(s):
        pb=s.rig.pose.bones; vl=bpy.context.view_layer; M=s.rig.matrix_world; assert abs(M.to_scale().x-1)<1e-4,M
        def dondurr(ad,q): vl.update(); b=pb[ad]; h=b.head.copy(); b.matrix=Matrix.Translation(h)@q.to_matrix().to_4x4()@Matrix.Translation(-h)@b.matrix; vl.update()
        def yonelt(ad,uc,yon): vl.update(); dondurr(ad,(pb[uc].head-pb[ad].head).rotation_difference(yon))
        for y in'LR':
            yonelt('upperarm01.'+y,'lowerarm01.'+y,KD[y]); yonelt('lowerarm01.'+y,'wrist.'+y,KD[y]); yonelt('wrist.'+y,'finger3-1.'+y,KD[y])
            i=1 if y=='L' else -1; vl.update(); el=(pb[f'finger2-1.{y}'].head-pb[f'finger5-1.{y}'].head).normalized()   # başparmak öne: avuç uyluğa baksın
            hed=ON-KD[y]*ON.dot(KD[y]); a=el-KD[y]*el.dot(KD[y]); aci=a.angle(hed)*(1 if a.cross(hed).dot(KD[y])>0 else -1); dondurr('lowerarm02.'+y,Quaternion(KD[y],aci*.45)); vl.update(); dondurr('wrist.'+y,Quaternion(KD[y],aci*.55)); vl.update()
            ic=KD[y].cross(ON).normalized()*-i; ic=ic if ic.x*i<0 else -ic
            for f,ac in((2,(16,22,14)),(3,(22,26,16)),(4,(27,29,18)),(5,(32,30,18)),(1,(6,10,10))):
                for j,g in enumerate(ac):
                    n=f'finger{f}-{j+1}.{y}'; vl.update(); d=(pb[n].tail-pb[n].head).normalized(); e=d.cross(ic); 
                    if e.length>.05: dondurr(n,Quaternion(e.normalized(),rad(g)))
            yonelt('upperleg01.'+y,'lowerleg01.'+y,-Z); yonelt('lowerleg01.'+y,'foot.'+y,-Z)
            vl.update(); d=pb['foot.'+y].tail-pb['foot.'+y].head; d0=V3(d.x,d.y,0); hed=V3(.10*i,-1,0).normalized()*d0.length; dondurr('foot.'+y,Quaternion(Z,d0.angle(hed)*(1 if d0.cross(hed).z>0 else -1)))
        vl.update(); h=lambda n:pb[n].head.copy(); J={}
        J['Kalca']=(h('upperleg01.L')+h('upperleg01.R'))/2+Z*.05; J['Bel']=h('spine04'); J['Gogus']=h('spine02'); J['Boyun']=h('neck01'); J['Kafa']=h('head'); J['Cene']=h('jaw')
        for a in('Kalca','Bel','Gogus','Boyun','Kafa','Cene'): J[a].x=0
        for y,a in(('L','Sol'),('R','Sag')):
            J['Omuz'+y]=h('clavicle.'+y); J['UstKol'+y]=h('upperarm01.'+y); J['OnKol'+y]=h('lowerarm01.'+y); J['El'+y]=h('wrist.'+y); J['Uyluk'+y]=h('upperleg01.'+y); J['Baldir'+y]=h('lowerleg01.'+y); J['Ayak'+y]=h('foot.'+y); J['Kapak'+a]=h('orbicularis03.'+y); J['Kas'+a]=h('oculi02.'+y)
        s.J=J; s.ata={b.name:(b.parent.name if b.parent else None) for b in s.rig.data.bones}
    def esle(s,ad):
        """163 MakeHuman kemiğini oyunun 25 kemiğine toplar."""
        n=ad.split('.')[0]; y=ad[-1] if ad[-2:] in('.L','.R') else ''; S={'L':'Sol','R':'Sag'}.get(y)
        if n=='orbicularis03': return 'Kapak'+S
        if n in('oculi01','oculi02'): return 'Kas'+S
        for k,v in(('upperarm','UstKol'),('lowerarm','OnKol'),('wrist','El'),('metacarpal','El'),('finger','El'),('clavicle','Omuz'),('shoulder','Omuz'),('upperleg','Uyluk'),('lowerleg','Baldir'),('foot','Ayak'),('toe','Ayak')):
            if n.startswith(k): return v+y
        if n in('root','pelvis','spine05'): return 'Kalca'
        if n in('spine04','spine03'): return 'Bel'
        if n.startswith('spine') or n=='breast': return 'Gogus'
        if n.startswith('neck'): return 'Boyun'
        a=ad
        while a:
            if a=='jaw': return 'Cene'
            a=s.ata.get(a)
        return 'Kafa'
    # 3) duruşu ve gizleme maskelerini sabitle, ağırlıkları topla
    def dondur(s):
        yeni={}; b=s.par['govde']; ms=[m for m in b.modifiers if m.type=='MASK' and 'elper' not in m.name and 'elper' not in m.vertex_group and m.vertex_group!='body']
        if s.t.get('ten_kalsin'):   # kesilen giysinin açıkta bıraktığı ten maskeyle silinmesin (verilen kemiklere bağlı köşeler)
            kb={g.index:s.esle(g.name) for g in b.vertex_groups if g.name in s.ata}; ac=[v.index for v in b.data.vertices if sum(g.weight for g in v.groups if kb.get(g.group,'').startswith(tuple(s.t['ten_kalsin'])))>.25]
            for m in ms: b.vertex_groups[m.vertex_group].remove(ac)
        for k,o in list(s.par.items())+[('tam',b)]:
            for m in ms: m.show_viewport=k!='tam'
            bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
            e=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg); me.transform(o.matrix_world); n=bpy.data.objects.new(k,me); bpy.context.scene.collection.objects.link(n)
            gad=[g.name for g in o.vertex_groups]; kem={i:s.esle(a) for i,a in enumerate(gad) if a in s.ata}; W=[]
            for v in me.vertices:
                w={}
                for g in v.groups:
                    if g.group in kem and g.weight>1e-4: w[kem[g.group]]=w.get(kem[g.group],0)+g.weight
                W.append(w or {'Kafa':1.})
            n.vertex_groups.clear(); s.agirlik(n,W); yeni[k]=n
            im=doku_dugumu(o.data.materials[0] if o.data.materials else None); n['im']=im.name if im else ''; n['g']=o.get('g','{}'); me.materials.clear()
            for uv in list(me.uv_layers)[1:]: me.uv_layers.remove(uv)
        for o in list(bpy.data.objects):
            if o not in yeni.values(): bpy.data.objects.remove(o)
        s.tam=yeni['tam']; s.par={k:v for k,v in yeni.items() if k!='tam'}; g=s.par['govde']; z=min(v.co.z for o in yeni.values() for v in o.data.vertices)
        for o in yeni.values(): o.data.transform(Matrix.Translation((0,0,-z)))
        for v in s.J.values(): v.z-=z
        s.boy=max(v.co.z for v in g.data.vertices); s.gz=lambda u:u*s.boy
        for k,o in yeni.items():
            q=json.loads(o['g'])
            if 'kes_alt' in q: s.kes(o,V3(0,0,q['kes_alt']*s.boy),V3(0,0,-1))
            if 'kes_ust' in q: s.kes(o,V3(0,0,q['kes_ust']*s.boy),V3(0,0,1))
            if 'sil_kutu' in q:   # doku dikdörtgenindeki parçayı (ör. kravat) çıkarır
                k0=q['sil_kutu']; bm=bmesh.new(); bm.from_mesh(o.data); ul=bm.loops.layers.uv[0]; bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(k0[0]<l[ul].uv.x<k0[1] and k0[2]<l[ul].uv.y<k0[3] for l in f.loops)],context='FACES'); bm.to_mesh(o.data); bm.free()
            if 'kol_kes' in q: s.kol_kes(o,q['kol_kes'])
            if 'sivri' in q: s.sivri(o,q['sivri'])
            if 'sis' in q:
                for v in o.data.vertices: v.co+=v.normal*q['sis']
            if 'topuz_arkasi' in q:   # duvak topuzun önünden değil arkasından başlasın
                H=[v.co for v in yeni['sac'].data.vertices]; zt=max(c.z for c in H); yb=max(c.y for c in H if c.z>zt-.045); s.kes(o,V3(0,yb-.012,zt-q['topuz_arkasi']),V3(0,-1,1).normalized())
            if 'yaka_otur' in q:   # yaka kenarı boyna otursun, arasından boşluk görünmesin
                A=BVHTree.FromPolygons([v.co.copy() for v in s.tam.data.vertices],[list(f.vertices) for f in s.tam.data.polygons]); bm=bmesh.new(); bm.from_mesh(o.data); b=s.J['Boyun']; kn={v for v in bm.verts if v.is_boundary and v.co.z>b.z-.09 and abs(v.co.x)<.12}; ik={e.other_vert(v) for v in kn for e in v.link_edges}-kn
                for K,h,k in((kn,.0025,1.),(ik,.005,.7)):
                    for v in K:
                        p,n,_,_=A.find_nearest(v.co)
                        if p: v.co=v.co.lerp(p+n*h,k)
                bm.to_mesh(o.data); bm.free()
        for g in s.t.get('giysi',[]):
            if g.get('bol'): s.adala(g.get('k',g['ad']))
        s.ittir()
        s.agac=s.bvh()
    def kol_kes(s,o,f):
        """Kısa gelen ceket kolu: kol boyunun f oranından sonrasını keser."""
        bm=bmesh.new(); bm.from_mesh(o.data)
        for y,i in(('L',1),('R',-1)):
            a=s.J['UstKol'+y]; L=(s.J['El'+y]-a).length; kol=lambda c:c.x*i>a.x*i and (c-a-KD[y]*(c-a).dot(KD[y])).length<.16 and (c-a).dot(KD[y])>L*.5; F=[q for q in bm.faces if kol(q.calc_center_median())]; g=set(F)|{e for q in F for e in q.edges}|{v for q in F for v in q.verts}
            bmesh.ops.bisect_plane(bm,geom=list(g),plane_co=a+KD[y]*L*f,plane_no=KD[y],clear_outer=True)
        bm.to_mesh(o.data); bm.free()
    def sivri(s,o,boy):
        """Sivri burunlu ayakkabı: burnu öne uzatır, ucu ayak eksenine doğru daraltır."""
        for i in(1,-1):
            V=[v for v in o.data.vertices if v.co.x*i>0]
            if not V: continue
            y0,y1=min(v.co.y for v in V),max(v.co.y for v in V); on=[v.co for v in V if v.co.y<y0+(y1-y0)*.22]; u=min(on,key=lambda c:c.y).x; m=(min(c.x for c in on)+max(c.x for c in on))/2; m=m*.6+u*.4
            for v in V:
                k=max(0,min(1,(y0+(y1-y0)*.42-v.co.y)/((y1-y0)*.42)))
                if v.co.z<.12: v.co.x=m+(v.co.x-m)*(1-.62*k**1.6); v.co.y-=boy*k**1.5; v.co.z+=.006*k**2*(v.co.z<.05)-.35*max(0,v.co.z-.03)*k**2
    def adala(s,k):
        """Takım halindeki giysiyi yüksekliğine göre üst, alt ve ayakkabı parçalarına böler."""
        o=s.par.pop(k); me=o.data; P=list(range(len(me.vertices)))
        def kok(i):
            while P[i]!=i: P[i]=P[P[i]]; i=P[i]
            return i
        for e in me.edges: P[kok(e.vertices[0])]=kok(e.vertices[1])
        A={}; X_={}
        for v in me.vertices: A.setdefault(kok(v.index),[]).append(v.co.z); X_.setdefault(kok(v.index),[]).append(abs(v.co.x))
        for q,z in list(A.items()):   # gömlek pantolona dikiliyse belden ayır
            if min(z)<.25*s.boy and max(z)>.70*s.boy:
                z0=(.565 if s.t['beden']['gender']>.5 else .60)*s.boy; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,z0),plane_no=(0,0,1)); kn=[e for e in bm.edges if all(abs(v.co.z-z0)<1e-5 for v in e.verts)]; bmesh.ops.split_edges(bm,edges=kn); bm.to_mesh(me); bm.free(); s.par[k]=o; return s.adala(k)
        T={q:'ayakkabi' if max(z)<.13*s.boy else ('ust' if sum(z)/len(z)>.565*s.boy or sum(X_[q])/len(X_[q])>.16*s.boy else 'alt') for q,z in A.items()}
        for a in('ust','alt','ayakkabi'):
            n=o.copy(); n.data=me.copy(); bpy.context.scene.collection.objects.link(n); bm=bmesh.new(); bm.from_mesh(n.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if T[kok(v.index)]!=a],context='VERTS'); bm.to_mesh(n.data); bm.free(); g=next((x for x in s.t['giysi'] if x.get('k')==a and not x.get('ad')),None)
            if len(n.data.vertices) and a not in s.par and not(g and g.get('sil')): s.par[a]=n
            else: bpy.data.objects.remove(n)
            if g and 'sis' in g and a in s.par:
                for v in s.par[a].data.vertices: v.co+=v.normal*g['sis']
        bpy.data.objects.remove(o)
    def ittir(s):
        """Üst giysi alt giysinin içine girmesin: normali boyunca dışarı it, komşulara yay."""
        for ic,dis in(('alt','ust'),):
            if ic not in s.par or dis not in s.par: continue
            ot=s.bvh(ic); o=s.par[dis]; o.data.update(); V=o.data.vertices; D=np.zeros(len(V)); K=[[] for _ in V]
            for e in o.data.edges: a,b=e.vertices; K[a].append(b); K[b].append(a)
            for v in V:
                q=v.co-v.normal*.001
                for _ in range(6):
                    h=ot.ray_cast(q,v.normal,.035)
                    if h[0] is None: break
                    D[v.index]=(h[0]-v.co).dot(v.normal)+.006; q=h[0]+v.normal*.0008
            for _ in range(5): D=np.maximum(D,np.array([np.mean([D[j] for j in k]) if k else 0 for k in K]))
            N=[v.normal.copy() for v in V]
            for v,n in zip(V,N): v.co+=n*float(D[v.index])
            o.data.update()
    def ustte(s,ic,dis,pay=.004):
        o=s.par[dis]; me=o.data; q=s.par[ic]; gn=[g.name for g in q.vertex_groups]; kol=[sum(x.weight for x in v.groups if gn[x.group].startswith(('UstKol','OnKol','El')))>.45 for v in q.data.vertices]; ot=BVHTree.FromPolygons([v.co.copy() for v in q.data.vertices],[list(f.vertices) for f in q.data.polygons if not any(kol[i] for i in f.vertices)])
        for _ in range(3):
            me.update(); it={}
            def bak(c,n,vs):
                h=ot.ray_cast(c-n*.001,n,.03)[0]
                if h: d=(h-c).dot(n)+pay; [it.__setitem__(i,max(it.get(i,0),d)) for i in vs]
            for v in me.vertices: bak(v.co,v.normal,[v.index])
            for f in me.polygons: bak(f.center,f.normal,f.vertices)
            for e in me.edges: a,b=(me.vertices[i] for i in e.vertices); bak((a.co+b.co)/2,((a.normal+b.normal)/2).normalized(),e.vertices)
            if not it: break
            N={i:me.vertices[i].normal.copy() for i in it}
            for i,d in it.items(): me.vertices[i].co+=N[i]*min(d,.009)
    def yirtik(s,k):
        """Kumaştaki dar yarıkları (dikiş açıkları) kapatır: iki kenarı orta çizgiye çeker."""
        o=s.par[k]; bm=bmesh.new(); bm.from_mesh(o.data); K={}
        for e in bm.edges:
            if e.is_boundary: p,q=e.verts; K.setdefault(p,[]).append(q); K.setdefault(q,[]).append(p)
        gor=set()
        for v0 in K:
            if v0 in gor: continue
            L=[]; yg=[v0]
            while yg:
                v=yg.pop()
                if v in gor: continue
                gor.add(v); L.append(v); yg+=K[v]
            P=np.array([v.co for v in L]); Q=P[:,[0,2]]; o_=Q.mean(0); u=np.linalg.svd(Q-o_)[2][0]; b=(Q-o_)@u; e=(Q-o_)@np.array([-u[1],u[0]]); boy,en=np.ptp(b),np.ptp(e)
            if len(L)>3 and boy<.45 and en<.45*boy and en<.09 and np.ptp(P[:,1])<.12:      # eğik yarıklar için ana eksene göre
                print('YIRTIK',s.id,k,len(L),round(boy,3),round(en,3))
                for v,q in zip(L,b): v.co.x,v.co.z=o_+q*u
        bm.to_mesh(o.data); bm.free(); o.data.update()
    def altini_at(s,ic,dis):
        """Sadeleştirmeden sonra dıştaki giysiyi delen iç kumaşı atar, kenarda kalanı içeri çeker."""
        if ic not in s.par: return
        o=s.par[ic]; me=o.data; me.update(); ot=s.bvh(dis); gn=[g.name for g in o.vertex_groups]
        kol=[sum(x.weight for x in v.groups if gn[x.group].startswith(('UstKol','OnKol','El')))>.5 for v in me.vertices]
        ort=lambda c,n:ot.ray_cast(c-n*.001,n,.05)[0] is not None or ot.ray_cast(c+n*.001,-n,.02)[0] is not None
        at=set()
        for f in me.polygons:
            if any(kol[i] for i in f.vertices) or not ort(f.center,f.normal): continue
            if all(ort(f.center.lerp(me.vertices[i].co,.8),f.normal) for i in f.vertices): at.add(f.index)
        N=[v.normal.copy() for v in me.vertices]; V=[ort(v.co,n) and not k for v,n,k in zip(me.vertices,N,kol)]
        for v,n,q in zip(me.vertices,N,V):
            if q: v.co-=n*.008
        bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in at],context='FACES'); bm.to_mesh(me); bm.free(); me.update()
    def kes(s,o,p,n):
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=p,plane_no=n,clear_outer=True); bm.to_mesh(o.data); bm.free()
    def agirlik(s,o,W):
        G={k:o.vertex_groups.new(name=k) for k,_,_ in KEMIKLER}
        for i,w in enumerate(W):
            w=sorted(w.items(),key=lambda x:-x[1])[:4]; t=sum(b for _,b in w) or 1
            for k,b in w: G[k].add([i],b/t,'REPLACE')
    def bvh(s,*ks):
        V,F=[],[]
        for k,o in s.par.items():
            if ks and k not in ks or not ks and k in('goz','dis','kas','sac','kirpik'): continue
            b=len(V); V+=[v.co.copy() for v in o.data.vertices]; F+=[[b+i for i in p.vertices] for p in o.data.polygons]
        return BVHTree.FromPolygons(V,F)
    # 4) boyama
    def boya(s):
        t=s.t; H=s.J['Kafa']; s.im={}
        for k,o in s.par.items():
            im=bpy.data.images.get(o['im']) if o['im'] else None; a=oku(im,2048 if k=='govde' else 1024) if im else np.ones((256,256,4),np.float32)*.8
            if k=='govde': a=s.ten_boya(o,a)
            elif k=='sac': c=hx(t.get('sac_renk','#1d1612')); L=lum(a); m=a[...,3]>.4; L=np.clip(L/max(1e-3,L[m].mean()),.35,1.9); L=1+(L-1)*(.45 if c.mean()>.35 else 1.); a[...,:3]=np.clip(c*L[...,None]*1.05,0,1)
            elif k=='kas': a[...,:3]=hx(t.get('kas_renk',t.get('sac_renk','#1d1612')))
            elif k=='kirpik':
                a[...,:3]=.03
                if t.get('canli'): bm=bmesh.new(); bm.from_mesh(o.data); z0=s.J['KapakSol'].z-.0015; bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().z<z0],context='FACES'); bm.to_mesh(o.data); bm.free()
            elif k=='goz': L=lum(a)[...,None]; a[...,:3]=np.clip((a[...,:3]*.5+L*.5*np.array([1.12,.98,.86]))*hx(t.get('goz_ton','#e8ddd4')),0,1); a=s.goz_canli(o,a) if t.get('canli') else a
            elif k!='dis':
                g=next((x for x in t.get('giysi',[]) if x.get('k',x.get('ad'))==k),{})
                if 'renk' in g:
                    P,N,M=konum(o); f=g['renk'] if callable(g['renk']) else duz(g['renk']); L=lum(a); L=np.clip(L/max(.02,np.median(L[M]) if M.any() else .5),.55,2.); L=1+(L-1)*g.get('doku',.75); a[...,:3]=np.clip(f(P,N)*L[...,None],0,1)
                if 'takim' in g: a[...,:3]=s.takim_boya(o,a,**g['takim'])
                if g.get('opak',True): a[...,3]=1
            s.im[k]=yaz(s.id+'_'+k,a)
    def goz_canli(s,o,a):
        """Parlak göz akı, koyu ama okunan iris ve iki gözde aynı yerde ışık noktası."""
        P,N,M=konum(o); L=lum(a); ak=yum(.30,.55,L)[...,None]; iris=hx(s.t.get('iris','#4a2c18')); a[...,:3]=ak*np.clip(np.array([.97,.94,.90])*(.55+.5*L[...,None]/max(.3,np.percentile(L[M],80))),0,1)+(1-ak)*np.clip(iris*(.35+2.6*L[...,None]),0,1)
        for i in(1,-1):
            V=[v.co for v in o.data.vertices if v.co.x*i>0]; y=min(c.y for c in V); on=[c for c in V if c.y<y+.002]; cx,cz=(sum(c.x for c in on)/len(on),sum(c.z for c in on)/len(on)); w=(P[...,0]*i>0)&(P[...,1]<y+.006)
            a[w&(np.hypot(P[...,0]-cx+.0022,P[...,2]-cz-.0020)<.00125),:3]=1.
        return a
    def takim_boya(s,o,a,ceket='#2a2f45',gomlek='#f2f0ea',kravat='#6b1f2a',kutu=(.84,.96,.72,.99),gkutu=None,kirisik=0.,acik=None):
        """Takım elbise: ceket, gömlek ve kravat dokudaki yerlerine göre ayrı renk alır. kutu: kravatın doku dikdörtgeni."""
        P,N,M=konum(o); n=a.shape[0]; v,u=np.mgrid[0:n,0:n]/n; L=lum(a); kr=(u>kutu[0])&(u<kutu[1])&(v>kutu[2])&(v<kutu[3]); go=((L>.5) if not gkutu else (u>gkutu[0])&(u<gkutu[1])&(v>gkutu[2])&(v<gkutu[3]))&~kr; ce=~kr&~go
        r=np.zeros((n,n,3),np.float32); w=lambda m:np.clip(L/max(.02,np.median(L[m&M]) if (m&M).any() else .5),.5,1.8)[...,None]
        r[ce]=(hx(ceket)*(1+(w(ce)-1)*.6)*(.90+.20*gurultu(P*np.array([1,1,.12]),900,6)[...,None]))[ce]; r[go]=(hx(gomlek)*(1+(w(go)-1)*(.35 if not gkutu else .10)))[go]; r[kr]=(hx(kravat)*(1+(w(kr)-1)*.8))[kr]
        if acik:   # yakası açık gömlek: V içinde ten
            x,z=np.abs(P[...,0]),P[...,2]; za=s.J['Boyun'].z-acik; g=(z-za)*.36; on=go&(P[...,1]<s.J['Boyun'].y); ten=hx('#b87a50')*(.92+.12*gurultu(P,60,3))[...,None]; m=on&(x<g)&(u<.785)&(v>.59)&(v<.82); r[m]=ten[m]; r[on&(x>=g)&(x<g+.004)&(z>za)&(v>.59)&(u<.785)]*=.62; r[on&(z<za)&(x<.0012)]*=.6; r[on&(z<za-.02)&(np.hypot(x,(za-z)%.075-.035)<.005)]=hx('#f3ead8')
        if kirisik:   # ilikli düğmeden dışa açılan gergin kumaş çizgileri, koltuk altı ve dirsek kırışığı
            x,z=P[...,0],P[...,2]; zd=s.boy*.625; q=np.arctan2(z-zd,np.abs(x)+1e-4); R=np.hypot(x,z-zd); c=np.clip(np.sin(q*17+gurultu(P,22,7)*5),0,1)**2*np.exp(-((R-.085)/.060)**2)*(P[...,1]<s.J['Gogus'].y)*np.exp(-(q/.42)**2)*(gurultu(P,38,5)*.7+.5)
            e=sum(np.clip(np.sin((P@np.array(KD[y]))*120+gurultu(P,30,8)*7),0,1)**2*np.exp(-(((P-np.array(s.J['OnKol'+y]))@np.array(KD[y]))/.05)**2)*(np.linalg.norm(P-np.array(s.J['OnKol'+y]),axis=-1)<.13)*gurultu(P,45,6) for y in'LR'); r=r*(1-np.clip((c+e)*kirisik,0,.5)*ce)[...,None]
        return np.clip(r,0,1)
    def ten_boya(s,o,a):
        t=s.t; P,N,M=konum(o,2048); H=s.J['Kafa']; x,y,z=P[...,0],P[...,1],P[...,2]; bz=s.boy; a[...,:3]=np.clip(a[...,:3]*hx(t.get('ton','#ffffff'))*t.get('parlak',1.),0,1)
        gr=gurultu(P,900,1)*.6+gurultu(P,420,2)*.4; ag=s.agiz_z(); bu=ag+.030; yuz=(y<H.y+.01)
        a[...,:3]=np.clip(a[...,:3]*(1-.10*(gurultu(P,55,3)-.5)[...,None]),0,1)
        # yanak, burun ucu, kulak: kan rengi
        k=np.exp(-(((np.abs(x)-.042)/.022)**2+((z-(ag+.040))/.022)**2))*yuz*.5+np.exp(-((x/.016)**2+((z-bu-.012)/.014)**2))*(y<H.y-.09)*.5; k=(k*t.get('allik',.45))[...,None]; a[...,:3]=a[...,:3]*(1-k)+a[...,:3]*np.array([1.06,.72,.66])*k
        if t.get('sakal_golge'):
            c=hx(t.get('sakal_renk','#2b2522')); u=s.par and .062; alt=yum(ag-.075,ag-.050,z); ust=1-yum(ag+.018+np.clip(np.abs(x)-.03,0,1)*1.1,ag+.030+np.clip(np.abs(x)-.03,0,1)*1.1,z); on=1-yum(H.y+.005,H.y+.03,y)
            dud=1-np.exp(-((x/.026)**4+((z-ag)/.0085)**4)); m=alt*ust*on*dud*M*(1-yum(s.J['KapakSol'].z-.030,s.J['KapakSol'].z-.006,z)); m=m*t['sakal_golge']*(.55+.75*gr); m=np.clip(m,0,.96)[...,None]; a[...,:3]=a[...,:3]*(1-m)+(a[...,:3]*.25+c*.75)*m
        if t.get('biyik_golge',0) or t.get('biyik'):
            m=np.exp(-((x/.028)**4+((z-(ag+.009))/.006)**2))*(y<H.y-.06)*(z<s._bz+.001)*.75*M; a[...,:3]=a[...,:3]*(1-m[...,None])+hx(t.get('biyik',{}).get('renk',t.get('sac_renk','#1d1612')))*m[...,None]
        if t.get('kafa_golge'):   # kazınmış/seyrek saç dibi
            g=t['kafa_golge']; q=yum(g.get('alt',.02),g.get('alt',.02)+.02,z-H.z-g.get('ara',.045)-np.clip(-(y-H.y+.02),0,1)*g.get('egim',.9)+np.clip(-(g.get('acik',9.)-(z-H.z)),0,1)*9)*M; q*=(1-yum(g.get('tepe',9)-.02,g.get('tepe',9)+.01,z-H.z)); m=np.clip(q*g.get('guc',.6)*(.55+.7*gr),0,.95)[...,None]; a[...,:3]=a[...,:3]*(1-m)+hx(g.get('renk',t.get('sac_renk','#1d1612')))*m
        if t.get('kol_kili'): m=(np.exp(-((z-s.J['OnKolL'].z+.09)/.12)**2)*(np.abs(x)>.24)*(gurultu(P*np.array([1,1,.35]),700,5)>.66)*t['kol_kili'])[...,None]; a[...,:3]*=1-m*.28
        if t.get('corap'):
            c=hx(t['corap']['renk']); u=t['corap'].get('boy',.13)*bz; m=(1-yum(u-.002,u+.002,z))[...,None]; ku=(.93+.07*np.sin(z*1500))*np.where(np.abs(z-u+.012)<.012,.9+.1*np.sin(np.arctan2(y,x)*90),1); a[...,:3]=a[...,:3]*(1-m)+np.clip(c*ku[...,None],0,1)*m
            for q in t['corap'].get('serit',[]): m=((z>u-q[0]-q[1])&(z<u-q[0]))[...,None]; a[...,:3]=np.where(m,hx(q[2]),a[...,:3])
        if t.get('ruj'): m=((1-yum(.72,1.08,np.sqrt((x/(.0240*t.get('dudak_en',1)))**2+((z-ag)/np.where(z>ag,.0085,.0105))**2)))*(y<H.y-.07)*t.get('ruj_guc',.6)*M)[...,None]; a[...,:3]=a[...,:3]*(1-m)+hx(t['ruj'])*m
        if t.get('kontur'):
            g=t['kontur']; X=np.abs(x); m=np.exp(-(((X-.056-(z-ag-.045)*.35)/.012)**2+((z-(ag+.040+(X-.05)*.9))/.013)**2))+np.exp(-((z-(s.boy-.045))/.016)**2)*.7+np.exp(-(((X-.010)/.003)**2+((z-(s._bz+.022))/.018)**2))*.7+np.exp(-((z-(ag-.050))/.010)**2)*(X<.055)*.6; m=np.clip(m*g*.8*(y<H.y-.0)*M,0,.6)[...,None]; a[...,:3]=a[...,:3]*(1-m)+a[...,:3]*np.array([.76,.62,.54])*m
            i=np.exp(-((x/.0035)**2+((z-(s._bz+.022))/.020)**2))+np.exp(-(((X-.036)/.012)**2+((z-(ag+.050))/.006)**2)); i=np.clip(i*g*.5*(y<H.y-.04)*M,0,.5)[...,None]; a[...,:3]=a[...,:3]*(1-i)+np.array([1,.90,.82])*i
        if t.get('kalem'):
            d=np.sqrt((x/(.0240*t.get('dudak_en',1)))**2+((z-ag)/np.where(z>ag,.0085,.0105))**2); m=(np.exp(-((d-1)/.12)**2)*(y<H.y-.07)*.75*M)[...,None]; a[...,:3]=a[...,:3]*(1-m)+hx(t['kalem'])*m
        if t.get('kalip_kas'):
            q=np.array([(abs(v.co.x),v.co.z) for v in s.par['kas'].data.vertices]); K=np.polyfit(q[:,0],q[:,1],2); X=np.abs(x); u=np.clip((X-.013)/.040,0,1); zk=np.polyval(K,X)+.001; en=.0052*(1-u)**.45*np.clip((X-.011)/.003,0,1)+.0004
            m=(1-yum(.85,1.15,np.abs(z-zk)/en))*(X>.011)*(X<.056)*(y<H.y-.03)*M; m=(m*t['kalip_kas'])[...,None]; a[...,:3]=a[...,:3]*(1-m)+hx(t.get('kas_renk','#120c0a'))*m
        if t.get('far'):
            for i in(1,-1): e=s.J['KapakSol']; m=(np.exp(-(((x-e.x*i)/.018)**4+((z-e.z-.0075)/.0058)**2))*(y<H.y-.06)*.6*M)[...,None]; a[...,:3]=a[...,:3]*(1-m)+hx(t['far'])*m
        a[...,3]=1; return a
    def agiz_z(s):
        """Dudakların birleştiği yükseklik: çene ağırlıklı en üst ön köşe. Ayrıca burun altı (bz)."""
        if hasattr(s,'_az'): return s._az
        g=s.par['govde']; G=s.bvh('govde'); c=g.vertex_groups['Cene'].index; L=[]
        for v in g.data.vertices:
            if abs(v.co.x)<.012 and v.co.y<s.J['Kafa'].y-.05 and any(q.group==c and q.weight>.5 for q in v.groups):
                h=G.ray_cast(V3(v.co.x,-1,v.co.z),V3(0,1,0),2)[0]
                if h and abs(h.y-v.co.y)<.004: L.append(v.co.z)
        s._az=max(L); y=lambda z:G.ray_cast(V3(0,-1,z),V3(0,1,0),2)[0].y; y0=y(s._az+.007); s._bz=next((z for z in np.arange(s._az+.008,s._az+.05,.0007) if y(z)<y0-.0055),s._az+.02); s._dy=y0; return s._az
    # 5) ekler
    def isin(s,p,d,m=.6,ag=None): r=(ag or s.agac).ray_cast(p,d,m); return (r[0],r[1]) if r[0] else (None,None)
    def yeni(s,ad,V,F,UV,W,renk,sac=False,duz=False):
        """Kendi çizdiğimiz parça. UV yüz köşesi başına; W köşe başına ağırlık sözlüğü ya da tek sözlük; renk: dizi doku ya da '#rrggbb'."""
        me=bpy.data.meshes.new(ad); me.from_pydata([tuple(v) for v in V],[],F); u=me.uv_layers.new(name='UV'); i=0
        for f,q in zip(F,UV):
            for c in q: u.data[i].uv=c; i+=1
        me.polygons.foreach_set('use_smooth',[not duz]*len(F)); me.validate(); o=bpy.data.objects.new(ad,me); bpy.context.scene.collection.objects.link(o); s.agirlik(o,[W]*len(V) if isinstance(W,dict) else W)
        a=renk if isinstance(renk,np.ndarray) else np.concatenate([np.broadcast_to(hx(renk),(8,8,3)),np.ones((8,8,1))],-1); s.par[ad]=o; s.im[ad]=yaz(s.id+'_'+ad,a); o['sac']=sac; return o
    def yakin_w(s,p,ks=None):
        """En yakın gövde/giysi köşesinin ağırlığı."""
        if not hasattr(s,'_kd'):
            from mathutils.kdtree import KDTree
            L=[(o,v) for k,o in s.par.items() if k not in('goz','dis','kas','sac','kirpik') and k in s.im for v in o.data.vertices]; s._kd=KDTree(len(L)); s._kl=L
            for i,(o,v) in enumerate(L): s._kd.insert(v.co,i)
            s._kd.balance()
        o,v=s._kl[s._kd.find(p)[1]]; return {o.vertex_groups[g.group].name:g.weight for g in v.groups}
    def boru(s,ad,yol,r,renk,kapali=False,n=6,sek=None,**k):
        """Yol boyunca halkalar; r sayı ya da (en,kal) listesi."""
        yol=[Vector(p) for p in yol]; m=len(yol); V=[]; W=[]; nor=k.pop('nor',None)
        for i,p in enumerate(yol):
            t=(yol[(i+1)%m]-yol[i-1] if kapali else yol[min(i+1,m-1)]-yol[max(i-1,0)]).normalized(); u=(nor[i] if nor else Z); b=t.cross(u).normalized(); u=b.cross(t).normalized(); a=r[i] if isinstance(r,list) else r; e,c=(a if isinstance(a,tuple) else (a,a)); w=k.get('W') or s.yakin_w(p)
            for j in range(n): q=2*math.pi*j/n+(math.pi/4 if n==4 else 0); V.append(p+b*e*math.cos(q)+u*c*math.sin(q)); W.append(w)
        F,UV=[],[]
        for i in range(m if kapali else m-1):
            for j in range(n): i2=(i+1)%m; F.append((i*n+j,i*n+(j+1)%n,i2*n+(j+1)%n,i2*n+j)); UV.append([(i/m,j/n),(i/m,(j+1)/n),((i+1)/m,(j+1)/n),((i+1)/m,j/n)])
        if not kapali: F+=[tuple(range(n))[::-1],tuple((m-1)*n+j for j in range(n))]; UV+=[[(0,0)]*n,[(.99,0)]*n]
        return s.yeni(ad,V,F,UV,W,renk)
    def ekler(s):
        if s.t.get('kalip_kas'): bpy.data.objects.remove(s.par.pop('kas')); s.im.pop('kas')
        for ad,a in s.t.get('ek',[]): getattr(s,'e_'+ad)(**a)
        if s.t.get('biyik'): s.e_biyik(**s.t['biyik'])
        bpy.data.objects.remove(s.tam)
    def e_biyik(s,en=.034,kal=.0075,yuk=.012,dus=.004,renk=None,kir=.0):
        """Pala bıyık: üst dudak ile burun altı arasına oturan, tel dokulu kütle."""
        ag=s.agiz_z(); G=s.bvh('govde'); n=19; m=6; V=[]; F=[]; UV=[]; ust=min(s._bz+.001,ag+.006+yuk); y0=s._dy
        for i in range(n):
            u=i/(n-1)*2-1; au=abs(u); xx=u*en; f=max(0,1-au**2.4)**.6; a=ag+.0035-dus*au**1.6*1.7; b=max(a+.001,a+(ust-a)*(.25+.75*f)*(1-.5*au**3)-.001*(au<.07)); k=kal*(.35+.65*f)*(.8 if au<.07 else 1)+.0006
            for j in range(m):
                v=j/(m-1); zz=b+(a-b)*v; h,no=s.isin(V3(xx,-1,zz),V3(0,1,0),2,G); y=h.y if h else y0; yt,_=s.isin(V3(xx,-1,ag+.006-dus*au),V3(0,1,0),2,G); yt=yt.y if yt else y0; y=max(y,yt-.0045); V.append(V3(xx,y,zz)+V3(xx*7,-1,-.12).normalized()*(k*math.sin(math.pi*min(1,.10+v*.78))**.65-(.0015 if j==0 else 0)))
        for i in range(n-1):
            for j in range(m-1): F.append((i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j)); UV.append([(i/n,1-j/m),(i/n,1-(j+1)/m),((i+1)/n,1-(j+1)/m),((i+1)/n,1-j/m)])
        N=256; r=np.random.RandomState(3); y,x=np.mgrid[0:N,0:N]/N; eg=(x+(x-.5)*(1-y)*.35)%1; ii=(eg*N).astype(int)%N; g=r.rand(N)[ii]*.6+r.rand(N//3+1)[ii//3]*.4; c=hx(renk or s.t.get('sac_renk','#1d1612')); a=np.ones((N,N,4),np.float32); a[...,:3]=np.clip(c*(.62+.95*g)[...,None]+kir*(g>.72)[...,None]*.4,0,1)
        s.yeni('biyik',V,F,UV,{'Kafa':1.},a)
    def halka(s,zf,n=48,off=.004,c=(0,0),ag=None,r0=.6):
        """Gövdeyi saran halka: her açıda dışarıdan içeri ışın."""
        P,Nn=[],[]
        for i in range(n):
            q=2*math.pi*i/n; d=V3(math.sin(q),-math.cos(q),0); z=zf(q); p,no=s.isin(V3(c[0],c[1],z)+d*r0,-d,r0,ag); p=p or V3(c[0],c[1],z)+d*.07; P.append(p+d*off); Nn.append(d)
        for _ in range(2): P=[(P[i-1]+P[i]*2+P[(i+1)%n])/4 for i in range(n)]
        return P,Nn
    def e_zincir(s,renk='#e0ad3a',kal=.0032,inis=.055,ad='zincir',ustte=0.):
        b=s.J['Boyun']
        if ustte:   # gömleğin üstüne sarkan zincir: yalnız önde görünen yay, uçları yakanın altına girer
            A=s.bvh('govde','ust'); P=[]; N=[]
            for k in np.linspace(-1,1,45):
                c,no=s.isin(V3(ustte*k,-1,b.z-.004-inis*(1-abs(k)**2.3)),V3(0,1,0),2,A); P.append(c+V3(0,-kal*.8,0)); N.append(V3(0,-1,0))
            for _ in range(3): P=[P[0]]+[(P[i-1]+P[i]*2+P[i+1])/4 for i in range(1,44)]+[P[-1]]
            a=np.ones((8,90,4),np.float32); a[...,:3]=hx(renk); a[:,::2,:3]*=.72; a[4:,:,:3]=np.clip(a[4:,:,:3]*1.4+.05,0,1); return s.boru(ad,P,[kal*(1.3 if i%2 else .75) for i in range(45)],a,False,6,nor=N)
        f=lambda q:b.z+.012-(inis)*(.5+.5*math.cos(q))**1.5; P,N=s.halka(f,72,kal*.7,(0,b.y+.005),ag=s.bvh('govde'),r0=.35); R=[kal*(1.35 if i%2 else .75) for i in range(72)]; a=np.ones((8,72,4),np.float32); a[...,:3]=hx(renk); a[:,::2,:3]*=.8; a[4:,:,:3]=np.clip(a[4:,:,:3]*1.5+.06,0,1); s.boru(ad,P,R,a,True,6,nor=N)
    def e_bel_cantasi(s,renk='#23252b',serit='#c23a2e',aci=28,z=.565):
        zz=z*s.boy; Gy=s.bvh(*[k for k in('alt','ust','yelek','ceket') if k in s.par]); P,N=s.halka(lambda q:zz-.012*math.cos(q),40,.006,ag=Gy,r0=.32); s.boru('kayis',P,[(.0035,.016)]*40,renk,True,4,nor=[Z]*40)
        q=rad(aci); d=V3(math.sin(q),-math.cos(q),0); p,_=s.isin(V3(0,0,zz)+d*.7,-d,.7); y=Z.cross(d).normalized(); g,h,k=.105,.062,.036; V,F,UV=[],[],[]; m=9; r=5
        for i in range(m):          # yastık gibi şişkin kutu
            for j in range(r):
                u=i/(m-1)*2-1; v=j/(r-1)*2-1; s1=(1-abs(u)**3.2)**.5; s2=(1-abs(v)**3)**.5; V.append(p+y*u*g*(1-.05*v*v)+Z*(v*h-.018)+d*(.004+k*1.5*s1*s2-abs(u)**2*.012))
        for i in range(m-1):
            for j in range(r-1): F.append((i*r+j,(i+1)*r+j,(i+1)*r+j+1,i*r+j+1)); UV.append([(i/8,j/4),((i+1)/8,j/4),((i+1)/8,(j+1)/4),(i/8,(j+1)/4)])
        a=np.ones((128,256,4),np.float32); y_,x_=np.mgrid[0:128,0:256]/np.array([128,256])[:,None,None]; a[...,:3]=hx(renk)*(.92+.16*np.random.RandomState(1).rand(128,256,1)); 
        for yy in(.72,.36): m_=np.abs(y_-yy)<.022; a[m_,:3]=.42; a[np.abs(y_-yy)<.007,:3]=.12
        a[(np.abs(y_-.54)<.07)&(np.abs(x_-.5)<.17),:3]=hx(serit); a[(np.abs(x_-.84)<.012)&(y_>.63)&(y_<.72),:3]=.75; s.yeni('canta',V,F,UV,s.yakin_w(p),a)
    def giyim(s,ad,kos,pay,renk,yumus=6,kalin=True,doku=1024):
        """Ten ağından türetilen dış giysi: altındaki her şeyin üstünden geçer, kıvrımı yumuşar. kos(c)->yüz kalsın mı."""
        o=s.tam.copy(); o.data=s.tam.data.copy(); bpy.context.scene.collection.objects.link(o); ot=s.bvh(*[k for k in s.par if k in('govde','ust','alt','yelek')]); bm=bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm,geom=[f for f in bm.faces if not kos(f.calc_center_median())],context='FACES'); bm.verts.ensure_lookup_table(); bm.normal_update(); KN={v.index:[e.other_vert(v).index for e in v.link_edges if e.is_boundary] for v in bm.verts if v.is_boundary}
        for _ in range(14):   # tırtıklı kesim kenarı düzleşsin
            C={i:bm.verts[i].co.lerp((bm.verts[k[0]].co+bm.verts[k[1]].co)/2,.5) for i,k in KN.items() if len(k)==2}
            for i,c in C.items(): bm.verts[i].co=c
        n=len(bm.verts); D=np.zeros(n); NO=[v.normal.copy() for v in bm.verts]
        for i,v in enumerate(bm.verts):
            q=v.co-NO[i]*.002; d=0.
            for _ in range(8):
                h=ot.ray_cast(q,NO[i],.07-d)
                if h[0] is None: break
                d=(h[0]-v.co).dot(NO[i]); q=h[0]+NO[i]*.0008
            D[i]=max(d,0)
        K=[[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]
        for _ in range(yumus): D=np.maximum(D,np.array([np.mean([D[j] for j in k]) if k else D[i] for i,k in enumerate(K)])*.99)
        C=[v.co+NO[i]*float(D[i]+pay) for i,v in enumerate(bm.verts)]
        for _ in range(3 if ad=='kelsac' else 9): C=[c.lerp(sum((C[j] for j in K[i]),V3(0,0,0))/len(K[i]),.45) if K[i] and not bm.verts[i].is_boundary else c for i,c in enumerate(C)]
        for v,c in zip(bm.verts,C): v.co=c
        bm.to_mesh(o.data); bm.free(); s.par[ad]=o; P,N,M=konum(o,doku); a=np.ones((doku,doku,4),np.float32); a[...,:3]=np.clip((renk if callable(renk) else duz(renk))(P,N)*(.95+.1*gurultu(P,40,4))[...,None],0,1); a[~M,:3]=np.median(a[M][:,:3],0) if M.any() else 1; s.im[ad]=yaz(s.id+'_'+ad,a)
        if kalin: s.kalin=getattr(s,'kalin',[])+[ad]
        return o
    def e_yelek(s,renk='#5b4a3c',alt=.525,vy=.20,acik=-.001,kal=.010,ad='yelek',kol=0.,yaka=.078,dugme='#2a221c',bant=None,yumus=8):
        """Önü V açık örgü/kumaş yelek; kol>0 ise hırka (kol boyu oranı)."""
        H=s.boy; sh=s.J['UstKolL']; b=s.J['Boyun']; y0=s.J['Gogus'].y; vt=b.z-.01
        def kos(c):
            v=max(0,(c.z-vt+vy)/vy); i='L' if c.x>0 else 'R'; k=(c-s.J['UstKol'+i])@KD[i]; L=(s.J['El'+i]-s.J['UstKol'+i]).length; kolda=abs(c.x)>sh.x+.005 and k>0
            if kolda and k>L*kol: return False
            if not kolda and (c.z<alt*H or abs(c.x)>sh.x+(.2 if kol else .008)): return False
            return not(c.z>b.z+.03 or c.z>b.z-.05 and math.hypot(c.x,c.y-b.y-.01)<yaka or c.y<y0-.02 and abs(c.x)<acik+min(v,1.2)*.062)
        f=renk if callable(renk) else duz(renk)
        def boyali(P,N):
            c=f(P,N); on=P[...,1]<y0; x,z=P[...,0],P[...,2]
            if acik<.001: c[on&(np.abs(x)<.0016)&(z<vt-vy)]*=.35; c[on&(np.abs(x-.013)<.013)&(np.abs(x-.026)<.0015)]*=.75; c[on&(np.hypot(x-.013,(z-alt*H-.03)%.085-.04)<.0065)&(z<vt-vy)]=hx(dugme)
            for a,b_,q in bant or []: c[(z>a*H)&(z<b_*H)]=hx(q)
            return c
        s.giyim(ad,kos,kal,boyali,yumus=yumus)
    def e_onluk(s,renk='#ece8de',ust=.76,alt=.36,cep=None):
        """Esnaf önlüğü: önde göğüsten dize."""
        H=s.boy; y0=s.J['Gogus'].y
        A=s.bvh('ust','alt','yelek','govde'); na,nr=11,16; R=np.zeros((nr,na)); C=[]
        for r in range(nr):
            z=(ust+(alt-ust)*r/(nr-1))*H; g=rad(26 if z>.66*H else 26+34*min(1,(.66*H-z)/(.04*H))) 
            for j in range(na):
                q=-g+2*g*j/(na-1); d=V3(math.sin(q),-math.cos(q),0); c=V3(0,y0,z); h,_=s.isin(c+d*.42,-d,.42,A); R[r,j]=(h-c).length if h and abs(h.x)<.24 else .06; C.append((c,d))
        for _ in range(14): Q=np.pad(R,1,'edge'); K=(Q[:-2,1:-1]+Q[2:,1:-1]+Q[1:-1,:-2]+Q[1:-1,2:])/4; R=np.maximum(R,K)
        for r in range(1,nr): R[r]=np.maximum(R[r],R[r-1]*.965)
        V=[c+d*(float(R.flat[i])+.012+.02*float(yum(.68*H,.52*H,c.z))) for i,(c,d) in enumerate(C)]; F=[];UV=[]
        for r in range(nr-1):
            for j in range(na-1): F.append((r*na+j,(r+1)*na+j,(r+1)*na+j+1,r*na+j+1)); UV.append([((j+a)/(na-1),1-(r+b)/(nr-1)) for a,b in((0,0),(0,1),(1,1),(1,0))])
        a=np.ones((256,256,4),np.float32); y,x=np.mgrid[0:256,0:256]/256; a[...,:3]=hx(renk)*(.95+.08*np.random.RandomState(2).rand(256,256,1)); b=(np.abs(x-.5)<.27)&(y>.32)&(y<.58); ic=(np.abs(x-.5)<.26)&(y>.33)&(y<.57); a[b&~ic,:3]*=.62; a[(np.abs(x-.5)<.004)&b,:3]*=.7; a[(x<.02)|(x>.98)|(y>.985)|(y<.015),:3]*=.75
        W=[]
        for v in V: w=s.yakin_w(v); k=float(yum(.50*H,.42*H,v.z)); W.append({'Kalca':.5*k+.001}|{q:x*(1-.5*k) for q,x in w.items() if q!='Kalca'}|({'Kalca':w.get('Kalca',0)*(1-.5*k)+.5*k})) 
        s.yeni('onluk',V,F,UV,W,a); s.kalin=getattr(s,'kalin',[])+['onluk']; s.boru('ip',s.halka(lambda q:.655*H,32,.006,ag=s.bvh('ust','yelek','alt') if 'ust' in s.par else None,r0=.235)[0],[(.002,.008)]*32,renk,True,4,nor=[Z]*32)
        for i in(1,-1):
            ko=V[0 if i<0 else na-1]; b=s.J['Boyun']; Y=[ko,V3(.075*i,b.y-.05,b.z-.01),V3(.07*i,b.y+.03,b.z+.012),V3(0,b.y+.075,b.z)]; Q=[]
            for a_,c_ in zip(Y,Y[1:]):
                for f in np.linspace(0,1,5)[:-1]: q=a_.lerp(c_,f); d=(q-V3(0,b.y+.01,q.z-.10)).normalized(); h=A.ray_cast(q+d*.15,-d,.2)[0]; Q.append((h or q)+d*.004)
            s.boru('aski'+str(i),Q,[(.008,.002)]*len(Q),renk,False,4,nor=[(q-V3(0,b.y+.01,q.z-.10)).normalized() for q in Q])
    def e_kelsac(s,renk=None,kal=.007,tepe=.062):
        """Tepesi açık, yanları dolu saç (at nalı)."""
        e=s.J['KapakSol']; H=s.J['Kafa']; c0=hx(renk or s.t.get('sac_renk','#6b6560'))
        def kos(c): return c.y>H.y-.040-(.02 if c.z<e.z+.01 else 0) and e.z-.055-(.03 if c.y>H.y+.04 else 0)<c.z<e.z+tepe-(.012 if c.y<H.y else -.012) and not(abs(c.x)>.066 and c.z<e.z+.012 and c.y<H.y+.035)
        def f(P,N): g=gurultu(P*np.array([1,.35,1]),620,3); return c0*(.55+.8*g)[...,None]
        s.giyim('kelsac',kos,kal,f,yumus=1,doku=512,kalin=True)
    def e_gerisac(s,renk=None,kal=.010,alin=.056,acik=.016,ense=.075):
        """Briyantinle geriye taranmış saç: şakakları açık, tarak izli tek kütle."""
        e=s.J['KapakSol']; H=s.J['Kafa']; c0=hx(renk or s.t.get('sac_renk','#14100e'))
        def kos(c):
            X=abs(c.x); on=e.z+alin+acik*math.exp(-((X-.040)/.016)**2)-max(0,X-.058)*1.5; fav=e.z+.012 if H.y-.030<c.y<H.y+.004 else 9
            return c.z>on-(c.y-(H.y-.075))*.10 and c.y<H.y-.02 or c.y>=H.y-.02 and c.z>e.z+.034-.13*max(0,min(1,(c.y-H.y-.028)/.03)) and c.z>e.z-ense or X>.06 and fav<c.z<e.z+.06
        def f(P,N): g=gurultu(np.stack([np.arctan2(P[...,0],P[...,2]-e.z+.02)*.09,P[...,1]*.05,P[...,2]*.0],-1),760,3)*.65+gurultu(np.stack([np.arctan2(P[...,0],P[...,2]-e.z+.02)*.09,P[...,1]*.08,P[...,2]*0],-1),260,5)*.35; h=np.exp(-((P[...,1]-(H.y-.035))/.026)**2)*(N[...,2]>.2)+.5*np.exp(-((P[...,2]-(e.z+.045))/.014)**2)*(np.abs(N[...,0])>.6); return c0*(.30+1.5*g)[...,None]+(h*g**2*.55+.05*g**3)[...,None]*np.array([.80,.88,1.])
        o=s.giyim('gerisac',kos,kal,f,yumus=2,doku=1024); bm=bmesh.new(); bm.from_mesh(o.data); G=s.bvh('govde')   # kenar deriye otursun, içe doğru kabarsın
        kn={v for v in bm.verts if v.is_boundary}; ik={e.other_vert(v) for v in kn for e in v.link_edges}-kn
        for K,h in((kn,.0012),(ik,kal*.6)):
            for v in K:
                p,n,_,_=G.find_nearest(v.co)
                if p: v.co=p+n*h
        bm.to_mesh(o.data); bm.free(); s.kalin.remove('gerisac')
    def e_yakacicek(s,renk='#f4efe6',y=.108,ast=.170,buyuk=1.25,kurdele='#b3303a'):
        """Damadın yaka çiçeği: gül, iki yaprak, kısa kurdele."""
        z=s.J['Boyun'].z-ast; A=s.bvh('ust'); p,no=s.isin(V3(y,-1,z),V3(0,1,0),2,A); no=no if no.y<0 else -no; u=Z.cross(no).normalized(); w=no.cross(u); V,F,UV=[],[],[]; n=10
        def ek(vs,fs,uv): b=len(V); V.extend(vs); F.extend([tuple(b+i for i in f) for f in fs]); UV.extend(uv)
        P=lambda a,b,c:p+(u*a+w*b)*buyuk+no*c; d=lambda k:(.25+.23*math.cos(k),.5+.44*math.sin(k)); a=[2*math.pi*j/n for j in range(n)]
        ek([P(.019*math.cos(q),.019*math.sin(q),.003) for q in a]+[P(.017*math.cos(q),.017*math.sin(q),.012) for q in a]+[P(.008*math.cos(q),.008*math.sin(q),.017) for q in a]+[P(0,0,.014)],[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[(n+j,n+(j+1)%n,2*n+(j+1)%n,2*n+j) for j in range(n)]+[(2*n+j,2*n+(j+1)%n,3*n) for j in range(n)],
           [[d(q),d(q+.63),(.25+.20*math.cos(q+.63),.5+.38*math.sin(q+.63)),(.25+.20*math.cos(q),.5+.38*math.sin(q))] for q in a]+[[(.25+.20*math.cos(q),.5+.38*math.sin(q)),(.25+.20*math.cos(q+.63),.5+.38*math.sin(q+.63)),(.25+.09*math.cos(q+.63),.5+.17*math.sin(q+.63)),(.25+.09*math.cos(q),.5+.17*math.sin(q))] for q in a]+[[(.25+.09*math.cos(q),.5+.17*math.sin(q)),(.25+.09*math.cos(q+.63),.5+.17*math.sin(q+.63)),(.25,.5)] for q in a])
        for q,b,r0 in((2.5,.040,0),(.5,.036,0),(3.9,.038,0),(4.75,.044,1)):
            c,e=math.cos(q),math.sin(q); g=.010 if not r0 else .005; x0=.52 if not r0 else .77; ek([P(c*.010-e*g*.4,e*.010+c*g*.4,.004),P(c*.010+e*g*.4,e*.010-c*g*.4,.004),P(c*b*.65+e*g,e*b*.65-c*g,.008),P(c*b*.65-e*g,e*b*.65+c*g,.008),P(c*b,e*b,.004)],[(0,1,2,3),(3,2,4)],[[(x0,.1),(x0+.2,.1),(x0+.2,.6),(x0,.6)],[(x0,.6),(x0+.2,.6),(x0+.1,.95)]])
        N=128; yy,xx=np.mgrid[0:N,0:N]/N; T=np.ones((N,N,4),np.float32); q=np.arctan2((yy-.5)*.55,xx-.25); R=np.hypot((yy-.5)*.55,xx-.25); T[...,:3]=hx(renk)*(.50+.50*np.abs(np.sin(R*34+q*1.5+np.sin(q*2.5)*.9))**.7)[...,None]*np.array([1,.96,.90]); m=(xx>.5)&(xx<.75); T[m,:3]=(hx('#4c6b38')*(.8+.4*np.abs(np.sin((yy*22+np.abs(xx-.62)*60))))[...,None])[m]; T[xx>=.75,:3]=hx(kurdele); s.yeni('yakacicek',V,F,UV,s.yakin_w(p),T); s.kalin=getattr(s,'kalin',[])
    def e_kusak(s,renk='#c01f2e',z=.62,en=.020,ad='kusak',pay=.011):
        P,_=s.halka(lambda q:z*s.boy,36,pay,ag=s.bvh('alt','ust','elbise'),r0=.32); s.boru(ad,P,[(.0025,en)]*36,renk,True,4,nor=[Z]*36)
    def e_bilezik(s,y='R',say=4,renk='#ffcf4a'):
        b=s.J['OnKol'+y]; e=s.J['El'+y]; t=(e-b).normalized(); u=t.cross(ON).normalized(); w=t.cross(u); G=s.bvh('govde','ust')
        for i in range(say):
            c=b.lerp(e,.93-i*.035); P=[]
            for k in range(14): q=2*math.pi*k/14; d=u*math.cos(q)+w*math.sin(q); p,_=s.isin(c+d*.12,-d,.12,G); P.append((p or c+d*.03)+d*.003)
            s.boru('kupe_b'+str(i),P,.0024,renk,True,4,nor=[t]*14,W={'OnKol'+y:.6,'El'+y:.4})
    def e_takke(s,renk='#f1eee4',alt=.050,egim=.35):
        """Örgü takke."""
        e=s.J['KapakSol']; H=s.J['Kafa']; s.giyim('takke',lambda c:c.z>e.z+alt-(c.y-e.y)*egim*.35 and abs(c.x)<.12,.006,renk,yumus=3)
    def e_sakal(s,renk='#c9c5bd',kal=.012,fav=.045):
        """Dolgun sakal: çene ve yanak altını saran tel dokulu kütle."""
        ag=s.agiz_z(); H=s.J['Kafa']; b=s.J['Boyun']
        def kos(c):
            X=abs(c.x); ust=ag-.010+max(0,X-.026)*1.5
            return c.y<H.y+.002 and ag-.085<c.z<min(ust,ag+fav) and not(c.z<ag-.045 and c.y>H.y-.055)
        def f(P,N): g=gurultu(P*np.array([1,1,.22]),520,3); return hx(renk)*(.62+.6*g)[...,None]
        s.giyim('sakal',kos,kal,f,yumus=2,doku=512)
    def e_uzunsac(s,renk='#15110f',uc=None,boy=.30,hacim=.012,acik=50,ayrik=True,alin=.052,on=.055,dalga=0.,kivrim=0.,ara=4.,sira=17):
        """Ortadan ayrık uzun saç: kafa ve omuz üstünden dökülen iki perde; uçlar alfa ile seyrelir."""
        s.agiz_z(); H=s.J['Kafa']; e=s.J['KapakSol']; A=s.bvh(*[k for k in s.par if k not in('goz','dis','kas','kirpik','sac')]); c0=V3(0,H.y+.010,e.z+.010); za=e.z+alin; na,nr=17,sira; V=[];W=[];F=[];UV=[]; zu=s.J['Boyun'].z-boy
        for i in(1,-1):
            b=len(V); T=[]
            for r in range(nr):
                f=r/(nr-1)
                for j in range(na):
                    u=j/(na-1)
                    am=rad(78) if sira==17 else rad(80-30*(1-u)**4)   # yeni saçta alın çizgisi ortada yükselir
                    if f<.36: a=f/.36*am; q=(rad(ara)+(math.pi-rad(ara))*u); d=V3(math.sin(q)*i,-math.cos(q),0); dd=(d*math.sin(a)+Z*math.cos(a)).normalized(); c=c0
                    else:
                        g=(f-.36)/.64; zb_=za-.012 if sira==17 else c0.z+.100*math.cos(am)-.002; z=zb_+(zu-zb_-(0 if sira!=17 else .012))*g; ac=rad(acik)*float(yum(za+.012,za-.055,z))*(1-.30*float(yum(s.J['Boyun'].z+.04,s.J['Boyun'].z-.10,z))); q=max(rad(4),ac)+(math.pi-max(rad(4),ac))*u; kd=float(yum(.30,.62,g)); q+=dalga*13*math.sin(g*19+i*.6)*kd*(1-u)**.5; d=V3(math.sin(q)*i,-math.cos(q),0); c=V3(0,H.y+.012+(s.J['Boyun'].y+.012-H.y)*min(1,g*1.6),z); dd=d
                    p,_=s.isin(c+dd*.34,-dd,.34,A); L=(p-c).length if p else .06
                    if f>.36: L=min(L,.135+.03*(1-u)); L=max(L,.088-.018*u)
                    T.append((c,dd,L+hacim*(1+.5*((f>.36) if sira==17 else float(yum(.22,.58,f))))+(dalga*math.sin(f*22+u*5)*f if sira==17 else 0)))
            R=np.array([x[2] for x in T]).reshape(nr,na)
            DL=np.zeros_like(R)
            if sira!=17: DL=np.array([[dalga*math.sin(r/(nr-1)*30+j/(na-1)*9)*float(yum(.46,.70,r/(nr-1))) for j in range(na)] for r in range(nr)])   # dalga yumuşatmadan sonra eklenir
            for _ in range(3 if sira==17 else 9): Q=np.pad(R,1,'edge'); K=(Q[:-2,1:-1]+Q[2:,1:-1]+Q[1:-1,:-2]+Q[1:-1,2:])/4; R=np.maximum(R*.5+K*.5,R-.004)
            R=R+DL
            for (c,dd,_),L in zip(T,R.ravel()):
                p=c+dd*float(L); V.append(p); k=float(yum(s.J['Boyun'].z-.03,H.z-.01,p.z)); w={a:x*(1-k) for a,x in s.yakin_w(p).items() if a in('Gogus','Boyun','Bel','OmuzL','OmuzR')}; w['Kafa']=k+.12; W.append(w)
            for r in range(nr-1):
                for j in range(na-1):
                    q=(b+r*na+j,b+(r+1)*na+j,b+(r+1)*na+j+1,b+r*na+j+1); F.append(q if i>0 else q[::-1]); g=[(((j+a)/(na-1))*.5+(0 if i>0 else .5),1-(r+x)/(nr-1)) for a,x in((0,0),(0,1),(1,1),(1,0))]; UV.append(g if i>0 else g[::-1])
        N=512; rs=np.random.RandomState(5); yy,xx=np.mgrid[0:N,0:N]/N; ii=((xx+.012*np.sin(yy*9+xx*20)+kivrim*np.sin(yy*30+np.sin(xx*25)*1.5)*(yy<.75))*N).astype(int)%N; g=rs.rand(N)[ii]*.55+np.repeat(rs.rand(N//4),4)[ii]*.45; pr=np.exp(-((yy-.80)/.05)**2)*.55+np.exp(-((yy-.45)/.08)**2)*.18; c=hx(renk)*np.ones((N,N,3)); g=g if not kivrim else .12+.76*(rs.rand(N)[ii]*.45+np.convolve(np.tile(rs.rand(N),3),np.ones(5)/5,'same')[N:2*N][ii]*.55)
        if uc: m=yum(.55,.15,yy)[...,None]; c=c*(1-m)+hx(uc)*m
        if kivrim: ff=1-yy; c=c*(1+(.34*np.sin(ff*30+(xx*2%1)*9+.6*np.sin(xx*60))*yum(.44,.66,ff)))[...,None]
        a=np.ones((N,N,4),np.float32); a[...,:3]=np.clip(c*(.65+.7*g)[...,None]+(pr*g**2*.55)[...,None]*np.array([.75,.85,1.]),0,1); a[...,3]=np.where((yy<.13)&(rs.rand(N)[ii]*.13>yy),0,1); s.im.pop('sac',None); (lambda q:q and bpy.data.objects.remove(q))(s.par.pop('sac',None)); s.yeni('uzunsac',V,F,UV,W,a,sac=True)
    def e_kupe(s,renk='#e9c15a',R=.026,kal=.0016):
        """Halka küpe."""
        H=s.J['Kafa']; A=s.bvh('govde')
        for i in(1,-1):
            z=(s.agiz_z()+s._bz)/2+.012; p,_=s.isin(V3(.2*i,H.y+.004,z),V3(-i,0,0),.2,A); p=p or V3(.072*i,H.y,z); c=V3(p.x+.005*i,p.y-.002,z-R); s.boru('kupe'+str(i),[c+V3(math.sin(q)*.006*i,math.sin(q)*R,math.cos(q)*R) for q in np.linspace(0,2*math.pi,20,False)],kal,renk,True,4,nor=[V3(i,0,0)]*20,W={'Kafa':1.})
    def e_dosya(s,renk='#2f5fa8'):
        """Sol elde evrak dosyası: karton kapak, taşan kâğıtlar, lastik."""
        e=s.J['ElL']; p=e+KD['L']*.085; y=V3(0,1,0); u=V3(-.12,0,1).normalized(); n=y.cross(u).normalized(); a=np.ones((64,64,4),np.float32); a[...,:3]=hx(renk); a[:,52:,:3]=.93; a[:,54::3,:3]=.74; a[:,8:10,:3]=hx('#d9a441'); V,F,UV=[],[],[]
        for g,h,k,x0,x1,dz in((.155,.115,.010,.0,.8,0),(.148,.108,.007,.84,1.,.010)):
            b=len(V); V+=[p-u*(.075-dz)+y*(g*i)+u*(h*j)+n*(k*q) for q in(-1,1) for i,j in((-1,-1),(1,-1),(1,1),(-1,1))]
            for f in((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)): F.append(tuple(b+i for i in f)); UV.append([(x0+.02,.02),(x1-.02,.02),(x1-.02,.98),(x0+.02,.98)])
        s.yeni('dosya',V,F,UV,{'ElL':1.},a,duz=True)
    def e_saat(s,y='L',kayis='#c9a54a',kadran='#1a1c22'):
        b=s.J['OnKol'+y]; e=s.J['El'+y]; c=b.lerp(e,.90); t=(e-b).normalized(); u=t.cross(ON).normalized(); w=t.cross(u); G=s.bvh('govde'); P=[]
        for i in range(16): q=2*math.pi*i/16; d=u*math.cos(q)+w*math.sin(q); p,_=s.isin(c+d*.12,-d,.12,G); P.append((p or c+d*.03)+d*.003)
        nn=[(p-c).normalized() for p in P]; a=np.ones((4,32,4),np.float32); a[...,:3]=hx(kayis); a[:,::2,:3]*=.7; s.boru('saat',P,[(.009,.0022)]*16,a,True,4,nor=nn,W={'OnKol'+y:.5,'El'+y:.5}); i=1 if y=='L' else -1; d=max(nn,key=lambda n:n.x*i); p=P[nn.index(d)]; a1=t; a2=d.cross(t); V=[]; F=[]; UV=[]
        for h,rr in((0,.0185),(.0065,.0185),(.0085,.0155)): V+=[p+d*h+(a1*math.cos(2*math.pi*j/12)+a2*math.sin(2*math.pi*j/12))*rr for j in range(12)]
        V.append(p+d*.0085)
        for r in range(2): F+=[(r*12+j,r*12+(j+1)%12,(r+1)*12+(j+1)%12,(r+1)*12+j) for j in range(12)]; UV+=[[(.05,.05)]*4]*12
        for j in range(12): F.append((24+j,24+(j+1)%12,36)); f=lambda k:(.5+.42*math.cos(2*math.pi*k/12),.5+.42*math.sin(2*math.pi*k/12)); UV.append([f(j),f(j+1),(.5,.5)])
        yy,xx=np.mgrid[0:64,0:64]/64-.5; R=np.hypot(xx,yy); A=np.ones((64,64,4),np.float32); A[...,:3]=hx(kayis); A[R<.36,:3]=hx(kadran); A[(R<.34)&(R>.29)&(np.abs((np.arctan2(yy,xx)/(math.pi/6)+.5)%1-.5)<.12),:3]=.9; A[(np.abs(xx)<.02)&(yy>0)&(yy<.24),:3]=.9; A[(np.abs(yy)<.02)&(xx>0)&(xx<.17),:3]=.9; s.yeni('kadran',V,F,UV,{'El'+y:.5,'OnKol'+y:.5},A)
    def e_gozluk(s,cam='#15171c',cerceve='#15110e',alin=False,yaka=0.,opak=True,kose=2.6,g=.029,h=.023,saydam=False):
        """Kendi gözlüğümüz: gözde ya da alında durur."""
        e=s.J['KapakSol']; G=s.bvh('govde'); zc=e.z-.004; yb=min(s.isin(V3(x,-1,zc),V3(0,1,0),2,G)[0].y for x in(0,.02,.03)); V,F,UV=[],[],[]; L=[]; n=16; bas=None
        def ek(vs,fs,uv): b=len(V); V.extend(vs); F.extend([tuple(b+i for i in f) for f in fs]); UV.extend([[(uv[0]+(.16 if uv[0]>.5 else .045)*math.cos(2*math.pi*(k+.5)/len(f)),uv[1]+.36*math.sin(2*math.pi*(k+.5)/len(f))) for k in range(len(f))] for f in fs])   # noktasal UV pişirmede kara çıkar
        for i in(1,-1):
            c=V3(e.x*i*1.06,yb-.004,zc); o1=[];o2=[]
            for j in range(n): q=2*math.pi*j/n; cc,ss=math.cos(q),math.sin(q); sx=math.copysign(abs(cc)**(2/kose),cc); sz=math.copysign(abs(ss)**(2/kose),ss); p=c+V3(sx*g,abs(sx*g+e.x*.2)*.0,sz*h*(1 if ss>0 else 1.08)); p.y+=max(0,abs(p.x)-.03)*.35; o1.append(p); o2.append(c+(p-c)*1.13+V3(0,-.0015,0))
            if not saydam:
                ek(o1+[c],[(j,(j+1)%n,n) for j in range(n)],(.06,.5))
                for q in UV[-n:][2:5]: q[:]=[(.25+(a-.06)*.8,.75+(b_-.5)*.4) for a,b_ in q]   # camda ışık vuran dilim
            b=o1+o2+[p+V3(0,.004,0) for p in o2]; ek(b,[(j,n+j,n+(j+1)%n,(j+1)%n) for j in range(n)]+[(n+j,2*n+j,2*n+(j+1)%n,n+(j+1)%n) for j in range(n)],(.75,.5))
            x0=c+V3(g*1.12*i,.010,h*.35); x1=V3(max(.074,e.x*2.45)*i,s.J['Kafa'].y+.005,x0.z+.004); 
            for a,b_ in((x0,x1),(x1,x1+V3(-.004*i,.035,-.022))): d=.0028; ek([a+V3(0,0,d),a-V3(0,0,d),b_-V3(0,0,d),b_+V3(0,0,d),a+V3(.003*i,0,d),a+V3(.003*i,0,-d),b_+V3(.003*i,0,-d),b_+V3(.003*i,0,d)],[(0,1,2,3),(4,7,6,5),(0,3,7,4),(1,5,6,2)],(.75,.5))
        a=V3(-e.x*.25,yb-.006,zc+.006); b_=V3(e.x*.25,yb-.006,zc+.006); ek([a+V3(-.004,0,.003),a+V3(-.004,0,-.003),b_+V3(.004,0,-.003),b_+V3(.004,0,.003)],[(0,1,2,3)],(.75,.5))
        if alin:   # saçın/alının üstüne kaldır
            cm=[i for i,v in enumerate(V) if v.y<yb+.010]; piv=V3(0,s.J['Kafa'].y+.01,zc); R=Matrix.Rotation(rad(-52),3,'X'); V[:]=[piv+R@(v-piv) for v in V]; A=s.bvh(*[k for k in('govde','sac','gerisac') if k in s.par]); on=min(V,key=lambda v:v.y); d=V3(0,-.66,.75).normalized(); it=0
            for x in(-.04,-.02,0,.02,.04):
                m=max((v for v in V if abs(v.x-x)<.02),key=lambda v:-(v@d)); p,_=s.isin(V3(m.x,m.y,m.z)+d*.3,-d,.5,A); it=max(it,(p-m)@d+.002 if p else -1)
            if s.t.get('canli'): it=max([(h[0]-V[i])@d+.0015 for i in cm for h in[A.ray_cast(V[i]+d*.12,-d,.3)] if h[0]] or [it])   # camın tamamı saçın üstünde kalsın
            V[:]=[v+d*(it if it>-.05 else 0) for v in V]
        W={'Kafa':1.}
        if yaka:   # katlanıp gömlek yakasına asılmış
            V=[v if v.y<yb+.012 else V3(v.x*.80,yb+.007+.002*(v.z>zc),zc+(v.z-zc)*.6) for v in V]; z=s.J['Boyun'].z-yaka; Gg=s.bvh('ust','govde'); p,no=s.isin(V3(0,-1,z),V3(0,1,0),2,Gg); a_,_=s.isin(V3(0,-1,z-.05),V3(0,1,0),2,Gg); R=Matrix.Rotation(math.atan2(p.y-a_.y,.05),3,'X'); c=V3(0,yb,zc); V=[R@(v-c)*.92 for v in V]; it=max((lambda h:(p.y-h.y if h else 0)+v.y)(s.isin(V3(v.x,-1,p.z+v.z),V3(0,1,0),2,Gg)[0]) for v in V); V=[p+v-V3(0,it+.001,0) for v in V]; W=s.yakin_w(p)
        A=np.ones((8,16,4),np.float32); A[:,:8,:3]=hx(cam); A[4:,2:6,:3]=np.clip(hx(cam)*1.5+.07,0,1); A[:,8:,:3]=hx(cerceve); o=s.yeni('gozluk',V,F,UV,W,A)
        if not opak: o['sil_cam']=True
    def e_terlik(s,taban='#20232b',bant='#20232b',cizgi='#f2f2ee',kal=.022):
        """Havuz terliği (çorapla giyilen cinsten)."""
        for y,i in(('L',1),('R',-1)):
            g=s.par['govde'].data; p=[v.co for v in g.vertices if v.co.z<.035 and v.co.x*i>0]
            if not p: continue
            cx=sum(v.x for v in p)/len(p); y0,y1=min(v.y for v in p),max(v.y for v in p); H=[]
            for j in range(24):
                q=2*math.pi*j/24; d=Vector((math.sin(q),-math.cos(q))); c=Vector((cx,(y0+y1)/2)); u=max(((Vector((v.x,v.y))-c)@d) for v in p); H.append((d,c,u))
            hull=[]
            for j in range(24):   # destek fonksiyonundan yumuşak taban çizgisi
                d,c,u=H[j]; dt=(H[(j+1)%24][2]-H[j-1][2])/(2*2*math.pi/24); t=Vector((d.y*-1,d.x)); t=Vector((math.cos(2*math.pi*j/24),math.sin(2*math.pi*j/24))); hull.append(c+d*(u+.007)+t*dt)
            V=[V3(h.x,h.y,z) for z in(-kal,-kal*.35,.003) for h in hull]+[V3(cx,(y0+y1)/2,.003),V3(cx,(y0+y1)/2,-kal)]; F=[]; UV=[]
            for r in range(2): F+=[(r*24+j,r*24+(j+1)%24,(r+1)*24+(j+1)%24,(r+1)*24+j) for j in range(24)]; UV+=[[(.1,.6 if r else .2)]*4]*24
            F+=[(48+j,48+(j+1)%24,72) for j in range(24)]+[((j+1)%24,j,73) for j in range(24)]; UV+=[[(.1,.6)]*3]*48; A=np.ones((8,8,4),np.float32); A[...,:3]=hx(taban); A[:3,:,:3]=hx(taban)*.6; s.yeni('taban'+y,V,F,UV,{'Ayak'+y:1.},A)
            Gv=s.bvh('govde'); V=[];F=[];UV=[]; ya=y0+(y1-y0)*.30; yb=y0+(y1-y0)*.56; n=11
            for r in range(4):
                yy=ya+(yb-ya)*r/3; b=[h for h in hull if h.y<yy+.03 and h.y>yy-.03]; b=b if len(b)>3 else sorted(hull,key=lambda h:abs(h.y-yy))[:6]; xa=min(h.x for h in b); xb=max(h.x for h in b)
                for j in range(n):
                    q=math.pi*j/(n-1); d=V3(-math.cos(q),0,math.sin(q)); c=V3((xa+xb)/2,yy,.0); t,_=s.isin(c+d*.2,-d,.2,Gv); t=(t-c).length+.006 if t else .03; t=max(t,(xb-xa)/2*.98 if j in(0,n-1) else 0); V.append(c+d*t+V3(0,0,-.004 if j in(0,n-1) else 0))
            for r in range(3):
                for j in range(n-1): F.append((r*n+j,r*n+j+1,(r+1)*n+j+1,(r+1)*n+j)); UV.append([(j/10,r/3),((j+1)/10,r/3),((j+1)/10,(r+1)/3),(j/10,(r+1)/3)])
            A=np.ones((48,96,4),np.float32); A[...,:3]=hx(bant)
            for k in(.28,.5,.72): A[int(48*k)-3:int(48*k)+3,8:88,:3]=hx(cizgi)
            s.yeni('bant'+y,V,F,UV,{'Ayak'+y:1.},A); s.kalin=getattr(s,'kalin',[])+['bant'+y]
        s.taban=max(getattr(s,'taban',0),kal)
    def e_basortu(s,renk='#efe6d6',tel='#b23a48',bol=.014,alin=.040,arka=.17,on=.0,dugum=True,boy=1.):
        """Yemeni: başa oturan, çene altında düğümlenen, arkası üçgen sarkan örtü."""
        H=s.J['Kafa']; e=s.J['KapakSol']; A=s.bvh(*[k for k in s.par if k not in('goz','dis','kas')]); G=s.bvh('govde'); ag=s.agiz_z(); c0=V3(0,H.y+.012,e.z+.015); B=s.J['Boyun']; na,nr=48,26; R=np.zeros((nr,na)); C=[]; zc=(e.z+alin+ag-.042)/2; hz=(e.z+alin)-zc; gx=.066
        for r in range(nr):
            f=r/(nr-1)
            for j in range(na):
                q=2*math.pi*j/na; d=V3(math.sin(q),-math.cos(q),0); k=(1-math.cos(q))/2; za=ag-.062-on+(B.z-arka-ag+.062)*k**2.2
                if f<.42: a=f/.42*math.pi/2; dd=(d*math.sin(a)+Z*math.cos(a)).normalized(); c=c0
                else: g=(f-.42)/.58; c=V3(0,c0.y+(B.y-c0.y)*g*(.4+.6*k),c0.z+(za-c0.z)*g); dd=d
                p,_=s.isin(c+dd*.45,-dd,.45,A); L=(p-c).length if p else .075; R[r,j]=min(L,.19)+bol*(.75 if f<.42 and dd.y<0 else 1); C.append((c,dd))
        for _ in range(5): Q=np.pad(R,((1,1),(0,0)),'edge'); K=(Q[:-2]+Q[2:]+np.roll(R,1,1)+np.roll(R,-1,1))/4; R=np.maximum(R*.6+K*.4,np.minimum(R,K*1.2))
        for r in range(int(nr*.55),nr): k=(r/nr-.55)/.45; j=np.arange(na); R[r]+=k*.007*np.sin(j*2*math.pi/na*8+1)*(np.abs(j-na/2)<na*.42)
        P=[c+d*float(R.flat[i]) for i,(c,d) in enumerate(C)]
        ic=lambda p:abs(p.x/gx)**2.3+abs((p.z-zc)/hz)**2.3; F=[];UV=[]
        for r in range(nr-1):
            for j in range(na):
                f=(r*na+j,(r+1)*na+j,(r+1)*na+(j+1)%na,r*na+(j+1)%na); m=sum((P[i] for i in f),V3(0,0,0))/4
                if m.y<H.y-.005 and ic(m)<1: continue
                F.append(f); UV.append([((j+a)/na,1-(r+b)/nr) for a,b in((0,0),(0,1),(1,1),(1,0))])
        say={}
        for f in F:
            for a,b in zip(f,f[1:]+f[:1]): k=tuple(sorted((a,b))); say[k]=say.get(k,0)+1
        for i in set(i for k,v in say.items() if v==1 for i in k):   # yüz açıklığını ovale oturt
            p=P[i]
            if not(p.y<H.y and na<=i<(nr-1)*na): continue
            t=max(ic(p),1e-4)**(-1/2.3); q=V3(p.x*t,p.y,zc+(p.z-zc)*t); h=G.ray_cast(V3(q.x,-1,q.z),V3(0,1,0),2)[0]
            if h: q.y=h.y-.005
            P[i]=q
        W=[]
        for p in P: k=float(yum(B.z+.02,H.z,p.z)); w={a:b*(1-k) for a,b in s.yakin_w(p).items() if a not in('Cene','KapakSol','KapakSag','KasSol','KasSag')}; w['Kafa']=w.get('Kafa',0)+k+1e-3; W.append(w)
        N=1024; o=s.yeni('basortu',P,F,UV,W,'#ffffff'); PP,NN,M=konum(o,N); c=(renk if callable(renk) else duz(renk))(PP,NN); a=np.ones((N,N,4),np.float32); yv=np.mgrid[0:N,0:N][0]/N; icd=np.abs(PP[...,0]/gx)**2.3+np.abs((PP[...,2]-zc)/hz)**2.3; T=hx(tel); c[(icd<1.16)&(PP[...,1]<H.y)]=T; c[yv<1/nr+.020]=T; c*=(.96+.08*gurultu(PP,45,2))[...,None]; a[...,:3]=np.clip(c,0,1); s.im['basortu']=yaz(s.id+'_bo',a); s.kalin=getattr(s,'kalin',[])+['basortu']
        if dugum:   # çene altı düğüm ve iki uç
            p=G.ray_cast(V3(0,-1,ag-.052),V3(0,1,0),2)[0]; p=V3(0,p.y-.012,ag-.066-on); cf=renk if callable(renk) else duz(renk); w={'Kafa':.7,'Boyun':.3}
            for i in(1,-1):
                y=[p,p+V3(.012*i,-.014,-.006),p+V3(.030*i,-.016,-.030*boy),p+V3(.040*i,-.012,-.062*boy),p+V3(.046*i,-.006,-.085*boy)]; o=s.boru('uc'+str(i),y,[(.010,.008),(.010,.006),(.016,.004),(.020,.003),(.004,.002)],'#ffffff',n=6,nor=[V3(0,-1,.2)]*5,W=w); PP,NN,_=konum(o,64); a=np.ones((64,64,4),np.float32); a[...,:3]=cf(PP,NN); a[:,52:,:3]=T; s.im['uc'+str(i)]=yaz(s.id+'uc',a)
            V=[p+V3(.013*math.cos(a)*math.cos(b),-.006+.010*math.sin(b)*-1,.011*math.sin(a)*math.cos(b)) for b in(-.6,.3,1.1) for a in np.linspace(0,2*math.pi,8,False)]; s.yeni('dugum',V,[(r*8+j,r*8+(j+1)%8,(r+1)*8+(j+1)%8,(r+1)*8+j) for r in(0,1) for j in range(8)]+[tuple(16+j for j in range(8))],[[(.5,.5)]*4]*16+[[(.5,.5)]*8],w,tel)
        s.par.pop('sac',None); s.im.pop('sac',None)
    # 6) tek ağ, tek doku
    def birlestir(s):
        t=s.t; tab=getattr(s,'taban',0); but=t.get('ucgen',5200); par=s.par; N=t.get('doku',1024)
        s.gizle(); pay=dict(govde=.52,sac=.13,goz=.02,dis=.03,kas=.02,kirpik=.06)|t.get('pay',{}); ek=[k for k in par if k not in pay]; T={k:s.uc(par[k]) for k in par}
        kal=but-sum(min(T[k],but*pay[k]) for k in par if k in pay); kucuk=sum(T[k] for k in ek if T[k]<=300); AG=dict(basortu=1.8,gerisac=5.,uzunsac=4.5,zincir=2.5,yelek=1.2)|t.get('agirlik',{}); buyuk=sum(T[k]**.75*AG.get(k,1) for k in ek if T[k]>300) or 1; kal=max(kal-kucuk,but*.2)
        for k,o in par.items():
            h=but*pay[k] if k in pay else (T[k] if T[k]<=300 else kal*T[k]**.75*AG.get(k,1)/buyuk)
            if T[k]<=h*1.03: continue
            m=o.modifiers.new('A','DECIMATE'); m.ratio=h/T[k]; m.use_symmetry=k=='govde'; m.symmetry_axis='X'
            if k=='govde':   # göz ve ağız çevresi sık, kafa arkası ve kol bacak seyrek
                gr=o.vertex_groups.new(name='_koru'); e=s.J['KapakSol']; ag=s.agiz_z(); H=s.J['Kafa']; zb=s.J['Boyun'].z
                for v in o.data.vertices:
                    c=v.co; w=.10
                    if c.z>zb and abs(c.x)<.14:
                        d=min(math.hypot(abs(c.x)-e.x,c.z-e.z)/.022,math.hypot(c.x*.7,c.z-ag)/.020,math.hypot(c.x*1.2,c.z-ag-.035)/.022); w=max(.42,1.25-d*.35) if c.y<H.y-.02 else .22
                        if s.t.get('canli') and abs(c.x)>.062 and H.y-.022<c.y<H.y+.045 and ag+.005<c.z<e.z+.030: w=max(w,.62)
                    elif abs(c.x)>.15 and any((c-s.J['El'+y])@KD[y]>-.01 for y in'LR'): w=.30
                    gr.add([v.index],float(min(w,.93)),'REPLACE')
                m.vertex_group='_koru'; m.invert_vertex_group=True; m.vertex_group_factor=1.
            s.uygula(o)
            if '_koru' in o.vertex_groups: o.vertex_groups.remove(o.vertex_groups['_koru'])
        if 'sac' in par and 'kasket' in par:   # şapkanın altındaki saç başa yapışsın, kumaştan taşmasın
            G=s.bvh('govde'); zk=[v.co.z for v in par['kasket'].data.vertices]; z0=min(zk)+.25*(max(zk)-min(zk)); c=s.J['Kafa']+V3(0,.01,.06)
            for v in par['sac'].data.vertices:
                k=min(1,max(0,(v.co.z-z0+.02)/.02))
                if k:
                    d=(v.co-c).normalized(); h=G.ray_cast(c+d*.3,-d,.3)[0]
                    if h and (v.co-c).length>(h-c).length+.001: v.co=v.co.lerp(h+d*.001,k)
        if 'gerisac' in par:   # kafa derisi saç kütlesini delmesin
            A=s.bvh('gerisac'); H=s.J['Kafa']
            me=par['govde'].data; me.update(); ort=[v.co.z>H.z and A.ray_cast(v.co-v.normal*.012,v.normal,.05)[0] is not None for v in me.vertices]; ic=list(ort)
            for e in me.edges:
                a,b=e.vertices
                if not ort[a]: ic[b]=False
                if not ort[b]: ic[a]=False
            NR=[v.normal.copy() for v in me.vertices]
            for v,n,k in zip(me.vertices,NR,ic):
                if k: v.co-=n*.010
        for ic,dis in(('ayakkabi','alt'),('ayakkabi','ust'),('ust','yelek'),('alt','yelek'),('alt','ust')):
            if ic in par and dis in par: s.ustte(ic,dis)
        if 'yelek' in par: s.yirtik('yelek'); s.altini_at('ust','yelek')
        for k in getattr(s,'kalin',[]):
            m=par[k].modifiers.new('K','SOLIDIFY'); m.thickness=.006; m.offset=-1; m.use_rim=True; m.use_rim_only=True; s.uygula(par[k])
        print('PARCA',s.id,{k:(T.get(k),s.uc(o)) for k,o in par.items()})
        # malzemeler ve atlas
        for k,o in par.items():
            k0=k; m=bpy.data.materials.new('B_'+k); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); x=nt.nodes.new('ShaderNodeTexImage'); x.image=s.im[k0]; u=nt.nodes.new('ShaderNodeUVMap'); u.uv_map='UV'; e=nt.nodes.new('ShaderNodeEmission'); c=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(u.outputs[0],x.inputs[0]); nt.links.new(x.outputs[0],e.inputs[0]); nt.links.new(e.outputs[0],c.inputs[0]); o.data.materials.append(m); o.data.uv_layers[0].name='UV'
            sac=k in('sac','kas','kirpik') or bool(o.get('sac')); pt=o.data.attributes.new('parlak','FLOAT','FACE'); pt.data.foreach_set('value',[float(k in('zincir','kadran','saat','gozluk','goz') or k.startswith('kupe'))]*len(o.data.polygons)); at=o.data.attributes.new('sac','INT','FACE'); at.data.foreach_set('value',[int(sac)]*len(o.data.polygons)); KO=dict(goz=1.9,dis=.22,sac=.9,kas=1.3,biyik=1.7,gerisac=1.3)|t.get('olcek',{}); zb=s.J['Boyun'].z+.01; kt=o.data.attributes.new('olcek','FLOAT','FACE'); kt.data.foreach_set('value',[((2.1 if q.center.y<s.J['Kafa'].y+.01 else 1.) if q.center.z>zb and abs(q.center.x)<.14 else (1. if abs(q.center.x)>.3 else .7)) if k=='govde' else KO.get(k,1.) for q in o.data.polygons])
        bpy.ops.object.select_all(action='DESELECT')
        for o in par.values(): o.select_set(True)
        bpy.context.view_layer.objects.active=par['govde']; bpy.ops.object.join(); o=s.o=bpy.context.object; o.name=o.data.name='Govde'
        if tab: o.data.transform(Matrix.Translation((0,0,tab))); [setattr(v,'z',v.z+tab) for v in s.J.values()]
        s.atlas(o,N); s.kemik(o)
    def uc(s,o): o.data.calc_loop_triangles(); return len(o.data.loop_triangles)
    def uygula(s,o):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
        for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    def gizle(s):
        """Üstündeki giysinin tamamen kapattığı yüzleri atar (içten dışa: ten, alt, üst, yelek, ceket)."""
        sira=['govde']+s.t.get('kat',['alt','ust','yelek','ceket']); 
        for n,k in enumerate(sira[:-1]):
            if k not in s.par: continue
            u=[x for x in sira[n+1:]+(['ayakkabi','corap_'] if k=='govde' else []) if x in s.par]
            if not u: continue
            ot=s.bvh(*u); o=s.par[k]; me=o.data; ac=[ot.ray_cast(v.co-v.normal*.002,v.normal,.05)[0] is not None for v in me.vertices]; zb=s.J['Boyun'].z+(-s.t.get('boyun_pay',.022) if s.t.get('canli') else .02)
            komsu=[a for a in ac]
            for e in me.edges:   # açık kenardan bir sıra pay bırak
                a,b=e.vertices
                if not ac[a]: komsu[b]=False
                if not ac[b]: komsu[a]=False
            bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[f for f in bm.faces if all(komsu[v.index] and (v.co.z<zb or 'boyun_pay' in s.t and abs(v.co.x)>.078) for v in f.verts)],context='FACES'); bm.to_mesh(me); bm.free()
    def atlas(s,o,N):
        me=o.data; me.uv_layers.new(name='Atlas'); me.uv_layers['Atlas'].active=True; S=bpy.context.scene
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
        ol=np.empty(len(me.polygons),np.float32); me.attributes['olcek'].data.foreach_get('value',ol); uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers['Atlas'].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); lt=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('loop_total',lt); uv*=np.repeat(ol,lt)[:,None]; me.uv_layers['Atlas'].data.foreach_set('uv',uv.ravel())
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.0035); bpy.ops.object.mode_set(mode='OBJECT')
        S.render.engine='CYCLES'; S.cycles.device='CPU'; S.render.bake.margin=6; S.cycles.use_denoising=False; S.view_settings.view_transform='Standard'
        def pis(tip,ornek,n=N):
            im=bpy.data.images.new('hedef',n,n,alpha=True,float_buffer=tip!='EMIT'); im.colorspace_settings.name='sRGB' if tip=='EMIT' else 'Non-Color'; S.cycles.samples=ornek
            for m in me.materials: nt=m.node_tree; h=nt.nodes.get('H') or nt.nodes.new('ShaderNodeTexImage'); h.name='H'; h.image=im; nt.nodes.active=h; [setattr(q,'select',q==h) for q in nt.nodes]
            bpy.ops.object.bake(type=tip,margin=6,use_clear=True); a=np.empty(n*n*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(n,n,4)
        ren=pis('EMIT',1); 
        for m in me.materials: nt=m.node_tree; e=next(n for n in nt.nodes if n.type=='EMISSION'); x=next(n for n in nt.nodes if n.type=='TEX_IMAGE' and n.name!='H'); nt.links.new(x.outputs[1],e.inputs[0])
        alf=pis('EMIT',1)[...,0]
        for m in me.materials: nt=m.node_tree; e=next(n for n in nt.nodes if n.type=='EMISSION'); q=nt.nodes.new('ShaderNodeAttribute'); q.attribute_name='parlak'; nt.links.new(q.outputs[2],e.inputs[0])
        prl=pis('EMIT',1)[...,:1]
        S.world=S.world or bpy.data.worlds.new('W'); S.world.light_settings.distance=.16; ao=pis('AO',24,N//2)[...,0]
        if s.t.get('canli'):   # saçın tene düşen kara lekesi hafiflesin: gövde saçsız sahnede yeniden ölçülür
            yh=[p.index for p in me.polygons if not me.attributes['sac'].data[p.index].value and not me.materials[p.material_index].name.startswith('B_gerisac')]; k=set(yh); tum=o.data; o.data=tum.copy(); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.index not in k],context='FACES'); bm.to_mesh(o.data); bm.free(); a2=pis('AO',24,N//2); o.data=tum; m2=a2[...,3]>.5; ao=np.where(m2,ao*.25+a2[...,0]*.75,ao)
        ao=np.repeat(np.repeat(ao,2,0),2,1); b=np.pad(ao,2,'edge'); ao=sum(b[i:i+N,j:j+N] for i in range(5) for j in range(5))/25; ao=(.42+.58*np.clip(ao*1.12,0,1))[...,None]; ao=ao+(1-ao)*prl*.85
        a=np.ones((N,N,4),np.float32); sic=np.array([1.0,.93,.88]); a[...,:3]=np.clip(ren[...,:3]*(ao+(1-ao)*(1-ao)*.25*sic),0,1); a[...,3]=alf; s.doku=yaz(s.id,a)
        sa=np.empty(len(me.polygons),np.int32); me.attributes['sac'].data.foreach_get('value',sa); me.uv_layers.remove(me.uv_layers['UV']); [me.attributes.remove(me.attributes[k]) for k in('sac','olcek','parlak')]; me.materials.clear()
        for ad in('Insan','InsanSac'):
            m=bpy.data.materials.new(ad); m.use_nodes=True; nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.72; b.inputs['Specular IOR Level'].default_value=.28; x=nt.nodes.new('ShaderNodeTexImage'); x.image=s.doku; nt.links.new(x.outputs[0],b.inputs['Base Color'])
            if ad=='InsanSac': q=nt.nodes.new('ShaderNodeMath'); q.operation='GREATER_THAN'; q.inputs[1].default_value=.42; nt.links.new(x.outputs[1],q.inputs[0]); nt.links.new(q.outputs[0],b.inputs['Alpha'])
            me.materials.append(m)
        me.polygons.foreach_set('material_index',(sa>0).astype(np.int32)); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
    def kemik(s,o):
        J=s.J; J['Kok']=V3(0,0,0); ar=bpy.data.armatures.new('Kemik'); a=bpy.data.objects.new('Kemik',ar); bpy.context.scene.collection.objects.link(a); bpy.context.view_layer.objects.active=a; bpy.ops.object.mode_set(mode='EDIT')
        B=dict(Kok=.15,Kalca=(J['Bel']-J['Kalca']).length,Bel=(J['Gogus']-J['Bel']).length,Gogus=(J['Boyun']-J['Gogus']).length,Boyun=.06,Kafa=.2,Cene=.08)
        for y in'LR': B.update({'Omuz'+y:.1,'UstKol'+y:(J['OnKol'+y]-J['UstKol'+y]).length,'OnKol'+y:(J['El'+y]-J['OnKol'+y]).length,'El'+y:.09,'Uyluk'+y:J['Uyluk'+y].z-J['Baldir'+y].z,'Baldir'+y:J['Baldir'+y].z-J['Ayak'+y].z,'Ayak'+y:.13})
        for k,u,d in KEMIKLER:
            b=ar.edit_bones.new(k); b.head=J[k]; b.tail=J[k]+d*max(.02,B.get(k,.03)); b.align_roll(Vector((0,-1,0)) if abs(d[1])<.5 else Vector((0,0,1)))
            if u: b.parent=ar.edit_bones[u]
        bpy.ops.object.mode_set(mode='OBJECT'); s.a=a; o.parent=a; m=o.modifiers.new('Kemik','ARMATURE'); m.object=a
    def disa(s):
        os.makedirs(KOK+'/Assets/Models/Karakter',exist_ok=True); os.makedirs(KOK+'/Assets/Textures/Karakter',exist_ok=True); s.doku.filepath_raw=f'{KOK}/Assets/Textures/Karakter/{s.id}.png'; s.doku.file_format='PNG'; s.doku.save()
        bpy.ops.object.select_all(action='DESELECT'); s.o.select_set(True); s.a.select_set(True)
        bpy.ops.export_scene.fbx(filepath=f'{KOK}/Assets/Models/Karakter/{s.id}.fbx',use_selection=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=False,mesh_smooth_type='OFF',use_armature_deform_only=False,add_leaf_bones=False,bake_anim=False,path_mode='STRIP')
def ic_dizi(P,gx,zc,hz): return (P[...,0]/gx)**2+((P[...,2]-zc)/hz)**2

def onizle(s,kl,poz=None):
    """Boy, yüz, yandan yüz, arka."""
    S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=14; S.cycles.use_denoising=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.resolution_x,S.render.resolution_y=420,640
    w=bpy.data.worlds.new('W2'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.74,.92,1); w.node_tree.nodes['Background'].inputs[1].default_value=.9; S.world=w
    l=bpy.data.objects.new('L',bpy.data.lights.new('L','SUN')); l.data.energy=4; l.data.color=(1,.92,.8); l.rotation_euler=(.85,.1,-.7); S.collection.objects.link(l); me=bpy.data.meshes.new('z'); me.from_pydata([(-5,-5,0),(5,-5,0),(5,5,0),(-5,5,0)],[],[(0,1,2,3)]); z=bpy.data.objects.new('z',me); S.collection.objects.link(z)
    c=bpy.data.objects.new('K',bpy.data.cameras.new('K')); S.collection.objects.link(c); S.camera=c; h=max(v.co.z for v in s.o.data.vertices); f=s.J['Kafa'].z+.055; os.makedirs(kl,exist_ok=True)
    for n,k,t,m in(('1boy',(1.5,-4.6,1.35),(0,0,h*.5),75),('2yuz',(.33,-1.3,f+.03),(0,-.02,f),95),('3yan',(1.25,-.45,f+.02),(0,-.02,f),95),('4arka',(-1.9,4.4,1.5),(0,0,h*.5),75)):
        c.location=k; c.data.lens=m; c.rotation_euler=(Vector(t)-Vector(k)).to_track_quat('-Z','Y').to_euler(); S.render.filepath=f'{kl}/{s.id}_{n}.png'; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    sys.modules['insan']=sys.modules['__main__']
    arg=sys.argv[sys.argv.index('--')+1:]; bpy.ops.wm.read_factory_settings(use_empty=True); mpfb(); import kadro
    s=Insan(arg[0],kadro.KADRO[arg[0]]); s.o.data.calc_loop_triangles(); print('SONUC',arg[0],'ucgen',len(s.o.data.loop_triangles),'boy',round(max(v.co.z for v in s.o.data.vertices),3))
    if '--disa' in arg: s.disa()
    if '--onizle' in arg: onizle(s,arg[arg.index('--onizle')+1])
