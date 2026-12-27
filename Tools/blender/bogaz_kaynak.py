"""Boğaz karşı yakasının resim şeritleri: ayrıntılı yalı, ev ve koru modelleri dik izdüşümle çizilir, sonuç uzak perdelerin dokusu olur.
 bl.sh -b --factory-startup -P Tools/blender/bogaz_kaynak.py -- [yali ev1 ev2 ev3 koru1 koru2 sirt agac]     Çıktı: $BGZ_GECICI/<serit>.png (renk+alfa), <serit>_isik.png (gece penceresi)"""
import bpy, math, os, random, sys
import numpy as np
CIK=os.environ.get('BGZ_GECICI','/root/almanci_kaynak/oniz/bogaz/'); L=409.6; PXM=5; SS=2          # şerit boyu m, piksel/m, üst örnekleme
SERIT=dict(yali=28,ev1=28,ev2=28,ev3=28,koru1=30,koru2=30,sirt=32)                                  # yükseklik m
lin=lambda c:np.where(np.asarray(c)<=.04045,np.asarray(c)/12.92,((np.asarray(c)+.055)/1.055)**2.4)
def hx(s): return lin(np.array([int(s[i:i+2],16) for i in(1,3,5)])/255.)
class Ag:
    def __init__(s): s.v=[]; s.f=[]; s.c=[]; s.e=[]; s.dx=0
    def yuz(s,P,c,e=0.):
        i=len(s.v); s.v+=[(p[0]+s.dx,p[1],p[2]) for p in P]; s.f.append(tuple(range(i,i+len(P)))); s.c.append(tuple(c)); s.e.append(e)
    def kutu(s,x0,x1,y0,y1,z0,z1,c,e=0.,ust=None):
        a,b,d,g=(x0,y0),(x1,y0),(x1,y1),(x0,y1)
        for p,q in((a,b),(b,d),(g,a)): s.yuz([(*p,z0),(*q,z0),(*q,z1),(*p,z1)],c,e)
        s.yuz([(*a,z1),(*b,z1),(*d,z1),(*g,z1)],c if ust is None else ust); s.yuz([(*g,z0),(*d,z0),(*b,z0),(*a,z0)],np.array(c)*.8)
    def cati(s,x0,x1,y0,y1,z,h,c,sac=.6,kirma=True,sacak=None):
        """kırma ya da beşik kiremit çatı"""
        x0-=sac;x1+=sac;y0-=sac;y1+=sac; w=x1-x0; d=y1-y0; ym=(y0+y1)/2; k=min(w,d)/2 if kirma else 0; a,b=(x0+k,ym,z+h),(x1-k,ym,z+h)
        if w<d and kirma: a=b=((x0+x1)/2,ym,z+h)
        s.kutu(x0,x1,y0,y1,z-.28,z,sacak if sacak is not None else hx('#E8E2D4')); s.yuz([(x0,y0,z),(x1,y0,z),b,a],c); s.yuz([(x1,y1,z),(x0,y1,z),a,b],c); s.yuz([(x1,y0,z),(x1,y1,z),b],c); s.yuz([(x0,y1,z),(x0,y0,z),a],c)
A=Ag(); R=random.Random(1)
CAM=['#26323B','#2C3A44','#1F2A32','#3A4A55','#46545C']; KIR=['#B4532F','#A84A2B','#C0623A','#9C4A32','#B86B45','#8F4630']
def pencere(x,z,w,h,y,cer,oran=.42,kep=None,per=True):
    A.kutu(x-w/2-.13,x+w/2+.13,y-.09,y,z-.12,z+h+.14,cer); ic=hx(R.choice(CAM)); e=0
    if R.random()<oran: e=R.uniform(.55,1.)
    A.yuz([(x-w/2,y-.10,z),(x+w/2,y-.10,z),(x+w/2,y-.10,z+h),(x-w/2,y-.10,z+h)],ic,e)
    if per and R.random()<.45: c=hx(R.choice(['#D9D2C4','#C9BDA8','#E6E0D4'])); q=R.uniform(.25,.6); A.yuz([(x-w/2,y-.105,z+h*(1-q)),(x+w/2,y-.105,z+h*(1-q)),(x+w/2,y-.105,z+h),(x-w/2,y-.105,z+h)],c,e*.8)
    A.kutu(x-.05,x+.05,y-.13,y-.1,z,z+h,cer)
    if kep is not None:
        for q in(-1,1): xx=x+q*(w/2+.38); A.kutu(xx-.27,xx+.27,y-.12,y,z-.05,z+h+.05,kep)
