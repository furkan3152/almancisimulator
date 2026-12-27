"""Mahalle düzeni için ek sokak eşyaları: esyalar.py kitini, atlasını ve dışa aktarımını kullanır (yeşil: mahalle_yaprak.py).
bl.sh -b -P Tools/blender/mahalle_esya.py -- uret [ad ...]      -> Assets/Models/Esya/<ad>.fbx
bl.sh -b -P Tools/blender/mahalle_esya.py -- onizle KLASOR      -> duz_esya_*.jpg"""
import sys, os, math, json
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import esyalar as E, esy_kit
from esyalar import M, V, KAY, cs, bardak, simitt, setattr_renk
ESYA = {}
def esya(**ay):
    def f(g): ESYA[g.__name__[2:]] = (g, ay); return g
    return f
def hucre(ad, ana, u0, v0, u1, v1):
    """atlas hücresinin bir parçası"""
    k = KAY[ana]; w, h = k['u1']-k['u0'], k['v1']-k['v0']; KAY[ad] = dict(k, u0=k['u0']+w*u0, v0=k['v0']+h*v0, u1=k['u0']+w*u1, v1=k['v0']+h*v1)
YES = json.load(open(E.KOK+'/Tools/harita/mahalle_yesil.json')); [KAY.__setitem__('_'+k, dict(d='seh_yesil_kes', u0=a, v0=b, u1=c, v1=d, m=1, o=(d-b)/(c-a))) for k, (a, b, c, d) in YES.items()]
_mz = E.malzeme
def malzeme(d):
    m = _mz(d)
    if d.startswith('seh_'): [setattr(n, 'image', E.bpy.data.images.load(E.KOK+'/Assets/Textures/seh/'+d+'.png', check_existing=True)) for n in m.node_tree.nodes if n.type == 'TEX_IMAGE']
    return m
E.malzeme = malzeme; esy_kit.malzeme = malzeme
def cay(m, x, y, z): m.torna([(.034, 0), (.021, .035), (.026, .072)], 'dem', (x, y, z), 6, kapali=False); m.torna([(.048, .001), (0, .001)], 'emaye_beyaz', (x, y, z), 6, kapali=False)
def iskemle(m, x, y, rz, hasir=True, renk='ceviz'):
    """hafif hasır kahve iskemlesi; sırtı +y"""
    with m.yerde((x, y, 0), (0, 0, rz)):
        for a in (-1, 1):
            m.kutu((.036, .036, .44), (a*.17, -.17, 0), renk, at='-z +z', dar=(.9, .9)); m.kutu((.036, .036, .88), (a*.17, .17, 0), renk, at='-z', kay=(0, .07)); m.kutu((.022, .32, .03), (a*.17, 0, .20), renk, at='-z -y +y')
        m.kutu((.42, .41, .035), (0, 0, .425), renk, yuz={'+z': '#hasir'} if hasir else {}); m.kutu((.32, .02, .07), (0, .212, .56), renk, rot=(-5, 0, 0), at='-z -x +x'); m.kutu((.36, .02, .13), (0, .232, .72), renk, rot=(-5, 0, 0), at='-x +x'); m.kutu((.32, .022, .028), (0, -.17, .16), renk, at='-x +x -z')
def tabure(m, x, y, rz, renk='tahta_boz'):
    with m.yerde((x, y, 0), (0, 0, rz)):
        [m.kutu((.03, .03, .39), (a*.13, b*.13, 0), renk, at='-z +z', kay=(-a*.01, -b*.01)) for a in (-1, 1) for b in (-1, 1)]; m.kutu((.33, .33, .05), (0, 0, .38), 'cuval', yuz={'+z': '#hasir'})
def masa(m, w, h, ust='masa_ust', renk='ceviz'):
    m.kutu((w, w, .035), (0, 0, h-.035), renk, yuz={'+z': ust}); m.kutu((w-.12, w-.12, .08), (0, 0, h-.115), renk, at='+z -z'); [m.kutu((.05, .05, h-.03), (a*(w/2-.08), b*(w/2-.08), 0), renk, at='-z +z') for a in (-1, 1) for b in (-1, 1)]

