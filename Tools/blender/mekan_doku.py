"""İç mekân dokuları (sistem python3 + PIL/numpy). python3 Tools/blender/mekan_doku.py
Çıktı: Assets/Textures/ic/{ic_esya,ic_kes,ic_isik}.png hazır; oda dokuları (ic_kahvehane, ic_hala, ic_bakkal, ic_dugun, ic_sinir) ham hâlde
/root/almanci_kaynak/ic/ham_*.png olur, mekanlar.py bunlara ışık/AO pişirip Assets/Textures/ic/ altına yazar. UV adresleri: /root/almanci_kaynak/ic/uv.json
ic_kadir de aynı yolla çıkar. Tek başına: mekan_doku.py kadir | mekan_doku.py soz (esy_soz.png, kız isteme eşyaları)."""
import os, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
KOK=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..')); IS='/root/almanci_kaynak/ic'; PH='/root/almanci_kaynak/ph/ic'; CIK=os.path.join(KOK,'Assets/Textures/ic'); os.makedirs(CIK,exist_ok=True)
F1=os.path.join(KOK,'Assets/Resources/Arayuz/YaziKalin.ttf'); LS='/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'; SE='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'; IT='/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf'
UV={}; sin,cos,pi=math.sin,math.cos,math.pi

# ------------------------------------------------ temel
def c(*r): return np.array(r,float)/255
def pil(a): return Image.fromarray((np.clip(a,0,1)*255+.5).astype('uint8'))
def dizi(i): return np.asarray(i.convert('RGB'),float)/255
def gur(h,w,ol,t=0,ok=4):
    """Kesirli gürültü 0..1; ol: en iri lekenin piksel boyu."""
    g=np.random.default_rng(t); o=np.zeros((h,w)); a=1; s=0
    for k in range(ok):
        n=max(2,int(math.ceil(max(h,w)/max(ol/2**k,1.01)))+2); m=Image.fromarray(g.random((n,n)).astype('f4')).resize((max(h,w),)*2,Image.BICUBIC); o+=a*np.asarray(m)[:h,:w]; s+=a; a*=.55
    o/=s; return np.clip((o-.5)*1.7+.5,0,1)
