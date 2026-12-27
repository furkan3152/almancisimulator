"""Dokulu iç mekânlar + sınır sahnesi. Önce: python3 Tools/blender/mekan_doku.py
/root/almanci_kaynak/bl.sh -b --factory-startup -P Tools/blender/mekanlar.py -- [ad ...] [--hizli] [--fbx]
Nesneler: Govde (zemin+duvar), Esya, DuvarOn (kamera tarafı, oyunda gizli), Tavan (oyunda gizli), Lamba, kendi pivotunda Pervane, Sarkac, DiskoTopu, Bariyer_n.
Oda önü (kamera) Blender -Y = Unity +Z. Noktalar ic_noktalar.json'dan OKUNUR; dosya değiştirilmez.
İstisna: ic_kadir. Onun noktaları burada (_kadir_nokta) durur, aynı dosyaya yalnız kendi satırları yazılır."""
import sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mekan_cekirdek import *
import mekan_cekirdek as C
def rnd(a,b): return G.uniform(a,b)
# ================================================================ ortak eşya
def sandalye(x,y,rz,mat='koyu',otur='hasir',z=0):
    """Kahvehane sandalyesi: tornalı bacak, hasır oturak, kavisli arkalık. Oturak .45 m."""
    with yer(x,y,z,rz):
        kutu(0,.0,.405,.42,.41,.03,mat,alt=True); yastik(0,0,.436,.39,.38,.036,otur,us=.12,k=2,kes=('alt',))
        for s in (-1,1):
            boru([(s*.185,-.18,0),(s*.178,-.17,.2),(s*.172,-.165,.41)],[.015,.021,.018],mat,6); boru([(s*.18,.225,0),(s*.172,.185,.41),(s*.168,.205,.62),(s*.165,.262,.92)],[.016,.021,.019,.015],mat,6,True)
            boru([(s*.178,-.17,.17),(s*.176,.2,.17)],.01,mat,4)
        boru([(-.17,-.17,.26),(.17,-.17,.26)],.01,mat,4)
        for z0,z1,o in ((.76,.9,.0),(.56,.62,-.032)):
            yuzey(lambda u,v:((u-.5)*.35,.222+o+.03*sin(pi*u)+.045*(z0+(z1-z0)*v-.56),z0+(z1-z0)*v+.018*sin(pi*u)*(z1>.8)),4,1,mat); yuzey(lambda u,v:((.5-u)*.35,.240+o+.03*sin(pi*u)+.045*(z0+(z1-z0)*v-.56),z0+(z1-z0)*v+.018*sin(pi*u)*(z1>.8)),4,1,mat)
        for i in (-1,0,1): boru([(i*.075,.232,.6),(i*.075,.262,.78)],.008,mat,4)
def bardak(x,y,z,s=1.15,dolu=True):
    with yer(x,y,z,rnd(0,90),s):
        torna(0,0,0,[(.034,0),(.052,.01),(0,.006)],'porselen',9,kapak='tabak'); torna(0,0,.007,[(.018,0),(.024,.016),(.017,.042),(.021,.06),(.026,.082),(0,.074)],'cay' if dolu else 'porselen',8,ger=True)
        boru([(.03,-.01,.012),(.05,.02,.016)],.003,'krom',3)
def caydanlik(x,y,z,s=1,rz=0,m='krom',ust=True):
    with yer(x,y,z,rz,s):
        torna(0,0,0,[(.1,0),(.13,.03),(.135,.09),(.1,.165),(.0,.17)],m,12); boru([(.11,0,.06),(.17,0,.1),(.205,0,.175)],[.024,.017,.011],m,6); boru([(-.12,0,.13),(-.185,0,.14),(-.19,0,.05),(-.12,0,.04)],.012,'siyah',5)
        if ust: torna(0,0,.168,[(.072,0),(.092,.035),(.085,.08),(.03,.115),(.012,.12),(.02,.145),(0,.155)],m if m!='krom' else 'porselen',12); boru([(.075,0,.21),(.12,0,.24),(.15,0,.29)],[.017,.012,.009],m if m!='krom' else 'porselen',5); boru([(-.08,0,.25),(-.135,0,.26),(-.135,0,.2),(-.085,0,.19)],.009,'siyah',5)
def saksi(x,y,z=0,s=1,kap='kiremit',tur='kaucuk'):
    with yer(x,y,z,rnd(0,360),s):
        torna(0,0,0,[(.1,0),(.145,.22),(.165,.22),(.165,.265),(.14,.265),(0,.245)],[kap]*4+['toprak'],12)
        if tur=='kaucuk':
            boru([(0,0,.24),(.02,0,.7),(-.01,.02,1.15)],[.014,.011,.005],'kabuk',5)
            for i in range(15): a=i*137.5; h=.36+.058*i; yaprak('kes:yap_genis',.03*cos(R(a)),.03*sin(R(a)),h,.15,.36-.008*i,a,-62+i*3.4)
        else: [yaprak('kes:demet',0,0,.22,.46,.46,60*i,0) for i in range(3)]
def cicek(x,y,z,s=1,kap='porselen'):
    """Vazoda plastik çiçek."""
    with yer(x,y,z,rnd(0,360),s): torna(0,0,0,[(.045,0),(.075,.06),(.035,.16),(.05,.2),(0,.17)],kap,9,ger=True); [yaprak('kes:demet',0,0,.13,.36,.36,60*i,0) for i in range(3)]
def kapi(x,h=2.05,w=.95,m='krem_boya',kasa='koyu',camli=True,kol=1):
    for s in (-1,1): kutu(x+s*(w/2+.05),-.05,0,.1,.1,h+.1,kasa)
    kutu(x,-.05,h,w,.1,.1,kasa,alt=True); kutu(x,-.025,.02,w,.04,h-.02,m,tane=2)
    if camli: dik(x,-.05,h*.72,w*.62,h*.42,'cam_koyu'); [kutu(x+a,-.05,h*.5,.035,.03,h*.44,m,alt=True) for a in(-w*.33,0,w*.33)]; [kutu(x,-.05,q*h,w*.69,.03,.04,m,alt=True) for q in(.5,.93)]
    else: kutu(x,-.055,h*.54,w*.66,.03,h*.36,m,.012,alt=True,tane=2)
    kutu(x,-.055,h*.1,w*.66,.03,h*.32,m,.012,alt=True,tane=2); kutu(x+kol*w*.41,-.05,.95,.035,.01,.17,'pirinc',alt=True); boru([(x+kol*w*.41,-.05,1.05),(x+kol*w*.41,-.1,1.05),(x+kol*w*.28,-.1,1.05)],.011,'pirinc',6,True)
def pencere(x,z,w,h,m='beyaz_boya',bol=2,dis=.012,mermer=True):
    n=max(1,round(w/1.1)); [dik(x-w/2+w*(i+.5)/n,-dis,z+h/2,w/n,h,'cam_dis') for i in range(n)]; e=.075
    for s in (-1,1): kutu(x+s*(w/2+e/2),-.035,z-e,e,.07,h+2*e,m,tane=2)
    for q in (z-e,z+h): kutu(x,-.035,q,w,.07,e,m,alt=True)
    for i in range(1,bol): kutu(x-w/2+w*i/bol,-.035,z,.055,.05,h,m,tane=2)
    kutu(x,-.035,z+h*.68,w,.045,.045,m,alt=True)
    if mermer: kutu(x,-.1,z-e-.035,w+.26,.22,.035,'mermer',alt=True)
def palto(x,y,z,m,boy=1.0,en=.4,rz=0):
    """Askıda sallanan palto/ceket: omuz düşüşü, kol, yaka. z: yaka üstü, arkası y düzleminde."""
    with yer(x,y,z,rz):
        H=[(0,.05,.05),(-.03,.09,.07),(-.09,en*.5,.09),(-.45*boy,en*.44,.11),(-boy,en*.56,.13)]
        g=lambda u,v:(lambda k,t:[H[k][i]+(H[k+1][i]-H[k][i])*t for i in range(3)])(*(lambda q:(min(3,int(q)),q-min(3,int(q))))((1-v)*4))
        yuzey(lambda u,v:(lambda h:(-h[1]*cos(pi*u),-h[2]*sin(pi*u)**.6-.008*sin(u*22)*(1-v),h[0]))(g(u,v)),10,4,m)
        for s in (-1,1):
            boru([(s*en*.42,-.05,-.1),(s*en*.6,-.07,-.36),(s*en*.6,-.09,-.62)],[.055,.052,.045],m,7); yuzey(lambda u,v:(s*(.012+.075*(u if s>0 else 1-u)*(.35+.65*v)),-.075-.012*sin(pi*u)-.02*(1-v),-.36+.35*v),2,2,'siyah' if m!='siyah' else 'gri',True)
        [kure(.02,-.128,-.42-.13*i,.012,'koyu',6,3) for i in range(3)]
def nazarlik(x,y,z,r=.08): yuvarlak('nazar',x,y,z,r,n=14,kal=.02,yan='lacivert'); boru([(x,y-.01,z+r),(x,y,z+r+.12)],.004,'pirinc',3)
def tup(x,y,z,L=1.25,rz=0,H=3.2):
    """Zincirle sarkan çift tüplü floresan."""
    with yer(x,y,z,rz):
        kutu(0,0,0,L,.2,.05,'beyaz_boya',alt=True)
        for s in (-1,1): kutu(0,s*.055,-.035,L*.95,.036,.036,'isik:floresan',alt=True,on='isik:floresan'); boru([(s*L*.4,0,.05),(s*L*.4,0,H-z)],.004,'demir',3)
def kolon(prof,m,yerler,n=8,**k): [torna(x,y,z,prof,m,n,**k) for x,y,z in yerler]
# ================================================================ KAHVEHANE
def masa_cuha(x,y,rz=0,tip=0):
    with yer(x,y,0,rz):
        kutu(0,0,.705,.94,.94,.045,'orta',.012,alt=True); duz(0,0,.7515,.82,.82,'cuha',nu=3,nv=3)
        for a in (-1,1):
            for b in (-1,1): boru([(a*.4,b*.4,0),(a*.395,b*.395,.4),(a*.385,b*.385,.71)],[.02,.027,.032],'koyu',6)
        for r in range(4):
            with yer(rz=90*r): kutu(0,-.39,.61,.72,.024,.1,'koyu',alt=True)
        z=.7525
        if tip==1:
            for r in range(4):
                with yer(*[(0,-.3),(.3,0),(0,.3),(-.3,0)][r],z,90*r+rnd(-5,5)): istaka()
            for i,(a,b,c) in enumerate(((-.07,.02,4),(-.025,.03,2),(.02,.02,5),(.066,.012,3),(.0,-.07,1))): kutu(a,b,z,.034,.024,.012*c,'keten',rz=rnd(-6,6))
            for a,b in ((-.36,-.34),(.37,-.33),(.34,.37)): bardak(a,b,z)
            kutu(-.36,.36,z,.1,.06,.022,'kirmizi',rz=30); torna(-.24,.4,z,[(.05,0),(.055,.03),(.045,.03),(0,.012)],'krom',10)
        if tip==2:
            for a,b,r in ((-.06,.03,14),(.07,-.05,-32)): duz(a,b,z+.001+.001*(r>0),.24,.088,'oda:kagit',r)
            duz(-.02,-.3,z+.001,.22,.085,'oda:kagit',4); duz(.31,.0,z+.001,.2,.08,'oda:kagit',84); duz(-.31,.03,z+.001,.2,.08,'oda:kagit',-96); kutu(.12,.16,z,.062,.09,.018,'kirmizi',rz=20)
            for a,b,d in ((-.33,-.27,1),(.33,.27,0),(.18,.36,1),(-.3,.34,1)): bardak(a,b,z,dolu=d)
        if tip==3:
            kutu(0,0,z,.58,.46,.035,'koyu',.006); duz(0,0,z+.0365,.56,.44,'oda:tavla'); bardak(-.38,.2,z); bardak(.38,-.22,z); torna(.38,.24,z,[(.05,0),(.055,.03),(.045,.03),(0,.012)],'krom',10)
        if tip==4: duz(-.02,0,z+.002,.4,.54,'oda:gazete',14); bardak(-.33,.2,z,dolu=False); boru([(.24,-.1,z+.012),(.3,.06,z+.012)],.008,'lacivert',4,True)
def istaka(w=.37):
    h=w*.4; a=w/2; yeni(); yuz([(-a,-.045,.012),(a,-.045,.012),(a,.04,h),(-a,.04,h)],'oda:istaka',[(0,0),(1,0),(1,1),(0,1)]); yeni()
    for q in ([(-a,-.045,0),(a,-.045,0),(a,-.045,.012),(-a,-.045,.012)],[(a,.055,0),(-a,.055,0),(-a,.04,h),(a,.04,h)],[(a,-.045,0),(a,.055,0),(a,.04,h),(a,-.045,.012)],[(-a,.055,0),(-a,-.045,0),(-a,-.045,.012),(-a,.04,h)]): yf(q,'koyu')
