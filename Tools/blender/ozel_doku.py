"""Özel yapıların dokuları (ozl_*). Çalıştırma: python3 Tools/blender/ozel_doku.py [duvar|atlas|isik|yaprak]
Kaynak yüzeyler Poly Haven CC0: /root/almanci_kaynak/ph/ozl. Atlas bölgeleri Tools/blender/ozel_bolge.json'a yazılır (ozel.py okur)."""
import os, sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops, ImageEnhance
KOK=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..')); PH='/root/almanci_kaynak/ph/ozl/'; CIKTI=KOK+'/Assets/Textures/ozl/'
FD='/root/almanci_kaynak/font/'; SF='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(ad,b): p=FD+ad+'.ttf'; return ImageFont.truetype(p if os.path.exists(p) else SF,max(6,int(b)))
R=random.Random(7); N=np.random.default_rng(7)
def hx(c): return tuple(int(c[i:i+2],16) for i in (1,3,5)) if isinstance(c,str) else tuple(c)
def kar(a,b,t): a,b=hx(a),hx(b); return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def koyu(c,k): return tuple(int(max(0,min(255,v*k))) for v in hx(c))
def yazi(d,xy,t,b,renk,f='Anton-Regular',en=None,capa='mm',**k):
    F=font(f,b)
    while en and F.getlength(t)>en and b>6: b*=.94; F=font(f,b)
    d.text(xy,t,font=F,fill=hx(renk),anchor=capa,**k)
def gur(w,h,hucre,oktav=3,sarma=False):
    """0..1 yumuşak gürültü"""
    o=np.zeros((h,w)); g=1.; top=0
    for i in range(oktav):
        a,b=max(2,int(h/hucre*2**i)),max(2,int(w/hucre*2**i)); n=N.random((a,b))
        if sarma: n=np.pad(n,2,mode='wrap'); im=Image.fromarray((n*255).astype('u1')).resize((int(w*(b+4)/b),int(h*(a+4)/a)),3); x=int(2*w/b); y=int(2*h/a); im=im.crop((x,y,x+w,y+h))
        else: im=Image.fromarray((n*255).astype('u1')).resize((w,h),3)
        o+=g*np.asarray(im)/255.; top+=g; g*=.5
    return o/top
def A(im): return np.asarray(im.convert('RGB')).astype(float)
def I(a): return Image.fromarray(np.clip(a,0,255).astype('u1'))
def ph(ad,b=None,ao=.6):
    im=Image.open(PH+ad+'.jpg').convert('RGB'); 
    p=PH+ad+'_AO.jpg'
    if ao and os.path.exists(p): a=np.asarray(Image.open(p).convert('L').resize(im.size)).astype(float)/255; im=I(A(im)*(1-ao+ao*a)[...,None])
    return im.resize(b if isinstance(b,tuple) else (b,b),1) if b else im
def ton(im,hedef,k=1.,kontrast=1.):
    """ortalama rengi hedefe çeker"""
    a=A(im); m=a.mean((0,1)); h=np.array(hx(hedef),float); g=a.mean(2,keepdims=True); a=a*(1-k)+(g/g.mean()*h)*k; return I((a-h)*kontrast+h if k>.5 else (a-m)*kontrast+m)