def sira(x0,x1,n): return [x0+(x1-x0)*(i+.5)/n for i in range(n)]
SIVA=['#D8C49C','#C9A27A','#E4DAC6','#C88E68','#B9B2A0','#D9AE92','#C8CCC0','#E2CE9C','#B47C62','#CBBB9C','#9FB0B4','#E9E2D2','#C97F5A','#8FA596','#D6B86C','#BD6E55']
def ev(x,w,kat,z=0,y=0,eski=False):
    d=9; c=hx(R.choice(SIVA))*R.uniform(.82,1.05); h=kat*2.95+.5; cer=hx(R.choice(['#EFEAE0','#EFEAE0','#6E4A34','#D9D4C8'])); A.kutu(x,x+w,y,y+d,z-3,z+h,c); k=max(2,round(w/R.uniform(2.1,2.9))); X=sira(x+.35,x+w-.35,k); cik=R.random()<.45; n0=0
    if cik:                                                                       # kapalı çıkma
        a=R.choice([0,1]); b=k-R.choice([0,1]); b=max(b,a+1); xa=x+.35+(w-.7)*a/k; xb=x+.35+(w-.7)*b/k; A.kutu(xa,xb,y-1.1,y,z+3.1,z+h,c*1.03)
        A.kutu(xa-.1,xb+.1,y-1.18,y,z+2.95,z+3.12,cer)
    for q in range(kat):
        zz=z+.95+q*2.95
        for i,xx in enumerate(X):
            on=cik and q and a<=i<b; yy=y-1.1 if on else y; ww=R.choice([1.0,1.15,1.3]) if q==0 else 1.15
            if q==0 and i==k//2: A.kutu(xx-.55,xx+.55,yy-.08,yy,z,z+2.2,hx(R.choice(['#5A3A28','#3E4A44','#6B2F26']))); continue
            pencere(xx,zz,ww,1.55,yy,cer)
            if q and not on and R.random()<.22: A.kutu(xx-1.0,xx+1.0,y-1.0,y,zz-.95,zz-.80,cer*.9); [A.kutu(xx-1+j*.33,xx-.95+j*.33,y-1.,y-.95,zz-.8,zz+.05,hx('#3A3A3A')) for j in range(7)]; A.kutu(xx-1,xx+1,y-1.02,y-.95,zz+.0,zz+.07,hx('#3A3A3A'))
        if q: A.kutu(x-.04,x+w+.04,y-.08,y,z+q*2.95+.28,z+q*2.95+.42,c*1.12)
    if R.random()<.80: A.cati(x,x+w,y-(1.1 if cik else 0),y+d,z+h,R.uniform(1.8,2.9),hx(R.choice(KIR))*R.uniform(.8,1.1),.55,R.random()<.65)
    else:
        A.kutu(x-.05,x+w+.05,y-.05,y+.2,z+h,z+h+.8,c*1.05); A.kutu(x+w*.3,x+w*.75,y+2,y+6,z+h,z+h+2.6,c*.9); A.cati(x+w*.3,x+w*.75,y+2,y+6,z+h+2.6,.9,hx(R.choice(KIR)),.3)
        q=x+w*R.uniform(.1,.25); A.kutu(q-.5,q+.5,y+1,y+2,z+h+.6,z+h+1.9,hx('#C8CDD0'))
    for _ in range(R.choice([1,1,2])): q=x+w*R.uniform(.2,.8); A.kutu(q-.35,q+.35,y+3.2,y+4,z+h,z+h+R.uniform(2.6,3.6),c*.85)
    if R.random()<.5: q=x+w*R.uniform(.15,.85); A.kutu(q-.03,q+.03,y+1.8,y+1.86,z+h,z+h+3.6,hx('#4A4A4A')); A.kutu(q-.7,q+.7,y+1.8,y+1.86,z+h+3.3,z+h+3.38,hx('#4A4A4A'))
    return w
