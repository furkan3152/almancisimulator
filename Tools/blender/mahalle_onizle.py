"""Mahalle önizleme: dışa aktarılmış FBX'leri yerlesim.json'a göre dizer ve sokaktan bakar.  mahalle.py -- render [topla] [ad...]"""
import bpy, os, sys, json, math, glob
import numpy as np
from mathutils import Vector, Matrix
import mahalle_plan as mp
GEC=os.environ.get('SEH_GECICI','/root/almanci_kaynak/mahalle/'); ONZ='/root/almanci_kaynak/oniz/'
b3=lambda x,y,z:Vector((-x,-z,y))
def malzemeler(M):
    for m in bpy.data.materials:
        ad=m.name.split('.')[0]
        if m.get('ok'): continue
        y=GEC+'tab/Assets/Textures/tabela_atlas.png' if ad=='tabela_atlas' and os.path.exists(GEC+'tab') else M.doku_yolu(ad); m['ok']=1; m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); b=nt.nodes.new('ShaderNodeBsdfPrincipled'); o=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(b.outputs[0],o.inputs[0]); b.inputs['Roughness'].default_value=.88; b.inputs['Specular IOR Level'].default_value=.25
        if ad=='Su':
            b.inputs[0].default_value=(.035,.12,.13,1); b.inputs['Roughness'].default_value=.18; n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=.6; u=nt.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.25; g=nt.nodes.new('ShaderNodeNewGeometry'); nt.links.new(g.outputs['Position'],n.inputs['Vector']); nt.links.new(n.outputs[0],u.inputs['Height']); nt.links.new(u.outputs[0],b.inputs['Normal']); continue
        if not y: b.inputs[0].default_value=(.45,.42,.4,1); print('dokusuz malzeme',m.name); continue
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(y,check_existing=True); v=nt.nodes.new('ShaderNodeVertexColor'); v.layer_name='Renk'; x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; nt.links.new(t.outputs[0],x.inputs[6]); nt.links.new(v.outputs[0],x.inputs[7]); nt.links.new(x.outputs[2],b.inputs[0])
        if ad.endswith('_kes'): nt.links.new(t.outputs[1],b.inputs['Alpha'])
        if ad.endswith('_boya') or ad.endswith('_cam'): b.inputs['Roughness'].default_value=.3
def renk_tamam(me):
    if 'Renk' not in me.color_attributes: c=me.color_attributes.new('Renk','BYTE_COLOR','CORNER'); c.data.foreach_set('color',np.ones(len(c.data)*4,np.float32))
def al(f):
    n=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=f,use_anim=False); y=[o for o in bpy.data.objects if o not in n]; L=[(o.data,o.matrix_world.copy()) for o in y if o.type=='MESH']; [renk_tamam(a) for a,_ in L]
    for o in y: bpy.data.objects.remove(o)
    return L
def topla(M):
    bpy.ops.wm.read_factory_settings(use_empty=True); J=json.load(open(M.KOK+'/Assets/Resources/Data/yerlesim.json')); sc=bpy.context.scene.collection; eksik={}
    def koy(L,x=0,y=0,z=0,ry=0,s=1):
        T=Matrix.Translation(b3(x,y,z))@Matrix.Rotation(-math.radians(ry),4,'Z')@Matrix.Scale(s or 1,4)
        for me,m in L: o=bpy.data.objects.new(me.name,me); o.matrix_world=T@m; sc.objects.link(o)
    yer={b['m'] for b in J['binalar']}
    for f in sorted(glob.glob(M.SEH+'*.fbx')):
        a=os.path.basename(f)[:-4]
        if a not in yer and a.split('_')[0] in('zemin','su','ufuk'): koy(al(f))
    C={}
    def getir(k,m):
        if (k,m) not in C: f=f'{M.KOK}/Assets/Models/{k}/{m}.fbx'; C[k,m]=al(f) if os.path.exists(f) else None
        return C[k,m]
    for b in J['binalar']:
        L=getir('Sehir',b['m'])
        if L: koy(L,b['x'],b['y'],b['z'],b['ry'])
        else: eksik[b['m']]=1
    for e in J['esya']:
        L=getir('Esya',e['m'])
        if L: koy(L,e['x'],e['y'],e['z'],e['ry'],e.get('s',1))
        else: eksik[e['m']]=eksik.get(e['m'],0)+1
    for e in J['park']:
        L=getir('Arac',e['m'])
        if L: koy(L,e['x'],e['y'],e['z'],e['ry'])
        else: eksik[e['m']]=eksik.get(e['m'],0)+1
    tk=GEC+'tab' if os.path.exists(GEC+'tab') else M.KOK; f=tk+'/Assets/Resources/Data/tabela_uv.json'
    if os.path.exists(f):
        U=json.load(open(f))['tabelalar']; V=[];F=[];uv=[]
        for e,c in zip(J['tabelalar'],U):
            a=math.radians(e['ry']); n=np.array([math.sin(a),0,math.cos(a)]); s=np.array([-math.cos(a),0,math.sin(a)])*e['g']/2; u=np.array([0,e['h']/2,0]); o=np.array([e['x'],e['y'],e['z']])+n*.04; i=len(V); V+=[b3(*q) for q in(o-s-u,o+s-u,o+s+u,o-s+u)]; F.append((i,i+1,i+2,i+3)); uv+=[(c['x'],c['y']),(c['x']+c['g'],c['y']),(c['x']+c['g'],c['y']+c['h']),(c['x'],c['y']+c['h'])]
        me=bpy.data.meshes.new('tab'); me.from_pydata(V,[],F); me.uv_layers.new().data.foreach_set('uv',np.array(uv,np.float32).ravel()); renk_tamam(me); me.materials.append(bpy.data.materials.new('tabela_atlas')); sc.objects.link(bpy.data.objects.new('tab',me))
    malzemeler(M); print('önizlemede eksik model',eksik); w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; n=w.node_tree; k=n.nodes.new('ShaderNodeTexSky'); k.sky_type='NISHITA'; k.sun_disc=False; k.sun_elevation=math.radians(46); k.sun_rotation=math.radians(200); k.air_density=1.2; k.dust_density=1.4; n.links.new(k.outputs[0],n.nodes['Background'].inputs[0]); n.nodes['Background'].inputs[1].default_value=.42
    l=bpy.data.lights.new('g','SUN'); l.energy=4.2; l.angle=.012; l.color=(1,.92,.80); g=bpy.data.objects.new('g',l); d=b3(-.55,-1.0,-.62); g.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); sc.objects.link(g); bpy.ops.wm.save_as_mainfile(filepath=GEC+'sahne.blend')