# ------------------------------------------------------------------ oturma takımları
@esya(uzak=.45, kir=.3)
def e_masa_kahve():
    """Çınar altı kahve takımı: masa, dört hasır iskemle, çaylar, tavla."""
    m = M(201); masa(m, .78, .74); z = .741; m.kutu((.44, .23, .045), (-.05, .03, z), 'ceviz', yuz={'+z': '#tavla_ic'}); [cay(m, x, y, z) for x, y in ((.29, -.22), (-.30, .27), (.27, .26))]; m.torna([(.05, 0), (.055, .018), (.044, .006), (0, .006)], 'lak_siyah', (.31, .02, z), 7, kapali=False)
    for x, y, r in ((.03, -.74, 176), (.76, .05, -84), (-.80, -.06, 97), (-.06, .80, -9)): iskemle(m, x, y, r)
    return m
@esya(uzak=.45, kir=.3)
def e_masa_cay():
    """Rıhtım çay ocağı takımı: alçak tahta masa, kareli örtü, tabureler, simit."""
    m = M(202); masa(m, .62, .56, 'ekose', 'tahta_mavi'); z = .561; [cay(m, x, y, z) for x, y in ((.20, -.15), (-.21, .12), (.12, .22))]; simitt(m, (-.08, -.14, z+.016), None, .058, .017, 9, 4)
    for x, y, r in ((.62, .10, 8), (-.60, -.14, 21), (.06, -.66, -6), (-.10, .64, 14)): tabure(m, x, y, r, 'tahta_mavi')
    return m
@esya(uzak=.4, kir=.3)
def e_kapi_onu():
    """Kapı önü sohbeti: iki iskemle, minder, tabure üstünde çay ve çekirdek; yerde terlik."""
    m = M(203); iskemle(m, -.52, 0, 8, renk='mese'); iskemle(m, .55, .02, -14, renk='tahta_yesil'); m.kutu((.36, .34, .05), (-.52, -.01, .46), 'basma', rot=(0, 0, 8), dar=(.93, .93)); m.kutu((.36, .34, .05), (.55, 0, .46), 'kilim', rot=(0, 0, -14), dar=(.93, .93)); tabure(m, 0, -.26, 12)
    cay(m, -.08, -.32, .431); cay(m, .10, -.20, .431); m.torna([(.03, 0), (.065, .028), (0, .012)], 'emaye_turkuaz', (.06, -.36, .431), 7, kapali=False)
    for x in (-.44, -.31): m.kutu((.085, .235, .022), (x, -.45, 0), 'pl_mavi', rot=(0, 0, 6)); m.kutu((.09, .085, .028), (x, -.50, .022), 'pl_mavi', rot=(0, 0, 6), dar=(.8, .7))
    return m
@esya(uzak=.5, kir=.4)
def e_piknik_masa():
    """Belediye piknik masası."""
    m = M(204); d = 'tahta_boz'
    for i in range(4): m.kutu((1.75, .165, .04), (0, -.27+i*.18, .72), d)
    for s in (-1, 1):
        [m.kutu((1.75, .13, .04), (0, s*(.66+i*.145), .43), d) for i in (0, 1)]
        for x in (-.62, .62): m.kutu((.07, .05, .80), (x, s*.55, 0), 'demir', rot=(s*28, 0, 0), at='-z')
    for x in (-.62, .62): m.kutu((.06, 1.56, .07), (x, 0, .36), 'demir'); m.kutu((.06, .72, .06), (x, 0, .66), 'demir')
    return m