def ic_kahvehane():
    X,Y,H=4.5,3.5,3.2; oda(X,Y,H)
    for y in ('arka','sag','sol'):
        with duvarda(y,X,Y) as L: kutu(0,-.025,1.13,2*L,.05,.06,'orta',alt=True); kutu(0,-.012,0,2*L,.024,.13,'koyu')
    nes('DuvarOn')
    with duvarda('on',X,Y): pencere(-2.2,1.15,2.8,1.3,'orta',4); pencere(2.2,1.15,2.8,1.3,'orta',4)
    nes('Lamba'); [tup(x,y,2.86,1.25,0,H) for x,y in ((-2.35,-1.4),(-2.35,1.35),(2.2,1.35),(2.2,-1.4))]; boru([(0,0,H),(0,0,2.92)],.016,'demir',6); torna(0,0,2.78,[(0,0),(.08,.015),(.1,.06),(.06,.13),(0,.14)],'pirinc',12)
    nes('Pervane',(0,0,2.86))
    for i in range(4):
        with yer(0,0,2.85,90*i+20): kutu(.44,0,-.01,.6,.15,.016,'orta',alt=True); kutu(.13,0,-.008,.14,.05,.012,'pirinc',alt=True)
    nes('Esya')
    with duvarda('sol',X,Y):
        kapi(-2.2,2.15,1.0,'krem_boya'); pencere(.35,1.3,2.3,1.2,'orta',3); nazarlik(-2.2,-.04,2.38,.085)
        for s in (-1,1): yuzey(lambda u,v:(.35+s*(1.28-.42*u),-.1-.025*sin(u*20),1.22+1.42*v),8,1,'keten',True)          # kısa perde
        boru([(-1.05,-.11,2.65),(1.75,-.11,2.65)],.012,'pirinc',6,True)
        kutu(-3.05,-.03,1.62,.72,.04,.12,'koyu',alt=True)                                                         # askı: palto, kasket
        for i,(m,u) in enumerate((('lacivert',.7),('deri',.8))): boru([(-3.22+.32*i,-.04,1.68),(-3.22+.32*i,-.1,1.7)],.009,'pirinc',4); palto(-3.22+.34*i,-.02,1.7,m,1.0+.1*i,.3)
        torna(-2.76,-.13,1.66,[(.13,0),(.12,.05),(.06,.075),(0,.08)],'gri',10)
        levha('oda:kurucu',2.35,0,1.95); levha('oda:sigara',-1.45,0,1.62,kal=.012,yan='beyaz_boya')
    duz(-X+.62,-2.2,.012,.85,1.1,'deri')
    # ---- çay ocağı: tezgâh, semaver takımı, fayans
    kutu(-2.65,2.0,0,2.7,.6,.98,'yesil_boya',tane=2); [kutu(-3.7+i*.525,1.69,.14,.46,.03,.76,'yesil_boya',.012,alt=True,tane=2) for i in range(5)]; kutu(-2.65,1.98,.98,2.84,.74,.05,'mermer',.012,alt=True); kutu(-2.65,1.69,0,2.7,.03,.1,'koyu')
    kutu(-1.45,2.72,0,.3,1.45,.98,'yesil_boya',tane=2); kutu(-1.45,2.7,.98,.42,1.5,.05,'mermer',.012,alt=True)
    kutu(-2.95,3.2,0,2.6,.56,.9,'orta',tane=2); kutu(-2.95,3.2,.9,2.7,.6,.04,'krom',alt=True)
    for i in range(5): dik(-4.2+i*.6,3.488,1.24,.6,.6,'fayans' if i!=2 else 'cini')
    kutu(-2.94,3.484,1.545,3.1,.02,.03,'kiremit')
    kutu(-3.35,3.2,.94,1.0,.44,.4,'pirinc',.03,tane=0); kutu(-3.35,2.97,1.0,.84,.02,.13,'krom',alt=True); torna(-3.35,3.2,1.34,[(.2,0),(.2,.03),(.09,.05),(.075,.32),(.1,.34),(0,.36)],'pirinc',12)
    for i in range(3): x=-3.65+i*.3; boru([(x,2.98,1.2),(x,2.9,1.2),(x,2.89,1.13)],.013,'pirinc',6,True); kutu(x,2.92,1.215,.05,.02,.04,'kirmizi')
    caydanlik(-3.66,3.2,1.34,1.15,-20); caydanlik(-3.04,3.2,1.34,1.15,15); yuvarlak('isik:ampul',-3.0,2.975,1.27,.03,n=8,kal=.01,yan='siyah')
    kutu(-2.2,3.2,.935,.7,.42,.012,'gri',.0); boru([(-2.2,3.4,.94),(-2.2,3.4,1.28),(-2.2,3.32,1.34),(-2.2,3.2,1.28)],.015,'krom',6)
    for i in range(6): torna(-2.42+.085*i,3.12+.11*(i%2),.945,[(.022,0),(.017,.04),(.026,.085),(0,.06)],'porselen',7)
    for z in (1.98,2.32):
        kutu(-2.75,3.36,z,2.6,.24,.03,'koyu',alt=True)
        for x in (-3.9,-2.75,-1.6): kutu(x,3.42,z-.14,.03,.1,.14,'demir')
        dik(-2.75,3.236,z-.045,2.6,.12,'kes:dantel_uzun')
    for i in range(8): torna(-3.92+.115*i,3.34,2.01,[(.026,0),(.018,.045),(.03,.1),(0,.07)],'porselen',7)
    for i,(k,g) in enumerate((('cay1',.17),('cay1',.17),('cay2',.17),('kahve',.16),('oralet',.16))): kutu(-2.86+.21*i,3.34,2.01,g,.11,g*1.33,'krem_boya',on='oda:'+k,rz=rnd(-7,7))
    for i,(k,m) in enumerate((('cay2','yesil_boya'),('cay1','kirmizi'),('cay1','kirmizi'),('kahve','deri'),('kahve','deri'),('oralet','sari'))): kutu(-3.86+.24*i,3.34,2.35,.18,.13,.24,m,on='oda:'+k,rz=rnd(-6,6))
    torna(-2.15,3.34,2.35,[(.1,0),(.13,.06),(.1,.13),(.05,.2),(.06,.22),(0,.23)],'pirinc',12); torna(-1.8,3.34,2.35,[(.08,0),(.08,.2),(0,.2)],'emaye',10)
    kutu(-1.63,1.98,1.03,.36,.3,.14,'bej',.02); kutu(-1.63,2.04,1.17,.3,.14,.11,'gri',.015); dik(-1.63,1.965,1.225,.22,.07,'isik:ekran'); kutu(-1.63,1.86,1.165,.24,.1,.018,'siyah')
    torna(-2.5,1.95,1.03,[(.2,0),(.235,.022),(.225,.022),(.21,.008),(0,.008)],'krom',18); [bardak(-2.5+.135*cos(a),1.95+.135*sin(a),1.04) for a in [i*2*pi/6 for i in range(6)]]
    torna(-3.25,1.92,1.03,[(.06,0),(.1,.05),(.1,.09),(.09,.075),(0,.07)],'porselen',12); [kutu(-3.25+a,1.92+b,1.1,.032,.032,.024,'beyaz_boya',rz=40*a) for a,b in ((-.03,0),(.03,.02),(0,-.035),(.01,.04))]; torna(-3.62,1.95,1.03,[(.06,0),(.06,.14),(.05,.16),(0,.16)],'cam_koyu',10)
    # ---- arka duvar panosu
    with duvarda('arka',X,Y): levha('oda:tarife',-.72,0,1.92); levha('oda:takvim',.06,0,1.98,kal=.014,yan='beyaz_boya'); levha('oda:fikstur',1.03,0,1.93); levha('oda:veresiye',.06,0,1.4,kal=.012,yan='demir'); yuvarlak('oda:saat',1.03,0,2.62,.19,n=20,kal=.05); levha('oda:hatira',3.1,0,1.62,.7)
    with duvarda('arka',X,Y):                                                                           # ikinci askı: palto, kasketler, tespih
        kutu(1.98,-.02,1.72,.62,.04,.1,'koyu',alt=True)
        for i,(m,sp) in enumerate((('gri','k'),('lacivert','p'),('sac','k'))):
            x=1.72+.26*i; boru([(x,-.04,1.77),(x,-.1,1.79)],.008,'pirinc',4)
            if sp=='k': torna(x,-.1,1.75,[(.12,0),(.125,.035),(.08,.065),(0,.07)],m,10,sy=.8); kutu(x,-.21,1.745,.13,.06,.01,m)
            else: palto(x,-.03,1.79,m,.95,.38); boru([(x+.12,-.06,1.77),(x+.13,-.07,1.5),(x+.11,-.07,1.77)],.007,'s_meyve',4)
    with yer(3.72,2.85,2.18,-38):                                                                       # tüplü televizyon, köşe rafı
        kutu(0,.12,-.06,1.0,.66,.04,'koyu',alt=True); boru([(-.4,.4,-.06),(-.4,.62,-.36)],.016,'demir',5); boru([(.4,.4,-.06),(.4,.62,-.36)],.016,'demir',5)
        kutu(0,.0,-.02,.96,.34,.74,'siyah',.03,alt=True); kutu(0,.3,.06,.7,.3,.56,'siyah',.06,alt=True); dik(-.05,-.175,.38,.78,.54,'isik:mac'); [kutu(.41,-.172,.2+.07*i,.05,.01,.03,'gri') for i in range(4)]; dantel(0,.0,.722,.62,.62,(.478,.165),0)
        for s in (-1,1): boru([(.03*s,.1,.74),(.28*s,.14,1.08)],.005,'krom',4)
    # ---- soba
    with yer(2.55,2.5,0):
        kutu(0,0,0,1.05,1.0,.02,'sac'); [boru([(a*.2,b*.17,.02),(a*.17,b*.14,.17)],[.028,.02],'demir',5) for a in(-1,1) for b in(-1,1)]
        torna(0,0,.15,[(.2,0),(.27,.04),(.27,.1),(.25,.13),(.25,.55),(.29,.58),(.29,.61),(0,.62)],['emaye','deri','pirinc','deri','deri','pirinc','demir'],16)
        kutu(0,-.245,.32,.21,.05,.21,'demir',.015,alt=True); dik(0,-.272,.425,.14,.12,'isik:ates'); kutu(0,-.25,.185,.17,.05,.07,'demir',alt=True); boru([(-.05,-.285,.22),(.05,-.285,.22)],.008,'pirinc',5)
        boru([(0,.14,.76),(0,.14,2.3),(0,.2,2.45),(0,.34,2.5),(0,1.0,2.5)],.062,'sac',10); torna(0,.14,1.5,[(.07,0),(.07,.05)],'demir',10); caydanlik(-.02,-.1,.77,.85,200,'emaye')
        torna(.52,-.1,0,[(.11,0),(.15,.28),(.13,.26),(0,.2)],['sac','sac','demir'],10); [boru([(-.66,.1*i-.16,.05+.075*k+.02),(-.3,.1*i-.14+.02*k,.05+.075*k+.02)],.043-.004*(i%2),'kabuk',6,True) for i,k in ((0,0),(1,0),(2,0),(3,0),(.5,1),(1.6,1),(2.5,1),(1,2))]
    # ---- sağ duvar: ıstaka rafı
    with duvarda('sag',X,Y):
        for z in (1.32,1.62,1.92): kutu(.35,-.13,z-.03,1.5,.26,.03,'orta',alt=True)
        for a in (-.42,1.12): kutu(a,-.13,1.22,.035,.26,1.0,'koyu')
        for z in (1.325,1.625):
            for i in range(3):
                with yer(-.13+.47*i,-.13,z,rnd(-4,4)): istaka(.4)
        for i,m in enumerate(('koyu','orta','cila')): kutu(-.12,-.13,1.922+.062*i,.52,.22,.058,m,.006,rz=2*i-2)
        for i,m in enumerate(('kirmizi','yesil_boya','lacivert')): kutu(.42+.19*i,-.13,1.922,.15,.17,.1,m,rz=rnd(-6,6))
        levha('oda:halic',-1.35,0,1.95,.95)
        with yer(2.1,-.2,0): kutu(0,0,0,.8,.36,.8,'cila',tane=2); [kutu(a,-.185,.08,.36,.02,.66,'cila',.01,alt=True,tane=2) for a in(-.19,.19)]; kutu(0,0,.8,.86,.4,.03,'koyu'); cicek(-.2,0,.83,1.1); kutu(.15,0,.83,.36,.2,.22,'orta',.02); dik(.09,-.103,.94,.17,.15,'kitap'); [kutu(.28,-.105,.89+.06*k,.04,.012,.04,'pirinc') for k in (0,1)]   # radyo
    # ---- masalar
    def grup(x,y,rz,tip,bos=(),otur=()):
        masa_cuha(x,y,rz,tip)
        for a in bos: k=R(rz+a[0]); d=a[1]; sandalye(x+d*sin(k),y-d*cos(k),rz+a[0]+180+a[2])
        for o in otur: X_,Y_,_,q=N(o); sandalye(X_,Y_,q)
    grup(-.55,-.75,0,1,((-6,1.02,15),),('npc_1','npc_2','oyuncu_otur')); grup(2.35,-.35,14,3,((180,.82,12),(0,.95,-22)),('npc_3','npc_4')); grup(.72,1.45,-8,2,((0,.8,9),(180,.76,-8)),('npc_5','npc_6')); grup(-3.05,-.15,6,4,((0,.76,8),(90,.8,-10),(180,.95,24)))
    saksi(4.05,-2.9,0,1.1); saksi(4.1,.55,0,.8,'emaye'); torna(-4.15,-3.0,0,[(.13,0),(.16,.5),(.13,.5),(0,.06)],'demir',10); boru([(-4.15,-3.0,.05),(-4.08,-3.1,.85)],.018,'deri',5,True)
    return dict(oturan=('npc_1','npc_2','npc_3','npc_4','npc_5','npc_6','oyuncu_otur'),lamba=[((x,y,2.78),(.62,.58,.48),.4) for x,y in ((-2.35,-1.4),(-2.35,1.35),(2.2,1.35),(2.2,-1.4))]+[((2.55,2.1,.45),(.35,.14,.05),.05)])
# ================================================================ HALA
def lale(x,y,m='cila',h=.7,rk=1):
    """Klasik oymalı masa bacağı."""
    torna(x,y,0,[(.02*rk,0),(.034*rk,.04),(.022*rk,.1),(.03*rk,h*.45),(.042*rk,h*.62),(.026*rk,h*.7),(.04*rk,h*.78),(.04*rk,h)],m,8)
def klasik_sandalye(x,y,rz):
    with yer(x,y,0,rz):
        for s in (-1,1): boru([(s*.19,-.19,0),(s*.185,-.185,.2),(s*.19,-.18,.39)],[.014,.02,.028],'cila',6); boru([(s*.19,.23,0),(s*.18,.19,.4),(s*.185,.22,.7),(s*.17,.285,1.02)],[.018,.024,.022,.018],'cila',6,True)
        kutu(0,0,.35,.44,.43,.06,'cila',.01,alt=True); yastik(0,-.01,.415,.43,.42,.09,'kadife',us=.25,sis=.12,kes=('alt',)); yastik(0,.225,.76,.31,.06,.36,'kapitone',rx=-9,us=.25,sis=.1,k=2)
        yuzey(lambda u,v:((u-.5)*.38,.262+.03*v,.96+.05*v+.07*sin(pi*u)*(v+.3)),6,1,'cila'); yuzey(lambda u,v:((.5-u)*.38,.29+.03*v,.96+.05*v+.07*sin(pi*u)*(v+.3)),6,1,'cila')
def koltuk(x,y,rz,w=.92,kum='cicekli',n=1):
    """Oymalı ahşaplı koltuk/kanepe. w toplam en, n minder sayısı. Minder üstü .45."""
    with yer(x,y,0,rz):
        a=w/2; [torna(p*(a-.08),q*.3,0,[(.02,0),(.045,.05),(.03,.12)],'cila',7) for p in(-1,1) for q in(-1,1)]
        kutu(0,0,.11,w-.08,.76,.16,'cila',.015,alt=True); yuzey(lambda u,v:((u-.5)*(w-.1),-.385,.12-.05*sin(pi*u*max(1,n))**2*(1-v)+.1*v),6*n,1,'cila')
        g=(w-.3)/n
        for i in range(n): u=-a+.15+g*(i+.5); yastik(u,-.06,.36,g*.99,.66,.2,kum,us=.2,sis=.1,kes=('alt','arka')); yastik(u,.27,.68,g*.99,.2,.62,kum,rx=-11,us=.26,sis=.15,kes=('alt',))
        for s in (-1,1):
            yastik(s*(a-.085),-.03,.46,.15,.76,.3,kum,us=.28,kes=('alt',)); boru([(s*(a-.085),-.4,.12),(s*(a-.085),-.42,.45),(s*(a-.085),-.36,.63),(s*(a-.085),.0,.65),(s*(a-.085),.3,.74)],[.03,.034,.03,.024,.02],'cila',6,True)
        yuzey(lambda u,v:((u-.5)*(w-.12),.33-.02*v,.98+.05*v+.09*sin(pi*u)**.7),8*n if n<3 else 16,1,'cila'); yuzey(lambda u,v:((.5-u)*(w-.12),.40-.02*v,.6+.43*v+.09*sin(pi*u)**.7*v),8,1,'cila'); yuzey(lambda u,v:((u-.5)*(w-.12),.31+.08*v,1.03+.09*sin(pi*u)**.7),8,1,'cila')
        for i in range(n): dantel(-a+.15+g*(i+.5),.19,1.0,g*.62,.4,(g,.09)); 