def yali(x,w,kat):
    """su kenarı ahşap yalı: geniş saçak, uzun pencere dizisi, eli böğründeli çıkma, rıhtım"""
    d=10; c=hx(R.choice(['#9C3B2A','#A8452F','#EDE6D6','#F1ECE0','#D9C9A0','#C7D0B8','#B7C6C9','#E3B8A0','#E8D49A','#8A4A34','#DCE0DA'])); koyu=c.mean()<.25; cer=hx('#F3EFE6') if koyu else hx(R.choice(['#FFFFFF','#F3EFE6','#6A4632'])); kep=hx(R.choice(['#3F5A48','#4A6470','#7A4A34'])) if R.random()<.35 else None; h=kat*3.5+.9; z=1.6
    A.kutu(x,x+w,0,d,z,z+h,c); k=max(3,round(w/R.uniform(1.75,2.2))); X=sira(x+.4,x+w-.4,k); a=k//3; b=k-a; xa=x+.4+(w-.8)*a/k; xb=x+.4+(w-.8)*b/k; A.kutu(xa,xb,-1.5,0,z+3.7,z+h+(1.2 if kat>1 and R.random()<.4 else 0),c*1.02)
    for q in np.linspace(xa+.3,xb-.3,4): A.yuz([(q-.1,0,z+2.4),(q+.1,0,z+2.4),(q+.1,-1.4,z+3.7),(q-.1,-1.4,z+3.7)],cer)
    for q in range(kat):
        zz=z+.9+q*3.5
        for i,xx in enumerate(X):
            on=q and a<=i<b
            if q==0 and a<=i<b and R.random()<.8: A.kutu(xx-.6,xx+.6,-.08,0,z,z+2.7,cer*.8); A.yuz([(xx-.45,-.1,z+.1),(xx+.45,-.1,z+.1),(xx+.45,-.1,z+2.5),(xx-.45,-.1,z+2.5)],hx('#33291F'),R.choice([0,.7])); continue
            pencere(xx,zz,.95,2.05,-1.5 if on else 0,cer,.5,kep if not on and w/k>2 else None)
        A.kutu(x-.06,x+w+.06,-.12,0,z+q*3.5+.05,z+q*3.5+.25,cer)
    A.kutu(x-.1,x+w+.1,-.14,0,z+h-.35,z+h,cer); s=hx(R.choice(KIR))*R.uniform(.85,1.05); A.cati(x,x+w,-1.0,d,z+h,R.uniform(2.2,3.0),s,1.15,True,cer)
    if R.random()<.55: m=(x+x+w)/2; g=w*.16; A.kutu(m-g,m+g,-1.4,3,z+h,z+h+2.2,c); [pencere(q,z+h+.4,.8,1.4,-1.4,cer) for q in sira(m-g,m+g,3)]; A.cati(m-g,m+g,-1.4,3,z+h+2.2,1.3,s,.7,False,cer)
    for q in(.2,.8): xx=x+w*q; A.kutu(xx-.4,xx+.4,4,5,z+h,z+h+4.2,hx('#B98A70')); A.kutu(xx-.5,xx+.5,3.9,5.1,z+h+4.2,z+h+4.4,hx('#8A6450'))
    if R.random()<.5: xx=x+w*R.uniform(.2,.8); A.kutu(xx-1.6,xx+1.6,-6,-3.0,.9,1.15,hx('#8A7358'))       # iskele tahtası
