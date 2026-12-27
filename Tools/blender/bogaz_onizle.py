"""Boğaz önizlemesi: şehir + uzak parçalar, oyundaki sis, su ve gök renkleriyle.  bogaz.py -- onizle [topla] [gece] [oneri] [ad | x,z,yükseklik,bakışx,bakışz,bakışy ...]
 oneri: istenen kod değişiklikleri (uzakta sis payı) uygulanmış hâli"""
import bpy, os, math, json
import numpy as np
import bogaz as B
from mathutils import Vector
GEC=B.GEC; os.environ['SEH_GECICI']=GEC
lin=lambda s:[((int(s[i:i+2],16)/255+.055)/1.055)**2.4 if int(s[i:i+2],16)>10 else int(s[i:i+2],16)/255/12.92 for i in(1,3,5)]
karis=lambda a,b,k:[x*(1-k)+y*k for x,y in zip(a,b)]
AN=dict(gun=('#FFF6E4','#3F8FE4','#C6E3F5',1.25,58,182),aksam=('#FF9A58','#5A6CB4','#FFB07A',.85,24,268),gece=('#8FA8E8','#121C40','#303A68',.22,48,140))
ARAC=[('Esya/yuk_gemisi',(300,215),160),('Esya/yuk_gemisi',(396,-40),188),('Esya/balikci_teknesi',(150,96),75),('Esya/balikci_teknesi',(70,150),-50),('Esya/balikci_teknesi',(232,-22),200),('Arac/vapur',(120,190),-70)]
GOZ=dict(iskele=((106,50),(150,190),12),iskele_kopru=((106,50),(70,330),14),cay=((131,40.5),(220,260),14),cay2=((131,40.5),(330,100),10),giris=((179,-158),(60,20),8),giris_deniz=((179,-158),(330,60),10),meydan=((-64,2),(76,358),40),kuzey=((-41,188),(-84,308),20),kiyi=((22,97),(90,330),16),yol=((95,-24),(20,90),6),tepe=((-132,-42),(60,358),25),kus=((150,-60),(150,300),-30))
def malz(m,an,gece,oneri):
    ad=m.name.split('.')[0]; y=B.mh.doku_yolu(ad); g,u,uf,si,_,_=an; sis=karis(lin(uf),lin(u),.15); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); n=t.nodes.new; L=t.links.new; o=n('ShaderNodeOutputMaterial'); uzak=ad in('seh_ufuk_kes','seh_kopru_isik')
    cd=n('ShaderNodeCameraData'); r=n('ShaderNodeMapRange'); r.inputs[1].default_value=90; r.inputs[2].default_value=620; r.inputs[4].default_value=.60 if oneri and uzak else 1; L(cd.outputs['View Z Depth'],r.inputs[0])
    if oneri and uzak: r.inputs[2].default_value=700
    se=n('ShaderNodeEmission'); se.inputs[0].default_value=(*sis,1); mx=n('ShaderNodeMixShader'); L(r.outputs[0],mx.inputs[0]); L(se.outputs[0],mx.inputs[2]); amb=[a*.95 for a in karis(lin(u),[1,1,1],.08 if gece else .25)]
    if ad=='Su':
        ge=n('ShaderNodeNewGeometry'); ma=n('ShaderNodeMapping'); ma.inputs['Scale'].default_value=(.16,.16,.16); no=n('ShaderNodeTexNoise'); no.inputs['Detail'].default_value=3; L(ge.outputs['Position'],ma.inputs[0]); L(ma.outputs[0],no.inputs['Vector']); lw=n('ShaderNodeVectorMath'); lw.operation='DOT_PRODUCT'; L(ge.outputs['Incoming'],lw.inputs[0]); lw.inputs[1].default_value=(0,0,1); f=n('ShaderNodeMath'); f.operation='SUBTRACT'; f.inputs[0].default_value=1; L(lw.outputs['Value'],f.inputs[1]); p=n('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=4; L(f.outputs[0],p.inputs[0]); k=n('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=.6; L(p.outputs[0],k.inputs[0])
        E=[a*si*.55+b*.7 for a,b in zip(lin(g),amb)]; K=[(.1/1.6)**1,.33**2.0,.43**2.0]; A=[.27**2,.6**2,.68**2]; c=n('ShaderNodeMix'); c.data_type='RGBA'; L(no.outputs[0],c.inputs[0]); c.inputs[6].default_value=(*[a*b for a,b in zip(K,E)],1); c.inputs[7].default_value=(*[a*b for a,b in zip(A,E)],1); d=n('ShaderNodeMix'); d.data_type='RGBA'; L(k.outputs[0],d.inputs[0]); L(c.outputs[2],d.inputs[6]); d.inputs[7].default_value=(*sis,1); e=n('ShaderNodeEmission'); L(d.outputs[2],e.inputs[0]); L(e.outputs[0],mx.inputs[1]); L(mx.outputs[0],o.inputs[0]); return
    df=n('ShaderNodeBsdfDiffuse'); 
    if y:
        i=n('ShaderNodeTexImage'); i.image=bpy.data.images.load(y,check_existing=True); v=n('ShaderNodeVertexColor'); v.layer_name='Renk'; x=n('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L(i.outputs[0],x.inputs[6]); L(v.outputs[0],x.inputs[7]); L(x.outputs[2],df.inputs[0]); s=df.outputs[0]
        if gece and (ad.endswith('_isik') or os.path.exists(y[:-4]+'_isima.png')):
            e=n('ShaderNodeEmission'); e.inputs[1].default_value=1.55
            if not os.path.exists(y[:-4]+'_isima.png'): L(x.outputs[2],e.inputs[0])
            else: q=n('ShaderNodeTexImage'); q.image=bpy.data.images.load(y[:-4]+'_isima.png',check_existing=True); L(q.outputs[0],e.inputs[0])
            a=n('ShaderNodeAddShader'); L(s,a.inputs[0]); L(e.outputs[0],a.inputs[1]); s=a.outputs[0]
    else: df.inputs[0].default_value=(.4,.4,.4,1); s=df.outputs[0]
    L(s,mx.inputs[1]); s=mx.outputs[0]
    if ad.endswith('_kes') and y: h=n('ShaderNodeMath'); h.operation='GREATER_THAN'; h.inputs[1].default_value=.42; L(i.outputs[1],h.inputs[0]); tr=n('ShaderNodeBsdfTransparent'); z=n('ShaderNodeMixShader'); L(h.outputs[0],z.inputs[0]); L(tr.outputs[0],z.inputs[1]); L(s,z.inputs[2]); s=z.outputs[0]
    L(s,o.inputs[0])
def gok(an,gece):
    g,u,uf,si,yuk,yon=an; s=bpy.context.scene; w=bpy.data.worlds.new('g'); s.world=w; w.use_nodes=True; t=w.node_tree; t.nodes.clear(); n=t.nodes.new; L=t.links.new; ge=n('ShaderNodeTexCoord'); sx=n('ShaderNodeSeparateXYZ'); L(ge.outputs['Generated'],sx.inputs[0]); cl=n('ShaderNodeClamp'); L(sx.outputs[2],cl.inputs[0]); p=n('ShaderNodeMath'); p.operation='POWER'; p.inputs[1].default_value=.55; L(cl.outputs[0],p.inputs[0]); c=n('ShaderNodeMix'); c.data_type='RGBA'; L(p.outputs[0],c.inputs[0]); c.inputs[6].default_value=(*lin(uf),1); c.inputs[7].default_value=(*lin(u),1); a=n('ShaderNodeBackground'); L(c.outputs[2],a.inputs[0]); b=n('ShaderNodeBackground'); b.inputs[0].default_value=(*[q*(1.9 if gece else .95) for q in karis(lin(u),[1,1,1],.08 if gece else .25)],1); lp=n('ShaderNodeLightPath'); m=n('ShaderNodeMixShader'); L(lp.outputs['Is Camera Ray'],m.inputs[0]); L(b.outputs[0],m.inputs[1]); L(a.outputs[0],m.inputs[2]); o=n('ShaderNodeOutputWorld'); L(m.outputs[0],o.inputs[0])
    for l in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(l)
    l=bpy.data.lights.new('gun','SUN'); l.energy=math.pi*si; l.color=lin(g); l.angle=.02; q=bpy.data.objects.new('gun',l); y,e=math.radians(yon),math.radians(yuk); d=Vector((-math.sin(y)*math.cos(e),-math.cos(y)*math.cos(e),-math.sin(e))); q.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(q)
def calistir(ar):
    B.hazirla(); M=B.mh; import mahalle_onizle as mo, mahalle_plan as mp; from mahalle_yerles import Yer; mo.GEC=GEC
    if 'topla' in ar or not os.path.exists(GEC+'sahne.blend'): mo.topla(M)
    else:
        bpy.ops.wm.open_mainfile(filepath=GEC+'sahne.blend')
        for o in list(bpy.data.objects):                                          # uzak parçaları tazele
            if o.name.startswith(('ufuk','Isik')): bpy.data.objects.remove(o)
        for f in('karsi','kopru','kule','arka'): [bpy.context.scene.collection.objects.link(_n(me,m)) for me,m in mo.al(M.SEH+'ufuk_'+f+'.fbx')]
    from mathutils import Matrix
    for f,(x,z),ry in ARAC:
        for me,m in mo.al(B.KOK+'/Assets/Models/'+f+'.fbx'): o=bpy.data.objects.new(me.name,me); o.matrix_world=Matrix.Translation((-x,-z,0))@Matrix.Rotation(-math.radians(ry),4,'Z')@m; bpy.context.scene.collection.objects.link(o)
    gece='gece' in ar; oneri='oneri' in ar; an=AN['gece' if gece else 'aksam' if 'aksam' in ar else 'gun']; ek=('_gece' if gece else '_aksam' if 'aksam' in ar else '')+('_oneri' if oneri else ''); [malz(m,an,gece,oneri) for m in bpy.data.materials]; gok(an,gece)
    Z=Yer(mp.yukle()); s=bpy.context.scene; c=bpy.data.cameras.new('kk'); k=bpy.data.objects.new('kk',c); s.collection.objects.link(k); s.camera=k; c.clip_end=600 if not oneri else 900; c.clip_start=.1; c.sensor_fit='VERTICAL'; c.angle=math.radians(55); r=s.render; r.engine='CYCLES'; s.cycles.samples=16; s.cycles.use_denoising=True; s.cycles.max_bounces=2; s.cycles.transparent_max_bounces=24; r.threads_mode='FIXED'; r.threads=2; s.view_settings.view_transform='Standard'; s.view_settings.look='None'; s.view_settings.exposure=.12; r.resolution_x,r.resolution_y=1280,720; r.image_settings.file_format='JPEG'; r.image_settings.quality=91
    for a in [a for a in ar if a not in('topla','gece','oneri','aksam')] or list(GOZ):
        if ',' in a: v=[float(q) for q in a.split(',')]; g=((v[0],v[1]),(v[3],v[4]),v[5]); h=v[2]; c.angle=math.radians(v[6] if len(v)>6 else 55); a='ozel'
        else: g=GOZ[a]; h=1.6 if a!='kus' else 90; c.angle=math.radians(55)
        e,b,by=g; p=Vector((-e[0],-e[1],float(Z.y(*e))+h)); q=Vector((-b[0],-b[1],by)); k.location=p; k.rotation_euler=(q-p).to_track_quat('-Z','Y').to_euler(); r.filepath='/root/almanci_kaynak/oniz/bogaz_'+a+ek+'.jpg'; bpy.ops.render.render(write_still=True); print('RENDER',a,flush=True)
def _n(me,m): o=bpy.data.objects.new(me.name,me); o.matrix_world=m; return o
