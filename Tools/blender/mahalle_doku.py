"""Mahalle dokuları: seh_duvar (yatay döşenen bantlar), seh_cephe (pencere/kapı/vitrin atlası), seh_vitrin_isik (gece ışıyan üst yarı), zemin dokuları, seh_demir_kes, seh_ufuk.
Çalıştırma: python3 Tools/blender/mahalle_doku.py [duvar cephe zemin demir ufuk]   Kaynak: Poly Haven CC0 (1k), KAYNAK klasöründe.
Atlas dikdörtgenleri: Tools/harita/mahalle_atlas.json (u0,v0,u1,v1; v aşağıdan yukarı)."""
import os, sys, json, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
KOK=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..')); CIK=os.path.join(KOK,'Assets/Textures/seh/'); KAYNAK=os.environ.get('SEH_KAYNAK','/root/almanci_kaynak/ph/seh/'); AJ=os.path.join(KOK,'Tools/harita/mahalle_atlas.json')
os.makedirs(CIK,exist_ok=True); R=random.Random(5); N=np.random.default_rng(5)
ATLAS=json.load(open(AJ)) if os.path.exists(AJ) else {}

# ---------- yardımcılar
def ph(ad,ao=.6):
    a=np.asarray(Image.open(KAYNAK+ad+'_diff.jpg').convert('RGB')).astype(np.float32)/255; f=KAYNAK+ad+'_ao.jpg'
    if ao and os.path.exists(f): a=a*(1-ao+ao*np.asarray(Image.open(f).convert('L').resize(a.shape[1::-1])).astype(np.float32)[...,None]/255)
    return a
def boy(a,w,h): return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((w,h),Image.LANCZOS)).astype(np.float32)/255
def gri(a): return a@np.array([.3,.59,.11],np.float32)
def ton(a,renk,sat=.0,kon=1.0):
    """dokunun ışıklılığını korur, ortalamasını renge çeker"""
    g=gri(a); g=g/max(.01,g.mean()); g=1+(g-1)*kon; c=np.array(renk,np.float32); r=a/np.maximum(gri(a)[...,None],.02); r=r/r.mean((0,1)); return np.clip(g[...,None]*c*(1-sat+sat*r),0,1)
def hx(s): return np.array([int(s[i:i+2],16) for i in(1,3,5)],np.float32)/255
def bul(h,w,s,yatay=True):
    """yatay (ve düşey) döşenen bulanık gürültü, 0-1"""
    a=nd.gaussian_filter(N.standard_normal((h,w)).astype(np.float32),s if not isinstance(s,tuple) else s,mode='wrap'); a-=a.min(); return a/a.max()
