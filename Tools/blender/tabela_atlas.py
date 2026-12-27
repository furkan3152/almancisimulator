"""Esnaf tabelaları ve iç mekân görselleri.
  python3 Tools/blender/tabela_atlas.py          -> Assets/Textures/tabela_atlas.png + Assets/Resources/Data/tabela_uv.json
     girdi: yerlesim.json `tabelalar`; o yoksa Tools/harita/ozel.json'daki tabelalar. UV sırası girdi sırasıyla aynı (x,y sol alt, g,h boyut).
  python3 Tools/blender/tabela_atlas.py resim    -> resim_atlas.png + atlas.json (iç mekân görselleri)
İç mekân görsel atlası: 1024x1024, 4x4 hücre.
Her görsel kendi en-boy oranında (oran) büyük çizilir, 256x256 hücreye sıkıştırılır; plakalar hücre içinde 520:110 şerittir.
UV'ler Assets/Resources/Data/atlas.json: u,v sol alt köşe (v aşağıdan yukarı), w,h boyut, oran = en/boy."""
import os, json, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
KOK=os.path.abspath(os.path.join(os.path.dirname(__file__),'../..'))
F='/usr/share/fonts/truetype/'
SANS=F+'dejavu/DejaVuSans-Bold.ttf'; DAR=F+'liberation/LiberationSans-Bold.ttf'; SERIF=F+'dejavu/DejaVuSerif-Bold.ttf'; ITAL=F+'liberation/LiberationSerif-BoldItalic.ttf'
def yazi(d,xy,t,b,renk,font=SANS,en=None,capa='mm',**k):
    f=ImageFont.truetype(font,int(b))
    if en:
        while f.getlength(t)>en: b*=.96; f=ImageFont.truetype(font,int(b))
    d.text(xy,t,font=f,fill=renk,anchor=capa,**k)
def gecis(w,h,a,b):
    a=[int(a[i:i+2],16) for i in (1,3,5)]; b=[int(b[i:i+2],16) for i in (1,3,5)]
    im=Image.new('RGB',(1,h)); im.putdata([tuple(int(a[i]+(b[i]-a[i])*y/(h-1)) for i in range(3)) for y in range(h)]); return im.resize((w,h))
def yildiz(d,x,y,r,renk,n=5,ic=.4,a0=-90):
    d.polygon([(x+(r if i%2==0 else r*ic)*math.cos(math.radians(a0+i*180/n)),y+(r if i%2==0 else r*ic)*math.sin(math.radians(a0+i*180/n))) for i in range(2*n)],fill=renk)
def kisi(d,x,y,s,ten,sac,ust,biyik=False,ortu=None,kravat=None,kask=None,uzun=False,gozluk=False,yaka='#F5F3EC'):
    """x: orta, y: çene altı, s: kafa yarıçapı"""
    koyu='#'+''.join('%02X'%int(int(ten[i:i+2],16)*.86) for i in (1,3,5))
    if uzun: d.rounded_rectangle((x-s*1.15,y-s*1.9,x+s*1.15,y+s*.5),s*.8,fill=sac)
    d.rounded_rectangle((x-s*1.85,y+s*.35,x+s*1.85,y+s*7),s*1.0,fill=ust)
    d.rectangle((x-s*.42,y-s*.3,x+s*.42,y+s*.55),fill=koyu)
    d.polygon([(x-s*.75,y+s*.32),(x+s*.75,y+s*.32),(x,y+s*1.5)],fill=yaka)
    if kravat: d.polygon([(x-s*.16,y+s*.5),(x+s*.16,y+s*.5),(x+s*.26,y+s*2.4),(x,y+s*2.7),(x-s*.26,y+s*2.4)],fill=kravat)
    if ortu: d.ellipse((x-s*1.28,y-s*2.25,x+s*1.28,y+s*.45),fill=ortu); d.polygon([(x-s*1.0,y-s*.1),(x+s*1.0,y-s*.1),(x+s*.5,y+s*1.1),(x-s*.5,y+s*1.1)],fill=ortu)
    d.ellipse((x-s*1.14,y-s*1.05,x-s*.82,y-s*.55),fill=koyu); d.ellipse((x+s*.82,y-s*1.05,x+s*1.14,y-s*.55),fill=koyu)
    if ortu: d.ellipse((x-s*.86,y-s*1.75,x+s*.86,y+s*.12),fill=ten)
    else:
        d.ellipse((x-s,y-s*1.95,x+s,y+s*.1),fill=ten)
        d.pieslice((x-s*1.06,y-s*2.12,x+s*1.06,y-s*.25),190,350,fill=sac)
        d.polygon([(x-s*.99,y-s*1.32),(x+s*.99,y-s*1.32),(x+s*.7,y-s*1.12),(x-s*.4,y-s*1.17)],fill=sac)
    if kask: d.pieslice((x-s*1.22,y-s*2.5,x+s*1.22,y-s*.1),180,360,fill=kask); d.rounded_rectangle((x-s*1.4,y-s*1.4,x+s*1.4,y-s*1.18),s*.1,fill=kask)
    for k in (-1,1):
        d.ellipse((x+k*s*.36-s*.12,y-s*.9,x+k*s*.36+s*.12,y-s*.64),fill='#221814')
        d.line((x+k*s*.2,y-s*1.0,x+k*s*.54,y-s*1.02),fill=sac if not ortu else '#4A2F20',width=max(2,int(s*.09)))
        d.ellipse((x+k*s*.6-s*.18,y-s*.6,x+k*s*.6+s*.18,y-s*.32),fill='#E08E6D')
        if gozluk: d.ellipse((x+k*s*.38-s*.3,y-s*1.12,x+k*s*.38+s*.3,y-s*.56),outline='#222222',width=max(2,int(s*.08)))
    d.ellipse((x-s*.17,y-s*.78,x+s*.17,y-s*.42),fill=koyu)
    if biyik: d.rounded_rectangle((x-s*.5,y-s*.44,x+s*.5,y-s*.2),s*.12,fill=sac)
    else: d.arc((x-s*.36,y-s*.6,x+s*.36,y-s*.14),20,160,fill='#8A3B30',width=max(2,int(s*.11)))
def sepya(im,k=1.):
    g=im.convert('L'); s=Image.merge('RGB',[g.point(lambda v,a=a:int(min(255,v*a+8))) for a in (1.02,.86,.62)]); return Image.blend(im,s,k)
def aile(w,h):
    im=gecis(w,h,'#8FB4C9','#5E8AA8'); d=ImageDraw.Draw(im)
    for i in range(9):                                            # stüdyo perdesi
        x=i*w/8; d.polygon([(x-40,0),(x+30,0),(x+50,h),(x-20,h)],fill='#7FA6BE')
    d.ellipse((-w*.2,h*.86,w*1.2,h*1.4),fill='#7C1F2E')
    kisi(d,w*.36,h*.33,w*.064,'#E0AC7E','#1E1714','#4B4D50',biyik=True,kravat='#7C1F2E')
    kisi(d,w*.61,h*.36,w*.06,'#F1C9A5','#4A2F20','#8E3B6D',uzun=True)
    kisi(d,w*.84,h*.42,w*.058,'#E0AC7E','#1E1714','#2F5D9B',biyik=False)
    kisi(d,w*.14,h*.50,w*.06,'#E0AC7E','#E6E2DA','#6B4226',ortu='#F5F3EC')
    kisi(d,w*.34,h*.72,w*.048,'#F1C9A5','#1E1714','#D7263D')
    kisi(d,w*.52,h*.76,w*.046,'#F1C9A5','#4A2F20','#F7C600',uzun=True)
    kisi(d,w*.71,h*.74,w*.05,'#E0AC7E','#1E1714','#2A9D8F')
    d.rectangle((0,0,w,h),outline='#F5F3EC',width=int(w*.022)); return sepya(im,.18)