def ic_hala():
    X,Y,H=3.75,3.0,2.8; oda(X,Y,H)
    for y in ('arka','sag','sol'):
        with duvarda(y,X,Y) as L: kutu(0,-.012,0,2*L,.024,.12,'beyaz_boya'); kutu(0,-.05,2.72,2*L,.1,.08,'beyaz_boya',.03,alt=True)
    nes('DuvarOn')
    with duvarda('on',X,Y): levha('oda:halic',0,0,1.7)
    nes('Lamba')
    with yer(.35,-.35,2.12):                                                            # avize
        torna(0,0,.6,[(.03,0),(.1,.03),(.11,.08)],'pirinc',12); boru([(0,0,.12),(0,0,.62)],.01,'pirinc',5); torna(0,0,-.1,[(0,0),(.05,.03),(.03,.09),(.07,.15),(.03,.24),(0,.26)],'pirinc',10)
        for i in range(6):
            a=i*pi/3; c,s=cos(a),sin(a); boru([(.04*c,.04*s,.02),(.16*c,.16*s,-.07),(.28*c,.28*s,-.04),(.31*c,.31*s,.04)],.01,'pirinc',5); torna(.31*c,.31*s,.04,[(.05,0),(.055,.01),(.02,.012)],'pirinc',8); torna(.31*c,.31*s,.05,[(.03,0),(.066,.05),(.078,.11),(0,.09)],'isik:ampul',9,ger=True); boru([(.16*c,.16*s,-.07),(.16*c,.16*s,-.14)],[.012,.002],'krom',4)
    nes('Esya'); W0=[]
    duz(-1.75,.35,.012,2.7,1.8,'oda:hali_1',nu=10,nv=7); duz(1.45,-.8,.018,3.0,2.0,'oda:hali_2',nu=12,nv=8); duz(-2.35,-1.75,.016,1.35,.9,'oda:hali_1',94,nu=4,nv=3)
    for x,y,w,rz in ((-1.75,.35,2.7,0),(1.45,-.8,3.0,0)):
        d=1.8 if w<2.8 else 2.
        for s in (-1,1):
            with yer(x+s*w/2,y,.012,90*s): duz(0,-.05,0,d,.1,'kes:puskul')
    # ---- vitrin
    with yer(1.75,2.74,0):
        B=2.1; kutu(0,0,0,B,.44,.08,'koyu'); kutu(0,0,.08,B,.46,.74,'cila',tane=2); kutu(0,-.01,.82,B+.06,.52,.045,'koyu',.012,alt=True)
        for i in range(4): x=-.785+.523*i; kutu(x,-.235,.13,.47,.025,.64,'cila',.012,alt=True,tane=2); kutu(x,-.252,.21,.33,.02,.48,'cila',.01,alt=True,tane=2); kure(x+(.19 if i%2==0 else -.19),-.262,.46,.018,'pirinc',8,4)
        dik(0,.17,1.46,B-.04,1.2,'keten',nu=4,nv=3)
        for a in (-1.02,-.35,.35,1.02): kutu(a,.0,.865,.055,.34,1.2,'cila',.008,tane=2)
        for z in (1.23,1.6): kutu(0,.03,z,B,.28,.02,'krom',alt=True)
        kutu(0,.0,2.06,B+.1,.44,.06,'koyu',.015,alt=True); yuzey(lambda u,v:((u-.5)*B,-.19,2.12+.17*v*sin(pi*u)**.8+.01),12,1,'cila'); yuzey(lambda u,v:((u-.5)*B,-.19+.05*v,2.13+.17*sin(pi*u)**.8),12,1,'cila')
        dik(-.003,-.1,1.06,.6,.36,'kitap'); kutu(0,.03,.866,.6,.24,.01,'koyu')
        for s in (-1,1):                                                                                # porselen takımı
            for i in range(4): x=s*.7-.225+.15*i; torna(x,-.03,1.25,[(.03,0),(.055,.012),(.022,.014),(.042,.07),(0,.055)],'porselen',9,ger=True)
            for i in range(2):
                with yer(s*.7-.15+.3*i,.1,1.25,rx=78): torna(0,0,.0,[(.05,-.02),(.125,0),(0,-.004)],'porselen',14,kapak='tabak')
            for i in range(5): x=s*.7-.24+.12*i; torna(x,.0,1.62,[(.028,0),(.007,.012),(.007,.07),(.034,.1),(.03,.17),(0,.13)],'porselen' if i%2 else 'krom',7)
        for x in (-.9,-.62): torna(x,0,.87,[(.05,0),(.09,.07),(.095,.13),(.06,.18),(.02,.2),(.02,.22),(0,.23)],'porselen',12,ger=True)
        torna(-.76,-.04,.87,[(.04,0),(.02,.03),(.06,.06),(.07,.09),(0,.075)],'porselen',9,ger=True); torna(.58,0,.87,[(.05,0),(.025,.03),(.13,.12),(.14,.15),(0,.13)],'krom',12); torna(.86,0,.87,[(.05,0),(.085,.08),(.04,.2),(.06,.26),(0,.24)],'lacivert',10)
        levha('oda:orhan',0,-.02,1.42,.24,rx=-7); 
        with yer(.0,.02,1.62): dik(0,-.03,.12,.17,.22,'oda:enişte',rx=-7)
        dantel(.0,-.02,2.3,.5,.4); cicek(.0,-.0,2.3,.8,'varak'); kutu(-.66,.03,2.12,.52,.3,.15,'karton',rz=4); kutu(.68,.02,2.12,.5,.3,.18,'deri',.02,rz=-5); [kutu(.68+a,-.13,2.13,.03,.015,.15,'pirinc') for a in(-.14,.14)]
    # ---- duvar halısı, çerçeveler, saat
    with duvarda('arka',X,Y):
        levha('oda:hali_duvar',-2.1,0,1.72,1.62,kal=.014,yan='kadife'); boru([(-2.98,-.02,2.27),(-1.22,-.02,2.27)],.012,'pirinc',6,True); levha('oda:halime',-.82,0,1.95,.4); levha('oda:enişte',-.3,0,1.93,.4); nazarlik(-.56,0,1.52,.06)
        with yer(.38,0,1.55):                                                                           # sarkaçlı duvar saati
            kutu(0,-.09,-.35,.34,.17,.85,'cila',.012,alt=True,tane=2); yuvarlak('oda:saat',0,-.176,.3,.14,n=18,kal=.012,yan='pirinc'); dik(0,-.177,-.09,.2,.42,'cam_koyu'); yuzey(lambda u,v:((u-.5)*.4,-.19,.5+.14*v*sin(pi*u)),8,1,'cila'); kutu(0,-.09,-.4,.38,.2,.05,'koyu',alt=True)
            with nesne('Sarkac',T[-1]@V((0,-.19,.12))): boru([(0,-.19,.12),(0,-.19,-.14)],.005,'pirinc',4); yuvarlak('pirinc',0,-.187,-.18,.05,n=12,kal=.012,yan='pirinc')
    # ---- çekyat (sol arka), kapitone yastıklar
    with yer(-2.1,2.4,0):
        kutu(0,.02,.05,2.1,.8,.16,'koyu',.01); kutu(0,-.40,.08,2.0,.03,.14,'cila',alt=True)
        for a in (-1,1):
            yastik(a*.5,-.06,.33,1.0,.78,.24,'cicekli',us=.16,sis=.08,kes=('alt','arka')); yastik(a*.5,.3,.68,1.0,.24,.58,'cicekli',rx=-10,us=.2,sis=.12,kes=('alt',)); yastik(a*1.1,-.02,.38,.2,.84,.46,'cicekli',us=.25,kes=('alt',)); kutu(a*1.1,-.445,.08,.17,.03,.42,'cila',.01,alt=True)
        for a,m,q in ((-.78,'kapitone',16),(-.36,'altin_saten',-12),(.78,'kapitone',-14)): yastik(a,.04,.63,.4,.15,.38,m,q,rx=-20,us=.3,sis=.4)
        dantel(.06,.27,.985,.74,.6,(.7,.1)); yastik(.32,-.22,.475,.5,.34,.05,'potikare',12,us=.2,sis=.2)                        # katlı battaniye
    # ---- TV ünitesi (sol duvar)
    with duvarda('sol',X,Y):
        with yer(.55,-.3,0):
            kutu(0,0,.08,1.4,.48,.42,'cila',.012,tane=0); kutu(0,0,0,1.3,.4,.08,'koyu'); [kutu(a,-.245,.13,.42,.02,.32,'cila',.012,alt=True) for a in(-.46,.46)]; dik(0,-.243,.29,.44,.32,'siyah'); kutu(0,-.2,.2,.36,.1,.07,'siyah',alt=True); [kure(a,-.262,.29,.016,'pirinc',7,4) for a in(-.29,.29)]
            dantel(0,.02,.503,1.2,.46,(.66,.235),mat='kes:dantel_uzun'); kutu(0,.0,.51,.96,.36,.7,'koyu',.02,alt=True); kutu(0,.24,.58,.7,.2,.52,'siyah',.04,alt=True); dik(-.07,-.186,.87,.74,.54,'isik:mac'); kutu(.37,-.183,.56,.13,.01,.6,'siyah'); [kutu(.37,-.19,1.03-.1*i,.05,.02,.05,'krom') for i in range(2)]
            dantel(0,.0,1.213,.86,.8,(.484,.182)); [boru([(.03*s,.08,1.22),(.3*s,.12,1.6)],.005,'krom',4) for s in(-1,1)]; torna(0,.08,1.215,[(.07,0),(.05,.03),(0,.035)],'siyah',10); cicek(-.33,-.02,1.22,.55); kutu(.3,-.05,1.22,.12,.05,.16,'varak',rz=-12); dik(.305,-.077,1.3,.09,.12,'oda:orhan',-12)
        kapi(-1.75,2.05,.92,'beyaz_boya','beyaz_boya',True); nazarlik(-1.75,-.06,2.28,.07); levha('oda:takvim',-.72,0,1.6,kal=.012,yan='beyaz_boya')
        for i,m in enumerate(('deri','lacivert')): boru([(-2.75+.2*i,0,1.75),(-2.75+.2*i,-.07,1.77)],.008,'pirinc',4); i==0 and palto(-2.75,-.03,1.76,m,1.02,.36)
        kutu(-2.65,-.02,1.7,.5,.03,.1,'cila',alt=True)
    for i,(x,y,m,r) in enumerate(((-3.3,-2.5,'siyah',4),(-3.3,-2.72,'deri',-3))):
        for s in (-.055,.055): yastik(x,y+s,.045,.26,.085,.085,m,r,us=.4,k=2)
    for s,q in ((-.08,5),(.08,-12)): kutu(-2.9,-1.45+s,0,.25,.09,.02,'lacivert',.004,q); yastik(-2.96,-1.45+s,.04,.12,.1,.05,'kapitone',q,us=.3,k=2)
    with yer(-3.2,1.62,0,72):                                                                          # gurbetçi valizi
        kutu(0,0,.03,.66,.26,.46,'deri',.03,tane=0); [kutu(a,0,.02,.04,.275,.483,'koyu',.004) for a in(-.19,.19)]; boru([(-.08,0,.485),(-.075,0,.54),(.075,0,.54),(.08,0,.485)],.013,'siyah',5); [kutu(a,-.14,.36,.05,.02,.06,'pirinc') for a in(-.19,.19)]
    # ---- sağ duvar: pencere, tül + perde, kalorifer
    with duvarda('sag',X,Y):
        pencere(.35,.95,1.7,1.35,'beyaz_boya',2); boru([(-1.05,-.2,2.5),(1.75,-.2,2.5)],.018,'pirinc',8,True); [kure(q,-.2,2.5,.035,'pirinc',8,5) for q in(-1.05,1.75)]
        for k in range(3): yuzey(lambda u,v:(-.62+.65*(k+u),-.115-.022*sin(u*2*pi*4),.86+1.62*v),12,1,'kes:tul',True)
        for s in (-1,1):
            f=lambda u,v:(.35+s*(1.36-.62*u*(1-.62*sin(pi*min(1,max(0,(v-.05)/.95)))**2*(1 if v<.95 else 0))),-.21-.035*sin(u*2*pi*5),.1+2.38*v); g=f if s<0 else (lambda u,v:f(1-u,v)); yuzey(g,20,8,'perde_gul',True); kutu(.35+s*1.2,-.23,1.24,.34,.1,.05,'altin_saten',.01,alt=True)
        yuzey(lambda u,v:(-1.05+2.8*u,-.25-.02*sin(u*2*pi*14),2.5-(.2+.1*abs(sin(u*pi*4)))*(1-v)),28,1,'perde_gul')                     # farbela
        for i in range(12): kutu(-.24+.107*i,-.1,.14,.085,.12,.58,'beyaz_boya',.018,alt=True)
        kutu(.35,-.12,.76,1.4,.26,.03,'mermer',alt=True)
        for x,k in ((-.12,'porselen'),(.35,'kiremit'),(.82,'emaye')): torna(x,-.12,.79,[(.055,0),(.08,.11),(.085,.12),(0,.11)],[k,k,'toprak'],10); [yaprak('kes:sarmasik' if x>.5 else 'kes:demet',x,-.12,.86,.26,.24,90*i+20) for i in range(2)]
    # ---- ayaklı dikiş makinesi (sağ ön), örtüsü ve kumaşıyla
    with duvarda('sag',X,Y), yer(2.15,-.32,0):
        kutu(0,0,.72,.95,.46,.04,'cila',.01,alt=True); [kutu(s*.33,-.02,.6,.24,.4,.12,'koyu',.008,alt=True) or kure(s*.33,-.235,.66,.014,'pirinc',7,4) for s in(-1,1)]
        for s in (-1,1): boru([(s*.4,-.19,0),(s*.34,-.02,.32),(s*.4,-.17,.6)],.016,'siyah',5); boru([(s*.4,.19,0),(s*.34,.0,.32),(s*.4,.17,.6)],.016,'siyah',5); boru([(s*.4,-.2,.015),(s*.4,.2,.015)],.018,'siyah',5,True)
        kutu(0,-.03,.1,.46,.3,.018,'demir',alt=True); boru([(-.4,.0,.32),(.4,0,.32)],.012,'siyah',5); yuvarlak('siyah',.3,-.03,.34,.15,n=16,kal=.02,yan='pirinc')
        kutu(0,.04,.76,.46,.17,.035,'siyah',.008); kutu(.17,.04,.79,.09,.1,.24,'siyah',.02); kutu(-.02,.04,.96,.4,.085,.09,'siyah',.02,alt=True); kutu(-.18,.04,.84,.075,.08,.16,'siyah',.012,alt=True); boru([(-.18,.04,.84),(-.18,.04,.79)],.006,'krom',5); dik(-.02,-.004,1.005,.24,.035,'pirinc')
        with yer(.225,.04,.96,90): torna(0,0,0,[(.02,0),(.02,.01)],'krom',6); yuvarlak('krom',0,-.012,0,.065,n=14,kal=.016,yan='krom')
        torna(.1,.04,1.05,[(.018,0),(.014,.008),(.014,.045),(.018,.053),(0,.053)],['kirmizi','kirmizi','kirmizi','acik'],8); yuzey(lambda u,v:(-.38+.34*u,-.02-.24*min(1,v*1.4)+.02*sin(u*9)*v,.773-max(0,v-.62)*.75),4,5,'cicekli',True)
    koltuk(-.12,2.38,-8,.95);
    saksi(-3.45,2.75,0,1.0,'emaye'); saksi(3.35,2.5,0,1.15)
    # ---- zigon sehpa
    with yer(-1.75,.62,0,4):
        for i,(w,h,x) in enumerate(((.62,.5,0),(.48,.43,.34),(.36,.36,.6))):
            kutu(x,-.02*i,h-.03,w,.4-.03*i,.03,'cila',.008,alt=True); kutu(x,-.02*i,h-.075,w-.08,.32-.03*i,.045,'koyu')
            for a in (-1,1):
                for b in (-1,1): boru([(x+a*(w/2-.03),b*(.16-.015*i)-.02*i,0),(x+a*(w/2-.055),b*(.145-.015*i)-.02*i,h*.55),(x+a*(w/2-.04),b*(.16-.015*i)-.02*i,h-.03)],[.01,.015,.019],'cila',5)
        dantel(0,0,.5,.5,.5,(.32,.21)); torna(0,0,.508,[(.05,0),(.03,.025),(.1,.07),(.105,.085),(0,.07)],'krom',14); [kure(.05*cos(i*1.3),.05*sin(i*1.3),.6,.026,('k_meyve','s_meyve','y_meyve','t_meyve','m_meyve')[i],6,4) for i in range(5)]
        torna(-.21,-.1,.508,[(.026,0),(.026,.12),(.012,.15),(.017,.16),(.017,.19),(0,.19)],['s_meyve']*3+['pirinc']*2,9); bardak(.52,-.02,.43); dantel(.6,-.04,.36,.3,.3)
    # ---- sofra
    tx,ty=1.45,-.75; tw,td=2.0,.92
    with yer(tx,ty,0):
        [lale(a*.86,b*.33) for a in(-1,1) for b in(-1,1)]; kutu(0,0,.7,tw,td,.035,'cila',.01,alt=True)
        P=lambda u,e:(lambda t:[(-tw/2-e+(tw+2*e)*min(1,t),-td/2-e),(tw/2+e,-td/2-e+(td+2*e)*(t-1)),(tw/2+e-(tw+2*e)*(t-2),td/2+e),(-tw/2-e,td/2+e-(td+2*e)*(t-3))][min(3,int(t))])(u*4)
        yuzey(lambda u,v:(*P(u,.014+(1-v)*(.03+.02*sin(u*2*pi*18))),.52+.222*v),64,2,'beyaz_ortu',tu=8); duz(0,0,.742,tw+.028,td+.028,'keten',nu=8,nv=4); dantel(0,0,.738,1.7,.62,mat='kes:dantel_uzun')
        z=.746
        torna(0,.0,z,[(.1,0),(.19,.022),(0,.016)],'porselen',18,kapak='sarma'); torna(-.44,.1,z,[(.17,0),(.2,.035),(0,.03)],'krom',18,kapak='salata'); torna(.44,.1,z,[(.08,0),(.15,.06),(.155,.07),(0,.05)],'porselen',16,kapak='salata')
        with yer(.74,-.14,z,8): torna(0,0,0,[(.1,0),(.15,.05),(.155,.055),(0,.03)],'hasir',14); [yastik(-.05+.05*i,.02*(i%2),.06,.045,.17,.07,'ekmek',18*i-20,us=.35,k=2) for i in range(3)]
        caydanlik(-.05,-.31,z,.75,30); torna(-.7,-.22,z,[(.045,0),(.05,.15),(.028,.19),(.028,.22),(0,.22)],['cay','porselen','porselen','beyaz_boya'],10); torna(.2,-.3,z,[(.03,0),(.035,.06),(.03,.075),(0,.08)],'krom',8)
        for a,b in ((-.56,.31),(0.02,.33),(.58,.31),(-.84,-.0),(.86,.13)):
            torna(a,b,z,[(.07,0),(.115,.014),(0,.01)],'porselen',16,kapak='tabak'); bardak(a+(.17 if abs(a)<.7 else 0),b-.02+(0 if abs(a)<.7 else -.18),z,1.1)
            if abs(a)<.7: boru([(a-.145,b-.08,z+.004),(a-.145,b+.08,z+.004)],.006,'krom',4,True)
    for o in ('oyuncu_otur','saban','nurten','emre'): x,y,_,q=N(o); klasik_sandalye(x,y,q)
    x,y,_,q=N('halime'); klasik_sandalye(x+.52,y+.14,q-24)                                     # hala ayakta: sandalyesi geriye çekik
    return dict(oturan=('oyuncu_otur','saban','nurten','emre'),lamba=[((.35,-.35,1.95),(1.0,.8,.56),.25),((-2.0,-.2,2.3),(.42,.34,.25),.5),((3.4,.3,1.7),(.34,.38,.42),.5)])
# ================================================================ DÜĞÜN SALONU
def giydirme_sandalye(x,y,rz):
    """Beyaz giydirme + kırmızı kurdele. Oturak .45 m."""
    with yer(x,y,0,rz):
        yeni(); q=lambda a,b,c,z:[(-a,-b,z),(0,-b*1.02,z),(a,-b,z),(a,(c-b)/2,z),(a,c,z),(0,c*1.03,z),(-a,c,z),(-a,(c-b)/2,z)]; h=[q(.255,.245,.26,0),q(.235,.23,.235,.2),q(.222,.218,.22,.43)]
        for i in range(2):
            for j in range(8): u0,u1=j/8,(j+1)/8; yuz([h[i][j],h[i][(j+1)%8],h[i+1][(j+1)%8],h[i+1][j]],'beyaz_ortu',[(u0,i/2),(u1,i/2),(u1,(i+1)/2),(u0,(i+1)/2)])
        yuzey(lambda u,v:((u-.5)*.444,-.218+.438*v,.43+.022*sin(pi*u)*sin(pi*v)),2,2,'keten')
        yuzey(lambda u,v:((u-.5)*(.43-.07*v*v),.155+.045*v,.44+.53*v),2,3,'beyaz_ortu'); yuzey(lambda u,v:((.5-u)*(.45-.07*v*v),.245+.035*v,.25+.72*v),2,3,'beyaz_ortu'); yuzey(lambda u,v:((u-.5)*.36,.2+.08*v,.97+.012*sin(pi*u)),2,1,'keten')
        for s in (-1,1): yuzey(lambda u,v:(s*(.215+.007*(1-v)-.035*v*v),(.155+.045*v+(.09-.01*v)*(u if s>0 else 1-u)),.44+.53*v),1,3,'keten')
        yuzey(lambda u,v:((.5-u)*.455,.258,.6+.11*v),2,1,'kurdele')
        for s in (-1,1): yuzey(lambda u,v:(s*.15*u,.268+.05*sin(pi*u),.655+(v-.5)*(.05+.13*u)*(1 if s<0 else 1)),3,1,'kurdele',True); yuzey(lambda u,v:(s*(.02+.07*(1-v))+(u-.5)*.06,.272,.36+.28*v),1,1,'kurdele',True)