def yaprak(cx,cy,cz,rx,ry,rz,n,c,b=.75,dik=0):
    P=[]
    for _ in range(n):
        while 1:
            p=np.array([R.uniform(-1,1) for _ in range(3)]); r=np.linalg.norm(p)
            if .02<r<=1: break
        p=p/r*r**.45; q=np.array([cx+p[0]*rx,cy+p[1]*ry,cz+p[2]*rz]); u=np.array([R.gauss(0,1) for _ in range(3)]); u/=np.linalg.norm(u); w=np.cross(u,[R.gauss(0,1) for _ in range(3)]); w/=max(.05,np.linalg.norm(w)); s=b*R.uniform(.6,1.3); k=(.62+.38*(p[2]+1)/2)*R.uniform(.72,1.25); m=c*np.array([k*R.uniform(.9,1.15),k,k*R.uniform(.8,1.1)])
        A.yuz([q-u*s,q-w*s*.7,q+u*s,q+w*s*.7],m)
YES=['#5D7A3A','#4F6E37','#6B8542','#456338','#7A8E4A','#55713F']
def agac(x,y,z,tur,b=1.):
    if tur=='servi': h=R.uniform(9,14)*b; A.kutu(x-.15,x+.15,y-.15,y+.15,z-1,z+1.5,hx('#4A3A2C')); [yaprak(x,y,z+h*(.12+.8*t),1.35*b*(1-t)**.6+.25,1.2*b*(1-t)**.6+.25,h*.12,46,hx('#33502F'),.48) for t in np.linspace(0,1,8)]
    elif tur=='fistik':                                                           # fıstık çamı: şemsiye taç
        h=R.uniform(9,14)*b; r=R.uniform(3.6,5.2)*b; A.kutu(x-.28,x+.28,y-.25,y+.25,z-1,z+h*.85,hx('#7A5238')); [A.yuz([(x-.15,y,z+h*.55),(x+.15,y,z+h*.55),(x+q*r*.6+.1,y,z+h*.9),(x+q*r*.6-.1,y,z+h*.9)],hx('#6E4A34')) for q in(-1,1)]
        for i in range(6): a=i*1.05; yaprak(x+math.cos(a)*r*.55,y+math.sin(a)*r*.5,z+h*.95+R.uniform(-.3,.4),r*.55,r*.5,1.15*b,75,hx(R.choice(['#3F5F34','#48693A'])),.6)
    else:
        c=hx('#C4709A') if tur=='erguvan' else hx(R.choice(YES)); h=(R.uniform(5,7) if tur=='erguvan' else R.uniform(7.5,13))*b; r=h*R.uniform(.34,.46); A.kutu(x-.22,x+.22,y-.2,y+.2,z-1,z+h*.5,hx('#5E4B3A'))
        for i in range(6): a=R.uniform(0,6.3); q=R.uniform(.25,.62); yaprak(x+math.cos(a)*r*q,y+math.sin(a)*r*q,z+h*R.uniform(.42,.78),r*.58,r*.58,h*.22,85,c*R.uniform(.85,1.12),.62)
def koru(y,sik,T,z=0,b=1.,x0=0,x1=L):
    x=x0+R.uniform(0,2)
    while x<x1: agac(x,y+R.uniform(-2,2),z+R.uniform(-1,1.5),R.choices(*zip(*T))[0],b*R.uniform(.8,1.15)); x+=R.uniform(.6,1.4)*sik
def zemin(z,c,y=-1.): A.kutu(0,L,y,14,-6,z,hx(c))
def istinat(z0,z1,y=-1.2):
    x=0
    while x<L: w=R.uniform(6,22); A.kutu(x,min(L,x+w),y,y+1,z0,z1+R.uniform(-.8,.8),hx(R.choice(['#A79C88','#98907F','#B3A892','#8C8676']))*R.uniform(.85,1.1)); x+=w