def esik(a,yuz): return a>np.quantile(a,1-yuz)
def dose(a,w,h,pxm,m,kay=True):
    """a dokusunu (m metre) w×h alana pxm çözünürlükle döşer; satır satır kaydırarak tekrarı kırar"""
    s=max(1,round(w/(pxm*m))); t=boy(a,w//s,w//s); t=np.tile(t,(math.ceil(h/t.shape[0])+1,s,1)); return (t if t.shape[1]==w else boy(t,w,t.shape[0]))[:h]
def kaydet(a,ad):
    im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); im.save(CIK+ad+'.png',optimize=True); print(ad,im.size,os.path.getsize(CIK+ad+'.png')//1024,'KB')

# ---------- duvar bantları
W=2048; PXM=W/18.6
BANT=[('siva',352,3.2),('dokuk',352,3.2),('tugla',352,3.2),('ahsap',288,2.6),('btb',160,1.45),('tas',192,1.75),('kiremit',352,3.2)]
def duvar():
    A=np.zeros((2048,W,3),np.float32); y=0; ATLAS['bant']={}
    def siva(h):
        a=ton(dose(ph('rough_plasterbrick_05'),W,h,PXM,3.1),(.83,.82,.80),.25,.55); b=ton(dose(ph('worn_mossy_plasterwall'),W,h,PXM,4.65),(.86,.85,.82),.2,.5); k=bul(h,W,(40,90))[...,None]; a=a*k+b*(1-k)
        a*=(1-.13*bul(h,W,(70,3))[...,None]**2)*(.94+.1*bul(h,W,60)[...,None])                               # akıntı izleri
        c=bul(h,W,5); d=bul(h,W,(28,28)); cat=np.exp(-((c-.5)/.006)**2)*(d>.62); a*=1-.42*nd.gaussian_filter(cat,.6)[...,None]
        y=esik(bul(h,W,14)+.25*bul(h,W,3),.045); y=nd.gaussian_filter(y.astype(np.float32),1.2)[...,None]; return a*(1-y)+a*y*np.array([.86,.84,.80])   # yama
    for ad,h,m in BANT:
        if ad=='siva': a=siva(h)
        elif ad=='dokuk':
            a=siva(h); t=ton(dose(ph('medieval_red_brick'),W,h,PXM,2.33),(.62,.42,.33),.8,1.2); al=bul(h,W,(20,30))+.42*bul(h,W,7)+.18*bul(h,W,2); m1=esik(al,.23); m2=esik(al,.31)
            ara=np.array([.66,.63,.58])*(.8+.35*bul(h,W,2))[...,None]; g=nd.gaussian_filter(m1.astype(np.float32),2.2); golge=np.clip(np.roll(1-g,5,0)*m1,0,1)[...,None]
            a=np.where(m2[...,None],ara,a); a=np.where(m1[...,None],t*(1-.55*golge),a); k=np.clip(nd.gaussian_filter(m2.astype(np.float32),1)-m2,0,1); a=np.clip(a+.16*k[...,None],0,1)
        elif ad=='tugla':
            a=ton(dose(ph('medieval_red_brick'),W,h,PXM,2.33),(.63,.36,.27),.7,1.15); b=ton(dose(ph('brick_wall_006'),W,h,PXM,3.1),(.66,.39,.29),.7,1.1); k=np.clip((bul(h,W,(60,120))-.5)*6+.5,0,1)[...,None]; a=a*k+b*(1-k); a*=(.86+.24*bul(h,W,40))[...,None]; a*=(1-.2*bul(h,W,(60,3))**2)[...,None]
            s=esik(bul(h,W,(18,26)),.05); s=nd.gaussian_filter(s.astype(np.float32),2.5)[...,None]*.5; a=a*(1-s)+s*np.array([.72,.68,.62])
        elif ad=='ahsap':
            g=gri(dose(np.rot90(ph('weathered_brown_planks')).transpose(0,1,2)[::,::],W,h,PXM,2.33)); d=dose(ph('weathered_brown_planks'),W,h,PXM,3.1); g=gri(d); g=g/g.mean(); a=np.repeat((.76*(1+(g-1)*.55))[...,None],3,2); n=16; bh=h//n
            for i in range(n):
                q=slice(i*bh,(i+1)*bh); u=np.linspace(0,1,bh); a[q]*=(.80+.24*u)[:,None,None]; a[i*bh:i*bh+3]*=np.array([.42,.55,.8])[:,None,None]; a[(i+1)*bh-2:(i+1)*bh]*=1.1; x=R.randrange(200)
                while x<W: a[q,x:x+2]*=.5; e=R.randrange(170,420); a[q,x:min(W,x+e)]*=R.uniform(.88,1.08); x+=e
            p=esik(bul(h,W,(3,22))+.5*bul(h,W,(2,9)),.07); p=nd.gaussian_filter(p.astype(np.float32),.7)[...,None]; a=a*(1-p)+p*np.array([.50,.42,.34])*(.7+.5*g[...,None])
        elif ad=='btb':
            c=5; k=N.random((h//c,W//c)); a=np.repeat(np.repeat(.62+.36*k,c,0),c,1)[...,None]; a=np.repeat(a,3,2); koy=np.repeat(np.repeat(N.random((h//c,W//c))<.16,c,0),c,1); a[koy]*=np.array([.62,.66,.72]); H=np.zeros((h,a.shape[1],3),np.float32); H[:a.shape[0]]=a; H[a.shape[0]:]=.8; a=np.concatenate([H,H[:,:W-H.shape[1]]],1)
            yy,xx=np.mgrid[:h,:W]; a[(yy%c==0)|(xx%c==0)]*=.72; f=np.clip(nd.gaussian_filter(esik(bul(h,W,12),.03).astype(np.float32),1),0,1)[...,None]; a=a*(1-f)+f*np.array([.62,.60,.56]); a*=(.92+.12*bul(h,W,30))[...,None]
        elif ad=='tas':
            g=dose(ph('stone_brick_wall_001'),W,h,PXM,3.1); g=ton(g,(.70,.67,.60),.2,.6); a=g*0+np.array([.74,.71,.64]); n=4; bh=h//n; dk=gri(dose(ph('rough_plasterbrick_05'),W,h,PXM,1.55)); dk/=dk.mean(); a*=dk[...,None]
            for i in range(n):
                x=-R.randrange(30)
                while x<W: e=R.randrange(46,92); b=slice(i*bh,(i+1)*bh); s=slice(max(0,x),min(W,x+e)); a[b,s]*=R.uniform(.80,1.1); a[b,s]*=np.array([1,R.uniform(.96,1.01),R.uniform(.9,1.02)]); a[b,max(0,x):max(0,x)+2]*=.55; x+=e
                a[i*bh:i*bh+2]*=.55; a[i*bh+2:i*bh+4]*=1.1
            a*=(.82+.3*bul(h,W,18))[...,None]
        else:
            a=dose(ph('clay_roof_tiles_02'),W,h,PXM,1.86); b=dose(ph('clay_roof_tiles'),W,h,PXM,1.86); k=np.clip((bul(h,W,(26,40))-.52)*5+.5,0,1)[...,None]; a=a*(1-.6*k)+b*.6*k; a=ton(a,(.56,.345,.26),.5,.9); q=nd.gaussian_filter(esik(bul(h,W,(7,9)),.13).astype(np.float32),2)[...,None]*.55; a=a*(1-q)+q*np.array([.40,.40,.28])*(.6+.8*gri(a)[...,None])
        A[y:y+h]=a[:h,:W]; p=4; A[y:y+p]=a[p:p+1]; A[y+h-p:y+h]=a[h-p-1:h-p]                                                       # bant sınırı sızmasın
        ATLAS['bant'][ad]=dict(v0=1-(y+h-p)/2048,v1=1-(y+p)/2048,m=m,u=1/18.6); y+=h
    kaydet(A,'seh_duvar')

# ---------- cephe atlası (çizimler 2 kat büyük yapılır)
S=2
F='/usr/share/fonts/truetype/'; KALIN=os.path.join(KOK,'Assets/Resources/Arayuz/YaziKalin.ttf')
def yaz(d,xy,t,b,renk,en=None,f=KALIN):
    ft=ImageFont.truetype(f,int(b))
    while en and ft.getlength(t)>en: b*=.95; ft=ImageFont.truetype(f,int(b))
    d.text(xy,t,font=ft,fill=renk,anchor='mm')
def rgb(c,k=1.): c=hx(c) if isinstance(c,str) else np.array(c); return tuple(int(max(0,min(1,v*k))*255) for v in c)
def cam(w,h,tul=False,isik=False,perde=None):
    """cam yüzeyi: içerisi + perde + gök yansıması"""
    yy,xx=np.mgrid[:h,:w].astype(np.float32); u=xx/w; v=yy/h; ic=np.array([.10,.12,.14]) if not isik else np.array([.62,.42,.20]); a=np.ones((h,w,3),np.float32)*ic*(1.15-.5*v)[...,None]
    if tul or isik:
        kv=.80+.13*np.sin(u*math.pi*2*R.uniform(5,8)+1.5*np.sin(v*3))+.05*np.sin(u*61); c=np.array([.93,.90,.83]) if not perde else np.array(perde); a=(a*.25+.75*c*kv[...,None]*(1.0-.12*v)[...,None]) if tul else a
        if not tul:
            m=(u<.2+.04*np.sin(v*5))|(u>.8-.04*np.sin(v*6)); a=np.where(m[...,None],np.array(perde or (.80,.52,.36))*kv[...,None],a)
        if isik: a=np.clip(a*np.array([1.05,.93,.70]),0,1)
    r=np.clip(1-v*1.15+.25*np.sin(u*2.2),0,1)*(.34 if not tul else .14); par=((u+v*.55)%1.0); r=r+np.where((par>.42)&(par<.60),.10,0)+np.where((par>.66)&(par<.69),.07,0); a=a*(1-r[...,None])+r[...,None]*np.array([.62,.74,.86]); return np.clip(a,0,1)
def cerceve(d,r,c,k=.0,g=3):
    """kabartmalı çıta"""
    x0,y0,x1,y1=[int(v) for v in r]; d.rectangle((x0,y0,x1,y1),fill=rgb(c)); d.line((x0,y1,x0,y0,x1,y0),fill=rgb(c,1.22),width=2); d.line((x0,y1,x1,y1,x1,y0),fill=rgb(c,.62),width=g)
def eski(im,guc=.5,pas=0):
    """boya dökülmesi ve kir"""
    a=np.asarray(im).astype(np.float32)/255; h,w=a.shape[:2]; k=bul(h,w,3)+.4*bul(h,w,1)+.35*np.linspace(0,1,h)[:,None]**3+.5*bul(h,w,(h/6,w/6)); m=nd.gaussian_filter(esik(k,.05*guc).astype(np.float32),.8)[...,None]; a=a*(1-m)+m*np.array([.45,.36,.28] if not pas else [.42,.22,.12]); a*=(1-.22*guc*bul(h,w,(h/9,w/14)))[...,None]; a*=(.93+.12*bul(h,w,1.2))[...,None]; return a
def pencere(w,h,tip,c,tul,isik,cizgi):
    """cizgi: cam göz dikdörtgenleri (0-1, y yukarıdan). Dönen: dizi"""
    w*=S; h*=S; im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im); cerceve(d,(0,0,w-1,h-1),c); per=[None,(.86,.62,.55),(.70,.78,.70),(.90,.84,.66),(.72,.74,.84)][R.randrange(5)]
    im=Image.fromarray((np.clip(eski(im,.0 if tip=='p' else .8),0,1)*255).astype(np.uint8)); full=Image.fromarray((cam(w,h,tul,isik,per)*255).astype(np.uint8)); d=ImageDraw.Draw(im)
    for x0,y0,x1,y1 in cizgi:
        q=(int(x0*w),int(y0*h),int(x1*w),int(y1*h)); im.paste(full.crop(q),q[:2]); d.line((q[0],q[3],q[0],q[1],q[2],q[1]),fill=rgb(c,.38),width=4); d.line((q[0],q[3],q[2],q[3],q[2],q[1]),fill=rgb(c,1.12),width=2)
    return np.asarray(im.resize((w//S,h//S),Image.LANCZOS)).astype(np.float32)/255
def goz(nx,ys,f=.07,m=.05,fy=.045):
    """nx sütun, ys: yatay bölme yükseklikleri (0-1)"""
    X=[(f+i*(1-2*f+m)/nx,f+(i+1)*(1-2*f+m)/nx-m) for i in range(nx)]; Y=[fy]+[v for y in ys for v in(y-m*.35,y+m*.35)]+[1-fy]; return [(a,Y[j],b,Y[j+1]) for j in range(0,len(Y),2) for a,b in X]
PEN={ # ad: (px w, px h, metre w, metre h, tür, renk, gözler)
 'giyotin_beyaz':(168,272,1.0,1.65,'a','#ECE7DA',goz(2,[.27,.52,.76])),'giyotin_kahve':(168,272,1.0,1.65,'a','#6B4228',goz(2,[.27,.52,.76])),'kanat_beyaz':(180,272,1.1,1.65,'a','#EFEBE0',goz(2,[.28])),'kanat_mavi':(180,272,1.1,1.65,'a','#3F6E86',goz(2,[.28,.64])),
 'kanat_yesil':(168,272,1.0,1.65,'a','#47604A',goz(2,[.28,.64])),'rum':(150,300,.9,1.8,'a','#5A3A26',goz(2,[.33,.66],.08)),'pima2':(262,222,1.6,1.35,'p','#F3F3F0',goz(2,[],.045,.055,.05)),'pima1':(130,222,.8,1.35,'p','#F3F3F0',goz(1,[],.09,.05,.05)),
 'pima3':(350,222,2.15,1.35,'p','#F0F0EC',goz(3,[],.035,.04,.05)),'alu':(290,222,1.8,1.35,'p','#8C7A5E',goz(3,[.3],.03,.03,.045)),'banyo':(96,110,.6,.65,'p','#EDEDE8',goz(1,[],.12,.05,.12))}
def nesne_dolap(w,h,tur):
    """vitrin içi: raflar ve mallar (her türün kendi düzeni)"""
    im=Image.fromarray((np.linspace((.34,.27,.20),(.16,.13,.10),h)[:,None,:].repeat(w,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im); c=lambda *p:R.choice(p)
    def raf(ys,ko='#7A5636'):
        for y in ys: d.rectangle((0,y,w,y+7),fill=ko); d.rectangle((0,y+7,w,y+13),fill=(20,15,11))
    if tur=='bakkal':
        ys=[int(h*k) for k in(.25,.46,.67,.9)]; raf(ys)
        for y in ys:
            x=6
            while x<w-20:
                n=R.randrange(3,7); bw=R.randrange(14,30); bh=int(h*.2*R.uniform(.55,.86)); r=c('#C93A2B','#E9B92E','#2F6DA8','#3E8A4B','#F1ECDD','#D9772B','#7A3C74')
                for i in range(n):
                    if x<w-bw: d.rectangle((x,y-bh,x+bw-3,y),fill=r); d.rectangle((x+3,y-bh*.65,x+bw-6,y-bh*.35),fill='#F6F0DC'); d.line((x,y-bh,x,y),fill=(255,240,220)); x+=bw
                x+=6
    elif tur=='kumas':
        for x in range(8,w-20,46): r=c('#A83240','#2E5C7A','#D8A93A','#4F7A56','#7B4B80','#E3D9C4','#C76B3B'); t=int(h*R.uniform(.12,.4)); d.rounded_rectangle((x,t,x+36,h*.98),10,fill=r); [d.line((x+q,t+8,x+q+R.randrange(-3,3),h*.98),fill=rgb(r,.75),width=2) for q in(9,18,27)]
        for x in range(20,w,90): d.ellipse((x,h*.05,x+44,h*.05+30),fill='#EADFC8',outline='#B79A6B',width=3)
    elif tur=='hirdavat':
        for i in range(70): x=R.randrange(w); y=R.randrange(int(h*.05),int(h*.7)); k=R.randrange(3); r=c('#B9BEC2','#7E868C','#C23B2C','#E0A82A','#3A6A9A'); (d.line((x,y,x,y+46),fill=r,width=6),d.rectangle((x-12,y-8,x+12,y+4),fill='#54493D')) if k==0 else d.ellipse((x,y,x+30,y+30),outline=r,width=6) if k==1 else d.rectangle((x,y,x+20,y+34),fill=r)
        for x in range(4,w-50,58): r=c('#D8472F','#2F78B5','#4E9A54','#E4B233'); d.polygon([(x,h*.76),(x+50,h*.76),(x+42,h),(x+8,h)],fill=r); d.ellipse((x,h*.73,x+50,h*.79),fill=rgb(r,.6))
    elif tur=='firin':
        ys=[int(h*k) for k in(.34,.60,.88)]; raf(ys,'#8A6238')
        for y in ys:
            for x in range(6,w-30,40): r=c('#C98A3F','#B8742E','#D9A35A'); d.ellipse((x,y-30,x+48,y+2),fill=r); d.arc((x+8,y-24,x+40,y),200,340,fill='#F0D9A6',width=3)
    elif tur=='kasap':
        d.rectangle((0,0,w,h),fill='#E6E1D6'); [d.line((0,y,w,y),fill='#C9C3B6',width=2) for y in range(0,h,28)]; [d.line((x,0,x,h),fill='#C9C3B6',width=2) for x in range(0,w,28)]; d.line((0,h*.12,w,h*.12),fill='#777C80',width=8)
        for x in range(24,w-30,54): L=int(h*R.uniform(.34,.5)); d.rounded_rectangle((x,h*.14,x+36,h*.14+L),16,fill='#A83A34'); d.rounded_rectangle((x+6,h*.18,x+16,h*.1+L),6,fill='#E8CFC0')
        d.rectangle((0,h*.72,w,h),fill='#F4F2EC'); [d.rounded_rectangle((x,h*.76,x+60,h*.86),8,fill=c('#B8443C','#D9857A','#8F2C2A')) for x in range(10,w-50,72)]
    elif tur=='manav':
        for j,y in enumerate((.42,.62,.82)):
            for x in range(4,w-60,84):
                r=c('#D0392B','#E88A25','#6BA03A','#E9C93C','#7A3563','#C9DB7A'); d.rectangle((x,h*y,x+78,h*(y+.17)),fill='#9A7446',outline='#5B4023',width=3)
                for q in range(26): a,b=x+4+R.randrange(60),h*y-14+R.randrange(26); d.ellipse((a,b,a+17,b+17),fill=rgb(r,R.uniform(.75,1.15)),outline=rgb(r,.55))
        [d.line((x,0,x,h*.1),fill='#444',width=2) for x in range(40,w,120)]; [d.ellipse((x-16,h*.08,x+16,h*.18),fill='#FFE9AE') for x in range(40,w,120)]
    elif tur=='berber':
        d.rectangle((0,0,w,h),fill='#CFE0DD'); d.rectangle((0,h*.62,w,h*.68),fill='#8C5A34')
        for x in range(20,w-120,170): d.rectangle((x,h*.1,x+120,h*.6),fill='#9FB9C4',outline='#6B4426',width=8); d.polygon([(x+10,h*.55),(x+60,h*.12),(x+90,h*.12),(x+40,h*.55)],fill='#C6D9E0'); d.rounded_rectangle((x+24,h*.70,x+96,h*.98),12,fill='#8E2B2B'); d.rounded_rectangle((x+38,h*.60,x+82,h*.74),8,fill='#A33535')
    elif tur=='zuccaciye':
        ys=[int(h*k) for k in(.3,.52,.74,.95)]; raf(ys,'#C9BFA8')
        for y in ys:
            for x in range(8,w-30,34): r=c('#E8E4DA','#4C78A8','#C4473A','#D9A441','#B7C4C9','#B87333'); k=R.randrange(4); d.ellipse((x,y-34,x+30,y-4),fill=r,outline=rgb(r,.6),width=2) if k==0 else d.polygon([(x+4,y-28),(x+26,y-28),(x+22,y),(x+8,y)],fill=r) if k==1 else (d.rectangle((x+11,y-36,x+19,y-22),fill=r),d.ellipse((x+3,y-26,x+27,y),fill=r)) if k==2 else d.rounded_rectangle((x+3,y-22,x+27,y),6,fill=r)
    elif tur=='ayakkabi':
        ys=[int(h*k) for k in(.28,.5,.72,.94)]; raf(ys,'#94714A')
        for y in ys:
            for x in range(8,w-44,52): r=c('#2B211B','#6E3F23','#A3282A','#D9CDB6','#1F3552'); [ (d.polygon([(x+q,y),(x+q,y-22),(x+q+10,y-22),(x+q+15,y-11),(x+q+30,y-6),(x+q+30,y)],fill=r)) for q in(0,14)]
    elif tur=='emlak':
        d.rectangle((0,0,w,h),fill='#4A4038')
        for x in range(10,w-70,84):
            for y in range(14,h-90,104): d.rectangle((x,y,x+72,y+92),fill='#F2EEDF'); d.rectangle((x+6,y+6,x+66,y+52),fill=c('#9DB7C9','#C7A98A','#B9C59A')); d.polygon([(x+16,y+50),(x+16,y+28),(x+36,y+14),(x+56,y+28),(x+56,y+50)],fill=c('#C96B4A','#EAD9B0','#8FA7B5')); yaz(d,(x+36,y+63),c('SATILIK','KİRALIK'),13,rgb('#B3241C')); [d.line((x+8,y+q,x+64,y+q),fill='#8C867A',width=2) for q in(74,81)]
    elif tur=='kuruyemis':
        for j,y in enumerate((.36,.6,.84)):
            for x in range(2,w-40,56): r=c('#B98545','#8A5A2C','#D8B36B','#6F3E24','#C9A24A','#7E8C3A'); d.rectangle((x,h*(y-.1),x+50,h*(y+.12)),fill='#D9C9A2',outline='#6B4B2A',width=3); d.pieslice((x+2,h*(y-.19),x+48,h*(y+.02)),180,360,fill=r); [d.point((x+R.randrange(5,45),h*(y-.1)-R.randrange(18)),fill=rgb(r,1.4)) for _ in range(30)]
    else: # lokal/kahve içi
        d.rectangle((0,0,w,h*.55),fill='#7C6A4E'); d.rectangle((0,h*.55,w,h),fill='#4A3524')
        for x in range(30,w-90,130): d.rectangle((x,h*.12,x+60,h*.34),fill='#D8CDB0',outline='#3A2717',width=5); d.ellipse((x-6,h*.66,x+84,h*.76),fill='#9A6B3C'); d.rectangle((x+34,h*.74,x+44,h),fill='#38261A'); [d.rectangle((x+q,h*.62,x+q+12,h*.68),fill='#B8322A') for q in(16,46)]
    return im
DUK=['bakkal','kumas','hirdavat','firin','kasap','manav','berber','zuccaciye','ayakkabi','emlak','kuruyemis','lokal']
DCER=['#7B2F27','#2F5D50','#D9D4C6','#6B4A2C','#A9AEB1','#2E5F86','#E6E0D0','#8A2D3B','#5B4632','#C9A23A','#3E4A3A','#6E3B22']
YAZ={'bakkal':'GÜNLÜK SÜT • YUMURTA','kumas':'PERDELİK • ÇEYİZLİK','hirdavat':'ANAHTAR YAPILIR','firin':'SICAK EKMEK','kasap':'KIYMA ÇEKİLİR','manav':'KARPUZ KESMECE','berber':'SAÇ • SAKAL','zuccaciye':'NE ALIRSAN','ayakkabi':'TAMİR OLUNUR','emlak':'SAHİBİNDEN','kuruyemis':'TAZE KAVRULDU','lokal':'ÇAY BAHÇEDEN'}
def vitrin(i,isik):
    w,h=340*S,254*S; tur=DUK[i]; c=DCER[i]; im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im); cerceve(d,(0,0,w,h),c); et=int(h*.20)
    for x in range(14,w-60,(w-28)//4): cerceve(d,(x+8,h-et+14,x+(w-28)//4-8,h-14),rgb and hx(c)*.86)
    im=Image.fromarray((np.clip(eski(im,.6),0,1)*255).astype(np.uint8)); x0,y0,x1,y1=18,int(h*.05),w-18,h-et; ic=nesne_dolap(x1-x0,y1-y0,tur); a=np.asarray(ic).astype(np.float32)/255; hh,ww=a.shape[:2]; yy,xx=np.mgrid[:hh,:ww].astype(np.float32); u=xx/ww; v=yy/hh
    a*=((1.0 if not isik else 1.25)*(1-.55*np.abs(u-.5)**2*2)*(1.05-.2*v))[...,None]; a=a*np.array([1.08,.98,.80]) if isik else a*.80; r=np.where(((u*1.3+v*.5)%.9>.38)&((u*1.3+v*.5)%.9<.55),.15,.05)+.2*np.clip(.5-v,0,1); a=a*(1-r[...,None])+r[...,None]*np.array([.70,.80,.88])
    im.paste(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)),(x0,y0)); d=ImageDraw.Draw(im); m=[x0+(x1-x0)*k//3 for k in(1,2)] if i%3 else [(x0+x1)//2]
    for x in m: cerceve(d,(x-7,y0,x+7,y1),c)
    cerceve(d,(x0,y0+int(h*.15),x1,y0+int(h*.15)+10),c); yaz(d,((x0+x1)/2,y0+h*.075),YAZ[tur],h*.085,'#F6EBC8',en=(x1-x0)*.8); d.rectangle((x0,y0,x1,y1),outline=rgb(c,.4),width=4)
    return np.asarray(im.resize((w//S,h//S),Image.LANCZOS)).astype(np.float32)/255
def kapi(tur,c):
    w,h=168*S,350*S; im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im); cerceve(d,(0,0,w,h),c); C=lambda bw,bh,**k:Image.fromarray((cam(bw,bh,**k)*255).astype(np.uint8))
    def pano(x0,y0,x1,y1): cerceve(d,(x0,y0,x1,y1),hx(c)*.86); cerceve(d,(x0+12,y0+12,x1-12,y1-12),hx(c)*1.06)
    if tur in('ahsap','eski'):
        im.paste(C(w-48,int(h*.14)),(24,20)); d.line((w/2,20,w/2,h*.16),fill=rgb(c),width=10)
        for x0,x1 in((22,w//2-6),(w//2+6,w-22)):
            for y0,y1 in((.20,.42),(.45,.60),(.63,.95)): pano(x0,int(h*y0),x1,int(h*y1))
        d.line((w/2,h*.18,w/2,h),fill=rgb(c,.35),width=5); [d.ellipse((x-9,h*.56,x+9,h*.56+18),fill='#C9A24A') for x in(w/2-22,w/2+22)]; d.ellipse((w/2-52,h*.33,w/2-28,h*.33+34),outline='#B08A3A',width=6)
    elif tur=='rum':
        im.paste(C(w-60,int(h*.2)),(30,24)); [d.line((w/2,24+h*.2,w/2+a,24),fill=rgb('#2A2A2A'),width=5) for a in(-120,-60,0,60,120)]
        for x0,x1 in((26,w//2-6),(w//2+6,w-26)): im.paste(C(x1-x0-28,int(h*.26)),(x0+14,int(h*.29))); [d.arc((x0+20,h*(.30+.06*q),x1-20,h*(.36+.06*q)),0,360,fill='#2B2B2B',width=5) for q in range(4)]; pano(x0,int(h*.60),x1,int(h*.76)); pano(x0,int(h*.78),x1,int(h*.96))
        d.line((w/2,h*.25,w/2,h),fill=rgb(c,.3),width=5)
    elif tur=='demir':
        im.paste(C(w-40,h-60),(20,24)); 
        for x in range(34,w-20,26): d.line((x,24,x,h-36),fill=rgb(c),width=7)
        for y in(.2,.5,.8): d.rectangle((20,h*y,w-20,h*y+12),fill=rgb(c))
        for y in(.27,.57): [d.ellipse((x,h*y,x+44,h*y+44),outline=rgb(c),width=7) for x in(44,104,196,250)]
        d.rectangle((w/2-10,20,w/2+10,h),fill=rgb(c,.8)); d.rectangle((20,h*.86,w-20,h-14),fill=rgb(c,.9)); d.rectangle((w/2+16,h*.5,w/2+30,h*.6),fill='#C9B26A')
    elif tur=='celik':
        for y0,y1 in((.05,.3),(.34,.5),(.54,.94)): pano(26,int(h*y0),w-26,int(h*y1))
        d.rounded_rectangle((w-62,h*.50,w-40,h*.58),6,fill='#D8D4C8'); yaz(d,(w/2,h*.17),str(R.randrange(3,60)),60,'#EDE6D0')
    elif tur=='dukkan':
        im.paste(C(w-52,int(h*.66)),(26,24)); d.rectangle((26,h*.22,w-26,h*.22+12),fill=rgb(c)); d.rectangle((26,h*.76,w-26,h-26),fill=rgb(c,.85)); d.rectangle((w-66,h*.42,w-54,h*.58),fill='#D8D4C8'); d.rounded_rectangle((w*.28,h*.32,w*.72,h*.38),8,fill='#B3241C'); yaz(d,(w/2,h*.35),'AÇIK',34,'#FFFFFF')
    a=eski(im,1.5 if tur=='eski' else .4,tur in('demir','celik')); return np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((w//S,h//S),Image.LANCZOS)).astype(np.float32)/255
def kepenk(renk,yazi,pas):
    w,h=340,254; a=np.ones((h,w,3),np.float32)*hx(renk); y=np.arange(h); a*=(.80+.24*np.abs(np.sin(y*math.pi/11)))[:,None,None]; a[y%11==0]*=.55; k=bul(h,w,(16,20))+.4*bul(h,w,3); m=nd.gaussian_filter(esik(k,pas).astype(np.float32),1.2)[...,None]; a=a*(1-m)+m*np.array([.42,.24,.13])*(.7+.5*bul(h,w,1.5))[...,None]; a*=(1-.25*bul(h,w,(40,3))**2)[...,None]
    im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)); d=ImageDraw.Draw(im)
    if yazi: q=Image.new('L',(w,h),0); yaz(ImageDraw.Draw(q),(w*.5,h*.52),yazi,58,190,en=w*.8); q=q.rotate(R.uniform(-5,5)); im.paste(Image.new('RGB',(w,h),R.choice(['#C23A2E','#243B63','#F2EBD6'])),(0,0),q)
    for _ in range(3): x,y=R.randrange(20,w-60),R.randrange(120,h-60); d.rectangle((x,y,x+30,y+42),fill=R.choice(['#EFE8D2','#E8D46A','#D9E2E6'])); d.rectangle((x+3,y+4,x+27,y+16),fill=R.choice(['#B3241C','#2B4C7E','#3C7A46'])); [d.line((x+4,y+q,x+26,y+q),fill='#777') for q in(22,27,32)]
    a=np.asarray(im).astype(np.float32)/255; a[-10:]*=.6; return a
def cephe():
    A=np.ones((2048,2048,3),np.float32)*.5; I=np.zeros((1024,2048,3),np.float32); C=ATLAS['cephe']={}
    def koy(ad,x,y,a,ek=None):
        h,w=a.shape[:2]; p=3
        for T,b in((A,a),(I,ek)) :
            if b is None: continue
            T[max(0,y-p):y+h+p,max(0,x-p):x+w+p]=np.pad(b,((min(y,p),p),(min(x,p),p),(0,0)),'edge')[:T.shape[0]-max(0,y-p),:T.shape[1]-max(0,x-p)]; T[y:y+h,x:x+w]=b
        C[ad]=[(x+.5)/2048,1-(y+h-.5)/2048,(x+w-.5)/2048,1-(y+.5)/2048]
    x=y=4; sh=0
    for ad,(w,h,mw,mh,t,c,g) in sorted(PEN.items(),key=lambda q:-q[1][1]):
        w,h=int(w*.79),int(h*.79)
        for v in('k','t'):
            if x+w+4>1024: x=4; y+=sh+7; sh=0
            s=R.random(); R.seed(ad+v); a=pencere(w,h,t,c,v=='t',False,g); R.seed(ad+v); koy(ad+'_'+v,x,y,a,pencere(w,h,t,c,v=='t',True,g)); x+=w+7; sh=max(sh,h)
    assert y+sh<1024,(y+sh)
    ATLAS['pen']={k:dict(w=v[2],h=v[3],goz=v[6]) for k,v in PEN.items()}
    for i,t in enumerate(DUK): R.seed(i); a=vitrin(i,False); R.seed(i); koy('vit_'+t,1028+i%3*341-(i%3>1),2+i//3*256,a,vitrin(i,True)) if i%3<2 else koy('vit_'+t,1028+682,2+i//3*256,a[:,:334],vitrin(i,True)[:,:334])
    R.seed(9); x=4; y=1032
    for ad,t,c in(('ahsap','ahsap','#6A3F25'),('yesil','eski','#4C6B52'),('mavi','eski','#4A7A93'),('rum','rum','#4B2E20'),('demir','demir','#2F3A36'),('celik','celik','#7A3B26'),('dukkan','dukkan','#A9ADAE'),('dukkan2','dukkan','#6E3B22')): koy('kapi_'+ad,x,y,kapi(t,c)); x+=175
    x=4; y=1032+357
    for ad,c,t,p in(('gri','#A7ADB0',None,.05),('mavi','#4F7C96','KİRALIK',.10),('yesil','#5E7F62',None,.16),('pas','#9A8F80','DEVREN',.30)): koy('kepenk_'+ad,x,y,kepenk(c,t,p)); x+=347
    # sağ alt: panjur, tente, düz yüzeyler
    x=1410; y=1032
    for ad,c in(('yesil','#4B6B50'),('beyaz','#E6E0D2'),('kahve','#6A4128'),('mavi','#4F7F97'),('bordo','#7C2F2B')):
        w,h=84*S,272*S; im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im); cerceve(d,(0,0,w,h),c); 
        for a,b in((.04,.48),(.52,.96)):
            d.rectangle((18,h*a,w-18,h*b),fill=rgb(c,.4))
            for q in range(int(h*a)+4,int(h*b)-8,17): d.rectangle((18,q,w-18,q+11),fill=rgb(c,.95)); d.line((18,q,w-18,q),fill=rgb(c,1.25),width=2)
        koy('panjur_'+ad,x,y,np.asarray(Image.fromarray((np.clip(eski(im,1.2),0,1)*255).astype(np.uint8)).resize((w//S,h//S),Image.LANCZOS)).astype(np.float32)/255); x+=91
    x=1870; y=1032
    for ad,c1,c2 in(('kirmizi','#B93A2E','#EFE6D2'),('yesil','#3F7352','#EFE6D2'),('mavi','#3C6288','#E9E2D2')):
        a=np.zeros((86,170,3),np.float32); a[:]=hx(c1); xx=np.arange(170); a[:,(xx//17)%2==1]=hx(c2); a*=(.72+.3*np.linspace(1,.4,86))[:,None,None]+.08; a*=(1-.3*bul(86,170,(20,4))**2)[...,None]; koy('tente_'+ad,x,y,np.clip(a,0,1)); y+=93
    ph_=lambda ad,w,h,m,renk,sat=.3,kon=1.:ton(dose(ph(ad),w,h,PXM*1.3,m)[:h,:w],renk,sat,kon)
    y=1032+357-6; y=1318
    a=np.ones((60,630,3),np.float32)*np.array([.80,.77,.70]); pr=np.interp(np.arange(60),[0,6,7,18,22,30,31,42,50,59],[1.1,1.05,.7,.95,1.12,.9,.62,.9,1.,.7]); a*=pr[:,None,None]; a*=(.85+.22*bul(60,630,6))[...,None]; koy('kornis',1410,y,np.clip(a,0,1)); y+=67
    y=1390
    a=ph_('weathered_brown_planks',310,70,2.33,(.44,.30,.20),.6,1.1); a[::14]*=.45; koy('sacak',1410,y,a); a=ph_('weathered_brown_planks',310,70,1.5,(.80,.79,.76),.1,.55); koy('boya',1728,y,a); y+=77
    a=ph_('dirty_concrete',150,150,2.3,(.62,.60,.57),.3,.9); koy('beton',1410,y,a); a=ph_('medieval_red_brick',150,150,1.8,(.60,.36,.28),.7,1.1); koy('tuglak',1567,y,a); a=ph_('rough_plasterbrick_05',150,150,2.,(.86,.85,.82),.2,.5); koy('sivak',1724,y,a); a=ph_('corrugated_iron',150,150,1.,(.55,.56,.55),.2,1.4); q=nd.gaussian_filter(esik(bul(150,150,8),.35).astype(np.float32),2)[...,None]; koy('sac',1881,y,a*(1-q)+q*np.array([.45,.26,.16])); y+=157
    # alt şerit: beyaz (köşe rengiyle boyanan) düz yüzey, mermer, cam karanlık
    a=np.ones((60,150,3),np.float32)*(.86+.1*bul(60,150,2))[...,None]; koy('duz',1410,y,a); a=ton(dose(ph('concrete_wall_006'),150,60,PXM,2.),(.83,.81,.77),.2,.4); koy('mermer',1567,y,a); koy('koyu',1724,y,np.ones((60,150,3),np.float32)*np.array([.10,.09,.09])); a=np.ones((60,150,3),np.float32)*np.array([.30,.31,.32])*(.8+.4*bul(60,150,3))[...,None]; koy('demir',1881,y,a)
    # saksı/çiçek yok: eşya listesinden. alt kalan alan: duvar ilan/yazıları
    y=1660; x=4
    for t,c,b in(('ÇÖP DÖKMEYİN','#B3241C',None),('PARK YAPMA','#1F3A63','#EDE5CF'),('SATILIK EV','#B3241C','#F0D94A'),('MAHALLEMİZE HOŞ GELDİNİZ','#F4EDDA','#2F6B4A'),('DİKKAT KÖPEK VAR','#111111','#F3EFE2')):
        im=Image.new('RGB',(300*S,96*S),b or '#CFCABD'); d=ImageDraw.Draw(im); yaz(d,(150*S,50*S),t,60*S,c,en=270*S); koy('ilan_%d'%((x-4)//307),x,y,np.asarray(Image.fromarray((np.clip(eski(im,1.),0,1)*255).astype(np.uint8)).resize((300,96),Image.LANCZOS)).astype(np.float32)/255); x+=307
    kaydet(A,'seh_cephe'); kaydet(I,'seh_vitrin_isik')

# ---------- zemin
def kare(ad,m,hed,b=1024):
    a=ph(ad); return boy(np.tile(a,(max(1,round(hed/m)),)*2+(1,)),b,b)
def zemin():
    n=1024
    a=kare('cobblestone_floor_08',2.2,4.4); c=kare('cobblestone_square',2.2,4.4); k=np.clip((bul(n,n,60)-.5)*4+.5,0,1)[...,None]; a=ton(a,(.47,.45,.42),.55,1.1)*k+ton(c,(.46,.44,.40),.4,1.1)*(1-k); a*=(.84+.28*bul(n,n,70))[...,None]; kaydet(a,'seh_parke')
    a=ton(kare('asphalt_02',4,8),(.33,.33,.332),.25,.45); b=ton(kare('worn_asphalt',2,8),(.33,.33,.33),.1,.7); k=np.clip((bul(n,n,90)-.45)*5+.5,0,1)[...,None]; a=a*k+b*(1-k); a*=(.88+.2*bul(n,n,40))[...,None]
    y=np.zeros((n,n),np.float32)
    for x0,y0,w,h in((150,90,190,330),(620,520,300,150),(420,800,120,170)): y[y0:y0+h,x0:x0+w]=1
    e=np.abs(nd.gaussian_filter(y,1)-.5)<.42; a=np.where(y[...,None]>.5,a*.90,a); a=np.where(e[...,None],a*.80,a); kaydet(a,'seh_asfalt')
    b=ton(kare('rectangular_paving',2,4),(.57,.55,.51),.25,.9); a=b.copy(); t=n//10
    for j in range(10):
        for i in range(5): x0=(i*2*t+(j%2)*t)%n; g=R.uniform(.84,1.08); q=(slice(j*t,(j+1)*t if j<9 else n),np.arange(x0,x0+2*t+(4 if i==4 else 0))%n); a[q[0],q[1]]=a[q[0],q[1]]*g
        a[j*t:j*t+3]*=.58; a[j*t+3:j*t+5]*=1.08
        for i in range(5): x0=(i*2*t+(j%2)*t)%n; a[j*t:(j+1)*t,x0:x0+3]*=.6
    a*=(.86+.24*bul(n,n,30))[...,None]; s=nd.gaussian_filter(esik(bul(n,n,7),.012).astype(np.float32),1.5)[...,None]; a*=1-.25*s; kaydet(np.clip(a,0,1),'seh_kaldirim')
    a=ton(kare('leafy_grass',2,6),(.36,.39,.23),.35,.9); b=ton(kare('sparse_grass',2,6),(.40,.38,.24),.5,.9); k=np.clip((bul(n,n,55)-.62)*5+.5,0,1)[...,None]; kaydet(a*(1-k)+b*k,'seh_cim')
    a=ton(kare('gravel_concrete',2,8),(.52,.48,.42),.3,1.); b=ton(kare('park_dirt',2,8),(.45,.40,.31),.5,1.); d=ton(kare('leafy_grass',2,8),(.37,.38,.25),.35,1.); k=np.clip((bul(n,n,60)-.5)*5+.5,0,1)[...,None]; a=a*k+b*(1-k); k=np.clip((bul(n,n,24)-.66)*8+.5,0,1)[...,None]; kaydet(a*(1-k)+d*k,'seh_avlu')
def demir():
    s=2; im=Image.new('RGBA',(512*s,512*s),(46,44,44,0)); d=ImageDraw.Draw(im); K=(52,50,50,255); G=(92,90,88,255)
    def cub(x0,y0,x1,y1,w=9): d.line((x0*s,y0*s,x1*s,y1*s),fill=K,width=w); d.line((x0*s-2,y0*s-2,x1*s-2,y1*s-2),fill=G,width=2)
    # üst: balkon korkuluğu 512x192 (2.4 m x .95)
    for y in(8,150,184): cub(0,y,512,y,14)
    for x in range(16,512,32): cub(x,8,x,184,8)
    for x in range(0,512,64): d.arc(((x+4)*s,80*s,(x+60)*s,136*s),0,360,fill=K,width=9); d.arc(((x+18)*s,94*s,(x+46)*s,122*s),0,360,fill=K,width=6)
    # sol alt: pencere demiri 200x300, sağ alt: tel örgü/asma kafes 280x300
    for y in(206,304,404,500): cub(4,y,196,y,11)
    for x in range(8,200,31): cub(x,204,x,504,9)
    for y in(226,326,426): [d.arc(((x+3)*s,y*s,(x+59)*s,(y+56)*s),0,360,fill=K,width=7) for x in(8,70,132)]
    kt=Image.new('RGBA',im.size,(0,0,0,0)); kd=ImageDraw.Draw(kt)
    for i in range(-320,320,22): kd.line(((224+i)*s,204*s,(224+i+300)*s,504*s),fill=K,width=5); kd.line(((508-i)*s,204*s,(508-i-300)*s,504*s),fill=K,width=5)
    q=(222*s,202*s,510*s,506*s); im.paste(kt.crop(q),q[:2])
    d.rectangle((222*s,202*s,510*s,506*s),outline=K,width=12); im.resize((512,512),Image.LANCZOS).save(CIK+'seh_demir_kes.png',optimize=True); q=lambda x0,y0,x1,y1:[x0/512,1-y1/512,x1/512,1-y0/512]; ATLAS['demir']=dict(korkuluk=q(0,1,512,191),pencere=q(1,201,199,507),tel=q(222,202,510,507)); print('seh_demir_kes')
def ufuk():
    """karşı yaka şeridi 2048x512: üst üste evler, cami, kule; üst kenar alfa yerine model geometrisiyle kesilir"""
    w,h=2048,512; im=Image.new('RGB',(w,h),'#A9B8BE'); d=ImageDraw.Draw(im); R.seed(3); ren=['#D9C7A6','#CDAE8B','#E3D9C6','#C99C7C','#B8B4A6','#D8B7A0','#C7C9BE','#E0CFA8','#B98F78','#CBBFAE','#A9B3B0']
    for sat in range(15):
        y0=int(20+sat*33); k=.72+.28*sat/14; x=-R.randrange(20)
        while x<w:
            bw=R.randrange(18,44); bh=R.randrange(24,58); c=R.choice(ren); pus=np.array([.70,.76,.80]); cc=hx(c)*k+pus*(1-k); d.rectangle((x,y0+24-bh//3,x+bw,y0+90),fill=rgb(cc)); d.rectangle((x+bw*.8,y0+24-bh//3,x+bw,y0+90),fill=rgb(cc,.82)); ch=hx(R.choice(['#A85B40','#96523C','#B36A4A','#8C8C86']))*k+pus*(1-k); t=y0+24-bh//3
            d.polygon([(x-2,t),(x+bw*.2,t-8),(x+bw*.8,t-8),(x+bw+2,t)],fill=rgb(ch)); 
            for yy in range(t+5,y0+90,11):
                for xx in range(int(x)+4,int(x+bw)-4,8): d.rectangle((xx,yy,xx+3,yy+5),fill=rgb(cc,.52))
            x+=bw+R.randrange(-3,4)
            if R.random()<.12: a=R.randrange(10,20); d.ellipse((x-a,y0+20-a,x+a,y0+30),fill=rgb(hx('#5E7350')*k+pus*(1-k))); x+=6
    a=np.asarray(im).astype(np.float32)/255; a*=(.94+.1*bul(h,w,3))[...,None]; a[:4]=a[4]; 
    B=np.zeros((1024,2048,3),np.float32); B[:512]=a; B[512:]=.7
    t=ton(np.tile(boy(ph('rough_plasterbrick_05'),256,256),(2,8,1)),(.74,.75,.74),.2,.7); B[512:]=t; B[512:700,:900]*=np.array([.86,.80,.72]); im=Image.fromarray((B*255).astype(np.uint8)); d=ImageDraw.Draw(im)
    for y in range(540,690,24): [d.rectangle((x,y,x+6,y+13),fill=rgb('#5C5A58')) for x in range(10,890,26)]
    for x in range(900,1500,20): d.line((x,512,x,700),fill=rgb('#8E979A'),width=2)
    B=np.asarray(im).astype(np.float32)/255; kaydet(B,'seh_ufuk'); ATLAS['ufuk']=dict(evler=[0,.5,1,1],tas=[0,.32,.43,.5],kursun=[.44,.32,.73,.5],duz=[.75,.02,.99,.48])
if __name__=='__main__':
    sec=[a for a in sys.argv[1:] if a!='--'] or ['duvar','cephe','zemin','demir','ufuk']
    for s in sec: globals()[s](); json.dump(ATLAS,open(AJ,'w'),indent=0)