def fabrika(w,h):
    im=gecis(w,h,'#D8D2C4','#F3ECDC'); d=ImageDraw.Draw(im)
    for x,t in ((.12,.1),(.24,.16),(.84,.06)):
        d.polygon([(w*(x-.022),h*.6),(w*(x-.015),h*t),(w*(x+.015),h*t),(w*(x+.022),h*.6)],fill='#6E655A')
        for i in range(5): r=h*(.03+.014*i); d.ellipse((w*(x+.022*i)-r,h*(t-.02-.022*i)-r,w*(x+.022*i)+r,h*(t-.02-.022*i)+r),fill='#BDB5A6')
    d.rectangle((0,h*.38,w,h*.75),fill='#8B8072')
    for i in range(7): x=i*w/7; d.polygon([(x,h*.38),(x,h*.27),(x+w/7,h*.38)],fill='#8B8072')
    for i in range(14): d.rectangle((i*w/14+w*.012,h*.44,i*w/14+w*.056,h*.53),fill='#D9D0BC')
    d.rectangle((0,h*.72,w,h),fill='#A89C88')
    for i,(x,b,c) in enumerate(((.12,1,'#5B6470'),(.31,0,'#4E5A66'),(.5,1,'#5B6470'),(.69,1,'#46515C'),(.88,0,'#5B6470'))):
        kisi(d,w*x,h*(.6+.02*(i%2)),w*.056,'#D8B48C','#1E1714',c,biyik=b,kask='#E9E2CF' if i!=2 else None)
        d.rectangle((w*(x-.05),h*.72,w*(x-.03),h),fill='#39424C'); d.rectangle((w*(x+.03),h*.72,w*(x+.05),h),fill='#39424C')
    im=sepya(im,.85); d=ImageDraw.Draw(im); d.rectangle((0,h*.85,w,h),fill='#F1E6CC'); yazi(d,(w/2,h*.9),'Duisburg 1978',h*.105,'#4A3320',ITAL)
    d.rectangle((0,0,w,h),outline='#F1E6CC',width=int(w*.03)); return im