# ------------------------------------------------------------------ ağaçlar
@esya(uzak=.7)
def e_agac_cam():
    """Fıstık çamı: yüksek gövde, şemsiye taç; göz hizasında deniz açık kalır."""
    m = M(211); q = m.q; g = 'servi_kabuk'; m.boru([(0, 0, -.05), (.02, 0, .25), (.12, .03, 2.2), (.10, -.02, 4.4), (.02, .02, 6.3)], [.30, .215, .175, .15, .10], g, 7, uc=False, ton=(1.15, .92, .78))
    for a, r, z in ((20, 1.75, 6.95), (95, 1.6, 7.0), (165, 1.8, 6.9), (240, 1.65, 7.0), (310, 1.75, 6.95)): x, y = cs(a, r); m.boru([(.08, 0, 5.0+(a % 40)*.02), (x*.5, y*.5, 6.05), (x, y, z)], [.075, .055, .025], g, 4, uc=False, ton=(1.1, .9, .78))
    m.merkez = ((0, 0, 5.2), (.5, .5, 1.)); T = []
    for R, n, z in ((.25, 3, 7.75), (1.0, 7, 7.55), (1.8, 11, 7.25), (2.5, 15, 6.85)):
        for k in range(n): a = 360*(k+.5*(n % 2))/n+q.uniform(-9, 9); T.append((*cs(a, R+q.uniform(-.14, .14)), z+q.uniform(-.10, .10), a, R))
    for i, (x, y, z, a, R) in enumerate(T):                      # dışa yatık fırça kümeleri, altta gölge kat
        s = q.uniform(1.0, 1.22); f = m.kart(1.55*s, 1.08*s, (x, y, z-.42), '#_cam%d' % (i % 2+1), (-12-R*11+q.uniform(-10, 10), q.uniform(-10, 10), a+90+q.uniform(-25, 25))); b = q.uniform(.86, 1.); [setattr_renk(m, l, b*(.70 if l.vert.co.z < z-.12 else 1.)) for h in f for l in h.loops]
        if R > .9: f = m.kart(1.5*s, 1.05*s, (x*.86, y*.86, z-.40), '#_cam%d' % ((i+1) % 2+1), (-58+q.uniform(-10, 10), q.uniform(-14, 14), a+90+q.uniform(-30, 30))); [setattr_renk(m, l, .62*b) for h in f for l in h.loops]
    return m
@esya(uzak=.7)
def e_agac_erguvan():
    """Erguvan: çok gövdeli, alçak, pembe taç (Boğaz ilkbaharı)."""
    m = M(212); q = m.q; g = 'servi_kabuk'; U = []
    for a, r, z in ((10, .85, 2.7), (130, .95, 2.55), (250, .8, 2.85), (70, .25, 3.2)): x, y = cs(a, r); m.boru([(*cs(a, .06), -.05), (x*.30, y*.30, .9), (x*.62, y*.62, 1.75), (x, y, z)], [.13, .085, .062, .03], g, 5, uc=False, ton=(.62, .55, .56)); U.append((x, y, z))
    m.merkez = ((0, 0, 2.3), (1, 1, 1)); T = []
    for x, y, z, r, n in ((0, 0, 3.75, .85, 10), (.95, .1, 3.05, .85, 11), (-.75, .8, 3.0, .85, 11), (-.35, -.9, 3.1, .85, 11), (.5, .75, 3.3, .65, 6), (.55, -.7, 3.3, .65, 6), (-.95, -.1, 3.25, .65, 6)):
        for k in range(n): u = 1-2*(k+.5)/n*.86; a = k*137.5+z*70; s = math.sqrt(max(0, 1-u*u)); T.append((x+r*.8*s*math.cos(math.radians(a)), y+r*.8*s*math.sin(math.radians(a)), z+r*.62*u, a))
    for x, y, z, a in T: s = q.uniform(1.0, 1.28); f = m.kart(s, s*.86, (x, y, z-s*.42), '#_erg%d' % q.choice((1, 2)), (q.uniform(-38, 38), q.uniform(-38, 38), a+90+q.uniform(-30, 30))); d = math.sqrt(x*x+y*y+(z-2.9)**2); b = min(1, max(.60, .54+.36*d)); [l.__setitem__(m.rn, (b, b*.95, b, 1)) for h in f for l in h.loops]
    return m