def ph(ad,w,h=None,renk=None,guc=1,kir=1,don=0):
    """Fotoğraf dokusu; renk verilirse yalnız ışık-gölge dokusu kullanılır. kir: kaç kat tekrar / kırpma oranı."""
    h=h or w; i=Image.open(f'{PH}/{ad}.jpg').convert('RGB')
    if don: i=i.transpose(Image.ROTATE_90)
    n=max(1,int(round(max(w,h)*kir))); i=i.resize((n,n),Image.LANCZOS); a=dizi(i); a=np.tile(a,(h//n+1,w//n+1,1))[:h,:w]
    if renk is None: return a
    l=a.mean(2); l=l/l.mean(); return np.clip(np.asarray(renk)*(1+guc*(l-1))[...,None],0,1)
def kar(a,b,m): m=m[...,None] if np.ndim(m)==2 else m; return a*(1-m)+b*m
def esik(x,a,b): return np.clip((x-a)/(b-a),0,1)
def leke(a,renk,t,ol=90,es=.6,g=.5): return kar(a,np.asarray(renk),esik(gur(*a.shape[:2],ol,t),es,es+.42)*g)
def tane(a,g=.02,t=0): return np.clip(a+np.random.default_rng(t).normal(0,g,a.shape[:2])[...,None],0,1)
def soluk(a,g=.25,t=0):
    """Eski baskı: kontrast düşer, sararır, kenar kararır."""
    h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w]; v=((x/w-.5)**2+(y/h-.5)**2)*.7; a=a*(1-g*.5)+c(226,200,150)*g*.5; return tane(np.clip(a*(1-v*g*2)[...,None],0,1)*(.93+.1*gur(h,w,60,t))[...,None],.018,t)
def sepya(a,g=1): l=a@np.array([.3,.55,.15]); l=np.clip((l-.12)*1.2,0,1); s=np.stack([l**.85*.98,l*.86,l**1.15*.66],2); return a*(1-g)+s*g
class Ciz:
    """Üst örneklemeli çizim; koordinatlar 0..W,0..H (H=W*oran) birim."""
    def __init__(s,w,h,zemin,k=2): s.k=k; s.w,s.h=w,h; s.i=Image.new('RGB',(w*k,h*k),zemin) if not isinstance(zemin,np.ndarray) else pil(zemin).resize((w*k,h*k),Image.BICUBIC); s.d=ImageDraw.Draw(s.i)
    def q(s,p): return [v*s.k for v in p]
    def kut(s,x,y,w,h,r,e=0,cz=None,cw=1): s.d.rounded_rectangle(s.q((x,y,x+w,y+h)),e*s.k,r,cz,int(cw*s.k))
    def cok(s,p,r): s.d.polygon([(a*s.k,b*s.k) for a,b in p],r)
    def cgi(s,p,r,w=1): s.d.line([(a*s.k,b*s.k) for a,b in p],r,max(1,int(w*s.k)),joint='curve')
    def dai(s,x,y,r,renk,ry=None,cz=None,cw=1): ry=ry or r; s.d.ellipse(s.q((x-r,y-ry,x+r,y+ry)),renk,cz,int(cw*s.k))
    def yaz(s,t,x,y,boy,renk,f=F1,capa='mm',en=None,kon=None):
        fo=ImageFont.truetype(f,int(boy*s.k))
        if en:
            while fo.getlength(t)>en*s.k: boy*=.96; fo=ImageFont.truetype(f,int(boy*s.k))
        s.d.text((x*s.k,y*s.k),t,renk,fo,capa,stroke_width=int(kon[1]*s.k) if kon else 0,stroke_fill=kon[0] if kon else None)
    def son(s,bul=0): i=s.i.resize((s.w,s.h),Image.LANCZOS); return dizi(i.filter(ImageFilter.GaussianBlur(bul)) if bul else i)

# ------------------------------------------------ yerleştirici
class Atlas:
    def __init__(s,ad,boy,pay=3,alfa=False): s.ad=ad; s.b=boy; s.pay=pay; s.im=np.zeros((boy,boy,4 if alfa else 3)); s.im[...,:3]=.5; s.bos=[(0,0,boy,boy)]; UV[ad]={'_boy':boy}
    def koy(s,ad,a,fiz=None,don=None):
        """a: piksel dizisi. fiz: (en,boy) metre. En küçük artık alana yerleştirir; gerekirse 90° çevirir."""
        p=s.pay; h,w=a.shape[:2]; en=None
        for r in ((0,1) if don is None else (don,)):
            W,H=((w,h) if not r else (h,w)); W+=2*p; H+=2*p
            for (x,y,bw,bh) in s.bos:
                if W<=bw and H<=bh:
                    k=(min(bw-W,bh-H),y)
                    if en is None or k<en[0]: en=(k,x,y,W,H,r)
        if en is None: raise RuntimeError(f'{s.ad}: yer yok {ad} {w}x{h}')
        _,x,y,W,H,r=en; b=np.rot90(a) if r else a; b=np.pad(b,((p,p),(p,p),(0,0)),'edge'); s.im[y:y+H,x:x+W]=b; y2=[]
        for (bx,by,bw,bh) in s.bos:
            if x>=bx+bw or x+W<=bx or y>=by+bh or y+H<=by: y2.append((bx,by,bw,bh)); continue
            if x>bx: y2.append((bx,by,x-bx,bh))
            if x+W<bx+bw: y2.append((x+W,by,bx+bw-x-W,bh))
            if y>by: y2.append((bx,by,bw,y-by))
            if y+H<by+bh: y2.append((bx,y+H,bw,by+bh-y-H))
        s.bos=[a for i,a in enumerate(y2) if not any(j!=i and b[0]<=a[0] and b[1]<=a[1] and b[0]+b[2]>=a[0]+a[2] and b[1]+b[3]>=a[1]+a[3] and (a!=b or j<i) for j,b in enumerate(y2))]
        UV[s.ad][ad]=dict(x=x+p,y=y+p,w=W-2*p,h=H-2*p,r=r,fiz=fiz)
    def yaz(s,yol): pil(s.im).save(yol,optimize=True); print(s.ad,'doluluk %.2f'%(sum(v['w']*v['h'] for k,v in UV[s.ad].items() if k!='_boy')/s.b**2),'en büyük boş',max(s.bos,key=lambda b:b[2]*b[3],default=None))

# ------------------------------------------------ ortak malzeme atlası
N=248
def pile(renk,adet,t=0,guc=.45,ph_=None):
    """Kumaş pilesi: düşey kıvrım gölgeleri."""
    x=np.linspace(0,1,N); g=np.random.default_rng(t); f=np.zeros(N)
    for k in range(3): f+=np.sin(2*pi*(adet*(1+.31*k)*x+g.random()))*(.6**k)
    f=.5+f/3.4; f=np.clip(f,0,1)**1.2; b=ph(ph_ or 'velour_velvet',N,renk=renk,guc=.8); return np.clip(b*(1-guc+guc*1.45*f)[None,:,None],0,1)
def metal(renk,t,ciz=1,par=.5):
    y=np.linspace(0,1,N); b=.62+.38*np.sin(y*pi*1.05)**2+par*np.exp(-((y-.3)/.06)**2)-.22*np.exp(-((y-.62)/.08)**2); a=np.asarray(renk)*b[:,None,None]*np.ones((N,N,1)); s=gur(4,N,3,t)[1]; a=a*(.94+.12*np.random.default_rng(t).random((N,1,1))*ciz); return leke(np.clip(a,0,1),np.asarray(renk)*.45,t,70,.62,.35)
def boya(renk,t,cip=.5,alt=(96,74,56),kir=.35):
    """Yağlı boya: fırça izi, kir, dökük."""
    r=np.asarray(renk); f=np.asarray(Image.fromarray((np.random.default_rng(t).random((N,8))*255).astype('uint8')).resize((N,N),Image.BICUBIC),float)/255; a=r*(.93+.1*f+.08*(gur(N,N,60,t)-.5))[...,None]*np.ones((N,N,3)); a=leke(a,r*.55,t+1,120,.55,kir)
    n=gur(N,N,20,t+2,4)*.8+gur(N,N,110,t+7)*.2; m=esik(n,.96-.25*cip,.96-.25*cip+.03)*(cip>0); k=np.roll(m,1,0)*(1-m); a=kar(a,c(*alt)*(.8+.4*gur(N,N,8,t))[...,None],m); return np.clip(a*(1-.4*k)[...,None],0,1)
def ahsap(ad,renk,t,guc=1.5,kir=.5,don=0,cizik=6):
    a=ph(ad,N,renk=c(*renk),guc=guc,kir=1/kir,don=don); g=random.Random(t); a=leke(a,c(*renk)*.45,t,80,.6,.45); z=Ciz(N,N,a,2)
    for _ in range(cizik): x,y=g.random()*N,g.random()*N; z.cgi([(x,y),(x+g.uniform(20,90),y+g.uniform(-6,6))],tuple(int(min(255,v*1.45+20)) for v in renk),.5)
    return z.son()
def benek(renk,r2,t,ol=10,es=.6,g=.6): a=np.ones((N,N,3))*c(*renk)*(.85+.3*gur(N,N,60,t))[...,None]; return kar(a,c(*r2),esik(gur(N,N,ol,t+3,3),es-.15,es+.3)*g)
def fayans(n,ciz=None,renk=(236,234,224)):
    s=N//n; z=Ciz(N,N,(150,142,130)); g=random.Random(3)
    for i in range(n):
        for j in range(n):
            k=g.uniform(.93,1.02); z.kut(j*s+1,i*s+1,s-2,s-2,tuple(min(255,int(v*k)) for v in renk),2)
            if ciz: ciz(z,j*s+s/2,i*s+s/2,s/2-2)
            z.cgi([(j*s+3,i*s+3),(j*s+s-4,i*s+3)],(255,255,252),1)
    return leke(z.son(),c(150,130,95),5,60,.62,.4)
def cini(z,x,y,r):
    L=(28,66,140)
    for k in range(4):
        a=k*pi/2; z.dai(x+r*cos(a),y+r*sin(a),r*.34,L); z.dai(x+r*cos(a),y+r*sin(a),r*.18,(214,226,236)); b=a+pi/4; z.cok([(x+r*.2*cos(b-.7),y+r*.2*sin(b-.7)),(x+r*.85*cos(b),y+r*.85*sin(b)),(x+r*.2*cos(b+.7),y+r*.2*sin(b+.7))],(40,140,150))
    z.dai(x,y,r*.3,(178,44,38)); z.dai(x,y,r*.14,(240,214,120))
def cicek(z,x,y,r,renk,gob=(236,196,70),n=5,don=0,yap=(70,104,60)):
    for s in (-1,1): z.cok([(x,y),(x+s*r*1.1,y+r*.6),(x+s*r*1.9,y+r*1.5),(x+s*r*.8,y+r*1.3)],yap)
    for k in range(n): a=don+k*2*pi/n; z.dai(x+r*.62*cos(a),y+r*.62*sin(a),r*.5,tuple(int(v*(.85+.15*(k%2))) for v in renk))
    z.dai(x,y,r*.3,gob)
def cicekli(zemin,renkler,t,n=26,r=13,ph_='rough_linen'):
    z=Ciz(N,N,ph(ph_,N,renk=c(*zemin),guc=2)); g=random.Random(t); P=[]
    while len(P)<n:
        x,y=g.random()*N,g.random()*N
        if all((x-a)**2+(y-b)**2>(r*2.3)**2 for a,b in P) or g.random()<.02: P.append((x,y)); cicek(z,x,y,r*g.uniform(.7,1.15),g.choice(renkler),don=g.random()*6)
    return tane(z.son(.5),.02,t)*(.9+.15*gur(N,N,70,t))[...,None]
def kapitone():
    y,x=np.mgrid[0:N,0:N]/N*4; u=(x+y)%1-.5; v=(x-y)%1-.5; m=np.minimum(.5-abs(u),.5-abs(v)); a=ph('velour_velvet',N,renk=c(128,26,36),guc=.9); b=.55+.75*esik(m,0,.28)+.25*(u+v)*0; return np.clip(a*(b-.35*(np.hypot(abs(u)-.5,abs(v)-.5)<.07)*0)[...,None],0,1)
def daire(ciz,zemin): z=Ciz(N,N,zemin); ciz(z,N/2,N/2,N/2-1); return z.son()
def tabak(z,x,y,r):
    z.dai(x,y,r,(238,236,228)); z.dai(x,y,r*.96,(246,244,238)); z.dai(x,y,r*.9,None,cz=(176,140,60),cw=1.6)
    for k in range(12): a=k*pi/6; cicek(z,x+r*.8*cos(a),y+r*.8*sin(a),r*.075,(200,60,80) if k%2 else (60,84,160))
    z.dai(x,y,r*.66,(228,226,218)); z.dai(x,y+1,r*.63,(248,247,242))
def sarma(z,x,y,r):
    tabak(z,x,y,r); g=random.Random(4)
    for i in range(-3,4):
        for j in range(-2,3):
            X,Y=x+i*r*.17+(j%2)*r*.06,y+j*r*.25
            if math.hypot(X-x,Y-y)<r*.6: z.kut(X-r*.075,Y-r*.115,r*.15,r*.23,(66+g.randint(0,22),82+g.randint(0,18),34),r*.06); z.cgi([(X-r*.03,Y-r*.08),(X+r*.02,Y+r*.08)],(112,126,64),1.2)
    for a,b in ((.3,-.45),(-.45,.35)): z.dai(x+a*r,y+b*r,r*.13,(236,206,60)); z.dai(x+a*r,y+b*r,r*.1,(250,232,130))
def nazar(z,x,y,r): z.dai(x,y,r,(20,44,130)); z.dai(x,y,r*.93,(28,60,168)); z.dai(x,y,r*.58,(244,246,248)); z.dai(x,y,r*.4,(86,176,222)); z.dai(x,y,r*.2,(12,12,18)); z.dai(x-r*.4,y-r*.5,r*.16,(120,160,230),r*.08)
def yemek(z,x,y,r):
    tabak(z,x,y,r); g=random.Random(8)
    for i in range(60): a,b=g.random()*6.3,g.random()**.5*r*.55; X,Y=x+b*cos(a),y+b*sin(a); q=g.choice([(196,42,30),(90,140,50),(240,236,220),(120,160,60),(214,70,40)]); z.dai(X,Y,r*g.uniform(.05,.1),q); z.dai(X-1,Y-1,r*.03,tuple(min(255,v+50) for v in q))
def borek(z,x,y,r):
    z.dai(x,y,r,(150,152,154)); z.dai(x,y,r*.97,(190,192,194)); z.dai(x,y,r*.88,(206,142,60)); g=random.Random(2)
    for i in range(500): a,b=g.random()*6.3,g.random()**.5*r*.86; z.dai(x+b*cos(a),y+b*sin(a),r*g.uniform(.01,.06),g.choice([(222,164,80),(190,120,44),(170,98,34),(232,180,96)]))
    for i in range(-3,4): z.cgi([(x+i*r*.26,y-r*.85),(x+i*r*.26,y+r*.85)],(140,84,34),1.6); z.cgi([(x-r*.85,y+i*r*.26),(x+r*.85,y+i*r*.26)],(140,84,34),1.6)
def kitap():
    z=Ciz(N,N,(40,26,20)); g=random.Random(6); x=1
    while x<N-6: w=g.choice([15,15,15,18,22]); q=g.choice([(112,24,30),(112,24,30),(26,50,84),(38,72,50),(90,60,30)]); z.kut(x,g.choice([2,2,6,14]),w-1,N,q,1); z.cgi([(x+2,4),(x+2,N)],tuple(v+40 for v in q),1); [z.kut(x+2,yy,w-5,4,(206,170,84)) for yy in (34,44,190)]; z.kut(x+3,70,w-7,60,tuple(int(v*.6) for v in q)); x+=w
    return z.son()
def cam_dis():
    """Pencereden mahalle: gök, sıvalı evler, çanak."""
    z=Ciz(N,N,np.linspace(c(150,186,214),c(228,226,214),N)[:,None,:]*np.ones((1,N,1))); g=random.Random(3); x=-8
    for q in ((196,120,96),(222,196,150),(150,170,150),(206,150,120),(180,186,190)):
        w=g.randint(44,66); h=g.randint(90,150); z.kut(x,N-h,w,h,q); z.kut(x,N-h-5,w,6,(120,66,48))
        for i in range(2):
            for j in range(4): z.kut(x+7+i*(w/2-2),N-h+12+j*32,w/2-14,19,(62,74,86),cz=(236,232,222),cw=2)
        x+=w
    a=z.son(1.2); return np.clip(a*.86+.13+.1*gur(N,N,110,4)[...,None],0,1)
def esya_atlas():
    A=Atlas('ic_esya',2048,4); y,x=np.mgrid[0:N,0:N]/N
    w=lambda *r:c(*r)
    cam=np.ones((N,N,3))*w(46,58,62); cam=kar(cam,w(150,170,178),np.clip(np.exp(-((x+y-.7)/.06)**2)*.5+np.exp(-((x+y-1.15)/.12)**2)*.35,0,1))
    cay=np.ones((N,N,3))*w(150,40,10)*(.6+.8*np.exp(-((x%.5-.17)/.06)**2)+.25*np.sin(x*4*pi)**2)[...,None]; cay=kar(cay,w(220,206,190),esik(1-y,.8,.84)*.75); cay=kar(cay,w(200,120,60),esik(y,.86,.95)*.7); cay=kar(cay,w(255,240,220),np.exp(-((x%.5-.12)/.02)**2)*.7)
    por=np.ones((N,N,3))*w(240,238,230)*(.86+.2*np.sin(x*pi)**2)[...,None]; zz=Ciz(N,N,por); [cicek(zz,20+i*42,N*.45+6*(i%2),12,(196,52,70) if i%2 else (52,80,160)) for i in range(6)]; zz.kut(0,4,N,9,(186,148,66)); zz.kut(0,N-14,N,6,(186,148,66)); por=zz.son()
    vz=Ciz(N,N,(150,104,36))
    for i in range(8):
        for j in range(8): X,Y=i*31+15,j*31+15; vz.dai(X,Y,12,(196,150,62)); vz.dai(X-2,Y-2,8,(232,196,104)); vz.dai(X+1,Y+1,4,(140,96,34)); vz.cgi([(X-15,Y),(X+15,Y)],(112,76,24),1.5)
    kz=np.ones((N,N,3))*w(42,92,40)*(.8+.4*gur(N,N,30,2))[...,None]; kz=kar(kz,w(150,180,84),esik(np.sin(x*2*pi*7+3*(gur(N,N,26,7)-.5)*3),.1,.5)*.85)
    ek=np.ones((N,N,3))*w(196,124,56)*(.75+.5*gur(N,N,70,3))[...,None]; ek=kar(ek,w(238,196,130),esik(np.abs(((x*3+y*.4)%1)-.5),.0,.09)*-1+1); ek=leke(ek,w(120,60,22),4,60,.6,.5)
    hs=ph('hessian_230',N,renk=w(188,156,104),guc=1.6,kir=.8); hz=Ciz(N,N,(150,108,58)); [hz.kut(i*16+(1 if (i+j)%2 else 0),j*16,15,15 if (i+j)%2 else 9,(204,162,98) if (i+j)%2 else (178,132,72),3) for i in range(16) for j in range(16)]
    pk=ph('fabric_pattern_07',N,kir=.8); pk=np.clip(pk*np.array([1.05,.98,.95])*1.12,0,1)
    M=[('koyu',ahsap('wood_table_worn',(92,52,30),1,1.3),.9),('orta',ahsap('wood_cabinet_worn_long',(150,88,46),2,1.1,1,90),1.),('acik',ahsap('oak_veneer_02',(206,158,98),3,5,.5),.9),('cila',ahsap('plywood',(134,66,34),4,1.8,1),1.1),
    ('yesil_boya',boya(w(78,122,96),1,.3),.9),('mavi_boya',boya(w(70,128,160),2,.28),.9),('beyaz_boya',boya(w(232,226,210),3,.1,(120,96,74)),.9),('krem_boya',boya(w(222,202,158),4,.12),.9),
    ('krom',metal(w(186,190,194),1),.4),('pirinc',metal(w(200,152,66),2),.4),('demir',boya(w(52,50,50),5,.3,(110,66,40)),.6),('sac',boya(w(150,154,154),6,.25,(110,80,60)),1.),
    ('emaye',boya(w(236,236,230),7,.07,(50,44,50)),.6),('kirmizi',boya(w(184,38,34),8,.12,(90,50,40)),.9),('sari',boya(w(230,176,42),9,.14,(70,62,54)),.9),('lacivert',boya(w(38,58,100),10,.2,(110,110,110)),.9),
    ('mermer',ph('marble_01',N,renk=w(226,222,214),guc=.35,kir=3)*(.9+.12*gur(N,N,50,1))[...,None],1.),('beton',ph('smooth_concrete_floor',N,renk=w(168,162,152),guc=.6),1.4),('fayans',fayans(4),.6),('cini',fayans(3,cini,(232,236,238)),.45),
    ('kapitone',kapitone(),.8),('kadife',ph('velour_velvet',N,renk=w(132,28,38),guc=1.4)*(.85+.25*gur(N,N,60,6))[...,None],.8),('cicekli',cicekli((112,78,52),[(206,150,84),(178,72,50),(226,196,140)],1,30,14,'floral_jacquard'),.75),('saten',pile(w(240,236,226),5,1,.3,'crepe_satin'),.8),
    ('kurdele',pile(w(186,22,34),3,2,.4,'crepe_satin'),.5),('cuha',ph('velour_velvet',N,renk=w(38,104,66),guc=1.8)*(.82+.3*gur(N,N,90,8))[...,None],.95),('perde_bordo',pile(w(140,22,34),7,3,.6),1.3),('perde_gul',np.clip(pile(w(206,142,124),6,4,.45)*(1+.16*(dizi(pil(cicekli((128,128,128),[(190,190,190)],3,22,18)))[...,:1]-.5)),0,1),1.1),
    ('keten',ph('rough_linen',N,renk=w(238,234,222),guc=1.5)*(.93+.08*gur(N,N,60,2))[...,None],.8),('potikare',pk,.5),('hasir',hz.son(),.4),('deri',ph('brown_leather',N,renk=w(70,44,32),guc=1.4),.7),
    ('siyah',boya(w(38,38,42),12,0,kir=.2),.5),('gri',boya(w(120,122,124),13,0),.5),('bej',boya(w(206,196,172),14,0,kir=.5),.5),('ekmek',ek,.35),
    ('cay',cay,.1),('k_meyve',benek((190,34,26),(232,110,70),1,40,.6,.6),.2),('t_meyve',benek((228,122,26),(246,170,70),2,5,.62,.5),.2),('y_meyve',benek((106,150,46),(176,196,90),3,30,.55,.6),.2),
    ('s_meyve',benek((234,196,50),(250,230,130),4,8,.6,.5),.2),('m_meyve',benek((62,28,66),(140,100,150),5,40,.68,.7),.2),('karpuz',kz,.5),('karton',ph('plywood',N,renk=w(180,136,88),guc=.6),.6),
    ('cuval',hs,.6),('yaprak',kar(np.ones((N,N,3))*w(52,96,44)*(.7+.6*gur(N,N,40,5))[...,None],w(120,156,80),esik(np.abs(y-.5),.0,.03)*-.8+.8),.3),('toprak',ph('withered_grass',N,renk=w(92,64,44),guc=1.6),.5),('kabuk',ph('bark_brown_02',N,renk=w(104,84,64),guc=1.3),1.),
    ('cim',ph('leafy_grass',N,renk=w(122,132,66),guc=1.5),2.),('cali',ph('leafy_grass',N,renk=w(66,98,42),guc=2.2),1.2),('cam_dis',cam_dis(),1.),('cam_koyu',cam,1.),
    ('porselen',por,.3),('turkuaz',boya(w(60,150,150),15,.3),.9),('varak',vz.son(.4),.2),('kiremit',boya(w(182,96,62),16,0,kir=.5),.6),
    ('beyaz_ortu',np.clip(pile(w(244,241,234),9,7,.24,'crepe_satin'),0,1),1.),('altin_saten',pile(w(206,164,84),4,8,.4,'crepe_satin'),.5),('lastik',ph('asphalt_02',N,renk=w(36,36,38),guc=1),.6),('kitap',kitap(),.62),
    ('tabak',daire(tabak,(238,236,228)),.2),('sarma',daire(sarma,(238,236,228)),.2),('nazar',daire(nazar,(20,44,130)),.2),('salata',daire(yemek,(238,236,228)),.2)]
    assert len(M)==64
    for k,a,s in M: A.koy(k,a,(s,s))
    A.yaz(f'{CIK}/ic_esya.png')

# ------------------------------------------------ alfa kesmeli
def rgba(z,maske): return np.dstack([z,maske])
def kes_atlas():
    A=Atlas('ic_kes',1024,4,True); K=2
    def tuval(w,h): i=Image.new('L',(w*K,h*K),0); return i,ImageDraw.Draw(i)
    def kapat(i,w,h,renk,ph_=None,golge=.25,t=0):
        m=np.asarray(i.resize((w,h),Image.LANCZOS),float)/255; n=np.asarray(i.resize((w,h),Image.LANCZOS).filter(ImageFilter.GaussianBlur(2.5)),float)/255; b=np.ones((h,w,3))*np.asarray(renk)*(1-golge+golge*np.clip(n*1.3,0,1))[...,None]*(.95+.08*gur(h,w,40,t))[...,None]; return rgba(b,m)
    R=376; i,d=tuval(R,R); q=R*K/2
    def halka(r,w): d.ellipse((q-r*q,q-r*q,q+r*q,q+r*q),outline=255,width=int(w*q))
    def nok(r,a,s,ic=0): x,y=q+r*q*cos(a),q+r*q*sin(a); d.ellipse((x-s*q,y-s*q,x+s*q,y+s*q),fill=255); ic and d.ellipse((x-ic*q,y-ic*q,x+ic*q,y+ic*q),fill=0)
    d.ellipse((q-.27*q,q-.27*q,q+.27*q,q+.27*q),fill=255); [nok(.17,k*pi/4,.05) or d.ellipse((q+.17*q*cos(k*pi/4)-.045*q,q+.17*q*sin(k*pi/4)-.045*q,q+.17*q*cos(k*pi/4)+.045*q,q+.17*q*sin(k*pi/4)+.045*q),fill=0) for k in range(8)]
    for k in range(16): a=k*pi/8; [nok(.27+.05*j,a,.045-.004*abs(j-3)) for j in range(7)]; nok(.4,a+pi/16,.035); d.line([(q+.27*q*cos(a+pi/16),q+.27*q*sin(a+pi/16)),(q+.6*q*cos(a+pi/16),q+.6*q*sin(a+pi/16))],255,int(.018*q))
    halka(.62,.035); halka(.5,.02); [nok(.7,k*2*pi/32,.055,.026) for k in range(32)]; halka(.8,.045); [nok(.88,k*2*pi/28,.085,.045) for k in range(28)]; [nok(.965,k*2*pi/56,.03) for k in range(56)]
    A.koy('dantel',kapat(i,R,R,c(244,238,222)),(1,1))
    w,h=376,150; i,d=tuval(w,h); W,H=w*K,h*K; d.rectangle((20,20,W-20,H-20),fill=255)
    for a in range(0,13): [d.ellipse((30+a*56,y-14,58+a*56,y+14),fill=0) for y in (52,H-52)]
    for a in range(6):
        x=70+a*122; [d.ellipse((x+34*cos(k*pi/3)-13,H/2+34*sin(k*pi/3)-13,x+34*cos(k*pi/3)+13,H/2+34*sin(k*pi/3)+13),fill=0) for k in range(6)]; [d.ellipse((x+61-9,yy-9,x+61+9,yy+9),fill=0) for yy in (H/2-40,H/2,H/2+40)]
    for a in range(0,W,30): [d.ellipse((a,y,a+28,y+28),fill=255) for y in (0,H-29)]
    for a in range(0,H,30): [d.ellipse((x,a,x+28,a+28),fill=255) for x in (0,W-29)]
    A.koy('dantel_uzun',kapat(i,w,h,c(244,238,222),t=2),(1.2,.48))
    w,h=300,380; i,d=tuval(w,h); W,H=w*K,h*K; g=random.Random(3)
    for a in range(0,W,6): d.line([(a,0),(a,H)],255,2)
    for a in range(0,H,7): d.line([(0,a),(W,a)],255,2)
    for r in range(7):
        for k in range(4): x,y=75+150*k+(75 if r%2 else 0),50+r*95; [d.ellipse((x+20*cos(b)-15,y+20*sin(b)-15,x+20*cos(b)+15,y+20*sin(b)+15),fill=255) for b in [j*2*pi/5 for j in range(5)]]; d.line([(x,y+20),(x+18,y+54)],255,7); d.ellipse((x+12,y+34,x+44,y+48),fill=255)
    d.rectangle((0,H-70,W,H-22),fill=255); [d.ellipse((a,H-62,a+26,H-34),fill=0) for a in range(6,W,40)]; [d.ellipse((a,H-40,a+42,H-2),fill=255) for a in range(-4,W,38)]
    u=kapat(i,w,h,c(248,246,240),golge=.12); pl=.86+.14*np.sin(np.linspace(0,2*pi*9,w))[None,:,None]; u[...,:3]*=pl; A.koy('tul',u,(1.,1.3))
    def yapraklar(w,h,ciz,t,k=2): i=Image.new('RGBA',(w*k,h*k),(60,90,44,0)); ciz(ImageDraw.Draw(i),w*k,h*k,random.Random(t)); i=i.resize((w,h),Image.LANCZOS); a=np.asarray(i,float)/255; m=a[...,3:]; a[...,:3]=np.where(m>.02,a[...,:3]/np.maximum(m,.02)*np.minimum(1,m+0*m),c(62,92,46)) if False else a[...,:3]; return a
    def yap(d,x,y,b,a,en,r):
        """tek yaprak: dip x,y; boy b; açı a"""
        P=[];Q=[]
        for k in range(9): t=k/8; g=en*sin(pi*t**.8)*b; X,Y=x+b*t*cos(a),y+b*t*sin(a); P.append((X-g*sin(a),Y+g*cos(a))); Q.append((X+g*sin(a),Y-g*cos(a)))
        d.polygon(P+Q[::-1],r+(255,)); d.polygon(P+[(x,y)],tuple(int(v*.78) for v in r)+(255,)); d.line([(x,y),(x+b*.95*cos(a),y+b*.95*sin(a))],tuple(min(255,int(v*1.35)) for v in r)+(255,),max(2,int(b*.02)))
    Y=[(56,104,48),(74,124,56),(48,88,44),(96,140,66)]
    A.koy('yap_genis',yapraklar(110,250,lambda d,w,h,g:yap(d,w/2,h-2,h-8,-pi/2,.21,Y[1]),1),(.16,.36))
    def sarkan(d,w,h,g):
        for s in range(5):
            x=w*(.2+.15*s); p=[(x+g.uniform(-16,16)*k*.5,h*(k/9)*(.7+.3*g.random())) for k in range(9)]; d.line(p,(84,96,50,255),5); [yap(d,a,b,g.uniform(50,72),g.uniform(.3,2.8),.3,g.choice(Y)) for a,b in p for _ in (0,1)]
    A.koy('sarmasik',yapraklar(200,230,sarkan,2),(.4,.46))
    def demet(d,w,h,g):
        for k in range(26): yap(d,w/2+g.uniform(-20,20),h*.86,h*g.uniform(.35,.68),-pi/2+g.uniform(-1.05,1.05),.14,g.choice(Y))
        for k in range(17):
            x,y=w/2+g.uniform(-.38,.38)*w,h*g.uniform(.12,.52); r=g.uniform(20,30); q=g.choice([(206,34,46),(232,120,140),(244,240,232),(226,170,50),(196,30,60)])
            for j in range(9): a=j*2.4; e=r*(1-j/11); d.ellipse((x+cos(a)*r*.3-e*.8,y+sin(a)*r*.3-e*.8,x+cos(a)*r*.3+e*.8,y+sin(a)*r*.3+e*.8),fill=tuple(int(min(255,v*(.7+.045*j))) for v in q)+(255,))
    A.koy('demet',yapraklar(230,230,demet,3),(.4,.4))
    def dal(d,w,h,g):
        d.line([(w*.5,h),(w*.48,h*.5),(w*.5,h*.1)],(90,72,52,255),9)
        for k in range(620): a,b=g.random()*2*pi,g.random()**.6; x,y=w/2+w*.42*b*cos(a),h*.45+h*.4*b*sin(a); q=g.choice([(66,98,40),(84,118,50),(50,80,36),(108,134,62)]); yap(d,x,y,g.uniform(26,48),g.uniform(0,6.3),.26,q)
    A.koy('dal',yapraklar(300,300,dal,4),(2.,2.))
    def kavak(d,w,h,g):
        d.line([(w/2,h),(w/2,h*.2)],(96,80,60,255),8)
        for k in range(1100): t=g.random(); y=h*(.03+.87*t); e=w*.45*sin(pi*min(1,t*.8+.12))**.7; x=w/2+g.uniform(-1,1)*e; yap(d,x,y,g.uniform(14,26),-pi/2+g.uniform(-.9,.9),.3,g.choice([(70,104,44),(92,126,58),(54,84,38),(118,142,70)]))
    A.koy('kavak',yapraklar(150,400,kavak,5),(2.4,8))
    def ot(d,w,h,g):
        for k in range(130): x=g.random()*w; a=-pi/2+g.uniform(-.5,.5); b=h*g.uniform(.4,.95); d.line([(x,h),(x+b*.5*cos(a),h-b*.5),(x+b*cos(a)*1.3,h-b)],g.choice([(134,138,66,255),(166,158,86,255),(104,120,54,255),(190,176,104,255)]),4)
    A.koy('ot',yapraklar(230,90,ot,6),(1.2,.45))
    w,h=376,40; i,d=tuval(w,h); d.rectangle((0,0,w*K,14),fill=255); [d.line([(a,6),(a+random.Random(a).randint(-5,5),h*K-random.Random(a).randint(2,16))],255,6) for a in range(4,w*K,11)]; A.koy('puskul',kapat(i,w,h,c(232,218,186)),(1.8,.1))
    w=h=120; i,d=tuval(w,h); [d.line([(a,0),(a+240,240)],255,7) or d.line([(a+240,0),(a,240)],255,7) for a in range(-240,240,40)]; A.koy('tel',kapat(i,w,h,c(150,152,150)),(.6,.6))
    m=A.im[...,3]; 
    for _ in range(12):                                          # renk taşırma (kenarda koyu/gri hale olmasın)
        d=m>.3; t=np.zeros_like(A.im[...,:3]); n=np.zeros(m.shape)
        for dy,dx in ((0,1),(1,0),(0,-1),(-1,0)): s=np.roll(d,(dy,dx),(0,1)); t+=np.roll(A.im[...,:3],(dy,dx),(0,1))*s[...,None]; n+=s
        y=(~d)&(n>0); A.im[y,:3]=(t[y]/n[y][:,None]); m=np.where(y,.31,m)
    A.yaz(f'{CIK}/ic_kes.png')

# ------------------------------------------------ ışıyan
def mac():
    w,h=330,200; z=Ciz(w,h,(40,120,50)); g=random.Random(5)
    for i in range(9): z.cok([(i*46-60,h),(i*46-37,h),(i*30+45,52),(i*30+30,52)],(52,138,60))
    z.kut(0,0,w,52,(52,56,78)); [z.dai(g.random()*w,g.random()*46,1.6,g.choice([(220,60,50),(240,220,190),(60,90,170),(230,190,60)])) for _ in range(900)]; z.kut(0,46,w,9,(230,232,236)); z.yaz('HALİÇ ÇAY    KARDEŞ NAKLİYE    ÖZ SİMİT    HALİÇ ÇAY',w/2,50.5,7,(150,30,30)); L=(228,240,228)
    z.cgi([(0,62),(w,62)],L,1.4); z.cgi([(w*.62,62),(w*.86,h)],L,1.6); z.dai(w*.74,118,50,None,18,L,1.4); z.cgi([(0,90),(60,90),(24,150),(0,150)],L,1.5)
    for k in range(11):
        x,y=g.uniform(20,w-20),g.uniform(76,180); s=y/170*1.25; q=(210,40,40) if k%2 else (240,236,220); z.dai(x+5*s,y+1,8*s,(30,92,40),2*s); z.cgi([(x,y-9*s),(x-3*s,y)],(236,200,170),2.4*s); z.cgi([(x,y-9*s),(x+4*s,y-1)],(236,200,170),2.4*s); z.kut(x-3.4*s,y-19*s,6.8*s,8*s,q,2); z.kut(x-3.2*s,y-12*s,6.4*s,4*s,(30,36,60)); z.dai(x,y-21.5*s,2.5*s,(80,50,36))
    z.dai(150,150,2.4,(255,255,255)); z.kut(10,9,120,17,(18,24,44),3); z.kut(56,9,28,17,(214,168,40)); z.yaz('FIS',33,17.5,12,(255,255,255)); z.yaz('1-1',70,17.5,12,(20,20,20)); z.yaz('HAL',107,17.5,12,(255,255,255)); z.kut(134,9,28,17,(170,28,34),3); z.yaz("78'",148,17.5,11,(255,255,255))
    return np.clip(z.son(.6)*1.12+.04,0,1)
def isik_atlas():
    A=Atlas('ic_isik',1024,4); w,h=1016,430; y,x=np.mgrid[0:h,0:w]; a=np.ones((h,w,3))*c(74,18,54); a=a*(.55+.75*np.exp(-((x-w/2)/300.)**2-((y-h*.6)/220.)**2))[...,None]; a*=(.8+.25*np.sin(x/w*2*pi*34+np.sin(y/90.)))[...,None]; g=random.Random(1)
    z=Ciz(w,h,a)                                              # sahne fonu: ışık perdesi, kalp, yazı
    for i in range(42):
        X=12+i*24; n=random.Random(i).randint(12,17)
        for j in range(n): Y=8+j*22+(i%3)*7; z.dai(X,Y,2.6,(255,214,140)); z.dai(X,Y,1.3,(255,250,226))
    P=[(w/2+7.6*16*sin(t)**3,196-7.6*(13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t))) for t in [k*2*pi/64 for k in range(64)]]; z.cok(P,(122,14,36)); [z.dai(px,py,6,(255,196,150)) or z.dai(px,py,3.4,(255,246,226)) for px,py in P]
    z.yaz('Mutluluklar',w/2,178,46,(255,236,200),IT,en=205,kon=((150,30,50),1.5)); z.yaz('Bir yastıkta kocayın',w/2,226,18,(255,214,180),IT); hz=np.asarray(z.i.resize((w,h)).filter(ImageFilter.GaussianBlur(7)),float)/255; A.koy('fon',np.clip(z.son()+hz*.55,0,1),(8.,3.4))
    A.koy('mac',mac(),(1.2,.73))
    def tup(w,h,ic,dis): y=np.linspace(-1,1,h)[:,None,None]; k=np.exp(-(y/.62)**2); s=np.minimum(1,np.minimum(np.arange(w),np.arange(w)[::-1])/12.)[None,:,None]; return np.clip((np.asarray(dis)*(1-k)+np.asarray(ic)*k)*(.55+.45*s)*np.ones((1,1,3)),0,1)
    A.koy('floresan',tup(330,40,c(255,255,246),c(214,226,220)),(1.2,.1)); A.koy('ampul',dizi(pil(np.clip(c(255,206,120)+(c(255,250,226)-c(255,206,120))*np.exp(-(((np.mgrid[0:60,0:60]-30)/18.)**2).sum(0))[...,None],0,1))),(.1,.1))
    y,x=np.mgrid[0:90,0:120]; n=gur(90,120,30,3); f=esik(n*1.2-(1-y/90)*.7,.05,.6); A.koy('ates',np.clip(np.stack([f*1.3+.12,f**1.8*.95+.03,f**4*.6+.02],2),0,1),(.2,.15))
    z=Ciz(180,56,(10,20,14)); z.yaz('0,00 TL',90,28,34,(90,255,140),LS); A.koy('ekran',np.clip(z.son()+z.son(3)*.6,0,1),(.2,.06))
    z=Ciz(200,84,(18,120,62)); z.yaz('ÇIKIŞ',122,42,40,(240,255,244)); z.cok([(12,42),(34,22),(34,34),(58,34),(58,50),(34,50),(34,62)],(240,255,244)); A.koy('cikis',z.son(),(.5,.2))
    for ad,q in (('led_k',(255,70,60)),('led_s',(255,206,90)),('led_m',(90,170,255)),('led_p',(255,120,190))): A.koy(ad,np.clip(c(*q)*.8+(1-c(*q))*np.exp(-(((np.mgrid[0:40,0:40]-20)/9.)**2).sum(0))[...,None],0,1),(.05,.05))
    g=np.random.default_rng(2); d=g.random((16,16,1))*.75+.25; t=np.array([[1,1,1],[1,.86,.7],[.75,.86,1],[1,.75,.9]])[g.integers(0,4,(16,16))]; d=np.kron((d*t),np.ones((14,14,1))); yy,xx=np.mgrid[0:224,0:224]; d*=np.where((yy%14<1)|(xx%14<1),.25,1)[...,None]; A.koy('disko',np.clip(d,0,1),(1,1))
    z=Ciz(330,44,(250,246,232)); [z.dai(12+i*22,22,8,(255,226,150)) or z.dai(12+i*22,22,4,(255,255,245)) for i in range(15)]; A.koy('led_serit',dizi(pil(z.son()*np.array([.95,.78,.5]))),(3,.1))
    A.koy('panel',np.clip(np.ones((120,120,3))*c(255,248,228)*(1-.12*((np.mgrid[0:120,0:120]/60.-1)**2).max(0))[...,None],0,1),(.6,.6))
    z=Ciz(330,90,(20,18,26)); z.yaz('TR VATANDAŞLARI',165,30,30,(120,255,150),LS,en=300); z.yaz('AÇIK  ↓',165,66,30,(120,255,150),LS); A.koy('serit_acik',z.son(),(2.4,.65)); z=Ciz(330,90,(20,18,26)); z.yaz('DİĞER ÜLKELER',165,30,30,(255,180,70),LS,en=300); z.yaz('↓',165,66,34,(255,180,70),LS); A.koy('serit_diger',z.son(),(2.4,.65))
    A.yaz(f'{CIK}/ic_isik.png')