def takvim(w,h):
    im=Image.new('RGB',(w,h),'#F7F4EA'); m=gecis(w,int(h*.56),'#6FB1DD','#DCEFF6'); d=ImageDraw.Draw(m); H=m.height
    d.ellipse((w*.72,H*.08,w*.86,H*.08+w*.14),fill='#FFF3C4')
    for x,y,r in ((.2,.2,.07),(.28,.17,.09),(.37,.21,.06)): d.ellipse((w*(x-r),H*y-w*r*.6,w*(x+r),H*y+w*r*.6),fill='#FFFFFF')
    d.polygon([(0,H*.62),(w*.22,H*.3),(w*.42,H*.58),(w*.66,H*.2),(w,H*.6),(w,H),(0,H)],fill='#7D8FA8')
    d.polygon([(w*.66,H*.2),(w*.56,H*.34),(w*.63,H*.31),(w*.67,H*.37),(w*.72,H*.31),(w*.76,H*.33)],fill='#FFFFFF'); d.polygon([(w*.22,H*.3),(w*.15,H*.41),(w*.22,H*.39),(w*.29,H*.41)],fill='#FFFFFF')
    d.polygon([(0,H*.66),(w*.3,H*.52),(w*.62,H*.64),(w,H*.5),(w,H),(0,H)],fill='#5E8F4F')
    d.ellipse((-w*.1,H*.7,w*1.1,H*1.25),fill='#3F9DB8'); d.ellipse((w*.1,H*.77,w*.7,H*.8),fill='#8FD0E0')
    for i in range(11):
        x=w*(.03+.095*i); y=H*(.72+.03*math.sin(i*2)); d.polygon([(x-w*.03,y),(x,y-H*.17),(x+w*.03,y)],fill='#2F5B3A')
    d.rectangle((w*.6,H*.62,w*.74,H*.72),fill='#F5EBDC'); d.polygon([(w*.58,H*.63),(w*.67,H*.54),(w*.76,H*.63)],fill='#B8553A')
    im.paste(m,(0,0)); d=ImageDraw.Draw(im); d.rectangle((0,h*.56,w,h*.66),fill='#C8202F'); yazi(d,(w/2,h*.61),'TEMMUZ 2026',h*.065,'#FFFFFF')
    for i,g in enumerate(('Pt','Sa','Ça','Pe','Cu','Ct','Pz')): yazi(d,(w*(.1+.133*i),h*.695),g,h*.036,'#C8202F' if i>4 else '#333333')
    for g in range(1,32):
        k=g+1; x=w*(.1+.133*(k%7)); y=h*(.745+.05*(k//7))
        if g==15: d.ellipse((x-h*.03,y-h*.027,x+h*.03,y+h*.027),outline='#C8202F',width=9)
        yazi(d,(x,y),str(g),h*.036,'#C8202F' if k%7>4 else '#222222')
    return im
def mac(w,h):
    im=Image.new('RGB',(w,h),'#3F9A48'); d=ImageDraw.Draw(im)
    for i in range(0,10,2): d.polygon([(w*(i/10),h*.24),(w*((i+1)/10),h*.24),(w*((i+1)/10*1.5-.25),h),(w*(i/10*1.5-.25),h)],fill='#4BAE54')
    random.seed(4); d.rectangle((0,0,w,h*.18),fill='#2B3244')
    for _ in range(900):
        x,y=random.random()*w,random.random()*h*.17; r=h*.009; d.ellipse((x-r,y-r,x+r,y+r),fill=random.choice(('#F7C600','#2F5D9B','#F5F3EC','#D7263D','#E0AC7E','#8F9090')))
    d.rectangle((0,h*.17,w,h*.24),fill='#1F2F54')
    for i,t in enumerate(('HALİS ÇAY','ÖZ SİMİT','KARDEŞ NAKLİYE')): yazi(d,(w*(.15+.33*i),h*.205),t,h*.05,('#F7C600','#FFFFFF','#7FE08A')[i])
    L=dict(fill='#EAF5E6',width=8); d.line((w*.5,h*.24,w*.5,h),**L); d.ellipse((w*.36,h*.45,w*.64,h*.8),outline='#EAF5E6',width=8); d.line((w*.86,h*.24,w*1.02,h),**L); d.line((w*.72,h*.4,w*.9,h*.4),**L); d.line((w*.72,h*.4,w*.79,h*.78),**L); d.line((w*.79,h*.78,w,h*.78),**L)
    def oyn(x,y,c,s,k=1):
        s*=h; x*=w; y*=h; d.ellipse((x-s*.6,y-s*.1,x+s*.6,y+s*.12),fill='#2E7A38')
        d.line((x,y-s*.8,x-s*.35*k,y),fill='#E0AC7E',width=int(s*.2)); d.line((x,y-s*.8,x+s*.4*k,y-s*.12),fill='#E0AC7E',width=int(s*.2)); d.rounded_rectangle((x-s*.3,y-s*1.0,x+s*.3,y-s*.65),s*.08,fill='#F5F3EC')
        d.rounded_rectangle((x-s*.33,y-s*1.6,x+s*.33,y-s*.85),s*.14,fill=c); d.line((x-s*.3,y-s*1.45,x-s*.6,y-s*1.0),fill=c,width=int(s*.18)); d.line((x+s*.3,y-s*1.45,x+s*.62,y-s*1.15),fill=c,width=int(s*.18)); d.ellipse((x-s*.24,y-s*2.05,x+s*.24,y-s*1.56),fill='#E0AC7E'); d.pieslice((x-s*.25,y-s*2.1,x+s*.25,y-s*1.6),180,360,fill='#1E1714')
    A,B='#1F8A5B','#E8762D'
    for x,y,c,k in ((.2,.45,A,1),(.33,.62,B,-1),(.6,.42,B,1),(.7,.6,A,1),(.13,.8,A,-1),(.9,.55,B,-1)): oyn(x,y,c,.085,k)
    oyn(.46,.9,A,.13,1); oyn(.6,.88,B,.13,-1); d.ellipse((w*.515,h*.86,w*.545,h*.86+w*.03),fill='#FFFFFF',outline='#222222',width=5)
    d.rounded_rectangle((w*.03,h*.04,w*.62,h*.15),14,fill='#10141F'); d.rectangle((w*.03,h*.04,w*.05,h*.15),fill=A); d.rectangle((w*.6,h*.04,w*.62,h*.15),fill=B)
    yazi(d,(w*.17,h*.095),'YEŞİLTEPE',h*.062,'#FFFFFF',en=w*.21); d.rectangle((w*.285,h*.04,w*.385,h*.15),fill='#F7C600'); yazi(d,(w*.335,h*.095),'1-1',h*.08,'#10141F'); yazi(d,(w*.49,h*.095),'KAYALIK',h*.062,'#FFFFFF',en=w*.2)
    d.rounded_rectangle((w*.84,h*.04,w*.97,h*.15),14,fill='#C8202F'); yazi(d,(w*.905,h*.095),"90+3",h*.065,'#FFFFFF'); return im
def okey(w,h):
    im=Image.new('RGB',(w,h),'#8A5A3A'); d=ImageDraw.Draw(im); random.seed(11)
    for i in range(40): y=random.random()*h; d.line((0,y,w,y+random.uniform(-20,20)),fill=random.choice(('#7C4F31','#966541')),width=5)
    n=12; C=('#D01F2E','#17181A','#1F5FB0','#E08A00')
    T=[[(5,0),(6,0),(7,0),None,(9,1),(9,0),(9,2),None,(11,3),(12,3),(13,3),None],[(1,2),(2,2),(3,2),(4,2),None,(13,1),(13,0),(13,3),None,(8,1),('*',0),(2,3)]]
    for s in range(2):
        y=h*(.06+.48*s); d.rectangle((0,y+h*.37,w,y+h*.42),fill='#5A3823')
        for i,t in enumerate(T[s]):
            if not t: continue
            x=w*(.012+i*.0815); d.rounded_rectangle((x+7,y+8,x+w*.076+7,y+h*.375),18,fill='#5A3823'); d.rounded_rectangle((x,y,x+w*.076,y+h*.37),18,fill='#F8F1DC',outline='#CDBF9C',width=5)
            if t[0]=='*': yildiz(d,x+w*.038,y+h*.17,h*.11,C[0])
            else: yazi(d,(x+w*.038,y+h*.15),str(t[0]),h*.21,C[t[1]],DAR,en=w*.066); d.ellipse((x+w*.027,y+h*.27,x+w*.049,y+h*.27+w*.022),fill=C[t[1]])
    return im
def veresiye(w,h):
    im=Image.new('RGB',(w,h),'#F6EBC8'); d=ImageDraw.Draw(im); d.rounded_rectangle((w*.03,h*.05,w*.97,h*.95),30,outline='#B5331B',width=22); d.rounded_rectangle((w*.055,h*.09,w*.945,h*.91),20,outline='#B5331B',width=7)
    yazi(d,(w/2,h*.3),'VERESİYE',h*.27,'#B5331B',en=w*.84); yazi(d,(w/2,h*.6),'YARIN',h*.32,'#1F2F54',en=w*.8); yazi(d,(w/2,h*.82),'Bugün peşin, canını yiyeyim',h*.1,'#4A2F20',ITAL,en=w*.8); return im
def doviz(w,h):
    im=gecis(w,h,'#14181F','#0C0F14'); d=ImageDraw.Draw(im); d.rectangle((0,0,w,h*.2),fill='#E8B923'); yazi(d,(w*.5,h*.112),'DÖVİZ',h*.145,'#14181F')
    yazi(d,(w*.56,h*.255),'ALIŞ',h*.06,'#E8B923'); yazi(d,(w*.83,h*.255),'SATIŞ',h*.06,'#E8B923')
    for i,(k,c) in enumerate((('€','EUR'),('$','USD'),('£','GBP'),('Fr','CHF'))):
        y=h*(.38+.14*i); d.rounded_rectangle((w*.03,y-h*.055,w*.97,y+h*.055),16,fill='#1C222C'); d.ellipse((w*.05,y-h*.046,w*.05+h*.092,y+h*.046),fill='#E8B923'); yazi(d,(w*.05+h*.046,y),k,h*.07,'#14181F'); yazi(d,(w*.145,y),c,h*.085,'#F5F3EC',capa='lm')
        for x in (.44,.71): d.rounded_rectangle((w*x,y-h*.043,w*(x+.24),y+h*.043),10,fill='#07090C')
    yazi(d,(w*.5,h*.935),'KOMİSYONSUZ*',h*.065,'#7FE08A'); return im
def hali1(w,h):
    im=Image.new('RGB',(w,h),'#8C1D2B'); d=ImageDraw.Draw(im)
    def cer(a,c): d.rectangle((a,a,w-a,h-a),fill=c)
    cer(0,'#EFE3C8'); cer(14,'#1F2F54'); cer(38,'#C9A24B'); cer(50,'#7C1F2E')
    b=100; r=26
    for i in range(int((w-2*b)/64)+1):
        for y in (b-8,h-b+8): x=b+(i+.0)*((w-2*b)/int((w-2*b)/64)); d.polygon([(x-r,y),(x,y-r),(x+r,y),(x,y+r)],fill='#E8C46A' if i%2 else '#F0E4C9'); d.ellipse((x-9,y-9,x+9,y+9),fill='#1F2F54')
    for i in range(1,int((h-2*b)/64)):
        for x in (b-8,w-b+8): y=b+i*((h-2*b)/int((h-2*b)/64)); d.polygon([(x-r,y),(x,y-r),(x+r,y),(x,y+r)],fill='#E8C46A' if i%2 else '#F0E4C9'); d.ellipse((x-9,y-9,x+9,y+9),fill='#1F2F54')
    d.rectangle((140,140,w-140,h-140),fill='#C9A24B'); d.rectangle((150,150,w-150,h-150),fill='#A3202F')
    for sx in (0,1):                                               # köşebentler
        for sy in (0,1):
            X=lambda v:v if not sx else w-v; Y=lambda v:v if not sy else h-v
            d.polygon([(X(150),Y(150)),(X(430),Y(150)),(X(380),Y(200)),(X(330),Y(200)),(X(290),Y(250)),(X(240),Y(250)),(X(200),Y(330)),(X(200),Y(380)),(X(150),Y(420))],fill='#1F2F54')
            for q in ((205,205),(290,190),(190,290)): d.ellipse((X(q[0])-18,Y(q[1])-18,X(q[0])+18,Y(q[1])+18),fill='#E8C46A')
    cx,cy=w/2,h/2
    def gul(R,c,n,k,ez=1.35): d.polygon([(cx+R*ez*(1+k*math.cos(n*t))*math.cos(t),cy+R*(1+k*math.cos(n*t))*math.sin(t)) for t in [i*math.pi/180 for i in range(0,360,2)]],fill=c)
    gul(h*.285,'#E8C46A',16,.05); gul(h*.262,'#1F2F54',16,.05); gul(h*.19,'#F0E4C9',12,.08); gul(h*.165,'#A3202F',12,.08); gul(h*.09,'#E8C46A',8,.16); gul(h*.05,'#1F2F54',8,.1)
    for i in range(16): t=i*math.pi/8; x=cx+h*.226*1.35*math.cos(t); y=cy+h*.226*math.sin(t); d.ellipse((x-17,y-17,x+17,y+17),fill='#D9565F')
    for k in (-1,1):
        x=cx+k*h*.5; d.polygon([(x-60,cy),(x,cy-36),(x+60,cy),(x,cy+36)],fill='#E8C46A'); d.polygon([(x-36,cy),(x,cy-20),(x+36,cy),(x,cy+20)],fill='#1F2F54')
    random.seed(3)
    for _ in range(70):
        x,y=random.uniform(170,w-170),random.uniform(170,h-170)
        if im.getpixel((int(x),int(y)))==(163,32,47) and abs(x-cx)/1.35+abs(y-cy)>h*.36: d.ellipse((x-11,y-11,x+11,y+11),fill='#E8C46A'); d.ellipse((x-4,y-4,x+4,y+4),fill='#1F2F54')
    return im
def hali2(w,h):
    im=Image.new('RGB',(w,h),'#EFE3C8'); d=ImageDraw.Draw(im); P=['#1F2F54','#B5553C','#EFE3C8','#2A7D74','#D9A441','#7C1F2E']
    def dis(y,H,c1,c2,n):
        d.rectangle((0,y,w,y+H),fill=c1); s=w/n
        for i in range(n): d.polygon([(i*s,y+H),(i*s+s/2,y),(i*s+s,y+H)],fill=c2)
    def baklava(y,H,z,c1,c2,c3,n):
        d.rectangle((0,y,w,y+H),fill=z); s=w/n
        for i in range(n):
            x=i*s+s/2; m=y+H/2
            for k,c in ((.48,c1),(.33,c2),(.17,c3)):
                st=5; pts=[]
                for q in range(4):
                    for j in range(st):
                        a=j/st; b=1-(j)/st; dx,dy=((a,-b),(b,a),(-a,b),(-b,-a))[q]; e,f=((a+1/st,-b),(b,a+1/st),(-a-1/st,b),(-b,-a-1/st))[q]; pts+= [(x+dx*s*k,m+dy*H*k),(x+e*s*k,m+f*H*k)]
                d.polygon(pts,fill=c)
    H=h/100; y=0
    for f,a in ((dis,(6*H,P[0],P[4],22)),(dis,(6*H,P[5],P[2],22)),(baklava,(20*H,P[3],P[2],P[5],P[4],9)),(dis,(5*H,P[4],P[0],26)),(baklava,(26*H,P[5],P[4],P[0],P[2],6)),(dis,(5*H,P[0],P[4],26)),(baklava,(20*H,P[3],P[2],P[5],P[4],9)),(dis,(6*H,P[2],P[5],22)),(dis,(6.1*H,P[4],P[0],22))): f(y,*a); y+=a[0]
    d.rectangle((0,0,22,h),fill=P[0]); d.rectangle((w-22,0,w,h),fill=P[0]); return im
def dantel(w,h):
    im=Image.new('RGB',(w,h),'#F3EFE6'); d=ImageDraw.Draw(im); c=w/2; k='#CDBFA6'; b='#FFFEFA'
    def halka(R,g,re): d.ellipse((c-R,c-R,c+R,c+R),outline=re,width=g)
    def cicek(R,n,r,re,ic=None,dis=1):
        for i in range(n):
            t=i*2*math.pi/n; x,y=c+R*math.cos(t),c+R*math.sin(t)
            if dis: d.ellipse((x-r-9,y-r-9,x+r+9,y+r+9),fill=b)
            d.ellipse((x-r,y-r,x+r,y+r),fill=re)
            if ic: d.ellipse((x-r*.5,y-r*.5,x+r*.5,y+r*.5),fill=ic)
    cicek(w*.425,24,w*.034,k,b); halka(w*.375,14,k); cicek(w*.315,18,w*.036,k); halka(w*.262,12,k); cicek(w*.205,12,w*.04,k,b); halka(w*.145,12,k)
    for i in range(8): t=i*math.pi/4; x,y=c+w*.08*math.cos(t),c+w*.08*math.sin(t); d.ellipse((x-34,y-34,x+34,y+34),fill=k); d.ellipse((x-16,y-16,x+16,y+16),fill=b)
    d.ellipse((c-26,c-26,c+26,c+26),fill=k); return im
def duisburg(w,h):
    im=gecis(w,h,'#141B3C','#C9603F').convert('RGB'); d=ImageDraw.Draw(im); random.seed(5)
    for _ in range(60): x,y=random.random()*w,random.random()*h*.3; d.ellipse((x-3,y-3,x+3,y+3),fill='#E9E6FF')
    d.ellipse((w*.76,h*.09,w*.76+h*.13,h*.22),fill='#FFF0C4'); s='#0D1228'; y0=h*.66
    for x,g,t in ((.06,.03,.3),(.13,.025,.22),(.2,.03,.36),(.86,.024,.26),(.92,.03,.34)):
        d.polygon([(w*(x-g/2),y0),(w*(x-g/3),h*t),(w*(x+g/3),h*t),(w*(x+g/2),y0)],fill=s); d.ellipse((w*x-9,h*t-9,w*x+9,h*t+9),fill='#FF4B3A')
        for i in range(4): r=h*(.02+.012*i); d.ellipse((w*(x+.02*i)-r,h*(t-.03-.03*i)-r,w*(x+.02*i)+r,h*(t-.03-.03*i)+r),fill='#4A3A58')
    d.polygon([(w*.3,y0),(w*.33,h*.4),(w*.36,h*.3),(w*.42,h*.3),(w*.45,h*.42),(w*.49,y0)],fill=s); d.line((w*.25,h*.6,w*.37,h*.3),fill=s,width=16)
    for a,b in ((.36,.45),(.4,.38),(.42,.52),(.35,.55),(.45,.6),(.39,.6)): d.ellipse((w*a-10,h*b-10,w*a+10,h*b+10),fill='#FFD98A')
    d.rectangle((0,h*.56,w*.3,y0),fill=s); d.rectangle((w*.8,h*.54,w,y0),fill=s)
    for i in range(16):
        x=w*((.015+.0175*i) if i<16 else 0); d.rectangle((x,h*.59,x+w*.008,h*.62),fill='#FFD98A' if i%3 else '#FF9D4A')
    for i in range(10): x=w*(.81+.018*i); d.rectangle((x,h*.58,x+w*.008,h*.61),fill='#FFD98A')
    d.rectangle((w*.48,h*.6,w*.8,h*.625),fill=s)                    # asma köprü
    for x in (.55,.73): d.rectangle((w*(x-.006),h*.4,w*(x+.006),y0),fill=s); [d.line((w*x,h*.41,w*(x+k*.018),h*.605),fill=s,width=5) for k in range(-5,6)]
    d.rectangle((0,y0,w,h),fill='#1A2144')
    for i in range(70):
        x=random.random()*w; y=random.uniform(h*.68,h*.98); L=random.uniform(.02,.07)*w; d.line((x,y,x+L,y),fill=random.choice(('#C9603F','#E9A45A','#33406E','#FFD98A')),width=8)
    return im
def menu(w,h):
    im=gecis(w,h,'#2A1B14','#1B120D'); d=ImageDraw.Draw(im); d.rectangle((0,0,w,h*.17),fill='#C8202F'); yazi(d,(w/2,h*.065),'DUISBURG',h*.075,'#F7C600',en=w*.86); yazi(d,(w/2,h*.13),'TOST',h*.06,'#FFFFFF')
    for i,(a,b) in enumerate((('Tost','120'),('Sucuklu tost','160'),('Çift kaşar','190'),('Gurbetçi tostu','5 €'),('Çay','20'),('Oralet','25'),('Ayran','35'),('Limonata','50'))):
        y=h*(.235+.076*i); g=i==3
        if g: d.rounded_rectangle((w*.03,y-h*.036,w*.97,y+h*.036),14,fill='#F7C600')
        yazi(d,(w*.07,y),a,h*.047,'#1B120D' if g else '#F5F3EC',capa='lm',en=w*.6); yazi(d,(w*.93,y),b,h*.05,'#1B120D' if g else '#F7C600',capa='rm')
    x,y=w*.5,h*.91; d.rounded_rectangle((x-w*.3,y-h*.055,x+w*.3,y+h*.05),40,fill='#C47A2C'); d.rounded_rectangle((x-w*.32,y-h*.006,x+w*.32,y+h*.014),12,fill='#F2D15A'); d.rectangle((x-w*.3,y+h*.014,x+w*.3,y+h*.024),fill='#A8201A')
    for i in range(5): d.line((x-w*.22+i*w*.1,y-h*.05,x-w*.18+i*w*.1,y-h*.012),fill='#8A4F1B',width=14)
    return im
def davetiye(w,h):
    im=Image.new('RGB',(w,h),'#FBF6EA'); d=ImageDraw.Draw(im); A='#B98A2B'
    d.rectangle((26,26,w-26,h-26),outline=A,width=10); d.rectangle((48,48,w-48,h-48),outline=A,width=4)
    for sx in (0,1):
        for sy in (0,1):
            X=lambda v:v if not sx else w-v; Y=lambda v:v if not sy else h-v
            for q,r,c in (((90,90),44,'#D98C8C'),((150,80),28,'#E7B7C8'),((80,150),28,'#E7B7C8'),((200,74),16,'#7FA35B'),((74,200),16,'#7FA35B')): d.ellipse((X(q[0])-r,Y(q[1])-r,X(q[0])+r,Y(q[1])+r),fill=c)
            d.ellipse((X(90)-16,Y(90)-16,X(90)+16,Y(90)+16),fill='#B5455A')
    x=w/2; y=h*.27; r=w*.12; d.ellipse((x-r*1.55,y-r,x+r*.45,y+r),outline=A,width=22); d.ellipse((x-r*.45,y-r,x+r*1.55,y+r),outline='#D9B04A',width=22); d.polygon([(x+r*.55-34,y-r-26),(x+r*.55,y-r-62),(x+r*.55+34,y-r-26),(x+r*.55,y-r+12)],fill='#A9DCEB')
    yazi(d,(x,h*.47),'Evleniyoruz',h*.105,'#7C1F2E',ITAL,en=w*.8); yazi(d,(x,h*.58),'Bu mutlu günümüzde',h*.045,'#4A2F20',ITAL); yazi(d,(x,h*.635),'sizleri de aramızda',h*.045,'#4A2F20',ITAL); yazi(d,(x,h*.69),'görmek isteriz.',h*.045,'#4A2F20',ITAL)
    d.line((w*.3,h*.75,w*.7,h*.75),fill=A,width=5); yazi(d,(x,h*.8),'Saray Düğün Salonu',h*.045,'#7C1F2E',SERIF,en=w*.7); yazi(d,(x,h*.86),'Çocuklar evde uyur.',h*.035,'#4A2F20',ITAL); return im
def plaka(ulke,parca,ab):
    def f(w,h):
        im=Image.new('RGB',(w,h),'#17181A'); d=ImageDraw.Draw(im); d.rounded_rectangle((8,8,w-8,h-8),int(h*.13),fill='#F7F6F0'); d.rounded_rectangle((8,8,w*.085+20,h-8),int(h*.13),fill='#1B3FA0'); d.rectangle((w*.085,8,w*.085+22,h-8),fill='#F7F6F0')
        if ab:
            for i in range(12): t=i*math.pi/6; yildiz(d,w*.048+h*.15*math.cos(t),h*.32+h*.15*math.sin(t),h*.045,'#F7C600')
        yazi(d,(w*.048,h*(.75 if ab else .78)),ulke,h*.3,'#FFFFFF',DAR,en=w*.066)
        for t,x,e in parca:
            if t=='o': d.ellipse((w*x-h*.12,h*.2,w*x+h*.12,h*.44),fill='#2F7D4F'); d.ellipse((w*x-h*.12,h*.54,w*x+h*.12,h*.78),fill='#8F9090')
            else:                                                     # plaka yazısı: tam boy, daraltılmış
                f=ImageFont.truetype(DAR,int(h*.98)); b=f.getbbox(t); q=Image.new('L',(b[2]-b[0],b[3]-b[1]),0); ImageDraw.Draw(q).text((-b[0],-b[1]),t,font=f,fill=255); q=q.resize((min(int(w*e),q.width),int(h*.68)),Image.LANCZOS); im.paste('#17181A',(int(w*x-q.width/2),int(h*.16)),q)
        return im
    return f
def nazar(w,h):
    im=Image.new('RGB',(w,h),'#14307A'); d=ImageDraw.Draw(im); c=w/2
    for R,k,o in ((.5,'#1B47B5',0),(.33,'#F7F8FA',.01),(.22,'#5FB4E6',.015),(.12,'#10131C',.02)): d.ellipse((c-R*w,c-R*w-o*w,c+R*w,c+R*w-o*w),fill=k)
    d.ellipse((w*.2,h*.13,w*.38,h*.25),fill='#7E9FEA'); d.ellipse((w*.44,h*.4,w*.5,h*.46),fill='#FFFFFF'); return im
GORSEL=[('aile',1.35,aile),('fabrika_1978',1.35,fabrika),('takvim',.7,takvim),('mac_tv',1.5,mac),
 ('okey',2.6,okey),('veresiye',1.5,veresiye),('doviz_pano',1.4,doviz),('hali_1',1.5,hali1),
 ('hali_2',1.5,hali2),('dantel',1.,dantel),('duisburg_gece',1.5,duisburg),('menu',.7,menu),
 ('davetiye',.72,davetiye),('plaka_d',520/110,plaka('D',(('DU',.195,.155),('o',.31,0),('OD',.43,.165),('1978',.755,.4)),1)),('plaka_tr',520/110,plaka('TR',(('34',.21,.17),('FST',.53,.3),('61',.86,.17)),0)),('nazar',1.,nazar)]
def yap():
    A=Image.new('RGB',(1024,1024),'#808080'); J=[]
    for i,(ad,oran,f) in enumerate(GORSEL):
        k=(i%4*256,i//4*256)
        if oran>4:                                                  # plaka: hücrede 256x54 şerit
            hh=54; im=f(2080,440).resize((256,hh),Image.LANCZOS); z=Image.new('RGB',(256,256),'#17181A'); z.paste(im,(0,101)); r=(0,101,256,hh)
        else:
            w=int(1200*math.sqrt(oran)); z=f(w,int(w/oran)).resize((256,256),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.2,50,2)); r=(0,0,256,256)
        A.paste(z,k); e=1.2; x,y,w,h=k[0]+r[0]+e,k[1]+r[1]+(e if oran<4 else .4),r[2]-2*e,r[3]-2*(e if oran<4 else .4)
        J.append(dict(ad=ad,u=round(x/1024,5),v=round(1-(y+h)/1024,5),w=round(w/1024,5),h=round(h/1024,5),oran=round(oran,3),satir=i//4,sutun=i%4))
    A.save(os.path.join(KOK,'Assets/Textures/resim_atlas.png'),optimize=True)
    os.makedirs(os.path.join(KOK,'Assets/Resources/Data'),exist_ok=True)
    json.dump(dict(doku='resim_atlas',boyut=1024,hucreler=J),open(os.path.join(KOK,'Assets/Resources/Data/atlas.json'),'w'),ensure_ascii=False,indent=1)

# ===================================================================== esnaf tabelaları
import numpy as np
FD='/root/almanci_kaynak/font/'                                       # OFL yazı tipleri; yoksa DejaVu
def fnt(ad,b): p=FD+ad+'.ttf'; return ImageFont.truetype(p if os.path.exists(p) else SANS,max(5,int(b)))
def hx(c): c=c.lstrip('#'); return tuple(int(c[i:i+2],16) for i in (0,2,4))
def ton(c,k): return tuple(int(max(0,min(255,v*k))) for v in (hx(c) if isinstance(c,str) else c))
RNG=np.random.default_rng(5)
def gurultu(w,h,b,okt=3):
    o=np.zeros((h,w)); g=1; t=0
    for i in range(okt): n=RNG.random((max(2,int(h/b*2**i)+1),max(2,int(w/b*2**i)+1))); o+=g*np.asarray(Image.fromarray((n*255).astype('u1')).resize((w,h),3))/255.; t+=g; g*=.5
    return o/t
def carp(im,m): return Image.fromarray(np.clip(np.asarray(im.convert('RGB')).astype(float)*(m[...,None] if m.ndim==2 else m),0,255).astype('u1'))
ZEMIN=dict(yesil_koyu='#1f4a36',yesil='#2f6a48',mavi='#174a8c',lacivert='#1b2c58',kirmizi='#b01c1c',bordo='#6a1424',krem='#ecdfc0',sari='#f0b81c',beyaz='#f1eee4',siyah='#191716',kahve='#5a3823',turuncu='#d8641c',turkuaz='#1f7f86',mor='#5a2c66',pembe='#d2587e')
# ad -> biçim: b: boyama türü, f: yazı tipi, i: simge, alt: alt/yan satır, y: yazı rengi, v: vurgu rengi
OZEL={
 'FISTIKLI KIRAATHANESİ':dict(b='elle',f='Lobster-Regular',t='Fıstıklı Kıraathanesi',i='cay',alt='1961’den beri · Okey, tavla, sohbet',y='#f6e6b8',v='#c8412a'),
 'KOMİSYONSUZ DÖVİZ*':dict(b='isikli',f='Anton-Regular',i='euro',alt='*komisyon kurun içindedir',y='#ffe14a',v='#ffffff'),
 'SON KURUŞ KUYUMCULUK':dict(b='kabartma',f='YesevaOne-Regular',i='yuzuk',alt='BURMA · ÇEYREK · ALYANS',y='#e8bd52',v='#fff0b8'),
 'MAKAS NURİ ERKEK BERBERİ':dict(b='elle',f='Anton-Regular',i='makas',alt='Saç 200 · Sakal 100 · Dedikodu bedava',y='#a81c1c',v='#1c3f86'),
 'BİZİM BAKKAL':dict(b='vinil',f='AlfaSlabOne-Regular',i='ekmek',alt='Veresiye doldu! · Tel: 555 19 61',y='#ffffff',v='#ffd22e'),
 'DOYMADAN KALKMA LOKANTASI':dict(b='vinil',f='Lobster-Regular',t='Doymadan Kalkma Lokantası',i='catal',alt='EV YEMEKLERİ · PAKET SERVİS 555 40 40',y='#ffe9b0',v='#f0a01c'),
 'KESİN DÖNÜŞ EMLAK':dict(b='vinil',f='Anton-Regular',i='ev',alt='SATILIK · KİRALIK · 0555 034 19 78',y='#1b1b1b',v='#b81c1c'),
 'OTEL MİSAFİRPERVER':dict(b='kabartma',f='YesevaOne-Regular',t='Otel Misafirperver',i=None,alt='',y='#e2c274',v='#fff2c8'),
 'PIRIL OTO YIKAMA':dict(b='vinil',f='AlfaSlabOne-Regular',i='araba',alt='İÇ-DIŞ · MOTOR · HALI YIKANIR · 555 71 71',y='#ffffff',v='#ffd22e'),
 'ŞATAFAT DÜĞÜN SALONU':dict(b='isikli',f='Pacifico-Regular',t='Şatafat Düğün Salonu',i='kalp',alt='NİŞAN · KINA · SÜNNET · 1200 KİŞİLİK · OTOPARK',y='#ffe07a',v='#ff7ab0'),
 'DÖNMEZ APARTMANI':dict(b='vinil',f='Anton-Regular',i='ev',alt='HALİÇ MANZARALI · SON 11 DAİRE',y='#17324e',v='#b81c1c'),
 'FISTIKLI İSKELESİ':dict(b='emaye',f='YesevaOne-Regular',i='capa',alt='',y='#f4f0e2',v='#f4f0e2'),
 'FISTIKLI TAKSİ':dict(b='vinil',f='Anton-Regular',i=None,alt='555 34 34',y='#141414',v='#141414'),
 'ÇAY VAR • ÇAY BİTMEZ':dict(b='elle',f='KaushanScript-Regular',t='Çay var · çay bitmez',i='cay',alt='',y='#fbe9b4',v='#e05a2c'),
 'MARTI ÇAY BAHÇESİ':dict(b='elle',f='Lobster-Regular',t='Martı Çay Bahçesi',i='cay',alt='aileye mahsustur · semaver bulunur',y='#fff3cf',v='#ffd22e'),
 'HUZUR APARTMANI':dict(b='kabartma',f='YesevaOne-Regular',i=None,alt='NO: 14',y='#7a5a1c',v='#c8a04a'),
 'GİŞE':dict(b='emaye',f='BebasNeue-Regular',i=None,alt='',y='#f4f0e2',v='#f4f0e2'),'BERBER':dict(b='isikli',f='AlfaSlabOne-Regular',i=None,alt='',y='#ffffff',v='#ffffff'),'OTEL':dict(b='kabartma',f='YesevaOne-Regular',i=None,alt='',y='#e2c274',v='#fff2c8'),'DÖVİZ':dict(b='isikli',f='Anton-Regular',i='euro',alt='',y='#a81c1c',v='#174a8c'),
 'YIKAMA-YAĞLAMA':dict(b='elle',f='AlfaSlabOne-Regular',i=None,alt='',y='#17406e',v='#b01c1c'),
 'TESLİM: 2017  2019  2023  YAKINDA':dict(b='teslim',f='Anton-Regular',i=None,alt='',y='#1b1b1b',v='#c41c1c'),
}
SIMGE=dict(ÇAY='cay',KAHVE='cay',KIRAAT='cay',SİMİT='simit',EKMEK='ekmek',FIRIN='ekmek',BAKKAL='ekmek',DÖNER='catal',LOKANTA='catal',ÇİĞKÖFTE='catal',KASAP='catal',TERZİ='makas',KUAFÖR='makas',BERBER='makas',BUTİ='makas',EMLAK='ev',APART='ev',YAPI='ev',NAKLİYAT='araba',TURİZM='araba',OTO='araba',ÇİÇEK='cicek',ECZANE='arti',BALIK='capa',İSKELE='capa',ALAMANYA='euro',BERLİN='euro',MÜNİH='euro',TELEFON='tel',İNTERNET='tel',ANAHTAR='anahtar',ÇEYİZ='kalp',GELİN='kalp',DÜĞÜN='kalp')
def bicim(yz,renk):
    k=yz.strip()
    if k in OZEL: return dict(t=k,**{**dict(),**{a:b for a,b in OZEL[k].items() if a!='t'}})|({'t':OZEL[k]['t']} if 't' in OZEL[k] else {})
    r=random.Random(sum((i+1)*ord(c) for i,c in enumerate(k))); koyu=sum(hx(ZEMIN.get(renk,'#b01c1c')))<380; b=r.choice(('elle','elle','vinil','vinil','isikli','kabartma' if koyu else 'elle')); el=b=='elle'
    f=r.choice(('Lobster-Regular','AlfaSlabOne-Regular','KaushanScript-Regular') if el else ('Anton-Regular','AlfaSlabOne-Regular','Righteous-Regular','Anton-Regular') if b!='kabartma' else ('YesevaOne-Regular',)); t=k
    if f[:3] in('Lob','Kau') : t=' '.join(baslik(w) for w in k.split())
    si=next((v for a,v in SIMGE.items() if a in k.upper()),None); alt=r.choice(('Tel: 555 %02d %02d'%(r.randrange(10,99),r.randrange(10,99)),'%d’den beri'%r.randrange(1954,1998),'0555 %03d %02d %02d'%(r.randrange(100,999),r.randrange(10,99),r.randrange(10,99)),'TOPTAN · PERAKENDE','Şubemiz yoktur',''))
    y=('#ffffff' if renk in('turuncu','pembe') else r.choice(('#ffffff','#ffe14a','#fbe9b4'))) if koyu or renk in('turuncu','pembe') else r.choice(('#a81c1c','#174a8c','#1b1b1b')); return dict(t=t,b=b,f=f,i=si,alt=alt,y=y,v='#ffd22e' if koyu else '#b81c1c')
def baslik(w): 
    k=w[1:].replace('I','ı').replace('İ','i').lower(); return w[:1]+k
def simge(d,ad,x,y,r,c,v):
    """tek renk çizim: elle boyanmış/kesim folyo simgeler"""
    L=lambda *p,w=.12,c_=c:d.line([(x+a*r,y+b*r) for a,b in p],fill=c_,width=max(2,int(r*w)),joint='curve'); P=lambda *p,c_=c:d.polygon([(x+a*r,y+b*r) for a,b in p],fill=c_); E=lambda a,b,e,g,c_=c,**k:d.ellipse((x+(a-e)*r,y+(b-g)*r,x+(a+e)*r,y+(b+g)*r),**({'fill':c_}|k))
    if ad=='cay': P((-.42,-.6),(.42,-.6),(.24,-.05),(.40,.5),(-.40,.5),(-.24,-.05)); P((-.36,-.38),(.36,-.38),(.2,-.03),(.33,.42),(-.33,.42),(-.2,-.03),c_=v); E(0,.62,.72,.13); [L((a,-.72),(a+.08,-.82),(a-.04,-.92),(a+.05,-1.02),w=.07) for a in (-.18,.12)]
    elif ad=='makas': L((-.55,-.85),(.42,.35),w=.16); L((.55,-.85),(-.42,.35),w=.16); [E(a,.6,.28,.28,fill=None,outline=c,width=max(2,int(r*.14))) for a in (-.5,.5)]; E(0,-.17,.07,.07,c_=v)
    elif ad=='yuzuk': E(0,.3,.55,.55,fill=None,outline=c,width=max(2,int(r*.15))); P((-.36,-.62),(.36,-.62),(.5,-.42),(0,.0),(-.5,-.42),c_=v)
    elif ad=='euro': E(0,0,.85,.85,fill=c); yazi_(d,(x,y),'€',r*1.5,v,'AlfaSlabOne-Regular')
    elif ad=='ekmek': E(0,.1,.92,.42); [L((a-.12,-.12),(a+.12,.28),w=.09,c_=v) for a in (-.5,-.12,.26,.6)]
    elif ad=='simit': E(0,0,.7,.7,fill=None,outline=c,width=int(r*.36)); [E(.7*math.cos(a)*.75,.7*math.sin(a)*.75,.05,.05,c_=v) for a in np.arange(0,6.2,.5)]
    elif ad=='catal': L((-.4,-.85),(-.4,.85),w=.14); [L((-.4+a,-.85),(-.4+a,-.35),w=.08) for a in (-.2,0,.2)]; L((-.6,-.35),(-.2,-.35),w=.14); P((.28,-.88),(.55,-.55),(.55,.05),(.4,.05),(.4,.85),(.25,.85))
    elif ad=='ev': P((-.9,-.05),(0,-.85),(.9,-.05)); P((-.65,-.05),(.65,-.05),(.65,.8),(-.65,.8)); P((-.18,.25),(.18,.25),(.18,.8),(-.18,.8),c_=v); P((.38,-.75),(.58,-.75),(.58,-.3),(.38,-.5))
    elif ad=='araba': P((-1,.1),(-.75,-.05),(-.45,-.45),(.35,-.45),(.7,-.05),(1,.08),(1,.42),(-1,.42)); P((-.6,-.05),(-.38,-.34),(-.05,-.34),(-.05,-.05),c_=v); P((.03,-.34),(.3,-.34),(.52,-.05),(.03,-.05),c_=v); [E(a,.42,.22,.22) or E(a,.42,.1,.1,c_=v) for a in (-.55,.55)]
    elif ad=='kalp': [E(a,-.22,.36,.36) for a in (-.32,.32)]; P((-.66,-.08),(.66,-.08),(0,.75))
    elif ad=='capa': E(0,-.7,.17,.17,fill=None,outline=c,width=max(2,int(r*.12))); L((0,-.52),(0,.75),w=.15); L((-.4,-.3),(.4,-.3),w=.14); d.arc((x-r*.75,y-r*.65,x+r*.75,y+r*.8),20,160,fill=c,width=max(2,int(r*.16)))
    elif ad=='arti': P((-.25,-.8),(.25,-.8),(.25,-.25),(.8,-.25),(.8,.25),(.25,.25),(.25,.8),(-.25,.8),(-.25,.25),(-.8,.25),(-.8,-.25),(-.25,-.25))
    elif ad=='cicek': [E(.42*math.cos(a),.42*math.sin(a)-.1,.3,.3) for a in np.arange(0,6.2,1.047)]; E(0,-.1,.2,.2,c_=v)
    elif ad=='tel': d.rounded_rectangle((x-r*.42,y-r*.85,x+r*.42,y+r*.85),r*.12,fill=c); d.rectangle((x-r*.32,y-r*.65,x+r*.32,y+r*.5),fill=v)
    elif ad=='anahtar': E(-.5,0,.36,.36,fill=None,outline=c,width=int(r*.18)); L((-.15,0),(.95,0),w=.17); L((.65,0),(.65,.3),w=.15); L((.88,0),(.88,.24),w=.15)
def buyuk(t): return t.replace('i','İ').replace('ı','I').upper()
def yazi_(d,xy,t,b,renk,f,en=None,capa='mm',**k):
    if f[:5]=='Bebas': t=buyuk(t)
    F=fnt(f,b)
    while en and F.getlength(t)>en and b>6: b*=.95; F=fnt(f,b)
    d.text(xy,t,font=F,fill=renk if isinstance(renk,tuple) else hx(renk),anchor=capa,**k); return F
def sigdir(t,f,en,boy):
    """yazıyı kutuya sığdıran punto"""
    b=boy
    for _ in range(80):
        F=fnt(f,b); k=F.getbbox(t,anchor='ls')
        if k[2]-k[0]<=en and k[3]-k[1]<=boy: return F,k
        b*=.96
    return F,k
def ciz(yz,g,h,renk,W,H):
    """tek tabela; W,H çizim boyutu (süper örneklenmiş)"""
    s=bicim(yz,renk); z=ZEMIN.get(renk,'#%s'%('b01c1c')); r=random.Random(len(yz)*13+int(g*10)); o=W/H; b=s['b']; e=max(3,int(H*.05)); t=s['t']
    # zemin
    im=Image.new('RGB',(W,H),hx(z)); m=.90+.2*gurultu(W,H,H*1.2)
    if b=='elle': m*=.95+.1*np.repeat(RNG.random((H//3+1,1)),3,0)[:H]; 
    if b=='vinil': m*=np.linspace(1.12,.82,H)[:,None]
    if b=='isikli':                                                # arkadan aydınlatma: flüoresan tüplerin bandı, ek yerleri
        y=np.linspace(-1,1,H)[:,None]; m=(1.14-.30*np.abs(y)**2)*(.97+.05*gurultu(W,H,H*2)); 
    im=carp(im,m); d=ImageDraw.Draw(im)
    if b=='isikli': [d.line((x,0,x,H),fill=ton(z,.8),width=2) for x in np.arange(W/round(max(1,g/1.8)),W-5,W/round(max(1,g/1.8)))]
    if b=='kabartma':                                              # koyu ahşap/granit damar
        n=gurultu(W,H,H*.5,4)*.5+.5*np.asarray(Image.fromarray((RNG.random((H,max(2,W//60)))*255).astype('u1')).resize((W,H),3))/255.; im=carp(im,.72+.5*n); d=ImageDraw.Draw(im)
    # kenar
    y_,v=s['y'],s['v']
    if b in('elle',): d.rectangle((e,e,W-e,H-e),outline=hx(y_),width=max(2,e//2)); q=int(e*2.4); [d.pieslice((x-q,y-q,x+q,y+q),0,360,fill=hx(z),outline=hx(y_),width=max(2,e//2)) for x in (e,W-e) for y in (e,H-e)]; d.rectangle((0,0,W,e-1),fill=ton(z,.95)); d.rectangle((0,H-e+1,W,H),fill=ton(z,.9)); d.rectangle((0,0,e-1,H),fill=ton(z,.95)); d.rectangle((W-e+1,0,W,H),fill=ton(z,.9))
    if b=='emaye': d.rounded_rectangle((e,e,W-e,H-e),H*.12,outline=hx(y_),width=max(3,e))
    if b=='kabartma': d.rectangle((e*.7,e*.7,W-e*.7,H-e*.7),outline=hx(y_),width=max(2,e//2))
    if b=='vinil': 
        c=hx(v); d.polygon([(0,H),(0,H*.90),(W,H*.95),(W,H)],fill=c); d.polygon([(0,H*.90),(0,H*.875),(W,H*.935),(W,H*.95)],fill=(245,240,226))
    if b=='teslim':
        yazi_(d,(W*.13,H*.5),'TESLİM:',H*.62,'#1b1b1b',s['f'],en=W*.2)
        for i,(a,k) in enumerate((('2017',1),('2019',1),('2023',1),('YAKINDA',0))): x=W*(.33+.155*i+(.05 if i==3 else 0)); yazi_(d,(x,H*.5),a,H*(.6 if k else .66),'#3a3a3a' if k else '#c41c1c',s['f'] if k else 'KaushanScript-Regular',en=W*(.13 if k else .24)); k and [d.line((x-W*.07,H*(.5+q),x+W*.07,H*(.42+q)),fill=(190,24,24),width=int(H*.06)) for q in (.02,.12)]
        return bitir_(im,b,z,r,H)
    # yerleşim: simge(ler) + yazı + alt satır (altta) ya da yan kutu (çok uzun tabelada)
    pay=e*2.2; x0,x1=pay,W-pay; alt=s['alt']; yan=alt and o>8.5; ust=pay*.8; al=H-pay*.8-(H*.06 if b=='vinil' else 0)
    if s['i'] and o>2.2:
        R_=(al-ust)*.42; X=x0+R_*1.15; simge(d,s['i'],X+R_*.05,(ust+al)/2+R_*.06,R_,ton(z,.45),ton(z,.45)) if b!='isikli' else None; simge(d,s['i'],X,(ust+al)/2,R_,hx(y_),hx(v) if s['i']!='euro' or y_!='#ffe14a' else hx(z)); x0+=R_*2.5
        if o>6 and not yan and b!='isikli': simge(d,s['i'],W-X,(ust+al)/2,R_,hx(y_),hx(v)); x1-=R_*2.5
    if yan:
        q=alt.split(' · '); n=min(3,len(q)) if len(q)>1 else 1; w_=W*.19
        if n==1 and len(alt)>14: k=alt.split(); L=[]; [L.append(p) if not L or len(L[-1])+len(p)>15 else L.__setitem__(-1,L[-1]+' '+p) for p in k]; q=L; n=min(3,len(L))
        if len(q)>3: q=[' · '.join(q[:2]),*q[2:3],' · '.join(q[3:])]; n=3
        x1-=w_+H*.16; bx=(x1+H*.16,ust+e*.4,W-pay,al-e*.2); cc=hx(v) if b in('vinil','isikli') else None
        if cc: d.rounded_rectangle(bx,H*.07,fill=cc)
        tc='#1b1b1b' if cc and sum(cc)>420 else '#ffffff'; tc=tc if cc else y_; n=len(q); [yazi_(d,((bx[0]+bx[2])/2,bx[1]+(bx[3]-bx[1])*(i+.5)/n),a,(bx[3]-bx[1])/n*.86,tc,'BebasNeue-Regular',en=(bx[2]-bx[0])*.9) for i,a in enumerate(q)]
    elif alt:
        k=.24 if o>3 else .2; yazi_(d,((x0+x1)/2,al-(al-ust)*k*.42),alt,(al-ust)*k*1.02,v if b!='vinil' else y_,'BebasNeue-Regular' if b!='elle' else 'KaushanScript-Regular',en=(x1-x0)*.94); al-=(al-ust)*k*1.12
    F_,k=sigdir(t,s['f'],(x1-x0)*.985,(al-ust)*.98); X=(x0+x1)/2-(k[0]+k[2])/2; Y=(ust+al)/2-(k[1]+k[3])/2; w=max(2,int(H*.022))
    T=lambda dx,dy,c,**q:d.text((X+dx,Y+dy),t,font=F_,fill=c,anchor='ls',**q)
    if b in('elle',):                                              # tabelacı işi: kalın blok gölge + ince ışık
        n=max(3,int(H*.055)); koy=ton(z,.35) if sum(hx(z))<420 else ton(z,.55); [T(i,i,koy) for i in range(n,0,-1)]; T(0,0,hx(y_)); 
        if sum(hx(z))<420: q=Image.new('L',im.size,0); ImageDraw.Draw(q).text((X,Y),t,font=F_,fill=255,anchor='ls'); g_=np.asarray(q)/255.*np.linspace(0,1,H)[:,None]**2*.35; a=np.asarray(im).astype(float); im=Image.fromarray(np.clip(a*(1-g_[...,None])+np.array(hx(v))*g_[...,None],0,255).astype('u1')); d=ImageDraw.Draw(im)
    elif b=='vinil': 
        dis='#ffffff' if sum(hx(y_))<380 else ('#161616' if sum(hx(z))>300 or v=='#ffd22e' else '#2a0a08'); T(w*1.6,w*2.0,ton(z,.3),stroke_width=w,stroke_fill=ton(z,.3)); T(0,0,hx(y_),stroke_width=w,stroke_fill=hx(dis))
    elif b=='isikli':
        q=Image.new('L',im.size,0); ImageDraw.Draw(q).text((X,Y),t,font=F_,fill=255,anchor='ls'); g_=np.asarray(q.filter(ImageFilter.GaussianBlur(H*.07)))/255.*.6; a=np.asarray(im).astype(float); im=Image.fromarray(np.clip(a+(np.array(hx(y_))-a)*g_[...,None]*.7,0,255).astype('u1')) if sum(hx(z))<420 else im; d=ImageDraw.Draw(im); d.text((X,Y),t,font=F_,fill=hx(y_),anchor='ls',stroke_width=max(1,w//2),stroke_fill=ton(z,.55))
    elif b=='kabartma': 
        n=max(3,int(H*.05)); q=Image.new('L',im.size,0); ImageDraw.Draw(q).text((X+n*1.3,Y+n*1.6),t,font=F_,fill=190,anchor='ls'); im.paste((8,6,4),(0,0),q.filter(ImageFilter.GaussianBlur(n*.7))); d=ImageDraw.Draw(im); [T(i*.5,i*.6,ton(y_,.45)) for i in range(n,0,-1)]; T(-1.5,-1.5,hx(v)); T(0,0,hx(y_))
    else: T(0,0,hx(y_))
    return bitir_(im,b,z,r,H)
def bitir_(im,b,z,r,H):
    """yıpranma: akıntı, güneş solması, kabuk atma, vida, kenar gölgesi"""
    W=im.width; a=np.asarray(im).astype(float); n=gurultu(W,H,H*.7,4); k={'elle':.30,'vinil':.14,'isikli':.10,'kabartma':.12,'emaye':.16,'teslim':.25}[b]; s=np.asarray(Image.fromarray((RNG.random((1,max(3,int(W/H*9))))**4*255).astype('u1')).resize((W,1),3))/255.*np.linspace(1,.2,H)[:,None]
    m=np.clip((n-.5)*1.8,0,1)*k+s*k*.8; a=a*(1-m[...,None])+np.array([70,58,44])*m[...,None]; sol={'elle':.10,'vinil':.08}.get(b,.03); a=a*(1-sol)+np.array([214,206,188])*sol
    if b in('elle','teslim','emaye'):
        q=gurultu(W,H,H*.22,4); y=np.minimum(np.arange(H),np.arange(H)[::-1])[:,None]/H; x=np.minimum(np.arange(W),np.arange(W)[::-1])[None]/H; ke=np.exp(-np.minimum(x,y)*14)*.17; p=np.clip((q*.8+ke*1.35-.70)*30,0,1); a=a*(1-p[...,None])+np.array([112,70,42] if b!='elle' else [150,136,112])*(.7+.6*n)[...,None]*p[...,None]
    im=Image.fromarray(np.clip(a,0,255).astype('u1')); d=ImageDraw.Draw(im); q=H*.022
    if b!='isikli': [ (d.ellipse((x-q,y-q,x+q,y+q),fill=(90,84,74)),d.arc((x-q,y-q,x+q,y+q),180,320,fill=(200,194,180),width=2)) for x in (H*.06,W-H*.06) for y in (H*.06,H-H*.06)]
    y=np.minimum(np.arange(H),np.arange(H)[::-1])[:,None]; x=np.minimum(np.arange(W),np.arange(W)[::-1])[None]; return carp(im,1-.38*np.exp(-np.minimum(x,y)/(H*.045)))
def tabelalar():
    v=os.path.join(KOK,'Assets/Resources/Data/yerlesim.json'); oz=os.path.join(KOK,'Tools/harita/ozel.json'); OJ=json.load(open(oz)) if os.path.exists(oz) else {}
    asil=json.load(open(v))['tabelalar'] if os.path.exists(v) else []; ek=[(ad,t) for ad,b in OJ.items() for t in b['tabelalar']]; adlar={t['yazi'] for t in asil}; L=asil+[t for _,t in ek if t['yazi'] not in adlar]; S=2048; P=3
    U={}                                                            # aynı yazı+oran+renk tek bölge
    an=lambda t:(t['yazi'],round(math.log(t['g']/t['h'])/.26),t['renk'])     # en-boyu yakın olanlar (±%13) aynı bölgeyi paylaşır
    for t in L: k=an(t); U[k]=max(U.get(k,(0,0)),(t['g'],t['h']))
    def yerles(ppm):
        D=sorted(((k,min(S-2*P,int(g*ppm*q)),max(14,int(h*ppm*q))) for k,(g,h) in U.items() for q in [min(1.35,max(.8,(1.1/h)**.35))*(1.3 if k[0] in OZEL and g<9 else 1)]),key=lambda a:(-a[2],-a[1])); raf=[]; yer={}; y=0
        for k,w,h in D:
            for r in raf:
                if r[2]+w+2*P<=S: yer[k]=(r[2]+P,r[0]+P,w,h); r[2]+=w+2*P; break
            else:
                if y+h+2*P>S: return None
                raf.append([y,h,w+2*P]); yer[k]=(P,y+P,w,h); y+=h+2*P
        return yer
    ppm=420
    while not (Y:=yerles(ppm)): ppm*=.96
    A=Image.new('RGB',(S,S),(60,58,54))
    for (yz,o,renk),(x,y,w,h) in Y.items():
        g,hh=U[(yz,o,renk)]; q=2 if h>150 else 3; im=ciz(yz,g,hh,renk,w*q,h*q).resize((w,h),Image.LANCZOS); A.paste(Image.fromarray(np.pad(np.asarray(im),((P,P),(P,P),(0,0)),mode='edge')),(x-P,y-P))
    A.save(os.path.join(KOK,'Assets/Textures/tabela_atlas.png'),optimize=True); yk={k[0]:k for k in U}; an_=an; an=lambda t:an_(t) if an_(t) in Y else yk[t['yazi']]; f=lambda t:[(Y[an(t)][0]+.5)/S,1-(Y[an(t)][1]+Y[an(t)][3]-.5)/S,(Y[an(t)][2]-1)/S,(Y[an(t)][3]-1)/S]
    json.dump(dict(tabelalar=[dict(zip('xygh',(round(q,5) for q in f(t)))) for t in (asil or [t for _,t in ek])]),open(os.path.join(KOK,'Assets/Resources/Data/tabela_uv.json'),'w'),indent=0)
    oz_={}; [oz_.setdefault(ad,[]).append(f(t)) for ad,t in ek]; os.makedirs('/root/almanci_kaynak/ozl_blend',exist_ok=True); json.dump(oz_,open('/root/almanci_kaynak/ozl_blend/tabela_onizleme.json','w'))
    print(len(asil) or len(ek),'tabela,',len(U),'bölge, %.0f px/m'%ppm,'girdi:','yerlesim.json' if asil else 'ozel.json')
if __name__=='__main__':
    import sys
    if 'resim' in sys.argv: yap(); print(len(GORSEL),'görsel')
    else: tabelalar()
