"""Arayüz için çekimler. blender -b --factory-startup -P Tools/blender/arayuz_cekim.py -- portre|hediye|harita|ikon"""
import bpy,sys,os,json,math,glob
from mathutils import Vector,Matrix
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
KOK=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..')); MODEL=KOK+'/Assets/Models'
CIK=KOK+'/Assets/Resources/Arayuz/'; D=KOK+'/Assets/Resources/Data/'; S=lambda:bpy.context.scene
DOKU={os.path.basename(p)[:-4]:p for p in glob.glob(KOK+'/Assets/Textures/**/*.png',recursive=True)}
def mat(ad,kim=None):
    """Unity'deki kuralın aynısı: malzeme adı = doku adı; Insan/InsanSac kişinin kendi dokusu."""
    d=DOKU.get({'Tabela':'tabela_atlas'}.get(ad,kim if ad.startswith('Insan') else ad)); k=f'Y_{ad}_{kim or ""}'; m=bpy.data.materials.get(k)
    if m: return m
    m=bpy.data.materials.new(k); m.use_nodes=True; n=m.node_tree.nodes; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.35 if ad.endswith(('_boya','_cam')) else .8; b.inputs['Specular IOR Level'].default_value=.25; L=m.node_tree.links
    if ad=='Su': b.inputs['Base Color'].default_value=(.05,.17,.24,1); b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0; return m
    if not d: print('DOKU YOK',ad); return m
    x=n.new('ShaderNodeTexImage'); x.image=bpy.data.images.load(d,check_existing=True); c=n.new('ShaderNodeMix'); c.data_type='RGBA'; c.blend_type='MULTIPLY'; c.inputs[0].default_value=0 if ad.startswith('Insan') else 1; v=n.new('ShaderNodeVertexColor'); L.new(x.outputs[0],c.inputs[6]); L.new(v.outputs[0],c.inputs[7]); L.new(c.outputs[2],b.inputs['Base Color'])
    if ad.endswith(('_kes','Sac')): L.new(x.outputs[1],b.inputs['Alpha'])
    return m
def al(p):
    o0=set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p); y=[o for o in bpy.data.objects if o not in o0]; kim=os.path.basename(p)[:-4]
    for o in y:
        if o.type=='MESH':
            for s in o.material_slots:
                if s.material and not s.material.name.startswith('Y_'): a=s.material.name.split('.')[0]; s.material=mat(a,kim if a.startswith('Insan') else None)
            for m in {s.material for s in o.material_slots if s.material}:   # köşe rengi yoksa çarpan beyaz kalsın
                if not o.data.color_attributes: r=o.data.color_attributes.new('Renk','BYTE_COLOR','CORNER'); r.data.foreach_set('color',[1.]*4*len(r.data)); break
    return y
def sil(y):
    for o in y: bpy.data.objects.remove(o,do_unlink=True)
