"""Oda kabukları (zemin/duvar) ve odaya özel baskılar. mekan_doku.py çağırır."""
from mekan_doku import *
# ------------------------------------------------ kabuk yardımcıları (D piksel/m)
def catlak(a,t,n=5,renk=(120,100,76)):
    h,w=a.shape[:2]; z=Ciz(w,h,a,2); g=random.Random(t)
    for _ in range(n):
        x,y=g.random()*w,g.random()*h; b=g.random()*6.3; P=[(x,y)]
        for _ in range(g.randint(5,14)): b+=g.uniform(-.7,.7); x+=8*cos(b); y+=8*sin(b); P.append((x,y))
        z.cgi(P,renk,.7); z.cgi([(p[0]+1,p[1]+1) for p in P],tuple(min(255,v+90) for v in renk),.5)
    return z.son()
def ust_siva(w,h,renk,t,kir=.35):
    a=ph('yellow_plaster',w,h,renk=renk,guc=.7,kir=.45); a=leke(a,np.asarray(renk)*c(214,182,128),t,h*.8,.5,kir); a=leke(a,np.asarray(renk)*.62,t+5,50,.72,.3); y=np.linspace(1,0,h)[:,None,None]; a=a*(1-.16*esik(y,.72,1)); return catlak(a,t,int(w/170))
def lambri(w,h,D,renk,t,tahta=.105):
    """Yağlı boya ahşap lambri: derz, tahta başına ton, darbe ve dökük."""
    n=max(1,round(w/(tahta*D))); X=np.arange(w)*n/w; k=np.minimum(X.astype(int),n-1); u=X-k; g=np.random.default_rng(t); ton=(.92+.16*g.random(n))[k]; f=np.interp(u,[0,.05,.1,.17,.85,.93,1],[.42,.6,1.2,1.02,1.0,.86,.42])
    a=np.ones((h,w,3))*np.asarray(renk)*(ton*f)[None,:,None]; s=np.asarray(Image.fromarray((g.random((6,w))*255).astype('uint8')).resize((w,h),Image.BICUBIC),float)/255; a*=(.93+.14*s)[...,None]
    y=np.linspace(0,1,h)[:,None]; m=esik(gur(h,w,26,t+1,5)*.75+gur(h,w,150,t+2)*.25+.13*esik(y,.72,1)+.05*np.exp(-((y-.28)/.07)**2),.815,.835); al=c(132,112,78)*(.7+.5*gur(h,w,7,t))[...,None]; a=a*(1-.35*np.roll(m,1,0)*(1-m))[...,None]; a=kar(a,al,m); a=leke(a,np.asarray(renk)*.5,t+4,90,.55,.45); return a*(1-.3*esik(y,.9,1))[...,None]
def kaymaz(a,D,x0,y0,x1,y1,g=.35,renk=(120,104,84),t=0):
    """Yürüme izi: (metre, doku sol üstten) çizgisi boyunca aşınma."""
    h,w=a.shape[:2]; y,x=np.mgrid[0:h,0:w]/D; dx,dy=x1-x0,y1-y0; k=np.clip(((x-x0)*dx+(y-y0)*dy)/(dx*dx+dy*dy),0,1); d=np.hypot(x-x0-k*dx,y-y0-k*dy); return kar(a,a*.55+c(*renk)*.45,np.exp(-(d/.42)**2)*g*(.55+.6*gur(h,w,50,t)))
def levha(w,h,zemin,t=0,kir=.25,k=2): return Ciz(w,h,np.clip(np.ones((h,w,3))*c(*zemin)*(.94+.1*gur(h,w,60,t))[...,None],0,1),k)
def cerceve(a,r=(110,66,34),w=9,ic=(238,230,208),iw=9):
    """Baskının çevresine paspartu + çerçeve boyar (kenar kutusu geometriden gelir)."""
    h0,w0=a.shape[:2]; z=Ciz(w0+2*(w+iw),h0+2*(w+iw),r,1); W,H=z.w,z.h; z.kut(1,1,W-2,H-2,tuple(min(255,int(v*1.35)) for v in r)); z.kut(3,3,W-6,H-6,r); z.kut(w-2,w-2,W-2*w+4,H-2*w+4,tuple(int(v*.5) for v in r)); z.kut(w,w,W-2*w,H-2*w,ic); b=z.son(); b[w+iw:w+iw+h0,w+iw:w+iw+w0]=a; b[w+iw-1:w+iw,w+iw:w+iw+w0]*=.6; return b
def portre(ad,w,h,yas=1,ust=.17,sol=.12,en=.76,gun=.0):
    i=Image.open(f'{IS}/portre_{ad}.png').convert('RGB'); W,H=i.size; q=W*en; i=i.crop((int(W*sol),int(H*ust),int(W*sol+q),int(H*ust+q*h/w))).resize((w,h),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6)); a=sepya(dizi(i),yas); y,x=np.mgrid[0:h,0:w]; v=((x/w-.5)**2+(y/h-.48)**2); a=kar(a,np.ones_like(a)*(c(214,190,150) if yas>.5 else c(120,140,150)),esik(v,.16,.34)*.8); return soluk(a,.3,3)