def yuvarlak_masa(x,y,i):
    with yer(x,y,0,i*31):
        n=36; f=lambda a,v:(.725+(.10+.035*sin(a*9))*(1-v)**1.3)
        yuzey(lambda u,v:(f(u*2*pi,v)*cos(u*2*pi),f(u*2*pi,v)*sin(u*2*pi),.02+.73*v),n,2,'beyaz_ortu',tu=6); torna(0,0,.75,[(.735,0),(0,0)],'keten',24); dantel(0,0,.748,1.05,1.05,rz=20) if i%2 else torna(0,0,.752,[(.4,0),(0,.0)],'kadife',20)
        torna(0,0,.754,[(.07,0),(.022,.03),(.02,.2),(.07,.27),(.05,.28)],'varak',7); [yaprak('kes:demet',0,0,.98,.42,.40,60*k+10,0) for k in range(3)]
        for k in range(5):
            a=k*2*pi/5+.55; X,Y=.52*cos(a),.52*sin(a); torna(X,Y,.754,[(.07,0),(.115,.014),(0,.01)],'porselen',10,kapak='salata' if (k+i)%3==0 else 'tabak'); b=a+.3; torna(.47*cos(b),.47*sin(b),.754,[(.026,0),(.032,.12),(0,.1)],'cay' if k%2 else 't_meyve',6,ger=True)
        for a,m in ((1.9,'t_meyve'),(4.4,'cam_koyu')): torna(.27*cos(a),.27*sin(a),.754,[(.045,0),(.045,.2),(.016,.27),(.018,.31),(0,.31)],[m,m,m,'kirmizi'],7)
def balon(x,y,z,r,m): torna(x,y,z,[(0,-r*1.2),(.42*r,-r*.92),(.92*r,-r*.32),(.95*r,.36*r),(.55*r,r*.84),(0,r)],m,8)
def ic_dugun():
    X,Y,H=9.0,7.0,4.3; nes('Govde'); py=-.7
    duz(0,0,0,2*X,2*Y,'oda:hali',nu=18,nv=14,tu=9,tv=7)
    def duvar(L,P):
        n=round(2*L/1.7); w=2*L/n
        for i in range(n): dik(-L+w*(i+.5),0,H/2,w,H,'oda:panel_a' if (i*7)%3 else 'oda:panel_b',nu=2,nv=4)
        for i in range(n+1): x=-L+i*w; kutu(x,-.05,.22,.2,.1,3.5,'krem_boya',tane=2); kutu(x,-.07,0,.26,.14,.22,'mermer'); kutu(x,-.08,3.62,.3,.16,.12,'varak',alt=True)
        kutu(0,-.05,3.74,2*L,.12,.1,'varak',alt=True); yeni(); yf([(-L-.14,0,H),(L+.14,0,H),(L+.14,.14,H),(-L-.14,.14,H)],'krem_boya')
    for y in ('arka','sag','sol','on'):
        nes('DuvarOn' if y=='on' else 'Govde')
        with duvarda(y,X,Y) as L: duvar(L,0)
    nes('Tavan'); duz(0,0,0,.01,.01,'beyaz_boya'); yeni(); yf([(-X,-Y,H),(-X,Y,H),(X,Y,H),(X,-Y,H)],'beyaz_boya')
    nes('Lamba')
    for x,y in ((-5.4,-3.2),(5.4,-3.2),(-5.4,2.4),(5.4,2.4)):                                                 # kristal avize
        with yer(x,y,3.2): boru([(0,0,.2),(0,0,1.1)],.012,'pirinc',5); [torna(0,0,z,[(r*.8,0),(r,.05),(r*.96,.1)],'pirinc',14) or [torna(r*cos(a),r*sin(a),z+.08,[(.025,0),(.045,.05),(0,.12)],'isik:ampul',5,ger=True) for a in [k*2*pi/m for k in range(m)]] for r,z,m in ((.55,.0,8),(.32,.24,5))]; torna(0,0,-.28,[(0,0),(.16,.08),(.42,.28),(.53,.3)],'keten',12)
    boru([(0,-.6,H),(0,-.6,H-.42)],.012,'krom',5); [boru([(-8.8,y,3.6),(-4.4,y+.4,3.25),(0,-.6,3.95),(4.4,y+.4,3.25),(8.8,y,3.6)],.01,'siyah',3) for y in (-3.6,2.4)]
    for y in (-3.6,2.4):
        for k in range(1,22):
            t=k/22*4; i=min(3,int(t)); P=[(-8.8,y,3.6),(-4.4,y+.4,3.25),(0,-.6,3.95),(4.4,y+.4,3.25),(8.8,y,3.6)]; q=V(P[i]).lerp(V(P[i+1]),t-i); kure(q.x,q.y,q.z-.05,.04,'isik:'+('led_s','led_k','led_m','led_p')[k%4],5,3)
    nes('DiskoTopu',(0,-.6,H-.74)); kure(0,-.6,H-.74,.34,'isik:disko',18,12,ger=True)
    nes('Esya')
    # ---- pist
    kutu(0,py,0,6.7,5.5,.028,'varak'); duz(0,py,.034,6.4,5.2,'oda:parke',nu=8,nv=6,tu=4,tv=3)
    for i in range(5): [duz(-3.2+6.4*(i+.5)/5,py+s*2.67,.0345,1.28,.07,'isik:led_serit') for s in(-1,1)]
    for i in range(4): [duz(s*3.27,py-2.6+5.2*(i+.5)/4,.0345,1.3,.07,'isik:led_serit',90) for s in(-1,1)]
    # ---- sahne: kadife etek, ışıklı fon, perde
    kutu(0,5.65,.5,8.3,2.7,.1,'cila',alt=True); yuzey(lambda u,v:(-4.1+8.2*u,4.36-.02*sin(u*2*pi*18)-.03*(1-v),.0+.5*v),60,1,'kadife',tu=10); [yuzey(lambda u,v:(s*(4.12+.0),4.35+2.6*(u if s>0 else 1-u),.5*v),4,1,'kadife') for s in(-1,1)]
    for i in range(6): a=-4.1+8.2*i/6; yuzey(lambda u,v:(a+8.2/6*u,4.31,.49-(.05+.16*sin(pi*u))*(1-v)),8,1,'altin_saten',cift=False)
    for i in range(6): dik(-3.42+1.367*i,4.295,.55,1.36,.06,'isik:led_serit')
    for i,h in enumerate((.2,.4)): kutu(-4.62+.3*i,5.3,0,.6-.3*i,.9,h,'kadife',ust='cila')
    dik(0,6.86,2.17,7.6,3.1,'isik:fon'); f=lambda u:.11*sin(u*2*pi*4)
    for s in (-1,1): yuzey(lambda u,v:((s*(4.35-1.05*(1-u if s>0 else u)*(1-.55*sin(pi*min(1,v*1.02))**2)) if s>0 else -(4.35-1.05*u*(1-.55*sin(pi*min(1,v*1.02))**2))),6.68+.45*f(u),.6+3.15*v),12,5,'perde_bordo')
    for i in range(6): a=-4.3+8.6*i/6; yuzey(lambda u,v:(a+8.6/6*u,6.58-.03*sin(u*pi*6),3.86-(.32+.34*sin(pi*u))*(1-v)),10,2,'kadife'); yuzey(lambda u,v:(a+8.6/6*u,6.565-.03*sin(u*pi*6),3.54-.34*sin(pi*u)-.08*(1-v)),10,1,'altin_saten')
    # ---- gelin tahtı ve çiçekli kemer
    with yer(0,5.95,.6):
        kutu(0,.02,.0,1.5,.62,.28,'varak',.02); yastik(0,-.03,.35,1.36,.6,.2,'saten',us=.2,sis=.08,kes=('alt','arka')); yastik(0,.26,.78,1.45,.18,.82,'kapitone',us=.3,sis=.06); [yastik(s*.76,-.03,.5,.16,.62,.32,'saten',us=.35) or torna(s*.76,-.35,0,[(.05,0),(.05,.6),(.08,.65),(0,.73)],'varak',10) for s in(-1,1)]
        yuzey(lambda u,v:((u-.5)*1.5,.2,1.12+.05*v+.2*sin(pi*u)*(v+.2)),12,1,'varak'); G.seed(4)
        for i in range(38):                                                                                  # kemer
            t=i/37*pi; x,z=1.8*cos(t),1.15+1.35*sin(t)
            if i in(0,37): [kure(x+rnd(-.05,.05),.3,q,.14,'oda:cicekler',6,4) for q in [.1+.17*j for j in range(7)]]
            kure(x+rnd(-.05,.05),.3+rnd(-.05,.05),z+rnd(-.05,.05),rnd(.11,.17),'oda:cicekler',6,4)
    # ---- orkestra
    with yer(-2.7,5.45,.6,8): [boru([(-.45*s,-.15,0),(.45*s,.12,.78)],.018,'demir',5) for s in(-1,1)]; kutu(0,0,.78,1.25,.36,.1,'siyah',.015,alt=True); duz(0,-.0,.881,1.2,.33,'oda:org')
    for x in (-3.72,3.72): [kutu(x,5.4,z,.62,.5,h,'siyah',on='oda:hoparlor',alt=False) for z,h in ((.6,1.0),(1.6,.8))]; torna(x,5.3,2.42,[(.09,0),(.1,.06),(.05,.1),(0,.11)],'demir',10); yuvarlak('isik:led_p' if x<0 else 'isik:led_m',x,5.18,2.55,.12,n=12,kal=.16,yan='siyah')
    x,y,z,_=N('sahne'); boru([(x,y-.38,.62),(x,y-.38,1.98)],.012,'krom',6); torna(x,y-.38,.6,[(.16,0),(.15,.03),(0,.04)],'demir',14); boru([(x,y-.38,1.96),(x,y-.46,2.04)],[.014,.02],'siyah',7); kure(x,y-.48,2.06,.038,'krom',9,6)
    with yer(2.75,5.75,.6):
        with yer(0,-.2,.44,rx=90): torna(0,0,-.44,[(.42,0),(.42,.44)],'kirmizi',18); torna(0,0,-.03,[(.44,0),(.44,.04),(.41,.04),(0,.035)],'krom',18,kapak='oda:davul')
        [boru([(s*.2,0,.06),(s*.33,-.1,0)],.026,'krom',5) for s in(-1,1)]; torna(.62,.1,.0,[(.02,0),(.02,.6),(.17,.61),(.17,.82),(0,.82)],['krom','krom','kirmizi','keten'],14); boru([(-.6,.15,0),(-.6,.15,1.1)],.012,'krom',5); torna(-.6,.15,1.1,[(.0,0),(.24,.02),(0,.05)],'pirinc',14)
    # ---- nikâh masası
    with yer(5.0,4.75,0,-28):
        kutu(0,0,.74,2.24,.84,.03,'keten'); yuzey(lambda u,v:(-1.1+2.2*u,-.4-.03*(1-v)-.012*sin(u*2*pi*22),.74*v),44,1,'beyaz_ortu',tu=2); [yuzey(lambda u,v:(s*(1.11),-.41+.82*(u if s>0 else 1-u),.74*v),3,1,'beyaz_ortu') for s in(-1,1)]; yuzey(lambda u,v:(1.1-2.2*u,.41,.74*v),4,1,'beyaz_ortu')
        for k in range(4): a=-1.1+.55*k; yuzey(lambda u,v:(a+.55*u,-.445,.735-(.05+.2*sin(pi*u))*(1-v)),8,1,'kurdele'); kure(a,-.45,.7,.055,'oda:cicekler',7,5)
        dik(0,-.455,.36,1.1,.275,'oda:nikah'); kutu(-.2,-.05,.77,.46,.32,.03,'kadife'); duz(-.2,-.05,.802,.4,.27,'keten'); boru([(.14,-.12,.78),(.2,.02,.785)],.006,'pirinc',4,True); [cicek(q,.12,.77,.9,'varak') for q in(-.85,.85)]; [giydirme_sandalye(q,.74,0) for q in(-.6,0,.6)]
    # ---- masalar: sandalyeler sözleşme noktalarında, boş kalanlara ek sandalye
    yerler=[(-6.6,-4.6),(-6.7,-1.5),(-6.6,1.6),(-6.5,4.7),(6.6,-4.6),(6.7,-1.5),(6.6,1.6),(-3.4,-5.4)]; adlar=[a for a in NOKTA['ic_dugun'] if a[:4] in('masa','misa')]
    for i,(x,y) in enumerate(yerler):
        yuvarlak_masa(x,y,i); dolu=[]
        for a in adlar:
            q=N(a)
            if math.hypot(q[0]-x,q[1]-y)<1.2: giydirme_sandalye(q[0],q[1],q[3]); dolu.append(math.degrees(math.atan2(q[1]-y,q[0]-x)))
        for k in range(5):
            b=dolu[0]+72*k
            if all(abs((b-d+180)%360-180)>30 for d in dolu): r=1.02+.05*(k%2); giydirme_sandalye(x+r*cos(R(b)),y+r*sin(R(b)),b-90+rnd(-6,6))
    # ---- pasta
    with yer(3.7,-5.3,0,12):
        yuzey(lambda u,v:((.5+.03*(1-v)+.02*sin(u*2*pi*16)*(1-v))*cos(u*2*pi),(.5+.03*(1-v)+.02*sin(u*2*pi*16)*(1-v))*sin(u*2*pi),.78*v),32,1,'beyaz_ortu',tu=4); torna(0,0,.78,[(.5,0),(0,0)],'keten',20); z=.78
        for i,r in enumerate((.36,.29,.22,.15)): torna(0,0,z,[(r+.015,0),(r+.015,.02)],'varak',18); torna(0,0,z+.02,[(r,0),(r,.15),(r*.95,.17),(0,.17)],['oda:pasta','oda:pasta','saten'],18,tek=1,ger=True); [kure(r*cos(a),r*sin(a),z+.03,.028,'oda:cicekler',5,3) for a in [k*2*pi/(9-i) for k in range(9-i)]]; z+=.19
        for s,m in ((-1,'siyah'),(1,'saten')): torna(s*.04,0,z,[(.03 if s<0 else .055,0),(.026,.09),(.01,.11),(.022,.13),(.02,.16),(0,.17)],[m,m,'keten','bej','deri'],9)
    # ---- balonlar
    G.seed(7); K=('kirmizi','saten','varak','perde_gul')
    for sx in (-1,1):
        for i in range(11): a=i*2.4; balon(sx*(4.75 if sx<0 else 4.6)+.2*cos(a),(4.3 if sx<0 else 6.55)+.16*sin(a),.25+i*.29,.19+.03*(i%3),('kirmizi','beyaz_boya','altin_saten')[i%3])
    for x,y in ((-8.6,-6.5),(8.6,-6.5),(-8.6,6.5),(8.5,6.4)):
        torna(x,y,0,[(.12,0),(.1,.1),(0,.12)],'varak',10)
        for i in range(4): a=i*1.7; q=(x+.26*cos(a),y+.26*sin(a),2.2+.25*(i%2)+.1*i); boru([(x,y,.1),q],.004,'keten',3); balon(q[0],q[1],q[2]+.22,.2,('kirmizi','beyaz_boya','altin_saten')[(i+(x>0))%3])
    with duvarda('sol',X,Y): kapi(-4.375,2.3,1.3,'beyaz_boya','cila',False); dik(-4.375,-.12,2.62,.62,.26,'isik:cikis'); kutu(-4.375,-.05,2.47,.68,.12,.3,'siyah'); levha('oda:halic',.875,0,2.25,1.3,kal=.05); saksi(-2.6,-.4,0,1.2,'emaye')
    with duvarda('sag',X,Y): levha('oda:davetiye',-.875,0,2.3,1.0,kal=.05,yan='varak'); levha('oda:halic',4.375,0,2.25,1.3,kal=.05); saksi(-4.4,-.4,0,1.2,'emaye')
    return dict(oturan=[a for a in adlar],lamba=[((x,y,2.85),(1.25,1.0,.72),.5) for x,y in ((-5.4,-3.2),(5.4,-3.2),(-5.4,2.4),(5.4,2.4))]+[((0,4.9,3.3),(1.1,.55,.6),.5),((0,-.7,3.2),(.8,.7,.7),.4)],kabuk=None,ek=dict(mes=2.2))
