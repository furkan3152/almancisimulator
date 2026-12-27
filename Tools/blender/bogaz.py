"""Boğaz manzarası: asma köprü, karşı yaka, ada kulesi, arka mahalle perdesi, yük gemisi, balıkçı teknesi. Hepsi tek atlas (seh_ufuk_kes) + köprü ışıkları (seh_kopru_isik).
 1) bl.sh -b --factory-startup -P Tools/blender/bogaz_kaynak.py       şerit resimleri
 2) python3 Tools/blender/bogaz.py doku                                atlas + gece ışıma haritası
 3) bl.sh -b --factory-startup -P Tools/blender/bogaz.py -- model      FBX'ler
 4) bl.sh -b --factory-startup -P Tools/blender/bogaz.py -- onizle [topla] [ad...]"""
import os, sys, json, math, random
import numpy as np
BU=os.path.dirname(os.path.abspath(__file__)); KOK=os.path.abspath(BU+'/../..'); GEC=os.environ.get('BGZ_GECICI','/root/almanci_kaynak/oniz/bogaz/'); AJ=KOK+'/Tools/harita/bogaz_atlas.json'; DOK=KOK+'/Assets/Textures/seh/'; m_='seh_ufuk_kes'; PH='/root/almanci_kaynak/ph/seh/'
W=2048; PXM=5.; SERIT=[('sirt',32),('koru2',30),('koru1',30),('ev3',28),('ev2',28),('ev1',28),('yali',28)]
# ad: x,y,w,h (piksel, sol üstten)
KUT=dict(orman=(0,1024,620,256),agac=(640,1024,384,256),tas=(1036,1024,500,256),kursun=(1536,1024,256,256),duz=(1792,1024,256,256),celik=(0,1280,512,256),beton=(512,1280,256,256),cami=(768,1280,512,256),fener=(1280,1280,512,256),kiremit=(1792,1280,256,256),
 govde=(0,1536,1280,128),bayrak=(1296,1544,192,128),camlik=(1504,1536,288,128),koyu=(1808,1544,96,112),beyaz=(1920,1544,112,112),konteyner=(0,1680,1280,176),konteyner_uc=(1296,1680,176,176),kaporta=(1488,1680,256,176),kirmizi=(1760,1680,128,176),sari=(1904,1680,128,176),tekne=(0,1872,768,160),tekne_uc=(784,1872,160,160),ahsap=(960,1872,320,160),teknecam=(1296,1872,320,160),ag=(1632,1872,224,160),kopuk=(1876,1872,160,160))