def kir(im,k=.25,akinti=.2,hucre=60,renk='#3a3128'):
    w,h=im.size; a=A(im); n=gur(w,h,hucre); m=np.clip((n-.45)*2.2,0,1)*k
    if akinti:
        s=np.asarray(Image.fromarray((N.random((1,max(3,w//5)))**3*255).astype('u1')).resize((w,1),2))/255.; m=m+s*np.linspace(1,.15,h)[:,None]*akinti
    m=np.clip(m,0,.85)[...,None]; return I(a*(1-m)+np.array(hx(renk))*m)
def kenar(im,k=.35,g=10):
    """kenarda koyulma (pişmiş AO)"""
    w,h=im.size; x=np.minimum(np.arange(w),np.arange(w)[::-1]); y=np.minimum(np.arange(h),np.arange(h)[::-1]); m=np.minimum(x[None],y[:,None]); return I(A(im)*(1-k*np.exp(-m/g))[...,None])
def gecis(w,h,a,b): a,b=np.array(hx(a),float),np.array(hx(b),float); t=np.linspace(0,1,h)[:,None,None]; return I(np.broadcast_to(a*(1-t)+b*t,(h,w,3)))
def golge(im,kutu,k=.45,b=8):
    m=Image.new('L',im.size,0); ImageDraw.Draw(m).rectangle(kutu,fill=int(255*k)); m=m.filter(ImageFilter.GaussianBlur(b)); im.paste((12,8,5),(0,0),m)
def isik_h(im,x,y,r,renk='#ffdf9a',k=.6):
    w,h=im.size; X,Y=np.meshgrid(np.arange(w)-x,np.arange(h)-y); m=np.exp(-(X*X+Y*Y)/(r*r))[...,None]*k; a=A(im); return I(255-(255-a)*(255-np.array(hx(renk))*m)/255)

# ===================================================================== döşenen duvar dokuları (1024, tekrarlı)
def duvarlar():
    S=1024
    # sıva: açık nötr taban (köşe rengiyle boyanır); çatlak, leke, yer yer dökülüp tuğla görünen yama
    t=A(ph('white_plaster_02',S,0)); t=t/t.mean()*226; n=gur(S,S,300,4,True); t=t*(.88+.2*n)[...,None]
    c=A(ph('worn_plaster_wall',S,0)); cg=c.mean(2); 
    ince=gur(S,S,14,2,True); t*=(.965+.07*ince)[...,None]
    s=gur(S,S,220,4,True); m=np.clip((s-.705)*34,0,1); kn=np.clip(1-np.abs(s-.632)*70,0,1)      # yama maskesi + kenarı
    br=A(ton(ph('red_brick_plaster_patch_02',S,.6),'#94705c',.45)); ic=A(ph('rough_plaster_brick_02',S,.5)); m2=np.clip((s-.655)*22,0,1)*.6
    t=t*(1-m2[...,None])+np.array([188,178,160])*(.8+.3*ince)[...,None]*m2[...,None]
    sh=np.roll(np.roll(m,5,0),3,1); t*=(1-.35*np.clip(sh-m,0,1)-.35*np.clip(np.roll(m,-4,0)-m,0,1))[...,None]
    t=t*(1-m[...,None])+br*m[...,None]
    y=gur(S,S,5,1,True); 
    for _ in range(9):                                          # kılcal çatlaklar
        x0,y0=N.random(2)*S; a=N.random()*6.28
        im=I(t); d=ImageDraw.Draw(im); 
        for _ in range(int(N.integers(20,60))): a+=N.normal(0,.5); x1,y1=x0+9*math.cos(a),y0+9*math.sin(a); d.line((x0%S,y0%S,x0%S+x1-x0,y0%S+y1-y0),fill=(150,140,126),width=1); x0,y0=x1,y1
        t=A(im)
    I(t).save(CIKTI+'ozl_siva.png')
    # tuğla: Kırmızı Okul tonu; kirli derz
    b=ph('church_bricks_02',S,.5); a=A(b); g=a.mean(2,keepdims=True); a=a*.55+(g/g.mean())*np.array([136,76,58])*.55; k=np.clip((g-150)/70,0,1); a=a*(1-k*.5)+np.array([196,170,146])*k*.5; a*=(.84+.32*gur(S,S,340,3,True))[...,None]; I(a).save(CIKTI+'ozl_tugla.png')
    # küfeki taşı
    a=A(ton(ph('white_sandstone_blocks_02',S,.8),'#d6cdba',.85,1.0)); a*=(.84+.3*gur(S,S,300,3,True))[...,None]; I(a).save(CIKTI+'ozl_tas.png')
    # kalıp izli beton
    a=A(ton(ph('concrete_wall_006',S,.6),'#bdb7aa',.85,1.1)); a*=(.82+.34*gur(S,S,260,4,True))[...,None]
    im=I(a); d=ImageDraw.Draw(im)
    for i in range(4):
        y0=i*S//4; d.line((0,y0,S,y0),fill=(112,106,97),width=3); d.line((0,y0+3,S,y0+3),fill=(190,184,172),width=1)
        for x in range(128,S,256): d.ellipse((x-5,y0+128-5,x+5,y0+128+5),fill=(80,74,66))
    for x in range(0,S,512): d.line((x,0,x,S),fill=(120,114,104),width=3)
    im.save(CIKTI+'ozl_beton.png')
    # BTB cam mozaik (70'ler apartmanı): 32x32 karo; nötr açık, tek tük renkli
    n=48; p=S//n; S2=p*n; v=.86+.2*N.random((n,n)); r=np.stack([v*222,v*220,v*212],-1); q=N.random((n,n)); r[q<.12]*=.80; r[q>.95]=r[q>.95]*np.array([.62,.72,.80])
    im=np.kron(r,np.ones((p,p,1))); X=np.arange(S2)%p; mk=((X<2)|(X==p-1)); g=(mk[None]|mk[:,None]); im[g]=(158,152,140); hi=((X==2)[None]|(X==2)[:,None])&~g; im[hi]=im[hi]*.6+102
    im=np.asarray(I(im).resize((S,S),1)).astype(float)*(.86+.24*gur(S,S,280,4,True))[...,None]; dk=np.clip((gur(S,S,90,3,True)-.775)*30,0,1)[...,None]; im=im*(1-dk)+np.array([150,143,130])*(.85+.2*gur(S,S,12,2,True))[...,None]*dk; I(im).save(CIKTI+'ozl_mozaik.png')
    # yatay bindirme ahşap kaplama, boyası kavlamış (nötr; köşe rengiyle boyanır)
    n=8; h=S//n; a=np.zeros((S,S,3)); w=A(ph('wood_planks_grey',S,.3).rotate(90)); pe=gur(S,S,40,4,True); lif=np.asarray(Image.fromarray((N.random((S//2,24))*255).astype('u1')).resize((S,S),3))/255.
    for i in range(n):
        y=np.linspace(0,1,h)[:,None]; v=(214+16*y+R.uniform(-9,9))*np.where(y<.09,.45+6*y,1)*np.where(y>.96,1.08,1); a[i*h:(i+1)*h]=np.repeat(v,S,1)[...,None]*np.array([1,.99,.96])
        x=R.randrange(S); a[i*h:(i+1)*h,x:x+3]*=.5
    a*=(.94+.1*lif)[...,None]; soy=np.clip((pe+.35*lif-.86)*14,0,1)*np.clip(gur(S,S,260,2,True)*2.4-.55,0,1); a=a*(1-soy[...,None])+(w/w.mean()*np.array([140,118,96]))*soy[...,None]; I(a).save(CIKTI+'ozl_ahsap.png')

# ===================================================================== atlas yardımcıları
KUME={}                                                            # ad -> (atlas, w, h, işlev, sarmal?)
def bolge(at,w,h,sar=False,m=None,ad=None):
    def s(f): KUME[ad or f.__name__]=(at,w,h,f,sar,m); return f
    return s
def yuzey(ad,w,h,m,f): KUME[ad]=('atlas',w,h,f,True,m)
OLCEK=dict(atlas=1.36,isik=1.14,yaprak=1.)                          # atlası doldurmak için bölge büyütme
def paketle(at):
    q=OLCEK[at]; L=sorted([(k,(at,int(v[1]*q),int(v[2]*q))) for k,v in KUME.items() if v[0]==at],key=lambda q:(-q[1][2],-q[1][1])); P=4; S=2048 if at!='yaprak' else 1024; raf=[]; yer={}; y=0          # raf: [y,h,x]
    for k,v in L:
        w,h=v[1]+2*P,v[2]+2*P
        for r in raf:
            if r[2]+w<=S and h<=r[1]: 
                # raf içi üst üste dizme
                yer[k]=(r[2],r[0]); r[3].append([r[2],r[0]+h,w,r[1]-h]); r[2]+=w; break
            b=next((b for b in r[3] if b[2]>=w and b[3]>=h),None)
            if b: yer[k]=(b[0],b[1]); r[3].append([b[0]+w,b[1],b[2]-w,h]); b[1]+=h; b[3]-=h; break
        else:
            if y+h>S: raise SystemExit(f'{at}: sığmadı {k} ({w}x{h}), y={y}')
            raf.append([y,h,w,[]]); yer[k]=(0,y); y+=h
    print(at,'dolu yükseklik',y); return yer,S,P
def atlas_yaz(at,dosya,zemin=(120,112,100),mod='RGB'):
    yer,S,P=paketle(at); T=Image.new(mod,(S,S),zemin); B={}
    for k,(x,y) in yer.items():
        _,w,h,f,sar,m=KUME[k]; q=OLCEK[at]; buyuk=sar and m and f.__name__=='<lambda>'; w1,h1=int(w*q),int(h*q); im=f(*((w1,h1) if buyuk else (w,h))).convert(mod).resize((w1,h1),1); w,h=w1,h1; a=np.pad(np.asarray(im),((P,P),(P,P),(0,0)),mode='wrap' if sar else 'edge'); T.paste(Image.fromarray(a),(x,y)); B[k]=dict(a=at,k=[x+P,y+P,w,h],m=m,s=S)
    T.save(CIKTI+dosya+'.png',optimize=True); yol=KOK+'/Tools/blender/ozel_bolge.json'; J=json.load(open(yol)) if os.path.exists(yol) else {}; J={k:v for k,v in J.items() if v['a']!=at}; J.update(B); json.dump(J,open(yol,'w'),ensure_ascii=False,indent=0)

# --- döşenebilir küçük yüzeyler (m: bölgenin metre karşılığı)
yuzey('kiremit',384,384,(2.6,2.6),lambda w,h:ton(ph('clay_roof_tiles_02',(w,h),.9),'#b0643f',.35,1.15))
yuzey('ahsap_koyu',192,192,(1.2,1.2),lambda w,h:ton(ph('dark_wood',(w,h)),'#7a5236',.7,1.0))
yuzey('ahsap_gri',192,192,(1.6,1.6),lambda w,h:ton(ph('wood_planks_grey',(w,h)),'#8d8272',.5,1.2))
yuzey('ahsap_sari',192,192,(1.4,1.4),lambda w,h:ton(ph('wood_shutter',(w,h)),'#a9764a',.45,1.1))
yuzey('mermer',192,192,(1.4,1.4),lambda w,h:ton(ph('marble_01',(w,h)),'#d8d2c6',.75,1.3))
yuzey('oluklu',192,192,(1.8,1.8),lambda w,h:kir(ton(ph('box_profile_metal_sheet',(w,h)),'#c9cbc8',.95,1.6),.2,0))
yuzey('pasli',192,192,(1.6,1.6),lambda w,h:ton(ph('rusty_metal_02',(w,h)),'#a06a42',.4))
yuzey('kepenk',192,192,(1.2,1.2),lambda w,h:ton(ph('painted_metal_shutter',(w,h)),'#b9bcbc',.6,1.5))
yuzey('tugla_k',256,256,(2.0,2.0),lambda w,h:ton(ph('red_brick_plaster_patch_02',(w,h)),'#a9644a',.3,1.05))
yuzey('beton_k',192,192,(2.2,2.2),lambda w,h:ton(ph('concrete_floor_02',(w,h)),'#a8a296',.8,.8))
yuzey('tas_k',256,256,(1.8,1.8),lambda w,h:ton(ph('white_sandstone_blocks_02',(w,h),.8),'#c3b69c',.75,1.25))
@bolge('atlas',192,192,True,(2.2,2.2))
def boya(w,h):                                                     # nötr boyalı yüzey: söve, silme, çerçeve, profil; köşe rengiyle boyanır
    return I(np.full((h,w,3),(232,229,222),float)*(.86+.2*gur(w,h,70,4,True))[...,None]*(.97+.05*gur(w,h,5,1,True))[...,None])
@bolge('atlas',192,192,True,(1.5,1.5))
def kursun(w,h):                                                   # dövme kurşun levha: dikey kenet, yatay ek
    a=np.full((h,w,3),(150,157,160),float)*(.72+.5*gur(w,h,60,4,True))[...,None]; im=I(a); d=ImageDraw.Draw(im)
    for i in range(3): x=i*w//3; d.line((x,0,x,h),fill=(86,92,96),width=4); d.line((x+4,0,x+4,h),fill=(196,202,204),width=2); y=(i*61)%h; d.line((x,y,x+w//3,y),fill=(98,104,108),width=2)
    return im
@bolge('atlas',192,128,True,(1.6,1.6))
def tente_kirmizi(w,h):
    im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im)
    for i in range(6): d.rectangle((i*w/6,0,(i+1)*w/6,h),fill=(176,36,34) if i%2 else (236,226,204))
    return kir(im,.22,.12,50)
@bolge('atlas',128,128,True,(1.2,1.2))
def branda(w,h):
    a=np.full((h,w,3),(224,221,212),float); y=np.arange(h)[:,None]; x=np.arange(w)[None]; a*=(.97+.03*np.sin(x*1.6)*np.sin(y*1.6))[...,None]; return kir(I(a),.2,.1,50)
@bolge('atlas',160,160,True,(.9,.9))
def karo(w,h):                                                     # eski çimento karo: siyah-beyaz-bordo
    im=Image.new('RGB',(w,h),(206,196,176)); d=ImageDraw.Draw(im); n=4; s=w/n
    for i in range(n):
        for j in range(n):
            x,y=i*s,j*s
            if (i+j)%2: d.rectangle((x,y,x+s,y+s),fill=(122,48,40)); d.polygon([(x+s/2,y+4),(x+s-4,y+s/2),(x+s/2,y+s-4),(x+4,y+s/2)],fill=(206,196,176))
            else: d.ellipse((x+s*.28,y+s*.28,x+s*.72,y+s*.72),fill=(52,56,60))
            d.rectangle((x,y,x+s,y+s),outline=(110,100,86))
    return kir(im,.3,0,50)
@bolge('atlas',224,224,True,(1.12,1.12))
def cini(w,h):                                                     # lacivert-turkuaz-mercan çini
    im=Image.new('RGB',(w*2,h*2),(238,236,226)); d=ImageDraw.Draw(im); s=w
    for i in range(3):
        for j in range(3):
            x,y=i*s,j*s
            for a in range(8): t=a*math.pi/4; cx,cy=x+s*.27*math.cos(t),y+s*.27*math.sin(t); d.ellipse((cx-s*.12,cy-s*.12,cx+s*.12,cy+s*.12),fill=(28,60,132) if a%2 else (30,138,150))
            d.ellipse((x-s*.15,y-s*.15,x+s*.15,y+s*.15),fill=(196,58,40)); d.ellipse((x-s*.06,y-s*.06,x+s*.06,y+s*.06),fill=(240,236,220))
            cx,cy=x+s/2,y+s/2; d.polygon([(cx,cy-s*.2),(cx+s*.08,cy),(cx,cy+s*.2),(cx-s*.08,cy)],fill=(28,60,132)); d.polygon([(cx-s*.2,cy),(cx,cy-s*.07),(cx+s*.2,cy),(cx,cy+s*.07)],fill=(30,138,150))
    for i in range(5): d.line((i*s/2,0,i*s/2,h*2),fill=(170,170,160),width=3); d.line((0,i*s/2,w*2,i*s/2),fill=(170,170,160),width=3)
    return im.resize((w,h),1)
@bolge('atlas',256,64,True,(2.0,.5))
def silme(w,h):                                                    # profilli korniş/silme (pişmiş gölge)
    p=np.interp(np.arange(h),[0,h*.12,h*.14,h*.3,h*.45,h*.5,h*.52,h*.75,h*.8,h],[250,240,170,232,205,150,226,214,150,120]); return kir(I(np.repeat(p[:,None],w,1)[...,None]*np.array([1,.985,.95])),.16,.15,40)
@bolge('atlas',256,96,True,(1.2,.45))
def bezeme(w,h):                                                   # alçı kabartma: palmet dizisi
    im=Image.new('L',(w*2,h*2),150); d=ImageDraw.Draw(im); n=4; s=w*2/n; d.rectangle((0,0,w*2,14),fill=225); d.rectangle((0,h*2-16,w*2,h*2),fill=215)
    for i in range(n):
        x=s*(i+.5)
        for k,a in enumerate((-60,-30,0,30,60)):
            r=h*1.15*(1-.12*abs(k-2)); X=x+r*.75*math.sin(math.radians(a)); Y=h*1.62-r*math.cos(math.radians(a)); d.line((x,h*1.62,X,Y),fill=225,width=15); d.ellipse((X-13,Y-13,X+13,Y+13),fill=240)
        d.arc((x-s*.48,h*.5,x+s*.48,h*2.0),200,340,fill=205,width=8); d.ellipse((x+s/2-10,h*1.4-10,x+s/2+10,h*1.4+10),fill=230)
    e=im.filter(ImageFilter.GaussianBlur(3)); a=np.asarray(e).astype(float); g=a+(np.roll(a,-5,0)-np.roll(a,5,0))*-.9; g=np.clip(g*.9+30,60,250); return kir(I(g[...,None]*np.array([1,.98,.94])).resize((w,h),1),.12,0)
# --- kapılar
def ahsap_doku(w,h,renk,ad='wood_peeling_paint_weathered',k=.8): return ton(ph(ad,(w,h)),renk,k,.8)
def tabla(im,x0,y0,x1,y1,c):
    d=ImageDraw.Draw(im); d.rectangle((x0,y0,x1,y1),outline=koyu(c,.45),width=4); d.line((x0,y1,x1,y1),fill=koyu(c,1.5),width=3); d.line((x1,y0,x1,y1),fill=koyu(c,1.35),width=3); d.rectangle((x0+10,y0+10,x1-10,y1-10),outline=koyu(c,1.3),width=2); d.rectangle((x0+13,y0+13,x1-11,y1-11),outline=koyu(c,.6),width=2)
@bolge('atlas',192,384)
def kapi_ahsap(w,h):                                               # eski çift kanat, üstü demirli camlı
    W,H=384,768; c='#5a3a24'; im=ahsap_doku(W,H,c); d=ImageDraw.Draw(im)
    for i in (0,1):
        x=i*W//2; tabla(im,x+22,H-210,x+W//2-22,H-30,c); tabla(im,x+22,H-420,x+W//2-22,H-235,c); d.rectangle((x+28,40,x+W//2-28,H-450),fill=(34,40,44))
        for k in range(1,5): X=x+28+k*(W//2-56)/5; d.line((X,40,X,H-450),fill=(20,20,20),width=5)
        for k in range(4): Y=70+k*68; d.ellipse((x+W//4-26,Y,x+W//4+26,Y+52),outline=(24,24,24),width=6)
    d.line((W//2,0,W//2,H),fill=(24,14,8),width=6); d.ellipse((W//2+12,H-400,W//2+34,H-378),fill=(200,160,70)); d.rectangle((W//2-40,H-440,W//2-14,H-370),fill=(170,134,60)); return kenar(kir(im,.2,.2),.4,14)
@bolge('atlas',256,384)
def kapi_demir(w,h):                                               # apartman kapısı: demir doğrama, buzlu cam, sarı kol
    W,H=512,768; im=Image.new('RGB',(W,H),(46,60,56)); d=ImageDraw.Draw(im); im2=gecis(W,H,'#7f8f8c','#4e5b58'); 
    for x0,x1 in ((24,322),(352,488)):
        im.paste(im2.crop((x0,30,x1,H-190)),(x0,30)); n=max(2,(x1-x0)//46)
        for k in range(n+1): X=x0+k*(x1-x0)/n; d.line((X,30,X,H-190),fill=(30,40,37),width=8); d.line((X+4,30,X+4,H-190),fill=(92,110,104),width=2)
        for Y in (30,210,392,H-190): d.line((x0,Y,x1,Y),fill=(30,40,37),width=9)
        for k in range(n): X=x0+(k+.5)*(x1-x0)/n; d.polygon([(X,258),(X+17,300),(X,342),(X-17,300)],outline=(30,40,37),width=5)
        d.rectangle((x0,H-176,x1,H-24),fill=(52,70,64),outline=(28,36,34),width=5); d.rectangle((x0+18,H-158,x1-18,H-42),outline=(84,104,97),width=3)
    d.line((337,0,337,H),fill=(18,24,22),width=6); d.rounded_rectangle((288,330,304,480),8,fill=(206,166,70)); d.rectangle((282,400,312,424),fill=(150,116,44)); return kenar(kir(im,.22,.25),.4,14)
@bolge('atlas',160,320)
def kapi_celik(w,h):
    W,H=320,640; c='#6d4630'; im=ahsap_doku(W,H,c,'dark_wood'); tabla(im,40,40,W-40,250,c); tabla(im,40,290,W-40,H-40,c); d=ImageDraw.Draw(im); d.rounded_rectangle((24,310,40,370),6,fill=(210,190,130)); d.ellipse((W/2-7,160,W/2+7,174),fill=(220,200,140)); return kenar(im,.4,12)
@bolge('atlas',160,320)
def kapi_sac(w,h):                                                 # atölye/arka kapı
    im=ton(ph('rusty_painted_metal',(w*2,h*2)),'#5f7480',.8,.9); d=ImageDraw.Draw(im); d.rectangle((14,14,w*2-14,h*2-14),outline=(40,50,56),width=5); d.rectangle((w*2-60,h,w*2-40,h+60),fill=(190,180,150)); return kenar(im,.4,12)
# --- cephe takıları
@bolge('atlas',128,96)
def klima(w,h):
    im=Image.new('RGB',(w*3,h*3),(222,220,208)); d=ImageDraw.Draw(im); d.rounded_rectangle((6,6,w*3-6,h*3-6),16,outline=(150,148,138),width=5); cx,cy,r=w*1.2,h*1.5,h*1.18; d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=(52,54,54))
    for i in range(7): a=r*(i+1)/7.5; d.ellipse((cx-a,cy-a,cx+a,cy+a),outline=(150,150,144),width=4)
    for i in range(12): a=i*math.pi/6; d.line((cx,cy,cx+r*math.cos(a),cy+r*math.sin(a)),fill=(150,150,144),width=3)
    d.ellipse((cx-22,cy-22,cx+22,cy+22),fill=(190,188,178)); d.rectangle((w*2.3,30,w*2.85,60),fill=(60,90,150))
    for i in range(6): d.line((w*2.3,110+i*22,w*2.85,110+i*22),fill=(140,138,130),width=6)
    return kir(im,.25,.35,60,'#5a4228')
@bolge('atlas',128,128)
def sayac(w,h):                                                    # elektrik/doğalgaz sayaç dolabı
    im=Image.new('RGB',(w*2,h*2),(150,154,148)); d=ImageDraw.Draw(im); d.rectangle((6,6,w*2-6,h*2-6),outline=(84,88,84),width=5)
    for i in range(3):
        for j in range(2): x,y=22+i*76,24+j*112; d.rounded_rectangle((x,y,x+58,y+88),6,fill=(36,40,42)); d.rectangle((x+8,y+12,x+50,y+34),fill=(206,208,190)); d.text((x+12,y+16),'%05d'%R.randrange(99999),font=font('BebasNeue-Regular',17),fill=(20,20,20)); d.ellipse((x+22,y+52,x+36,y+66),fill=(190,60,40))
    return kir(im,.3,.3)
@bolge('atlas',64,128)
def diafon(w,h):
    im=Image.new('RGB',(w*3,h*3),(176,178,176)); d=ImageDraw.Draw(im); d.rectangle((5,5,w*3-5,h*3-5),outline=(96,98,98),width=6)
    for i in range(6): d.line((40,30+i*12,w*3-40,30+i*12),fill=(50,52,52),width=5)
    for i,t in enumerate(('8 KAYA','7 AYDIN','6 M. TAŞ','5 ÇELİK','4 KURT','3 ŞAHİN','2 ÖZER','1 GÜL')):
        y=118+i*32; d.rectangle((16,y,128,y+22),fill=(240,234,212)); d.text((22,y+2),t,font=font('BebasNeue-Regular',18),fill=(30,30,40)); d.ellipse((144,y,168,y+22),fill=(30,30,30)); d.ellipse((149,y+4,163,y+18),fill=(210,210,206))
    return im
@bolge('atlas',192,128)
def gazete(w,h):                                                   # gazete askısı: üç ön sayfa
    im=Image.new('RGB',(w*3,h*3),(60,58,54)); d=ImageDraw.Draw(im)
    for i,(ad,c,m) in enumerate((('MAHALLE','#c4161c','ÇAYA ZAM YOK!'),('DEDİKODU','#14438c','GURBETÇİ DÖNDÜ'),('ÇAY SAATİ','#c4161c','KEDİ KURTARILDI'))):
        x=12+i*188; d.rectangle((x,10,x+178,h*3-10),fill=(238,234,222)); d.rectangle((x+4,16,x+174,66),fill=hx(c)); yazi(d,(x+89,41),ad,42,'#ffffff',en=160); yazi(d,(x+89,96),m,38,'#16161a',en=168); d.rectangle((x+8,122,x+110,212),fill=koyu(R.choice(['#7b9bb0','#a98d6a','#6f8f5c']),1)); d.ellipse((x+40,140,x+76,180),fill=(206,164,128)); d.rectangle((x+30,180,x+88,212),fill=(60,70,96))
        for k in range(9): d.line((x+118,126+k*10,x+170,126+k*10),fill=(130,126,118),width=3)
        for k in range(13): d.line((x+8,224+k*11,x+170-R.randrange(40),224+k*11),fill=(140,136,128),width=3)
    return im
@bolge('atlas',256,192)
def afisler(w,h):                                                  # üst üste yapıştırılmış duvar afişleri
    im=ton(ph('worn_plaster_wall',(w*3,h*3)),'#b9b09c',.7); 
    for x,y,b,u,c,t,a,al in ((10,20,220,300,'#d8a21c','AİLE ÇAY','BAHÇESİ','AÇILDI'),(200,60,210,290,'#a11f3f','CANLI','HALAY','HER CUMARTESİ'),(420,14,200,280,'#1f5c8c','GÜREŞ','ŞÖLENİ','12 TEMMUZ'),(30,300,190,250,'#e9e2cf','KİRALIK','DAİRE','SAHİBİNDEN'),(240,330,220,226,'#2d6b3f','SÜNNET','ŞÖLENİ','KİRVELER HAZIR'),(470,290,240,260,'#e9e2cf','KEDİM','KAYIP','ADI: PAŞA'),(610,40,150,240,'#c65a1e','ÖZ','TURŞU','EV YAPIMI')):
        p=Image.new('RGB',(b,u),hx(c)); q=ImageDraw.Draw(p); r='#22201c' if c=='#e9e2cf' else '#fff3d0'; yazi(q,(b/2,u*.2),t,u*.22,r,en=b*.9); yazi(q,(b/2,u*.44),a,u*.24,r if c!='#a11f3f' else '#ffd23c',en=b*.9); q.ellipse((b*.35,u*.58,b*.65,u*.58+b*.3),fill=hx('#d9a77e')); yazi(q,(b/2,u*.92),al,u*.09,r,'BebasNeue-Regular',en=b*.9); p=kir(p,.25,.1,60,'#e8e0cc'); p=p.convert('RGBA').rotate(R.uniform(-4,4),expand=True,resample=3); im.paste(p,(x,y),p)
    return kir(im,.12,.2)
@bolge('atlas',64,256)
def berber_serit(w,h):
    im=Image.new('RGB',(w*4,h*4),(244,242,236)); d=ImageDraw.Draw(im); s=w*4
    for i in range(-3,12):
        for k,c in ((0,'#c4161c'),(2,'#1c4a9c')): y=i*s*.86+k*s*.215; d.polygon([(0,y+s),(s,y),(s,y+s*.22),(0,y+s*1.22)],fill=hx(c))
    x=np.linspace(-1,1,s); return I(A(im)*(.55+.5*np.sqrt(1-x*x*.95))[None,:,None]).resize((w,h),1)
def kasa_f(c):
    def f(w,h):
        im=Image.new('RGB',(w*3,h*3),hx(c)); d=ImageDraw.Draw(im)
        for i in range(8):
            for j in range(3): x=14+i*(w*3-20)/8; y=30+j*(h*3-40)/3; d.rectangle((x,y,x+(w*3-20)/8-12,y+(h*3-40)/3-12),fill=koyu(c,.28))
        d.rectangle((0,0,w*3,14),fill=koyu(c,1.25)); d.rectangle((w*1.2,18,w*1.8,40),fill=koyu(c,.2)); return kir(im,.25,.1)
    return f
for ad,c in (('kasa_mavi','#1f5aa6'),('kasa_yesil','#2c7a43'),('kasa_kirmizi','#b8352c')): KUME[ad]=('atlas',128,64,kasa_f(c),False,None)
def mal_f(tur):
    def f(w,h):
        s=4; im=Image.new('RGB',(w*s,h*s),(30,24,18)); d=ImageDraw.Draw(im); T=dict(domates=('#c8281c',26),portakal=('#e8861a',26),patlican=('#35203f',30),biber=('#3c7a24',26),marul=('#6f9e3a',44),karpuz=('#2c5a2a',62),patates=('#a5804e',26),simit=('#a8622a',34),limon=('#e8c62a',22))[tur]
        for _ in range(int(2600/T[1])):
            x,y=R.random()*w*s,R.random()*h*s; r=T[1]*R.uniform(.8,1.15); c=koyu(T[0],R.uniform(.72,1.2)); 
            if tur in('patlican','biber'): q=R.uniform(0,3.14); a,b=r*1.7*math.cos(q),r*1.7*math.sin(q); d.line((x-a,y-b,x+a,y+b),fill=koyu(c,.5),width=int(r)); d.line((x-a,y-b-3,x+a,y+b-3),fill=c,width=int(r*.8)); d.line((x-a*.6,y-b*.6-7,x+a*.6,y+b*.6-7),fill=koyu(c,1.5),width=4)
            elif tur=='marul':
                for k in range(9): q=k*.7+R.random(); X,Y=x+r*.6*math.cos(q),y+r*.6*math.sin(q); d.ellipse((X-r*.45,Y-r*.45,X+r*.45,Y+r*.45),fill=koyu(c,R.uniform(.7,1.3)),outline=koyu(c,.6))
            elif tur=='simit': d.ellipse((x-r,y-r,x+r,y+r),outline=koyu(c,.5),width=16); d.ellipse((x-r+2,y-r+1,x+r-2,y+r-3),outline=c,width=11)
            else:
                d.ellipse((x-r,y-r+4,x+r,y+r+4),fill=koyu(c,.45)); d.ellipse((x-r,y-r,x+r,y+r),fill=c); d.ellipse((x-r*.5,y-r*.65,x,y-r*.2),fill=koyu(c,1.45))
                if tur=='karpuz':
                    for k in (-.5,0,.5): d.arc((x-r*abs(k)-6,y-r,x+r*abs(k)+6,y+r),0,360,fill=koyu(c,1.7),width=6)
                if tur=='domates': d.ellipse((x-5,y-8,x+5,y+2),fill=(60,110,40))
        return im
    return f
for t in ('domates','portakal','patlican','biber','marul','karpuz','patates','simit'): KUME['mal_'+t]=('atlas',96,96,mal_f(t),False,None)
@bolge('atlas',256,128)
def camasir(w,h):                                                  # 4 bölme: çizgili çarşaf, çiçekli, havlu, gömlek mavisi
    im=Image.new('RGB',(w*2,h*2)); 
    for i in range(4):
        p=Image.new('RGB',(w//2,h*2),(236,232,222)); d=ImageDraw.Draw(p); q=w//2
        if i==0:
            for k in range(0,q,16): d.rectangle((k,0,k+6,h*2),fill=(70,112,168))
        if i==1:
            for _ in range(40): x,y=R.random()*q,R.random()*h*2; c=hx(R.choice(['#c03a5a','#d8841c','#7c4aa0'])); [d.ellipse((x+7*math.cos(a)-5,y+7*math.sin(a)-5,x+7*math.cos(a)+5,y+7*math.sin(a)+5),fill=c) for a in (0,1.26,2.5,3.77,5)]; d.ellipse((x-4,y-4,x+4,y+4),fill=(240,210,80))
        if i==2: d.rectangle((0,0,q,h*2),fill=(196,70,60)); [d.rectangle((0,y,q,y+10),fill=(240,226,200)) for y in (28,46,h*2-60,h*2-42)]
        if i==3: d.rectangle((0,0,q,h*2),fill=(120,150,186)); d.line((q/2,0,q/2,h*2),fill=(80,106,140),width=3)
        x=np.arange(q); im.paste(I(A(p)*(.86+.16*np.sin(x/q*19+i))[None,:,None]),(i*q,0))
    return im
@bolge('atlas',128,64)
def kitabe(w,h):
    im=ton(ph('marble_01',(w*4,h*4)),'#ddd8cc',.8,.8); d=ImageDraw.Draw(im); d.rectangle((12,12,w*4-12,h*4-12),outline=(150,120,50),width=6); yazi(d,(w*2,h*1.45),'FISTIKLI CAMİİ',74,'#8a6a1c','YesevaOne-Regular',en=w*3.6); yazi(d,(w*2,h*2.9),'yapımı 1894 · onarımı 1987',36,'#6a5a34','YesevaOne-Regular',en=w*3.4); return im
@bolge('atlas',128,64)
def okul_levha(w,h):
    im=ton(ph('marble_01',(w*4,h*4)),'#ece8dc',.9,.6); d=ImageDraw.Draw(im); d.rectangle((10,10,w*4-10,h*4-10),outline=(60,50,40),width=5); yazi(d,(w*2,h*1.5),'KIRMIZI OKUL',88,'#3a2a20','YesevaOne-Regular',en=w*3.5); yazi(d,(w*2,h*3),'1887',60,'#3a2a20','YesevaOne-Regular'); return im
@bolge('atlas',192,192)
def tas_kemer_dolgu(w,h):                                          # okul: alınlık içi tuğla-taş dama
    a=ton(ph('church_bricks_02',(w,h)),'#a85238',.6); d=ImageDraw.Draw(a)
    for i in range(4):
        for j in range(4):
            if (i+j)%2: x,y=i*w/4,j*h/4; d.rectangle((x,y,x+w/4,y+h/4),fill=(206,190,160))
    return kir(a,.25,.1)
@bolge('atlas',192,192)
def saat(w,h):
    im=Image.new('RGB',(w*3,h*3),(70,60,50)); d=ImageDraw.Draw(im); d.ellipse((6,6,w*3-6,h*3-6),fill=(196,176,140)); d.ellipse((30,30,w*3-30,h*3-30),fill=(240,236,222)); c=w*1.5
    for i in range(12): a=i*math.pi/6; yazi(d,(c+c*.7*math.sin(a),c-c*.7*math.cos(a)),['XII','I','II','III','IIII','V','VI','VII','VIII','IX','X','XI'][i],56,'#1c1814','YesevaOne-Regular')
    d.line((c,c,c+c*.4,c-c*.25),fill=(20,16,14),width=16); d.line((c,c,c-c*.1,c-c*.62),fill=(20,16,14),width=11); return im
@bolge('atlas',192,128)
def menu_tahta(w,h):
    im=Image.new('RGB',(w*3,h*3),(30,38,34)); d=ImageDraw.Draw(im); d.rectangle((0,0,w*3,h*3),outline=(120,78,42),width=16); yazi(d,(w*1.5,46),'BUGÜN NE VAR?',50,'#ffd86a','KaushanScript-Regular')
    for i,(a,b) in enumerate((('KURU FASULYE','90'),('PİLAV','60'),('KARNIYARIK','140'),('MERCİMEK','50'),('SÜTLAÇ','70'))): y=108+i*52; yazi(d,(40,y),a,40,'#f2f0e6','BebasNeue-Regular',capa='lm'); yazi(d,(w*3-40,y),b+' ₺' if 0 else b+' TL',40,'#ff9d7a','BebasNeue-Regular',capa='rm')
    return im
@bolge('atlas',192,128)
def fiyat_yikama(w,h):
    im=Image.new('RGB',(w*3,h*3),(18,72,140)); d=ImageDraw.Draw(im); d.rectangle((0,0,w*3,84),fill=(238,196,40)); yazi(d,(w*1.5,42),'FİYAT LİSTESİ',62,'#12304e')
    for i,(a,b) in enumerate((('İÇ - DIŞ YIKAMA','250'),('SADECE DIŞ','150'),('MOTOR YIKAMA','300'),('PASTA CİLA','1200'),('HALI (m²)','40'))): y=122+i*54; yazi(d,(26,y),a,40,'#ffffff','BebasNeue-Regular',capa='lm'); yazi(d,(w*3-26,y),b+' TL',40,'#ffe066','BebasNeue-Regular',capa='rm')
    return kir(im,.15,.15)
@bolge('atlas',128,128)
def insaat_levha(w,h):
    im=Image.new('RGB',(w*4,h*4),(242,238,226)); d=ImageDraw.Draw(im); d.rectangle((0,0,w*4,110),fill=(214,150,20)); yazi(d,(w*2,56),'DİKKAT İNŞAAT',74,'#1a1a1a',en=w*3.8); d.ellipse((30,140,190,300),fill=(24,84,170)); d.pieslice((66,170,154,262),180,360,fill=(255,255,255)); d.rectangle((56,214,164,230),fill=(255,255,255)); yazi(d,(350,190),'BARETSİZ',60,'#b81e1e',en=290); yazi(d,(350,256),'GİRİLMEZ',60,'#b81e1e',en=290)
    for i,t in enumerate(('YAPI SAHİBİ: KARDEŞ KONUT','ADA 12  PARSEL 7','RUHSAT: ALINACAK İNŞALLAH')): yazi(d,(w*2,350+i*54),t,42,'#26303c','BebasNeue-Regular',en=w*3.7)
    return kir(im,.2,.2)
@bolge('atlas',96,96)
def tuglaci(w,h):                                                  # delikli tuğla duvar ucu
    im=Image.new('RGB',(w*3,h*3),(150,140,126)); d=ImageDraw.Draw(im)
    for j in range(6):
        for i in range(-1,4): x=i*96+(48 if j%2 else 0); y=j*48; c=koyu('#b56a4a',R.uniform(.8,1.12)); d.rectangle((x+3,y+3,x+93,y+45),fill=c); [d.line((x+3,y+k,x+93,y+k),fill=koyu(c,.8),width=2) for k in (12,21,30,39)]
    return im
KUME['tuglaci']=('atlas',96,96,tuglaci,True,(1.0,1.0))
@bolge('atlas',128,64)
def taksi_seridi(w,h):
    im=Image.new('RGB',(w*2,h*2),(236,186,28)); d=ImageDraw.Draw(im); s=h/2
    for i in range(9):
        for j in range(2):
            if (i+j)%2: d.rectangle((i*s,h/2+j*s,i*s+s,h/2+j*s+s),fill=(24,24,24))
    return kir(im,.15,.1)
@bolge('atlas',96,96)
def can_simidi(w,h):
    im=Image.new('RGB',(w*3,h*3),(120,126,120)); d=ImageDraw.Draw(im); q=w*3; d.ellipse((8,8,q-8,q-8),fill=(232,226,210)); [d.pieslice((8,8,q-8,q-8),a,a+45,fill=(206,56,30)) for a in (22,112,202,292)]; d.ellipse((q*.3,q*.3,q*.7,q*.7),fill=(120,126,120)); return kenar(im,.1)
@bolge('atlas',192,256)
def kabin_ic(w,h): return kir(gecis(w,h,'#cfc6b0','#8f8672'),.2,.1)
@bolge('atlas',80,80)
def yaprak_tek(w,h):                                               # tek asma yaprağı (siluet geometriden gelir)
    W=w*4; im=gecis(W,W,'#8fb850','#5a8a34'); im=I(A(im)*(.82+.36*gur(W,W,70,3))[...,None]); d=ImageDraw.Draw(im)
    for a in (-1.25,-.62,0,.62,1.25): x,y=W/2+W*.52*math.sin(a),W*.86-W*.72*math.cos(a); d.line((W/2,W*.86,x,y),fill=(190,206,120),width=6); [d.line((W/2+(x-W/2)*t,W*.86+(y-W*.86)*t,W/2+(x-W/2)*t+k*W*.12,W*.86+(y-W*.86)*t-W*.12),fill=(150,178,92),width=3) for t in (.4,.65) for k in (-1,1)]
    return kenar(im,.35,40)
@bolge('atlas',160,107)
def bayrak(w,h):
    W,H=w*4,h*4; im=Image.new('RGB',(W,H),(206,18,32)); d=ImageDraw.Draw(im); cx,r=W*.36,H*.25; d.ellipse((cx-r,H/2-r,cx+r,H/2+r),fill=(250,248,244)); r2=H*.2; d.ellipse((cx+H*.0625-r2,H/2-r2,cx+H*.0625+r2,H/2+r2),fill=(206,18,32)); x=cx+H*.30; r3=H*.125; d.polygon([(x-(r3 if i%2==0 else r3*.382)*math.cos(i*math.pi/5),H/2+(r3 if i%2==0 else r3*.382)*math.sin(i*math.pi/5)) for i in range(10)],fill=(250,248,244)); X=np.arange(W)/W; return I(A(im)*(.88+.14*np.sin(X*11))[None,:,None])
@bolge('atlas',128,96)
def pirinc(w,h): return kir(gecis(w,h,'#e0bc62','#8a6420'),.25,0,30)
@bolge('atlas',128,160)
def ayna_cam(w,h):                                                 # düğün salonu aynalı cephe camı: mavi-altın yansıma
    a=A(gecis(w*2,h*2,'#8fbcd8','#e8dcc0')); X=np.arange(w*2)[None]; Y=np.arange(h*2)[:,None]; q=np.sin((X*.9+Y*.55+30*gur(w*2,h*2,90,2))/38); a*=(.92+.16*np.clip(q*3,-1,1)*.6)[...,None]; im=I(a); d=ImageDraw.Draw(im); d.polygon([(0,h*.9),(w*2,0),(w*2,h*.35),(0,h*1.3)],fill=None); d.rectangle((0,0,w*2-1,h*2-1),outline=(168,130,56),width=9); d.line((w,0,w,h*2),fill=(168,130,56),width=5); return im

# ===================================================================== ışıklı atlas: pencereler ve dükkân içleri
def perde(im,x0,y0,x1,y1,tur,r):
    w,h=x1-x0,y1-y0; 
    if w<4 or h<4: return
    b=A(im.crop((x0,y0,x1,y1))); x=np.arange(w)[None]; y=np.arange(h)[:,None]
    f=.80+.13*np.sin(x/w*r.uniform(26,40)+r.random()*6+.4*np.sin(y/h*3))+.07*np.sin(x/w*71+1)
    if tur=='tul':
        c=np.array([236,232,220])*f[...,None]; al=np.full((h,w),.80); dan=(y>h*.86); al=np.where(dan&((x//5+y//5)%2==0),.45,al)
    elif tur=='kadife': c=np.array(hx(r.choice(['#8c3b2e','#5b6b3c','#a47a34','#6a3a5a'])))*f[...,None]*1.15; ac=.30*w*(.75+.25*np.cos(y/h*3.1)); al=np.where((x<ac)|(x>w-ac),1,0)*1.
    elif tur=='stor': c=np.broadcast_to(np.array(hx(r.choice(['#d8c49a','#b8c4c0','#cfae8a'])),float)*(1-.12*(y/h)[...,None]),(h,w,3)); s=h*r.uniform(.35,.7); al=np.where(y<s,1.,0)*np.ones((1,w))
    elif tur=='gunluk': c=np.array([240,236,224])*f[...,None]; al=np.where(y>h*.46,.9,0)*np.ones((1,w))
    im.paste(I(b*(1-al[...,None])+c*al[...,None]),(x0,y0))
def cam_zemin(w,h,r,isik=False):
    a=A(gecis(w,h,'#4a4c4c','#2c2926' ) if not isik else gecis(w,h,'#c69a5a','#6a4a2c')); a*=(.8+.4*gur(w,h,90,2))[...,None]; return I(a)
def yansima(im,k=.16):
    w,h=im.size; m=Image.new('L',(w,h),0); d=ImageDraw.Draw(m); d.polygon([(0,h*.55),(w*.75,0),(w,0),(w,h*.12),(0,h*.85)],fill=int(255*k)); m=m.filter(ImageFilter.GaussianBlur(w*.03)); im.paste((190,214,232),(0,0),m); return im
def pencere_f(cerc,perdeler,bol,sira=None,esya=None,tohum=0,cam=None):
    def f(w,h):
        r=random.Random(tohum); W,H=w*2,h*2; im=cam_zemin(W,H,r); g=int(W*.045); 
        for p in perdeler: perde(im,g,g,W-g,H-g,p,r)
        d=ImageDraw.Draw(im)
        if esya=='cicek':
            for x in (W*.24,W*.5,W*.77):
                d.polygon([(x-24,H-g-46),(x+24,H-g-46),(x+17,H-g),(x-17,H-g)],fill=(170,84,48))
                for _ in range(26): X,Y=x+r.gauss(0,22),H-g-66+r.gauss(0,18); c=r.choice(['#3f7a34','#2f5f2a','#5b9440','#c8283c','#d8506a']); d.ellipse((X-9,Y-9,X+9,Y+9),fill=hx(c))
        im=yansima(im); d=ImageDraw.Draw(im); c=hx(cerc); ko,ac=koyu(c,.62),koyu(c,1.12)
        def cita(x0,y0,x1,y1): d.rectangle((x0,y0,x1,y1),fill=c); d.line((x0,y1,x1,y1),fill=ko,width=3); d.line((x1,y0,x1,y1),fill=ko,width=3); d.line((x0,y0,x0,y1),fill=ac,width=2)
        for x in bol: cita(W*x-g*.75,0,W*x+g*.75,H)
        for y in (sira or []): cita(0,H*y-g*.5,W,H*y+g*.5)
        cita(0,0,W,g); cita(0,H-g*1.2,W,H); cita(0,0,g,H); cita(W-g,0,W,H)
        return kenar(im,.35,8)
    return f
P_=[('pvc_tul','#eceae4',['tul'],(.5,),None,None),('pvc_cicek','#eceae4',['kadife','gunluk'],(.36,),None,'cicek'),('pvc_stor','#e6e4de',['stor'],(.5,),(.26,),None),('pvc_uclu','#eceae4',['tul','kadife'],(.33,.67),None,None),('kahve_tul','#6b4128',['tul'],(.5,),(.3,),None),
    ('ahsap_tul','#e2d9c4',['tul'],(.5,),(.32,.66),None),('ahsap_kadife','#7a4a2c',['kadife','gunluk'],(.5,),(.3,),'cicek'),('ahsap_yesil','#3f5a48',['gunluk'],(.5,),(.33,.66),None),('ahsap_bos','#8a7a66',['stor'],(.5,),(.33,.66),None),('giyotin','#f0eadb',['kadife','tul'],(),(.5,),None),('giyotin2','#5a2f22',['tul'],(.5,),(.5,),None)]
for i,(ad,c,p,b,s,e) in enumerate(P_): KUME['p_'+ad]=('isik',176 if ad!='pvc_uclu' else 256,256 if ad!='pvc_uclu' else 208,pencere_f(c,p,b,s,e,i+3),False,None)
KUME['p_balkon']=('isik',176,304,pencere_f('#eceae4',['tul'],(.5,),(.62,),None,31),False,None)
KUME['p_balkon_ahsap']=('isik',176,304,pencere_f('#6b4128',['tul'],(.5,),(.3,.66),None,33),False,None)
@bolge('isik',128,240)
def p_okul(w,h):                                                   # okul: yüksek, çok gözlü beyaz doğrama
    im=cam_zemin(w*2,h*2,R); perde(im,0,h,w*2,h*2,'gunluk',R); im=yansima(im); d=ImageDraw.Draw(im); c=(232,226,210)
    for i in range(4): x=i*(w*2-10)/3; d.rectangle((x,0,x+10,h*2),fill=c); d.line((x+10,0,x+10,h*2),fill=(130,122,108),width=3)
    for i in range(7): y=i*(h*2-10)/6; d.rectangle((0,y,w*2,y+(16 if i==3 else 8)),fill=c); d.line((0,y+9,w*2,y+9),fill=(130,122,108),width=2)
    return kenar(im,.4,10)
@bolge('isik',128,240)
def p_cami(w,h):                                                   # alçı şebekeli vitray
    W,H=w*2,h*2; im=Image.new('RGB',(W,H),(226,218,200)); d=ImageDraw.Draw(im); C=['#27508a','#8e3a30','#b98f3a','#35705a','#3a7d92']
    for j in range(16):
        for i in range(-1,9): x=i*32+(16 if j%2 else 0)+4; y=j*31+6; c=C[(i*2+j*3+(j//4))%5]; d.regular_polygon((x+14,y+12,15),6,fill=hx(c)); 
    im=I(A(im)*(.8+.35*gur(W,H,120,2))[...,None]); d=ImageDraw.Draw(im); d.rectangle((0,0,W-1,H-1),outline=(214,204,184),width=14); return kenar(im,.35,14)
def bas(im,x,y,s,ten='#cf9f76',sac='#2a201a',ust='#6a5a46',biyik=True,kasket=None,kol=True):
    """duvardaki çerçeve portresi (yalnız küçük); içeride insan çizilmez, oyunda NPC var"""
    if s>=20: return
    d=ImageDraw.Draw(im); d.rounded_rectangle((x-s*1.9,y+s*.9,x+s*1.9,y+s*6),s*.9,fill=hx(ust)); d.rectangle((x-s*.45,y+s*.5,x+s*.45,y+s*1.2),fill=koyu(ten,.8)); d.ellipse((x-s*.85,y-s*1.15,x+s*.85,y+s*1.0),fill=hx(ten)); d.pieslice((x-s*.95,y-s*1.3,x+s*.95,y+s*.5),180,360,fill=hx(kasket or sac))
    if kasket: d.ellipse((x-s*1.15,y-s*.55,x+s*1.0,y-s*.2),fill=koyu(kasket,.8))
    if biyik: d.rounded_rectangle((x-s*.45,y+s*.28,x+s*.45,y+s*.5),s*.1,fill=hx(sac))
def urun_raf(im,x0,y0,x1,y1,tur,r,ahsap='#8a6440'):
    d=ImageDraw.Draw(im); h=y1-y0; d.rectangle((x0,y0,x1,y1),fill=(44,34,26)); x=x0+3; P=['#c4281e','#e0a81c','#1f5aa6','#2c7a43','#efe8d8','#d8641c','#7a2c5a','#48a0b8','#e8c8a0']
    while x<x1-10:
        c=r.choice(P); n=r.randint(2,5)
        if tur=='karma': t=r.choice(['kutu','sise','teneke','paket'])
        else: t=tur
        for _ in range(n):
            if t=='sise':
                b=h*.2; 
                if x+b>x1: return
                u=h*.82; d.rounded_rectangle((x,y1-u*.72,x+b,y1-3),3,fill=koyu(c,.85)); d.rectangle((x+b*.33,y1-u,x+b*.67,y1-u*.7),fill=koyu(c,.7)); d.rectangle((x+1,y1-u*.5,x+b-1,y1-u*.24),fill=(240,234,214)); d.line((x+b*.2,y1-u*.7,x+b*.2,y1-5),fill=koyu(c,1.6),width=2)
            elif t=='teneke':
                b=h*.32
                if x+b>x1: return
                u=h*.55; d.rectangle((x,y1-u,x+b,y1-3),fill=hx(c)); d.rectangle((x,y1-u*.65,x+b,y1-u*.3),fill=koyu('#f2ead4',1)); d.line((x+b*.2,y1-u,x+b*.2,y1-3),fill=koyu(c,1.5),width=3); d.rectangle((x+b-3,y1-u,x+b,y1-3),fill=koyu(c,.5))
            else:
                b=h*(.42 if t=='kutu' else .3)
                if x+b>x1: return
                u=h*r.uniform(.72,.8); d.rectangle((x,y1-u,x+b,y1-3),fill=hx(c)); d.rectangle((x+b*.12,y1-u*.86,x+b*.88,y1-u*.56),fill=koyu('#f6eed8',1)); d.ellipse((x+b*.3,y1-u*.48,x+b*.7,y1-u*.12),fill=hx(r.choice(P))); d.line((x+b-1,y1-u,x+b-1,y1-3),fill=koyu(c,.45),width=2)
            x+=b+2
        x+=r.randint(1,5)
def raflar(im,x0,y0,x1,y1,n,tur,r,ahsap='#8a6440'):
    h=(y1-y0)/n
    for i in range(n): urun_raf(im,x0,int(y0+i*h),x1,int(y0+(i+1)*h)-7,tur if isinstance(tur,str) else tur[i%len(tur)],r); d=ImageDraw.Draw(im); y=int(y0+(i+1)*h); d.rectangle((x0-3,y-8,x1+3,y),fill=hx(ahsap)); d.line((x0-3,y-8,x1+3,y-8),fill=koyu(ahsap,1.5),width=2); golge(im,(x0,y,x1,y+12),.5,5)
def ic(w,h,duv,yer,s=2):
    W,H=w*s,h*s; im=I(A(ton(ph('white_plaster_02',(W,H)),duv,.9,1.4))*np.linspace(1.0,.74,H)[:,None,None]*(.86+.24*gur(W,H,150,3))[...,None]); y=int(H*.86); im.paste(ton(ph('wood_shutter').rotate(90).resize((W,W)).crop((0,0,W,H-y)),yer,.8),(0,y)); golge(im,(0,y-8,W,y+6),.6,9); return im,W,H
def tah(im,k,renk,foto='dark_wood',k_=.75):
    """dokulu ahşap/metal parça, gölgeli"""
    x0,y0,x1,y1=[int(v) for v in k]; w,h=x1-x0,y1-y0; golge(im,(x0-6,y0+8,x1+8,y1+10),.5,9); q=max(w,h); p=ton(ph(foto,(q,q)),renk,k_,1.2).crop((0,0,w,h)); p=I(A(p)*np.linspace(1.12,.8,h)[:,None,None]); im.paste(p,(x0,y0)); d=ImageDraw.Draw(im); d.line((x0,y0,x1,y0),fill=koyu(renk,1.6),width=3); d.rectangle((x0,y0,x1,y1),outline=koyu(renk,.5),width=2); return d
def bitir(im,lamba=()):
    W,H=im.size
    for x in lamba: im=isik_h(im,W*x,H*.02,H*.6,'#ffd890',.42)
    return kenar(im,.45,int(H*.07))
@bolge('isik',640,352)
def i_kahve(w,h):
    im,W,H=ic(w,h,'#c9b98c','#6a4a34'); d=ImageDraw.Draw(im); r=random.Random(5)
    d=tah(im,(0,H*.50,W,H*.86),'#4a5c46','wood_planks_grey'); [d.line((x,H*.5,x,H*.86),fill=(54,68,52),width=3) for x in range(0,W,38)]; d.rectangle((0,H*.485,W,H*.51),fill=(104,66,40))
    d=tah(im,(W*.03,H*.22,W*.27,H*.86),'#603e26'); raflar(im,int(W*.045),int(H*.25),int(W*.255),int(H*.52),2,'teneke',r); d=ImageDraw.Draw(im)     # çay ocağı
    d=tah(im,(W*.035,H*.56,W*.265,H*.86),'#a4a6a2','concrete_floor_02'); 
    for k in (.09,.16,.22): d.ellipse((W*k-26,H*.44,W*k+26,H*.52+18),fill=(196,200,202)); d.ellipse((W*k-17,H*.38,W*k+17,H*.45),fill=(176,180,184)); d.ellipse((W*k-16,H*.46,W*k-6,H*.52),fill=(240,244,246))
    # bayrak, çerçeve, saat, takvim, tv
    d.rectangle((W*.31,H*.08,W*.44,H*.24),fill=(200,24,32)); d.ellipse((W*.335,H*.115,W*.385,H*.205),fill=(250,250,250)); d.ellipse((W*.347,H*.125,W*.39,H*.196),fill=(200,24,32)); yil=W*.402,H*.16; d.regular_polygon((yil[0],yil[1],12),5,fill=(250,250,250))
    d.rectangle((W*.48,H*.06,W*.555,H*.28),fill=(150,110,44)); d.rectangle((W*.487,H*.075,W*.548,H*.265),fill=(206,196,170)); bas(im,W*.517,H*.15,17,'#d9b48c','#8a7a5a','#22242a',False); d=ImageDraw.Draw(im)
    d.ellipse((W*.60,H*.08,W*.655,H*.08+W*.055),fill=(240,236,224),outline=(90,50,30),width=9); d.line((W*.6275,H*.132,W*.6275,H*.1),fill=(20,20,20),width=4); d.line((W*.6275,H*.132,W*.641,H*.14),fill=(20,20,20),width=4)
    d.rectangle((W*.72,H*.06,W*.93,H*.27),fill=(24,24,26)); d.rectangle((W*.728,H*.075,W*.922,H*.255),fill=(62,140,70)); d.line((W*.825,H*.075,W*.825,H*.255),fill=(220,240,220),width=3); d.ellipse((W*.805,H*.13,W*.845,H*.2),outline=(220,240,220),width=3)
    for x,y,k,c,b in ((.36,.52,'#6b6458','#7a5236',True),(.46,.54,None,'#4c6a86',True),(.60,.52,'#4a4e56','#5a5244',True),(.72,.55,None,'#9a4038',True),(.86,.52,'#7a6a4a','#6c7a5a',True)): bas(im,W*x,H*y,30,ust=c,kasket=k,sac=r.choice(['#d8d4ca','#2a201a','#8a867c']))
    d=ImageDraw.Draw(im)
    for x in (.33,.50,.58,.75,.83,.985):                                  # tahta sandalyeler
        for q in (-20,20): d.rectangle((W*x+q-4,H*.56,W*x+q+4,H*.93),fill=(74,44,26))
        [d.rectangle((W*x-22,H*y,W*x+22,H*y+9),fill=(104,64,38)) for y in (.57,.62)]; d.rectangle((W*x-26,H*.74,W*x+26,H*.765),fill=(128,84,50))
    for x in (.41,.66,.9): d=tah(im,(W*(x-.075),H*.70,W*(x+.075),H*.735),'#2c6846','wood_planks_grey'); d.rectangle((W*(x-.01),H*.735,W*(x+.01),H*.92),fill=(70,46,30)); [d.rectangle((W*(x+k),H*.66,W*(x+k)+13,H*.70),fill=(184,60,20)) for k in (-.06,.03)]
    return bitir(im.filter(ImageFilter.GaussianBlur(1.6)),(.2,.52,.85))
@bolge('isik',384,288)
def bugu(w,h):                                                     # buğulu camekân: içeriden sızan sarı ışık, akan damlalar, silinmiş el izi
    W,H=w*2,h*2; k=Image.new('RGB',(W,H)); k=i_kahve(640,352).resize((int(H*1.82),H)).crop((int(H*.55),0,int(H*.55)+W,H)).filter(ImageFilter.GaussianBlur(15)); y=np.linspace(0,1,H)[:,None]; m=np.clip(.35+.55*y+.25*(gur(W,H,160,3)-.5),0,.9)
    sil=Image.new('L',(W,H),0); d=ImageDraw.Draw(sil); [d.ellipse((W*.62+i*22-46,H*.42+18*math.sin(i)-46,W*.62+i*22+46,H*.42+18*math.sin(i)+46),fill=235) for i in range(8)]; m*=1-.75*np.asarray(sil.filter(ImageFilter.GaussianBlur(9)))/255.
    for _ in range(60):
        x=R.randrange(3,W-4); y0=R.randrange(int(H*.2),int(H*.8)); y1=min(H,y0+R.randrange(40,220)); m[y0:y1,x:x+R.choice((2,3))]*=.35
    m=m[...,None]; return kenar(I(A(k)*(1-m)+np.array([206,206,192])*m),.35,16)
@bolge('isik',512,320)
def i_bakkal(w,h):
    im,W,H=ic(w,h,'#d8d2bc','#8a7c68'); r=random.Random(9); raflar(im,12,int(H*.08),int(W*.60),int(H*.84),5,['karma','teneke','kutu','sise','karma'],r); d=ImageDraw.Draw(im)
    d.rectangle((W*.64,H*.10,W*.97,H*.86),fill=(214,220,222)); raflar(im,int(W*.665),int(H*.15),int(W*.945),int(H*.82),4,'sise',r,'#aeb6ba'); d=ImageDraw.Draw(im); d.rectangle((W*.64,H*.10,W*.97,H*.145),fill=(24,92,170)); yazi(d,(W*.805,H*.122),'SOĞUK İÇECEK',26,'#ffffff'); d.line((W*.8,H*.15,W*.8,H*.84),fill=(150,158,162),width=6)
    for i in range(7): x=W*(.05+.08*i); d.line((x,0,x,H*.09),fill=(120,110,90),width=2); d.ellipse((x-16,H*.05,x+16,H*.14),fill=hx(r.choice(['#b0503a','#c8a070','#a03028'])))
    return bitir(im,(.25,.75))
@bolge('isik',448,320)
def i_berber(w,h):
    im,W,H=ic(w,h,'#cfe0dc','#b8b2a4'); d=ImageDraw.Draw(im)
    for i in (0,1):
        x=W*(.06+.47*i); q=W*.40; g=gecis(int(q),int(H*.42),'#b9d2dc','#7e98a2'); im.paste(g,(int(x),int(H*.10))); d.rectangle((x,H*.10,x+q,H*.52),outline=(180,140,60),width=9); 
        [d.ellipse((x+q*k-13,H*.045,x+q*k+13,H*.045+26),fill=(255,244,200)) for k in (.1,.3,.5,.7,.9)]
        d.rectangle((x,H*.56,x+q,H*.61),fill=(238,234,226)); [d.rounded_rectangle((x+16+k*29,H*.56-R.randrange(34,62),x+34+k*29,H*.56),4,fill=hx(R.choice(['#1c6ab0','#c8281e','#e8b81c','#2c8a58','#f0ece0','#7a3a8a']))) for k in range(11)]
        cx=x+q*.5; d.rounded_rectangle((cx-62,H*.50,cx+62,H*.78),18,fill=(150,30,28)); d.rounded_rectangle((cx-40,H*.40,cx+40,H*.49),12,fill=(120,22,22)); d.rectangle((cx-84,H*.66,cx-60,H*.80),fill=(206,206,206)); d.rectangle((cx+60,H*.66,cx+84,H*.80),fill=(206,206,206)); d.rectangle((cx-14,H*.80,cx+14,H*.93),fill=(190,190,190)); d.ellipse((cx-58,H*.9,cx+58,H*.96),fill=(170,170,170))
    bas(im,W*.70,H*.30,30,ust='#f2f2ee',sac='#201812'); return bitir(im,(.27,.74))
@bolge('isik',448,320)
def i_kuyumcu(w,h):
    im,W,H=ic(w,h,'#6a1420','#3a0c12'); d=ImageDraw.Draw(im); n=4
    for j in range(n):
        y0=H*(.05+.225*j); d.rectangle((14,y0,W-14,y0+H*.19),fill=(112,20,34)); 
        for i in range(9):
            x=W*(.07+.107*i); y=y0+H*.03
            if j%2==0: # gerdanlık büstü
                d.polygon([(x-34,y0+H*.18),(x-28,y+34),(x-12,y+8),(x+12,y+8),(x+28,y+34),(x+34,y0+H*.18)],fill=(60,8,16)); [d.ellipse((x+25*math.cos(a)-5,y+34+34*math.sin(a)-5,x+25*math.cos(a)+5,y+34+34*math.sin(a)+5),fill=(255,206,84)) for a in np.linspace(0.05,3.1,11)]; d.ellipse((x-11,y+62,x+11,y+86),fill=(255,220,110))
            else: [d.ellipse((x-30,y+k*13,x+30,y+k*13+30),outline=(255,200+R.randrange(30),80),width=6) for k in range(6)]
        d.rectangle((8,y0+H*.19,W-8,y0+H*.205),fill=(228,186,80)); im=isik_h(im,W*.5,y0,W*.45,'#ffc850',.28); d=ImageDraw.Draw(im)
    return bitir(im,(.2,.5,.8))
@bolge('isik',448,320)
def i_doviz(w,h):
    im,W,H=ic(w,h,'#d9dee0','#9a9688'); d=ImageDraw.Draw(im); d.rectangle((0,H*.05,W,H*.17),fill=(12,54,110)); yazi(d,(W/2,H*.11),'DÖVİZ  ·  ALTIN  ·  HAVALE',46,'#ffd84a')
    for i in range(3): x=W*(.04+.325*i); d.rectangle((x,H*.22,x+W*.27,H*.60),fill=(170,196,206),outline=(90,98,104),width=8); bas(im,x+W*.135,H*.37,32,ust=['#2c3e5c','#6a2c3a','#e6e2d6'][i],biyik=i!=1,sac=['#1c1612','#5a3420','#8a867c'][i]); d=ImageDraw.Draw(im); d.rectangle((x+W*.07,H*.55,x+W*.2,H*.60),fill=(24,28,32)); yazi(d,(x+W*.135,H*.25),'GİŞE %d'%(i+1),26,'#12304e')
    d=tah(im,(0,H*.60,W,H*.88),'#7a5434'); [d.rectangle((W*(.02+.245*i),H*.64,W*(.225+.245*i),H*.84),outline=(84,54,32),width=6) for i in range(4)]; return bitir(im,(.17,.5,.83))
@bolge('isik',256,320)
def kur(w,h):                                                      # kur panosu (kurmaca kurlar)
    W,H=w*3,h*3; im=Image.new('RGB',(W,H),(14,15,18)); d=ImageDraw.Draw(im); d.rectangle((0,0,W,110),fill=(12,54,120)); yazi(d,(W/2,56),'GÜNLÜK KURLAR',78,'#ffffff',en=W*.9); yazi(d,(W*.63,140),'ALIŞ',42,'#9fd0ff','BebasNeue-Regular'); yazi(d,(W*.86,140),'SATIŞ',42,'#9fd0ff','BebasNeue-Regular')
    for i,(b,k,a,s) in enumerate((('#1c3c8c','EURO','47,85','48,10'),('#2c7a43','DOLAR','41,20','41,45'),('#b81e1e','FRANK','51,30','51,90'),('#1c3c8c','STERLİN','55,10','55,75'),('#c8a01c','GRAM','5.420','5.485'),('#c8a01c','ÇEYREK','8.860','8.990'),('#c8a01c','TAM','35.300','35.900'))):
        y=170+i*110; d.rectangle((14,y,W-14,y+98),fill=(26,28,34)); d.rectangle((26,y+22,92,y+76),fill=hx(b)); yazi(d,(108,y+50),k,62,'#f4f0e0','BebasNeue-Regular',capa='lm'); yazi(d,(W*.63,y+50),a,68,'#ff3c2a','BebasNeue-Regular'); yazi(d,(W*.86,y+50),s,68,'#4cff5a','BebasNeue-Regular')
    d.rectangle((0,0,W-1,H-1),outline=(120,124,130),width=12); return im
@bolge('isik',448,320)
def i_emlak(w,h):
    im,W,H=ic(w,h,'#e4dcc6','#8f6e4c'); d=ImageDraw.Draw(im); d.rectangle((W*.05,H*.05,W*.62,H*.55),fill=(172,196,190),outline=(120,78,42),width=12)
    for i in range(6): d.line((W*(.05+.1*i),H*.05,W*(.02+.12*i),H*.55),fill=(236,232,214),width=9)
    for i in range(4): d.line((W*.05,H*(.13+.12*i),W*.62,H*(.10+.13*i)),fill=(236,232,214),width=9)
    d.polygon([(W*.40,H*.05),(W*.62,H*.05),(W*.62,H*.28)],fill=(70,130,176)); [d.ellipse((W*x,H*y,W*x+16,H*y+16),fill=(200,30,30)) for x,y in ((.12,.2),(.24,.34),(.35,.24),(.47,.42),(.2,.46))]
    raflar(im,int(W*.67),int(H*.08),int(W*.96),int(H*.6),3,'kutu',random.Random(3)); d=ImageDraw.Draw(im); bas(im,W*.36,H*.50,38,ust='#39424e',sac='#3a2c22'); d=ImageDraw.Draw(im); tah(im,(W*.10,H*.70,W*.66,H*.92),'#6e4426'); d=tah(im,(W*.08,H*.67,W*.68,H*.71),'#8c5a34'); d.rectangle((W*.14,H*.52,W*.26,H*.67),fill=(30,32,36)); return bitir(im,(.4,.8))
def ilan(d,x,y,b,u,r):
    c=r.choice(['#f4efdc','#fff6b0','#f4efdc','#ffd0c0']); d.rectangle((x+3,y+4,x+b+3,y+u+4),fill=(60,50,40)); d.rectangle((x,y,x+b,y+u),fill=hx(c)); t=r.choice(['SATILIK','KİRALIK','SATILIK','DEVREN']); d.rectangle((x,y,x+b,y+u*.2),fill=hx('#c4161c' if t!='KİRALIK' else '#14548c')); yazi(d,(x+b/2,y+u*.1),t,u*.16,'#ffffff',en=b*.85)
    s=r.choice(['#8fb6cc','#c8b89a']); d.rectangle((x+b*.1,y+u*.25,x+b*.9,y+u*.6),fill=hx(s)); e=r.choice(['#b05a3c','#d0a24a','#6e8f9c']); d.rectangle((x+b*.3,y+u*.36,x+b*.68,y+u*.6),fill=hx(e)); [d.rectangle((x+b*(.35+.11*k),y+u*(.4+.1*j),x+b*(.40+.11*k),y+u*(.46+.1*j)),fill=(240,236,214)) for k in range(3) for j in range(2)]
    yazi(d,(x+b/2,y+u*.71),r.choice(['3+1 HALİÇ MANZARALI','2+1 MASRAFSIZ','ARA KAT · KOMBİLİ','1+1 ESKİ RUM EVİ','KÖŞE DÜKKÂN']),u*.09,'#22201c','BebasNeue-Regular',en=b*.88); yazi(d,(x+b/2,y+u*.87),r.choice(['4.250.000 TL','18.500 TL','6.900.000 TL','25.000 TL']),u*.14,'#b81e1e','BebasNeue-Regular',en=b*.88)
@bolge('isik',256,256)
def ilanlar(w,h):
    im=Image.new('RGB',(w*3,h*3),(120,132,132)); d=ImageDraw.Draw(im); r=random.Random(4)
    for j in range(3):
        for i in range(3): ilan(d,16+i*250+r.randint(-4,4),14+j*250+r.randint(-4,4),222,226,r)
    return im
@bolge('isik',640,352)
def i_lokanta(w,h):
    im,W,H=ic(w,h,'#e6d8b8','#7a5a42'); d=ImageDraw.Draw(im); s=30
    for j in range(int(H*.42/s)):
        for i in range(W//s+1): d.rectangle((i*s,j*s+H*.0,i*s+s-2,j*s+s-2),fill=koyu('#efe9da' if (i+j)%5 else '#7fa9a4',R.uniform(.92,1)))
    d.rectangle((W*.03,H*.05,W*.28,H*.34),fill=(30,38,34),outline=(120,78,42),width=8); [yazi(d,(W*.155,H*(.085+.045*i)),t,24,'#f2f0e6','KaushanScript-Regular') for i,t in enumerate(('Mercimek','Kuru – Pilav','Karnıyarık','Tas Kebabı','Sütlaç','Ayran'))]
    raflar(im,int(W*.33),int(H*.10),int(W*.80),int(H*.36),2,['teneke','sise'],random.Random(12)); d=ImageDraw.Draw(im); [(d.line((W*x,H*.38,W*x,H*.42),fill=(90,90,90),width=3),d.ellipse((W*x-17,H*.42,W*x+17,H*.42+34),fill=(176,120,70))) for x in np.linspace(.36,.78,9)]
    # döner
    d.rectangle((W*.84,H*.14,W*.95,H*.60),fill=(150,152,150)); d.polygon([(W*.86,H*.18),(W*.93,H*.18),(W*.912,H*.56),(W*.88,H*.56)],fill=(150,84,44)); [d.line((W*.86+k*8,H*.18,W*.88+k*4,H*.56),fill=koyu('#96542c',R.uniform(.7,1.4)),width=5) for k in range(11)]
    d=tah(im,(0,H*.52,W,H*.90),'#b9bbb8','concrete_floor_02'); d.rectangle((0,H*.50,W,H*.535),fill=(236,238,236))
    for i in range(9): x=W*(.02+.108*i); c=['#a8421c','#e8dcb8','#7a3a1c','#c86a1c','#4f7a2c','#b8301c','#d8b868','#5a2c18','#f0ead8'][i]; d.rectangle((x,H*.55,x+W*.095,H*.70),fill=(120,122,120)); d.rectangle((x+7,H*.565,x+W*.095-7,H*.685),fill=hx(c)); [d.ellipse((X,Y,X+15,Y+11),fill=koyu(c,R.uniform(.7,1.35))) for X,Y in [(x+8+R.random()*(W*.095-32),H*.57+R.random()*H*.09) for _ in range(26)]]
    return bitir(im,(.15,.45,.78))
@bolge('isik',384,288)
def i_genel(w,h):                                                  # taksi/iskele/lobi: sade iç
    im,W,H=ic(w,h,'#d2c9a8','#7c7060'); d=ImageDraw.Draw(im); d=tah(im,(0,H*.5,W,H*.86),'#5c787a','wood_planks_grey'); d.rectangle((W*.08,H*.10,W*.36,H*.42),fill=(238,232,214),outline=(100,70,44),width=7); [d.line((W*.11,H*(.15+.045*i),W*.33-R.randrange(40),H*(.15+.045*i)),fill=(60,70,110),width=4) for i in range(6)]
    d.ellipse((W*.44,H*.12,W*.54,H*.12+W*.1),fill=(240,236,224),outline=(40,40,40),width=7); d.rectangle((W*.62,H*.10,W*.92,H*.40),fill=(176,36,34)); yazi(d,(W*.77,H*.25),'ÇAY VAR',58,'#fff3d0','Lobster-Regular',en=W*.26); bas(im,W*.30,H*.56,34,ust='#5a6a7c',kasket='#4a4e56'); bas(im,W*.68,H*.58,34,ust='#8a5236',sac='#8a867c'); return bitir(im,(.3,.75))
@bolge('isik',512,256)
def i_dugun(w,h):
    im,W,H=ic(w,h,'#7c2a44','#5a1c2c'); d=ImageDraw.Draw(im); [d.polygon([(i*W/10,0),(i*W/10+34,0),(i*W/10+20,H*.86),(i*W/10-6,H*.86)],fill=(142,52,78)) for i in range(11)]; d.polygon([(W*.36,H),(W*.64,H),(W*.56,H*.55),(W*.44,H*.55)],fill=(176,22,34)); 
    for x in (.18,.5,.82):
        d.line((W*x,0,W*x,H*.12),fill=(230,190,90),width=5)
        for j in range(3): [d.ellipse((W*x+(k-3)*24*(1-.25*j)-9,H*(.12+.07*j),W*x+(k-3)*24*(1-.25*j)+9,H*(.12+.07*j)+22),fill=(255,240,190)) for k in range(7)]
        im=isik_h(im,W*x,H*.18,H*.5,'#ffd070',.55); d=ImageDraw.Draw(im)
    [(d.rounded_rectangle((W*x-34,H*.42,W*x+34,H*.76),14,fill=(226,184,84)),d.rounded_rectangle((W*x-26,H*.45,W*x+26,H*.62),10,fill=(236,228,214)),d.rectangle((W*x-34,H*.62,W*x+34,H*.70),fill=(236,228,214))) for x in (.46,.54)]; return bitir(im)
@bolge('isik',64,64)
def lamba(w,h): return isik_h(Image.new('RGB',(w,h),(255,222,150)),w/2,h/2,w*.5,'#ffffff',.9)
@bolge('isik',48,48)
def beyaz_isik(w,h): return Image.new('RGB',(w,h),(238,246,250))
@bolge('isik',48,48)
def neon_pembe(w,h): return Image.new('RGB',(w,h),(255,70,150))
@bolge('isik',48,48)
def neon_mavi(w,h): return Image.new('RGB',(w,h),(70,190,255))
@bolge('isik',48,48)
def neon_sari(w,h): return Image.new('RGB',(w,h),(255,206,70))
@bolge('isik',48,48)
def neon_kirmizi(w,h): return Image.new('RGB',(w,h),(240,44,36))
@bolge('isik',176,80)
def taksi_kutu(w,h):
    im=Image.new('RGB',(w*3,h*3),(250,200,30)); d=ImageDraw.Draw(im); yazi(d,(w*1.5,h*1.5),'TAKSİ',210,'#141414',en=w*2.7); d.rectangle((4,4,w*3-4,h*3-4),outline=(20,20,20),width=12); return im
@bolge('isik',176,176)
def altin_tepsi(w,h):
    im=Image.new('RGB',(w*2,h*2),(96,14,26)); d=ImageDraw.Draw(im)
    for j in range(6):
        for i in range(6): x,y=30+i*58,30+j*58; d.ellipse((x-22,y-22,x+22,y+22),outline=(255,204,84),width=8); d.arc((x-22,y-22,x+22,y+22),200,280,fill=(255,250,210),width=8)
    return isik_h(im,w,h,w*1.2,'#ffcc55',.3)
@bolge('isik',256,96)
def vitrin_yemek(w,h):
    im=Image.new('RGB',(w*3,h*3),(196,198,196)); d=ImageDraw.Draw(im)
    for i in range(6):
        x=10+i*126; c=['#a8421c','#efe4c4','#6a3018','#c8761c','#4f7a2c','#b8301c'][i]; d.rectangle((x,16,x+114,h*3-16),fill=(110,112,110)); d.rectangle((x+8,26,x+106,h*3-26),fill=hx(c))
        for _ in range(90): X,Y=x+14+R.random()*78,30+R.random()*(h*3-74); r=R.uniform(5,13); d.ellipse((X,Y,X+r,Y+r),fill=koyu(c,R.uniform(.65,1.4)))
    return im
@bolge('isik',128,240)
def p_kemer(w,h):                                                  # kemerli dükkân/otel camı, ince siyah doğrama
    im=i_genel(384,288).resize((int(h*2.6),h*2)).crop((60,0,60+w*2,h*2)).filter(ImageFilter.GaussianBlur(3)); im=yansima(im,.3); d=ImageDraw.Draw(im); [d.rectangle((x-5,0,x+5,h*2),fill=(34,30,28)) for x in (4,w,w*2-4)]; [d.rectangle((0,y-5,w*2,y+5),fill=(34,30,28)) for y in (4,h*.62,h*1.3,h*2-5)]; return im

# ===================================================================== yaprak/dantel (alfa kesme)
def yaprak_b(w,h,tur):
    s=2; im=Image.new('RGBA',(w*s,h*s),(70,104,40,0)); d=ImageDraw.Draw(im); r=random.Random(len(tur)*7)
    n=dict(asma=210,sarmasik=230,sardunya=150,cam=0)[tur]
    if tur in('asma','sarmasik'): 
        for k in range(5): x=r.random()*w*s; y=0; [d.line((x,y,x:=x+r.gauss(0,16),y:=y+h*s/14),fill=(92,66,40,255),width=7) for _ in range(12)]
    for i in range(n):
        if tur=='sardunya': x,y=w*s*(.5+r.gauss(0,.17)),h*s*(.58+r.gauss(0,.16))
        else: x,y=w*s*(.5+r.uniform(-.44,.44)),h*s*(.5+r.uniform(-.45,.44))
        if tur=='asma' and math.hypot((x/w/s-.5)*2,(y/h/s-.5)*2)>r.uniform(.72,1.0): continue
        b=r.uniform(19,32) if tur!='sardunya' else r.uniform(12,20); t=i/n; c=koyu(r.choice(['#4f7f2c','#5f9434','#3d6a26','#7aa53e']),.55+.6*t); a=r.random()*6.28
        if tur=='sardunya' and r.random()<.28: c=koyu('#d02840',.7+.5*t); b*=.62
        p=[(x+b*(1 if k%2==0 else .62)*math.cos(a+k*math.pi/5),y+b*(1 if k%2==0 else .62)*math.sin(a+k*math.pi/5)) for k in range(10)]; d.polygon([(X+2,Y+4) for X,Y in p],fill=koyu(c,.5)+(255,)); d.polygon(p,fill=c+(255,)); d.line((x,y,x+b*.8*math.cos(a),y+b*.8*math.sin(a)),fill=koyu(c,1.35)+(255,),width=2)
    if tur=='asma':
        for _ in range(5): x,y=w*s*r.uniform(.25,.75),h*s*r.uniform(.45,.75); [d.ellipse((x+dx-7,y+dy-7,x+dx+7,y+dy+7),fill=(koyu('#5a2c5c',r.uniform(.7,1.3)))+(255,)) for dx,dy in [(r.gauss(0,9),k*5) for k in range(10)]]
    a=np.asarray(im).copy(); a[...,3]=np.where(a[...,3]>100,255,0); return Image.fromarray(a)
KUME['asma']=('yaprak',384,384,lambda w,h:yaprak_b(w,h,'asma'),False,None); KUME['sarmasik']=('yaprak',256,512,lambda w,h:yaprak_b(w,h,'sarmasik'),False,None); KUME['sardunya']=('yaprak',192,192,lambda w,h:yaprak_b(w,h,'sardunya'),False,None)
@bolge('yaprak',384,192)
def ferforje(w,h):                                                 # balkon demiri: kıvrımlı
    s=3; im=Image.new('RGBA',(w*s,h*s),(40,42,42,0)); d=ImageDraw.Draw(im); c=(44,46,46,255); W,H=w*s,h*s; d.rectangle((0,8,W,30),fill=c); d.rectangle((0,H-34,W,H-14),fill=c); d.rectangle((0,H*.24,W,H*.24+12),fill=c); n=12
    for i in range(n): x=(i+.5)*W/n; d.rectangle((x-6,10,x+6,H-14),fill=c); 
    for i in range(0,n,2): x=(i+1)*W/n; r=W/n*.42; d.ellipse((x-r,H*.32,x+r,H*.32+2*r),outline=c,width=11); d.ellipse((x-r,H*.62,x+r,H*.62+2*r),outline=c,width=11); d.arc((x-r*.5,H*.42,x+r*.5,H*.42+r*2.6),90,270,fill=c,width=10); 
    for i in range(n): x=i*W/n; d.ellipse((x-12,H*.125,x+12,H*.125+24),fill=c)
    a=np.asarray(im.resize((w,h),1)).copy(); a[...,3]=np.where(a[...,3]>90,255,0); a[...,:3]=(46,48,48); a[...,:3]=(a[...,:3]*(.8+.5*gur(w,h,20,2))[...,None]).astype('u1'); return Image.fromarray(a)
@bolge('yaprak',128,192)
def dantel(w,h):
    a=np.zeros((h,w,4),'u1'); a[...,:3]=(236,232,220); x=np.arange(w)[None]; y=np.arange(h)[:,None]; a[...,3]=np.where(((x//6+y//6)%2==0)|(y<14)|((y//24)%3==0),255,0); return Image.fromarray(a)

if __name__=='__main__':
    os.makedirs(CIKTI,exist_ok=True); s=sys.argv[1:] or ['duvar','atlas','isik','yaprak']
    if 'duvar' in s: duvarlar()
    if 'atlas' in s: atlas_yaz('atlas','ozl_atlas')
    if 'isik' in s: atlas_yaz('isik','ozl_vitrin_isik',(40,36,32))
    if 'yaprak' in s: atlas_yaz('yaprak','ozl_yaprak_kes',(70,96,44,0),'RGBA')