# ================================================================ BAKKAL
def urun(x,y,z,i,k=None):
    """Kurmaca ürün; i: URUN sırası. Biçim: kutu/teneke/şişe/poşet/kavanoz."""
    b={5:'poset',6:'poset',12:'yassi',13:'yassi',11:'teneke',15:'teneke',21:'kavanoz',14:'kavanoz',17:'sise',9:'sise',23:'sise',10:'sise',3:'cuval',4:'cuval',18:'poset',19:'poset',16:'genis',22:'teneke',20:'yassi'}.get(i,'kutu'); c=f'oda:u{i}'; r=rnd(-5,5)
    ic=lambda u,v,s=.06:None; yan=(.03,.45); q=lambda p:[(yan[0]+.02*a,yan[1]+.02*b) for a,b in ((0,0),(1,0),(1,1),(0,1))]
    with yer(x,y,z,r):
        def kt(w,d,h,sis=0):
            yeni(); a,b_=w/2,d/2; yuz([(-a,-b_,0),(a,-b_,0),(a,-b_-0,h),(-a,-b_,h)],c,[(0,0),(1,0),(1,1),(0,1)]); yeni()
            for p in ([(a,-b_,0),(a,b_,0),(a,b_,h),(a,-b_,h)],[(-a,b_,0),(-a,-b_,0),(-a,-b_,h),(-a,b_,h)],[(-a,-b_,h),(a,-b_,h),(a,b_,h),(-a,b_,h)]): yuz(p,c,q(p))
        if b=='kutu': kt(.135,.08,.19)
        elif b=='yassi': kt(.17,.07,.1)
        elif b=='genis': kt(.2,.12,.12)
        elif b=='cuval': kt(.16,.1,.23)
        elif b=='poset': yuzey(lambda u,v:((u-.5)*(.15+.0*v),-.045*sin(pi*v)**.5*sin(pi*u)**.6,.21*v),4,3,c); yuzey(lambda u,v:((.5-u)*.15,.03,.21*v),1,1,c,uv=lambda u,v:(.03,.45))
        else:
            g=dict(teneke=((.05,0),(.05,.125)),kavanoz=((.045,0),(.05,.02),(.05,.11)),sise=((.036,0),(.036,.15)))[b]; n=8; yeni(); H=[[(R_*cos(2*pi*j/n+pi/8),R_*sin(2*pi*j/n+pi/8),h) for j in range(n)] for R_,h in g]; T_=g[-1][1]
            for m in range(len(H)-1):
                for j in range(n): u0=((j-3.5)/n*2)%1; yuz([H[m][j],H[m][(j+1)%n],H[m+1][(j+1)%n],H[m+1][j]],c,[(u0,g[m][1]/T_),(u0+.249,g[m][1]/T_),(u0+.249,g[m+1][1]/T_),(u0,g[m+1][1]/T_)])
            if b=='sise': torna(0,0,.15,[(.036,0),(.014,.045),(.014,.06),(.017,.06),(.017,.08),(0,.08)],['cam_koyu','cam_koyu','kirmizi','kirmizi','kirmizi'],8)
            elif b=='teneke': torna(0,0,.125,[(.05,0),(.044,.004),(0,.003)],'krom',8)
            else: torna(0,0,.11,[(.05,0),(.04,.012),(.047,.014),(.047,.034),(0,.034)],['cam_koyu','pirinc','pirinc','pirinc'],8)
def gazoz(x,y,z,i,s=1):
    with yer(x,y,z,-90,s): torna(0,0,0,[(.031,0),(.033,.05)],'cam_koyu',8); torna(0,0,.05,[(.033,0),(.033,.075)],f'oda:s{i}',8,ger=True,tek=2); torna(0,0,.125,[(.033,0),(.013,.06),(.013,.09),(.016,.09),(.016,.105),(0,.105)],['cam_koyu','cam_koyu','pirinc','pirinc','pirinc'],8)