# ------------------------------------------------------------------ meydan
@esya(uzak=.8, kir=.5)
def e_cesme():
    """Mahalle çeşmesi: iki yüzlü taş gövde, çini ayna, pirinç musluk, yalak, kurşun külah."""
    m = M(221); t = (1.0, .95, .84); w, d, h = 1.7, .95, 2.35; b = 'beton'; m.kutu((w+1.0, d+1.7, .14), (0, 0, 0), b, ton=(.86, .83, .76)); m.kutu((w+.16, d+.16, .22), (0, 0, .14), b, ton=t); m.kutu((w, d, h-.36), (0, 0, .36), b, ton=t, at='-z')
    m.kutu((w+.14, d+.14, .10), (0, 0, h), b, ton=t); m.kutu((w+.36, d+.36, .10), (0, 0, h+.10), b, ton=t); m.kutu((w+.62, d+.62, .06), (0, 0, h+.20), 'galvaniz', ton=(.62, .68, .72)); m.kutu((w+.62, d+.62, .52), (0, 0, h+.26), 'galvaniz', dar=(.30, .04), ton=(.62, .68, .72), at='-z'); m.torna([(.05, 0), (.075, .10), (.03, .18), (.02, .34), (0, .42)], 'pirinc', (0, 0, h+.76), 7, kapali=False)
    for s in (-1, 1):
        with m.yerde((0, 0, 0), (0, 0, 0 if s < 0 else 180)):
            y = -d/2; n = 8; A = [(.52*math.cos(math.pi*k/n), 1.50+.42*math.sin(math.pi*k/n)*(1.12 if k == n//2 else 1)) for k in range(n+1)]; P = [(-.52, .62)]+[(.52, .62)]+A[:-1]+[A[-1]]
            m.prizma([(.52, .62)]+A+[(-.52, .62)], .02, (0, y-.012, 0), 'fayans')     # çini ayna
            for (x0, z0), (x1, z1) in zip(A, A[1:]): k = 1.17; Q = [(x0, z0), (x0*k, 1.50+(z0-1.50)*k), (x1*k, 1.50+(z1-1.50)*k), (x1, z1)]; m.prizma(Q[::-1], .10, (0, y-.05, 0), b, ton=(1.05, 1, .9))
            for a in (-1, 1): m.kutu((.10, .10, .90), (a*.565, y-.05, .60), b, ton=(1.05, 1, .9), at='-z +z')
            m.pano(.74, .30, (0, y-.012, 2.16), 'saten', ton=(.92, .90, .84)); [m.kutu((.60-.06*i, .006, .022), (0, y-.016, 2.23-.055*i), 'pl_siyah', at='+y') for i in range(3)]        # kitabe
            m.torna([(.05, 0), (.05, .015), (.022, .03), (.020, .13), (0, .13)], 'pirinc', (0, y-.02, .98), 7, rot=(90, 0, 0), kapali=False); m.boru([(0, y-.13, .985), (0, y-.15, .90)], .016, 'pirinc', 5); m.kutu((.10, .018, .018), (0, y-.11, 1.015), 'pirinc')
            m.kutu((1.30, .58, .46), (0, y-.36, .14), b, ton=(.95, .91, .82), dar=(1.04, 1.06), at='-z +z'); m.kutu((1.10, .40, .30), (0, y-.35, .28), b, ton=(.6, .6, .56), at='-z +z -y'); m.pano(1.12, .42, (0, y-.35, .50), 'cam_pencere', (-90, 0, 0), ton=(.7, 1, 1))
            for p, q, r, u in ((-.655, 0, .10, .60), (.655, 0, .10, .60), (0, -.255, 1.38, .10), (0, .25, 1.38, .10)): m.kutu((r, u, .05), (p, y-.36+q, .59), b, ton=(1, .96, .86))
    return m
@esya(uzak=.5, kir=.3)
def e_cicekci():
    """Çiçekçi tezgâhı: üç basamak, kovalarda çiçek, çizgili tente, fiyat kartları."""
    m = M(222); q = m.q; w = 2.4; d = 'tahta_yesil'
    for i, (y, h) in enumerate(((-.50, .28), (-.10, .58), (.30, .88))): m.kutu((w, .42, .04), (0, y, h), d); m.kutu((w, .02, .26), (0, y-.18, h-.26), d, at='-z +z'); [m.kutu((.05, .36, h), (s*(w/2-.03), y, 0), d, at='-z +z') for s in (-1, 1)]
    for s in (-1, 1): m.boru([(s*(w/2-.02), .52, 0), (s*(w/2-.02), .52, 2.35)], .022, 'galvaniz', 5); m.boru([(s*(w/2-.02), -.78, .0), (s*(w/2-.02), -.78, 2.02)], .022, 'galvaniz', 5)
    H = [[(-w/2-.12+(w+.24)*j/2, y, z) for j in range(3)] for y, z in ((-.95, 1.80), (-.95, 1.98), (.58, 2.38))]; m.orgu(H, '#tente_yb', cift=1); m.merkez = ((0, 0, .2), (.4, .6, 1)); n = 0
    for y, h, k in ((-.50, .32, 5), (-.10, .62, 5), (.30, .92, 4)):
        for i in range(k):
            x = (-w/2+.27)+(w-.54)*i/(k-1); c = ('galvaniz', 'pl_mavi', 'boya_krem', 'pl_kirmizi')[n % 4]; m.torna([(.085, 0), (.125, .22)], c, (x, y, h), 7, kapali=False); t = ((1, 1, 1), (1, .95, .55), (.95, .72, 1), (1, 1, 1))[(n*3) % 4]; ad = ('#begonvil', '#sardunya', '#begonvil', '#sardunya')[(n*7+i) % 4]
            for a in (0, 90): f = m.kart(.46, .42, (x, y, h+.12), ad, (q.uniform(-10, 10), 0, a+35*n)); [l.__setitem__(m.rn, tuple(v*(.62 if l.vert.co.z < h+.2 else 1) for v in t)+(1,)) for g in f for l in g.loops]
            if i % 2 == 0: m.pano(.13, .09, (x+.12, y-.205, h-.02), '#fiyat%d' % (n % 8))
            n += 1
    m.kutu((.32, .32, .40), (w/2+.32, -.2, 0), 'tahta_boz'); m.torna([(.13, 0), (.13, .32)], 'yaprak_y', (w/2+.32, -.2, .40), 8, kapali=False); return m
@esya(uzak=.4, kir=.4)
def e_saksi_grup():
    """Kapı önü saksıları: yağ tenekesi, iki toprak saksı, yoğurt kovası."""
    m = M(223); q = m.q; m.merkez = ((0, 0, -.2), (1, 1, 1)); m.kutu((.22, .22, .30), (-.40, .02, 0), 'boya_sari', at='-z +z'); m.kutu((.225, .225, .11), (-.40, .02, .10), 'boya_kirmizi', at='-z +z'); m.pano(.21, .21, (-.40, .02, .28), 'toprak', (-90, 0, 0)); L = [(-.40, .02, .28, .50, 'sardunya')]
    for x, y, r, h, w, d in ((-.07, -.05, .115, .22, .40, 'cali1'), (.22, .05, .15, .27, .56, 'begonvil')): m.torna([(r*.68, 0), (r, h*.82), (r*1.13, h*.82), (r*1.13, h), (r*.9, h-.02), (0, h-.02)], ['terakota']*4+['toprak'], (x, y, 0), 8, kapali=False); L.append((x, y, h, w, d))
    m.torna([(.09, 0), (.105, .17), (0, .165)], ['pl_beyaz', 'toprak'], (.50, -.04, 0), 8, kapali=False); L.append((.50, -.04, .17, .36, 'sardunya'))
    for x, y, z, w, d in L: [[setattr_renk(m, l, .6 if l.vert.co.z < z+.06 else 1) for h in m.kart(w, w*.88, (x, y, z-.03), '#'+d, (q.uniform(-12, 12), 0, 180*k/3+15)) for l in h.loops] for k in range(3)]
    return m

@esya(uzak=.6, kir=.4)
def e_tarh():
    """Park çiçek tarhı: alçak taş bordür, toprak, sıra sıra renkli çiçek."""
    m = M(224); q = m.q; n = 12; e = lambda k, r, z: (2.0*r*math.cos(2*math.pi*k/n), .85*r*math.sin(2*math.pi*k/n), z); m.orgu([[e(k, r, z) for k in range(n+1)] for r, z in ((1.10, -.32), (1.06, .16), (.94, .17), (.93, .10))], 'beton', ton=(1.05, 1, .92)); m.orgu([[e(k, r, z) for k in range(n+1)] for r, z in ((.94, .10), (.02, .17))], 'toprak')
    for R, c, g, t in ((.80, 11, 'sardunya', (1, 1, 1)), (.48, 7, 'begonvil', (1, .95, .95)), (.14, 3, 'begonvil', (1, 1, 1))):
        for k in range(c): a = 360*(k+.5*(c % 2))/c; x, y = cs(a, 1); w = q.uniform(.50, .62)*(1.12 if R < .3 else 1); f = m.kart(w, w*.82, (2*R*x, .85*R*y, .08), '#'+g, (q.uniform(-14, 14), 0, a+90+q.uniform(-50, 50))); [l.__setitem__(m.rn, tuple(v*(.6 if l.vert.co.z < .2 else 1) for v in t)+(1,)) for h in f for l in h.loops]
    return m

# ------------------------------------------------------------------ çamaşır (hafif çeşit)
def bez(m, x0, w, h, dok, z, ton=None, dal=.03, n=3):
    a = lambda j: x0-w/2+w*j/n; m.orgu([[(a(j), dal*math.sin(j*1.9+i*1.1+x0*3)*(1-i), z(a(j))-h*(1-i)) for j in range(n+1)] for i in (0, 1)], dok, cift=1, ton=ton)
@esya()
def e_camasir_balkon():
    """Balkon çamaşırlığı: katlanır tel askı."""
    m = M(232); [m.boru([(s*.62, -.20, 0), (s*.62, .20, .86)], .010, 'galvaniz', 3) for s in (-1, 1)]; [m.boru([(s*.62, .20, 0), (s*.62, -.20, .86)], .010, 'galvaniz', 3) for s in (-1, 1)]; [m.boru([(-.62, y, .86), (.62, y, .86)], .006, 'galvaniz', 3) for y in (-.2, .2)]
    for x, y, w, h, d in ((-.36, -.2, .42, .50, '#havlu'), (.12, -.2, .38, .42, 'pl_kirmizi'), (.46, -.2, .20, .34, 'saten'), (-.1, .2, .9, .62, '#carsaf')):
        with m.yerde((0, y, 0)): bez(m, x, w, h, d, lambda x: .865, n=2)
    return m

# ------------------------------------------------------------------ düğün
def gul(m, x, y, z, r, ad, rz, t=(1, 1, 1), rx=0): f = m.kart(r*2, r*1.8, (x, y, z-r*.9), ad, (rx, 0, rz)); [l.__setitem__(m.rn, (*t, 1)) for g in f for l in g.loops]
@esya(uzak=.4)
def e_celenk():
    """Üç ayaklı düğün çelengi, saten kuşaklı."""
    m = M(242); q = m.q; m.boru([(-.42, -.05, 0), (0, .05, 2.05)], .016, 'mese', 4); m.boru([(.42, -.05, 0), (0, .05, 2.05)], .016, 'mese', 4); m.boru([(0, .55, 0), (0, .06, 1.95)], .016, 'mese', 4)
    m.halka(.46, .085, (0, -.06, 1.36), 'yaprak_y', 12, 4, rot=(90, 0, 0)); m.merkez = ((0, .5, 1.36), (1, 1, 1))
    for k in range(13): a = 2*math.pi*k/13; gul(m, .46*math.cos(a), -.16-.012*(k % 3), 1.36+.46*math.sin(a), .19, '#_erg%d' % (k % 2+1), q.uniform(-14, 14), (1, 1, 1) if k % 2 else (.92, .60, .72), q.uniform(-12, 12))
    for k in range(5): a = 2*math.pi*k/5; gul(m, .2*math.cos(a), -.12, 1.36+.2*math.sin(a), .17, '#_erg1', q.uniform(-14, 14), (1, .8, .85))
    m.kutu((1.14, .012, .20), (0, -.215, 1.24), 'saten', rot=(0, 14, 0), yuz={'-y': '#_kusak'}); [m.kutu((.16, .010, .46), (s*.10, -.205, .52), 'kadife', rot=(0, s*7, 0)) for s in (-1, 1)]; return m
hucre('_kusak', 'mutluluklar', .10, .08, .90, .92)

# ------------------------------------------------------------------ park
@esya(uzak=1., kir=.4)
def e_kamelya():
    """Belediye kamelyası: altı direk, piramit çatı, içeride masa ve sedir."""
    m = M(251); R = 1.95; n = 6; P = [cs(60*k+30, R) for k in range(n)]; a = 'mese'; m.torna([(R+.25, -.22), (R+.25, .14), (0, .14)], ['beton', 'beton'], n=6, faz=.5, kapali=False)
    for i, (x, y) in enumerate(P):
        m.kutu((.12, .12, 2.25), (x, y, .14), a, at='-z +z', rot=(0, 0, 60*i+30)); X, Y = P[(i+1) % n]; c = ((x+X)/2, (y+Y)/2); L = math.dist((x, y), (X, Y)); r = math.degrees(math.atan2(Y-y, X-x)); m.kutu((L, .07, .12), (*c, 2.27), a, rot=(0, 0, r))
        if i == 4: continue                                     # giriş
        m.kutu((L-.1, .06, .07), (*c, .98), a, rot=(0, 0, r)); [m.kutu((.05, .035, .40), (c[0]+(X-x)*u, c[1]+(Y-y)*u, .60), a, rot=(0, 0, r), at='-z +z') for u in (-.3, -.1, .1, .3)]; k = .86; m.kutu((L*k, .40, .05), (c[0]*k, c[1]*k, .57), 'tahta_boz', rot=(0, 0, r)); m.kutu((L*k-.3, .05, .43), (c[0]*k, c[1]*k, .14), a, rot=(0, 0, r), at='-z +z')
    m.torna([(R+.50, 2.36), (R+.50, 2.44), (.22, 3.35), (0, 3.55)], ['mese', 'terakota', 'terakota'], n=6, faz=.5, kapali=False, ton=(.80, .66, .58)); m.torna([(R+.49, 2.365), (.2, 3.28)], 'tahta_boz', n=6, faz=.5, kapali=False, ton=(.55, .5, .45)); m.kutu((.9, .9, .05), (0, 0, .82), 'tahta_boz'); m.kutu((.16, .16, .68), (0, 0, .14), a, at='-z +z'); cay(m, .2, .15, .87); cay(m, -.2, -.1, .87); return m
@esya(uzak=.6, kir=.3)
def e_salincak():
    """İki kişilik salıncak."""
    m = M(252); [m.boru([(s*1.55, y, 0), (s*1.38, 0, 2.35)], .038, 'boya_kirmizi', 6) for s in (-1, 1) for y in (-.85, .85)]; m.boru([(-1.45, 0, 2.35), (1.45, 0, 2.35)], .042, 'boya_sari', 6); [m.boru([(s*1.49, -.5, .95), (s*1.49, .5, .95)], .024, 'boya_kirmizi', 5) for s in (-1, 1)]
    for c, e in ((-.62, .10), (.62, -.22)): [m.boru([(c+s*.22, 0, 2.33), (c+s*.22, e, .52)], .008, 'galvaniz', 3, uc=False) for s in (-1, 1)]; m.kutu((.50, .19, .035), (c, e, .49), 'boya_mavi', rot=(e*30, 0, 0))
    return m
@esya(uzak=.6, kir=.3)
def e_kaydirak():
    """Çocuk kaydırağı: kule, merdiven, sarı oluk."""
    m = M(253); [m.boru([(x, y, 0), (x, y, 2.45 if y else 1.0)], .035, 'boya_mavi', 5) for x in (-.45, .45) for y in (.05, .95)]; m.kutu((.98, .98, .05), (0, .5, 1.35), 'tahta_boz'); m.kutu((1.25, 1.25, .5), (0, .5, 2.42), 'boya_kirmizi', dar=(.08, .08)); [m.kutu((.03, .92, .42), (s*.45, .5, 1.55), 'boya_sari') for s in (-1, 1)]
    S = [(0, 1.38), (-.25, 1.36), (-1.0, .82), (-1.75, .36), (-2.25, .26)]; H = [[(x, y, z+(.20 if abs(x) > .25 else 0)) for x in (-.29, -.24, .24, .29)] for y, z in S]; m.orgu([h[::-1] for h in H], 'boya_sari', cift=1); [m.boru([(x, -2.1, 0), (x, -2.1, .26)], .025, 'galvaniz', 4) for x in (-.2, .2)]; m.boru([(0, -1.05, 0), (0, -1.05, .82)], .03, 'galvaniz', 4)
    [m.boru([(s*.24, 1.55, 0), (s*.24, .98, 1.95)], .022, 'boya_kirmizi', 4) for s in (-1, 1)]; [m.kutu((.46, .07, .03), (0, 1.50-.105*i, .20+.24*i), 'galvaniz') for i in range(5)]; return m
@esya(uzak=.5, kir=.3)
def e_spor_aleti():
    """Belediye spor aleti: bel çevirme ve kürek, sarı-mavi."""
    m = M(254); m.boru([(0, 0, 0), (0, 0, 1.75)], .055, 'boya_mavi', 7); m.kure(.07, (0, 0, 1.75), 'boya_sari', 7, 4); m.kutu((.34, .03, .24), (0, -.06, 1.38), 'boya_sari', yuz={'-y': '#belediye'})
    for s in (-1, 1): m.boru([(0, 0, 1.12), (s*.42, 0, 1.12), (s*.62, 0, 1.02)], .024, 'boya_sari', 5); m.torna([(.20, 0), (.21, .03), (0, .035)], 'pl_siyah', (s*.55, 0, .16), 9, kapali=False); m.boru([(s*.55, 0, 0), (s*.55, 0, .16)], .045, 'boya_mavi', 5, uc=False); m.boru([(0, 0, .09), (s*.55, 0, .09)], .035, 'boya_mavi', 5, uc=False)
    m.pah((1.7, .55, .05), (0, 0, 0), 'beton', r=.02); return m

def yap(ad): f, ay = ESYA[ad]; return [f().nesne(ad, **ay)]
def uret(sec):
    for a in sec or ESYA:
        E.temizle(); L = yap(a); E.fbx(E.CIK+a+'.fbx', L); lo, hi = E.sinir(L); print('UCGEN', a, sum(E.ucgen(o) for o in L), 'boy', [round(x, 2) for x in hi-lo], 'alt', round(lo.z, 3), 'malzeme', sorted({q.name for o in L for q in o.data.materials}), flush=True)
SAYFA = dict(oturma=(['masa_kahve', 'masa_cay', 'kapi_onu', 'saksi_grup', 'piknik_masa', 'camasir_balkon'], 1.1), agac=(['agac_cam', 'agac_erguvan', 'agac_cinar', 'kamelya'], 3.4), meydan=(['cesme', 'cicekci', 'tarh', 'celenk'], 1.5), park=(['salincak', 'kaydirak', 'spor_aleti', 'cop_konteyner'], 1.2))
def onizle(kls, sec):
    for s in sec or SAYFA:
        L, hz = SAYFA[s]; E.temizle(); E.zemin(); x = 0
        for a in L:
            o = E.al(a, rz=-14); lo, hi = E.sinir(o); [setattr(q, 'matrix_world', E.Matrix.Translation((x-lo.x, 0, 0)) @ q.matrix_world) for q in o if not q.parent]; x += (hi-lo).x+.4
        E.bpy.context.view_layer.update(); E.sahne((1200, 640), (x*.42, -x*1.0-1, 1.6), (x/2, 0, hz), f'{kls}/duz_esya_{s}.jpg', 34, 14)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:]; dict(uret=lambda: uret(a[1:]), onizle=lambda: onizle(a[1], a[2:]))[a[0]]()