def soz_atlas():
    """Kız isteme eşyaları (fincan, tepsi, yüzük, buket, defter): esy_soz.png + Tools/blender/esy_soz.json; esyalar.py okur."""
    import mekan_oda as O
    A=Atlas('esy_soz',512,2); koy=A.koy; A.koy=lambda ad,a,fiz,don=0:koy(ad,a,fiz,0); par=lambda n:.5+.5*np.exp(-((np.mgrid[0:n,0:n][0]/n-.3)/.12)**2)
    w,h=170,64; z=Ciz(w,h,np.ones((h,w,3))*c(246,243,234)*(.86+.16*np.sin(np.arange(w)/w*4*pi)**2)[None,:,None],4); z.kut(0,2,w,4,(204,158,72)); z.kut(0,h-7,w,3,(204,158,72)); z.kut(0,18,w,25,(44,78,136)); [z.kut(0,q,w,1.4,(204,158,72)) for q in(16.5,43)]
    for i in range(8): X=w/8*(i+.5); [z.dai(X+6*cos(a),30.5+6*sin(a),3.6,(240,236,222)) for a in[k*pi/3 for k in range(6)]]; z.dai(X,30.5,3.4,(196,48,52)); z.dai(X,30.5,1.3,(240,206,110)); X+=w/16; z.cok([(X,23),(X+4,30.5),(X,38),(X-4,30.5)],(92,150,160))
    A.koy('fincan',z.son(),(.2,.075),0)
    def tb(z,x,y,r):
        z.dai(x,y,r,(204,158,72)); z.dai(x,y,r*.96,(246,243,234)); z.dai(x,y,r*.86,(44,78,136)); z.dai(x,y,r*.6,(204,158,72)); z.dai(x,y,r*.57,(238,234,222)); [z.dai(x+.72*r*cos(a)+q*sin(a)*r*.07,y+.72*r*sin(a)-q*cos(a)*r*.07,r*.055,(240,236,222)) for a in[k*pi/6 for k in range(12)] for q in(-1,1)]; [z.dai(x+.72*r*cos(a),y+.72*r*sin(a),r*.05,(196,48,52)) for a in[k*pi/6 for k in range(12)]]; z.dai(x,y,r*.36,(214,208,192)); z.dai(x,y+r*.02,r*.33,(246,244,236))
    global N; N0=N; N=110; A.koy('f_tabak',daire(tb,(238,234,222)),(.12,.12)); N=70
    def kk(z,x,y,r):
        z.dai(x,y,r,(74,42,24)); g=random.Random(3); z.dai(x,y,r*.92,(92,54,30)); [z.dai(x+q*cos(a),y+q*sin(a),r*g.uniform(.03,.1),g.choice([(104,64,38),(98,58,33),(82,46,25),(122,80,50)])) for a,q in[(g.random()*6.3,g.random()**.5*r*.84) for _ in range(120)]]
    A.koy('kahve',daire(kk,(74,42,24)),(.06,.06)); N=N0
    m=O.maske(200,200,lambda d,W,H:[d.ellipse((W*(.5-r),H*(.5-r),W*(.5+r),H*(.5+r)),outline=230,width=int(W*.012)) for r in(.49,.44,.24)]+[O.kivrim(d,W*(.5+.335*cos(a)),H*(.5+.335*sin(a)),W*.055,a,1,W*.014) for a in[k*pi/8 for k in range(16)]]+[O.damla(d,W/2+W*.05*cos(a),H/2+W*.05*sin(a),W*.17,a,.17,230) for a in[k*pi/5 for k in range(10)]]); y,x=np.mgrid[0:200,0:200]/200.; a=O.rolyef(np.maximum(m,.3)*.7+.3,c(224,227,232),1.6,1.1,.75,2)*1.12*(.86+.3*np.exp(-((x+y-.8)/.16)**2))[...,None]; A.koy('gumus_tepsi',np.clip(a,0,1),(.42,.42))
    A.koy('gumus',np.clip(np.ones((60,60,3))*c(206,209,216)*(par(60)*1.2)[...,None],0,1),(.1,.1)); A.koy('altin',np.clip(np.ones((60,60,3))*c(226,172,66)*(par(60)*1.3)[...,None],0,1),(.06,.06)); A.koy('porselen',np.ones((40,40,3))*c(244,241,232),(.1,.1)); A.koy('siyah',np.ones((30,30,3))*c(36,34,38),(.1,.1))
    a=np.ones((60,60,3))*c(134,164,176); y,x=np.mgrid[0:60,0:60]/60.; a=kar(a,c(250,252,252),np.clip(np.exp(-((x%.5-.12)/.05)**2)+.8*(y<.18),0,1)); a=kar(a,c(96,128,144),esik(y,.8,1)*.6); A.koy('su',a,(.08,.08))
    a=np.asarray(pil(pile(c(206,24,36),2,3,.4,'crepe_satin')).resize((70,70)),float)/255; A.koy('kurdele',a,(.12,.12)); A.koy('kadife',np.asarray(pil(ph('velour_velvet',160,renk=c(150,20,34),guc=1.3)).resize((100,100)),float)/255*(.85+.3*gur(100,100,40,2))[...,None],(.3,.3)); A.koy('bez',np.asarray(pil(pile(c(246,240,228),4,6,.2,'crepe_satin')).resize((80,80)),float)/255,(.2,.2))
    for ad,q,q2,t in(('gul_k',(176,18,34),(232,70,80),1),('gul_b',(236,226,212),(255,250,240),2),('gul_p',(224,132,150),(250,196,200),3)): y,x=np.mgrid[0:60,0:60]/60.; b=np.asarray(c(*q))*(1-(1-y)[...,None])+np.asarray(c(*q2))*(1-y)[...,None]; b*=(.62+.42*(1-y)+.1*np.sin(x*22+3*np.sin(y*4)))[...,None]; A.koy(ad,np.clip(b,0,1),(.05,.05))
    y,x=np.mgrid[0:70,0:70]/70.; a=np.ones((70,70,3))*c(62,104,52)*(.75+.5*gur(70,70,24,4))[...,None]; A.koy('yaprak',kar(a,c(138,172,96),np.maximum(np.exp(-((x-.5)/.03)**2),.5*(np.abs((y+np.abs(x-.5)*.8)*7%1-.5)<.06))*.7),(.1,.1))
    z=Ciz(150,110,ph('rough_linen',150,110,renk=c(232,220,196),guc=.7),3); [z.dai(x,y,2.1,(196,150,84)) for x in range(6,150,14) for y in range(6,110,14)]; z.kut(0,0,150,9,(196,150,84)); [z.dai(x,9,4.2,(196,150,84)) for x in range(4,150,8)]; A.koy('ambalaj',z.son(),(.6,.4),0)
    z=Ciz(130,178,ph('brown_leather',130,178,renk=c(128,22,34),guc=1.1),4); z.kut(6,6,118,166,None,4,(206,160,84),1.6); z.kut(10,10,110,158,None,3,(206,160,84),.7); z.kut(20,30,90,62,(246,238,216),3,(206,160,84),1.4); z.yaz('DÜĞÜN',65,46,20,(60,30,40),SE,en=80); z.yaz('DEFTERİ',65,65,16,(60,30,40),SE,en=80); z.yaz('Tayfun',65,82,12,(30,50,130),IT); z.yaz('kim ne taktı',65,150,13,(226,186,110),IT); [z.dai(65+q*11,118,9,None,cz=(226,182,86),cw=2.6) for q in(-1,1)]; A.koy('defter_on',O.tane(z.son(),.012,1),(.15,.205),0)
    z=Ciz(130,178,(120,20,32),3); A.koy('defter_arka',ph('brown_leather',90,120,renk=c(118,20,32),guc=1.1),(.15,.205),0); z=Ciz(90,34,(240,232,212),3); [z.cgi([(0,i*2.6),(90,i*2.6)],(198,186,160),.6) for i in range(14)]; A.koy('sayfa',z.son(),(.2,.03),0)
    z=Ciz(90,60,(252,244,150),3); z.yaz('Kadir: 1 çeyrek',45,16,11,(30,50,130),IT,en=84); z.yaz('(sahte?)',45,32,10,(180,30,30),IT); z.yaz('Rüstem: söz',45,48,11,(30,50,130),IT,en=84); A.koy('pusula',z.son(),(.075,.05),0)
    A.yaz(os.path.join(KOK,'Assets/Textures/esy/esy_soz.png')); U=UV.pop('esy_soz'); b=U.pop('_boy'); e=.5
    json.dump({'sz_'+k:dict(d='esy_soz',u0=round((q['x']+e)/b,6),v0=round(1-(q['y']+q['h']-e)/b,6),u1=round((q['x']+q['w']-e)/b,6),v1=round(1-(q['y']+e)/b,6),m=q['fiz'][0],o=round(q['fiz'][1]/q['fiz'][0],4)) for k,q in U.items() if not q['r'] or q['w']==q['h']},open(os.path.join(KOK,'Tools/blender/esy_soz.json'),'w'),indent=0)
if __name__=='__main__':
    import sys; sys.modules['mekan_doku']=sys.modules['__main__']
    from mekan_oda import odalar
    if 'kadir' in sys.argv[1:]: import mekan_oda; UV.update(json.load(open(f'{IS}/uv.json'))); mekan_oda.oda_kadir()          # yalnız bu oda; ötekiler olduğu gibi kalır
    elif 'soz' in sys.argv[1:]: UV.update(json.load(open(f'{IS}/uv.json'))); soz_atlas()
    else: soz_atlas(); esya_atlas(); kes_atlas(); isik_atlas(); odalar()
    json.dump(UV,open(f'{IS}/uv.json','w'),ensure_ascii=False)