def ic_bakkal():
    X,Y,H=3.0,2.5,2.9; oda(X,Y,H); G.seed(12)
    for y in ('arka','sag','sol'):
        with duvarda(y,X,Y) as L: kutu(0,-.012,0,2*L,.024,.12,'koyu')
    nes('DuvarOn')
    with duvarda('on',X,Y): pencere(1.1,.95,2.6,1.4,'mavi_boya',3); kapi(-1.8,2.1,1.0,'mavi_boya','mavi_boya')
    nes('Lamba'); [tup(x,-.2,2.66,1.25,90,H) for x in(-1.3,1.3)]; nes('Esya')
    def raf(w,katlar,h,sec,der=.32,ust=()):
        for s in (-1,1): kutu(s*w/2,-der/2,0,.035,der,h,'mavi_boya',tane=2)
        dik(0,-.012,h/2+.05,w,h-.1,'acik',nu=3,nv=4); kutu(0,-der/2,0,w,der,.1,'koyu'); kutu(0,-der/2,h-.03,w+.07,der+.02,.03,'mavi_boya',alt=True); k0=0
        for z in katlar:
            kutu(0,-der/2,z,w-.03,der,.025,'acik',alt=z>1.3); dik(0,-der-.004,z+.012,w-.03,.045,'oda:raf_etiket'); x=-w/2+.1
            while x<w/2-.08:
                i=sec[k0%len(sec)]; k0+=1; g=.17 if i not in(12,13,16,20) else .2; n=G.choice((2,3,3,4))
                for _ in range(n):
                    if x<w/2-.08 and rnd(0,1)>.05: urun(x,-der+.085+rnd(-.01,.015),z+.026,i)
                    x+=g*(.93 if i not in(9,11,14,15,17,21,23) else .72)
                x+=.015
    with duvarda('arka',X,Y):
        with yer(-1.05): raf(1.9,(.34,.66,.98,1.3,1.62,1.94,2.26),2.56,(4,3,16,18,4,19,3,8,17,11,21,2,5,0,1,7,8,12,13,14,2,15,22,6,20,23,9,10))
        with yer(.95): raf(1.9,(.98,1.3,1.62,1.94,2.26),2.56,(0,2,11,1,14,5,21,7,13,17,12,8,22,15,6,9,3,19,23,16))
        levha('oda:veresiye',-.05,-.345,2.68,.62,rx=-8,yan='demir'); levha('oda:takvim',2.42,0,1.85,.44,kal=.012,yan='beyaz_boya'); nazarlik(2.42,0,2.3,.075); yuvarlak('oda:saat',-2.55,0,2.35,.17,n=18,kal=.05)
        [kutu(-1.6+.42*i,-.18,2.56,.34,.28,.2+.05*(i%2),'karton',rz=rnd(-6,6)) for i in range(3)]; [kutu(.45+.4*i,-.18,2.56,.32,.26,.18+.06*((i+1)%2),'karton',rz=rnd(-6,6)) for i in range(4)]
    # ---- tezgâh
    kutu(.95,.75,0,2.5,.6,.92,'mavi_boya',tane=2); kutu(.95,.75,.92,2.62,.7,.045,'mermer',.012,alt=True); kutu(.95,.44,0,2.5,.03,.1,'koyu')
    for i in range(4): x=.02+.62*i; kutu(x,.44,.15,.55,.03,.72,'mavi_boya',.012,alt=True,tane=2); kutu(x,.424,.22,.42,.02,.58,'beyaz_boya',.01,alt=True,tane=2)
    z=.966
    with yer(1.72,.78,z,-8):                                                                          # yazar kasa
        kutu(0,0,0,.42,.42,.11,'gri',.012); kutu(0,-.212,.02,.36,.01,.07,'bej',alt=True); yeni(); [yf(p,'bej') for p in ([(-.19,-.18,.11),(.19,-.18,.11),(.19,.05,.23),(-.19,.05,.23)],[(.19,-.18,.11),(.19,.17,.11),(.19,.17,.23),(.19,.05,.23)],[(-.19,.17,.11),(-.19,-.18,.11),(-.19,.05,.23),(-.19,.17,.23)],[(-.19,.05,.23),(.19,.05,.23),(.19,.17,.23),(-.19,.17,.23)])]
        with yer(0,-.065,.171,rx=27.5): [kutu(-.125+.05*i,-.075+.045*j,0,.038,.034,.013,('beyaz_boya','beyaz_boya','beyaz_boya','sari','kirmizi','gri')[i]) for i in range(6) for j in range(4)]
        kutu(0,.11,.23,.28,.09,.13,'gri',.012); dik(0,.062,.295,.23,.075,'isik:ekran')
    with yer(1.12,.68,z,6): kutu(0,0,0,.52,.37,.016,'kirmizi'); duz(0,0,.018,.5,.35,'oda:defter'); boru([(.06,-.1,.026),(.2,.06,.028)],.006,'sari',5,True)
    with yer(.4,.8,z):                                                                                # iki kefeli terazi
        kutu(0,0,0,.4,.2,.05,'yesil_boya',.01); torna(0,0,.05,[(.05,0),(.03,.03),(.025,.16),(0,.17)],'yesil_boya',10); kutu(0,0,.2,.44,.03,.025,'pirinc',alt=True); dik(0,-.03,.15,.07,.09,'keten')
        for s,b in ((-1,-.012),(1,.012)): boru([(s*.21,0,.21),(s*.21,0,.235+b)],.008,'pirinc',5); torna(s*.21,0,.235+b,[(.04,0),(.12,.012),(.13,.035),(.118,.02),(0,.012)],'pirinc',16)
        [kure(-.21+.045*cos(i*2.1),.045*sin(i*2.1),.29,.04,'k_meyve',8,5) for i in range(3)]; [torna(.18+.055*i,.01*i,.262,[(.022-.004*i,0),(.022-.004*i,.05-.01*i),(.01,.055-.01*i),(0,.07-.01*i)],'pirinc',8) for i in range(2)]; [torna(.1+.05*i,-.13,0,[(.02,0),(.02,.045),(.009,.05),(0,.06)],'pirinc',8) for i in range(3)]
    for i,m in enumerate(('k_meyve','s_meyve','y_meyve')): y=.55+.17*i; torna(2.1,y,z,[(.07,0),(.075,.13),(.05,.16),(.055,.165),(.055,.2),(0,.205)],[m,'cam_koyu','kirmizi','kirmizi','kirmizi'],12)
    with yer(-.12,.72,z,8):                                                                           # gofret standı
        for j in range(3): kutu(0,.1-.09*j,0,.3,.085,.2-.055*j,'karton'); [dik(-.095+.095*i,.045-.09*j,.225-.055*j,.085,.075,f'oda:u{(12,13,6)[(i+j)%3]}',rx=-14) for i in range(3)]
    levha('oda:etiket1',-.12,.4,.8,.15,kal=.006,yan='sari')
    # ---- içecek dolabı (sol duvar)
    with duvarda('sol',X,Y):
        with yer(1.35,-.36,0):
            kutu(0,.02,0,.92,.66,.16,'demir'); kutu(0,.3,.16,.92,.06,1.6,'beyaz_boya'); [kutu(s*.43,.0,.16,.06,.66,1.6,'kirmizi',tane=2) for s in(-1,1)]; kutu(0,.0,1.76,.92,.68,.28,'kirmizi',.015,alt=True); dik(0,-.346,1.9,.88,.22,'oda:dolap'); dik(0,.265,.96,.8,1.6,'isik:panel',nu=2,nv=3); [kutu(s*.385,-.3,.2,.02,.02,1.5,'isik:floresan',on='isik:floresan') for s in(-1,1)]
            for k,q in enumerate((.18,.53,.88,1.23,1.52)):
                kutu(0,-.02,q,.8,.52,.015,'krom',alt=True)
                for i in range(9): (gazoz(-.345+.086*i,-.2+rnd(-.01,.01),q+.016,(k*2+i//3)%5,1.12) if k<4 else urun(-.33+.082*i,-.2,q+.016,(10,22,10)[i//3])) if rnd(0,1)>.06 else None
            kutu(.4,-.345,.75,.025,.03,.5,'krom',alt=True); kutu(-.05,.0,2.04,.5,.4,.2,'karton',rz=6)
        with yer(.18,-.27,0):                                                                         # ekmek dolabı
            kutu(0,0,0,.9,.5,.72,'cila',tane=2); dik(0,.2,1.1,.86,.76,'acik'); [kutu(s*.43,0,.72,.035,.5,.78,'cila',tane=2) for s in(-1,1)]; kutu(0,0,1.5,.96,.54,.05,'koyu',.01,alt=True); kutu(0,-.02,1.09,.82,.44,.02,'acik',alt=True); [kutu(a,-.255,.08,.4,.02,.56,'cila',.012,alt=True,tane=2) for a in(-.21,.21)]
            for zz in (.755,1.145): [yastik(-.34+.114*i,-.03+rnd(-.02,.02),zz,.1,.38,.1,'ekmek',rnd(-4,4),us=.5,k=3,kes=('alt',)) for i in range(7)]
            levha('oda:ekmek',0,-.265,1.42,.8,kal=.012,yan='demir'); kutu(.1,.0,1.55,.4,.3,.22,'karton',rz=-8); levha('oda:etiket1',.33,-.265,.86,.13,kal=.005,yan='sari')
    with duvarda('sol',X,Y):                                                                           # duvar rafı, altında plastik toplar
        kutu(-1.55,-.13,1.86,1.35,.26,.03,'mavi_boya',alt=True); [boru([(q,-.02,1.62),(q,-.24,1.86)],.012,'demir',5) for q in(-2.1,-1.0)]
        for i in range(7): urun(-2.1+.185*i,-.14,1.89,(10,10,22,15,15,11,14)[i])
        for i,m in enumerate(('kirmizi','sari','lacivert','turkuaz','kirmizi')): q=-2.02+.235*i; zz=1.42-.09*(i%2); kure(q,-.15,zz,.108,m,12,8); boru([(q,-.15,zz+.1),(q,-.2,1.86)],.004,'keten',3)
    # ---- sebze tezgâhı (sağ)
    def kasa(x,y,zz,m,n=12,cap=.055,rx=0):
        with yer(x,y,zz,rx=rx):
            kutu(0,0,0,.5,.36,.02,'acik'); [kutu(0,s*.175,q,.5,.015,.055,'acik',alt=True) for s in(-1,1) for q in(.02,.09)]; [kutu(s*.245,0,.02,.015,.34,.125,'acik') for s in(-1,1)]; [kure(-.18+.12*(i%4)+.03*((i//4)%2),-.11+.11*(i//4),.12+.02*((i*7)%3),cap*rnd(.95,1.15),m,9,6,sz=1 if m!='m_meyve' else 1.4) for i in range(n)]
    with yer(2.62,-.75,0,-90):
        kutu(0,.0,0,1.75,.4,.34,'yesil_boya',tane=0); kutu(0,.24,0,1.75,.3,.62,'yesil_boya',tane=0)
        for i,m in enumerate(('k_meyve','t_meyve','y_meyve')): kasa(-.56+.56*i,-.02,.35,m,rx=12)
        for i,m in enumerate(('s_meyve','m_meyve','kiremit')): kasa(-.56+.56*i,.25,.64,m,rx=12)
        levha('oda:etiket2',-.56,-.23,.52,.16,kal=.005,yan='sari'); levha('oda:etiket2',.0,.05,.84,.16,kal=.005,yan='sari')
    for x,y,m in ((2.55,-2.05,'toprak'),(2.02,-2.14,'cuval')): torna(x,y,0,[(.19,0),(.24,.18),(.22,.4),(.25,.45),(.24,.5),(.2,.5),(.19,.44),(0,.47)],['cuval']*6+[m if m!='cuval' else 's_meyve'],14)
    [kure(x,y,zz,r,'karpuz',12,8) for x,y,zz,r in ((-2.5,-1.6,.2,.21),(-2.12,-1.88,.19,.2),(-2.68,-2.05,.19,.2),(-2.43,-1.86,.49,.19))]
    with yer(-2.55,-.68,0,90):                                                                        # gazetelik
        [boru([(s*.34,.16,0),(s*.34,.02,1.15)],.013,'demir',5) for s in(-1,1)]
        for j in range(3): kutu(0,.05-.04*j,.2+.33*j,.7,.12,.02,'demir',alt=True); [dik(u,.02-.04*j,.39+.33*j,.28,.36,f'oda:gazete{(j+int(u>0))%3+1}',rx=-10) for u in(-.16,.16)]; boru([(-.34,-.01-.04*j,.3+.33*j),(.34,-.01-.04*j,.3+.33*j)],.006,'demir',4)
    with duvarda('sag',X,Y):
        for z,k in ((2.2,6),(1.84,5)):
            boru([(-1.35,-.07,z),(.25,-.07,z)],.009,'demir',5,True); [boru([(q,0,z),(q,-.07,z)],.009,'demir',4) for q in(-1.3,.2)]
            for i in range(7):
                with yer(-1.24+.22*i,-.09,z-.26,rnd(-6,6),1.15): urun(0,0,0,(6,18,6,5,19,6,12)[(i+k)%7] if i!=3 else 6)
        levha('oda:foto',1.45,0,1.75,.62); kutu(1.45,-.17,2.1,.6,.32,.03,'koyu',alt=True); kutu(1.45,-.17,2.13,.5,.3,.36,'siyah',.02); dik(1.42,-.324,2.32,.38,.27,'isik:mac')
    return dict(oturan=(),lamba=[((x,y,2.55),(.62,.6,.52),.3) for x in(-1.3,1.3) for y in(-.7,.5)])
# ================================================================ SINIR
def bayrak(x,y,z,w,rz=0,faz=0):
    with yer(x,y,z,rz): yuzey(lambda u,v:(u*w,.13*w*sin(u*6.5+faz)*min(1,u*2),v*w/1.5-.05*w*u*u),9,1,'oda:bayrak',True)
def direk(x,y,h,w=2.4,faz=0,rz=0): torna(x,y,0,[(.32,0),(.32,.18),(.2,.24),(.075,.26),(.05,h)],['beton','beton','beton','krom'],10); kure(x,y,h+.07,.09,'pirinc',8,5); bayrak(x+.05*cos(R(rz)),y+.05*sin(R(rz)),h-w/1.5-.1,w,rz,faz)
def agac(x,y,s=1,tur='dal'):
    with yer(x,y,0,rnd(0,360),s):
        if tur=='dal':
            boru([(0,0,-.1),(.04,0,1.3),(0,.05,2.3)],[.17,.12,.06],'kabuk',7); [boru([(0,.02,1.5+.2*i),(.7*cos(i*2.1),.7*sin(i*2.1),2.4+.2*i)],[.06,.025],'kabuk',4) for i in range(3)]
            for i in range(9): a=i*2.4; r=.75*(i%3)/2+.1; yaprak('kes:dal',r*cos(a)*1.1,r*sin(a)*1.1,1.35+.22*i*.8,2.3-.08*i,2.0,i*41,-12+8*(i%3))
        else: boru([(0,0,-.1),(0,0,2)],[.14,.09],'kabuk',6); [yaprak('kes:kavak',0,0,.4,3.0,8.0,45*i,0) for i in range(4)]
def sahne_sinir():
    nes('Zemin'); G.seed(3); Wd=9.6
    for i in range(14):                                                                                # şerit modülleri: teker izi, yağ lekesi
        for j,x in enumerate((-5,0,5)): k=G.choice((0,0,1,1,2)); duz(x,-21.5+5*i,0,5,5,f'oda:asfalt{k}',180*G.randint(0,1),nu=4,nv=4)
        for s in (-1,1): duz(s*8.55,-21.5+5*i,0,2.1,5,'oda:asfalt0',nu=2,nv=4,uv=lambda u,v:(u*.3,v))
    for s in (-1,1):
        kutu(s*9.68,11,-.05,.16,70,.21,'beton'); 
        for i in range(35): duz(s*10.48,-23+2*i,.15,1.44,2,'oda:kaldirim',nu=1,nv=2)
        for i in range(9): [duz(s*(11.2+4+8*j),-22+8*i,-.02 if j else .0,8,8,'oda:cim',90*G.randint(0,3),nu=3 if j==0 else 1,nv=3 if j==0 else 1) for j in range(2)]
        for i in range(4): [duz(s*(27.2+12*j+6),-20+12*i*2,-.03,12,24,'oda:tarla' if (i+j)%2 else 'oda:cim',nu=1,nv=2,tv=2) for j in range(4)]
    duz(0,53,-.04,150,14,'oda:cim',nu=12,nv=1,tu=12) ; duz(0,58,-.03,19.2,22,'oda:asfalt0',nu=4,nv=4,tu=4,tv=4)
    for k in range(5): duz(0,66+12*k,-.05-.01*k,150,12,'oda:tarla' if k%2 else 'oda:cim',nu=10,nv=1,tu=10)
    ciz=lambda x,y,w,L,z=.008:duz(x,y,z,w,L,'oda:cizgi',nu=1,nv=max(1,round(L/3)),tv=max(1,round(L/3)))
    for y in range(-22,46,3):
        if y>-2 or y<-13: [ciz(x,y+.75,.14,1.7) for x in(-2.5,2.5)]
    for x in (-7.6,7.55): ciz(x,11,.14,69)
    for i,x in enumerate((-5.,0.,5.)):
        with yer(x,-8.95,.009,90): ciz(0,0,.35,3.1,0)
        for y in (13,26): ciz(x,y,.16,1.6,.009); yeni(); yf([(x-.32,y-.8,.009),(x,y-1.6,.009),(x+.32,y-.8,.009)],'beyaz_boya')
        for k in range(4):
            with yer(x,-16.5+k*.6,.009,90): ciz(0,0,.3,2.8,0)
    nes('Yapi')
    for i,x in enumerate((-2.5,2.5,7.5)):                                                             # gişe adaları (peron)
        kutu(x,-7.4,0,1.7,7.6,.16,'beton',.03); duz(x,-7.4,.1605,1.6,7.4,'oda:kaldirim',nu=2,nv=8,tu=1,tv=4)
        for s in (-1,1):
            for k in range(6): dik(x+s*.853,-10.6+k*1.28,.08,1.27,.14,'oda:tehlike',90*s)
            dik(x,-7.4+s*3.803,.08,1.6,.14,'oda:tehlike',0 if s<0 else 180); torna(x+.45,-7.4+s*3.45,.16,[(.09,0),(.09,.9),(.07,.96),(0,.98)],['sari','sari','sari'],10)
        with yer(x+.24,-7,.16):
            kutu(0,0,0,1.14,2.1,2.1,'beyaz_boya'); a,b=.571,1.051
            for rz,w,m,d in ((-90,2.1,'kulube',a),(90,2.1,'kulube',a),(0,1.14,'kulube_k',b),(180,1.14,'kulube_k',b)):
                with yer(rz=rz): dik(0,-d-.002,1.05,w,2.1,'oda:'+m,nu=3,nv=4)
            kutu(0,0,2.1,1.5,2.5,.12,'sac',.03,alt=True); kutu(0,0,2.22,1.3,2.3,.08,'kirmizi',.02); kutu(-.68,-.45,1.02,.24,.8,.035,'krom',alt=True); kutu(.3,.45,2.3,.62,.42,.3,'beyaz_boya',.02); yuvarlak('siyah',.2,.238,2.45,.12,n=12,kal=.01,yan='gri'); yuvarlak('siyah',.4,.662,2.45,.12,rz=180,n=12,kal=.01,yan='gri'); kutu(-.615,.5,1.5,.05,.1,.16,'siyah'); kutu(0,1.14,1.5,.62,.2,.42,'bej',.015,alt=True); yuvarlak('siyah',.1,1.246,1.71,.16,rz=180,n=12,kal=.01,yan='gri')
        for s,rz in ((1,180),(-1,0)):                                                                 # şerit ekranı
            with yer(x-2.5 if i<3 else x,-7+s*3.45,4.85,rz): kutu(0,0,-.36,2.5,.14,.72,'siyah',.01,alt=True); dik(0,-.073,0,2.4,.65,'isik:serit_acik' if i==1 else 'isik:serit_diger'); [boru([(q,0,.36),(q,0,.7)],.02,'demir',4) for q in(-.9,.9)]
        with yer(x+.24,-8.28,2.55): kutu(0,0,-.12,.58,.05,.58,'demir'); dik(0,-.03,.17,.52,.52,f'oda:no{i+1}'); [boru([(q,.02,-.12),(q,.05,-.25)],.02,'demir',4) for q in(-.2,.2)]
        with yer(x+.24,-5.72,2.55,180): kutu(0,0,-.12,.58,.05,.58,'demir'); dik(0,-.03,.17,.52,.52,f'oda:no{i+1}')
        px=x-.35; kutu(px,-10.2,.16,.36,.36,.95,'sari',.02); kutu(px,-10.2,1.11,.4,.4,.04,'demir'); torna(px,-10.2,1.15,[(.07,0),(.07,.09),(0,.13)],'isik:led_k',10,ger=True)
        with nesne(f'Bariyer_{i+1}',(px,-10.42,.98)):
            kutu(px,-10.42,.89,.16,.1,.19,'demir',alt=True); yuzey(lambda u,v:(px-3.55+3.5*u,-10.455,.935+.1*v),3,1,'oda:bariyer',tu=3); yuzey(lambda u,v:(px-.05-3.5*u,-10.385,.935+.1*v),3,1,'oda:bariyer',tu=3); yuzey(lambda u,v:(px-3.55+3.5*u,-10.455+.07*v,1.035),3,1,'oda:bariyer',tu=3); yuzey(lambda u,v:(px-3.55+3.5*u,-10.385-.07*v,.935),3,1,'oda:bariyer',tu=3); kutu(px+.24,-10.42,.88,.32,.14,.2,'demir',.01,alt=True)
        torna(x-.5,-5.35,.16,[(.2,0),(.2,.04),(.13,.04),(.03,.55),(0,.56)],'t_meyve',10); torna(x-.5,-5.35,.16,[(.112,.2),(.082,.33)],'beyaz_boya',10); torna(x-.55,-8.6,.16,[(.13,0),(.16,.55),(.16,.6),(.1,.6),(0,.45)],['sac','sac','demir','demir'],12)
    # ---- sundurma
    kol=[(.24,0),(.24,.3),(.15,.34),(.14,4.9),(.3,5.12)]; [torna(x+.25+.5*0,y,.14,kol,['beton','beton','beyaz_boya','beyaz_boya'],12) for x in(-2.62,2.38,7.38) for y in(-9.75,-4.35)]; [torna(-8.6,y,0,[(.24,0),(.24,.45),(.15,.5),(.14,5.05),(.3,5.27)],['beton','beton','beyaz_boya','beyaz_boya'],12) for y in(-9.75,-4.35)]
    x0,x1,y0,y1,zz=-9.6,9.6,-10.6,-3.4,5.2; kutu(0,-7,zz,19.2,7.2,.9,'sac',alt=False); duz(0,-7,zz-.001,19.2,7.2,'sac',nu=8,nv=3) ; yuzey(lambda u,v:(x0+19.2*(1-u),y0+7.2*v,zz),10,4,'sac',tu=10,tv=4)
    for y in (-9.75,-4.35): kutu(0,y,zz-.22,18.6,.16,.22,'demir',alt=True,tane=0)
    for x in (-7.5,-2.5,2.5,7.5): kutu(x,-7,zz-.16,.14,6.6,.16,'demir',alt=True,tane=1)
    ho=1.5; 
    for m,y,rz in (('kapikule',y0-.06,0),('hosgeldin',y1+.06,180)):
        with yer(0,y,zz+ho/2-.12,rz): dik(0,0,0,14.,ho,'oda:'+m,nu=7,nv=1); [dik(s*8.33,0,0,2.66,ho,'oda:alin_bos') for s in(-1,1)] if m=='kapikule' else [dik(s*8.33,0,0,2.66,ho,'oda:alin_beyaz') for s in(-1,1)]
    for s in (-1,1):
        with yer(s*9.66,-7,zz+ho/2-.12,90*s): [dik(q*1.8,0,0,3.66,ho,'oda:alin_bos') for q in(-1,1)]
    yuzey(lambda u,v:(-9.66+19.32*u,-10.66+7.32*v,zz+ho-.12),6,3,'sac',tu=6,tv=3)
    for x in (-5,0,5):
        for y in (-8.4,-5.6): kutu(x,y,zz-.09,1.5,.42,.08,'beyaz_boya',alt=True); yuzey(lambda u,v:(x+.68-1.36*u,y-.16+.32*v,zz-.092),1,1,'isik:floresan')
    yuzey(lambda u,v:(-4+8*u,-10.72,3.72+.85*v-.05*sin(pi*u)),8,1,'oda:pankart') if False else None
    # ---- gümrük binası
    with yer(-14.2,-4,0,90):
        for k in (-1,1): dik(k*4.5,-2.0,1.7,9,3.4,'oda:bina',nu=6,nv=3)
        for s in (-1,1):
            with yer(s*9,0,0,90*s): dik(0,0,1.7,4,3.4,'krem_boya',nu=3,nv=3,tu=3,tv=3)
        with yer(0,2,0,180): dik(0,0,1.7,18,3.4,'krem_boya',nu=6,nv=2,tu=6,tv=2)
        kutu(0,0,3.4,18.6,4.6,.22,'beton',alt=True); kutu(0,0,3.62,18.2,4.2,.25,'krem_boya'); kutu(-4.5,-2.08,2.72,4.4,.1,.72,'demir',alt=True); dik(-4.5,-2.135,3.08,4.2,.67,'oda:gumruk')
        for q in (-7.2,2.4,6): kutu(q,-2.2,2.45,.85,.35,.55,'beyaz_boya',.02,alt=True); yuvarlak('siyah',q-.12,-2.378,2.72,.19,n=12,kal=.01,yan='gri')
        for q in (3.2,6.5): torna(q,.4,3.87,[(.06,0),(.06,.5)],'demir',6); torna(q,.4,4.3,[(.0,0),(.3,.08),(.42,.26)],'sac',12)
        kutu(1.2,-2.5,0,2.2,1.0,.16,'beton',.02); [saksi(q,-2.5,0,1.3,'kiremit') for q in(-1.2,3.2)]; kutu(5.6,-2.5,.4,1.8,.42,.05,'yesil_boya',alt=True); [kutu(5.6+q,-2.5,0,.06,.4,.4,'demir') for q in(-.7,.7)]; kutu(5.6,-2.28,.75,1.8,.04,.3,'yesil_boya',alt=True)
    for i,(x,y) in enumerate(((-10.7,-11.6),(-10.7,-14.4),(-10.7,-17.2),(10.7,-11.6),(-10.7,3.4),(10.7,-1.2))): direk(x,y,8.5,2.7,i*1.3)
    torna(-4.6,-7,zz+ho-.12,[(.12,0),(.06,.1),(.05,4.)],'krom',8); bayrak(-4.6,-7,zz+ho+1.45,3.6,0,.6)
    # ---- yol levhası, çaycı, karpuzcu, uyarılar
    with yer(11.6,-13.2,0,-14): [boru([(s*1.1,.08,0),(s*1.1,.08,3.9)],.06,'sac',8) for s in(-1,1)]; kutu(0,0,1.9,3.06,.05,2.06,'sac',alt=True); dik(0,-.03,2.93,3.0,2.,'oda:yol',nu=2,nv=2)
    for x,y,m,rz in ((-9.9,-12.4,'dur',0),(9.9,-15.6,'hiz',0),(-9.95,8,'hiz',180)): boru([(x,y+.03 if rz==0 else y-.03,0),(x,y+.03 if rz==0 else y-.03,2.7)],.035,'sac',7); levha('oda:'+m,x,y,2.4,rz=rz,kal=.02,yan='sac') if m!='hiz' else yuvarlak('oda:hiz',x,y,2.4,.34,rz=rz,n=20,kal=.02,yan='sac')
    def tente(w,d,z,m='oda:tente'):
        for s in (-1,1): yuzey(lambda u,v:((u-.5)*w*(1 if s<0 else -1),s*d/2*(1-v),z+.32*v),4,1,m,True); yuzey(lambda u,v:((u-.5)*w*(1 if s<0 else -1),s*(d/2+.005),z-.16+.16*v+.03*(1-v)*sin(u*pi*8)**2),16,1,m,True,uv=lambda u,v:(u,.4*v))
    with yer(-11.3,-1.2,0,62):
        kutu(0,0,.42,1.5,.8,.5,'kirmizi',.012,alt=True); kutu(0,0,.92,1.6,.9,.04,'krom',alt=True); dik(0,-.402,.68,1.3,.39,'oda:cay')
        for s in (-1,1):
            for q in (-1,1): yuvarlak('sac',s*.48,q*.42,.3,.3,rz=0 if q<0 else 180,n=16,kal=.06,yan='lastik')
            for t in (-1,1): boru([(s*.7,t*.36,.95),(s*.7,t*.36,2.1)],.018,'beyaz_boya',5)
        with yer(0,0,2.1): tente(1.9,1.2,0)
        caydanlik(-.42,.02,.96,1.5); torna(.0,.1,.96,[(.16,0),(.16,.34),(.1,.4),(.03,.42),(0,.44)],'pirinc',14); [bardak(.22+.13*i,-.2+.16*(i%2),.96,1.35) for i in range(4)]; kutu(.5,.22,.96,.34,.24,.2,'karton')
    with yer(11.7,-5.6,0,-68):
        kutu(0,.1,.12,2.2,1.0,.26,'mavi_boya',.01,alt=True); [kutu(a,.1+b,0,.1,.1,.12,'koyu') for a in(-.9,.9) for b in(-.35,.35)]; G.seed(8)
        for k in range(18): i=k%6 if k<12 else k-12; kure(-.92+.36*i+(.18 if k>=12 else 0) if i<6 else 0,-.16+.38*(k//6) if k<12 else .06,.55 if k<12 else .84,rnd(.18,.215),'karpuz',12,8)
        with yer(.1,-.62,.62,20,rx=58): torna(0,0,0,[(0,-.19),(.13,-.13),(.19,0),(.175,.004),(0,.004)],['karpuz','karpuz','y_meyve','k_meyve'],16)
        kutu(.1,-.66,.12,.5,.36,.3,'acik'); [boru([(s*1.2,b,0),(s*1.2,b,2.2)],.025,'koyu',5) for s in(-1,1) for b in(-.5,.7)]
        with yer(0,.1,2.2): tente(2.6,1.4,0)
        levha('oda:karpuz',0,-.42,.27,1.2,kal=.02,yan='demir')
    # ---- çevre: ağaç, çit, ot, uzak köy
    for x,y,s,t in ((-13,14,1.25,'dal'),(-14.5,20,1.4,'dal'),(-13.4,29,1.2,'dal'),(14.5,15,1.3,'dal'),(14,23,1.15,'dal'),(15.5,4,1.35,'dal'),(16,-11,1.4,'dal'),(-19,-15,1.4,'dal'),(-20,8,1.5,'dal')): agac(x,y,s,t)
    for i in range(7): agac(18.5+rnd(-.5,.5),9+5.2*i,rnd(.95,1.3),'kavak'); i<5 and agac(-19.5+rnd(-.5,.5),24+5*i,rnd(.95,1.25),'kavak')
    for i in range(12): agac(rnd(-62,62),rnd(60,96),rnd(1.1,1.9),G.choice(('kavak','kavak','dal')))
    for s in (-1,1):
        for k in range(13): kutu(s*11.3,6+2.8*k,.0,.07,.07,1.5,'sac')
        with yer(s*11.3,22.8,.78,-90*s): yuzey(lambda u,v:(-16.8+33.6*u,0,-.7+1.4*v),24,1,'kes:tel',True,tu=24)
    for i in range(38): s=G.choice((-1,1)); yaprak('kes:ot',s*rnd(11.9,17),rnd(-20,36),-.03,rnd(.9,1.5),rnd(.35,.6),rnd(0,180))
    G.seed(5)                                                                                           # ufukta köy: sıvalı evler, minare
    for i in range(15): x=-46+6.4*i+rnd(-1.5,1.5); y=rnd(84,100); w=rnd(5,8); h=rnd(3,6); kutu(x,y,-.2,w,6,h,G.choice(('krem_boya','beyaz_boya','kiremit','krem_boya')),rz=0); [dik(x+q*w,y-3.03,kz,.9,1.2,'cam_dis') for q in(-.28,.05,.32) for kz in ((1.6,) if h<4.6 else (1.6,4.0))]; torna(x,y,h-.2,[(w*.74,0),(w*.1,1.7),(0,1.72)],'kiremit',4,a0=45,sy=6.6/w)
    with yer(22,92,0,10): kutu(0,0,0,10,10,5,'beton'); torna(0,0,5,[(4.6,0),(4.6,.8),(4.2,2.2),(2.6,3.7),(0,4.4)],'sac',14); torna(6,-4,0,[(.8,0),(.7,12),(1.,12.1),(1.,12.9),(.6,12.9),(.55,16),(.0,19.5)],['beton']*5+['sac'],9)
    for k,(yy,h,m) in enumerate(((150,13,'cali'),(126,6,'cim'))): yuzey(lambda u,v:(-150+300*u,yy-22+22*v,-1+v*h*(.55+.25*sin(u*11+k*2)+.2*sin(u*23+k))),20,1,m,tu=20)
    return dict(oturan=(),lamba=[],ek=dict(ort=(1.0,1.0,1.0),mes=2.6,taban=.34),kabuk=None)
# ================================================================ KADİR'İN MİSAFİR ODASI
_hucre=C.hucre
def _kadir_hucre(ad):
    """Bu odada bütün malzeme tek atlasta (ic_kadir); dantel ic_kes, ampul ic_isik."""
    if ODA[0]=='ic_kadir' and ':' not in ad:
        if ad not in UVJ['ic_kadir']: raise KeyError('ic_kadir atlasında yok: '+ad)
        ad='oda:'+ad
    return _hucre(ad)
C.hucre=_kadir_hucre
AR=.66                                                                                                  # kişi başı oturma eni
def tac(w,h,y,z,n=16,kal=.035):
    """Oymalı taç: ortası yüksek, uçları kıvrık yaldız alınlık (ön + arka + üst)."""
    e=lambda u:h*(.34+.66*max(0,cos((u-.5)*pi*1.15))**2.2+.16*max(0,cos((u-.5)*pi*4.2))*(abs(u-.5)>.24))
    yuzey(lambda u,v:((u-.5)*w,y-.014*sin(pi*v),z+e(u)*v),n,2,'oyma')
    yuzey(lambda u,v:((.5-u)*w,y+kal,z+e(1-u)*v),n,1,'yaldiz'); yuzey(lambda u,v:((u-.5)*w,y+kal*v,z+e(u)),n,1,'yaldiz')
def klasik(x,y,rz,n=2,g=AR,ortu=True):
    """Oymalı, yaldızlı, kapitone arkalıklı salon koltuğu. Minder üstü .45; oturan (0,0) hattında."""
    w=n*g+.2; a=w/2
    with yer(x,y,0,rz):
        for u in ([-a+.07,a-.07] if n<3 else [-a+.07,-g/2,g/2,a-.07]):                                    # kıvrık ön ayak
            boru([(u,-.245,0),(u,-.225,.03),(u,-.205,.085),(u,-.215,.15),(u,-.225,.23)],[.026,.019,.017,.03,.042],'yaldiz',7)
        [boru([(p*(a-.07),.33,0),(p*(a-.07),.27,.12),(p*(a-.07),.25,.24)],[.018,.024,.03],'yaldiz',6) for p in(-1,1)]
        yuzey(lambda u,v:((u-.5)*w,-.262-.016*sin(pi*v),.165-.045*abs(sin(pi*u*n))**1.5*(1-v)+.03*(1-v)+.125*v),6*n,2,'oyma',tu=n); yuzey(lambda u,v:((u-.5)*w,-.262+.05*v,.29),2,1,'yaldiz')
        for s in(-1,1): yuzey((lambda u,v:(s*a,(-.26+.56*u) if s>0 else (.3-.56*u),.19+.1*v)),2,1,'oyma')
        duz(0,.02,.2,w-.02,.5,'koyu')
        for i in range(n): yastik(-a+.1+g*(i+.5),-.015,.365,g*.995,.5,.19,'kadife_mavi',us=.17,sis=.07,kes=('alt','arka'))
        ka=lambda u:.055*max(0,cos((u-.5)*pi*1.1))**1.6; zb=.4; zt=.95                                    # arkalık: kapitone, hafif yatık
        yuzey(lambda u,v:((u-.5)*(w-.2),.215+.1*v-.035*sin(pi*v)**.7*(abs(sin(pi*u*n))**.35),zb+(zt-zb+ka(u))*v),6*n,4,'kapitone_mavi',tu=n)
        yuzey(lambda u,v:((.5-u)*(w-.08),.335+.03*v,.2+(zt-.2+ka(1-u))*v),4*n,1,'kadife_mavi',tu=n)
        P=[(-a+.09,.215,.36),(-a+.075,.26,.62),(-a+.06,.3,.86)]+[((u-.5)*(w-.1),.315,zt+.012+ka(u)) for u in [i/(4*n) for i in range(4*n+1)]]+[(a-.06,.3,.86),(a-.075,.26,.62),(a-.09,.215,.36)]; boru(P,.026,'yaldiz',7)
        tac(min(w*.62,1.25),.13+.03*(n>1),.292,zt+.045,12 if n<3 else 18)
        for s in(-1,1): kure(s*(a-.055),.31,zt+.03,.042,'yaldiz',8,5)
        for s in(-1,1):                                                                                  # kol: kadife yastık + salyangoz uç
            u=s*(a-.055); boru([(u,.27,.7),(u,.12,.675),(u,-.08,.655),(u,-.2,.665),(u,-.262,.64),(u,-.27,.595),(u,-.235,.575),(u,-.215,.6)],[.028,.03,.032,.036,.036,.03,.022,.014],'yaldiz',7)
            boru([(u,-.2,.64),(u,-.165,.54),(u,-.19,.42),(u,-.235,.29)],[.028,.022,.026,.036],'yaldiz',6); yastik(u,.02,.685,.075,.3,.055,'kadife_mavi',us=.35,k=2,kes=('alt',))
            yuzey((lambda q,v:(u-s*.012,.24-.4*q,.3+.33*v)) if s>0 else (lambda q,v:(u-s*.012,-.16+.4*q,.3+.33*v)),2,1,'kadife_mavi'); yuzey((lambda q,v:(u+s*.012,-.16+.4*q,.3+.33*v)) if s>0 else (lambda q,v:(u+s*.012,.24-.4*q,.3+.33*v)),2,1,'kadife_mavi')
        if ortu:
            for i in range(n):                                                                           # baş örtüsü danteli
                X=-a+.1+g*(i+.5); yuzey(lambda u,v:(X+(u-.5)*.42,.268+.036*v-.012*(1-v)-.03,zt+ka((X+a-.1)/(w-.2))-.3+.3*v),2,2,'kes:dantel')
def orta_sehpa(x,y,rz=0):
    """Mermer tablalı, lale ayaklı yaldız orta sehpa."""
    with yer(x,y,0,rz):
        W,D,H=1.24,.68,.45; n=24; r=lambda t:(lambda c_,s_:(math.copysign(abs(c_)**.62,c_)*W/2,math.copysign(abs(s_)**.62,s_)*D/2))(cos(t),sin(t)); K=[r(2*pi*i/n) for i in range(n)]
        yeni(); yf([(p,q,H) for p,q in K],'mermer'); yeni(); [yf([(*K[i],H-.028),(*K[(i+1)%n],H-.028),(*K[(i+1)%n],H),(*K[i],H)],'mermer') for i in range(n)]
        q=lambda u,e:(lambda p:(p[0]*e,p[1]*e))(r(2*pi*u)); yuzey(lambda u,v:(*q(u,.965+.02*v),H-.115+.03*abs(cos(2*pi*u*2))**2*0+.09*v),24,1,'oyma',tu=4)
        for a in(-1,1):
            for b in(-1,1): boru([(a*.5,b*.245,0),(a*.475,b*.23,.05),(a*.45,b*.215,.14),(a*.475,b*.23,.26),(a*.5,b*.245,.36)],[.026,.018,.017,.027,.036],'yaldiz',7); kure(a*.5,b*.245,.012,.03,'yaldiz',7,4)
        boru([(-.45,-.215,.14),(-.2,0,.19),(.2,0,.19),(.45,-.215,.14)],.012,'yaldiz',5); boru([(-.45,.215,.14),(-.2,0,.19),(.2,0,.19),(.45,.215,.14)],.012,'yaldiz',5); torna(0,0,.17,[(.0,0),(.03,.02),(.05,.05),(.02,.08),(.03,.1),(0,.13)],'yaldiz',8)
        dantel(0,0,H,.92,.5,mat='kes:dantel_uzun')
def sekerlik(x,y,z,s=1):
    """Kristal ayaklı şekerlik, içi dolu."""
    with yer(x,y,z,0,s): torna(0,0,0,[(.05,0),(.055,.008),(.014,.03),(.014,.05),(.05,.07),(.082,.1),(.088,.135),(.08,.133)],'kristal',12); torna(0,0,.128,[(.082,0),(.055,.028),(0,.042)],'seker',10); [kure(.05*cos(k*2.2),.05*sin(k*2.2),.155,.017,'seker',5,3) for k in range(5)]
def kolonya(x,y,z,rz=0,s=1):
    """Etiketli limon kolonyası şişesi (köşeli cam, yaldız kapak)."""
    with yer(x,y,z,rz,s): kutu(0,0,0,.075,.042,.135,'s_meyve',.008); dik(0,-.0216,.07,.056,.076,'kolonya'); torna(0,0,.133,[(.022,0),(.012,.014),(.012,.024)],'s_meyve',8); torna(0,0,.155,[(.017,0),(.017,.03),(.012,.036),(0,.037)],'pirinc',8)
def gazoz_kasasi(x,y,z,rz,i,ust=True):
    """Delikli plastik kasa; üstteyse 12 şişe görünür."""
    m=('kirmizi','sari','lacivert')[i%3]
    with yer(x,y,z,rz):
        kutu(0,0,0,.44,.31,.02,m)
        for s in(-1,1):
            for q,h in((0,.07),(.105,.035),(.175,.045)): kutu(0,s*.147,q,.44,.016,h,m,alt=True); kutu(s*.212,0,q,.016,.29,h,m,alt=True)
            for u in(-.21,-.07,.07,.21): kutu(u,s*.147,0,.03,.022,.22,m)
        if ust: [gazoz(-.15+.1*a,-.09+.09*b,.02,(i+(a==3))%3,1.0) for a in range(4) for b in range(3)]
        else: dik(0,-.12,.1,.4,.16,'cam_koyu')
def koli(x,y,z,w,d,h,on,rz=0): kutu(x,y,z,w,d,h,'karton',.006,rz=rz,on='oda:'+on); 
def ic_kadir():
    X,Y,H=3.5,3.1,2.75; oda(X,Y,H,'beyaz_boya'); G.seed(21); nes('Tavan'); yuzey(lambda u,v:((.5-u)*2*X,(v-.5)*2*Y,H-.002),6,5,'porselen',uv=lambda u,v:(0.409+0.2*u,0.718+0.2*v))   # sıva: gerilmiş boya dokusu iz yapıyordu
    for y in('arka','sag','sol','on'):
        nes('DuvarOn' if y=='on' else 'Esya')
        with duvarda(y,X,Y) as L: kutu(0,-.014,0,2*L,.028,.11,'beyaz_boya'); kutu(0,-.02,.845,2*L,.04,.04,'beyaz_boya',.008,alt=True); kutu(0,-.055,H-.1,2*L,.11,.1,'beyaz_boya',.04,alt=True)
    # ---- pencere: Boğaz, tül iki yana toplanmış, kadife perde, saten farbela
    nes('Esya'); px=-.95
    with duvarda('arka',X,Y), yer(px):
        yuzey(lambda u,v:((u-.5)*2.6,-.012,.98+1.4*v),1,1,'oda:fon'); w,h,z=2.6,1.4,.98; e=.075
        for s in(-1,1): kutu(s*(w/2+e/2),-.045,z-e,e,.09,h+2*e,'beyaz_boya',tane=2)
        for q in(z-e,z+h): kutu(0,-.045,q,w,.09,e,'beyaz_boya',alt=True)
        for u in(-w/6,w/6): kutu(u,-.04,z,.05,.06,h,'beyaz_boya',tane=2)
        kutu(0,-.03,z+h*.74,w,.05,.04,'beyaz_boya',alt=True); kutu(0,-.12,z-e-.03,w+.3,.24,.035,'mermer',alt=True)
        for i in range(17): kutu(-.96+.12*i,-.11,.14,.095,.1,.6,'beyaz_boya',.018,alt=True)               # kalorifer
        for s in(-1,1):
            f=lambda u,v:(s*(1.36-(.34+.18*v**3)*u),-.13-.02*sin(u*2*pi*4),.93+1.5*v); yuzey(f if s<0 else (lambda u,v:f(1-u,v)),10,3,'kes:tul',True)
            f2=lambda u,v:(s*(1.72-(.62*u)*(1-.55*sin(pi*min(1,max(0,(v-.02)/.98)))**2*(v<.99))),-.225-.032*sin(u*2*pi*5)-.02*(1-v),.06+2.46*v); yuzey(f2 if s<0 else (lambda u,v:f2(1-u,v)),20,8,'perde_mavi',True)
            boru([(s*1.74,-.03,1.18),(s*1.7,-.26,1.12),(s*1.5,-.3,1.16),(s*1.36,-.2,1.24)],.016,'yaldiz',6); kure(s*1.56,-.305,1.1,.03,'yaldiz',7,5); torna(s*1.56,-.305,.94,[(.032,0),(.022,.1),(.012,.14)],'pirinc',7)
        for k in range(4):                                                                               # kıvrımlı saten sarkıtma
            x0=-1.72+.86*k; yuzey(lambda u,v:(x0+.86*u,-.27-.05*sin(pi*u)*sin(pi*v)-.012*sin(v*2*pi*4),2.54-(.06+.3*sin(pi*u))*(1-v)-.02),8,8,'saten_krem',uv=lambda u,v:(v,u)); 
        for k in range(5): x0=-1.72+.86*k; torna(x0,-.29,2.2,[(.05,0),(.034,.18),(.02,.31),(0,.32)],'saten_krem',7); torna(x0,-.29,2.14,[(.03,0),(.026,.06),(.01,.075)],'pirinc',6)
        kutu(0,-.2,2.5,3.56,.17,.1,'yaldiz',.02,alt=True,on='oyma'); kutu(0,-.2,2.6,3.6,.2,.025,'yaldiz',.006,alt=True)
    # ---- oturma düzeni
    klasik(-3.02,.76,90,3); klasik(-3.02,-1.12,93,2); klasik(-.95,2.36,0,2); klasik(2.2,.12,-73,1,.7)
    duz(-.62,.12,.012,4.4,2.9,'oda:hali_1',nu=12,nv=8)
    for s in(-1,1):
        with yer(-.62+s*2.2,.12,.012,90*s): [duz(q,-.05,0,1.45,.1,'kes:puskul') for q in(-.725,.725)]
    # ---- orta sehpa: şekerlik, kolonya, çikolata tabağı, kesme cam vazo
    orta_sehpa(-.85,.18,90); z=.452; sekerlik(-.83,.2,z,1.15); kolonya(-.72,-.12,z,25,1.12); torna(-.95,-.2,z,[(.05,0),(.09,.012),(0,.008)],'porselen',14,kapak='tabak'); [kutu(-.95+.034*cos(k*1.6),-.2+.034*sin(k*1.6),z+.012,.028,.02,.014,('koyu','cila')[k%2],.003,rz=k*40) for k in range(6)]
    cicek(-.86,.52,z,.85,'kristal'); [torna(-.99+.24*k,.42-.1*k,z,[(.03,0),(.05,.008),(0,.004)],'krom',10) for k in(0,1)]
    # ---- köşe: fiskos + püsküllü abajur (sol arka)
    with yer(-2.98,2.5,0):
        torna(0,0,0,[(.36,.0),(.33,.35),(.3,.62),(.29,.66),(0,.665)],'saten_krem',20,ger=True,tek=2); dantel(0,0,.668,.86,.86,(.27,.27)); torna(0,0,.676,[(.075,0),(.08,.02),(.03,.05),(.05,.13),(.055,.19),(.02,.26),(.015,.36)],['yaldiz','yaldiz','porselen','porselen','yaldiz','yaldiz'],12)
        torna(0,0,1.02,[(.21,0),(.17,.1),(.11,.24)],'saten_krem',16,ger=True,tek=2); torna(0,0,1.0,[(.212,0),(.212,.025)],'yaldiz',16); [boru([(.208*cos(k*pi/12),.208*sin(k*pi/12),1.0),(.21*cos(k*pi/12),.21*sin(k*pi/12),.945)],.006,'pirinc',3) for k in range(24)]
        with yer(.17,-.14,.676,35,rx=-10): levha('oda:kiz',0,0,.13,.2,kal=.014,yan='yaldiz')
    # ---- vitrinli büfe
    with yer(1.72,2.8,0):
        B=1.86; kutu(0,0,.06,B,.46,.76,'lake',.012,tane=2); kutu(0,0,0,B-.08,.4,.07,'yaldiz'); kutu(0,-.01,.82,B+.08,.53,.045,'mermer',.012,alt=True)
        for i in range(4):
            x=-.69+.46*i; kutu(x,-.235,.12,.42,.025,.66,'lake',.01,alt=True,tane=2)
            for (u,v,w,h) in((0,.17,.32,.018),(0,.72,.32,.018),(-.16,.17,.018,.568),(.16,.17,.018,.568)): kutu(x+u,-.252,v,w,.014,h,'yaldiz',alt=True)
            with yer(x,-.262,.46,rx=90): torna(0,0,0,[(.075,0),(.05,.012),(0,.014)],'yaldiz',10)
            torna(x+(.185 if i%2==0 else -.185),-.265,.46,[(0,0),(.014,.01),(.014,.03),(0,.04)],'pirinc',7)
        for p in(-1,1): torna(p*(B/2-.03),-.22,.06,[(.034,0),(.026,.05),(.03,.4),(.026,.7),(.036,.76)],'yaldiz',8)
        dik(0,.19,1.5,B-.06,1.26,'ayna',nu=2,nv=1,tu=2)
        for a in(-.91,-.31,.31,.91): kutu(a,.0,.865,.05,.38,1.27,'lake',.008,tane=2); kutu(a,-.196,.9,.018,.012,1.2,'yaldiz',alt=True)
        for z in(1.25,1.63): kutu(0,.02,z,B-.02,.32,.016,'krom',alt=True)
        kutu(0,.0,2.12,B+.1,.48,.06,'lake',.02,alt=True); kutu(0,-.236,2.128,B+.06,.012,.04,'yaldiz',alt=True); tac(.86,.26,-.2,2.17,14,.04)
        takim='porselen'
        for q,z in((-.61,1.266),(.61,1.266)):
            for i in range(3): torna(q-.17+.17*i,-.05,z,[(.055,0),(.062,.008),(.022,.011),(.02,.02),(.04,.045),(.043,.07),(0,.055)],takim,9,ger=True)
            for i in range(2):
                with yer(q-.12+.24*i,.13,z,rx=76): torna(0,0,0,[(.05,-.02),(.115,0),(0,-.004)],takim,14,kapak='tabak')
        for q in(-.61,.61):
            for i in range(5): torna(q-.21+.105*i,-.02,1.646,[(.028,0),(.006,.012),(.006,.075),(.032,.105),(.028,.17),(0,.135)],'kristal',8)
        with yer(-.61,0,.866): torna(-.1,0,0,[(.05,0),(.1,.05),(.105,.11),(.06,.17),(.03,.19),(.03,.2),(.014,.22),(0,.235)],takim,12,ger=True); boru([(0.,0,.07),(.05,0,.1),(.075,0,.17)],[.02,.014,.01],takim,6); boru([(-.2,0,.15),(-.26,0,.14),(-.25,0,.06),(-.2,0,.05)],.009,'yaldiz',5); torna(.17,-.02,0,[(.035,0),(.055,.04),(.03,.09),(.04,.1),(0,.095)],takim,9,ger=True)
        for i in range(4): kolonya(.42+.115*i,-.02+.012*(i%2),.866,rnd(-6,6),1.05)                         # dükkândan ayrılmış
        sekerlik(0,-.02,.866,1.35); levha('oda:belge',0,.08,1.45,.44,rx=-6,kal=.02,yan='yaldiz'); torna(-.2,-.05,1.266-.4,[(.03,0),(.04,.05),(.02,.1),(.03,.12),(0,.12)],'lacivert',8)
        for i,q in enumerate((-.14,.0,.14)): torna(q,-.02,1.646,[(.03,0),(.045,.04),(.02,.1),(.035,.15),(0,.14)],('lacivert','kirmizi','lacivert')[i],8,ger=False)
        koli(-.67,-.02,2.18,.48,.34,.27,'koli2',3); koli(.68,.0,2.18,.44,.32,.25,'koli2',-5); 
    # ---- avize
    nes('Lamba')
    with yer(.5,-.15,2.08):
        torna(0,0,.56,[(.03,0),(.11,.04),(.12,.11)],'yaldiz',12); boru([(0,0,.1),(0,0,.58)],.011,'yaldiz',5); torna(0,0,-.12,[(0,0),(.04,.03),(.025,.08),(.075,.15),(.03,.24),(.045,.3),(0,.32)],'yaldiz',10); torna(0,0,.2,[(.17,0),(.18,.012),(.17,.024)],'yaldiz',16)
        for i in range(8):
            a=i*pi/4; c,s=cos(a),sin(a); boru([(.04*c,.04*s,.02),(.17*c,.17*s,-.06),(.29*c,.29*s,-.03),(.33*c,.33*s,.05)],.009,'yaldiz',5); torna(.33*c,.33*s,.05,[(.016,0),(.045,.012),(.047,.018),(.012,.02)],'kristal',8); torna(.33*c,.33*s,.068,[(.012,0),(.012,.05)],'beyaz_boya',6); torna(.33*c,.33*s,.118,[(.01,0),(.021,.022),(.013,.05),(0,.075)],'isik:ampul',7,ger=True)
            for r,z0 in((.33,.045),(.24,-.055),(.175,.2)): b=a+(pi/8 if r!=.33 else 0); torna(r*cos(b),r*sin(b),z0-.075,[(0,0),(.013,.022),(0,.06)],'kristal',5)
            b=a+pi/8; boru([(.175*cos(b),.175*sin(b),.205),(.14*cos(b),.14*sin(b),.3),(.05*cos(b),.05*sin(b),.42)],.007,'kristal',4)
        [torna(.05*cos(k*pi/3),.05*sin(k*pi/3),-.19,[(0,0),(.014,.025),(0,.08)],'kristal',5) for k in range(6)]; kure(0,0,-.2,.036,'kristal',8,6)
    nes('Tavan')
    with yer(.5,-.15,H-.001,rx=180): torna(0,0,0,[(.42,0),(.40,.03),(.33,.035),(.3,.055),(.16,.06),(0,.062)],['beyaz_boya','oyma','beyaz_boya','beyaz_boya','beyaz_boya'],24)   # tavan göbeği
    # ---- duvarlar: aile, dükkân, diploma, saat
    nes('Esya')
    with duvarda('sol',X,Y):
        levha('oda:aile',.76,0,1.83,1.12,kal=.035,yan='yaldiz'); levha('oda:damat',-.12,0,1.8,.4,yan='cila'); levha('oda:kiz',1.66,0,1.82,.38,yan='yaldiz'); levha('oda:dukkan',-1.1,0,1.8,.8,yan='cila')
    with duvarda('sag',X,Y):
        with yer(-1.05,-.03,1.98,rx=90): torna(0,0,0,[(.31,0),(.31,.012),(0,.02)],['yaldiz','yaldiz'],24,kapak='oda:saat')
        levha('oda:belge',-.2,0,1.8,.56,yan='yaldiz'); levha('oda:dukkan',.62,0,1.8,.66,yan='cila')
        kapi(1.95,2.05,.92,'lake','lake',True); nazarlik(1.95,-.06,2.3,.075); kutu(1.28,-.008,1.12,.08,.016,.08,'beyaz_boya',.004,alt=True)
    # ---- kasa kasa dükkân malı (sağ arka köşe)
    gazoz_kasasi(3.2,2.5,0,-86,0,False); gazoz_kasasi(3.2,2.5,.225,-92,1,False); gazoz_kasasi(3.21,2.5,.45,-88,2,False); gazoz_kasasi(3.19,2.51,.675,-94,0)
    koli(3.1,1.93,0,.6,.44,.42,'koli1',-88); koli(3.12,1.95,.42,.54,.4,.36,'koli3',-95); koli(3.14,1.91,.78,.5,.36,.32,'koli1',-82); dantel(3.14,1.91,1.1,.46,.46,(.18,.25)); cicek(3.14,1.91,1.105,.7,'porselen')   # kolinin üstüne de dantel
    torna(3.12,1.36,0,[(.17,0),(.21,.16),(.2,.36),(.15,.44),(.05,.47),(.07,.53),(0,.52)],'cuval',12); torna(2.72,2.42,0,[(.0,0)]+[(.13,0),(.14,.02),(.14,.3),(.12,.33),(0,.33)],'pirinc',14)
    gazoz_kasasi(3.2,-.5,0,-88,1,False); gazoz_kasasi(3.21,-.5,.225,-94,2,False); gazoz_kasasi(3.2,-.49,.45,-86,1); koli(3.14,-1.02,0,.56,.42,.4,'koli3',-93); koli(3.15,-1.0,.4,.5,.38,.34,'koli1',-86)
    with yer(3.13,-1.0,.74,-90): [urun(-.17+.17*i,-.08,0,(0,8,17)[i]) for i in range(3)]; [urun(-.13+.17*i,.08,0,(2,4)[i]) for i in range(2)]
    with yer(2.945,-1.0,.63,-86): levha('oda:elsurme',0,0,0,.4,rx=-3,kal=.004,yan='sari')
    # ---- Kadir'in yanı: küçük sehpa, dantel, veresiye defteri, çay
    with yer(2.5,-.62,0,-73): torna(0,0,0,[(.16,0),(.17,.02),(.05,.05),(.025,.12),(.045,.26),(.025,.4),(.06,.5),(0,.5)],'yaldiz',10); torna(0,0,.5,[(.2,0),(.215,.012),(.2,.025),(0,.025)],'mermer',18); dantel(0,0,.527,.36,.36); bardak(.07,-.05,.53,1.1); kutu(-.07,.04,.53,.14,.19,.018,'lacivert',.003,14); boru([(-.02,-.03,.553),(-.1,.09,.553)],.004,'sari',5,True)
    saksi(-3.18,-2.74,0,1.15,'porselen'); saksi(3.12,-2.72,0,.95,'porselen')
    duz(2.75,-1.95,.014,.62,1.0,'kadife_mavi'); duz(2.75,-1.95,.0125,.68,1.06,'pirinc')
    for i,(x,y,r,m) in enumerate(((2.86,-2.68,4,'lacivert'),(2.52,-2.74,-7,'kirmizi'),(2.18,-2.7,10,'lacivert'))):   # misafir terliği
        for s in(-.055,.055):
            with yer(x+s,y,0,r): kutu(0,0,0,.088,.26,.018,m,.006); yuzey(lambda u,v:(.046*cos(pi*(1-u)),.115-.11*v-.12,.018+.052*sin(pi*u)*(.75+.25*v)),5,2,m,True)
    with yer(-2.45,-2.6,0,12): [torna(.2*p,.2*r,0,[(.02,0),(.03,.05),(.018,.09),(.034,.13)],'yaldiz',7) for p in(-1,1) for r in(-1,1)]; kutu(0,0,.12,.52,.52,.06,'yaldiz',.012,on='oyma'); yastik(0,0,.27,.54,.54,.24,'kapitone_mavi',us=.22,sis=.12,k=4,kes=('alt',))
    # ---- ön duvar (gezinirken görünür)
    nes('DuvarOn')
    with duvarda('on',X,Y):
        levha('oda:aile',1.9,0,1.75,.7,yan='yaldiz'); nazarlik(-2.6,0,1.9,.09)
        with yer(0,-.2,0): kutu(0,0,.76,1.3,.36,.04,'mermer',.01,alt=True); yuzey(lambda u,v:((u-.5)*1.24,-.17,.64-.05*sin(pi*u*2)**2*(1-v)+.12*v),12,1,'oyma',tu=2); [boru([(p*.54,-.12,0),(p*.5,-.08,.12),(p*.5,-.1,.4),(p*.56,-.14,.68)],[.026,.018,.024,.036],'yaldiz',7) for p in(-1,1)]; kutu(0,0,.1,1.0,.24,.025,'yaldiz',alt=True); cicek(-.4,.02,.8,1.0,'kristal'); kolonya(.36,0,.8,-10,1.1)
        with yer(0,-.012,1.0): kutu(0,0,0,.94,.03,1.2,'yaldiz',.012,alt=True); dik(0,-.017,.6,.8,1.06,'ayna'); tac(.94,.2,-.03,1.18,14,.03)
    return dict(oturan=('oyuncu_otur','emre','halime','saban','nurten','kadir','rustem','ozan'),lamba=[((.5,-.15,1.95),(.98,.84,.62),.3),((-.95,2.75,1.75),(.50,.56,.64),.55),((-2.98,2.5,1.0),(.36,.27,.16),.1),((-1.5,-1.2,2.3),(.34,.31,.27),.5)])
def _kadir_nokta():
    """Oturma ve durma yerleri, Blender düzleminde (x, y, dönüş)."""
    def k(x,y,rz,u): a=R(rz); return x+u*cos(a),y+u*sin(a),rz
    g=AR; return dict(oyuncu_otur=k(-3.02,-1.12,93,g/2),emre=k(-3.02,-1.12,93,-g/2),halime=k(-3.02,.76,90,-g),saban=k(-3.02,.76,90,0),nurten=k(-3.02,.76,90,g),kadir=k(2.2,.12,-73,0),rustem=k(-.95,2.36,0,-g/2),ozan=k(-.95,2.36,0,g/2),**{'elif':(1.12,1.35,-47)},giris=(2.85,-1.95,-90))
KAMERA=dict(ic_kadir=(.7,-5.35,2.15,-9,10.6,50))                                                        # x, y, z, sola dönüş, eğim, dikey görüş
def nokta_yaz():
    """ic_kadir satırlarını ic_noktalar.json'a koyar; öteki mekânların satırlarına dokunmaz."""
    yol=os.path.join(KOK,'Assets/Resources/Data/ic_noktalar.json'); s=open(yol,encoding='utf-8').read(); f=lambda v:round(v,3)+0.0
    L=[dict(ad=a,x=f(-x),y=0,z=f(-y),ry=f(-rz)) for a,(x,y,rz) in _kadir_nokta().items()]; x,y,z,d,e,v=KAMERA['ic_kadir']; L.append(dict(ad='kamera',x=f(-x),y=z,z=f(-y),ry=f(-180+d),rx=e,fov=v))
    blok=' {"ad":"ic_kadir","noktalar":[\n'+',\n'.join('  '+json.dumps(q) for q in L)+'\n ]}'; i=s.find(' {"ad":"ic_kadir"')
    if i<0: j=s.rindex(']}'); y_=s[:j].rstrip()+',\n'+blok+'\n'+s[j:]
    else: j=s.index('\n ]}',i)+4; y_=s[:i]+blok+s[j:]
    json.loads(y_)
    if y_!=s: open(yol,'w',encoding='utf-8').write(y_)
    NOKTA['ic_kadir']={q['ad']:q for q in L}
# ================================================================ çalıştır
BOY=dict(ic_kahvehane=(4.5,3.5,3.2),ic_hala=(3.75,3.,2.8),ic_bakkal=(3.,2.5,2.9),ic_kadir=(3.5,3.1,2.75))
IKINCI=dict(ic_kahvehane=((3.9,-3.1,1.9),(-2.2,2.0,1.1),62),ic_hala=((-3.3,-2.6,1.75),(1.6,1.7,.95),64),ic_dugun=((-8.2,-5.9,2.3),(2.2,3.2,1.2),62),ic_bakkal=((2.2,-2.3,1.75),(-1.6,1.3,1.1),66),ic_kadir=((2.6,-2.7,1.6),(-1.3,1.5,1.0),66),sahne_sinir=((8.6,15.5,3.2),(-2.2,-6.5,2.2),52))
def main():
    arg=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; hizli='--hizli' in arg; ad_=[a for a in arg if a[0]!='-'] or list(BOY)+['ic_dugun','sahne_sinir']
    if 'ic_kadir' in ad_: nokta_yaz()
    for ad in ad_:
        bpy.ops.wm.read_factory_settings(use_empty=True); NES.clear(); T[:]=[M.Identity(4)]; ODA[0]=ad; G.seed(11); B=globals()[ad](); oda_ad=ad if ad!='sahne_sinir' else 'ic_sinir'; I=Isik(B['lamba'],isin=16 if hizli else 40,**B.get('ek',{}))
        if ad in BOY: kabuk_pisir(oda_ad,*BOY[ad],I)
        else:
            im=bpy.data.images.load(f'{IS}/ham_{oda_ad}.png'); n=im.size[0]; a=np.empty(n*n*4,'f4'); im.pixels.foreach_get(a); yaz_png(a.reshape(n,n,4)[::-1],f'{DOKU}/{oda_ad}.png')
        obs=kur(I); print(ad,'üçgen',ucgen(),'malzeme',sorted({m for o in NES.values() for m in o.m}),{o.ad:sum(len(f)-2 for f in o.f) for o in NES.values()}); otur_denetle(B['oturan']); fbx(ad,obs)
        if '--fbx' in arg: continue                                         # önizlemesiz
        ic=ad!='sahne_sinir'
        for q in ('DuvarOn','Tavan'):
            if bpy.data.objects.get(q): bpy.data.objects[q].hide_render=True
        k,h,f=oyun_kamerasi(); L=[] if not ic else [((s*2.2*(1.7 if ad=='ic_dugun' else 1),0,2.6*(1.7 if ad=='ic_dugun' else 1)),150 if ad=='ic_dugun' else 45) for s in(-1,1)]
        cek(f'{ONIZ}/ic_{ad.removeprefix("ic_")}_1kamera.jpg',k,h,f,ic=ic,lamba=L,px=(900,506) if hizli else (1280,720),ornek=8 if hizli else 16); k,h,f=IKINCI[ad]; cek(f'{ONIZ}/ic_{ad.removeprefix("ic_")}_2aci.jpg',k,h,f,ic=ic,lamba=L,px=(900,506) if hizli else (1280,720),ornek=8 if hizli else 16)
if __name__=='__main__': main()