GOZ={ # ad: (göz x,z,yükseklik) (bakış x,z,yükseklik), odak
}
def yolda(P,ad,s,d=0):
    from shapely.geometry import LineString
    y=max([y for y in P['Y'] if y['ad']==ad],key=lambda y:y['L']); l=LineString(y['P']); q=l.interpolate(s); r=l.interpolate(s+1); t=np.array([r.x-q.x,r.y-q.y]); t/=np.linalg.norm(t); return np.array([q.x,q.y])+np.array([t[1],-t[0]])*d
def bakislar(P):
    V=lambda s,d:np.array(mp.V(s,d)); y=lambda ad:max([y for y in P['Y'] if y['ad']==ad],key=lambda y:y['L']); G={}
    G['meydan']=(V(60,30),1.7,V(92,5),4.,24); G['carsi']=(yolda(P,'Vodina Caddesi',150,-3.6),1.7,yolda(P,'Vodina Caddesi',185,1),3.2,26); G['merdiven']=(np.array([-71.,-9.]),1.7,np.array([-69.5,-45.]),3.5,24); G['yokus']=(yolda(P,'Sancaktar Yokuşu',62,2),1.7,yolda(P,'Sancaktar Yokuşu',20,-1),2.5,26)
    a=[q for q in P['Y'] if q['tip']=='parke' and q['ad']=='Akçin Sokağı'] or [q for q in P['Y'] if q['tip']=='parke']; a=max(a,key=lambda q:q['L']); G['parke']=(yolda(P,a['ad'],a['L']*.2),1.7,yolda(P,a['ad'],a['L']*.2+22),3.4,22)
    b=[q for q in P['Y'] if q['ad']=='Fener Kireçhane Sokağı']; b=max(b,key=lambda q:q['L']) if b else a; G['sokak2']=(yolda(P,b['ad'],b['L']*.7),1.7,yolda(P,b['ad'],b['L']*.7-20),4.2,22)
    G['sahil']=(np.array([70.,58.5]),1.7,np.array([125.,38.]),2.8,26); G['hala']=(yolda(P,'Vodina Caddesi',198,-4),1.7,V(127,8),6,24); G['kus']=(np.array([150.,230.]),150.,np.array([-20.,-30.]),0.,30); G['kus2']=(np.array([60.,60.]),48.,np.array([-60.,-40.]),6.,26); G['okul']=(np.array([-66+.54*17,-137+.84*17]),1.7,np.array([-66.,-137.]),9.5,18); return G
def calistir(M,ar):
    if 'topla' in ar or not os.path.exists(GEC+'sahne.blend'): topla(M); ar=[a for a in ar if a!='topla']
    else: bpy.ops.wm.open_mainfile(filepath=GEC+'sahne.blend')
    from mahalle_yerles import Yer
    P=mp.yukle(); Z=Yer(P); G=bakislar(P); sc=bpy.context.scene; c=bpy.data.cameras.new('k'); k=bpy.data.objects.new('k',c); sc.collection.objects.link(k); sc.camera=k; c.clip_end=3000; r=sc.render; r.engine='CYCLES'; sc.cycles.samples=14; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.cycles.transparent_max_bounces=16; r.threads_mode='FIXED'; r.threads=2; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.1; r.resolution_x,r.resolution_y=900,560; r.image_settings.file_format='JPEG'; r.image_settings.quality=90
    for a in ar or list(G):
        if ',' in a: ad,_,a=a.rpartition('='); v=[float(x) for x in a.split(',')]; g=(np.array(v[:2]),v[2],np.array(v[3:5]),v[5],v[6] if len(v)>6 else 24); a=ad or 'ozel'
        else: g=G[a]
        e,h,b,hb,f=g; ye=Z.y(*e) if h<100 else 0; yb=Z.y(*b); p=b3(e[0],ye+h,e[1]); q=b3(b[0],yb+hb if h<100 else hb,b[1]); k.location=p; k.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler(); c.lens=f; r.filepath=ONZ+'seh_'+a+'.jpg'; bpy.ops.render.render(write_still=True); print('RENDER',a,flush=True)