def kur(px,saydam=True,ornek=24):
    s=S(); s.render.engine='CYCLES'; s.cycles.samples=ornek; s.cycles.use_denoising=True; s.render.threads_mode='FIXED'; s.render.threads=3; s.render.film_transparent=saydam; s.render.resolution_x,s.render.resolution_y=px; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGBA' if saydam else 'RGB'
    w=bpy.data.worlds.new('W'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.88,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.8; s.world=w
    l=bpy.data.objects.new('L',bpy.data.lights.new('L','SUN')); l.data.energy=2.6; l.data.angle=.12; l.rotation_euler=(.85,.12,-.55); s.collection.objects.link(l); c=bpy.data.objects.new('K',bpy.data.cameras.new('K')); s.collection.objects.link(c); s.camera=c; return c
def cek(c,k,h,yol,lens=85): c.location=k; c.data.lens=lens; c.rotation_euler=(Vector(h)-Vector(k)).to_track_quat('-Z','Y').to_euler(); S().render.filepath=yol; bpy.ops.render.render(write_still=True)
def kose(y): return [o.matrix_world@Vector(v) for o in y if o.type=='MESH' for v in o.bound_box]
def kafa(y):
    a=[o for o in y if o.type=='ARMATURE'][0]; return a.matrix_world@a.data.bones['Kafa'].head_local
def portre():
    c=kur((256,256))
    sec=sys.argv[sys.argv.index('--')+2:]   # portre [id...]: verilmezse hepsi
    for k in sec or ('halime','saban','nurten','emre','mujgan','cocuk_e','orhan','rustem','elif','kadir','tayfun'):
        y=al(f'{MODEL}/Karakter/{k}.fbx'); b=kafa(y)+Vector((0,0,.12)); cek(c,b+Vector((.45,-2.0,.08)),b+Vector((0,0,-.015)),f'{CIK}yuz_{k}.png',165); sil(y)
def hediye():
    c=kur((256,256))
    for k,m in dict(krem='krem_kutu',matkap='matkap_kutu',kahve='kahve_paket',parfum='parfum',deterjan='deterjan',araba='oyuncak_araba').items():
        y=al(f'{MODEL}/Esya/{m}.fbx'); p=kose(y); a=Vector([min(q[i] for q in p) for i in range(3)]); b=Vector([max(q[i] for q in p) for i in range(3)]); r=(b-a).length; o=(a+b)/2; cek(c,o+Vector((.5,-.8,.45)).normalized()*r*2.75,o,f'{CIK}h_{k}.png',85); sil(y)
def harita():
    h=json.load(open(D+'yerlesim.json')); c=kur((1024,1024),False,12); kay={}
    for p in glob.glob(MODEL+'/Sehir/*.fbx'):
        k=os.path.basename(p)[:-4]; zem=k.startswith('zemin') or k=='su'; kul=[b for b in h['binalar'] if b['m']==k]
        if not zem and not kul: continue
        y=[o for o in al(p) if o.type=='MESH']
        if zem: continue
        for b in kul:
            M=Matrix.Translation((-b['x'],-b['z'],b['y']))@Matrix.Rotation(-math.radians(b['ry']),4,'Z')
            for o in y: q=o.copy(); q.matrix_world=M@o.matrix_world; S().collection.objects.link(q)
        sil(y)
    X=[(p['x'],p['z']) for p in h['sinir']] or [(-180,-160),(180,160)]; x0,x1=min(p[0] for p in X)-12,max(p[0] for p in X)+12; z0,z1=min(p[1] for p in X)-12,max(p[1] for p in X)+12; b=max(x1-x0,z1-z0); mx,mz=(x0+x1)/2,(z0+z1)/2
    c.data.type='ORTHO'; c.data.ortho_scale=b; c.data.clip_end=900; c.location=(-mx,-mz,300); c.rotation_euler=(0,0,math.pi); S().render.filepath=CIK+'harita.png'; bpy.ops.render.render(write_still=True)
    json.dump({'x':mx-b/2,'z':mz-b/2,'g':b,'d':b},open(D+'harita_alan.json','w'))
def ikon():
    c=kur((512,512),False,48); S().world.node_tree.nodes['Background'].inputs[0].default_value=(.98,.72,.12,1); S().world.node_tree.nodes['Background'].inputs[1].default_value=1
    y=al(MODEL+'/Karakter/orhan.fbx'); b=kafa(y)+Vector((0,0,.1)); z=al(MODEL+'/Arac/araba_orhan.fbx'); T=Matrix.Translation((1.35,3.1,-.12))@Matrix.Rotation(-.5,4,'Z')
    for o in z:
        if not o.parent: o.matrix_world=T@o.matrix_world
    cek(c,b+Vector((-.35,-2.5,-.12)),b+Vector((.13,0,-.17)),KOK+'/Assets/Textures/ikon.png',118)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); {'portre':portre,'hediye':hediye,'harita':harita,'ikon':ikon}[sys.argv[sys.argv.index('--')+1]](); print('CEKIM TAMAM')