def halic(w,h,t=0,gece=False):
    """Gün batımında Haliç: kat kat siluet, kubbeler, minareler, su."""
    a=np.linspace(0,1,h)[:,None,None]; G=[c(70,64,104),c(214,120,84),c(250,196,110)] if not gece else [c(12,16,40),c(50,40,80),c(190,110,70)]; u=np.clip(a/.62,0,1); s=np.where(u<.55,G[0]+(G[1]-G[0])*u/.55,G[1]+(G[2]-G[1])*(u-.55)/.45)*np.ones((h,w,1)); z=Ciz(w,h,s,3); g=random.Random(t); z.dai(w*.68,h*.45,h*.055,(255,236,180))
    def sil(y0,yk,r,cami):
        x=-5
        while x<w: b=g.uniform(.03,.06)*w; q=yk*g.uniform(.4,1)*h; z.kut(x,y0*h-q,b+1,q+3,r); g.random()<.5 and z.cok([(x,y0*h-q),(x+b/2,y0*h-q-.02*h),(x+b,y0*h-q)],r); x+=b
        for cx,k in cami:
            X,B=cx*w,k*h; Y=y0*h-yk*h*.55; z.kut(X-B*.5,Y-B*.16,B,B*.9,r); z.dai(X,Y-B*.18,B*.3,r,B*.3); [z.dai(X+q*B*.38,Y-B*.06,B*.15,r) for q in (-1,1)]; z.cgi([(X,Y-B*.48),(X,Y-B*.6)],r,1)
            for q in (-.66,.66): z.kut(X+q*B-B*.03,Y-B*.85,B*.06,B*1.4,r); z.cok([(X+q*B-B*.045,Y-B*.85),(X+q*B,Y-B*1.12),(X+q*B+B*.045,Y-B*.85)],r); z.kut(X+q*B-B*.05,Y-B*.55,B*.1,B*.03,r)
    sil(.6,.10,(150,86,84),[(.2,.16)]); sil(.62,.12,(96,54,66),[(.45,.24)]); sil(.65,.08,(48,30,46),[(.84,.17)]); d=z.son(); n=int(h*.35); d[-n:]=d[h-2*n:h-n][::-1]*.72; r=np.asarray(Image.fromarray((np.random.default_rng(t).random((n,max(2,w//14)))*255).astype('uint8')).resize((w,n),Image.BICUBIC),float)/255; d[-n:]*=(.72+.55*r)[...,None]
    z=Ciz(w,h,d,3); X,Y=w*.33,h*.8; S=(26,18,30); z.cok([(X-w*.13,Y-h*.03),(X+w*.13,Y-h*.03),(X+w*.1,Y+h*.03),(X-w*.11,Y+h*.03)],S); z.kut(X-w*.06,Y-h*.08,w*.12,h*.05,S); z.kut(X-w*.005,Y-h*.14,w*.018,h*.08,S); [z.kut(X-w*.05+i*w*.022,Y-h*.066,w*.012,h*.018,(255,206,120)) for i in range(5)]; [z.cgi([(q*w-4,r*h-2),(q*w,r*h),(q*w+4,r*h-2)],(60,44,60),1) for q,r in ((.55,.2),(.6,.24),(.5,.27))]; return z.son()
def hatira(w,h):
    """Kahvehane hatırası: yan yana sepya portreler."""
    a=np.ones((h,w,3))*c(150,140,130); K=('nevzat','orhan'); n=2; q=int(w/n*1.12)
    for i,k in enumerate(K):
        im=Image.open(f'{IS}/portre_{k}.png').convert('RGB'); W,H=im.size; im=im.crop((int(W*.08),int(H*.2),int(W*.92),int(H*.92))).resize((q,h),Image.LANCZOS); i%3==1 and None; im=im.transpose(Image.FLIP_LEFT_RIGHT) if i==0 else im; b=dizi(im)*(.9+.08*(i%2)); x=int(i*w/n-q*.05); x0,x1=max(0,x),min(w,x+q); m=np.interp(np.arange(q),[0,q*.12,q*.88,q],[0,1,1,0])[x0-x:x1-x][None,:,None]; a[:,x0:x1]=a[:,x0:x1]*(1-m)+b[:,x0-x:x1-x]*m
    return soluk(sepya(a,1),.45,4)
def takvim(w,h):
    z=levha(w,h,(244,238,222),1); hh=int(h*.42); z.i.paste(pil(soluk(halic(w-8,hh,5),.1)).resize(((w-8)*2,hh*2)),(8,8)); y=hh+6; z.kut(4,y,w-8,h*.1,(178,30,36)); z.yaz('TEMMUZ 2026',w/2,y+h*.05,h*.055,(255,244,226),en=w*.8); y+=h*.125; b=(w-20)/7
    for i,g in enumerate(('Pt','Sa','Ça','Pe','Cu','Ct','Pz')): z.yaz(g,10+b*(i+.5),y+4,h*.034,(178,30,36) if i>4 else (50,46,44))
    for d in range(1,32): k=d+1; X,Y=10+b*(k%7+.5),y+h*.055+(k//7)*h*.062; z.yaz(str(d),X,Y,h*.042,(178,30,36) if k%7>4 else (40,38,40)); d<15 and z.cgi([(X-b*.28,Y+6),(X+b*.28,Y-6)],(40,60,130),1)
    z.dai(10+b*(16%7+.5),y+h*.055+2*h*.062,b*.48,None,h*.034,(200,30,30),1.6); z.yaz('Fıstıklı Esnaf Odası',w/2,h-h*.035,h*.032,(90,70,60),IT); z.kut(0,0,w,7,(150,40,36)); return soluk(z.son(),.12,2)
def saat(w):
    z=Ciz(w,w,(112,66,34),3); r=w/2; z.dai(r,r,r-1,(84,48,26)); z.dai(r,r,r*.93,(150,92,46)); z.dai(r,r,r*.84,(60,36,20)); z.dai(r,r,r*.81,(244,236,214))
    for i in range(60): a=i*pi/30; z.cgi([(r+r*.77*sin(a),r-r*.77*cos(a)),(r+r*(.7 if i%5==0 else .74)*sin(a),r-r*(.7 if i%5==0 else .74)*cos(a))],(40,34,30),1.6 if i%5==0 else .7)
    for i in range(1,13): a=i*pi/6; z.yaz(str(i),r+r*.58*sin(a),r-r*.58*cos(a),r*.2,(36,30,28),SE)
    for a,l,k in ((pi/6*4.35,.38,4),(pi/6*4.2,.62,2.6)): z.cgi([(r-r*.1*sin(a),r+r*.1*cos(a)),(r+r*l*sin(a),r-r*l*cos(a))],(24,20,20),k)
    z.dai(r,r,r*.05,(150,40,34)); z.yaz('Kuvars',r,r*1.32,r*.09,(120,90,60),IT); return leke(z.son(),c(170,130,70),3,60,.6,.3)
def tahta_yazi(w,h,satir,bas,zemin=(34,62,50),renk=(236,238,226),boy=None,vurgu=()):
    """Tebeşirle yazılmış kara tahta."""
    a=np.ones((h,w,3))*c(*zemin)*(.8+.4*gur(h,w,90,2))[...,None]; a=kar(a,np.ones_like(a)*c(170,180,170),gur(h,w,140,6)*.22); z=Ciz(w,h,a,2); z.yaz(bas,w/2,h*.09,h*.095,(250,226,140),en=w*.9); z.cgi([(w*.06,h*.165),(w*.94,h*.16)],renk,1.5); n=len(satir); b=boy or h*.78/n
    for i,s in enumerate(satir):
        y=h*.215+b*(i+.5); q=(250,190,120) if i in vurgu else renk; s=(s,) if isinstance(s,str) else s
        if len(s)==1: z.yaz(s[0],w/2,y,b*.6,q,IT,en=w*.88)
        else: z.yaz(s[0],w*.06,y,b*.62,q,capa='lm',en=w*.56); z.yaz(s[1],w*.94,y,b*.62,q,capa='rm')
    d=z.son(); return np.clip(d*(.86+.2*np.random.default_rng(1).random((h,w)))[...,None],0,1)
def teneke(w,h,satir,zemin=(246,240,222),renk=(172,30,32),kenar=True,pas=.5,t=0):
    """Emaye/teneke levha. satir: (yazı, y oranı, boy oranı, renk, font)"""
    z=levha(w,h,zemin,t)
    if kenar: z.kut(4,4,w-8,h-8,None,6,renk,2.5); z.kut(9,9,w-18,h-18,None,4,renk,1)
    for s in satir: z.yaz(s[0],w/2,h*s[1],h*s[2],s[3] if len(s)>3 else renk,s[4] if len(s)>4 else F1,en=w*.86)
    a=z.son(); m=esik(gur(h,w,24,t+3,5)*.8+gur(h,w,100,t)*.2,.8-.1*pas,.84-.1*pas); y,x=np.mgrid[0:h,0:w]; k=np.minimum(np.minimum(x,w-x),np.minimum(y,h-y)); m=np.maximum(m,esik(6-k+6*(gur(h,w,14,t+1)-.5),1,6)*.7); return tane(kar(a,c(110,62,36)*(.6+.7*gur(h,w,6,t))[...,None],m*.85),.012,t)
def istaka(w=300,h=120):
    z=Ciz(w,h,dizi(pil(ahsap('wood_table_worn',(120,70,38),2)).resize((w,h))),3); R={'k':(200,30,34),'m':(30,80,180),'s':(24,24,28),'t':(226,130,20)}
    for y,S in ((8,'5k 6k 7k _ 9s 9k 9m _ 11t 12t 13t'),(66,'1m 2m 3m 4m _ 13s 13k 13t _ 8k')):
        x=10
        for p in S.split():
            if p=='_': x+=12; continue
            z.kut(x,y+1,24,42,(150,136,110),4); z.kut(x,y,23.5,40,(246,240,220),4); z.yaz(p[:-1],x+12,y+14,19,R[p[-1]],LS); z.dai(x+12,y+31,4,R[p[-1]]); x+=26
    return z.son()
def tavla(w=330,h=260):
    a=np.asarray(pil(ahsap('wood_table_worn',(110,62,34),3)).resize((w,h)),float)/255; z=Ciz(w,h,a,3)
    for s in (0,1):
        X=10+s*(w/2-3); L=w/2-18; z.kut(X,10,L,h-20,(206,160,100)); b=L/6
        for i in range(6): r=(84,34,24) if i%2 else (240,218,170); z.cok([(X+i*b,10),(X+i*b+b,10),(X+i*b+b/2,h*.44)],r); r=(240,218,170) if i%2 else (84,34,24); z.cok([(X+i*b,h-10),(X+i*b+b,h-10),(X+i*b+b/2,h*.56)],r)
        for i,(k,n) in enumerate(((0,3),(3,2),(5,4))):
            for j in range(n):
                q=(236,226,204) if (i+s)%2 else (44,28,24); y=20+j*17 if i!=1 else h-20-j*17; Z=X+k*b+b/2; z.dai(Z+1,y+1.5,9,(60,34,20)); z.dai(Z,y,8.6,q); z.dai(Z,y,5,None,cz=tuple(int(v*.75) for v in q),cw=1)
    z.kut(w/2-4,0,8,h,(80,44,24)); [z.kut(w*.68+i*20,h*.47+i*6,11,11,(248,246,236),2) or z.dai(w*.68+i*20+5.5,h*.47+i*6+5.5,1.4,(20,20,20)) for i in (0,1)]; return z.son()
def gazete(w,h,bas='FISTIKLI POSTASI',man=('GURBETÇİLER','YOLA ÇIKTI'),t=0,renk=(180,28,30)):
    z=levha(w,h,(230,224,206),t); g=random.Random(t); z.kut(6,6,w-12,h*.12,renk); z.yaz(bas,w/2,6+h*.06,h*.08,(255,250,236),SE,en=w*.86); y=h*.18; [z.yaz(m,w/2,y+i*h*.085+h*.03,h*.078,(24,24,26),F1,en=w*.9) for i,m in enumerate(man)]; y+=h*.085*len(man)+6
    z.i.paste(pil(soluk(halic(int(w*.55),int(h*.24),t+9),.3)).resize((int(w*.55)*2,int(h*.24)*2)),(int(8*2),int(y*2)))
    for X0,X1,Y0 in ((w*.6,w-8,y),(8,w*.32,y+h*.26),(w*.35,w*.64,y+h*.26),(w*.67,w-8,y+h*.26)):
        Y=Y0
        while Y<(y+h*.24 if Y0==y else h-8): z.kut(X0,Y,(X1-X0)*g.uniform(.8,1),1.2,(120,116,108)); Y+=3.4
    return z.son()
def kagit_oyun(w,h):
    z=levha(w,h,(248,246,240),1); 
    for i,(n,s,r) in enumerate((('A','♥',(196,24,30)),('K','♠',(20,20,24)),('7','♦',(196,24,30)),('Q','♣',(20,20,24)))): X=i*w/4; z.kut(X+1,1,w/4-2,h-2,(250,248,240),3,(150,146,136),.8); z.yaz(n,X+w/14,h*.15,h*.2,r,LS); z.yaz(s,X+w/8,h*.55,h*.42,r,'/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
    return z.son()
def paket(w,h,ad,alt,r,r2,sekil,t=0,yazi=(255,250,236)):
    """Kurmaca ürün ambalajı. sekil: çizim türü."""
    z=Ciz(w,h,np.linspace(c(*r)*1.1,c(*r)*.8,h)[:,None,:]*np.ones((1,w,1)),3); g=random.Random(t); x,y,q=w/2,h*.64,min(w,h)*.27; k=t%4
    if k==0: z.dai(x,y,q*1.35,r2)
    elif k==1: z.cok([(0,h*.42),(w,h*.34),(w,h*.9),(0,h*.98)],r2)
    elif k==2: [z.cok([(x,y),(x+w*1.4*cos(a),y+w*1.4*sin(a)),(x+w*1.4*cos(a+.2),y+w*1.4*sin(a+.2))],r2) for a in [i*2*pi/16 for i in range(16)]]; z.dai(x,y,q*1.1,(250,244,226))
    else: z.kut(w*.1,h*.42,w*.8,h*.44,r2,8)
    A=lambda *p:z.dai(*p)
    if sekil=='bardak': z.cok([(x-q*.5,y-q*.8),(x+q*.5,y-q*.8),(x+q*.28,y-.05*q),(x+q*.48,y+q*.7),(x-q*.48,y+q*.7),(x-q*.28,y-.05*q)],(168,44,14)); z.dai(x,y+q*.8,q*.85,(246,242,232),q*.16); z.dai(x,y-q*.8,q*.5,(206,90,40),q*.1)
    elif sekil=='yaprak': [z.cok([(x,y+q*.7),(x+q*cos(a)*.55-q*.2*sin(a),y+q*sin(a)*.6),(x+q*1.1*cos(a),y+q*1.1*sin(a)),(x+q*cos(a)*.55+q*.2*sin(a),y+q*sin(a)*.6)],v) for a,v in ((-2.4,(54,110,48)),(-1.57,(84,146,60)),(-.75,(54,110,48)))]
    elif sekil=='top': [A(x+a*q,y+b*q,q*.38,v) or A(x+a*q-q*.12,y+b*q-q*.12,q*.1,(255,240,210)) for a,b,v in ((-.42,.3,r),(.42,.3,r),(0,-.3,r))]
    elif sekil=='domates': A(x,y,q*.8,(206,40,28),q*.7); A(x-q*.25,y-q*.25,q*.2,(240,120,90)); [z.cok([(x,y-q*.5),(x+q*.45*cos(a),y-q*.62+q*.2*sin(a)),(x+q*.1,y-q*.62)],(60,120,40)) for a in (0,1.2,2.4,3.6,4.8)]
    elif sekil=='bugday': [z.cgi([(x+s*q*.3,y+q),(x+s*q*.6,y-q*.9)],(150,100,30),1.4) or [z.dai(x+s*q*(.42+.03*i)+e*3,y+q*(.1-.17*i),3.2,(222,168,60),5) for i in range(6) for e in (-1,1)] for s in (-1,0,1)]
    elif sekil=='kopuk': [A(x+g.uniform(-1,1)*q*1.2,y+g.uniform(-.9,.9)*q,g.uniform(.1,.36)*q,(236,246,255),None,(150,190,230),.7) for _ in range(22)]
    elif sekil=='inek': A(x,y,q*.75,(250,248,240),q*.62); A(x-q*.3,y-q*.1,q*.24,(60,44,40)); A(x,y+q*.35,q*.45,(240,180,170),q*.25); [A(x+s*q*.7,y-q*.35,q*.25,(250,248,240),q*.13) for s in(-1,1)]; [A(x+s*q*.25,y-q*.12,q*.06,(20,20,20)) for s in(-1,1)]
    elif sekil=='gofret': [z.kut(x-q*.95+i*4,y-q*.45+i*q*.34,q*1.8,q*.27,v,2) for i,v in enumerate(((150,90,40),(90,50,26),(196,130,64)))]
    elif sekil=='gul': cicek(z,x,y,q*.9,(214,60,96),n=7)
    elif sekil=='ari': A(x,y,q*.6,(240,184,40),q*.42); [z.kut(x-q*.25+i*q*.25,y-q*.38,q*.1,q*.76,(40,30,20)) for i in range(3)]; [A(x+s*q*.25,y-q*.5,q*.3,(236,244,250),q*.2) for s in(-1,1)]
    elif sekil=='balik': A(x,y,q*.8,(120,150,180),q*.36); z.cok([(x+q*.6,y),(x+q*1.1,y-q*.4),(x+q*1.1,y+q*.4)],(120,150,180)); A(x-q*.5,y-q*.06,q*.07,(20,20,20))
    elif sekil=='biber': [z.cgi([(x+s*q*.4,y-q*.7),(x+s*q*.3,y),(x+s*q*.5-q*.2,y+q*.8)],(196,30,24),q*.26) or A(x+s*q*.4,y-q*.72,q*.14,(60,120,40)) for s in(-1,.6)]
    z.yaz(ad,x,h*.17,h*.17,yazi,F1,en=w*.9,kon=(tuple(int(v*.45) for v in r),1)); z.yaz(alt,x,h*.31,h*.085,yazi,F1,en=w*.84); z.kut(0,h*.93,w,h*.07,tuple(int(v*.6) for v in r)); z.yaz('NET 500 g',w*.5,h*.965,h*.05,yazi,LS); a=z.son(); xx=np.linspace(0,1,w); return np.clip(a*(.9+.16*np.exp(-((xx-.3)/.14)**2))[None,:,None],0,1)
def hali(w,h,t,zemin,orta,krem=(232,214,176),koyu=(30,34,66),geyik=False):
    """Makine halısı: kenar suyu, köşebent, göbek; kilim gibi çözünürlükten kareli."""
    s=3; W,H=w//s,h//s; i=Image.new('RGB',(W,H),koyu); d=ImageDraw.Draw(i); g=random.Random(t); K=[(0,koyu),(2,krem),(4,zemin),(int(H*.13),krem),(int(H*.13)+2,koyu),(int(H*.13)+4,zemin)]
    for b,r in K: d.rectangle((b,b,W-1-b,H-1-b),fill=r)
    cx,cy=W/2,H/2
    if not geyik:
        for sx in(-1,1):
            for sy in(-1,1):
                X,Y=cx+sx*(W/2-int(H*.13)),cy+sy*(H/2-int(H*.13))
                for e,r in ((.25,koyu),(.232,krem),(.215,orta),(.15,koyu),(.135,zemin),(.07,krem)): d.polygon([(X+H*e*(1.15+.1*cos(12*q))*cos(q),Y+H*e*(1+.1*cos(12*q))*sin(q)) for q in [k*pi/48 for k in range(96)]],fill=r)
        e=int(H*.13)
        for x0,y0,x1,y1 in ((0,0,W,e),(0,H-e,W,H),(0,0,e,H),(W-e,0,W,H)): d.rectangle((x0,y0,x1,y1),fill=zemin)
        for q,r in ((0,koyu),(2,krem),(4,zemin),(e-3,krem),(e-1,koyu)): d.rectangle((q,q,W-1-q,H-1-q),outline=r,width=2)
    b=int(H*.075)
    def motif(x,y,r,R):
        for k in range(4): a=k*pi/2; d.ellipse((x+r*.6*cos(a)-r*.45,y+r*.6*sin(a)-r*.45,x+r*.6*cos(a)+r*.45,y+r*.6*sin(a)+r*.45),fill=R[k%2])
        d.rectangle((x-r*.25,y-r*.25,x+r*.25,y+r*.25),fill=R[2])
    n=max(4,W//13); m=max(3,H//13)
    for k in range(n): [motif(b+(W-2*b)*k/(n-1),y,H*.032,((krem,orta,koyu) if k%2 else (orta,krem,zemin))) for y in (b,H-1-b)]
    for k in range(1,m-1): [motif(x,b+(H-2*b)*k/(m-1),H*.032,((krem,orta,koyu) if k%2 else (orta,krem,zemin))) for x in (b,W-1-b)]
    q=int(H*.13)+4; cx,cy=W/2,H/2
    if geyik:
        d.rectangle((q,q,W-1-q,H-1-q),fill=(66,96,70)); [d.polygon([(q+(W-2*q)*a,cy+H*.08),(q+(W-2*q)*(a+.09),q+H*.06),(q+(W-2*q)*(a+.18),cy+H*.08)],fill=v) for a,v in ((0,(38,66,50)),(.12,(48,80,58)),(.68,(38,66,50)),(.8,(48,80,58)))]; d.rectangle((q,cy+H*.08,W-1-q,H-1-q),fill=(120,120,64)); d.ellipse((cx-H*.09,q+2,cx+H*.09,q+2+H*.18),fill=(236,206,130)); d.rectangle((q,cy+H*.2,W-1-q,cy+H*.26),fill=(80,130,150))
        for X,s2 in ((cx-W*.13,1),(cx+W*.13,-1)):
            r=(150,92,46); Y=cy+H*.06; d.ellipse((X-W*.075,Y-H*.05,X+W*.075,Y+H*.06),fill=r); [d.line([(X+u*W*.06,Y),(X+u*W*.06,Y+H*.17)],r,2) for u in(-1,-.6,.6,1)]; d.line([(X+s2*W*.06,Y),(X+s2*W*.085,Y-H*.14)],r,4); d.ellipse((X+s2*W*.09-4,Y-H*.18,X+s2*W*.09+5,Y-H*.11),fill=r); [d.line([(X+s2*W*.085,Y-H*.17),(X+s2*W*.085+v*W*.035,Y-H*.27),(X+s2*W*.085+v*W*.05,Y-H*.25)],(230,206,160),1) for v in(-1,1)]
    else:
        for e,r in ((1,koyu),(.92,krem),(.86,orta),(.62,koyu),(.55,krem),(.48,zemin),(.25,orta),(.12,krem)):
            P=[(cx+W*.24*e*(1+.09*cos(16*a))*cos(a),cy+H*.3*e*(1+.09*cos(16*a))*sin(a)) for a in [k*pi/64 for k in range(128)]]; d.polygon(P,fill=r)
        [motif(cx+W*.17*cos(a),cy+H*.215*sin(a),H*.028,(krem,zemin,koyu)) for a in [k*pi/6 for k in range(12)]]; [motif(cx+sx*W*u,cy+sy*H*v,H*.022,(krem,orta,koyu)) for sx in(-1,1) for sy in(-1,1) for u,v in ((.12,.29),(.23,.22),(.3,.09),(.31,.0))]
        for b0,r in ((0,koyu),(2,krem),): d.rectangle((b0,b0,W-1-b0,H-1-b0),outline=r,width=2)
    a=np.kron(np.asarray(i,float)/255,np.ones((s,s,1)))[:h,:w]; a=np.pad(a,((0,h-a.shape[0]),(0,w-a.shape[1]),(0,0)),'edge'); y,x=np.mgrid[0:h,0:w]; a=a*(.86+.16*((x+y)%3>0))[...,None]*(.82+.3*gur(h,w,120,t))[...,None]*(.93+.1*np.random.default_rng(t).random((h,1)))[...,None]; return np.clip(kar(a,np.ones_like(a)*c(170,150,126),.13),0,1)
def kabuk(A,D,X,Y,H,zemin,duvar,on=.35):
    """Zemin (üstten bakış: sol üst köşe = -X,+Y) ve dört duvarı (içeriden bakış) atlasa koyar."""
    r=lambda m,k=1:int(round(m*D*k)); A.koy('zemin',zemin(r(2*X),r(2*Y)),(2*X,2*Y),0)
    for i,(ad,L) in enumerate((('arka',X),('sag',Y),('sol',Y))): A.koy(ad,duvar(r(2*L),r(H),D,i),(2*L,H),int(ad=='sol'))
    k=duvar(r(2*X),r(H),D,3); A.koy('on',dizi(pil(k).resize((r(2*X,on),r(H,on)),Image.LANCZOS)),(2*X,H))
def ham(A): A.yaz(f'{IS}/ham_{A.ad}.png')

# ------------------------------------------------ KAHVEHANE
def karo(n,r):
    """Eski desenli çimento karo; tek karo n piksel."""
    z=Ciz(n,n,r[0],4); m=n/2; [z.dai(x,y,n*.36,r[1]) or z.dai(x,y,n*.27,r[0]) or z.dai(x,y,n*.17,r[2]) for x in(0,n) for y in(0,n)]; z.cok([(m,n*.14),(n*.86,m),(m,n*.86),(n*.14,m)],r[2]); z.cok([(m,n*.24),(n*.76,m),(m,n*.76),(n*.24,m)],r[0]); [z.dai(m+n*.13*cos(a),m+n*.13*sin(a),n*.075,r[1]) for a in (0,pi/2,pi,-pi/2)]; z.dai(m,m,n*.06,r[2]); z.kut(0,0,n,n,None,0,(118,104,90),.7); return z.son()
def oda_kahvehane():
    A=Atlas('ic_kahvehane',2048,3); D=149
    def zemin(w,h):
        n=int(.25*D)+1; T=[karo(n,r) for r in (((216,198,164),(140,58,42),(70,74,78)),((210,194,160),(132,56,44),(76,78,80)),((222,206,174),(150,66,48),(66,70,76)))]; K=np.ones((n,n,3))*c(128,54,42); K[0]=K[:,0]=c(90,60,46); g=np.random.default_rng(1); a=np.zeros((h+n,w+n,3)); q=(h//n,w//n)
        for i in range(h//n+1):
            for j in range(w//n+1): ke=i in(0,q[0]-1,q[0]) or j in(0,q[1]-1,q[1]); a[i*n:i*n+n,j*n:j*n+n]=(K if ke else T[g.integers(0,3)] if not(g.random()<.006) else np.ones((n,n,3))*c(170,160,140))*(.88+.2*g.random())
        a=a[:h,:w]; a=kar(a,a.mean(2,keepdims=True)*c(236,216,184)*1.05,.18+.35*esik(gur(h,w,150,3),.4,.9)); a=leke(a,c(70,54,42),7,60,.6,.5); a=kaymaz(a,D,.9,5.6,4,4.6,.5); a=kaymaz(a,D,4,4.6,2.2,2.3,.4); return catlak(a,5,16,(70,56,46))
    def duvar(w,h,D,i):
        k=int(1.15*D); u=ust_siva(w,h-k,c(228,208,162),i*7+2,.5); y=np.linspace(0,1,h-k)[:,None,None]; u=u*(1-.22*(1-y)**2); return np.vstack([u,lambri(w,k,D,c(74,112,88),i*5+1)])
    kabuk(A,D,4.5,3.5,3.2,zemin,duvar)
    A.koy('fikstur',cerceve(tahta_yazi(330,236,[('Fıstıklıspor – Haliç Gücü','Paz 16.00'),('Fener Yolu – Tersane İdman','1 - 1'),('Yokuşbaşı – İskelespor','0 - 2'),('Balıkçılar – Kırmızı Okul','3 - 3'),('Maça gitmeyen çayını öder!',)],'AMATÖR KÜME  FİKSTÜR',vurgu=(0,4)),(120,74,40),8,(90,54,30),2),(1.15,.84))
    A.koy('takvim',takvim(170,240),(.42,.6)); A.koy('saat',saat(150),(.36,.36)); A.koy('tarife',cerceve(tahta_yazi(168,232,[('Çay','15'),('Duble çay','25'),('Oralet','20'),('Türk kahvesi','60'),('Gazoz','40'),('Sade soda','25'),('Tost','90')],'TARİFE',(40,34,32)),(150,100,48),7,(90,54,30),2),(.6,.82))
    A.koy('veresiye',teneke(200,130,[('VERESİYE',.3,.27),('ŞUBAT 30’DA',.62,.2,(34,44,92)),('– İdare –',.84,.11,(80,70,60),IT)],pas=.15),(.55,.36)); A.koy('halic',cerceve(soluk(halic(230,150,1),.3,1),(150,108,46),9),(.86,.6)); A.koy('hatira',cerceve(hatira(230,140),(70,42,26),7),(.8,.54)); A.koy('kurucu',cerceve(portre('nevzat',120,150),(96,58,32),8),(.42,.5))
    A.koy('istaka',istaka(),(.38,.15)); A.koy('tavla',tavla(),(.56,.44)); A.koy('gazete',gazete(130,170),(.4,.54)); A.koy('kagit',kagit_oyun(160,60),(.26,.095))
    A.koy('cay1',paket(76,100,'KARADERE','SİYAH ÇAY',(176,28,30),(238,190,70),'bardak',0),(.15,.2)); A.koy('cay2',paket(76,100,'YAMAÇ','DEM ÇAYI',(30,96,60),(232,220,170),'yaprak',1),(.15,.2)); A.koy('kahve',paket(76,100,'HATIR','TÜRK KAHVESİ',(92,52,30),(226,190,130),'bardak',3),(.15,.2)); A.koy('oralet',paket(76,100,'TURUNÇ','ORALET',(226,120,26),(250,226,140),'top',2),(.15,.2))
    z=levha(100,110,(248,244,232),3); z.dai(50,42,33,None,cz=(200,24,30),cw=7); z.kut(28,38,44,8,(40,40,44)); z.kut(64,38,8,8,(230,120,40)); z.cgi([(28,20),(72,64)],(200,24,30),7); z.yaz('SİGARA İÇİLMEZ',50,95,14,(180,24,30),en=92); A.koy('sigara',z.son(),(.26,.29)); ham(A)
# ------------------------------------------------ HALA
def oda_hala():
    A=Atlas('ic_hala',2048,3); D=171
    def zemin(w,h): a=ph('herringbone_parquet',w,h,kir=1.55*D/w); a=np.clip(a*c(255,226,186)*1.22,0,1); a=leke(a,c(110,66,34),3,120,.5,.35); return kaymaz(a,D,.6,4.7,4,4.2,.3,(190,160,120))
    def duvar(w,h,D,i):
        a=np.ones((h,w,3))*c(232,214,182)*(.95+.07*gur(h,w,160,i))[...,None]; b=int(.15*D); x=np.arange(w); s=(x//(b//1))%2; a*=np.where(s[None,:,None],1,c(246,232,222)); z=Ciz(w,h,a,2)
        for r in range(int(h/(.3*D))+1):
            for k in range(w//b+1):
                X,Y=k*b+b/2,r*.3*D+(k%2)*.15*D; Q=(196,142,122) if k%2 else (212,184,140); z.dai(X,Y,D*.022,Q,D*.034); [z.cok([(X,Y+D*.05),(X+q*D*.045,Y-D*.01),(X+q*D*.03,Y-D*.055)],Q) for q in(-1,1)]; z.cgi([(X,Y+D*.05),(X,Y+D*.09)],Q,1)
        y=int(.36*D); z.kut(0,h-int(2.42*D),w,D*.13,(186,120,104)); [cicek(z,k*D*.11,h-2.42*D+D*.065,D*.032,(244,226,206),n=5) for k in range(int(w/(D*.11))+1)]; z.cgi([(0,h-2.42*D),(w,h-2.42*D)],(150,90,60),1.5); z.cgi([(0,h-2.29*D),(w,h-2.29*D)],(150,90,60),1.5); a=z.son(); u=int(h-2.42*D); a[:u]=ust_siva(w,u,c(240,234,218),i+3,.2); a=leke(a,c(178,146,100),i+9,140,.62,.35); return tane(a,.012,i)
    kabuk(A,D,3.75,3.,2.8,zemin,duvar)
    A.koy('hali_1',hali(660,440,1,(142,28,34),(38,60,110)),(2.7,1.8)); A.koy('hali_2',hali(660,440,2,(126,34,40),(176,120,60),(236,220,184),(48,30,30)),(3.,2.)); A.koy('hali_duvar',hali(330,220,3,(120,30,34),(190,140,60),geyik=True),(1.5,1.))
    A.koy('halime',cerceve(portre('halime',110,140,.55),(160,116,50),8),(.44,.54)); A.koy('enişte',cerceve(portre('nevzat',110,140,1,ust=.16),(160,116,50),8),(.44,.54)); A.koy('orhan',cerceve(portre('orhan',96,116,.25),(110,66,34),6),(.3,.36)); A.koy('halic',cerceve(soluk(halic(200,124,3),.25,1),(150,108,46),9),(.95,.63)); A.koy('takvim',takvim(120,170),(.34,.48)); A.koy('saat',saat(110),(.32,.32)); ham(A)
# ------------------------------------------------ BAKKAL
URUN=[('KARADERE','SİYAH ÇAY',(176,28,30),(238,190,70),'bardak'),('YAMAÇ','DEM ÇAYI',(30,96,60),(232,220,170),'yaprak'),('PAKİZE','BURGU MAKARNA',(26,70,140),(240,206,90),'bugday'),('BİZİM TEYZE','UN',(214,206,186),(190,40,40),'bugday'),('KÖPÜK DEDE','MATİK',(30,110,180),(240,220,60),'kopuk'),('ŞIPŞAK','DOMATES ÇORBA',(206,60,30),(250,226,160),'domates'),
('ÇITIRIK','PATLICANLI CİPS',(90,40,120),(250,200,60),'biber'),('HATIR','TÜRK KAHVESİ',(92,52,30),(226,190,130),'bardak'),('TOZPEMBE','TOZ ŞEKER',(226,110,150),(250,236,240),'gul'),('GÜLDALI','LİMON KOLONYASI',(230,196,60),(250,246,220),'gul'),('DAĞ KIZI','AYRAN',(236,238,240),(40,110,180),'inek'),('ACI SÖZ','BİBER SALÇASI',(170,24,24),(246,210,150),'biber'),
('ÇATPAT','GOFRET',(236,150,30),(120,60,30),'gofret'),('BAL YANAK','BİSKÜVİ',(240,200,90),(150,40,40),'gofret'),('ARI BACI','ÇİÇEK BALI',(224,150,30),(255,236,170),'ari'),('KEDİ BIYIĞI','ANÇÜEZ',(30,80,130),(220,230,236),'balik'),('PAMUKÇUK','PEÇETE',(150,190,220),(255,255,255),'kopuk'),('ZEYTİNCE','ZEYTİNYAĞI',(90,110,40),(240,220,130),'yaprak'),('TARLA','KIRMIZI MERCİMEK',(200,90,40),(250,220,170),'top'),('TARLA','NOHUT',(190,150,80),(120,80,40),'top'),('İNCİ DİŞ','DİŞ MACUNU',(240,244,246),(30,150,150),'kopuk'),('NENEM','VİŞNE REÇELİ',(120,16,44),(240,214,190),'top'),('SÜTÇÜ','BEYAZ PEYNİR',(50,120,190),(250,250,250),'inek'),('ISIRGAN','ŞAMPUAN',(60,130,70),(220,236,190),'yaprak')]
def oda_bakkal():
    A=Atlas('ic_bakkal',2048,3); D=170
    def zemin(w,h):
        a=np.ones((h,w,3))*c(196,186,168); z=Ciz(w,h,a,2); g=random.Random(1)
        for _ in range(26000): x,y,r=g.random()*w,g.random()*h,g.uniform(.6,2.6); q=g.choice([(120,96,80),(90,84,82),(226,218,204),(160,120,96),(142,136,128)]); z.cok([(x+r*cos(b+g.uniform(-.4,.4)),y+r*sin(b)) for b in (0,1.4,2.8,4.4)],q)
        n=.4*D; [z.cgi([(i*n,0),(i*n,h)],(140,128,110),1.4) for i in range(int(w/n)+1)]; [z.cgi([(0,i*n),(w,i*n)],(140,128,110),1.4) for i in range(int(h/n)+1)]; a=z.son(); T=np.random.default_rng(4).random((20,20)); yy,xx=np.mgrid[0:h,0:w]; a*=(.92+.13*T[(yy/n).astype(int),(xx/n).astype(int)])[...,None]; a=leke(a,c(110,92,72),7,90,.55,.45); return kaymaz(a,D,1.7,4.2,2.2,2.6,.45)
    def duvar(w,h,D,i):
        k=int(1.2*D); u=ust_siva(w,h-k,c(232,220,190),i*3+4,.4); b=np.ones((k,w,3))*c(112,152,164)*(.94+.1*gur(k,w,70,i))[...,None]; m=esik(gur(k,w,24,i+3,5)*.8+gur(k,w,120,i)*.2,.80,.82); b=kar(b,c(214,204,180)*(.8+.3*gur(k,w,9,i))[...,None],m); b=leke(b,c(70,90,96),i+2,90,.6,.4); b[:int(.03*D)]=c(60,92,110); return np.vstack([u,b])
    kabuk(A,D,3.,2.5,2.9,zemin,duvar,.4)
    for i,u in enumerate(URUN): A.koy(f'u{i}',paket(100,126,*u,t=i),(.14,.18))
    for i,u in enumerate((('MİSKET','GAZOZ',(40,140,80),(230,240,200),'kopuk'),('KARAKIZ','KOLALI GAZOZ',(120,20,26),(40,16,16),'kopuk'),('TURUNÇ','GAZOZ',(232,120,20),(255,226,120),'top'),('KAYNARCA','SODA',(30,120,110),(220,240,236),'kopuk'),('DAĞ KIZI','YAYIK AYRAN',(238,240,242),(40,110,180),'inek'))): A.koy(f's{i}',paket(100,126,*u,t=i+1,yazi=(255,250,236) if i!=4 else (30,70,130)),(.2,.09))
    A.koy('gazete1',gazete(130,170),(.3,.4)); A.koy('gazete2',gazete(130,170,'HALİÇ EKSPRES',('ÇAYA ZAM','GELDİ Mİ?'),3,(24,56,120)),(.3,.4)); A.koy('gazete3',gazete(130,170,'SPOR AŞKI',('FISTIKLI','UÇTU!'),5,(24,110,60)),(.3,.4))
    A.koy('veresiye',teneke(270,170,[('VERESİYE',.27,.27),('YARIN',.56,.3,(34,44,92)),('Bugün peşin, canını yiyeyim',.84,.11,(70,60,54),IT)],t=2),(.72,.46)); A.koy('ekmek',teneke(300,70,[('TAZE EKMEK',.5,.6)],pas=.2),(.8,.18)); A.koy('dolap',teneke(320,80,[('SOĞUK İÇECEK',.5,.62,(255,250,240))],(184,30,34),(255,240,220),pas=.1),(.9,.22)); A.koy('takvim',takvim(150,212),(.42,.6)); A.koy('foto',cerceve(hatira(190,110),(96,58,32),7),(.6,.38)); A.koy('saat',saat(120),(.34,.34))
    z=levha(230,170,(246,242,226),3); [z.cgi([(8,22+i*13),(108,22+i*13)],(150,170,200),.7) or z.cgi([(122,22+i*13),(222,22+i*13)],(150,170,200),.7) for i in range(11)]; z.kut(112,0,6,170,(190,184,166)); [z.yaz(t,12,16+i*26,11,(34,50,120),IT,'lm') or z.yaz(f,106,16+i*26,11,(170,30,30),IT,'rm') for i,(t,f) in enumerate((('Şaban','420'),('Nevzat amca','95'),('Halime hala','1.240'),('Kahvehane','860'),('Emre (gofret)','35')))]; A.koy('defter',z.son(),(.5,.36))
    z=levha(120,100,(250,206,60),1); z.yaz('EKMEK',60,24,20,(150,20,20)); z.yaz('15 TL',60,66,38,(20,20,20)); A.koy('etiket1',z.son(),(.16,.13)); z=levha(120,100,(250,206,60),2); z.yaz('DOMATES',60,24,20,(150,20,20),en=100); z.yaz('40 TL',60,66,38,(20,20,20)); A.koy('etiket2',z.son(),(.16,.13)); z=levha(300,24,(236,226,196),1); [z.kut(6+i*42,3,30,18,(252,250,240) if i%3 else (250,206,60),2) or z.yaz(p,21+i*42,12.5,12,(160,24,24),LS) for i,p in enumerate(('24,90','39,50','18,00','75,00','12,50','54,90','32,00'))]; A.koy('raf_etiket',z.son(),(1.,.05)); ham(A)
# ------------------------------------------------ DÜĞÜN
def oda_dugun():
    A=Atlas('ic_dugun',1024,3); D=150
    n=300; a=np.ones((n,n,3))*c(120,30,48); z=Ciz(n,n,a,2)
    for i in range(3):
        for j in range(3):
            X,Y=(j+.5)*n/3,(i+.5)*n/3; [z.dai(X+30*cos(b),Y+30*sin(b),17,(150,54,60)) or z.dai(X+30*cos(b),Y+30*sin(b),9,(202,156,84)) for b in [k*pi/3 for k in range(6)]]; z.dai(X,Y,14,(202,156,84)); z.dai(X,Y,8,(120,30,48)); X,Y=j*n/3,i*n/3; [z.cok([(p,q-16),(p+16,q),(p,q+16),(p-16,q)],(96,22,40)) or z.dai(p,q,5,(202,156,84)) for p in (X,X+n) for q in (Y,Y+n)]
    a=np.clip(z.son()*(.82+.3*np.random.default_rng(1).random((n,n)))[...,None]*(.9+.15*gur(n,n,60,1))[...,None],0,1); A.koy('hali',a,(2.,2.))
    A.koy('parke',np.clip(ph('herringbone_parquet',256,kir=1.)*c(255,206,150)*1.3,0,1),(1.6,1.6))
    def panel(t):
        w,h=255,645; a=np.ones((h,w,3))*c(238,226,204)*(.95+.07*gur(h,w,140,t))[...,None]; z=Ciz(w,h,a,2); al=(196,152,72); gl=(150,130,104)
        z.kut(0,h-170,w,170,(206,178,150)); 
        for x,y,W,H in ((30,h-150,w-60,112),(30,74,w-60,370)): z.kut(x,y,W,H,(226,208,180) if y<200 else (190,158,130),3,al,3); z.kut(x+7,y+7,W-14,H-14,None,2,gl,1.2)
        z.kut(41,85,w-82,348,(150,58,66)); 
        for r in range(8):
            for k in range(4): X,Y=62+k*44+(r%2)*22-11,106+r*44; z.dai(X,Y,8,(176,84,86),13); z.dai(X,Y,3,(214,170,96))
        z.kut(0,h-176,w,9,al); z.kut(0,h-174,w,2,(244,214,140)); z.kut(0,52,w,8,al); z.kut(0,54,w,2,(244,214,140)); z.kut(0,h-24,w,24,(110,70,48)); a=z.son(); a[:50]=c(246,240,228); [z for z in ()]
        return leke(tane(a,.012,t),c(150,110,80),t+2,130,.62,.3)
    A.koy('panel_a',panel(1),(1.7,4.3)); A.koy('panel_b',panel(6),(1.7,4.3))
    z=levha(120,160,(250,244,230),1); z.kut(5,5,110,150,None,3,(190,146,66),1.6); [z.dai(60+s*13,46,17,None,cz=(196,150,60),cw=3.4) for s in(-1,1)]; z.yaz('Evleniyoruz',60,82,20,(140,24,40),IT); z.yaz('Saray Düğün Salonu',60,108,10,(90,60,50),F1); z.yaz('Çocuklar evde uyur.',60,126,9,(110,90,80),IT); A.koy('davetiye',z.son(),(.36,.48))
    A.koy('halic',cerceve(soluk(halic(250,150,2),.15,1),(176,132,60),10),(1.5,.96)); A.koy('pasta',np.clip(np.ones((60,120,3))*c(250,244,236)*(.9+.12*np.sin(np.arange(120)/120*2*pi*8))[None,:,None],0,1),(.5,.2)); z=Ciz(150,60,(24,24,28)); z.kut(3,24,144,34,(246,246,240)); [z.cgi([(3+i*8,24),(3+i*8,58)],(120,120,120),.7) for i in range(19)]; [z.kut(8.5+i*8,24,5,20,(20,20,22)) for i in range(18) if i%7 not in(2,6)]; [z.kut(6+i*9,6,6,6,q) for i,q in enumerate([(200,40,40),(230,180,40),(60,160,80),(60,120,200)]*4)]; A.koy('org',z.son(),(1.25,.5))
    z=Ciz(110,170,(28,28,32)); [z.dai(x,y,1.1,(66,66,72)) for x in range(6,108,5) for y in range(6,166,5)]; [z.dai(55,y,r,(16,16,18),cz=(90,90,96),cw=2) or z.dai(55,y,r*.45,(56,56,62)) for y,r in ((40,24),(114,44))]; A.koy('hoparlor',z.son(),(.62,1.)); z=levha(120,120,(238,220,190),1); z.dai(60,60,58,(236,222,196)); z.dai(60,60,40,(226,208,176)); z.yaz('OZAN',60,56,18,(150,30,34)); z.yaz('MÜZİK',60,76,13,(150,30,34)); A.koy('davul',z.son(),(.84,.84)); z=Ciz(200,120,(110,20,40)); [cicek(z,x,y,10,q) for x,y,q in [(random.Random(k).random()*200,random.Random(k+99).random()*120,((236,120,140),(250,246,236),(206,40,60))[k%3]) for k in range(80)]]; A.koy('cicekler',z.son(),(.8,.5)); z=Ciz(230,60,(150,24,44)); z.yaz('NİKÂH MASASI',115,30,28,(255,232,190),IT); A.koy('nikah',z.son(),(1.2,.3)); ham(A)
# ------------------------------------------------ SINIR
def bayrak(G):
    z=Ciz(int(G*1.5),G,(200,20,30),4); z.dai(.5*G,.5*G,.25*G,(250,248,246)); z.dai(.5625*G,.5*G,.2*G,(200,20,30)); z.cok([((.82-0*.1)*G+(.125 if i%2==0 else .048)*G*cos(pi+i*pi/5),.5*G+(.125 if i%2==0 else .048)*G*sin(pi+i*pi/5)) for i in range(10)],(250,248,246)); a=z.son(); x=np.linspace(0,1,a.shape[1]); return np.clip(a*(.93+.1*np.sin(x*9))[None,:,None],0,1)
def oda_sinir():
    A=Atlas('ic_sinir',2048,4); n=500
    for k in range(3):                                                    # 5x5 m şerit modülü: iki teker izi, yağ, yama
        a=ph('asphalt_04',n,renk=c(112,110,110),guc=.9,kir=.6); a=kar(a,ph('asphalt_02',n,renk=c(96,95,96),guc=1.2),.45 if k==1 else .15); y,x=np.mgrid[0:n,0:n]/n*5; iz=np.exp(-((x-1.7)/.22)**2)+np.exp(-((x-3.3)/.22)**2); a*=(1-.17*iz*(.7+.5*gur(n,n,120,k)))[...,None]; a=kar(a,c(34,32,32)*np.ones((n,n,3)),np.exp(-((x-2.5)/.3)**2)*esik(gur(n,n,70,k+4),.5,.8)*.55); a=leke(a,c(150,144,134),k+8,140,.6,.3)
        if k==2: a[120:330,300:460]=ph('asphalt_02',160,210,renk=c(78,78,80),guc=1); z=Ciz(n,n,a,1); z.kut(300,120,160,210,None,0,(50,50,52),3); a=z.son()
        for X in (0,n-1): pass
        A.koy(f'asfalt{k}',catlak(a,k+3,3,(60,58,58)),(5,5))
    A.koy('kaldirim',ph('concrete_pavement',256,renk=c(176,168,156),guc=1.1),(2,2)); A.koy('cim',np.clip(ph('leafy_grass',500,renk=c(126,128,76),guc=1.1)*(.8+.4*gur(500,500,160,2))[...,None],0,1),(8,8)); A.koy('tarla',np.clip(ph('withered_grass',250,renk=c(188,166,104),guc=.8)*(.93+.09*np.sin(np.arange(250)/250*2*pi*12))[None,:,None],0,1),(12,12))
    z=Ciz(64,250,(236,234,222)); a=leke(z.son()*(.9+.15*gur(250,64,30,1))[...,None],c(110,108,106),4,20,.55,.8); A.koy('cizgi',a,(.15,3.)); z=Ciz(240,60,(30,30,32)); [z.cok([(i*48-30,60),(i*48-6,60),(i*48+24,0),(i*48,0)],(236,184,40)) for i in range(8)]; A.koy('tehlike',leke(z.son(),c(80,76,70),2,40,.6,.5),(1.2,.3)); z=Ciz(240,40,(240,236,226)); [z.kut(i*80,0,40,40,(200,30,34)) for i in range(4)]; A.koy('bariyer',leke(z.son(),c(110,100,90),2,40,.65,.4),(1.6,.12))
    def alin(t,w,r,rz,al=None,h=110): z=Ciz(w,h,np.linspace(c(*rz)*1.05,c(*rz)*.86,h)[:,None,:]*np.ones((1,w,1)),2); [z.cgi([(x,0),(x,h)],tuple(int(v*.72) for v in rz),1) for x in range(0,w,92)]; z.yaz(t,w/2,h*(.5 if not al else .4),h*(.62 if not al else .5),r,F1,en=w*.9); al and z.yaz(al,w/2,h*.8,h*.24,r,F1,en=w*.8); return leke(tane(z.son(),.01),c(130,112,90),5,150,.62,.35)
    A.koy('kapikule',alin('KAPIKULE SINIR KAPISI',1000,(246,244,238),(178,26,34)),(14,1.5)); A.koy('hosgeldin',alin('TÜRKİYE’YE HOŞ GELDİNİZ',1000,(178,26,34),(240,238,230)),(14,1.5)); A.koy('alin_bos',alin('',300,(0,0,0),(178,26,34)),(4,1.5)); A.koy('alin_beyaz',alin('',300,(0,0,0),(240,238,230)),(4,1.5)); A.koy('gumruk',alin('GÜMRÜK MÜDÜRLÜĞÜ',500,(246,244,238),(30,52,104),h=80),(4.2,.67))
    z=Ciz(250,200,(236,232,220)); z.kut(0,120,250,80,(178,26,34)); z.kut(0,128,250,3,(240,220,200)); z.yaz('PASAPORT',125,150,26,(250,246,238)); z.yaz('KONTROL',125,178,20,(250,246,238)); z.kut(14,14,222,92,(70,86,92),3,(150,152,150),4); z.cgi([(125,14),(125,106)],(150,152,150),4); [z.cok([(30+q,100),(52+q,100),(88+q,20),(66+q,20)],(124,146,154)) for q in (0,112)]; z.kut(150,60,44,40,(40,44,60)); z.dai(172,50,11,(196,150,120)); z.kut(160,37,24,8,(30,40,70)); z.kut(16,92,218,12,(110,84,60)); A.koy('kulube',leke(z.son(.5),c(120,100,80),3,90,.62,.4),(2.1,2.1))
    z=Ciz(150,250,(236,232,220)); z.kut(0,150,150,100,(178,26,34)); z.kut(0,158,150,3,(240,220,200)); z.kut(26,20,98,226,(224,220,210),2,(120,120,120),3); z.kut(36,32,78,90,(70,86,92)); z.cok([(42,120),(60,120),(96,34),(78,34)],(124,146,154)); z.dai(112,146,4,(60,60,60)); A.koy('kulube_k',leke(z.son(.5),c(120,100,80),4,90,.62,.4),(1.2,2.1))
    w,h=640,256; a=ust_siva(w,h,c(230,214,176),5,.5); z=Ciz(w,h,a,2); z.kut(0,h-44,w,44,(140,120,104)); z.cgi([(0,h-44),(w,h-44)],(90,76,64),2)
    for k in range(5):
        X=22+k*124
        if k==3: z.kut(X,66,82,h-66,(44,66,110),2,(230,226,216),5); z.kut(X+12,80,58,60,(74,90,98)); z.dai(X+72,160,4,(210,170,80)); continue
        z.kut(X,74,90,96,(62,76,84),2,(236,232,222),6); z.cgi([(X+45,74),(X+45,170)],(236,232,222),4); z.cok([(X+10,166),(X+24,166),(X+40,80),(X+26,80)],(120,142,150)); z.kut(X+50,79,34,34,(214,204,180)); [z.cgi([(X+9*i,74),(X+9*i,170)],(60,60,62),1.2) for i in range(1,10)] if k!=1 else z.kut(X+6,136,80,32,(190,192,190)); z.kut(X-6,172,102,6,(196,188,172)); z.cgi([(X+6,180),(X+4,204)],(170,146,110),2.5)
    A.koy('bina',leke(z.son(),c(130,100,70),6,120,.6,.35),(9,3.4)); A.koy('bayrak',bayrak(170),(2.7,1.8))
    def tab(w,h,s,rz=(24,92,60),r=(248,248,242)): z=levha(w,h,rz,1); z.kut(4,4,w-8,h-8,None,8,r,3); [z.yaz(t[0],14,h*t[1],h*t[2],t[3] if len(t)>3 else r,LS,'lm',en=w-90) or (len(t)>4 and z.yaz(t[4],w-14,h*t[1],h*t[2],t[3],LS,'rm')) for t in s]; return leke(z.son(),c(90,90,80),2,60,.65,.35)
    A.koy('yol',tab(270,180,(('EDİRNE',.2,.17,(248,248,242),'18'),('İSTANBUL',.43,.17,(248,248,242),'245'),('ANKARA',.66,.17,(248,248,242),'690'),('E 80   O-3',.88,.13,(250,220,90)))),(3.,2.)); A.koy('dur',teneke(130,130,[('DUR',.3,.3),('GÜMRÜK',.62,.17,(30,40,80)),('ZOLL · CUSTOMS',.82,.09,(30,40,80))],(250,248,240),pas=.2),(.8,.8)); A.koy('hiz',daire_tab('10'),(.6,.6)); A.koy('cay',teneke(200,60,[('ÇAY  ·  TOST  ·  SU',.5,.5)],(250,226,150),pas=.2),(1.4,.42)); A.koy('karpuz',teneke(200,80,[('KESMECE KARPUZ',.5,.42,(40,110,50))],(250,244,226),pas=.2),(1.4,.56)); A.koy('pankart',teneke(520,80,[('GURBETÇİ KARDEŞİM, HOŞ GELDİN · YOLUN AÇIK OLSUN',.5,.42)],(250,248,240),kenar=False,pas=0),(8,1.1))
    for i in range(3): z=levha(100,100,(20,120,66) if i<2 else (178,26,34),i); z.yaz(str(i+1),50,52,76,(250,250,244)); A.koy(f'no{i+1}',z.son(),(.55,.55))
    z=Ciz(200,100,(240,236,226)); [z.kut(i*40,0,20,100,(200,30,34)) for i in range(5)]; A.koy('tente',leke(z.son(),c(120,100,80),1,60,.6,.35),(1.6,.8)); ham(A)
def daire_tab(t): z=Ciz(110,110,(200,24,32),3); z.dai(55,55,54,(200,24,32)); z.dai(55,55,41,(250,248,242)); z.yaz(t,55,57,48,(20,20,24),LS); return z.son()
# ------------------------------------------------ KADİR'İN MİSAFİR ODASI
def rolyef(m,renk,guc=2.6,bul=2.2,koyu=.42,t=0):
    """Maske (0..1) -> kabartma: üst soldan ışık, dipte koyu cila birikintisi. renk: tek renk ya da dizi."""
    h,w=m.shape; g=lambda a,b:np.asarray(Image.fromarray((np.clip(np.pad(a,20,'wrap'),0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(b)),float)[20:-20,20:-20]/255
    H=g(m,bul)*.7+g(m,bul*.45)*.3; dy,dx=np.gradient(H); k=np.clip(1+guc*(dy*1.1+dx*.7)*bul*2.2,.35,1.9); k*=(koyu+(1-koyu)*esik(H,.0,.55))*(.93+.12*gur(h,w,26,t)); return np.clip(np.asarray(renk)*k[...,None],0,1)
def maske(w,h,ciz,k=3): i=Image.new('L',(w*k,h*k),0); ciz(ImageDraw.Draw(i),w*k,h*k); return np.asarray(i.resize((w,h),Image.LANCZOS),float)/255
def kivrim(d,x,y,r,a0,yon,w,tur=1.35,n=30,b=255):
    """Rokoko salyangoz: dıştan içe daralan sarmal."""
    P=[(x+r*(1-.8*t)*cos(a0+yon*2*pi*tur*t),y+r*(1-.8*t)*sin(a0+yon*2*pi*tur*t)) for t in [i/n for i in range(n+1)]]
    for i,(p,q) in enumerate(zip(P,P[1:])): e=w*(1-.55*i/n); d.line([p,q],b,max(1,int(e))); d.ellipse((q[0]-e/2,q[1]-e/2,q[0]+e/2,q[1]+e/2),fill=b)
    e=w*.8; d.ellipse((P[-1][0]-e,P[-1][1]-e,P[-1][0]+e,P[-1][1]+e),fill=b); return P[0]
def akant(d,x,y,b,a,en=.3,n=5,r=255):
    """Dilimli akant yaprağı."""
    P=[];Q=[]
    for i in range(n*6+1): t=i/(n*6); g=en*b*sin(pi*min(1,t*.93+.05))**.8*(.72+.28*abs(cos(pi*n*t))); X,Y=x+b*t*cos(a),y+b*t*sin(a); P.append((X-g*sin(a),Y+g*cos(a))); Q.append((X+g*sin(a),Y-g*cos(a)))
    d.polygon(P+Q[::-1],r); d.line([(x,y),(x+b*.9*cos(a),y+b*.9*sin(a))],int(r*.45),max(1,int(b*.035)))
def damla(d,x,y,b,a,en,r):
    """Damla biçimli taç yaprağı."""
    P=[(x+b*t*cos(a)-e*sin(a),y+b*t*sin(a)+e*cos(a)) for t,e in [(j/12,en*b*sin(pi*(j/12)**1.5)*s) for s in(1,) for j in range(13)]+[(j/12,-en*b*sin(pi*(j/12)**1.5)) for j in range(12,-1,-1)]]; d.polygon(P,r); d.line([(x+b*.15*cos(a),y+b*.15*sin(a)),(x+b*.75*cos(a),y+b*.75*sin(a))],tuple(int(v*.72) for v in r) if isinstance(r,tuple) else int(r*.6),max(1,int(b*.03)))
def saray_hali(w,h,t=0):
    """Saray halısı: krem zemin, lacivert su, yaldızlı kıvrım dallar, oval göbek."""
    k=2; i=Image.new('RGB',(w*k,h*k),(38,58,92)); d=ImageDraw.Draw(i); W,H=w*k,h*k; b=H*.15; krem=(232,222,198); al=(190,152,86); ma=(70,104,140); ko=(34,50,82); gu=(176,104,104)
    kut=lambda e,r:d.rectangle((e,e,W-1-e,H-1-e),fill=r); kut(H*.012,al); kut(H*.02,ko); kut(b-H*.022,al); kut(b-H*.012,krem); kut(b,ma); kut(b+H*.012,krem); g=random.Random(t)
    def gul(x,y,r,q=gu): [d.ellipse((x+.55*r*cos(a)-r*.5,y+.55*r*sin(a)-r*.5,x+.55*r*cos(a)+r*.5,y+.55*r*sin(a)+r*.5),fill=tuple(int(v*(1.12 if n%2 else .92)) for v in q)) for n,a in enumerate([j*pi/3 for j in range(6)])]; d.ellipse((x-r*.35,y-r*.35,x+r*.35,y+r*.35),fill=(240,212,140))
    for yat in(1,0):                                                                    # kenar suyu: dalgalı dal + gül
        L=(W if yat else H)-b; n=round(L/(H*.21)); u=L/n
        for kar_ in(0,1):
            for j in range(n):
                p=b/2+(j+.5)*u; q=(b/2 if not kar_ else (H if yat else W)-b/2); s=1 if j%2 else -1; P=lambda a,c_:(p+a,q+c_) if yat else (q+c_,p+a)
                pts=[P((v-.5)*u,s*b*.2*cos((v-.5)*pi)) for v in [e/12 for e in range(13)]]; d.line(pts,al,int(H*.007)); x,y=P(0,-s*b*.07); gul(x,y,b*.17,krem if j%2 else gu)
                for e in(-1,1): x,y=P(e*u*.27,s*b*.02); damla(d,x,y,b*.27,(0 if yat else pi/2)+(0 if e>0 else pi)-e*s*.7*(1 if yat else -1),.24,(116,148,132))
    cx,cy=W/2,H/2
    for sx in(-1,1):
        for sy in(-1,1):                                                                # köşebent
            X,Y=cx+sx*(W/2-b*1.1),cy+sy*(H/2-b*1.1); d.polygon([(X,Y)]+[(X-sx*H*(.27+.025*cos(10*q))*cos(q)*1.2,Y-sy*H*(.27+.025*cos(10*q))*sin(q)) for q in [e*pi/2/40 for e in range(41)]],fill=al); d.polygon([(X,Y)]+[(X-sx*H*(.255+.025*cos(10*q))*cos(q)*1.2,Y-sy*H*(.255+.025*cos(10*q))*sin(q)) for q in [e*pi/2/40 for e in range(41)]],fill=ma); a=math.atan2(-sy,-sx)
            for e in(-.5,0,.5): damla(d,X-sx*H*.03,Y-sy*H*.03,H*.2,a+e,.13,krem)
            gul(X-sx*H*.06,Y-sy*H*.06,H*.035,(214,160,90)); [kivrim(d,X-sx*H*(.44 if e else .13),Y-sy*H*(.1 if e else .36),H*.06,(0 if sx<0 else pi),sx*sy*(1 if e else -1),H*.011,1.3,b=al) for e in(0,1)]
            for e in range(5): q=(.35+e*.27); gul(cx+sx*W*.29*cos(q),cy+sy*H*.31*sin(q),H*(.014+.005*(e%2)),gu if e%2 else ma)
    for e,r in((1,al),(.965,ko),(.92,al),(.89,ma),(.62,al),(.59,krem),(.3,al),(.275,ko)): d.polygon([(cx+W*.21*e*(1+.05*cos(14*a))*cos(a),cy+H*.25*e*(1+.05*cos(14*a))*sin(a)) for a in [j*pi/90 for j in range(180)]],fill=r)
    for j in range(14): a=j*pi/7; damla(d,cx+W*.128*cos(a),cy+H*.152*sin(a),H*.075,math.atan2(H*.25*sin(a),W*.21*cos(a)),.3,krem if j%2 else (206,168,98))
    for j in range(8): a=j*pi/4; gul(cx+W*.092*cos(a),cy+H*.11*sin(a),H*.021)
    gul(cx,cy,H*.045,(206,168,98)); a=dizi(i.resize((w,h),Image.LANCZOS)); y,x=np.mgrid[0:h,0:w]; a=a*(.9+.12*((x+2*y)%3>0))[...,None]*(.86+.24*gur(h,w,110,t))[...,None]*(.95+.08*np.random.default_rng(t).random((h,1)))[...,None]; return np.clip(kar(a,np.ones_like(a)*c(170,160,140),.1),0,1)
def oyma_serit(w,h):
    """Yatayda dönen yaldız oyma kuşağı."""
    def f(d,W,H):
        d.rectangle((0,0,W,H*.09),fill=230); d.rectangle((0,H*.91,W,H),fill=230); n=2; u=W/n
        for i in range(-1,n+1):
            X=(i+.5)*u; akant(d,X,H*.86,H*.7,-pi/2,.3,4); [akant(d,X+s*H*.05,H*.8,H*.62,-pi/2+s*.75,.2,3,225) for s in(-1,1)]; [kivrim(d,X+s*u*.27,H*.5,H*.3,(0 if s<0 else pi),s,H*.085) for s in(-1,1)]; [akant(d,X+s*u*.42,H*.62,H*.42,-pi/2+s*.5,.22,3,220) for s in(-1,1)]; [d.ellipse((X+u*.5+q*H*.15-H*.055,H*.24-H*.055,X+u*.5+q*H*.15+H*.055,H*.24+H*.055),fill=255) for q in(-1,0,1)]
    m=maske(w,h,f); return rolyef(np.maximum(m,.12),c(226,178,84),3.,2.4,.3,2)
def yaldiz(n,t=1):
    """Varak yaldız: altından kırmızı astar, oyukta koyu cila."""
    a=np.ones((n,n,3))*c(216,168,78)*(.78+.42*gur(n,n,34,t))[...,None]; a=kar(a,c(250,222,142),esik(gur(n,n,40,t+2),.5,.85)*.5); a=kar(a,c(146,78,40),esik(gur(n,n,9,t+5,3),.84,.95)*.25); return leke(a,c(120,80,34),t+7,60,.55,.32)
def damask(w,h,u,z,ac,t=0,golge=.0):
    """Sivri kemerli şam deseni; u: motif eni (piksel)."""
    k=2; i=Image.new('L',(w*k,h*k),0); d=ImageDraw.Draw(i); U=u*k; V_=U*1.5
    for r in range(-1,int(h*k/V_*2)+2):
        for q in range(-1,int(w*k/U)+2):
            X=(q+(.5 if r%2 else 0))*U; Y=r*V_/2
            for s in(-1,1): P=[(X+s*U*.5*sin(pi*v)**1.15*(1 if v<.5 else 1),Y-V_*.5+V_*v) for v in [j/22 for j in range(23)]]; d.line(P,150,int(U*.018)); [d.ellipse((p[0]-U*.016,p[1]-U*.016,p[0]+U*.016,p[1]+U*.016),fill=190) for p in P[2:-2:2]]
            for q_ in(0,-1,1,-2,2,-3,3): damla(d,X+q_*U*.012,Y+V_*.06,V_*(.33-.035*abs(q_)),-pi/2+q_*.42,.15,255 if q_%2==0 else 195)
            for s in(-1,1): kivrim(d,X+s*U*.17,Y+V_*.13,U*.12,(pi if s>0 else 0),-s,U*.035,1.1); damla(d,X+s*U*.04,Y+V_*.1,V_*.2,pi/2-s*.45,.16,210)
            damla(d,X,Y+V_*.1,V_*.24,pi/2,.13,250); d.ellipse((X-U*.055,Y+V_*.045,X+U*.055,Y+V_*.045+U*.11),fill=110); [d.ellipse((X+a*U-U*.02,Y+b*V_-U*.02,X+a*U+U*.02,Y+b*V_+U*.02),fill=230) for a,b in((0,-.33),(-.17,-.27),(.17,-.27),(0,.38))]
    m=np.asarray(i.resize((w,h),Image.LANCZOS),float)/255; a=np.asarray(z)*np.ones((h,w,3)); return kar(a,np.asarray(ac)*np.ones((h,w,3)),m*.85)
def bogaz(w,h):
    """Pencereden: tepeden Boğaz, asma köprü, karşı yaka, vapur, önde kiremit damlar."""
    y=np.linspace(0,1,h)[:,None,None]; a=np.where(y<.5,c(118,164,206)+(c(226,226,214)-c(118,164,206))*esik(y,0,.46),c(120,164,182)+(c(44,96,130)-c(120,164,182))*esik(y,.5,.9))*np.ones((h,w,3)); b=gur(h,w,int(h*.5),4,5); b[:]=np.asarray(Image.fromarray((b*255).astype('uint8')).resize((w*3,h),Image.BICUBIC),float)[:,:w]/255; a=np.where(y<.5,kar(a,c(250,246,236),esik(b,.5,.8)*.75*esik(1-y[...,0]*2,0,.4)),a); z=Ciz(w,h,a,3); g=random.Random(7); S=lambda f:[(x*w,f(x)*h) for x in [i/60 for i in range(61)]]+[(w,h*.56),(0,h*.56)]
    z.cok(S(lambda x:.40+.03*sin(x*5+1)+.012*sin(x*17)),(158,180,192)); z.cok(S(lambda x:.435+.035*sin(x*4+3.2)+.01*sin(x*21)),(120,150,146))
    def yaka(x0,x1,ust,alt,n,olc,yes):                                                 # ağaçlı yamaç + yalılar
        for _ in range(int(n*1.6)): X=g.uniform(x0,x1); u=ust(X); Y=u+(alt-u)*g.random(); r=olc*g.uniform(.5,1.1); z.dai(X*w,Y*h,r*w,tuple(int(v*g.uniform(.8,1.15)) for v in yes),r*w*.7)
        L=sorted((ust(X)+(alt-ust(X))*g.uniform(.12,1),X) for X in [g.uniform(x0,x1) for _ in range(n)])
        for Y,X in L:
            b_,q=olc*g.uniform(.7,1.3)*w,olc*g.uniform(.7,1.5)*w; r=g.choice([(232,222,204),(214,178,150),(196,120,96),(226,206,160),(200,206,206),(178,96,76),(236,232,224)]); z.kut(X*w,Y*h-q,b_,q,r); z.kut(X*w+b_*.68,Y*h-q,b_*.32,q,tuple(int(v*.78) for v in r)); z.cok([(X*w-1,Y*h-q),(X*w+b_*.5,Y*h-q-olc*w*.42),(X*w+b_+1,Y*h-q)],(164,84,60)); [z.kut(X*w+b_*(.12+.28*i),Y*h-q*(.8-.42*j),b_*.13,q*.18,(74,86,96)) for i in range(2) for j in range(2)]
    yaka(0,.34,lambda x:.42+.12*x,.535,60,.017,(86,122,84)); yaka(.62,1.,lambda x:.47-.10*(x-.62),.53,64,.016,(84,120,82))
    r=(120,132,142); yd=.415; T=(.24,.74); kt=.13                                                    # köprü
    z.cgi([(0,h*(yd+.012)),(w*.5,h*(yd-.006)),(w,h*(yd+.012))],(96,108,120),3.4); z.cgi([(0,h*(yd+.004)),(w*.5,h*(yd-.014)),(w,h*(yd+.004))],(176,184,188),1.2)
    kab=lambda x:(kt+(yd-.03-kt)*(1-((x-.49)/.25)**2)) if T[0]<=x<=T[1] else (kt+(yd-kt)*min(1,(T[0]-x if x<T[0] else x-T[1])/.27)); z.cgi([(x*w,kab(x)*h) for x in [i/120 for i in range(121)]],r,1.7); [z.cgi([(x*w,kab(x)*h),(x*w,yd*h)],(150,160,168),.55) for x in [i/62 for i in range(63)]]
    for x in T: [z.kut(x*w+s*w*.011-1.6,kt*h-3,3.2,h*(.535-kt),(112,124,134)) for s in(-1,1)]; [z.kut(x*w-w*.011,q*h,w*.022,2.6,(112,124,134)) for q in(kt,.24,.33,.44)]
    for _ in range(620): Y=g.uniform(.545,.86); e=(Y-.5)*w*.07; X=g.random()*w; z.cgi([(X-e,Y*h),(X+e,Y*h)],g.choice([(150,190,204),(86,136,162),(196,216,218),(70,120,150)]),.8)
    def vapur(X,Y,s): z.cok([(X-44*s,Y-7*s),(X+46*s,Y-9*s),(X+38*s,Y+3*s),(X-40*s,Y+3*s)],(40,44,52)); z.kut(X-38*s,Y-16*s,74*s,8*s,(244,240,228)); z.kut(X-28*s,Y-23*s,52*s,7*s,(244,240,228)); z.kut(X-6*s,Y-28*s,16*s,5*s,(244,240,228)); [z.kut(X-35*s+i*7.4*s,Y-14*s,4.6*s,3.6*s,(70,90,104)) for i in range(10)]; z.kut(X-18*s,Y-34*s,7*s,12*s,(226,168,50)); z.kut(X-18*s,Y-34*s,7*s,3*s,(30,30,34)); z.cgi([(X-46*s,Y+4*s),(X-84*s,Y+7*s)],(226,236,236),1.4); [z.dai(X-(18+i*7)*s,Y-(38+i*3)*s,(3+i*1.1)*s,(206,212,214)) for i in range(4)]
    vapur(w*.52,h*.68,.9); vapur(w*.2,h*.58,.36); z.cok([(w*.83,h*.6),(w*.85,h*.6),(w*.842,h*.545)],(248,246,240))
    x=-10                                                                                              # ön damlar
    while x<w:
        b_=g.uniform(.12,.2)*w; q=h*g.uniform(.82,.9); k=g.uniform(.86,1.1); r=tuple(int(v*k) for v in g.choice([(176,104,80),(158,96,76),(188,122,92),(150,104,88)])); z.cok([(x,q+h*.08),(x+b_*.5,q),(x+b_,q+h*.08),(x+b_,h),(x,h)],r); [z.cgi([(x+b_*.5+(i-6)*b_*.035,q+h*.004+abs(i-6)*h*.0055),(x+b_*.5+(i-6)*b_*.085,h)],tuple(int(v*.74) for v in r),.9) for i in range(13)]; z.kut(x+b_*.68,q-h*.045,b_*.09,h*.1,(150,84,62)); z.kut(x+b_*.665,q-h*.052,b_*.12,h*.014,(110,60,46)); g.random()<.6 and (z.cgi([(x+b_*.3,q+h*.03),(x+b_*.3,q-h*.06)],(60,62,66),1.2) or [z.cgi([(x+b_*.3-8+2*i,q-h*(.055-.013*i)),(x+b_*.3+8-2*i,q-h*(.055-.013*i))],(60,62,66),.9) for i in range(3)]); x+=b_*.93
    [z.cgi([(X*w-6*s,Y*h-3*s),(X*w-2.5*s,Y*h-4.6*s),(X*w,Y*h),(X*w+2.5*s,Y*h-4.6*s),(X*w+6*s,Y*h-3*s)],(250,250,248),1.5) for X,Y,s in((.62,.3,1.5),(.36,.26,1.1),(.44,.62,1.4),(.9,.22,.9))]
    return np.clip(z.son(.35)*1.1+.09,0,1)
def yuz_al(ad,w,h,ust=.24,sol=.16,en=.68,ayna=0):
    """Karakter önizlemesinden vesikalık; arka plan maskesiyle döner."""
    i=Image.open(f'/root/almanci_kaynak/oniz/{ad}_2yuz.png').convert('RGB'); W,H=i.size; q=W*en; i=i.crop((int(W*sol),int(H*ust),int(W*sol+q),int(H*ust+q*h/w))).resize((w,h),Image.LANCZOS); i=i.transpose(Image.FLIP_LEFT_RIGHT) if ayna else i; a=dizi(i); m=esik(np.abs(a-c(184,192,204)).max(2),.05,.12); m=np.asarray(pil(np.repeat(m[...,None],3,2)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(.8)).convert('L'),float)/255; return a,m
def stud(w,h,r=(96,112,128),t=0): y,x=np.mgrid[0:h,0:w]; return np.clip(np.asarray(c(*r))*(1.35-.9*np.hypot(x/w-.5,y/h-.4))[...,None]*(.9+.2*gur(h,w,40,t))[...,None],0,1)
def aile_foto(w,h):
    """Fotoğrafçıda çekilmiş aile: baba, kız, babaanne."""
    a=stud(w,h,(88,108,132),2)
    for ad,x,y,b,ay in(('teyze2',.50,.08,.52,1),('kadir',.0,.0,.54,0),('cocuk_k',.29,.36,.44,0)):
        W=int(w*b); H=int(W*1.25); f,m=yuz_al(ad,W,H,.18 if ad!='cocuk_k' else .26,.0,1.,ay); X,Y=int(x*w),int(y*h); y1=min(h,Y+H); x0=max(0,X); x1=min(w,X+W); s=np.s_[Y:y1,x0:x1]; a[s]=kar(a[s],f[:y1-Y,x0-X:x1-X],m[:y1-Y,x0-X:x1-X])
    return soluk(a,.3,3)
def dukkan_foto(w,h):
    """Dükkânın açılış günü."""
    z=Ciz(w,h,(186,176,156),3); z.kut(0,h*.78,w,h*.22,(120,112,104)); z.kut(w*.08,h*.2,w*.84,h*.6,(92,64,44)); z.kut(w*.08,h*.12,w*.84,h*.15,(150,34,34)); z.yaz('KADİR BAKKALİYESİ',w/2,h*.195,h*.085,(250,236,200),en=w*.76); [z.kut(w*(.12+.43*i),h*.32,w*.33,h*.4,(70,84,90)) for i in(0,1)]; g=random.Random(2)
    for i in(0,1):
        for j in range(3): [z.kut(w*(.135+.43*i)+k*w*.034,h*(.37+.12*j),w*.026,h*.07,g.choice([(196,60,50),(230,190,80),(60,110,150),(236,230,214),(80,130,80)])) for k in range(9)]
    for i in range(8): z.cok([(w*(.08+.105*i),h*.27),(w*(.185+.105*i),h*.27),(w*(.18+.105*i),h*.335),(w*(.085+.105*i),h*.335)],(236,230,214) if i%2 else (160,40,40))
    a=z.son(.4); W=int(w*.42); H=int(W*1.3); f,m=yuz_al('kadir',W,H,.18,.0,1.); X,Y=int(w*.3),h-int(H*.86); a[Y:h,X:X+W]=kar(a[Y:h,X:X+W],f[:h-Y],m[:h-Y]); return soluk(sepya(a,.55),.5,6)
def belge(w,h):
    z=levha(w,h,(246,240,220),3); z.kut(5,5,w-10,h-10,None,0,(166,124,54),2); z.kut(9,9,w-18,h-18,None,0,(166,124,54),.8); z.yaz('DİPLOMA',w/2,h*.2,h*.15,(120,30,36),SE); z.yaz('Elif',w/2,h*.45,h*.17,(34,44,92),IT); z.yaz('Muhasebe bölümünü birincilikle bitirmiştir.',w/2,h*.62,h*.065,(70,60,54),IT,en=w*.8); z.dai(w*.5,h*.8,h*.085,(176,30,36)); z.dai(w*.5,h*.8,h*.055,(206,60,56)); z.cgi([(w*.14,h*.84),(w*.34,h*.84)],(90,80,70),.8); z.cgi([(w*.66,h*.84),(w*.86,h*.84)],(90,80,70),.8); z.yaz('Müdür',w*.24,h*.79,h*.07,(34,44,92),IT); return soluk(z.son(),.12,2)
def gunes_saat(w):
    """Güneş biçimli yaldız duvar saati (kare hücre, köşeler duvar kâğıdı değil: geometri disktir)."""
    m=maske(w,w,lambda d,W,H:[akant(d,W/2+W*.3*cos(a),H/2+W*.3*sin(a),W*(.2 if i%2 else .185),a,.3,2,255 if i%2 else 215) for i,a in enumerate([k*pi/12 for k in range(24)])] and d.ellipse((W*.17,H*.17,W*.83,H*.83),fill=235)); a=rolyef(np.maximum(m,.1),c(232,186,88),3,2.,.3,4); z=Ciz(w,w,a,3); r=w/2; z.dai(r,r,r*.56,(120,78,34)); z.dai(r,r,r*.53,(248,244,230)); z.dai(r,r,r*.36,None,cz=(196,150,70),cw=1)
    for i,s in enumerate(('XII','I','II','III','IV','V','VI','VII','VIII','IX','X','XI')): q=i*pi/6; z.yaz(s,r+r*.44*sin(q),r-r*.44*cos(q),r*.105,(40,34,40),SE)
    for q,l,k in((pi/6*7.3,.25,3.4),(pi/6*3.6,.38,2.2)): z.cgi([(r-r*.06*sin(q),r+r*.06*cos(q)),(r+r*l*sin(q),r-r*l*cos(q))],(30,30,44),k)
    z.dai(r,r,r*.04,(170,120,50)); return z.son()
def koli_baski(w,h,ad,alt,r,t=0,bant=True):
    a=ph('plywood',w,h,renk=c(190,146,96),guc=.5)*(.88+.2*gur(h,w,50,t))[...,None]; z=Ciz(w,h,np.clip(a,0,1),3); z.yaz(ad,w/2,h*.34,h*.24,r,en=w*.86); z.yaz(alt,w/2,h*.62,h*.13,r,en=w*.8); [z.cok([(w*(.1+q),h*.94),(w*(.16+q),h*.94),(w*(.16+q),h*.84),(w*(.185+q),h*.84),(w*(.13+q),h*.74),(w*(.075+q),h*.84),(w*(.1+q),h*.84)],r) for q in(0,.13)]; z.yaz('KIRILIR',w*.8,h*.86,h*.09,r,en=w*.3)
    if bant: z.kut(0,0,w,h*.1,(206,176,120)); z.cgi([(0,h*.1),(w,h*.1)],(150,116,72),.7)
    return leke(z.son(),c(110,78,48),t+3,40,.62,.4)
def oda_kadir():
    A=Atlas('ic_kadir',2048,3); D=148; X,Y,H=3.5,3.1,2.75; src=np.asarray(Image.open(f'{CIK}/ic_esya.png').convert('RGB'),float)/255; E=UV['ic_esya']
    def zemin(w,h):                                                                                    # açık meşe laminat
        a=ph('laminate_floor_02',w,h,kir=2.1*D/w); l=a.mean(2,keepdims=True); a=np.clip((l/l.mean())**1.25*c(186,152,112)*.7+a/a.mean()*c(176,140,102)*.3,0,1); a=leke(a,c(120,88,58),3,120,.55,.3); return kaymaz(a,D,6.2,5.,3.6,4.,.25,(214,190,156))
    def duvar(w,h,D,i):
        k=int(.92*D); f=int(.2*D); n=max(1,round(w/(.44*D))); u=w/n; b=damask(w,h-k,u,c(150,176,194),c(196,212,218)); b=b*(.94+.09*gur(h-k,w,150,i))[...,None]; x=np.arange(w); b*=(.985+.03*np.sin(x*2.1))[None,:,None]; b=leke(b,c(120,140,150),i+3,120,.6,.25)
        p=np.ones((k,w,3))*c(236,228,208)*(.95+.07*gur(k,w,90,i+4))[...,None]; q=max(2,round(w/(.95*D))); e=w/q
        def cz(d,W,Hh):
            s=3; d.rectangle((0,0,W,Hh),fill=128); d.rectangle((0,0,W,int(.05*D)*s),fill=235)
            for j in range(q): d.rectangle(((j*e+.09*D)*s,.17*D*s,((j+1)*e-.09*D)*s,(.92-.2)*D*s),fill=235); d.rectangle(((j*e+.12*D)*s,.2*D*s,((j+1)*e-.12*D)*s,(.92-.23)*D*s),fill=110)
        p=np.clip(rolyef(maske(w,k,cz),p,1.5,1.5,.8,i)*1.1,0,1); z=Ciz(w,k,p,2); z.cgi([(0,.062*D),(w,.062*D)],(204,158,74),2.2)
        for j in range(q): z.kut(j*e+.135*D,.215*D,e-.27*D,(.92-.46)*D+.03*D,None,0,(204,158,74),1.6)
        a=np.vstack([b,z.son()]); m=np.ones((f,w,3))*c(238,232,214)
        o=np.tile(ser,(1,int(math.ceil(w/ser.shape[1])),1))[:,:w]; o=np.asarray(pil(o).resize((w,int(.13*D))),float)/255; a[:f]=m; a[int(.05*D):int(.05*D)+o.shape[0]]=o; a[f:f+3]*=.7; return tane(np.clip(a,0,1),.01,i)
    ser=oyma_serit(300,52); kabuk(A,D,X,Y,H,zemin,duvar,.42)
    A.koy('fon',bogaz(560,324),(2.6,1.5)); A.koy('hali_1',saray_hali(620,410,6),(4.4,2.9))
    a=damask(236,236,118,c(92,126,154),c(134,164,186)); v=ph('velour_velvet',236,renk=c(255,255,255),guc=1.3); A.koy('kadife_mavi',np.clip(a*(.55+.5*v)*(.88+.22*gur(236,236,70,3))[...,None],0,1),(.75,.75))
    y,x=np.mgrid[0:236,0:236]/236*4; u_=(x+y)%1-.5; v_=(x-y)%1-.5; m=np.minimum(.5-abs(u_),.5-abs(v_)); b=.5+.72*esik(m,0,.26)+.16*(v_-u_)*(m>.02); a=ph('velour_velvet',236,renk=c(104,138,164),guc=.9)*b[...,None]; d_=np.hypot(abs(u_)-.5,abs(v_)-.5); a=kar(a,c(226,180,92),(d_<.062)*1.); a=kar(a,c(255,240,190),(np.hypot(abs(u_)-.5,abs(v_)-.5)<.02)*.8); A.koy('kapitone_mavi',np.clip(a,0,1),(.5,.5))
    A.koy('yaldiz',yaldiz(200),(.5,.5)); A.koy('oyma',oyma_serit(330,96),(.66,.19)); A.koy('perde_mavi',np.asarray(pil(pile(c(96,126,152),7,3,.55)).resize((170,170)),float)/255,(1.3,1.3)); A.koy('saten_krem',np.asarray(pil(pile(c(238,226,196),4,5,.34,'crepe_satin')).resize((150,150)),float)/255,(.8,.8)); A.koy('lake',np.asarray(pil(boya(c(240,232,212),5,0,(150,120,80),.3)).resize((170,170)),float)/255,(1.,1.))
    a=np.ones((110,110,3))*c(150,172,186); yy,xx=np.mgrid[0:110,0:110]/110; a=kar(a,c(236,244,246),np.clip(np.exp(-((xx+yy-.6)/.09)**2)*.7+np.exp(-((xx+yy-1.3)/.16)**2)*.5,0,1)); A.koy('ayna',a,(1.,1.)); g=np.random.default_rng(3); a=np.kron(g.random((9,9,1))*.65+.35,np.ones((8,8,1)))*c(244,246,250); A.koy('kristal',np.clip(a+.18*(xx[:72,:72]+yy[:72,:72])[...,None],0,1),(.12,.12))
    z=Ciz(110,110,(150,60,40),3); r=random.Random(5); [z.dai(X,Y,6.5,q,4.8) or z.cok([(X-6,Y),(X-11,Y-4),(X-11,Y+4)],q) or z.cok([(X+6,Y),(X+11,Y-4),(X+11,Y+4)],q) or z.dai(X-2,Y-1.6,1.6,(255,250,236)) for X,Y,q in [(r.random()*110,r.random()*110,r.choice([(206,34,46),(232,180,60),(60,120,180),(70,150,90),(236,230,214),(214,110,160)])) for _ in range(150)]]; A.koy('seker',z.son(),(.16,.16))
    A.koy('kolonya',paket(70,90,'GÜLDALI','LİMON KOLONYASI',(230,196,60),(250,246,220),'gul',1),(.07,.09)); al=(178,132,58)
    A.koy('aile',cerceve(aile_foto(230,164),al,13,(232,226,206),2),(.98,.73)); A.koy('dukkan',cerceve(dukkan_foto(186,128),(92,58,34),9),(.7,.52)); A.koy('belge',cerceve(belge(150,106),al,8,(60,40,30),2),(.52,.39)); A.koy('saat',gunes_saat(176),(.62,.62))
    f,m=yuz_al('cocuk_k',96,120,.22); A.koy('kiz',cerceve(soluk(kar(stud(96,120,(150,130,140),1),f,m),.35,2),al,8),(.4,.48)); f,m=yuz_al('kadir',96,120,.23,.1,.8); A.koy('damat',cerceve(soluk(sepya(kar(stud(96,120,(140,140,140),1),f,m)),.5,2),(92,58,34),8),(.4,.48))
    z=levha(170,84,(250,214,70),2); z.yaz('EL SÜRMEYİN',85,26,24,(170,24,28),IT,en=150); z.yaz('DÜKKÂN MALI',85,56,21,(28,30,40),IT,en=146); A.koy('elsurme',leke(z.son(),c(170,130,40),2,40,.6,.3),(.4,.2))
    A.koy('koli1',koli_baski(150,104,'KARADERE ÇAY','48 PAKET',(150,30,34),1),(.5,.35)); A.koy('koli2',koli_baski(150,104,'MİSAFİR TAKIMI','AÇMAYIN · 12 KİŞİLİK',(36,60,120),2),(.5,.35)); A.koy('koli3',koli_baski(150,104,'KÖPÜK DEDE','DETERJAN · 6 KUTU',(24,96,150),4),(.5,.35))
    for i in(0,2,3,4,8,9,14,17): A.koy(f'u{i}',paket(74,94,*URUN[i],t=i),(.14,.18))
    for i,u in enumerate((('MİSKET','GAZOZ',(40,140,80),(230,240,200),'kopuk'),('KARAKIZ','KOLALI GAZOZ',(120,20,26),(40,16,16),'kopuk'),('TURUNÇ','GAZOZ',(232,120,20),(255,226,120),'top'))): A.koy(f's{i}',paket(74,94,*u,t=i+1),(.2,.09))
    for k,n in dict(cila=120,koyu=110,beyaz_boya=130,krom=80,pirinc=100,mermer=130,porselen=110,tabak=110,cam_koyu=80,karton=110,toprak=60,kiremit=70,siyah=60,keten=90,kirmizi=90,sari=70,acik=90,nazar=70,demir=70,kabuk=60,lacivert=70,cuval=90,cay=60,kitap=120,s_meyve=50,krem_boya=70,deri=90).items():
        e=E[k]; a=src[e['y']:e['y']+e['h'],e['x']:e['x']+e['w']]; a=np.rot90(a,-1) if e['r'] else a; A.koy(k,np.asarray(pil(a).resize((n,n),Image.LANCZOS),float)/255,e['fiz'])
    ham(A)
def odalar(): oda_kahvehane(); oda_hala(); oda_bakkal(); oda_dugun(); oda_sinir(); oda_kadir()