def doku():
    from PIL import Image, ImageDraw, ImageFilter
    from scipy import ndimage as nd
    N=np.random.default_rng(6); R=random.Random(6); A=np.zeros((W,W,4),np.float32); I=np.zeros((W,W,3),np.float32); J=dict(serit={},kut={}); y=0; hx=lambda s:np.array([int(s[i:i+2],16) for i in(1,3,5)],np.float32)/255
    for ad,h in SERIT:
        H=int(h*PXM); a=np.asarray(Image.open(GEC+ad+'.png').convert('RGBA')).astype(np.float32)/255; al=a[...,3:]; t=a[...,:3]*al; kucul=lambda q:q.reshape(H,2,W,2,-1).mean((1,3)); t,al2=kucul(t),kucul(al); t=t/np.maximum(al2,1e-3); e=np.asarray(Image.open(GEC+ad+'_isik.png').convert('RGB')).astype(np.float32)/255; e=kucul(e[...,:1]*al)[...,0]
        g=al2[...,0]; ix=nd.distance_transform_edt(g<.5,return_distances=False,return_indices=True); t=t[tuple(ix)]                      # saydam yere komşu renk: kenarda açık halka olmasın
        gr=t@np.array([.3,.59,.11],np.float32); t=gr[...,None]+(t-gr[...,None])*1.32; t=np.clip(t*1.14,0,1)**1.06
        A[y:y+H,:,:3]=t; A[y:y+H,:,3]=np.clip((g-.42)*1.5+.42,0,1); A[y:y+3,:,3]=0
        s=.85+.3*N.random(e.shape); I[y:y+H]=(e*1.25)[...,None]*np.array([1,.70,.36],np.float32)
        ust=np.array([np.argmax(c>.5) if (c>.5).any() else H for c in g.T]); ust=H-ust; f=nd.uniform_filter1d(ust.astype(float),5,mode='wrap'); kes=[int(i) for i in range(0,W,4) if f[i]<=np.min(np.take(f,range(i-22,i+23),mode='wrap'))+.6 and f[i]<23*PXM]
        J['serit'][ad]=dict(v0=1-(y+H-5)/W,v1=1-(y+4)/W,h0=5/PXM,h1=(H-4)/PXM,kes=[round(k/W,4) for k in kes]); y+=H
    def ph(ad,w,h,k=1):
        a=Image.open(PH+ad+'_diff.jpg').convert('RGB'); s=256//k if k>0 else 256; a=a.resize((s,s),Image.LANCZOS); q=np.asarray(a).astype(np.float32)/255; return np.tile(q,(math.ceil(h/s),math.ceil(w/s),1))[:h,:w]
    def ton(a,c,sat=.25,kon=.8): g=a@np.array([.3,.59,.11],np.float32); g=1+(g/g.mean()-1)*kon; r=a/a.mean((0,1)); return np.clip(g[...,None]*hx(c)*(1-sat+sat*r/np.maximum(r.mean(-1,keepdims=True),.1)),0,1)
    def koy(ad,a,e=None):
        x,yy,w,h=KUT[ad]; A[yy-6:yy+h+6,max(0,x-6):x+w+6,3]=1; a=np.asarray(a).astype(np.float32); a=a/255 if a.max()>1.5 else a; p=np.pad(a[...,:3],((6,6),(6,6),(0,0)),'edge'); x0=max(0,x-6); q=p[:,x0-x+6:]; q=q[:min(q.shape[0],W-yy+6),:W-x0]; hh=q.shape[0]; A[yy-6:yy-6+hh,x0:x0+q.shape[1],:3]=q
        if e is not None: I[yy:yy+h,x:x+w]=np.asarray(e)
    B=lambda ad:KUT[ad][2:]
    def bul(w,h,s): a=nd.gaussian_filter(N.standard_normal((h,w)).astype(np.float32),s,mode='wrap'); a-=a.min(); return a/a.max()
    def pas(a,k=.2,renk='#7A4326'):                                                 # aşağı akan pas izleri
        h,w=a.shape[:2]; p=np.clip((bul(w,h,(18,1.5))-.60)*5,0,1)*np.clip((bul(w,h,24)-.4)*2.2,0,1); p=p[...,None]*k; return a*(1-p)+hx(renk)*p
    w,h=B('orman'); a=ton(ph('leafy_grass',w,h),'#5A6B3C',.5,.8); k=np.clip((bul(w,h,9)-.42)*5,0,1)[...,None]; koy('orman',a*(1-k*.45))
    w,h=B('tas'); koy('tas',ton(ph('stone_block_wall',w,h),'#B5A78E',.3,1.)*(.86+.24*bul(w,h,30))[...,None])
    w,h=B('kursun'); a=ton(ph('dirty_concrete',w,h),'#8E9CA4',.1,.6); a[:,::16]*=.72; a[:,1::16]*=1.12; koy('kursun',a)
    w,h=B('duz'); koy('duz',ton(ph('rough_plasterbrick_05',w,h),'#D9D2C2',.2,.6))
    w,h=B('celik'); a=np.ones((h,w,3),np.float32)*hx('#8593A0'); a*=(.93+.1*bul(w,h,20))[...,None]; a[::32]*=.80; a[1::32]*=1.08; a[:,::64]*=.84; a[:,1::64]*=1.06; koy('celik',pas(a,.22))
    w,h=B('beton'); koy('beton',pas(ton(ph('dirty_concrete',w,h),'#A9A69C',.2,.7),.25,'#5B5348'))
    # cami yüzü: kesme taş, üç sıra kemerli pencere
    w,h=B('cami'); a=ton(ph('stone_block_wall',w,h,2),'#CDC4B0',.2,.6); im=Image.fromarray((a*255).astype(np.uint8)); d=ImageDraw.Draw(im); e=Image.new('RGB',(w,h)); f=ImageDraw.Draw(e)
    for r,(y0,hh,nn,bw) in enumerate(((24,52,11,20),(100,58,9,24),(182,66,7,28))):
        for i in range(nn): x=w*(i+.5)/nn; b=(x-bw/2,y0,x+bw/2,y0+bw); [q.pieslice(b,180,360,fill=c) or q.rectangle((x-bw/2,y0+bw/2,x+bw/2,y0+hh),fill=c) for q,c in((d,'#3A444A'),(f,'#D88A3C'))]; d.arc((b[0]-3,b[1]-3,b[2]+3,b[3]+3),180,360,fill='#EFE8D8',width=3); [d.line((x-bw/2,q,x+bw/2,q),fill='#8A8478') for q in range(int(y0+bw/2),y0+hh,9)]
    for q in(8,88,168,250): d.rectangle((0,q,w,q+4),fill='#E6DDCA'); d.line((0,q+5,w,q+5),fill='#8C8472')
    koy('cami',im,np.asarray(e)/255*.5)
    # ada kulesi yüzü: badanalı taş, dar pencereler
    w,h=B('fener'); a=ton(ph('stone_block_wall',w,h),'#E4DDCB',.15,.55)*(.88+.18*bul(w,h,(40,10)))[...,None]; im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im); e=Image.new('RGB',(w,h)); f=ImageDraw.Draw(e)
    for i in range(8):
        x=32+i*64
        for y0 in((30,150) if i%2 else (92,)): d.rectangle((x-12,y0-4,x+12,y0+40),fill='#C9BFA8'); d.pieslice((x-8,y0,x+8,y0+16),180,360,fill='#2E3A42'); d.rectangle((x-8,y0+8,x+8,y0+36),fill='#2E3A42'); d.line((x,y0,x,y0+36),fill='#8C8472',width=2); f.rectangle((x-8,y0+2,x+8,y0+36),fill='#F0A850')
    [d.rectangle((0,q,w,q+7),fill='#BDB39C') for q in(0,246)]; koy('fener',im,np.asarray(e)/255*.9)
    w,h=B('kiremit'); a=ton(ph('clay_roof_tiles_02',w,h),'#B2553A',.35,1.); koy('kiremit',a)
    # gemi gövdesi: alt kırmızı, üst lacivert, pas, baş yazısı yerine çizgiler
    w,h=B('govde'); a=np.ones((h,w,3),np.float32)*hx('#23405E'); a[88:]=hx('#8E2F26'); a[84:88]=hx('#D9D6CC'); a[:10]=hx('#C9CDCB'); a*=(.86+.22*bul(w,h,(6,40)))[...,None]; a[:,::40]*=.90; a=pas(a,.65); im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im); [d.line((x,90+i*6,x+9,90+i*6),fill='#E8E4D8') for x in(60,640,1210) for i in range(6)]; koy('govde',im)
    w,h=B('bayrak'); im=Image.new('RGB',(w*4,h*4),'#C8102E'); d=ImageDraw.Draw(im); G=h*4; c=lambda x,y,r,f:d.ellipse((x-r,y-r,x+r,y+r),fill=f); c(G*.5,G/2,G*.25,'#FFFFFF'); c(G*.5625,G/2,G*.2,'#C8102E'); cx,cy,r=G*.8208,G/2,G*.125; P=[(cx-r*(1 if i%2==0 else .382)*math.cos(i*math.pi/5),cy-r*(1 if i%2==0 else .382)*math.sin(i*math.pi/5)) for i in range(10)]; d.polygon(P,fill='#FFFFFF'); a=np.asarray(im.resize((w,h),Image.LANCZOS)).astype(np.float32)/255; a*=(1-.13*np.sin(np.linspace(0,9,w)))[None,:,None]; koy('bayrak',a)
    w,h=B('camlik'); im=Image.new('RGB',(w,h),'#E4E2DA'); d=ImageDraw.Draw(im); e=Image.new('RGB',(w,h)); f=ImageDraw.Draw(e)      # köprüüstü/yaşam bölümü
    for r in range(4):
        d.line((0,r*32+30,w,r*32+30),fill='#A9A79E',width=2)
        for i in range(12): x=6+i*24; q=(x,r*32+7,x+(20 if r==0 else 12),r*32+20); d.rectangle(q,fill='#2B3A44'); (i*7+r*3)%4<2 and f.rectangle(q,fill='#F0C070')
    koy('camlik',pas(np.asarray(im).astype(np.float32)/255,.35),np.asarray(e)/255*.9)
    for ad,c in(('koyu','#2E3032'),('beyaz','#E9E6DD'),('kirmizi','#A8392C'),('sari','#D79A2E'),('kaporta','#6E7F6A')): w,h=B(ad); koy(ad,pas(np.ones((h,w,3),np.float32)*hx(c)*(.86+.2*bul(w,h,8))[...,None],.25))
    def kont(w,h,cw,ch):
        im=Image.new('RGB',(w,h),'#333'); d=ImageDraw.Draw(im); RE=['#A33A2B','#2F5F8A','#C77B2A','#3E7A55','#8B8F92','#D8D3C6','#6B3A5A','#1F3E5C','#B8A23A','#A33A2B','#7A4A34']
        for y in range(0,h,ch):
            for x in range(0,w,cw):
                c=hx(R.choice(RE))*R.uniform(.8,1.08); q=lambda k:tuple(int(v*255) for v in np.clip(c*k,0,1)); d.rectangle((x,y,x+cw-1,y+ch-1),fill=q(1)); [d.line((i,y+2,i,y+ch-2),fill=q(.80)) for i in range(x+2,x+cw-1,4)]; d.rectangle((x,y,x+cw-1,y+ch-1),outline=q(.5)); d.line((x+1,y+1,x+cw-2,y+1),fill=q(1.25))
                if cw>40 and R.random()<.4: d.rectangle((x+cw*.3,y+ch*.3,x+cw*.62,y+ch*.62),fill=q(1.5) if c.mean()<.5 else q(.6))
        return pas(np.asarray(im).astype(np.float32)/255,.4)
    koy('konteyner',kont(*B('konteyner'),80,22)); koy('konteyner_uc',kont(*B('konteyner_uc'),22,22))
    # balıkçı teknesi bordası
    w,h=B('tekne'); a=np.ones((h,w,3),np.float32)*hx('#EEE9DC'); a[:18]=hx('#2C7A86'); a[18:24]=hx('#C9402F'); a[112:]=hx('#8E2F26'); a[106:112]=hx('#2C7A86'); a*=(.88+.17*bul(w,h,(3,40)))[...,None]; a[24:106:14]*=.86; im=Image.fromarray((np.clip(pas(a,.45),0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im)
    from PIL import ImageFont; ttf=[os.path.join(k,f) for k,_,fs in os.walk(KOK+'/Assets/Resources') for f in fs if f.lower().endswith('.ttf')]; F=ImageFont.truetype(ttf[0],40) if ttf else ImageFont.load_default()
    for x in(150,618): d.text((x,50),'RIZKIM',font=F,fill='#23405E',anchor='mm')
    koy('tekne',im); w,h=B('tekne_uc'); a=np.asarray(im).astype(np.float32)[:,330:330+w]/255; koy('tekne_uc',a)
    w,h=B('ahsap'); koy('ahsap',ton(ph('weathered_brown_planks',w,h),'#A5805A',.4,.8))
    w,h=B('teknecam'); im=Image.new('RGB',(w,h),'#F0ECE0'); d=ImageDraw.Draw(im); e=Image.new('RGB',(w,h)); f=ImageDraw.Draw(e)
    for i in range(4): x=10+i*78; d.rectangle((x,26,x+64,86),fill='#2B4450',outline='#7A4A34',width=4); d.polygon([(x+8,80),(x+30,32),(x+44,32),(x+22,80)],fill='#4A6A78'); f.rectangle((x+4,30,x+60,82),fill='#E8B060')
    d.rectangle((0,0,w,12),fill='#2C7A86'); d.rectangle((0,120,w,126),fill='#C9402F'); koy('teknecam',im,np.asarray(e)/255*.7)
    w,h=B('ag'); a=np.ones((h,w,3),np.float32)*hx('#3E6E5E'); a*=(.55+.8*bul(w,h,3))[...,None]; q=N.random((h,w))>.9988; a[nd.binary_dilation(q,iterations=3)]=hx('#D98A2E'); koy('ag',a)
    # tekil ağaçlar (kendi saydamlığıyla) ve deniz köpüğü
    x,yy,w,h=KUT['agac']; a=np.asarray(Image.open(GEC+'agac.png').convert('RGBA')).astype(np.float32)/255; al=a[...,3:]; k2=lambda q:q.reshape(h,2,w,2,-1).mean((1,3)); t,g=k2(a[...,:3]*al),k2(al)[...,0]; t=t/np.maximum(g[...,None],1e-3); ix=nd.distance_transform_edt(g<.5,return_distances=False,return_indices=True); t=t[tuple(ix)]; gr=t@np.array([.3,.59,.11],np.float32); A[yy:yy+h,x:x+w,:3]=np.clip((gr[...,None]+(t-gr[...,None])*1.0)*1.14,0,1)**1.06; A[yy-6:yy+h+6,x-6:x+w+6,3]=0; A[yy+2:yy+h,x+2:x+w-2,3]=np.clip((g-.42)*1.5+.42,0,1)[2:,2:-2]
    J['tek']={}
    for ad,a0,b0 in(('fistik',0,14.2),('servi',14.2,18.6),('agac',18.6,30.4),('erguvan',30.4,38.4)): i,j=int(a0*10),int(b0*10); c=g[:,i:j]>.4; xs=np.where(c.any(0))[0]; ys=np.where(c.any(1))[0]; q0,q1,r0,r1=max(2,i+xs[0]-1),min(w-2,i+xs[-1]+2),max(2,ys[0]-1),min(h-2,ys[-1]+1); J['tek'][ad]=dict(uv=[(x+q0)/W,1-(yy+r1)/W,(x+q1)/W,1-(yy+r0)/W],oran=(q1-q0)/(r1-r0))
    x,yy,w,h=KUT['kopuk']; b=nd.gaussian_filter(N.standard_normal((h,w)).astype(np.float32),(4,1.6)); b=b/b.std(); v=np.linspace(0,1,h)[:,None]; u=np.abs(np.linspace(-1,1,w))[None]; c=b*.55+1.15-v*1.9-np.clip(u-.55,0,1)*3.2; koy('kopuk',np.ones((h,w,3),np.float32)*hx('#EAF3F3')*(.93+.07*bul(w,h,3))[...,None]); A[yy-6:yy+h+6,x-6:x+w+6,3]=0; A[yy:yy+h,x:x+w,3]=np.clip(c*.9+.42,0,1); A[yy+h-2:yy+h,x:x+w,3]=0
    for ad,(x,yy,w,h) in KUT.items(): k=0 if ad=='kopuk' else 8 if yy<1536 else 2; J['kut'][ad]=[(x+k)/W,1-(yy+h-k)/W,(x+w-k)/W,1-(yy+k)/W]
    im=Image.fromarray((np.clip(A,0,1)*255).astype(np.uint8)); im.save(DOK+m_+'.png',optimize=True); Image.fromarray((np.clip(I,0,1)*255).astype(np.uint8)).resize((1024,1024),Image.BOX).save(DOK+m_+'_isima.png',optimize=True)
    q=Image.new('RGB',(32,32)); d=ImageDraw.Draw(q); [d.rectangle((i%2*16,i//2*16,i%2*16+15,i//2*16+15),fill=c) for i,c in enumerate(('#FFE2A8','#FF3B30','#5B7CFF','#FFFFFF'))]; q.save(DOK+'seh_kopru_isik_isima.png'); Image.new('RGB',(32,32),'#8B96A0').save(DOK+'seh_kopru_isik.png'); J['isik']=dict(sicak=[.25,.75],kirmizi=[.75,.75],mavi=[.25,.25],beyaz=[.75,.25]); json.dump(J,open(AJ,'w')); print('atlas',[os.path.getsize(DOK+f)//1024 for f in(m_+'.png',m_+'_isima.png')],'KB',{k:len(v['kes']) for k,v in J['serit'].items()})

# ================================================================= model
N3=lambda a:np.asarray(a,float)/max(1e-9,np.linalg.norm(a))
def hazirla():
    global mh,Orgu,J,KU
    sys.path.insert(0,BU); import mahalle as mh; J=json.load(open(AJ)); KU=J['kut']
    class Orgu(mh.Orgu):
        """köşe normali de tutar (perdeler her saatte dengeli ışık alsın)"""
        def __init__(s,ad): super().__init__(ad); s.nr={}
        def yuz(s,P,U,C,mat=m_,n=None,nr=None):
            if nr is not None: s.nr[len(s.f)]=nr
            super().yuz(P,U,C,mat,n)
        def nesne(s):
            o=super().nesne(); me=o.data; q=[]
            for p in me.polygons: v=s.nr.get(p.index); v=(-v[0],-v[2],v[1]) if v is not None else tuple(p.normal); q+=[v]*len(p.vertices)
            me.normals_split_custom_set(q); return o
        # ---- katı cisimler (Unity düzeni). kut: atlas hücresi, m: hücrenin karşıladığı metre
        def kuv(s,kut,u,v): b=KU[kut]; return(b[0]+(b[2]-b[0])*u,b[1]+(b[3]-b[1])*v)
        def kutu(s,P,ex,ey,ez,w,h,d,kut,olc=16.,yuz={},at='',ton=1.):
            """P taban merkezi; ex,ey,ez eksenler; w,h,d ölçü. yuz: {'+z':(kut,(u0,v0,u1,v1))}"""
            P,ex,ey,ez=[np.asarray(a,float) for a in(P,ex,ey,ez)]; X=ex*w/2;Y=ey*h;Z=ez*d/2
            for a,(n,p,q,r,ew,eh) in {'+z':(ez,P-X+Z,2*X,Y,w,h),'-z':(-ez,P+X-Z,-2*X,Y,w,h),'+x':(ex,P+X+Z,-2*Z,Y,d,h),'-x':(-ex,P-X-Z,2*Z,Y,d,h),'+y':(ey,P-X+Y+Z,2*X,-2*Z,w,d),'-y':(-ey,P-X-Z,2*X,2*Z,w,d)}.items():
                if a in at.split(): continue
                k,u=yuz.get(a,(kut,None)); u=u or(0,0,min(1,ew/olc),min(1,eh/olc)); s.yuz([p,p+q,p+q+r,p+r],[s.kuv(k,u[0],u[1]),s.kuv(k,u[2],u[1]),s.kuv(k,u[2],u[3]),s.kuv(k,u[0],u[3])],np.ones(3)*ton*(.86 if a=='-y' else 1),n=n)
        def torna(s,P,PR,n,kut,tekrar=1,ton=1.,faz=0.,ks=None):
            """PR [(r,h)], düşey dönel; kut resmi çevreye 'tekrar' kez, yükseklik boyunca bir kez"""
            h0,h1=PR[0][1],PR[-1][1]
            for i in range(n):
                a0,a1=[2*math.pi*(i+e+faz)/n for e in(0,1)]; u0=(i*tekrar/n)%1; u1=u0+tekrar/n; u1=min(1,u1)
                for (r0,y0),(r1,y1) in zip(PR,PR[1:]):
                    if r0<.02 and r1<.02: continue
                    q=[(r*math.sin(a),y,r*math.cos(a)) for r,y,a in((r0,y0,a0),(r0,y0,a1),(r1,y1,a1),(r1,y1,a0))]; f=lambda y:(y-h0)/max(.01,h1-h0); U=[s.kuv(kut,u0,f(y0)),s.kuv(kut,u1,f(y0)),s.kuv(kut,u1,f(y1)),s.kuv(kut,u0,f(y1))]
                    if r1<.02: q,U=q[:3],U[:3]
                    elif r0<.02: q,U=q[1:],U[1:]
                    am=(a0+a1)/2; dy=y1-y0; dr=r0-r1; n_=(math.sin(am)*abs(dy)+1e-6*math.sin(am),dr if dy>=0 else -dr,math.cos(am)*abs(dy)+1e-6*math.cos(am))
                    if abs(dy)<1e-6: n_=(0,1 if r1<r0 else -1,0)
                    s.yuz([np.asarray(P)+x for x in q],U,np.ones(3)*ton,n=n_)
        def cubuk(s,a,b,r,kut,n=3,ton=1.):
            a,b=np.asarray(a,float),np.asarray(b,float); t=N3(b-a); y=np.array([0,1.,0]) if abs(t[1])<.9 else np.array([1.,0,0]); u=N3(np.cross(t,y)); w=np.cross(u,t)
            for i in range(n):
                p,q=[u*math.cos(x)*r+w*math.sin(x)*r for x in(2*math.pi*i/n+.5,2*math.pi*(i+1)/n+.5)]; s.yuz([a+p,a+q,b+q,b+p],[s.kuv(kut,.1,.1),s.kuv(kut,.2,.1),s.kuv(kut,.2,.8),s.kuv(kut,.1,.8)],np.ones(3)*ton,n=p+q)
        def levha(s,P,kut,u=(0,0,1,1),ton=1.,n=None): s.yuz(P,[s.kuv(kut,u[0],u[1]),s.kuv(kut,u[2],u[1]),s.kuv(kut,u[2],u[3]),s.kuv(kut,u[0],u[3])][:len(P)],np.ones(3)*ton,n=n)
def disari(yol,OR):
    import bpy
    ob=[o.nesne() for o in OR]; bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ob]; bpy.context.view_layer.objects.active=ob[0]
    bpy.ops.export_scene.fbx(filepath=KOK+'/Assets/Models/'+yol+'.fbx',use_selection=True,apply_scale_options='FBX_SCALE_ALL',axis_forward='-Z',axis_up='Y',bake_space_transform=True,use_mesh_modifiers=True,add_leaf_bones=False,bake_anim=False,path_mode='STRIP',mesh_smooth_type='OFF',colors_type='SRGB'); P=np.array([v for o in OR for v in o.v]); lo,hi=P.min(0),P.max(0); print('UCGEN',yol,[o.ucgen() for o in OR],'x',(-hi[0]).round(1),(-lo[0]).round(1),'y',lo[2].round(1),hi[2].round(1),'z',(-hi[1]).round(1),(-lo[1]).round(1),flush=True); [bpy.data.objects.remove(o) for o in ob]; return sum(o.ucgen() for o in OR)
def egri(P,ad=8.):
    from scipy.interpolate import splprep,splev
    P=np.array(P,float); t,_=splprep(P.T,s=0,k=3); q=np.stack(splev(np.linspace(0,1,3000),t),1); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n=int(s[-1]/ad); S=np.linspace(0,s[-1],n+1); return np.stack([np.interp(S,s,q[:,0]),np.interp(S,s,q[:,1])],1),S
YAKA=[(-70,735),(50,700),(160,622),(226,520),(254,410),(296,332),(362,262),(418,186),(452,96),(458,-10),(462,-120),(436,-240),(392,-350),(318,-450),(214,-520),(90,-560)]        # karşı yaka su çizgisi (K'den G'ye)
BATI=[(-70,234),(-86,264),(-97,300),(-98,345),(-80,410),(-54,480),(-48,560),(-90,660)]                                                      # köprünün bizim taraftaki burnu
KA=np.array([-84.,308.]); KB=np.array([247.,404.])
def yaka(o,C,ic,sira,yuk,tur,R,ara=20.):
    """C: kıyı eğrisi, ic: kara yönü işareti. sira: [(uzaklık,taban)]; yuk(s): tepe çarpanı; tur(k,s): şerit adı"""
    P,S=C; T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; NN=np.stack([T[:,1],-T[:,0]],1)*ic; n0=len(P)
    at=lambda s,d:np.array([np.interp(s,S,P[:,k]+NN[:,k]*d) for k in(0,1)]); yon=lambda s:N3([np.interp(s,S,-NN[:,0]),np.interp(s,S,-NN[:,1])]); L=S[-1]; h_=lambda k,s:sira[k][1]*yuk(s)
    for k in range(len(sira)):                                                 # yamaç: sıralar arası orman zemin
        d0=sira[k][0];
        if k+1<len(sira):
            X=np.linspace(0,L,int(L/34)+1)
            for a,b in zip(X,X[1:]):
                q=[(at(a,d0+.5),h_(k,a)+1.),(at(b,d0+.5),h_(k,b)+1.),(at(b,sira[k+1][0]+.6),h_(k+1,b)+1.),(at(a,sira[k+1][0]+.6),h_(k+1,a)+1.)]; v=yon((a+b)/2); u=(a/90)%1; u=min(u,1-34/90.) if u+34/90.>1 else u; o.levha([(p[0],y,p[1]) for p,y in q],'orman',(u,.1*k,u+34/90.,.1*k+.25),.80,n=(v[0]*.3,1,v[1]*.3))
    for k,(d,_) in enumerate(sira):
        s=-3.; ilk=True
        while s<L-1:
            ad=tur(k,max(0,s)); e=s
            while e<L and tur(k,max(0,e))==ad: e+=6.                              # aynı türün süresi
            if ad is None: s=e; continue
            q=J['serit'][ad]; ks=q['kes'] or [0.]; u=R.choice(ks); uz=(e-s+4)/409.6; bit=u+uz; bit=min((k_+t for k_ in ks for t in range(0,6) if k_+t>u+12/409.6),key=lambda x:abs(x-bit)); e=s+(bit-u)*409.6
            if e>L: e=L; bit=u+(e-s)/409.6
            n=max(1,round((e-s)/ara)); X=np.linspace(s,e,n+1); U=np.linspace(u,bit,n+1); dd=d+R.uniform(0,2.2)
            for i in range(n):
                a,b=X[i],X[i+1]; pa,pb=at(a,dd),at(b,dd); ya,yb=h_(k,a),h_(k,b); v=yon((a+b)/2); w=(.86+.14*math.sin(a*.021+k*1.9))*(1-.02*k)
                    # resim soldan sağa: suyun üstünden bakınca sol uç küçük u
                sag=np.array([v[1],-v[0]])@(pb-pa); u0,u1=(U[i],U[i+1]) if sag<0 else(-U[i],-U[i+1])
                o.yuz([(pa[0],ya+q['h0']-2,pa[1]),(pb[0],yb+q['h0']-2,pb[1]),(pb[0],yb+q['h1']-2,pb[1]),(pa[0],ya+q['h1']-2,pa[1])],[(u0,q['v0']),(u1,q['v0']),(u1,q['v1']),(u0,q['v1'])],np.ones(3)*w,n=(v[0],0,v[1]),nr=N3((v[0]*.75,.72,v[1]*.75)))
            s=e-1.0
    X=np.linspace(0,L,int(L/30)+1)
    for a,b in zip(X,X[1:]): pa,pb=at(a,sira[0][0]-.4),at(b,sira[0][0]-.4); v=yon((a+b)/2); o.levha([(pa[0],-1.2,pa[1]),(pb[0],-1.2,pb[1]),(pb[0],1.3,pb[1]),(pa[0],1.3,pa[1])],'tas',(0,0,1,.12),.62,n=(v[0],0,v[1]))
    return at,yon,h_
def minare(o,P,h,r=1.5):
    o.torna(P,[(r*1.25,0),(r*1.25,h*.10),(r,h*.13),(r*.92,h*.60)],6,'duz',2,.98); o.torna(P,[(r*.95,h*.60),(r*1.55,h*.635),(r*1.55,h*.665),(r*.8,h*.665),(r*.75,h*.80)],6,'duz',2,1.0); o.torna(P,[(r*1.0,h*.80),(0,h*1.0)],6,'kursun',1,.80)
def cami(o,p,y,yon,s,nm,hm=44):
    ez=np.array([yon[0],0,yon[1]]); ex=np.array([ez[2],0,-ez[0]]); ey=np.array([0,1.,0]); P=np.array([p[0],y,p[1]]); f={k:('cami',(0,.02,1,.98)) for k in('+z','-z','+x','-x')}
    o.kutu(P,ex,ey,ez,30*s,12*s,30*s,'duz',yuz=f,at='-y',ton=.97); o.kutu(P+ey*12*s,ex,ey,ez,21*s,4*s,21*s,'duz',yuz={k:('cami',(0,.7,1,.98)) for k in f},at='-y'); o.torna(P+ey*16*s,[(9.6*s,0),(9.6*s,2.2*s)],12,'cami',2,.95); o.torna(P+ey*18.2*s,[(9.9*s,0),(9.2*s,3.4*s),(7*s,6.6*s),(3.7*s,8.6*s),(0,9.3*s)],12,'kursun',2,1.0); o.cubuk(P+ey*27.4*s,P+ey*30.5*s,.25*s,'sari',3)
    for a in(ex,-ex,ez,-ez): o.torna(P+a*10.5*s+ey*11.8*s,[(7.2*s,0),(6*s,3.1*s),(3.2*s,5*s),(0,5.6*s)],8,'kursun',1,.95)
    for a in(-1,1):
        for b in(-1,1): o.torna(P+ex*a*12*s+ez*b*12*s+ey*12*s,[(2.9*s,0),(2.2*s,1.7*s),(0,2.7*s)],6,'kursun',1,.9)
    for a,b in((-1,-1),(1,1),(1,-1),(-1,1))[:nm]: minare(o,P+ex*a*16.5*s+ez*b*16.5*s,hm*s,1.45*s)
def karsi():
    R=random.Random(12); o=Orgu('ufuk_karsi'); C=egri(YAKA,6.); L=C[1][-1]; sk=lambda q:float(C[1][np.argmin(np.hypot(*(C[0]-np.array(q)).T))]); g=[R.uniform(-1,1) for _ in range(40)]; gz=lambda s,b:float(np.interp(s/b,range(40),g))
    kop=sk(KB); tepe=[(0,.8),(kop-160,.7),(kop,.95),(kop+75,1.12),(kop+190,.80),(kop+330,1.18),(kop+450,.92),(kop+600,1.12),(kop+780,.9),(L,.8)]; yuk=lambda s:float(np.interp(s,*zip(*tepe)))*(1+.07*gz(s,46))
    def tur(k,s):
        d=s-kop; ye=abs(d)<44 or 250<d<312 or 535<d<580                         # koruluk dilimleri
        z=gz(s+k*97,75)
        if k==0: return 'koru1' if abs(d)<20 or 252<d<300 else 'yali'
        if k==1: return 'koru1' if ye else 'ev1' if z>-.1 else 'ev2'
        if k==2: return 'koru2' if ye else 'ev2' if z>-.1 else 'ev1'
        if k==3: return 'koru1' if ye or z<-.75 else 'ev1' if z<-.2 else 'ev3' if z<.35 else 'ev2'
        if k==4: return 'koru1' if ye or z<-.7 else 'ev2' if z<.2 else 'ev1'
        if k==5: return 'koru2' if ye or z<-.45 else 'ev3' if z<.3 else 'ev2'
        return 'koru2' if ye else 'sirt'
    at,yon,h_=yaka(o,C,YON(C),[(0,0),(12,8.5),(25,17.5),(39,27),(54,36.5),(71,45.5),(90,53)],yuk,tur,R)
    u0=o.ucgen()
    s=kop+58; cami(o,at(s,9),1.2,yon(s),.52,2,46)                                  # su kenarı camisi
    s=kop+262; cami(o,at(s,82),h_(6,s)+3,yon(s),1.02,4,46)                           # sırttaki büyük cami
    s=kop+505; cami(o,at(s,62),h_(4,s)+3,yon(s),.62,1,50)
    # hisar: iki burç ve aralarında tırmanan sur
    def burc(P,r,h): o.torna(P,[(r*1.06,-4),(r,h),(r*1.1,h+.2),(r*1.1,h+2)],10,'tas',2,.92); o.torna(P,[(r*1.02,h+2),(0,h+2+r*1.25)],10,'kursun',1,.8)
    s=kop+276; b=[]
    for ds,d,k,r,h in((-22,6,0,5.2,21),(4,44,3,6.2,24),(26,7,0,4.6,18)): p=at(s+ds,d); y=max(1,h_(k,s+ds)); P=np.array([p[0],y,p[1]]); burc(P,r,h); b.append(P)
    for p,q in((b[0],b[1]),(b[1],b[2]),(b[0],b[2])):
        n=6; v=yon(s)
        for i in range(n):
            a,c=p+(q-p)*i/n,p+(q-p)*(i+1)/n; y0=max(a[1],c[1]); a=a.copy();c=c.copy()
            for z,hh in((0,8.5),(1,0)):
                if z==0: o.levha([(a[0],y0-9,a[2]),(c[0],y0-9,c[2]),(c[0],y0+hh,c[2]),(a[0],y0+hh,a[2])],'tas',(0,0,.5,.55),.86,n=(v[0],0,v[1]))
                else:
                    for w in(.1,.6): e,f=a+(c-a)*w,a+(c-a)*(w+.3); o.levha([(e[0],y0+8.5,e[2]),(f[0],y0+8.5,f[2]),(f[0],y0+10,f[2]),(e[0],y0+10,e[2])],'tas',(0,.6,.2,.7),.9,n=(v[0],0,v[1]))
    s=kop+178; p=at(s,99); P=np.array([p[0],h_(6,s)+4,p[1]]); o.torna(P,[(3.4,0),(1.7,14),(1.5,44)],8,'beton',1,1.05); o.torna(P,[(1.5,44),(5.2,47),(5.6,50.5),(3.6,53),(1.2,54)],8,'camlik',2,1.); o.torna(P,[(.9,54),(.7,66)],5,'kirmizi'); o.torna(P,[(.45,66),(.3,78)],4,'beyaz')      # sırttaki verici kulesi
    s=kop+26; p=at(s,78); P=np.array([p[0],h_(5,s)+6,p[1]]); o.cubuk(P,P+[0,43,0],.5,'koyu',4); v=yon(s); r=np.array([v[1],0,-v[0]]); Q=[]                                               # tepedeki bayrak
    for i in range(6): w=i/5*24; e=np.array([v[0],0,v[1]])*math.sin(i*1.35)*1.5; Q.append((P+[0,41.5-i*.35,0]+r*-w+e,P+[0,25.5-i*.35,0]+r*-w+e))
    for i in range(5): (a1,a0),(b1,b0)=Q[i],Q[i+1]; o.yuz([a0,b0,b1,a1],[o.kuv('bayrak',i/5,0),o.kuv('bayrak',(i+1)/5,0),o.kuv('bayrak',(i+1)/5,1),o.kuv('bayrak',i/5,1)],np.ones(3),n=(v[0],0,v[1]),nr=N3((v[0]*.7,.7,v[1]*.7)))
    u1=o.ucgen(); print('karşı perdeler',u0,'yapılar',u1-u0)
    # bizim yakadaki burun
    C=egri(BATI,6.); L2=C[1][-1]; YK=[0,40,90,200,L2]; YH=[.25,.7,1.05,1.,.8]; at,yon,h_=yaka(o,C,YON(C,(100,300)),[(0,0),(12,7),(26,15),(44,24)],lambda s:float(np.interp(s,YK,YH)),lambda k,s:(None if s<118 and k<3 else ('koru1','koru2','koru1','koru2')[k]) if s<124 or k>2 else ('yali','ev1','ev2')[k],random.Random(5))
    for k in range(3):                                                          # burnun haritaya bakan ucu: altı görünmesin
        a,b=[at(0,(0.5,12.5,26.6,44.6)[j]) for j in(k,k+1)]; ya,yb=h_(k,0)+1.05,h_(k+1,0)+1.05; o.levha([(a[0],-4,a[1]),(b[0],-4,b[1]),(b[0],yb,b[1]),(a[0],ya,a[1])],'orman',(.3*k,.5,.3*k+.3,.9),.8,n=(0,.3,-1),)
    # haritanın ucundan yakın görülen koru: perde yerine tek tek ağaç. Burnun kuzey ucu ağaçla yumuşar.
    R=random.Random(8); D=[0,12,26,44]; T=(['fistik']*4+['agac']*5+['servi']*2+['erguvan']); n0=o.ucgen()
    def dik(s0,s1,d0,d1,adim,bak,hk=1.):
        s=s0
        while s<s1:
            d=d0+R.uniform(0,3)
            while d<d1:
                a,b=s+R.uniform(-.4,.4)*adim,d+R.uniform(-.3,.3)*adim; b=max(2.2,b); t=R.choice(T); y=float(np.interp(b,D,[h_(k,max(0,min(L2,a))) for k in range(4)])); h=dict(fistik=(11,15),agac=(8,12.5),servi=(10,15),erguvan=(5,7))[t]; dikili(o,at(max(0,min(L2,a)),b)+(yon(L2)[::-1]*np.array([1,-1])*(a-L2) if a>L2 else 0),y+.4,R.uniform(*h)*hk,t,bak,R,R.uniform(.82,1.08)); d+=adim*R.uniform(.8,1.25)
            s+=adim
    dik(3,122,2.5,43,5.2,(0,120)); dik(L2-46,L2,2.5,44,8.,(100,120),.95); print('ağaç levhaları',o.ucgen()-n0)
    return disari('Sehir/ufuk_karsi',[o])
def dikili(o,p,y,h,tur,bak,R,ton=1.):
    """tek ağaç levhası: p taban, h boy, bak: yüzünü döndüğü nokta"""
    q=J['tek'][tur]; v=N3(np.asarray(bak,float)-p); r=np.array([v[1],-v[0]])*h*q['oran']/2; b=q['uv']; u0,u1=(b[0],b[2]) if R.random()<.5 else(b[2],b[0]); a,c=p-r,p+r; o.yuz([(a[0],y,a[1]),(c[0],y,c[1]),(c[0],y+h,c[1]),(a[0],y+h,a[1])],[(u0,b[1]),(u1,b[1]),(u1,b[3]),(u0,b[3])],np.ones(3)*ton,n=(v[0],0,v[1]),nr=N3((v[0]*.75,.72,v[1]*.75)))
def YON(C,su=(200,150)):
    """kara tarafının işareti: su noktasından uzağa"""
    P=C[0]; i=len(P)//2; t=P[i+1]-P[i-1]; n=np.array([t[1],-t[0]]); return -1. if n@(np.array(su)-P[i])>0 else 1.
def kopru():
    o=Orgu('ufuk_kopru'); I=Orgu('Isik'); mi='seh_kopru_isik'; d=KB-KA; L=np.linalg.norm(d); t=d/L; n=np.array([t[1],-t[0]]); ey=np.array([0,1.,0]); ex=np.array([t[0],0,t[1]]); ez=np.array([n[0],0,n[1]]); B=np.array([KA[0],0,KA[1]]); TB,TH,g=32.,84.,8.6; p=lambda s,y,z:B+ex*s+ey*y+ez*z
    # kuleler: hafif içe eğik çift ayak, üç kiriş
    for s in(0,L):
        for z in(-1,1):
            K=[(-3,4.6,5.6),(7,4.6,5.6),(7.01,3.5,4.6),(TB,3.2,4.2),(TH,2.5,3.2)]
            for (y0,w0,d0),(y1,w1,d1) in zip(K,K[1:]):
                kk='beton' if y1<=7.01 else 'celik'; zz=lambda y:z*(g+1.9*(1-y/TH)); c0=[p(s+a*d0/2,y0,zz(y0)+b*w0/2) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; c1=[p(s+a*d1/2,y1,zz(y1)+b*w1/2) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))]; m=p(s,(y0+y1)/2,zz((y0+y1)/2))
                for i in range(4): j=(i+1)%4; q=(c0[i]+c0[j]+c1[i]+c1[j])/4-m; q=q if y1-y0>.1 else ey; o.levha([c0[i],c0[j],c1[j],c1[i]],kk,(0,0,.32,min(1,(y1-y0)/38)),(1.06,.93)[i%2],n=q)
            o.kutu(p(s,TH,z*g),ex,ey,ez,4.4,1.9,3.6,'celik',ton=.95)                    # semer
        for y,h in((TB-5.2,3.4),(TB+24,3.6),(TH-6.5,5.2)): o.kutu(p(s,y,0),ex,ey,ez,2.6,h,2*g+(1.4 if y>60 else 2.),'celik',ton=.97)
        o.kutu(p(s,-1.5,0),ex,ey,ez,12,4.6,30,'beton',at='-y',ton=.95)
    # tabliye: ince kanat kesitli kutu, orta açıklık hafif bombeli, iki yanda karaya uzanır
    X=np.r_[np.linspace(-78,0,5)[:-1],np.linspace(0,L,17),np.linspace(L,L+78,5)[1:]]; ky=lambda s:TB+3.2*(1-((s-L/2)/(L/2))**2) if 0<=s<=L else TB-(.055*(-s if s<0 else s-L)); KS=[(-g+.4,1.5),(g-.4,1.5),(g+.9,.35),(g-2.6,-1.5),(-g+2.6,-1.5),(-g-.9,.35)]
    for a,b in zip(X,X[1:]):
        for i in range(6):
            (z0,y0),(z1,y1)=KS[i],KS[(i+1)%6]; q=[p(a,ky(a)+y0,z0),p(b,ky(b)+y0,z0),p(b,ky(b)+y1,z1),p(a,ky(a)+y1,z1)]; o.levha(q,'koyu' if i==0 else 'celik',(0,0,.6,.10),(1.1,1.12,1.0,.72,1.0,1.12)[i],n=p((a+b)/2,(y0+y1)/2-0.0,(z0+z1)/2)-p((a+b)/2,0,0))
        for z in(-1,1): o.levha([p(a,ky(a)+1.5,z*(g-.3)),p(b,ky(b)+1.5,z*(g-.3)),p(b,ky(b)+2.6,z*(g-.3)),p(a,ky(a)+2.6,z*(g-.3))],'celik',(0,.02,1,.10),.80,n=ez*z)   # korkuluk
    # ana halat ve askılar
    dip=ky(L/2)+4.2; hal=lambda s:dip+(TH+1.6-dip)*((s-L/2)/(L/2))**2; Y=np.linspace(0,L,23)
    for z in(-1,1):
        for a,b in zip(Y,Y[1:]): o.cubuk(p(a,hal(a),z*g),p(b,hal(b),z*g),.62,'celik',4,.98)
        for s0,s1 in((0,-78),(L,L+78)): o.cubuk(p(s0,TH+1.6,z*g),p(s1,ky(s1)+1,z*g),.62,'celik',4,.98)
        for s in np.arange(1,28)*L/28:
            a=ky(s)+1.5; b=hal(s); w=ex*.17; q=[p(s,a,z*g)-w,p(s,a,z*g)+w,p(s,b,z*g)+w,p(s,b,z*g)-w]; o.levha(q,'celik',(.1,.1,.2,.8),.88,n=ez*z,)
    for s in(-39,-70,L+39,L+70):
        for z in(-1,1): o.kutu(p(s,-4,z*5),ex,ey,ez,2.4,ky(s)+2.6,2.4,'beton')
    # ışıklar
    def lamba(q,r,c): u=J['isik'][c]; V=[q+ey*r,q+ex*r,q-ey*r,q-ex*r]; [I.yuz([V[0],V[1],V[2],V[3]],[u]*4,np.ones(3),mi,n=ez*z) for z in(-1,1)]
    for z in(-1,1):
        for i,s in enumerate(np.linspace(0,L,33)[1:-1]): lamba(p(s,hal(s)+.9,z*(g+.05)),.54,'mavi' if i%2 else 'beyaz')
        for s in np.linspace(-60,L+60,20): lamba(p(s,ky(s)+4.6,z*(g-.8)),.42,'sicak'); o.levha([p(s-.13,ky(s)+1.4,z*(g-.8)),p(s+.13,ky(s)+1.4,z*(g-.8)),p(s+.13,ky(s)+4.4,z*(g-.8)),p(s-.13,ky(s)+4.4,z*(g-.8))],'koyu',(.1,.1,.2,.8),n=ez*z)
        for s in(0,L):
            for y in np.linspace(TB+6,TH-9,6): lamba(p(s,y,z*(g+2.9)),.54,'beyaz')
    for s in(0,L): [lamba(p(s,TH+3.6,z*g),.75,'kirmizi') for z in(-1,1)]
    return disari('Sehir/ufuk_kopru',[o,I])
ADA=np.array([226.,168.])
def kule():
    """kayalık üstünde fener kulesi: sekizgen taş gövde, ahşap balkon, kiremit külah; yanında bekçi evi"""
    o=Orgu('ufuk_kule'); R=random.Random(4); P=np.array([ADA[0],0,ADA[1]]); a=math.atan2(110-ADA[0],50-ADA[1]); ez=np.array([math.sin(a),0,math.cos(a)]); ex=np.array([ez[2],0,-ez[0]]); ey=np.array([0,1.,0]); n=14; r=lambda i,k:k*(13.5+2.6*math.sin(i*2.1)+1.4*math.sin(i*4.7))
    q=lambda i,k,y:P+(ex*math.cos(2*math.pi*i/n)*1.35+ez*math.sin(2*math.pi*i/n))*r(i%n,k)*1.0+ey*y
    for i in range(n):                                                          # kaya eteği ve rıhtım
        j=i+1; m=q(i+.5,1,0)-P; o.levha([q(i,1.12,-1.2),q(j,1.12,-1.2),q(j,.98,1.1),q(i,.98,1.1)],'tas',(i%4*.25,0,i%4*.25+.25,.25),.55,n=m+ey*8); o.levha([q(i,.90,1.1),q(j,.90,1.1),q(j,.88,2.9),q(i,.88,2.9)],'tas',(i%4*.25,.3,i%4*.25+.25,.5),.95,n=m); o.levha([q(i,.98,1.1),q(j,.98,1.1),q(j,.90,1.1),q(i,.90,1.1)],'tas',(0,0,.2,.05),.7,n=ey); o.levha([q(i,.88,2.9),q(j,.88,2.9),P+ey*2.95],'tas',(0,.5,.3,.7),.95,n=ey)
        if i%7!=3: o.levha([q(i,.87,2.9),q(j,.87,2.9),q(j,.87,3.8),q(i,.87,3.8)],'duz',(0,0,.5,.1),.92,n=m)
    def ev(c,w,h,d,ch,yz): 
        o.kutu(c,ex,ey,ez,w,h,d,'duz',yuz=yz,at='-y +y',ton=1.03); s=.6; A,B_,C_,D=[c+ex*x*(w/2+s)+ez*z*(d/2+s)+ey*h for x,z in((-1,1),(1,1),(1,-1),(-1,-1))]; k=min(w,d)/2; E,F=c-ex*(w/2-k)+ey*(h+ch),c+ex*(w/2-k)+ey*(h+ch); o.levha([A,B_,F,E],'kiremit',(0,0,1,.8),n=ez+ey); o.levha([C_,D,E,F],'kiremit',(0,0,1,.8),.95,n=-ez+ey); o.levha([B_,C_,F],'kiremit',(0,0,.7,.8),.98,n=ex+ey); o.levha([D,A,E],'kiremit',(0,0,.7,.8),.98,n=-ex+ey); o.levha([A,B_,C_,D],'ahsap',(0,0,.5,.3),.6,n=-ey)
    f=lambda u0,u1:('fener',(u0,.02,u1,.98)); ev(P-ex*7.2-ez*.5+ey*2.9,9.6,6.2,8.4,2.7,{'+z':f(0,.5),'-z':f(.25,.75),'-x':f(.5,.875),'+x':f(0,.375)}); ev(P+ex*8.6+ez*1+ey*2.9,5.6,3.6,5.8,1.9,{'+z':f(.0,.25),'-z':f(.5,.75),'+x':f(.25,.5),'-x':f(.25,.5)})
    K=P+ex*1.6+ey*2.9; o.torna(K,[(4.7,0),(4.5,1.2),(4.1,1.4),(3.65,14.6)],8,'fener',1,1.04,.5); o.torna(K,[(3.65,14.6),(4.9,15.5),(4.9,15.8)],8,'ahsap',2,.75,.5); o.torna(K,[(4.9,15.8),(3.0,15.8)],8,'ahsap',2,.9,.5); o.torna(K,[(4.75,15.8),(4.75,16.9)],8,'beyaz',2,.85,.5); o.torna(K,[(2.9,15.8),(2.8,19.2)],8,'teknecam',2,1.,.5); o.torna(K,[(4.0,19.0),(2.2,21.6),(.5,26.2),(0,26.6)],8,'kiremit',1,1.02,.5); o.torna(K,[(2.8,19.2),(4.0,19.0)],8,'ahsap',1,.5,.5); o.cubuk(K+ey*26.4,K+ey*33,.12,'beyaz',4)
    for i in range(3): b=lambda i:-ex*(i*.9)+ez*.2*math.sin(i*1.6); y=-.12*i; o.yuz([K+b(i)+ey*(30.9+y),K+b(i+1)+ey*(30.8+y),K+b(i+1)+ey*(32.6+y),K+b(i)+ey*(32.7+y)],[o.kuv('bayrak',i/3,0),o.kuv('bayrak',(i+1)/3,0),o.kuv('bayrak',(i+1)/3,1),o.kuv('bayrak',i/3,1)],np.ones(3),n=ez,nr=N3(ez+ey))
    o.kutu(P+ez*15.5+ex*5,ex,ey,ez,3.0,1.5,8.5,'ahsap',4.,at='-y')                                       # iskele
    for x in(-1.2,1.2): o.cubuk(P+ez*19.2+ex*(5+x)-ey,P+ez*19.2+ex*(5+x)+ey*2.6,.16,'ahsap',4,.7)
    return disari('Sehir/ufuk_kule',[o])
def govde(o,L,B_,H,su,kut,bas,ks,taban=.55,kic=.8,dal=1.6):
    """gemi teknesi: +z baş. L boy, B_ genişlik, H bordo; ks: kesit sayısı. su: su çekimi (altta)"""
    Z=np.linspace(-L/2,L/2,ks); hal=[]
    for z in Z:
        t=(z+L/2)/L; w=B_/2*(kic+(1-kic)*min(1,t/.18))*(1-max(0,(t-bas)/(1-bas))**2.1); w=max(w,.03); y=H+dal*max(0,(t-.72)/.28)**2+.3*dal*max(0,(.10-t)/.1); f=max(0,(t-bas)/(1-bas)); hal.append((z,w,y,w*(taban+(1-taban)*(1-f)*.8),z-f*L*.045))
    for a,b in zip(hal,hal[1:]):
        for s in(-1,1): u0,u1=[(q[0]+L/2)/L for q in(a,b)]; u0,u1=(u0,u1) if s>0 else(1-u0,1-u1); (u0,u1)=[(.5+s*(.5-t)*.4 if t<.5 else .5+s*(t-.5)) for t in[(q[0]+L/2)/L for q in(a,b)]] if kut=='tekne' else(u0,u1)       # ad yalnız başta görünsün
        o.levha([(s*a[3],-su,a[4]),(s*b[3],-su,b[4]),(s*b[1],b[2],b[0]),(s*a[1],a[2],a[0])],kut,(u0,.02,u1,.98),n=(s,-.2,(a[1]-b[1])/(b[0]-a[0])))
        o.levha([(-a[1],a[2]-.9*(H>3),a[0]),(-b[1],b[2]-.9*(H>3),b[0]),(b[1],b[2]-.9*(H>3),b[0]),(a[1],a[2]-.9*(H>3),a[0])],'kaporta' if H>3 else 'ahsap',(0,0,.4,.4),.8,n=(0,1,0))
        if H>3: [o.levha([(s*(a[1]-.05),a[2]-.9,a[0]),(s*(b[1]-.05),b[2]-.9,b[0]),(s*(b[1]-.05),b[2],b[0]),(s*(a[1]-.05),a[2],a[0])],'beyaz',ton=.7,n=(-s,0,0)) for s in(-1,1)]
    a=hal[0]; o.levha([(-a[3],-su,a[4]),(a[3],-su,a[4]),(a[1],a[2],a[0]),(-a[1],a[2],a[0])],kut,(.4,.02,.5,.98),.9,n=(0,0,-1)); return hal
def gemi():
    """orta boy konteyner gemisi, 108 m; orijin su hattı, baş +z"""
    o=Orgu('yuk_gemisi'); R=random.Random(9); ex,ey,ez=np.eye(3); govde(o,108,17,6.6,2.6,'govde',.80,13,.62,.84,3.2); Z0=-24
    for i in range(6):                                                        # konteyner bloğu: farklı yükseklik
        z=Z0+i*12.7+3; k=[4,5,5,4,3,2][i]; w=15.2 if i<4 else 12.8 if i==4 else 5.0; u=R.randrange(0,6)/8; v=R.randrange(0,3)/8
        o.kutu((0,5.8,z),ex,ey,ez,w,1.0,12.2,'koyu',at='-y'); 
        o.kutu((0,6.8,z),ex,ey,ez,w,2.6*k,12.2,'konteyner',at='-y',yuz={'+x':('konteyner',(u,v,u+2/16,v+k/8)),'-x':('konteyner',(u+.25,v,u+.25+2/16,v+k/8)),'+z':('konteyner_uc',(0,0,min(1,w/2.5/8),k/8)),'-z':('konteyner_uc',(0,.2,min(1,w/2.5/8),.2+k/8)),'+y':('konteyner',(.1,.1,.35,.6))})
        if i in(1,3): o.kutu((3.6,6.8+2.6*k,z),ex,ey,ez,w/2-.2,2.6,12.2,'konteyner',at='-y',yuz={'+x':('konteyner',(3/16,k/8,5/16,(k+1)/8)),'-x':('konteyner',(.5,k/8,.625,(k+1)/8)),'+z':('konteyner_uc',(0,k/8,.375,(k+1)/8)),'-z':('konteyner_uc',(.5,k/8,.875,(k+1)/8)),'+y':('konteyner',(.5,.1,.62,.6))})
    Y=5.8; c=lambda u0,u1,v0,v1:('camlik',(u0,v0,u1,v1))                                                # yaşam bölümü
    o.kutu((0,Y,-40),ex,ey,ez,13.2,13.4,9.5,'beyaz',at='-y',yuz={'+z':c(0,.6,0,.98),'-z':c(.3,.9,0,.98),'+x':c(0,.4,0,.98),'-x':c(.5,.9,0,.98)}); o.kutu((0,Y+13.4,-39.4),ex,ey,ez,17.0,3.1,6.5,'beyaz',yuz={'+z':c(0,1,.75,1),'-z':c(0,1,.75,1),'+x':c(0,.3,.75,1),'-x':c(0,.3,.75,1)}); o.kutu((0,Y+16.5,-39.4),ex,ey,ez,17.8,.35,7.2,'kirmizi')
    o.kutu((0,Y,-48.5),ex,ey,ez,5.2,15.6,4.6,'kirmizi',at='-y',ton=.95); o.kutu((0,Y+15.6,-48.5),ex,ey,ez,5.4,1.8,4.8,'koyu',at='-y'); [o.cubuk((x,Y+17,-48.5),(x,Y+19,-48.8),.45,'koyu',5) for x in(-1.2,1.2)]
    o.cubuk((0,Y+16.8,-39.4),(0,Y+25,-39.8),.28,'beyaz',4); o.kutu((0,Y+21.5,-39.6),ex,ey,ez,6.4,.3,.4,'beyaz'); o.kutu((0,Y+23.2,-39.4),ex,ey,ez,3.6,.4,.5,'beyaz'); o.cubuk((0,8,47),(0,18.5,47),.25,'sari',4)
    for z in(-17.7,20.4): # güverte vinci
        o.kutu((-5.9,5.8,z),ex,ey,ez,2.0,15.5,1.0,'sari',at='-y'); o.kutu((-5.9,21,z),ex,ey,ez,2.6,2.8,1.2,'sari'); o.cubuk((-5.9,21.5,z),(6.5,25.5,z),.4,'sari',4); o.cubuk((-5.9,23.8,z),(6.5,25.8,z),.10,'koyu',3)
    for s in(-1,1): o.kutu((s*7.3,Y+7.4,-41),ex,ey,ez,1.7,1.6,5.6,'sari')                                     # filika
    # baş dalgası ve dümen suyu (köpük) – ince beyaz levhalar
    for s in(-1,1): o.levha([(s*12.5,.10,8),(s*6.4,.12,8),(s*-.4,.14,50),(s*2.6,.12,49.5)],'kopuk',ton=1.05,n=(0,1,0))
    o.levha([(-9,.10,-104),(9,.10,-104),(7,.12,-51),(-7,.12,-51)],'kopuk',ton=1.,n=(0,1,0)); return disari('Esya/yuk_gemisi',[o])
def tekne():
    """boyalı ahşap balıkçı teknesi, 9 m; orijin su hattı, baş +z"""
    o=Orgu('balikci_teknesi'); ex,ey,ez=np.eye(3); hal=govde(o,9.2,3.0,1.05,.45,'tekne',.52,12,.60,.78,.85)
    for a,b in zip(hal,hal[1:]):                                                 # küpeşte ve iç yüz
        for s in(-1,1): o.levha([(s*(a[1]-.02),a[2],a[0]),(s*(b[1]-.02),b[2],b[0]),(s*(b[1]-.02),b[2]+.30,b[0]),(s*(a[1]-.02),a[2]+.30,a[0])],'tekne',(.3,.80,.4,.98),n=(s,0,0)); o.levha([(s*max(.0,a[1]-.10),a[2],a[0]),(s*max(0,b[1]-.10),b[2],b[0]),(s*max(0,b[1]-.10),b[2]+.30,b[0]),(s*max(0,a[1]-.10),a[2]+.30,a[0])],'beyaz',ton=.85,n=(-s,0,0)); o.levha([(s*(a[1]+.03),a[2]+.30,a[0]),(s*(b[1]+.03),b[2]+.30,b[0]),(s*max(0,b[1]-.13),b[2]+.31,b[0]),(s*max(0,a[1]-.13),a[2]+.31,a[0])],'ahsap',(0,0,.3,.06),.9,n=(0,1,0))
    a=hal[0]; o.levha([(-a[1],a[2],a[0]+.02),(a[1],a[2],a[0]+.02),(a[1],a[2]+.3,a[0]+.02),(-a[1],a[2]+.3,a[0]+.02)],'tekne',(.3,.8,.4,.98),n=(0,0,-1)); o.levha([(-a[1],a[2],a[0]+.10),(a[1],a[2],a[0]+.10),(a[1],a[2]+.3,a[0]+.10),(-a[1],a[2]+.3,a[0]+.10)],'beyaz',ton=.8,n=(0,0,1))
    y=1.10; c=lambda u0,u1:('teknecam',(u0,.1,u1,1)); o.kutu((0,y,-.6),ex,ey,ez,1.75,1.95,2.3,'beyaz',at='-y +y',yuz={'+z':c(0,.5),'-z':c(.5,1),'+x':c(.0,.5),'-x':c(.5,1)}); o.kutu((0,y+1.95,-.5),ex,ey,ez,2.15,.10,2.9,'beyaz'); o.kutu((0,y+1.93,-.5),ex,ey,ez,2.19,.05,2.94,'kirmizi')
    o.cubuk((0,y+2,-1.0),(0,y+4.6,-1.05),.05,'ahsap',5); o.cubuk((0,y+3.6,-1.0),(0,y+1.3,-4.2),.035,'ahsap',4); o.cubuk((0,y+4.5,-1.05),(0,1.95,4.4),.012,'koyu',3); o.cubuk((-.7,y+2.6,-1),(.7,y+2.6,-1),.03,'beyaz',3); [o.kutu((x,y+2.45,-1),ex,ey,ez,.16,.2,.16,'sari') for x in(-.65,.65)]
    for i in range(3): e=lambda i:math.sin(i*1.7)*.07; o.yuz([(e(i),y+3.75-.03*i,-1.1-i*.3),(e(i+1),y+3.72-.03*i,-1.4-i*.3),(e(i+1),y+4.32-.03*i,-1.4-i*.3),(e(i),y+4.35-.03*i,-1.1-i*.3)],[o.kuv('bayrak',i/3,0),o.kuv('bayrak',(i+1)/3,0),o.kuv('bayrak',(i+1)/3,1),o.kuv('bayrak',i/3,1)],np.ones(3),n=(1,0,0))
    # ağ yığını, kasalar, ırgat, şamandıralar, usturmaça
    o.torna((.1,1.05,-3.0),[(1.02,0),(.92,.30),(.55,.58),(0,.66)],9,'ag',1,1.); o.torna((-.35,1.05,-3.3),[(.6,.3),(.5,.7),(0,.88)],8,'ag',1,.85)
    for x,z,r in((-.55,1.5,.1),(.1,1.55,-.15),(-.2,2.2,.3)): k=math.cos(r),math.sin(r); o.kutu((x,1.08,z),(k[0],0,-k[1]),ey,(k[1],0,k[0]),.62,.26,.42,'sari' if x>0 else 'kirmizi',ton=.95); o.kutu((x,1.36,z),(k[0],0,-k[1]),ey,(k[1],0,k[0]),.56,.03,.36,'celik',ton=1.15)
    o.cubuk((-.55,1.5,.85),(.55,1.5,.85),.16,'koyu',7); [o.kutu((x,1.05,.85),ex,ey,ez,.12,.5,.4,'kirmizi') for x in(-.6,.6)]
    for s in(-1,1):
        for z in(-1.5,-.1,1.3): w=np.interp(z,[h[0] for h in hal],[h[1] for h in hal]); o.torna((s*(w+.10),.35,z),[(.0,0),(.14,.06),(.14,.50),(0,.58)],6,'koyu' if z<1 else 'kirmizi',1,.9)
    return disari('Esya/balikci_teknesi',[o])
def arka():
    """haritanın kara kenarlarında iki kat silüet: önde evler, arkada sırt"""
    import mahalle_plan as mp; from shapely.geometry import LineString
    P=mp.yukle(); H=P['H']; o=Orgu('ufuk_arka'); R=random.Random(3); S=LineString([(238,-238),(-238,-238),(-238,238),(-96,238)]); n=60; U=np.linspace(0,S.length,n+1)
    for k,(kt,al,ads) in enumerate(((1.17,-6,('ev1','ev2')),(1.27,4,('ev3','koru1')),(1.42,14,('sirt','koru2')))):
        x=0.; g=[R.uniform(-2.5,2.5) for _ in range(n+1)]
        for i in range(n):
            ad=ads[(i//7+k)%2]; q=J['serit'][ad]; A=[]
            for w in(i,i+1): p=np.array(S.interpolate(U[w]).coords[0]); A.append((p*kt,float(mp.oku(H,*p))+al+g[w]))
            (a,ya),(b,yb)=A; l=np.linalg.norm(b-a); v=-a/np.linalg.norm(a); u0,u1=x/409.6+k*.37,(x+l)/409.6+k*.37; x+=l; sag=np.array([v[1],-v[0]])@(b-a); u0,u1=(u0,u1) if sag<0 else(-u0,-u1)
            o.yuz([(a[0],ya,a[1]),(b[0],yb,b[1]),(b[0],yb+q['h1'],b[1]),(a[0],ya+q['h1'],a[1])],[(u0,q['v0']),(u1,q['v0']),(u1,q['v1']),(u0,q['v1'])],np.ones(3)*.95,n=(v[0],0,v[1]),nr=N3((v[0]*.75,.72,v[1]*.75)))
            if k: o.levha([(a[0],ya-14,a[1]),(b[0],yb-14,b[1]),(b[0],yb+1,b[1]),(a[0],ya+1,a[1])],'orman',(0,0,.3,.5),.8,n=(v[0],.5,v[1]))
    return disari('Sehir/ufuk_arka',[o])
def model(sec=()):
    import bpy
    hazirla(); mh.bosalt(); A=dict(karsi=karsi,kopru=kopru,kule=kule,arka=arka,gemi=gemi,tekne=tekne); T={k:A[k]() for k in(sec or A)}; print('TOPLAM uzak',sum(v for k,v in T.items() if k in('karsi','kopru','kule','arka')))
if __name__=='__main__':
    ar=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    if ar[0]=='doku': doku()
    elif ar[0]=='model': model(ar[1:])
    elif ar[0]=='onizle': sys.path.insert(0,BU); import bogaz_onizle as bo; bo.calistir(ar[1:])