TEK=[('fistik',7.2,1.55),('servi',16.6,1.65),('agac',24.8,1.6),('erguvan',34.4,1.5)]                # tekil ağaçlar: tür, x, boy çarpanı
def kur(ad):
    global A,R; A=Ag(); R=random.Random(dict(yali=11,ev1=22,ev2=33,ev3=44,koru1=55,koru2=66,sirt=77,agac=91)[ad]); dol=[('agac',8),('fistik',2),('servi',2),('erguvan',1)]
    if ad=='agac': [agac(x,0,0,t,b) for t,x,b in TEK]; return A
    if ad=='yali':
        A.kutu(0,L,-2.2,16,-6,1.5,hx('#A39A88')); A.kutu(0,L,-2.35,-2.1,1.3,1.6,hx('#C9C1AE')); koru(13,3.4,dol,5,1.05); x=1.5
        while x<L-9:
            t=R.random()
            if t<.16: g=R.uniform(9,16); koru(4,3.2,[('agac',5),('servi',2),('erguvan',2),('fistik',2)],1.5,.75,x,x+g); A.kutu(x-.5,x+g-1.5,-2,-1.7,1.5,2.7,hx('#D8D0BE')); x+=g
            else: w=min(R.uniform(10,21),L-1-x); yali(x,w,R.choice([2,2,3])); x+=w+R.uniform(1.0,4.5); R.random()<.5 and agac(x-1.5,3,1.5,R.choice(['agac','servi','erguvan']),.62)
    elif ad in('ev1','ev2','ev3'):
        zemin(0,'#6E7050'); istinat(-6,.8); kk=dict(ev1=.10,ev2=.18,ev3=.42)[ad]; koru(11,5.5 if ad!='ev3' else 3.4,dol,5,1.); x=.3; 
        while x<L-6:
            if R.random()<kk: g=R.uniform(5,14 if ad!='ev3' else 26); koru(3,2.8,dol,.5,.85,x,x+g-2); x+=g
            else: w=min(R.uniform(6,12.5),L-.2-x); ev(x,w,R.choice([2,3,3,4,4,5]) if ad!='ev3' else R.choice([2,2,3,3]),R.uniform(-1.2,2.2),R.uniform(0,2.5)); x+=w+(R.uniform(-.1,.3) if R.random()<.7 else R.uniform(1.5,4))
            if R.random()<.16: agac(x-R.uniform(1,3),-1.8,-2,R.choice(['agac','servi','erguvan','agac']),R.uniform(.5,.75))
    elif ad in('koru1','koru2'):
        zemin(-1,'#4E5C36'); T=dol if ad=='koru1' else [('agac',4),('fistik',6),('servi',3),('erguvan',1)]; koru(10,2.6,T,6.5,1.15); koru(5,2.8,T,2.5,1.05); koru(0,3.2,T,-2,.8)
        if ad=='koru2':
            for x,w in((58,17),(196,13),(322,19)): A.kutu(x-2,x+w+2,-4.5,2,-4,2,hx('#B5AA94')); A.dx=x; A_=A; yali(0,w,2); A.dx=0      # korudaki köşk
    else:
        zemin(-1,'#5A6340'); koru(9,4.2,T:=[('agac',6),('fistik',5),('servi',3)],2,1.05); x=2
        while x<L-9:
            if R.random()<.45: g=R.uniform(8,24); koru(2,2.9,T,-1,1.,x,x+g-2); x+=g
            else: w=min(R.uniform(8,15),L-1-x); ev(x,w,R.choice([3,4,5,5,6,7]),R.uniform(-1,1),2); x+=w+R.uniform(.2,5)
    n=len(A.v); m=len(A.f); v=np.array(A.v); # uçtan taşanı karşı uca kopyala: şerit dikişsiz döşensin
    return A
def ciz(ad):
    tek=ad=='agac'; L_b=38.4 if tek else L; pxm=10 if tek else PXM
    bpy.ops.wm.read_factory_settings(use_empty=True); a=kur(ad); H=25.6 if tek else SERIT[ad]; me=bpy.data.meshes.new(ad); me.from_pydata(a.v,[],a.f); c=me.color_attributes.new('c','FLOAT_COLOR','CORNER'); n=np.array([len(f) for f in a.f]); q=np.ones((n.sum(),4),np.float32); q[:,:3]=np.repeat(np.array(a.c),n,0); c.data.foreach_set('color',q.ravel()); e=me.color_attributes.new('e','FLOAT_COLOR','CORNER'); q=np.zeros((n.sum(),4),np.float32); q[:,0]=np.repeat(np.array(a.e),n); q[:,1]=np.repeat(np.random.default_rng(4).random(len(n)),n); e.data.foreach_set('color',q.ravel())
    m=bpy.data.materials.new('k'); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=.95; b.inputs['Specular IOR Level'].default_value=.1; k=t.nodes.new('ShaderNodeVertexColor'); k.layer_name='c'; g=t.nodes.new('ShaderNodeNewGeometry'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1.4,1.4,.22); no=t.nodes.new('ShaderNodeTexNoise'); no.inputs['Detail'].default_value=5; rp=t.nodes.new('ShaderNodeMapRange'); rp.inputs[1].default_value=.3; rp.inputs[2].default_value=.7; rp.inputs[3].default_value=.72; rp.inputs[4].default_value=1.12; x=t.nodes.new('ShaderNodeVectorMath'); x.operation='SCALE'; L_=t.links.new; L_(g.outputs['Position'],mp.inputs[0]); L_(mp.outputs[0],no.inputs['Vector']); L_(no.outputs[0],rp.inputs[0]); L_(k.outputs[0],x.inputs[0]); L_(rp.outputs[0],x.inputs['Scale']); L_(x.outputs[0],b.inputs['Base Color'])
    me.materials.append(m); s=bpy.context.scene
    for d in((0,) if tek else(-L,0,L)): o=bpy.data.objects.new(ad,me); o.location.x=d; s.collection.objects.link(o)
    cam=bpy.data.cameras.new('k'); cam.type='ORTHO'; cam.ortho_scale=L_b; cam.clip_end=300; ko=bpy.data.objects.new('k',cam); ko.location=(L_b/2,-100,H/2-(.4 if tek else 2)); ko.rotation_euler=(math.pi/2,0,0); s.collection.objects.link(ko); s.camera=ko
    l=bpy.data.lights.new('g','SUN'); l.energy=2.3; l.angle=.2; lo=bpy.data.objects.new('g',l); lo.rotation_euler=(math.radians(48),0,math.radians(-38)); s.collection.objects.link(lo); w=bpy.data.worlds.new('w'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.86,.93,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.75; s.world=w
    s.render.engine='CYCLES'; s.cycles.samples=24; s.cycles.use_denoising=False; s.cycles.max_bounces=3; s.render.threads_mode='FIXED'; s.render.threads=2; s.render.film_transparent=True; s.view_settings.view_transform='Standard'; s.render.resolution_x=int(round(L_b*pxm*SS)); s.render.resolution_y=int(round(H*pxm*SS)); s.render.image_settings.file_format='PNG'; s.render.image_settings.color_mode='RGBA'; s.render.filepath=CIK+ad+'.png'; bpy.ops.render.render(write_still=True)
    # ışık geçişi: yalnız yanan pencereler
    for n_ in list(t.nodes): 
        if n_.type!='OUTPUT_MATERIAL': t.nodes.remove(n_)
    em=t.nodes.new('ShaderNodeEmission'); k=t.nodes.new('ShaderNodeVertexColor'); k.layer_name='e'; t.links.new(k.outputs[0],em.inputs[0]); t.links.new(em.outputs[0],[n_ for n_ in t.nodes if n_.type=='OUTPUT_MATERIAL'][0].inputs[0]); w.node_tree.nodes['Background'].inputs[1].default_value=0; lo.hide_render=True; s.cycles.samples=8; s.view_settings.view_transform='Raw'; s.render.filepath=CIK+ad+'_isik.png'; bpy.ops.render.render(write_still=True); print('ŞERİT',ad,len(a.f),flush=True)
if __name__=='__main__':
    for a in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []) or [*SERIT,'agac']: ciz(a)
