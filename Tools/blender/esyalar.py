"""Küçük-orta eşyalar -> Assets/Models/Esya/<id>.fbx (doku grubu esy_).
Tam sıra: 1) esy_kaynak.py  2) esy_hayvan.py  3) python3 esy_doku.py  4) esyalar.py -- uret [ad ...]  5) esyalar.py -- onizle KLASOR [sayfa ...]
Hepsi: /root/almanci_kaynak/bl.sh -b -P Tools/blender/esyalar.py -- uret
Ön yüz -Y, orijin yerde; kimlikler ve orijin mantığı eski listeyle aynıdır (araclar_esyalar.py)."""
import bpy, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from esy_kit import *
import numpy as np
KAY.update(json.load(open(os.path.dirname(os.path.abspath(__file__))+'/esy_soz.json')))            # kız isteme eşyaları: mekan_doku.py soz
cs = lambda a, r=1.: (r*math.cos(math.radians(a)), r*math.sin(math.radians(a)))
ESYA = {}
def esya(ad=None, **ay):
    def d(f): ESYA[ad or f.__name__[2:]] = (f, ay); return f
    return d

# ------------------------------------------------------------------ ortak parçalar
def bardak(m, x, y, z, k=1., n=12, tabak=True, seker=False):
    """İnce belli + kırmızı-beyaz tabak."""
    with m.yerde((x, y, z), None, k):
        zz = 0
        if tabak: m.torna([(0, .0035), (.030, .0035), (.055, .0125), (.058, .0135)], '@cay_tabak', n=n+2, kapali=False); m.torna([(.057, .0135), (.030, .0), (0, .0)], 'emaye_beyaz', n=max(6, n-2), kapali=False); zz = .004
        P = [(.0205, .0), (.0262, .009), (.0265, .018), (.0200, .044), (.0235, .068), (.0275, .088)]
        if n < 9: P = [P[0], P[2], P[3], P[5]]
        with m.yerde((0, 0, zz)): m.torna(P, '#cay_bardak', n=n, kapali=False); m.torna([(.0262, .088), (.0222, .0675), (0, .0675)], ['emaye_beyaz', 'dem'], n=n, kapali=False, ton=(.95, .93, .9))
        if seker: [m.kutu((.014, .014, .012), (*cs(a, .043), .0095), 'saten', rot=(0, 8, r), at='-z') for a, r in ((-25, 20), (-62, 48))]
def kasik(m, x, y, z, rz=0, k=1.):
    with m.yerde((x, y, z), (0, 0, rz), k): m.kutu((.075, .005, .0018), (.052, 0, .003), 'krom', rot=(0, -5, 0)); m.kure((.014, .009, .003), (0, 0, .003), 'krom', 6, 2)
def simitt(m, yer, rot=None, R=.058, r=.018, n=12, k=5, dal=.003): m.halka(R, r, yer, 'simit', n, k, rot=rot, dal=dal)
def ayak4(m, w, d, h, kal, dok, dar=.7, at='-z'):
    for a in (-1, 1):
        for b in (-1, 1): m.kutu((kal*dar, kal*dar, h), (a*(w/2), b*(d/2), 0), dok, dar=(1/dar, 1/dar), at=at)
def yigin(m, w, d, h, yer, resim, rot=None, n=4):
    """Kabarık yığın: üstüne gerçek yığın çekimi giydirilmiş kubbe."""
    q = m.q; H = [[(w*(i/n-.5), d*(j/n-.5), h*(1-(2*i/n-1)**4)*(1-(2*j/n-1)**4)*q.uniform(.8, 1.05)) for i in range(n+1)] for j in range(n+1)]; m.orgu(H, '#'+resim, mt(yer, rot))
def hazir(m, ad, dok, mat=None, ton=None):
    z = np.load(PH+'ara/'+ad+'.npz'); return m.ag([V(p) for p in z['p']], [list(map(int, t)) for t in z['t']], [[tuple(c) for c in t] for t in z['uv']], '#'+dok, mat, ton)
def ph_ag(m, model, dok, hedef, boy=None, yer=(0, 0, 0), rot=None, sec=None, ton=None):
    """Poly Haven modelini al, seyrelt, kendi UV'siyle atlasa bağla. boy: hedef (x,y,z) ölçüsü."""
    e = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{PH}mod/{model}/{model}.gltf'); yeni = [o for o in bpy.data.objects if o not in e]; L = [o for o in yeni if o.type == 'MESH' and (not sec or sec in o.name)]; bpy.context.view_layer.update(); W = {o: o.matrix_world.copy() for o in L}
    for o in L: o.parent = None; o.data.transform(W[o]); o.matrix_world.identity()
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]
    if len(L) > 1: bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; w = o.modifiers.new('k', 'WELD'); w.merge_threshold = 1e-5; bpy.ops.object.modifier_apply(modifier='k'); t = o.modifiers.new('t', 'TRIANGULATE'); bpy.ops.object.modifier_apply(modifier='t'); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, hedef/len(o.data.polygons)); bpy.ops.object.modifier_apply(modifier='d'); me = o.data
    P = np.array([v.co for v in me.vertices]); lo, hi = P.min(0), P.max(0); c = (lo+hi)/2; c[2] = lo[2]; P = P-c
    if boy: P = P*(np.array(boy)/(hi-lo))
    uv = me.uv_layers[0].data; F = [list(p.vertices) for p in me.polygons]; U = [[tuple(uv[l].uv) for l in p.loop_indices] for p in me.polygons]; m.ekle([V(p) for p in P], F, U, ['#'+dok]*len(F), mt(yer, rot), ton, False); [bpy.data.objects.remove(x) for x in list(bpy.data.objects) if x not in e]

# ------------------------------------------------------------------ kahvehane
@esya()
def e_cay_bardagi():
    m = M(); bardak(m, 0, 0, 0, 1.2, 12, seker=True); kasik(m, -.012, -.052, .014, 28, 1.05); return m
@esya()
def e_cay_tepsisi():
    """Askılı kahveci tepsisi."""
    m = M(3); m.torna([(0, .004), (.165, .004), (.195, .022)], ['@tepsi', 'krom'], n=18, kapali=False); m.torna([(.200, .024), (.17, 0), (0, 0)], 'celik', n=18, kapali=False); m.torna([(.195, .022), (.200, .024)], 'krom', n=18, kapali=False)
    for k in range(5): bardak(m, *cs(72*k+17, .112), .006, .95, 8, tabak=False)
    bardak(m, 0, 0, .006, .95, 8, tabak=False)
    for k in range(3): a = 120*k+90; m.boru([(*cs(a, .19), .022), (*cs(a, .15), .16), (*cs(a, .022), .335)], .0042, 'krom', 4, uc=False)
    m.torna([(.03, .33), (.026, .345), (0, .348)], 'krom', n=8); m.halka(.026, .005, (0, 0, .372), 'krom', 8, 4, rot=(90, 0, 0)); return m
@esya()
def e_demlik():
    """Çift katlı çaydanlık + demlik."""
    m = M(4); s = 14; m.torna([(.088, 0), (.118, .022), (.120, .062), (.096, .118), (.078, .134)], '*krom', n=s, kapali=False); m.boru([(0, -.10, .058), (0, -.155, .092), (0, -.188, .140)], [.025, .015, .010], 'krom', 7, basik=1.2)
    m.boru([(0, .098, .112), (0, .155, .118), (0, .170, .066), (0, .112, .040)], .010, 'lak_siyah', 5); m.torna([(.080, .134), (.084, .142), (.084, .148), (.058, .150)], 'krom', n=s, kapali=False)
    m.torna([(.058, .150), (.084, .170), (.086, .198), (.064, .234), (.056, .240)], '*krom', n=s, kapali=False); m.torna([(.060, .238), (.060, .244), (.036, .258), (.0, .262)], 'krom', n=s, kapali=False); m.torna([(.006, .260), (.014, .270), (.012, .282), (0, .287)], 'lak_siyah', n=7, kapali=False)
    m.boru([(0, -.070, .182), (0, -.112, .206), (0, -.136, .240)], [.017, .010, .007], 'krom', 6); m.boru([(0, .066, .226), (0, .122, .230), (0, .130, .182), (0, .080, .166)], .008, 'lak_siyah', 5); return m
@esya()
def e_tavla():
    """Açık tavla, pullar dizili, zar atılmış."""
    m = M(5); W, D, h = .48, .46, .022
    for s in (-1, 1): m.kutu((W/2-.002, D, h), (s*W/4, 0, 0), 'ceviz', at='+z')
    m.pano(W, D, (0, 0, h), '#tavla_ic', (-90, 0, 0))
    for y in (-1, 1): m.kutu((W, .014, .020), (0, y*(D/2-.007), h), 'ceviz', at='-z')
    for x, w in ((-W/2+.007, .014), (-.012, .020), (.012, .020), (W/2-.007, .014)): m.kutu((w, D-.028, .020), (x, 0, h), 'ceviz', at='-z +y -y')
    dis = [(-.198, -.19, 1, 4), (-.198, .19, 0, 3), (-.052, .19, 1, 3), (.052, -.19, 0, 4), (.198, .19, 1, 2), (.160, -.19, 0, 2)]
    for x, y, b, n in dis:
        for k in range(n): m.torna([(.0165, 0), (.0165, .007), (.012, .0085), (0, .007)], 'emaye_beyaz' if b else 'lak_siyah', (x+m.q.uniform(-.001, .001), y*(1-.182*k), h), 8, kapali=False, ton=(1, .93, .78) if b else (1.0, .8, .7))
    for x, y, r in ((.10, .012, 20), (.132, -.016, 50)): m.kutu((.015,)*3, (x, y, h), 'saten', rot=(0, 0, r), yuz={'+z': '#zar'}, at='-z')
    return m
def masa(m, w, h, ust, govde='ceviz', cizgi=True):
    m.kutu((w, w, .028), (0, 0, h-.028), govde, yuz={}); m.pano(w-.07, w-.07, (0, 0, h+.0015), ust, (-90, 0, 0)); m.kutu((w-.12, w-.12, .085), (0, 0, h-.113), govde, at='+z -z'); ayak4(m, w-.15, w-.15, h-.028, .058, govde)
    for a in (-1, 1): m.kutu((w-.17, .022, .035), (0, a*(w/2-.075), .16), govde); m.kutu((.022, w-.17, .035), (a*(w/2-.075), 0, .22), govde)
@esya(uzak=.45)
def e_kahve_masa():
    """Kahvehane masası: aşınmış ahşap, kül tablası, çay, kesme şeker."""
    m = M(6); masa(m, .80, .74, 'masa_ust'); z = .742; m.torna([(.052, 0), (.056, .018), (.050, .020), (.044, .007), (0, .007)], 'lak_siyah', (.20, .19, z), 10, kapali=False, ton=(1, 1, 1)); m.boru([(.215, .19, z+.012), (.262, .20, z+.022)], .0038, 'saten', 4)
    bardak(m, -.20, -.17, z, 1.1, 9, seker=True); m.torna([(.040, 0), (.052, .035), (.047, .035), (.036, .018), (0, .018)], 'emaye_beyaz', (-.05, .20, z), 9, kapali=False); [m.kutu((.016, .016, .013), (-.05+dx, .20+dy, z+.02+dz), 'saten', rot=(dx*900, 9, dy*2000)) for dx, dy, dz in ((0, 0, .008), (.018, .008, 0), (-.016, .012, 0), (.002, -.019, 0))]
    m.pano(.13, .19, (.17, -.16, z+.002), '#kiralik', (-90, 0, 24)); return m
@esya(uzak=.4)
def e_okey_masasi():
    m = M(7); masa(m, .90, .74, 'cuha'); z = .743; q = m.q
    for k in range(4):
        with m.yerde((0, 0, z), (0, 0, 90*k)):
            with m.yerde((0, -.33, 0)):
                m.prizma([(-.055, 0), (.058, 0), (.044, .112), (.024, .112), (.000, .058), (-.014, .058), (-.037, .024), (-.055, .024)], .51, (0, 0, 0), 'ceviz', rot=(0, 0, 90)); m.pano(.50, .058, (0, -.0285, .049), '#okey1' if k % 2 else '#okey2', (-24, 0, 0)); m.pano(.50, .058, (0, .009, .0845), '#okey2' if k % 2 else '#okey1', (-24, 0, 0))
                for z0, y0 in ((.0735, -.0155), (.109, .0225)): m.kutu((.50, .011, .003), (0, y0+.003, z0), 'emaye_beyaz', rot=(-24, 0, 0), ton=(1, .95, .85))
    for i in range(5):
        for j in range(2): h = .013*(3+(i+j) % 3); m.kutu((.033, .047, h), (-.10+i*.047, -.035+j*.060, z), 'emaye_beyaz', yuz={a: '#okey_yigin' for a in ('-y', '+x', '-x', '+y')}, rot=(0, 0, q.uniform(-3, 3)), at='-z', ton=(1, .95, .85))
    k = KAY['okey1']
    for i in range(6):     # ortaya atılmış açık taşlar
        g = (k['u1']-k['u0'])/14; n = (1, 2, 4, 5, 6, 8)[i]; KAY[f'_t{i}'] = dict(k, u0=k['u0']+g*n+.001, u1=k['u0']+g*(n+1)-.001, m=.036, o=2); m.kutu((.033, .047, .012), (q.uniform(-.17, .17), .125+q.uniform(-.025, .03), z+.0004*i), 'emaye_beyaz', rot=(0, 0, q.uniform(-70, 70)), yuz={'+z': f'#_t{i}'}, at='-z', ton=(1, .95, .85))
    for x, y in ((.375, .375), (-.375, -.375)): bardak(m, x, y, z, 1.05, 10)
    return m
@esya()
def e_kahve_sandalye():
    m = M(8); ph_ag(m, 'painted_wooden_chair_02', 'ph_iskemle', 640, (.44, .47, .92), rot=(0, 0, 0)); return m
@esya()
def e_tabure():
    """Hasır örme kahve taburesi."""
    m = M(9); w = .34; h = .40
    for a in (-1, 1):
        for b in (-1, 1): m.boru([(a*.158, b*.158, 0), (a*.150, b*.150, .20), (a*.146, b*.146, h)], [.015, .019, .017], 'mese', 6)
        m.boru([(a*.153, -.15, .12), (a*.153, .15, .12)], .010, 'mese', 5, uc=False); m.boru([(-.153, a*.15, .17), (.153, a*.15, .17)], .010, 'mese', 5, uc=False)
    n = 6; H = [[(w*.92*(i/n-.5), w*.92*(j/n-.5), h-.018-.020*(1-max(abs(2*i/n-1), abs(2*j/n-1))**2)+.006*(max(abs(i-n/2), abs(j-n/2)) < n/2)) for i in range(n+1)] for j in range(n+1)]; m.orgu(H, '#hasir')
    for k in range(4):
        with m.yerde((0, 0, 0), (0, 0, 90*k)): m.boru([(-w*.44, -.152, h-.026), (w*.44, -.152, h-.026)], .019, 'cuval', 6, ton=(1, .86, .62), uc=False)
    m.pano(w*.86, w*.86, (0, 0, h-.045), 'cuval', (90, 0, 0), ton=(.6, .5, .4)); return m
@esya()
def e_plastik_sandalye():
    """Beyaz monoblok: çay bahçesinin demirbaşı."""
    m = M(10); ph_ag(m, 'plastic_monobloc_chair_01', 'ph_sandalye', 620, (.60, .58, .84), rot=(0, 0, 0)); return m
@esya()
def e_simit():
    m = M(11); simitt(m, (0, 0, .0185), n=18, k=8, dal=.0035); return m
@esya(uzak=.5)
def e_simit_arabasi():
    """Kırmızı tekerli, pirinç direkli, tenteli simit arabası."""
    m = M(12); w, d = 1.25, .66; m.kutu((w, d, .40), (0, 0, .44), 'boya_kirmizi', yuz={'-y': '#simit_tabela', '+y': '#simit_tabela'}); m.kutu((w+.05, d+.05, .035), (0, 0, .84), 'mese'); m.kutu((w+.03, d+.03, .04), (0, 0, .42), 'ceviz')
    for x in (-w/2-.003, w/2+.003): m.pano(d-.08, .30, (x, 0, .64), 'kirmizi_ahsap', (0, 0, 90 if x > 0 else -90))
    for a in (-1, 1):
        for b in (-1, 1): m.boru([(a*(w/2-.03), b*(d/2-.03), .87), (a*(w/2-.03), b*(d/2-.03), 1.46)], .014, 'boya_sari', 6, uc=False)
        m.boru([(-w/2+.03, a*(d/2-.03), 1.02), (w/2-.03, a*(d/2-.03), 1.02)], .008, 'boya_sari', 5, uc=False)
    m.kutu((w-.05, d-.14, .018), (0, .03, 1.16), 'mese'); yigin(m, w-.12, d-.12, .13, (0, 0, .876), 'simitler', n=5); yigin(m, w-.2, d-.24, .09, (0, .03, 1.178), 'simitler', n=4)
    for x, y, z, r in ((-.42, -.22, .985, (58, 0, 6)), (-.27, -.23, .985, (62, 0, -8)), (-.12, -.22, .985, (56, 0, 3)), (.04, -.23, .985, (60, 0, 12)), (.30, .02, 1.275, (8, 4, 0))): simitt(m, (x, y, z), r, .066, .020, 10, 4)
    n = 6; H = [[(x, -(d/2+.09)*math.cos(pi*i/n), 1.45+.20*math.sin(pi*i/n)) for i in range(n+1)] for x in (w/2+.08, -w/2-.08)]; Hd = [[H[j][i] for j in (1, 0)] for i in range(n+1)]; m.orgu(Hd, '#tente_kb', cift=1)
    for s in (-1, 1): m.prizma([(-(d/2+.05)*math.cos(pi*i/n), .185*math.sin(pi*i/n)) for i in range(n+1)], .012, (s*(w/2-.0), 0, 1.45), 'boya_krem', rot=(0, 0, 90)); m.orgu([[(s*(w/2+.08), s*(d/2+.09), 1.33), (-s*(w/2+.08), s*(d/2+.09), 1.33)], [(s*(w/2+.08), s*(d/2+.09), 1.45), (-s*(w/2+.08), s*(d/2+.09), 1.45)]], '#tente_kb', cift=1)
    for s in (-1, 1): m.pano(.60, .60, (.34, s*(d/2+.045), .30), '#jant', cift=True); m.pano(.60, .60, (-.34, s*(d/2+.045), .30), '#jant', cift=True)
    for x in (.34, -.34): m.boru([(x, -d/2-.06, .30), (x, d/2+.06, .30)], .024, 'demir', 6); m.kutu((.05, d-.1, .14), (x, 0, .30), 'demir')
    m.boru([(-w/2, -.24, .78), (-w/2-.26, -.24, .92), (-w/2-.26, .24, .92), (-w/2, .24, .78)], .018, 'ceviz', 6)
    return m

# ------------------------------------------------------------------ gurbet eşyası, bakkal
@esya()
def e_bavul():
    """İple bağlanmış gurbetçi bavulu, etiketli."""
    m = M(13); w, d, h = .74, .24, .58; ph_ag(m, 'vintage_suitcase', 'ph_bavul', 420, (w, d, h), sec='_01_')
    for x in (-.20, .21): m.boru([(x, -d/2-.006, .01), (x+.01, -d/2-.006, h*.955), (x+.01, d/2+.006, h*.955), (x, d/2+.006, .01)], .0075, 'cuval', 5, True, ton=(1, .9, .7))
    m.boru([(-w/2-.006, -d/2-.004, .25), (w/2+.006, -d/2-.004, .255), (w/2+.006, d/2+.004, .25), (-w/2-.006, d/2+.004, .255)], .0075, 'cuval', 5, True, ton=(1, .9, .7)); k = KAY['etiketler']
    for i, (x, z, r, kx, ky) in enumerate(((-.05, .40, 6, 0, 1), (.04, .15, -9, 1, 1), (-.29, .13, 12, 0, 0), (.29, .40, -5, 1, 0))):
        uw, vh = (k['u1']-k['u0'])/2, (k['v1']-k['v0'])/2; KAY[f'_e{i}'] = dict(k, u0=k['u0']+kx*uw*(.95)+.0025, u1=k['u0']+kx*uw*.95+uw*.87, v0=k['v0']+ky*vh+.003, v1=k['v0']+(ky+1)*vh-.003); m.pano(.13, .078, (x, -d/2-.002, z), f'#_e{i}', (0, r, 0))
    return m
@esya()
def e_poset():
    """Kadir Bakkaliyesi poşeti: dolu, buruşuk, kulplu."""
    m = M(14); q = m.q; n = 12; H = []
    for z, a, b in ((0, .11, .07), (.025, .145, .095), (.11, .155, .105), (.20, .145, .088), (.27, .125, .050), (.315, .115, .022)): H.append([(a*math.cos(2*pi*k/n)*(1+q.uniform(-.06, .06)*(z > .01)), b*math.sin(2*pi*k/n)*(1+q.uniform(-.14, .14)*(z > .01)), z+(q.uniform(-.008, .008) if z > .2 else 0)) for k in range(n)]+[None])
    for h in H: h[-1] = h[0]
    m.orgu(H, 'pl_beyaz'); m.pano(.15, .117, (0, -.103, .145), '#poset_baski', (-8, 0, 0)); m.orgu([[(-.11, -.02, .312), (.11, -.02, .312)], [(-.11, .02, .312), (.11, .02, .312)]], 'pl_beyaz', ton=(.45, .42, .4))
    for s in (-1, 1): m.boru([(-.10, s*.018, .305), (-.082, s*.020, .39), (-.035, s*.012, .435), (.035, s*.012, .435), (.082, s*.020, .39), (.10, s*.018, .305)], [.018, .011, .008, .008, .011, .018], 'pl_beyaz', 5, uc=False, basik=.5)
    m.boru([(.05, .02, .25), (.085, .03, .42)], [.026, .024], 'ekmek', 7); m.kure((.024, .024, .03), (.085, .03, .42), 'ekmek', 7, 3); m.kart(.16, .16, (-.04, .02, .27), '#cali1', (0, -10, 10), True); return m
@esya()
def e_koli():
    m = M(15); w, d, h = .46, .36, .32; m.kutu((w, d, h), (0, 0, 0), 'kontra', yuz={'-y': '#koli_on', '+z': '#koli_ust', '+y': '#koli_ust', '+x': '#koli_ust', '-x': '#koli_ust'}, ton=(1, .97, .92)); m.pano(w*.98, .052, (0, 0, h+.0015), 'saten', (-90, 0, 0), ton=(.86, .74, .50)); m.pano(.052, .10, (w/2+.0015, 0, h-.05), 'saten', (0, 0, 90), ton=(.86, .74, .50)); m.pano(.052, .10, (-w/2-.0015, 0, h-.05), 'saten', (0, 0, -90), ton=(.86, .74, .50))
    for s in (-1, 1): m.orgu([[(-s*w/2, s*.004, h+.001), (-s*w/2, s*d/2, h+.001)], [(s*w/2, s*.004, h+.012), (s*w/2, s*d/2, h+.007)]], 'kontra', ton=(.88, .75, .58), cift=1)
    m.boru([(-.12, -d/2-.004, -.0+.004), (-.12, -d/2-.004, h+.012), (-.12, d/2+.004, h+.012), (-.12, d/2+.004, .004)], .004, 'cuval', 4, True); m.boru([(.14, -d/2-.004, .004), (.14, -d/2-.004, h+.012), (.14, d/2+.004, h+.012), (.14, d/2+.004, .004)], .004, 'cuval', 4, True); return m
@esya()
def e_cikolata_kutu(): m = M(16); m.kutu((.24, .035, .16), (0, 0, 0), 'pembe_saten', yuz={'-y': '#cikolata', '+y': '#cikolata'}, ton=(.42, .16, .55)); [m.kure((.026, .012, .015), (.092+s*.022, -.022, .128), 'emaye_kirmizi', 7, 4, rot=(0, s*-24, 0)) for s in (-1, 1)]; m.kure(.009, (.092, -.026, .128), 'emaye_kirmizi', 6, 4); return m
@esya()
def e_deterjan():
    m = M(17); K = [(-1, -.6), (-.72, -1), (.72, -1), (1, -.6), (1, .6), (.72, 1), (-.72, 1), (-1, .6), (-1, -.6)]; f = lambda w, d, z: [(w*a, d*b, z) for a, b in K]; m.orgu([f(.095, .05, 0), f(.105, .058, .015), f(.105, .058, .16), f(.088, .05, .22), f(.045, .036, .262), f(.02, .02, .262)], 'emaye_turkuaz'); m.torna([(.036, .258), (.037, .300), (.032, .306), (0, .306)], 'emaye_kirmizi', (-.012, 0, 0), 10, kapali=False)
    m.boru([(.070, 0, .238), (.112, 0, .236), (.134, 0, .185), (.126, 0, .110), (.098, 0, .092)], .015, 'emaye_turkuaz', 6); [m.pano(.150, .125, (0, s*.0592, .088), '#deterjan', (0, 0, 0 if s < 0 else 180)) for s in (-1, 1)]; return m
@esya()
def e_krem_kutu(): m = M(18); m.torna([(0, 0), (.075, 0), (.078, .020)], 'krom', n=20, kapali=False); m.torna([(.081, .018), (.082, .038), (.077, .043), (.074, .043)], 'emaye_mavi', n=20, kapali=False); m.torna([(.0745, .043), (0, .0445)], '@krem_ust', n=20, kapali=False); return m
@esya()
def e_kahve_paket(): m = M(19); m.kutu((.10, .062, .165), (0, 0, 0), 'boya_yesil', dar=(.98, .92), yuz={'-y': '#kahve_on', '+y': '#kahve_on'}, ton=(.45, .55, .55)); m.kutu((.098, .057, .026), (0, 0, .165), 'boya_yesil', dar=(1, .12), ton=(.45, .55, .55), at='-z'); m.kutu((.098, .008, .014), (0, 0, .189), 'altin'); return m
@esya()
def e_parfum(): m = M(20); m.pah((.075, .035, .085), (0, 0, 0), 'altin', r=.010, seg=2); m.pano(.058, .058, (0, -.0178, .041), '#parfum'); m.pano(.058, .058, (0, .0178, .041), '#parfum', (0, 0, 180)); m.torna([(.012, .084), (.012, .095)], 'krom', n=10, kapali=False); m.torna([(.019, .094), (.019, .124), (.015, .128), (0, .128)], 'lak_siyah', n=12, kapali=False); return m
@esya()
def e_matkap_kutu():
    m = M(21); m.pah((.42, .12, .30), (0, 0, 0), 'boya_yesil', r=.018, ton=(.62, .72, .75)); m.pano(.385, .265, (0, -.0608, .150), '#matkap'); m.pano(.385, .265, (0, .0608, .150), '#matkap', (0, 0, 180)); m.boru([(-.08, 0, .296), (-.07, 0, .345), (.07, 0, .345), (.08, 0, .296)], .012, 'lak_siyah', 6); [m.kutu((.045, .132, .032), (x, 0, .262), 'boya_sari') for x in (-.14, .14)]; return m
@esya()
def e_oyuncak_araba():
    """Teneke oyuncak: taksi sarısı şeritli."""
    m = M(22); m.pah((.11, .22, .046), (0, 0, .022), 'emaye_kirmizi', r=.014, dar=(.94, .96)); m.pah((.092, .118, .042), (0, .014, .066), 'cam_pencere', r=.010, dar=(.80, .70)); m.kutu((.074, .082, .005), (0, .014, .107), 'emaye_kirmizi'); m.kutu((.022, .216, .002), (0, 0, .0675), 'emaye_beyaz')
    for y in (-.068, .070):
        for s in (-1, 1):
            with m.yerde((s*.052, y, .027), (0, s*90, 0)): m.torna([(.027, -.010), (.027, .009), (.022, .012), (.015, .012)], 'lastik', n=10, kapali=False); m.torna([(.015, .012), (0, .014)], 'krom', n=10, kapali=False)
    for s in (-1, 1): m.kure((.011, .005, .011), (s*.035, -.109, .048), 'emaye_beyaz', 7, 3); m.kutu((.020, .004, .012), (s*.034, .1085, .044), 'emaye_kirmizi', ton=(.7, .5, .5))
    m.kutu((.098, .010, .012), (0, -.110, .024), 'krom'); m.kutu((.098, .010, .012), (0, .110, .024), 'krom'); return m
@esya()
def e_salca_kovasi():
    m = M(23); m.torna([(.116, 0), (.140, .240)], '#salca', n=18, kapali=False); m.torna([(.141, .238), (.150, .243), (.150, .270), (.142, .276), (0, .274)], ['pl_beyaz']*4, n=18, kapali=False); m.torna([(0, 0), (.116, 0)], 'pl_kirmizi', n=18, kapali=False); m.boru([(-.152, 0, .252), (-.135, -.09, .200), (0, -.158, .175), (.135, -.09, .200), (.152, 0, .252)], .0035, 'krom', 4, uc=False); m.boru([(-.045, -.153, .178), (0, -.159, .175), (.045, -.153, .178)], .009, 'pl_beyaz', 5); return m
@esya()
def e_tursu_bidon():
    m = M(24); m.torna([(.118, 0), (.136, .018), (.136, .265)], '#tursu', n=16, kapali=False); m.torna([(.136, .265), (.128, .295), (.092, .328)], 'bal', n=16, kapali=False, ton=(.80, 1, .45)); m.torna([(.098, .322), (.100, .372), (.092, .380), (0, .380)], 'pl_kirmizi', n=16, kapali=False); m.orgu([[cs(-90+a, .1385)+(z,) for a in (-27, -9, 9, 27)] for z in (.095, .175)], '#tursu_et')
    [m.boru([cs(a, .134)+(.285,), cs(a, .166)+(.30,), cs(a, .160)+(.22,), cs(a, .136)+(.20,)], .008, 'pl_kirmizi', 5) for a in (0, 180)]; return m
@esya()
def e_su_tasi():
    """Dövme bakır hamam/su tası."""
    m = M(25); m.torna([(0, .002), (.034, .002), (.042, .008), (.076, .034), (.096, .068), (.103, .071)], '*bakir', n=20, kapali=False); m.torna([(.103, .071), (.093, .067), (.078, .048)], '*bakir', n=20, kapali=False, ton=(1, .9, .8)); m.torna([(.079, .050), (0, .050)], 'cam_pencere', n=20, kapali=False, ton=(.75, .95, 1)); [m.kure((.007, .003, .007), (*cs(k*30, .0895), .055), 'pirinc', 5, 2, rot=(0, 0, k*30+90)) for k in range(12)]; return m
@esya()
def e_telefon():
    m = M(26); K = [(-.031, 0), (.031, 0), (.039, .008), (.039, .157), (.031, .165), (-.031, .165), (-.039, .157), (-.039, .008)]; m.prizma(K, .009, (0, 0, 0), 'lak_siyah'); m.pano(.072, .155, (0, -.0048, .0825), '#telefon'); m.pah((.026, .003, .032), (.018, .0055, .122), 'lak_siyah', r=.001); [m.torna([(.0055, 0), (0, .0008)], 'cam_pencere', (.018, .0072, z), 8, rot=(-90, 0, 0), kapali=False) for z in (.131, .146)]; m.kutu((.0015, .004, .020), (.0393, 0, .10), 'krom'); return m
@esya()
def e_altin_kese():
    """Bordo kadife kese + çeyrek altınlar."""
    m = M(27); n = 14; H = []
    for r, z, d in ((.055, 0, 0), (.098, .018, .02), (.110, .065, .04), (.086, .118, .08), (.040, .150, .16), (.036, .158, .16), (.058, .185, .14), (.066, .196, .16)): H.append([(r*(1+d*(1 if k % 2 else -1))*math.cos(2*pi*k/n), r*(1+d*(1 if k % 2 else -1))*math.sin(2*pi*k/n), z+.006*(k % 2)*(z > .17)) for k in range(n+1)])
    m.orgu(H, 'kadife'); m.torna([(.052, .178), (.030, .160), (0, .160)], 'kadife', n=n, ton=(.35, .3, .3), kapali=False); m.halka(.040, .006, (0, 0, .154), 'altin', 10, 4); [m.boru([(.01*s, -.045, .152), (.03*s, -.078, .125), (.036*s, -.104, .085)], [.0035, .0035, .008], 'altin', 5) for s in (-1, 1)]
    for x, y, z, ro in ((.115, -.085, 0, (0, 0, 0)), (.132, -.072, .0045, (7, 5, 30)), (.082, -.122, .0, (0, 0, 60)), (-.10, -.105, 0, (0, 0, -20)), (.160, -.03, 0, (0, 0, 80)), (-.135, -.045, 0, (0, 0, 10)), (.10, -.10, .006, (4, 9, -40)), (-.02, -.118, .030, (72, 0, 8))):
        with m.yerde((x, y, z), ro): m.torna([(.028, 0), (.028, .003), (.027, .0035)], 'altin', n=9, kapali=False); m.torna([(.0275, .0035), (0, .0037)], '@ceyrek', n=9, kapali=False)
    return m
@esya()
def e_nazar():
    """Duvar nazarlığı: cam göz + ip + püskül. Orijin asma noktasında değil, tabanda."""
    m = M(28); z = .16; m.torna([(0, .010), (.040, .008), (.055, .0), (.040, -.006), (0, -.008)], ['@nazar', '@nazar', 'emaye_mavi', 'emaye_mavi'], (0, 0, z), 20, rot=(90, 0, 0), kapali=False); m.boru([(0, 0, z+.054), (0, 0, z+.16)], .0022, 'cuval', 4)
    for i, (dz, r) in enumerate(((.066, .010), (.084, .007))): m.kure(r, (0, 0, z+dz), 'emaye_mavi' if i == 0 else 'emaye_beyaz', 7, 4)
    m.halka(.012, .002, (0, 0, z+.172), 'cuval', 8, 4, rot=(90, 0, 0)); [m.boru([(dx*.2, 0, z-.053), (dx, 0, z-.09), (dx*1.5, 0, z-.15)], [.002, .0035, .0045], 'emaye_mavi', 5) for dx in (-.012, 0, .012)]; return m

# ------------------------------------------------------------------ sokak
@esya(uzak=.6, kir=.8)
def e_cop_konteyner():
    """Yeşil belediye konteyneri, yanında poşet ve koli."""
    m = M(30); g = 'boya_yesil'; w, d = 1.16, .74; m.kutu((w, d, .82), (0, 0, .20), g, dar=(1.14, 1.20), at='+z'); m.kutu((1.40, .96, .055), (0, 0, 1.0), g, ton=(.85, .85, .85))
    n = 6; H = [[(x, -.47*math.cos(pi*i/n), 1.055+.21*math.sin(pi*i/n)) for x in (-.68, .68)] for i in range(n+1)]; m.orgu(H, g, ton=(.86, .9, .86)); [m.prizma([(s*-.47*math.cos(pi*i/n), .21*math.sin(pi*i/n)) for i in range(n+1)][::s], .02, (s*.675, 0, 1.055), g, rot=(0, 0, 90)) for s in (1, -1)]
    for x in (-.40, 0, .40):
        for s in (-1, 1): m.kutu((.05, .025, .78), (x*1.07, s*(d/2+.035), .22), g, rot=(-s*-5.3, 0, 0), ton=(.9, .9, .9))
    for s in (-1, 1): m.boru([(s*.67, -.26, .84), (s*.76, -.26, .84), (s*.76, .26, .84), (s*.67, .26, .84)], .018, 'galvaniz', 5, uc=False)
    m.boru([(-.4, -.47, 1.10), (-.4, -.53, 1.12), (.4, -.53, 1.12), (.4, -.47, 1.10)], .014, 'galvaniz', 5, uc=False); m.pano(.62, .25, (0, -.445, .74), '#belediye', (-5.3, 0, 0))
    for a in (-1, 1):
        for b in (-1, 1): m.torna([(.085, -.022), (.085, .022), (.035, .026), (0, .026)], 'lastik', (a*.46, b*.27, .085), 9, rot=(0, a*90, 0)); m.kutu((.07, .07, .09), (a*.46-a*.05, b*.27, .12), 'galvaniz')
    ph_ag(m, 'trashbag', 'ph_poset', 170, (.50, .44, .50), (-.98, -.05, 0), (0, 0, 40)); ph_ag(m, 'trashbag', 'ph_poset', 110, (.40, .38, .36), (-.86, .30, 0), (0, 0, 170)); m.kutu((.36, .26, .26), (.96, .02, 0), 'kontra', rot=(0, 0, 14), yuz={'-y': '#koli_ust'}, ton=(.9, .82, .7)); return m
@esya(kir=.3)
def e_cop_poseti(): m = M(31); ph_ag(m, 'trashbag', 'ph_poset', 290, (.53, .46, .57)); return m
@esya()
def e_plastik_kasa():
    """Hal kasası (domates dolu)."""
    m = M(32); w, d, h = .50, .40, .24; m.kutu((w, d, h), (0, 0, 0), 'pl_kirmizi', dar=(1.02, 1.02), yuz={'-y': '#kasa_on', '+y': '#kasa_on', '-x': '#kasa_yan', '+x': '#kasa_yan'}, at='+z')
    for s in (-1, 1): m.kutu((w*1.03, .022, .02), (0, s*(d/2-.006), h-.012), 'pl_kirmizi', ton=(.8, .75, .75)); m.kutu((.022, d*1.0, .02), (s*(w/2-.006), 0, h-.012), 'pl_kirmizi', ton=(.8, .75, .75))
    yigin(m, w-.02, d-.02, .05, (0, 0, h-.035), 'yigin3'); return m
@esya(uzak=.7)
def e_elektrik_diregi():
    """Eski ahşap direk: traversler, porselen fincanlar, trafo tenekesi, yapıştırılmış ilanlar."""
    m = M(33); m.boru([(0, 0, 0), (.01, 0, 2.7), (.0, .02, 5.4), (0, 0, 8.2)], [.15, .135, .115, .095], 'servi_kabuk', 9, ton=(1, .95, .88)); m.torna([(.24, 0), (.20, .16), (.15, .20)], 'beton', n=9, kapali=False)
    for z, w in ((7.75, 1.7), (7.15, 1.3)):
        m.kutu((w, .09, .10), (0, -.12, z), 'tahta_boz', ton=(.75, .68, .6))
        for x in (-w*.43, -w*.2, w*.2, w*.43): m.torna([(.020, 0), (.042, .02), (.030, .05), (.042, .075), (.018, .12), (0, .12)], 'emaye_beyaz', (x, -.12, z+.10), 7, kapali=False)
        for s in (-1, 1): m.boru([(s*w*.33, -.12, z+.02), (0, -.12, z-.36)], .014, 'pas', 4, uc=False)
    m.torna([(.20, 0), (.21, .04), (.21, .55), (.17, .62), (0, .62)], 'galvaniz', (0, .36, 5.5), 10, kapali=False); m.torna([(0, 0), (.2, 0)], 'galvaniz', (0, .36, 5.5), 10, kapali=False); m.kutu((.09, .30, .07), (0, .17, 5.62), 'demir'); m.kutu((.09, .30, .07), (0, .17, 5.96), 'demir')
    m.kutu((.28, .15, .40), (0, -.19, 1.45), 'boya_gri', dar=(1, .9)); m.pano(.14, .187, (0, -.268, 1.66), '#tehlike', (-1, 0, 0)); m.boru([(.09, -.13, 1.85), (.10, -.13, 5.0), (.06, -.13, 7.1)], .014, 'lak_siyah', 4, uc=False)
    for k in range(5): m.boru([(-.22, -.02, 2.7+k*.55), (.22, -.02, 2.7+k*.55)], .012, 'demir', 4)
    for a, z, r in ((-128, 1.75, 4), (-40, 1.55, -5), (60, 1.7, 3)):
        with m.yerde((0, 0, z), (0, 0, a+90)): m.orgu([[(math.sin(t)*.148, -math.cos(t)*.148, h) for t in (-.72, 0, .72)] for h in (-.13, .13)], '#kiralik')
    return m
@esya(uzak=.5)
def e_sokak_lambasi():
    """Dökme demir tarihî fener."""
    m = M(34); k = 'boya_koyu'; t = (.72, .95, .80); m.torna([(.20, 0), (.20, .07), (.15, .11), (.13, .20), (.12, .52), (.15, .56), (.15, .60), (.085, .70), (.062, .95), (.055, 2.0), (.075, 2.04), (.075, 2.10), (.050, 2.16), (.042, 3.30), (.065, 3.36), (.035, 3.42), (.030, 3.50), (.085, 3.58), (.11, 3.62), (0, 3.62)], k, n=10, ton=t, kapali=False)
    m.boru([(-.34, 0, 3.12), (.34, 0, 3.12)], .018, k, 6, ton=t); [m.kure(.032, (s*.35, 0, 3.12), k, 6, 4, ton=t) for s in (-1, 1)]; [m.boru([(s*.30, 0, 3.12), (s*.20, 0, 2.98), (s*.06, 0, 2.90)], .011, k, 4, uc=False, ton=t) for s in (-1, 1)]
    z0, z1, a, b = 3.62, 4.06, .115, .20       # fener camı aşağı dar
    m.kutu((2*a, 2*a, z1-z0), (0, 0, z0), 'boya_koyu', dar=(b/a, b/a), yuz={q: '#fener' for q in ('-y', '+y', '-x', '+x')}, at='-z +z')
    for s in (-1, 1):
        for u in (-1, 1): m.boru([(s*a, u*a, z0), (s*b, u*b, z1)], .012, k, 4, ton=t, uc=False)
        for (p, q, z) in ((a, .012, z0), (b, .016, z1)): m.boru([(-p, s*p, z), (p, s*p, z)], q, k, 4, ton=t); m.boru([(s*p, -p, z), (s*p, p, z)], q, k, 4, ton=t)
    m.kutu((.50, .50, .16), (0, 0, z1), k, dar=(.36, .36), ton=t); m.kutu((.17, .17, .07), (0, 0, z1+.16), k, dar=(.7, .7), ton=t); m.torna([(.05, 0), (.03, .04), (.045, .07), (0, .14)], k, (0, 0, z1+.22), 8, ton=t, kapali=False); return m
@esya(uzak=.4)
def e_trafik_isigi():
    m = M(35); m.torna([(.14, 0), (.14, .05), (.07, .10), (.055, .14), (.052, 3.42), (0, 3.44)], 'galvaniz', n=9, kapali=False); m.kutu((.32, .20, .92), (0, -.12, 2.45), 'pl_siyah'); m.kutu((.42, .015, 1.02), (0, -.02, 2.40), 'pl_siyah')
    for i, c in enumerate(('l_yesil', 'l_sari', 'l_kirmizi')):
        z = 2.60+i*.29; m.torna([(.105, 0), (0, .02)], '@'+c, (0, -.222, z), 12, rot=(90, 0, 0), kapali=False); H = [[(.118*math.cos(t), y, z+.118*math.sin(t)) for t in [math.radians(v) for v in (-15, 25, 65, 115, 155, 195)]] for y in (-.36, -.22)]; m.orgu(H, 'pl_siyah', cift=1)
    m.kutu((.20, .12, .34), (0, -.09, 1.75), 'pl_siyah'); [m.pano(.12, .12, (0, -.152, z), '#'+c) for z, c in ((1.84, 'l_yesil'), (2.0, 'l_kirmizi'))]; m.kutu((.13, .07, .18), (0, -.075, 1.15), 'boya_sari'); m.torna([(.028, 0), (.024, .012), (0, .014)], 'pl_kirmizi', (0, -.11, 1.24), 8, rot=(90, 0, 0), kapali=False); m.pano(.09, .12, (0, -.0585, 1.62), '#kiralik') ; return m
@esya(uzak=.4, kir=.3)
def e_bank():
    """Dökme ayaklı, tahta çıtalı park bankı; boyası dökülmüş."""
    m = M(36); w = 1.6; q = m.q
    for i in range(4): m.kutu((w, .092, .032), (0, -.21+i*.106, .425+.004*i), 'tahta_yesil', rot=(q.uniform(-.8, .8), 0, 0))
    for i in range(3): m.kutu((w, .030, .095), (0, .205+i*.034, .53+i*.122), 'tahta_yesil', rot=(-15, 0, 0))
    for x in (-.62, .62):
        for L, r in (([(x, -.27, .02), (x, -.23, .05), (x, -.205, .22), (x, -.21, .41), (x, .14, .41), (x, .20, .50), (x, .315, .92)], .022), ([(x, .30, .02), (x, .24, .06), (x, .16, .24), (x, .14, .41)], .022), ([(x, -.22, .42), (x, -.275, .52), (x, -.25, .63), (x, -.15, .655), (x, .05, .64), (x, .235, .66)], .018), ([(x, -.205, .20), (x, -.03, .30), (x, .16, .22)], .013)): m.boru(L, r, 'demir', 5, basik=1.3, uc=L[0][2] < .1)
    m.pano(.10, .035, (-.3, .248, .72), 'pirinc', (-15, 0, 0)); return m
@esya(uzak=.7)
def e_agac_cinar():
    m = M(37, ton=(1, 1, 1)); q = m.q; g = 'cinar_kabuk'; m.boru([(0, 0, -.05), (.0, 0, .18), (.05, .02, 1.2), (.02, .0, 2.3), (.05, .05, 3.6)], [.42, .27, .215, .185, .10], g, 9, uc=False)
    for P, r in (([(.03, 0, 1.9), (.55, -.12, 2.7), (1.05, -.2, 3.6)], .12), ([(.02, 0, 2.15), (-.55, .2, 2.85), (-1.0, .35, 3.7)], .115), ([(.03, .05, 2.3), (.1, .5, 2.95), (.15, .9, 3.7)], .095), ([(.03, -.03, 2.4), (.15, -.5, 3.1), (.2, -.9, 3.8)], .09)): m.boru(P, [r, r*.72, r*.4], g, 6, uc=False)
    m.merkez = ((.05, 0, 3.4), (1, 1, .9)); T = []
    for x, y, z, r in ((0, 0, 5.0, 1.05), (1.1, -.15, 4.1, .95), (-1.1, .25, 4.2, 1.0), (.25, 1.0, 4.05, .95), (.2, -1.0, 4.1, .95), (-.75, -.75, 3.75, .8), (.85, .75, 4.75, .8), (-.6, .9, 4.6, .8), (.75, -.8, 4.85, .75)):
        for k in range(21 if r > .9 else 15): a, u = k*137.5+z*50, 1-2*(k+.5)/(21 if r > .9 else 15); s = math.sqrt(1-u*u); T.append((x+r*.78*s*math.cos(math.radians(a)), y+r*.78*s*math.sin(math.radians(a)), z+r*.62*u, a))
    for x, y, z, a in T:
        d = math.sqrt(x*x+y*y+(z-4.2)**2); s = q.uniform(.95, 1.25); f = m.kart(s, s*1.15, (x, y, z-s*.5), '#cinar1' if q.random() < .5 else '#cinar2', (q.uniform(-35, 35), q.uniform(-35, 35), a+90+q.uniform(-30, 30))); b = min(1, max(.40, .40+.38*(d-.4)+.12*(z-4.0))); [setattr_renk(m, l, b) for h in f for l in h.loops]
    m.torna([(.75, 0), (.75, .10), (.62, .10), (.60, .05), (0, .07)], ['beton', 'beton', 'beton', 'toprak'], n=10, kapali=False, faz=.5); return m
def setattr_renk(m, l, b): l[m.rn] = (b*.98, b, b*.92, 1)
@esya(uzak=.7)
def e_agac_servi():
    m = M(38); q = m.q; m.boru([(0, 0, -.05), (0, 0, .8)], [.15, .10], 'servi_kabuk', 7, uc=False); m.torna([(0, .35), (.26, .6), (.36, 1.5), (.30, 3.2), (.15, 4.8), (0, 5.4)], 'yesil_ot', n=7, ton=(.42, .55, .42), kapali=False); m.merkez = ((0, 0, 2.6), (1, 1, .35))
    for i, (r, z, n, s) in enumerate(((.24, .28, 7, .92), (.33, .80, 8, 1.05), (.35, 1.45, 8, 1.1), (.33, 2.10, 8, 1.1), (.27, 2.75, 7, 1.05), (.20, 3.40, 7, 1.0), (.13, 4.0, 6, .95), (.05, 4.5, 5, .95))):
        for k in range(n): a = 360*(k+.5*(i % 2))/n+q.uniform(-10, 10); f = m.kart(.62*s, 1.42*s, (*cs(a-90, r), z+q.uniform(-.1, .1)), '#servi1' if q.random() < .5 else '#servi2', (q.uniform(2, 9), q.uniform(-5, 5), a)); b = q.uniform(.78, 1.0); [setattr_renk(m, l, b*(.72 if l.vert.co.z < z+.3 else 1)) for h in f for l in h.loops]
    return m
@esya()
def e_cali():
    """Begonvilli çalı."""
    m = M(39); q = m.q; m.merkez = ((.1, 0, -.8), (.8, .8, 1))
    for x, y, s, n, d in ((-.34, .02, .78, 5, 'cali1'), (.12, -.05, 1.0, 7, 'begonvil'), (.50, .06, .72, 5, 'cali1'), (.1, .2, .85, 4, 'begonvil')):
        for k in range(n): a = 180*k/n+q.uniform(-12, 12); f = m.kart(1.0*s, .80*s, (x+q.uniform(-.08, .08), y+q.uniform(-.08, .08), -.04), '#'+d, (q.uniform(-16, 16), 0, a), True); [setattr_renk(m, l, .55 if l.vert.co.z < .2 else 1) for h in f for l in h.loops]
    return m
def cicek(m, z, w, n=4):
    m.merkez = ((0, 0, z-.45), (1, 1, 1)); [[setattr_renk(m, l, .6 if l.vert.co.z < z+.05 else 1) for h in m.kart(w, w*.9, (0, 0, z-.03), '#sardunya', (m.q.uniform(-14, 14), 0, 180*k/n+10), True) for l in h.loops] for k in range(n)]
@esya(kir=.3)
def e_saksi():
    """Yağ tenekesinde sardunya."""
    m = M(40); m.kutu((.23, .23, .30), (0, 0, 0), 'boya_sari', yuz={a: '#yag' for a in ('-y', '+y', '-x', '+x')}, at='+z -z'); [m.kutu((.234 if a else .008, .008 if a else .234, .012), ((0, s*.113, .292) if a else (s*.113, 0, .292)), 'galvaniz') for a in (0, 1) for s in (-1, 1)]; m.pano(.22, .22, (0, 0, .278), 'toprak', (-90, 0, 0)); cicek(m, .29, .50, 5); return m
@esya(kir=.3)
def e_saksi_kil(): m = M(41); m.torna([(.10, 0), (.145, .20), (.165, .20), (.168, .245), (.150, .247), (.142, .215), (0, .215)], ['terakota']*5+['toprak'], n=14, kapali=False); cicek(m, .22, .46, 5); return m
@esya(uzak=.3)
def e_klima():
    m = M(42); z = .07; m.kutu((.80, .27, .55), (0, -.205, z), 'boya_gri', yuz={'-y': '#klima_on', '-x': '#klima_yan', '+x': '#klima_yan', '+z': '#klima_ust'}); [m.kutu((.035, .36, .035), (x, -.18, z-.04), 'demir') for x in (-.27, .27)]; [m.kutu((.035, .022, .34), (x, -.011, 0), 'demir') for x in (-.27, .27)]; [m.boru([(x, -.33, z-.03), (x, -.02, -.0+.002)], .010, 'demir', 4, uc=False) for x in (-.27, .27)]
    m.boru([(.395, -.14, .20), (.45, -.13, .19), (.475, -.06, .26), (.475, -.025, .64)], .020, 'saten', 6, ton=(.92, .87, .76)); m.boru([(.395, -.18, .17), (.43, -.17, .10), (.44, -.03, .02), (.44, -.02, -.0+.0)], .010, 'lak_siyah', 5); m.boru([(-.10, -.10, z), (-.11, -.05, .02), (-.08, -.02, .0)], .010, 'pl_beyaz', 5); return m
@esya(uzak=.3)
def e_canak_anten():
    m = M(43); m.kutu((.30, .30, .025), (0, 0, 0), 'galvaniz'); m.boru([(0, 0, .02), (0, 0, .64)], .024, 'pas', 7, ton=(.9, .85, .8))
    with m.yerde((0, -.10, .78), (90-32, 0, 0)):
        P = [(0, .0), (.16, .012), (.30, .044), (.415, .088), (.425, .086)]; m.torna(P, 'boya_beyaz', n=18, kapali=False, olc=(1, 1.07), ton=(.92, .92, .92)); m.torna([(.425, .086), (.30, .034), (.16, .002), (0, -.01)], 'galvaniz', n=18, kapali=False, olc=(1, 1.07)); m.boru([(0, -.44, .06), (0, -.30, .30), (0, -.06, .50)], .011, 'galvaniz', 5); [m.boru([(s*.30, .28, .06), (0, -.05, .50)], .006, 'galvaniz', 4) for s in (-1, 1)]; m.torna([(.022, .40), (.034, .42), (.034, .50), (.024, .53), (0, .53)], 'pl_beyaz', (0, -.05, 0), 8); m.kutu((.11, .12, .10), (0, 0, -.11), 'demir')
    m.boru([(0, -.0, .50), (.05, .06, .30), (.03, .03, .05), (.14, .12, .02)], .006, 'lak_siyah', 4); return m
@esya()
def e_camasir_ipi():
    """Pencere arası çamaşır: atlet, kot, çiçekli çarşaf, havlu, basma etek, çoraplar."""
    m = M(44, ton=(1, 1, 1)); L = 4.0; q = m.q; z = lambda x: 1.62-.16*(1-(2*x/L)**2); m.boru([(-L/2+L*i/12, 0, z(-L/2+L*i/12)) for i in range(13)], .0055, 'saten', 4)
    for s in (-1, 1): m.torna([(.05, -.02), (.034, 0), (.05, .02)], 'galvaniz', (s*L/2, 0, 1.62), 8, rot=(90, 0, 0))
    def bez(x0, sek, dok, ton=None, dal=.03, n=0):
        """sek: [(z aşağı, sol, sağ)] satırları; rüzgârla dalgalı kumaş."""
        H = [];
        for i, (dz, a, b) in enumerate(sek): H.append([(x0+a+(b-a)*j/5, dal*math.sin(j*1.7+i*.8+x0*3)*min(1, dz*3)+.05*dz, z(x0+a+(b-a)*j/5)-dz) for j in range(6)])
        m.orgu(H[::-1], dok, cift=1, ton=ton); w = [sek[0][1]*.8, sek[0][2]*.8]
        for a in w: m.kutu((.011, .024, .055), (x0+a, 0, z(x0+a)-.035), 'mese' if q.random() < .6 else 'pl_kirmizi')
    bez(-1.55, [(0, -.13, .13), (.16, -.17, .17), (.30, -.19, .19), (.66, -.19, .19)], 'saten'); [m.orgu([[(-1.55+s*.13, .01, z(-1.55)-.0), (-1.55+s*.27, .02, z(-1.55)-.17)][::s], [(-1.55+s*.165, .01, z(-1.55)-.18), (-1.55+s*.22, .02, z(-1.55)-.25)][::s]][::-1], 'saten', cift=1) for s in (1, -1)]
    bez(-.92, [(0, -.17, .17), (.22, -.19, .19)], 'kot'); [m.orgu([[(-.92+s*.10+(j-1)*.095, .02*math.sin(j*2+i), z(-.92)-.22-i*.28) for j in range(3)] for i in range(3)][::-1], 'kot', cift=1) for s in (-1, 1)]
    bez(-.18, [(0, -.46, .46), (.35, -.46, .46), (.70, -.45, .46), (1.05, -.46, .45)], '#carsaf', dal=.05); bez(.62, [(0, -.20, .20), (.35, -.20, .20), (.62, -.20, .20)], '#havlu'); bez(1.12, [(0, -.14, .14), (.12, -.19, .19), (.72, -.31, .31)], '#basma', dal=.05)
    for i in range(4): x = 1.48+i*.12; m.prizma([(-.035, 0), (.035, 0), (.035, -.18), (.085, -.23), (.055, -.27), (-.035, -.24)], .02, (x, .01, z(x)), 'saten', ton=(1, 1, 1) if i < 2 else (.30, .33, .42)); m.kutu((.010, .026, .045), (x, 0, z(x)-.025), 'pl_mavi')
    return m
@esya(uzak=.4)
def e_tente():
    m = M(45); w = 3.0; P = [(0, .83), (-.6, .61), (-1.2, .305)]; H = [[(-w/2+w*j/6, y, z-.012*(j % 2)) for j in range(7)] for y, z in P][::-1]; m.orgu(H, '#tente_kb', cift=1); n = 12; k = [[(-w/2+w*j/(n*2), -1.215, .305 if i else .305-.17-(.035 if j % 2 else 0)) for j in range(n*2+1)] for i in (0, 1)]; m.orgu(k, '#tente_kb', cift=1)
    m.boru([(-w/2, -.03, .83), (w/2, -.03, .83)], .035, 'galvaniz', 6); m.boru([(-w/2, -1.19, .30), (w/2, -1.19, .30)], .018, 'galvaniz', 5); [m.boru([(s*(w/2-.1), 0, .16), (s*(w/2-.1), -.62, .40), (s*(w/2-.1), -1.18, .30)], .016, 'galvaniz', 5) for s in (-1, 1)]; m.boru([(w/2-.25, -.03, .80), (w/2-.25, -.08, .10), (w/2-.21, -.10, .05)], .008, 'demir', 4); return m
@esya(uzak=.7, kir=.4)
def e_durak():
    m = M(46); w, d, h = 3.4, 1.35, 2.45; b = 'boya_koyu'
    for x in (-w/2+.08, w/2-.08): [m.kutu((.07, .07, h), (x, y, 0), b) for y in (-d/2+.35, d/2-.06)]
    m.kutu((w+.1, d+.15, .07), (0, -.05, h), b); m.kutu((w+.12, .07, .26), (0, -d/2-.10, h-.06), 'boya_mavi', yuz={'-y': '#durak_ust', '+y': '#durak_ust'}); m.orgu([[(-w/2-.05, -d/2-.12, h+.09), (w/2+.05, -d/2-.12, h+.09)], [(-w/2-.05, 0, h+.20), (w/2+.05, 0, h+.20)], [(-w/2-.05, d/2+.02, h+.09), (w/2+.05, d/2+.02, h+.09)]], 'boya_gri')
    for i in range(3): m.pano(w/3-.10, 1.70, (-w/3+i*w/3, d/2-.06, 1.26), '#cam_pencere', cift=True)
    for x in (-w/6, w/6): m.kutu((.05, .05, h), (x, d/2-.06, 0), b)
    for z in (.36, 2.12): m.kutu((w-.1, .05, .05), (0, d/2-.06, z), b)
    m.kutu((.12, .92, 1.78), (w/2-.08, .10, .38), b, yuz={'+x': '#reklam', '-x': '#reklam'}); [m.kutu((2.3, .11, .035), (-.25, .14+i*.135, .46), 'tahta_boz') for i in range(3)]; [m.kutu((.06, .36, .46), (x, .28, 0), b) for x in (-1.2, .7)]
    m.pano(.30, .40, (-w/3+.1, d/2-.095, 1.35), '#kiralik', (0, 3, 0)); m.boru([(-w/2-.35, -d/2, 0), (-w/2-.35, -d/2, 2.95)], .03, 'galvaniz', 7); m.kutu((.46, .025, .62), (-w/2-.35, -d/2-.035, 2.26), 'boya_mavi', yuz={'-y': '#durak_d', '+y': '#durak_d'}); return m
@esya(uzak=.4)
def e_buzdolabi_dondurma():
    m = M(47); m.kutu((1.30, .68, .78), (0, 0, .07), 'boya_beyaz', yuz={'-y': '#dondurma_on', '+y': '#dondurma_on'}); m.kutu((1.33, .71, .05), (0, 0, .85), 'boya_mavi', at='+z'); m.pano(1.33, .71, (0, 0, .90), 'boya_mavi', (-90, 0, 0)); [m.pano(.58, .54, (s*.31, 0, .904+.004*(s > 0)), '#dondurma_ic', (-90, 0, 0)) for s in (-1, 1)]; [m.kutu((.03, .56, .018), (x, 0, .90), 'krom') for x in (-.62, .0, .62)]; [m.kutu((.10, .025, .02), (x, -.24, .905), 'pl_siyah') for x in (-.12, .12)]
    for a in (-1, 1):
        for b in (-1, 1): m.torna([(.04, -.02), (.04, .02), (0, .02)], 'lastik', (a*.55, b*.26, .04), 8, rot=(0, 90, 0))
    m.kutu((1.10, .035, .50), (0, .32, .90), 'boya_kirmizi', yuz={'-y': '#dondurma_on'}); x = .50; m.torna([(.012, 0), (.080, .24), (.085, .25), (0, .25)], 'ekmek', (x, .0, .92), 10, kapali=False); [m.kure(r, (x+dx, dy, z), d, 9, 6, ton=t) for r, dx, dy, z, d, t in ((.068, -.036, 0, 1.21, 'pembe_saten', (1, 1, 1)), (.068, .038, .0, 1.21, 'saten', (1, .88, .6)), (.066, 0, -.01, 1.30, 'kosele', (1, .9, .8)))]; m.kure(.016, (x, -.01, 1.375), 'emaye_kirmizi', 6, 4); return m
@esya(uzak=.4, kir=.4, ao=.65)
def e_meyve_tezgahi():
    """Manav tezgâhı: basamaklı kasalar, tahta, tente, terazi."""
    m = M(48); w = 2.4; m.kutu((w, .05, .60), (0, -.46, 0), 'tahta_yesil'); m.kutu((w, .05, .98), (0, .52, 0), 'tahta_boz'); [m.prizma([(-.48, 0), (.50, 0), (.50, .98), (-.48, .60)][::1], .04, (s*(w/2-.02), 0, 0), 'tahta_yesil', rot=(0, 0, 90)) for s in (-1, 1)]; m.kutu((w+.02, 1.06, .025), (0, .03, .765), 'tahta_boz', rot=(21, 0, 0))
    for j in range(2):
        for i in range(4):
            k = j*4+i
            with m.yerde((-.90+i*.60, -.23+j*.50, .685+j*.192), (21, 0, m.q.uniform(-1.5, 1.5))):
                for s in (-1, 1): m.kutu((.56, .014, .12), (0, s*.225, 0), 'mese', ton=(1, .93, .8)); m.kutu((.014, .44, .12), (s*.273, 0, 0), 'mese', ton=(1, .93, .8))
                yigin(m, .54, .44, .085, (0, 0, .085), f'yigin{k}', n=4)
            m.pano(.17, .119, (-.90+i*.60+m.q.uniform(-.12, .12), -.475+j*.50, .86+j*.195), f'#fiyat{k}', (-8, m.q.uniform(-5, 5), 0), cift=True)
    for s in (-1, 1): m.kutu((.045, .045, 2.25), (s*(w/2), .54, 0), 'tahta_boz'); m.boru([(s*(w/2), .52, 1.72), (s*(w/2), -.66, 1.98)], .016, 'demir', 5)
    m.orgu([[(-w/2-.08+(w+.16)*j/4, y, zz-.015*(j % 2)) for j in range(5)] for y, zz in ((-.72, 1.99), (.62, 2.28))], '#tente_yb', cift=1); m.orgu([[(-w/2-.08+(w+.16)*j/16, -.725, 1.83-(.04 if j % 2 else 0)) for j in range(17)], [(-w/2-.08+(w+.16)*j/16, -.725, 1.99) for j in range(17)]], '#tente_yb', cift=1)
    m.kutu((.30, .30, .62), (w/2+.24, -.1, 0), 'mese', yuz={'-y': 'tahta_boz'}); m.kutu((.26, .20, .10), (w/2+.24, -.1, .62), 'boya_kirmizi', dar=(.8, .8)); m.torna([(.05, 0), (.15, .03), (.155, .035), (0, .02)], 'krom', (w/2+.24, -.1, .74), 12, kapali=False); m.kutu((.03, .03, .05), (w/2+.24, -.1, .71), 'krom'); [m.boru([(-.9+k*.12, -.60, 2.0), (-.9+k*.12, -.60, 1.78)], [.004, .026], 'yaprak_y' if k % 2 else 'kosele', 5) for k in range(5)]; return m
@esya(uzak=.4, kir=.5)
def e_el_arabasi():
    m = M(49); f = lambda x, y0, y1, z, s=1: [(x*a, y, z) for a, y in ((-1, y0), (1, y0), (1, y1), (-1, y1), (-1, y0))]; m.orgu([f(.18, -.24, .26, .34), f(.33, -.50, .42, .62), f(.345, -.52, .435, .62)], 'boya_yesil'); m.orgu([f(.33, -.50, .42, .62), f(.18, -.24, .26, .345)], 'boya_yesil', ton=(.75, .72, .65)); m.pano(.36, .50, (0, .01, .34), 'boya_yesil', (90, 0, 0)); m.torna([(.05, -.03), (.12, -.045), (.18, -.035), (.195, 0), (.18, .035), (.12, .045), (.05, .03)], 'lastik', (0, -.62, .195), 12, rot=(0, 90, 0)); m.torna([(0, -.047), (.115, -.047)], 'boya_sari', (0, -.62, .195), 10, rot=(0, 90, 0)); m.torna([(.115, .047), (0, .047)], 'boya_sari', (0, -.62, .195), 10, rot=(0, 90, 0))
    for s in (-1, 1): m.boru([(s*.075, -.66, .195), (s*.12, -.40, .30), (s*.22, .05, .37), (s*.27, .45, .48), (s*.27, .92, .58)], .017, 'pas', 6); m.boru([(s*.27, .76, .548), (s*.27, .95, .588)], .023, 'pl_kirmizi', 6); m.boru([(s*.24, .22, .42), (s*.25, .30, .02), (s*.25, .42, .02), (s*.26, .48, .49)], .014, 'pas', 5)
    n = 6; H = [[(.31*(2*i/n-1), -.47+.86*j/n, .60+.17*(1-(2*i/n-1)**2)*(1-(2*j/n-1)**2)+m.q.uniform(-.012, .012)) for i in range(n+1)] for j in range(n+1)]; m.orgu(H, 'kum'); m.boru([(.05, .05, .68), (.22, .55, 1.02)], .015, 'mese', 6); m.kutu((.20, .02, .24), (.02, -.05, .56), 'pas', rot=(24, 14, 0)); return m
@esya(uzak=.4, kir=.3)
def e_demir_filiz():
    m = M(50); q = m.q; m.kutu((.36, .36, .55), (0, 0, 0), 'beton', dar=(1.01, .99))
    for x in (-.12, 0, .12):
        for y in (-.12, 0, .12):
            if x == y == 0: continue
            m.boru([(x, y, .5), (x+q.uniform(-.01, .01), y, 1.0), (x+q.uniform(-.10, .10), y+q.uniform(-.10, .10), q.uniform(1.25, 1.6))], .009, 'pas', 4)
    for z in (.70, .92): m.boru([(-.135, -.135, z), (.135, -.135, z+.01), (.135, .135, z), (-.135, .135, z+.01)], .006, 'pas', 4, True)
    m.torna([(.030, 0), (.034, .02), (.034, .12), (.013, .17), (.013, .20)], 'bal', (.12, -.12, 1.30), 8, ton=(.4, .9, .5), kapali=False); return m
@esya(uzak=.4, kir=.4)
def e_tugla_yigini():
    """Palette delikli tuğla."""
    m = M(51); q = m.q
    for k in range(5): m.kutu((1.10, .09, .022), (0, -.36+k*.18, .10), 'tahta_boz')
    for x in (-.48, 0, .48): m.kutu((.09, .80, .10), (x, 0, 0), 'tahta_boz')
    n = 0
    for k in range(5):
        for i in range(4):
            for j in range(3):
                if k == 4 and (i > 1 or j > 1) or k == 3 and i == 3 and j == 0: continue
                x = -.405+i*.27+q.uniform(-.008, .008); y = -.265+j*.265+q.uniform(-.008, .008); ic = 0 < i < 3 and j == 1 and k < 3
                if ic: continue
                t = q.uniform(.82, 1.0); m.kutu((.258, .252, .186), (x, y, .122+k*.19), 'terakota', rot=(0, 0, q.uniform(-3, 3)), yuz={'-y': '#tugla', '+y': '#tugla'}, ton=(t, t*q.uniform(.9, 1), t*.92), at='-z')
    m.kutu((.258, .252, .186), (.76, -.22, 0), 'terakota', rot=(0, 0, 24), yuz={'-y': '#tugla', '+y': '#tugla'}); m.kutu((.258, .186, .25), (.74, .16, 0), 'terakota', rot=(0, 0, -12), yuz={'+z': '#tugla'}); return m
@esya(kir=.4)
def e_cimento_torba():
    m = M(52); q = m.q
    for K, (x, y, z, r) in enumerate(((0, 0, 0, 0), (.02, .01, .135, 5), (-.01, 0, .27, -5))):
        n = 6; f = lambda i, j, s: (.62*(i/n-.5)*(1-.03*(abs(2*j/n-1))), .42*(j/n-.5), .075+s*(.018+.055*((1-(2*i/n-1)**4)*(1-(2*j/n-1)**4))**.6)+q.uniform(-.003, .003))
        for s in (1, -1): H = [[f(i, j, s) for i in range(n+1)] for j in range(n+1)]; m.orgu(H if s > 0 else [h[::-1] for h in H], '#cimento', mt((x, y, z), (0, 0, r)))
        C = [(i, 0) for i in range(n)]+[(n, j) for j in range(n)]+[(i, n) for i in range(n, 0, -1)]+[(0, j) for j in range(n, 0, -1)]+[(0, 0)]; g = lambda i, j, s: (.62*(i/n-.5)*(1-.03*(abs(2*j/n-1))), .42*(j/n-.5), .075+s*.021); m.orgu([[g(i, j, s) for i, j in C] for s in (-1, 1)], 'cuval', mt((x, y, z), (0, 0, r)))
    return m
@esya(uzak=.3)
def e_balikci_olta():
    """Galata usulü: ayaklı olta, kova, istavrit, tabure."""
    m = M(53); m.boru([(0, .18, .60), (0, -.25, 1.05), (0, -1.0, 1.75), (0, -1.75, 2.25), (0, -2.25, 2.42)], [.014, .012, .009, .006, .003], 'lak_siyah', 5); m.boru([(0, .30, .475), (0, .10, .685)], .020, 'cuval', 7, ton=(.9, .7, .5)); m.torna([(.045, -.028), (.045, -.020), (.026, -.016), (.026, .016), (.045, .020), (.045, .028)], 'krom', (0, -.02, .735), 10, rot=(0, 90, 0)); m.boru([(.03, -.02, .735), (.07, -.02, .715), (.09, -.02, .695)], .006, 'krom', 4)
    m.boru([(0, -2.25, 2.42), (0, -2.27, .05)], .0022, 'saten', 3, uc=False); m.kure((.026, .026, .038), (0, -2.27, .42), 'emaye_kirmizi', 8, 5); [m.boru([(x, y, 0), (0, 0, .62)], .012, 'galvaniz', 5) for x, y in ((-.22, .02), (.22, .02), (0, .42))]
    m.torna([(0, 0), (.125, 0), (.158, .275), (.166, .285), (.152, .283), (.140, .20)], 'pl_mavi', (.45, .12, 0), 14, kapali=False); m.torna([(.141, .205), (0, .205)], 'cam_pencere', (.45, .12, 0), 14, kapali=False); m.boru([(.45+.16*math.cos(t), .12+.02, .275+.15*math.sin(t)*.9) for t in [math.radians(a) for a in range(0, 181, 30)]], .004, 'krom', 4)
    for a, z in ((20, .225), (130, .23), (250, .222), (300, .235)):       # istavrit
        with m.yerde((.45+.05*math.cos(a), .12+.05*math.sin(a), z), (0, 78, a)): m.kure((.020, .078, .010), (0, 0, 0), 'krom', 7, 4, ton=(.72, .85, .95)); m.prizma([(-.004, 0), (.004, 0), (.022, .035), (0, .024), (-.022, .035)], .003, (0, .070, 0), 'krom', rot=(-90, 0, 0), ton=(.8, .8, .75))
    return m
@esya(uzak=.6)
def e_kayik():
    m = M(54); Y = [-1.90, -1.62, -1.05, -.35, .40, 1.05, 1.55, 1.75]; W = [.02, .28, .56, .67, .68, .62, .49, .43]; dz = [.27, .16, .05, .0, 0, .02, .06, .08]; S = ((1, .50), (.97, .40), (.86, .22), (.45, .05), (0, 0)); hal = []
    for y, w, e in zip(Y, W, dz): o = [(w*a, y, b+e*(b*1.6+.2)) for a, b in S]; hal.append(o+[(-x, yy, z) for x, yy, z in o[-2::-1]])
    K = lambda a, b, d, t=None: m.orgu([[h[j] for h in hal] for j in range(a, b)], d, ton=t); K(0, 2, 'boya_turkuaz'); K(1, 3, 'boya_beyaz'); K(2, 7, 'boya_kirmizi', (.75, .62, .6)); K(6, 8, 'boya_beyaz'); K(7, 9, 'boya_turkuaz')
    ic = [[(x*.92, y*.985, max(z+.02, .11+.6*e)) for x, y, z in h] for h, e in zip(hal, dz)]; m.orgu([[h[j] for h in ic] for j in range(9)][::-1], 'tahta_boz', ton=(.92, .80, .66)); a = hal[-1]; m.ekle([V(p) for p in a], [list(range(9))], [[(p[0], p[2]) for p in a]], ['boya_turkuaz'], None, None, False); m.pano(.52, .18, (0, 1.757, .45), '#nazli', (0, 0, 180))
    for s in (-1, 1): m.boru([(s*w, y, .505+e*1.0) for y, w, e in zip(Y, W, dz)], .026, 'kirmizi_ahsap', 5)
    for y, w in ((-.95, .56), (.05, .64), (1.05, .58)): m.kutu((w*2-.06, .22, .03), (0, y, .36), 'tahta_mavi')
    for s in (-1, 1): m.boru([(s*.40, -.05, .60), (s*1.45, .60, .42)], .018, 'mese', 6); m.kutu((.42, .13, .02), (s*1.56, .67, .38), 'boya_beyaz', rot=(0, s*10, s*32)); m.boru([(s*.67, .10, .50), (s*.67, .10, .60)], .014, 'demir', 5)
    m.halka(.13, .016, (.12, 1.32, .20), 'cuval', 10, 4); m.halka(.10, .016, (.12, 1.32, .225), 'cuval', 10, 4); m.torna([(.08, 0), (.095, .17), (.09, .17), (.08, .04), (0, .04)], 'pl_turuncu', (-.25, -1.28, .22), 9, kapali=False); return m
@esya()
def e_guneslik_masa():
    """Çay bahçesi masası + şemsiye + üç plastik tabure."""
    m = M(55); m.torna([(.25, 0), (.25, .05), (.06, .09), (0, .09)], 'beton', n=10, kapali=False); m.boru([(0, 0, .05), (0, 0, 2.60)], .021, 'galvaniz', 7); m.torna([(0, .702), (.47, .705), (.48, .725), (.47, .742), (0, .743)], ['pl_beyaz', 'pl_beyaz', 'pl_beyaz', 'ekose'], n=16, kapali=False); R, z, n = 1.35, 2.16, 8; K = []
    for r, h in ((0, .44), (R*.55, .285), (R, 0), (R*1.0, -.17)): K.append([(r*math.cos(2*pi*k/16)*(1 if k % 2 == 0 or r == 0 else .955), r*math.sin(2*pi*k/16)*(1 if k % 2 == 0 or r == 0 else .955), z+h-(.03 if k % 2 and h == -.17 else 0)) for k in range(17)])
    m.orgu(K[::-1], '#tente_mb', cift=1); m.torna([(.03, 0), (.02, .06), (0, .09)], 'pl_mavi', (0, 0, z+.42), 7, kapali=False); [m.boru([(0, 0, z+.10), (*cs(k*45, R*.55), z+.275)], .007, 'galvaniz', 4, uc=False) for k in range(8)]
    bardak(m, .22, -.12, .743, 1.1, 7); bardak(m, -.18, .2, .743, 1.1, 7); m.torna([(.05, 0), (.055, .018), (.045, .006), (0, .006)], 'lak_siyah', (-.2, -.15, .743), 8, kapali=False)
    for a in range(3): x, y = cs(120*a+28, .82); m.torna([(.155, .425), (.170, .43), (.170, .452), (.150, .460), (0, .452)], 'pl_mavi' if a else 'pl_kirmizi', (x, y, 0), 10, kapali=False); [m.boru([(x+cs(b, .165)[0], y+cs(b, .165)[1], 0), (x+cs(b, .12)[0], y+cs(b, .12)[1], .43)], [.019, .015], 'pl_mavi' if a else 'pl_kirmizi', 4) for b in (35, 125, 215, 305)]
    return m

# ------------------------------------------------------------------ hayvanlar
@esya(ao=.6)
def e_kedi():
    m = M(60); hazir(m, 'kedi', 'hy_kedi')
    for s in (-1, 1): [m.boru([(s*.020, -.150, .340), (s*.075, -.140, z)], .0009, 'saten', 3, uc=False) for z in (.335, .350)]
    return m
@esya(ao=.6)
def e_kopek():
    """Kulağı küpeli mahalle köpeği."""
    m = M(61); hazir(m, 'kopek', 'hy_kopek'); m.kutu((.004, .026, .030), (.103, -.415, .80), 'pl_turuncu', rot=(10, -16, 0)); return m
@esya(ao=.6)
def e_marti():
    m = M(62); hazir(m, 'marti', 'hy_marti')
    for s in (-1, 1): m.boru([(s*.032, .0, .158), (s*.032, .008, .08), (s*.032, 0, .008)], .006, 'pl_turuncu', 5, ton=(1, .85, .5)); m.prizma([(-.010, .018), (.010, .018), (.030, -.042), (0, -.052), (-.030, -.042)], .006, (s*.032, 0, .004), 'pl_turuncu', rot=(90, 0, 0), ton=(1, .85, .5))
    return m
@esya(ao=.6)
def e_guvercin():
    m = M(63); hazir(m, 'guvercin', 'hy_guvercin')
    for s in (-1, 1): m.boru([(s*.020, 0, .082), (s*.021, 0, .006)], .004, 'pl_kirmizi', 4); [m.boru([(s*.021, 0, .004), (s*.021+dx, dy, .003)], .003, 'pl_kirmizi', 3) for dx, dy in ((0, -.028), (.014, -.022), (-.014, -.022), (0, .016))]
    return m

# ------------------------------------------------------------------ düğün
@esya(uzak=.3)
def e_dugun_masa():
    m = M(70); n = 24; R = .80; H = []
    for z, r, d in ((0, R*1.05, .06), (.35, R*1.01, .045), (.68, R*.99, .016), (.745, R*.975, 0)): H.append([((r+(d if k % 2 else -d))*math.cos(2*pi*k/n), (r+(d if k % 2 else -d))*math.sin(2*pi*k/n), z) for k in range(n+1)])
    m.orgu(H, 'saten'); m.torna([(R*.975, .745), (.50, .752)], 'saten', n=n, kapali=False); m.torna([(.50, .752), (0, .755)], 'pembe_saten', n=n, kapali=False); m.torna([(.06, 0), (.045, .03), (.022, .10), (.055, .21), (.062, .235)], 'altin', (0, 0, .755), 9, kapali=False)
    m.merkez = ((0, 0, .60), (1, 1, 1)); [m.kart(.36, .32, (0, 0, .93), '#sardunya', (0, 0, a), True) for a in (0, 60, 120)]
    for k in range(6): x, y = cs(60*k, .62); m.torna([(.105, .012), (.068, .006), (0, .006)], 'emaye_beyaz', (x, y, .750), 10, kapali=False); x, y = cs(60*k+19, .60); m.torna([(.022, 0), (.027, .085)], 'bal', (x, y, .751), 7, kapali=False); m.torna([(.026, .072), (0, .072)], 'bal', (x, y, .751), 7, kapali=False); x, y = cs(60*k-15, .64); m.pano(.012, .15, (x, y, .756), 'krom', (-90, 0, 60*k-15+90))
    m.torna([(.034, 0), (.038, .02), (.038, .16), (.014, .22), (.014, .26), (0, .26)], 'bal', (.25, .22, .753), 8, ton=(.45, .12, .08), kapali=False); return m
@esya()
def e_sandalye_dugun():
    """Saten giydirme, altın fiyonklu düğün sandalyesi."""
    m = M(71); K = [(-1, -1), (-.5, -1.05), (0, -.97), (.5, -1.05), (1, -1), (1.05, -.5), (.98, 0), (1.05, .5), (1, 1), (.5, 1.04), (0, .97), (-.5, 1.04), (-1, 1), (-1.05, .5), (-.98, 0), (-1.05, -.5), (-1, -1)]; f = lambda x, y, z, dy=0: [(a*x, b*y+dy, z) for a, b in K]; m.orgu([f(.238, .245, 0), f(.215, .225, .30), f(.205, .215, .455), f(.190, .200, .472)], 'saten'); m.pano(.375, .39, (0, 0, .471), 'saten', (-90, 0, 0)); m.pah((.42, .075, .52), (0, .195, .44), 'saten', r=.03, dar=(.92, .8), kay=(0, .055), seg=2)
    m.kutu((.428, .098, .085), (0, .216, .60), 'altin', rot=(-6, 0, 0), dar=(.99, .97)); [m.kure((.080, .028, .048), (s*.075, .285, .645), 'altin', 8, 5, rot=(0, s*18, 0)) for s in (-1, 1)]; m.kure(.028, (0, .295, .642), 'altin', 7, 4); [m.kutu((.055, .012, .24), (s*.042, .285, .39), 'altin', rot=(0, s*9, 0)) for s in (-1, 1)]; return m
@esya(uzak=.6)
def e_sahne():
    m = M(72); m.kutu((5.0, 3.0, .56), (0, 0, 0), 'ceviz', at='+z -z'); H = lambda n, y, z0, z1, w, g: [[(-w/2+w*i/n, y-(g if i % 2 else 0), z) for i in range(n+1)] for z in (z0, z1)]; m.kutu((5.04, 3.04, .045), (0, 0, .555), 'ceviz', yuz={'+z': '#mese'})
    m.pano(3.6, 1.9, (0, -.1, .603), '#kilim', (-90, 0, 0)); m.orgu(H(24, -1.525, 0, .56, 5.04, .03), 'kadife'); m.orgu(H(26, 1.42, .60, 3.2, 4.8, .07), '#kadife', ton=(.75, .55, .95)); m.orgu([h[::-1] for h in H(12, 1.46, .60, 3.2, 4.8, .0)], 'kadife', ton=(.4, .3, .5))
    for s in (-1, 1): m.boru([(s*2.42, 1.35, .6), (s*2.42, 1.35, 3.35)], .05, 'altin', 8); m.kutu((.55, .45, 1.15), (s*2.05, -.55, .60), 'pl_siyah', yuz={'-y': '#hoparlor'})
    m.boru([(-2.42, 1.35, 3.3), (2.42, 1.35, 3.3)], .05, 'altin', 8); m.kutu((2.7, .04, .60), (0, 1.24, 2.25), 'altin', yuz={'-y': '#mutluluklar'}); n = 16; P = [(-2.4+4.8*i/n, 1.20, 3.25-.35*abs(math.sin(pi*i/4))) for i in range(n+1)]; m.boru(P, .009, 'lak_siyah', 3, uc=False); [m.kure(.045, (x, y-.01, z-.05), 'ampul', 6, 4, ton=[(1, 1, 1), (1, .55, .5), (1, .85, .4), (.6, .8, 1)][i % 4]) for i, (x, y, z) in enumerate(P)]
    m.torna([(.16, 0), (.15, .02), (.012, .035), (.012, 1.35)], 'krom', (0, -.8, .60), 8, kapali=False); m.boru([(0, -.8, 1.95), (0, -.95, 2.03)], .010, 'krom', 5); m.boru([(0, -.93, 2.02), (0, -1.06, 2.09)], [.016, .021], 'lak_siyah', 7); m.kure(.035, (0, -1.08, 2.10), 'krom', 8, 5); m.kutu((1.3, .36, .10), (0, .35, 1.42), 'pl_siyah', yuz={'+z': '#org'}); [m.boru([(s*.5, .35, .62), (-s*.5, .35, 1.42)], .018, 'demir', 5) for s in (-1, 1)]
    for i in range(3): m.kutu((.9, .30, .19*(3-i)), (1.6, -1.70-.30*i, 0), 'kadife', yuz={'-y': 'ceviz'})
    return m
@esya()
def e_davul():
    """Askılı davul: deri yüz, ip germe, kilim kuşak, tokmak ve çubuk."""
    m = M(73); R, n = .34, 20
    with m.yerde((0, 0, R*1.03), (90, 0, 0)):
        m.torna([(R*1.0, -.12), (R*1.0, .12)], '#kilim', n=n, kapali=False); [m.torna(P, 'ceviz', n=n, kapali=False) for P in ([(R*.985, -.165), (R*1.03, -.16), (R*1.03, -.12), (R, -.118)], [(R, .118), (R*1.03, .12), (R*1.03, .16), (R*.985, .165)])]; m.torna([(R*.99, .163), (0, .160)], '@deri', n=n, kapali=False); m.torna([(0, -.160), (R*.99, -.163)], '@deri', n=n, kapali=False); m.boru([(R*1.015*math.cos(2*pi*k/n), R*1.015*math.sin(2*pi*k/n), .135 if k % 2 else -.135) for k in range(n)], .0055, 'saten', 4, True, ton=(.95, .88, .72))
    m.boru([(-.24, -.02, .62), (-.13, -.02, .80), (0, -.02, .84), (.13, -.02, .80), (.24, -.02, .62)], .016, 'kosele', 5, basik=.4); m.boru([(.15, -.235, .52), (.05, -.225, .34), (-.03, -.215, .20)], [.011, .013, .016], 'mese', 7); m.kure((.032, .032, .045), (-.035, -.213, .19), 'mese', 8, 5, rot=(0, 30, 0)); m.boru([(-.12, .215, .54), (.06, .215, .20)], .005, 'mese', 5); [m.boru([(x, -.17, .66), (x*1.1, -.185, .56)], [.004, .013], 'emaye_kirmizi', 5) for x in (-.09, .09)]; return m
@esya()
def e_zurna():
    m = M(74); m.torna([(.050, .010), (.063, 0), (.058, .014), (.034, .058), (.022, .11), (.0175, .30)], ['lak_ceviz', 'pirinc', 'lak_ceviz', 'lak_ceviz', 'lak_ceviz'], n=14, kapali=False); m.torna([(.0175, .30), (.022, .308), (.022, .332), (.010, .342), (.005, .40), (0, .40)], 'pirinc', n=12, kapali=False); m.torna([(0, .06), (.028, .055), (.055, .006)], 'lak_siyah', n=12, kapali=False); m.torna([(.021, .350), (.021, .354), (0, .356)], 'emaye_beyaz', n=10); m.torna([(0, .348), (.021, .350)], 'emaye_beyaz', n=10)
    for k in range(7): m.torna([(.0045, 0), (0, .0004)], 'lak_siyah', (0, -.0205+.0004*k, .135+k*.023), 6, rot=(90, 0, 0), kapali=False)
    [m.torna([(r, z), (r+.0025, z+.004), (r, z+.008)], 'pirinc', n=12, kapali=False) for r, z in ((.0225, .108), (.0335, .058))]; m.boru([(.022, 0, .115), (.05, -.01, .07), (.055, 0, .03)], .0025, 'emaye_kirmizi', 4); m.boru([(.055, 0, .034), (.057, 0, .0)], [.004, .010], 'emaye_kirmizi', 6); return m
@esya()
def e_bayrak_ip():
    """Bayrak ipi: ay yıldızlı kırmızı-beyaz üçgen ve dikdörtgen bayraklar."""
    m = M(75); L = 6.0; n = 14; z = lambda x: .62-.42*(1-(2*x/L)**2); D = .27-.0; tb = .10; m.boru([(-L/2+L*i/n, 0, z(-L/2+L*i/n)+tb) for i in range(n+1)], .006, 'saten', 3, uc=False)
    for i in range(n):
        x = -L/2+L*(i+.5)/n; e = math.degrees(math.atan2(z(x+.1)-z(x-.1), .2)); s = 1 if i % 2 else -1
        with m.yerde((x, 0, z(x)+tb), (0, -e, 0)):
            if i % 2 == 0: H = [[(-.17+.17*j, s*.022*math.sin(j*1.8+i)*k, -.225*k) for j in range(3)] for k in (1, 0)]; m.orgu(H, '#bayrak', cift=1)
            else: c, t = (('emaye_beyaz', (1, 1, 1)), ('emaye_kirmizi', (1, 1, 1)))[i//2 % 2]; P = [(-.12, 0, 0), (.02*s, .04*s, -.27), (.12, 0, 0)]; m.ekle(P, [[0, 1, 2]], [[(p[0], p[2]) for p in P]], ['saten' if c == 'emaye_beyaz' else 'pl_kirmizi'], None, None, False); m.ekle([(x, y+.003, z) for x, y, z in P], [[2, 1, 0]], [[(p[0], p[2]) for p in P[::-1]]], ['saten' if c == 'emaye_beyaz' else 'pl_kirmizi'], None, (.85, .85, .85), False)
    return m

# ------------------------------------------------------------------ büfe, gümrük
@esya(uzak=.5, kir=.3, ao=.62)
def e_tostci_bufe():
    """Orhan'ın büfesi: Duisburg Tost."""
    m = M(80); w, d, h = 2.9, 2.0, 2.55; q = m.q; m.kutu((w+.10, d+.10, .10), (0, 0, 0), 'beton'); m.kutu((w, d, .98), (0, 0, .10), 'boya_kirmizi', yuz={'-y': '#bufe_on'}, at='-z +z'); m.pano(w-.1, d-.1, (0, 0, 1.075), 'mese', (-90, 0, 0)); m.kutu((w+.14, .52, .045), (0, -d/2+.04, 1.075), 'celik')
    m.kutu((w, .06, h-1.08), (0, d/2-.03, 1.08), 'boya_krem', yuz={'+y': 'kirmizi_ahsap'}); [m.kutu((.06, d*.58, h-1.08), (s*(w/2-.03), d*.21, 1.08), 'boya_krem', yuz={'+x' if s > 0 else '-x': 'kirmizi_ahsap'}) for s in (-1, 1)]; [m.kutu((.09, .09, h-1.08), (s*(w/2-.045), -d/2+.045, 1.08), 'boya_kirmizi') for s in (-1, 1)]
    m.kutu((w+.12, d+.12, .08), (0, 0, h), 'boya_kirmizi'); m.kutu((w+.16, .10, .50), (0, -d/2-.03, h+.04), 'boya_sari', yuz={'-y': '#bufe_tabela'}); [m.kutu((.05, .55, .05), (x, -d/2+.30, h+.28), 'demir', rot=(35, 0, 0)) for x in (-1.1, 1.1)]
    P = [(-d/2-.04, h+.0), (-d/2-.62, h-.32)]; H = [[(-w/2-.06+(w+.12)*j/6, y, z-.01*(j % 2)) for j in range(7)] for y, z in P][::-1]; m.orgu(H, '#tente_kb', cift=1); k = [[(-w/2-.06+(w+.12)*j/24, -d/2-.625, h-.32-(0 if i else .13+(.03 if j % 2 else 0))) for j in range(25)] for i in (0, 1)]; m.orgu(k, '#tente_kb', cift=1); [m.boru([(s*(w/2-.02), -d/2, h-.55), (s*(w/2-.02), -d/2-.61, h-.33)], .013, 'galvaniz', 5) for s in (-1, 1)]
    # arka duvar: menüler, şişe rafı
    y = d/2-.065; m.pano(1.05, .82, (-.78, y, 2.05), '#menu1'); m.pano(1.05, .82, (.62, y, 2.05), '#menu2'); m.kutu((2.5, .20, .03), (-.05, y-.10, 1.30), 'mese'); m.pano(1.23, .29, (-.68, y-.15, 1.47), '#siseler'); m.pano(1.23, .29, (.57, y-.15, 1.47), '#siseler')
    z = 1.12; Y = -.80     # tezgâh üstü
    m.kutu((.46, .36, .085), (-.95, Y, z), 'celik'); m.kutu((.40, .30, .018), (-.95, Y-.01, z+.085), 'lak_siyah'); m.kutu((.44, .33, .06), (-.95, Y+.06, z+.20), 'celik', rot=(-26, 0, 0), yuz={'-z': 'lak_siyah'}); m.boru([(-1.12, Y-.09, z+.17), (-1.12, Y-.20, z+.14), (-.78, Y-.20, z+.14), (-.78, Y-.09, z+.17)], .012, 'lak_siyah', 5)
    for i, x in enumerate((-1.05, -.85)): m.kutu((.17, .20, .030), (x, Y-.03, z+.103), 'ekmek'); m.kutu((.175, .205, .012), (x, Y-.03, z+.133), 'bal', ton=(1, 1, .8)); m.kutu((.17, .20, .030), (x, Y-.03, z+.145), 'ekmek', ton=(.85, .75, .62))
    m.kutu((.52, .34, .02), (-.34, Y-.02, z), 'mese'); [m.kure((.135, .062, .045), (-.47+(i % 2)*.04, Y-.09+.055*i, z+.045+.055*(i == 3)), 'ekmek', 8, 5, rot=(0, 0, 14*i-12)) for i in range(4)]
    for i, (c, x) in enumerate((('emaye_kirmizi', .06), ('bal', .14), ('emaye_beyaz', .22))): m.torna([(.030, 0), (.033, .13), (.012, .16), (.004, .20), (0, .20)], c, (x, Y-.12, z), 8, kapali=False)
    m.torna([(.085, 0), (.09, .22), (.06, .25)], '#tursu', (.16, Y+.08, z), 10, kapali=False); m.torna([(.065, .24), (.065, .28), (0, .28)], 'pl_kirmizi', (.16, Y+.08, z), 10, kapali=False)
    for i, yg in enumerate(('yigin3', 'yigin7')): m.kutu((.30, .22, .05), (-.52+i*.32, Y+.36, z-.04), 'celik'); yigin(m, .28, .20, .075, (-.52+i*.32, Y+.36, z+.01), yg, n=4)     # domates, biber leğeni
    m.torna([(0, .004), (.09, .004), (.115, .016)], 'emaye_beyaz', (-.19, Y-.07, z+.02), 12, kapali=False)
    for i, (dx, r) in enumerate(((-.030, 8), (.034, 196))):     # ikiye bölünmüş tost: ekmek, kaşar, sucuk, ekmek
        with m.yerde((-.19+dx, Y-.07, z+.032), (0, 0, r)):
            zz = 0
            for dk, k, kal, t in (('ekmek', 1, .020, (.95, .82, .66)), ('bal', 1.06, .006, (1, 1, .8)), ('kosele', 1.02, .009, (1, .42, .32)), ('bal', 1.07, .005, (1, 1, .8)), ('ekmek', 1, .020, (.95, .82, .66))): m.prizma([(-.075*k, -.040*k), (.075*k, -.040*k), (0, .055*k)], kal, (0, 0, zz+kal/2), dk, rot=(-90, 0, 0), ton=t); zz += kal
            for x in (-.036, -.012, .012, .036): m.kutu((.006, .086-abs(x)*1.55, .0012), (x, -.037+(.086-abs(x)*1.55)/2, zz), 'lak_siyah', ton=(1.6, .9, .6))
    m.kutu((.30, .30, .10), (.52, Y+.02, z), 'celik'); m.torna([(.13, .10), (.13, .40), (.12, .42)], 'emaye_beyaz', (.52, Y+.02, z), 12, kapali=False); m.torna([(.135, .42), (.10, .47), (0, .48)], 'celik', (.52, Y+.02, z), 12, kapali=False)     # yayık ayran
    for i in range(3): m.torna([(.028, 0), (.035, .095), (.034, .095)], 'bakir', (.74+i*.082, Y-.10+.03*(i % 2), z), 8, kapali=False); m.kure((.034, .034, .018), (.74+i*.082, Y-.10+.03*(i % 2), z+.092), 'saten', 7, 3)
    with m.yerde((1.14, Y+.05, z), None, 1.15): m.torna([(.088, 0), (.118, .022), (.120, .062), (.078, .134), (.084, .148), (.058, .150), (.086, .198), (.056, .240), (0, .262)], '*krom', n=12, kapali=False); m.boru([(0, -.10, .058), (0, -.155, .092), (0, -.188, .140)], [.025, .015, .010], 'krom', 6); m.boru([(.098, 0, .112), (.155, 0, .118), (.170, 0, .066), (.112, 0, .040)], .010, 'lak_siyah', 5)
    H = h-.16
    for i in range(5): x = (-.20, -.075, .05, 1.17, 1.29)[i]; m.boru([(x-.05, -d/2+.10, H-.10), (x-.055, -d/2+.10, H-.30), (x-.02, -d/2+.10, H-.38), (x+.03, -d/2+.10, H-.36), (x+.05, -d/2+.10, H-.28), (x+.045, -d/2+.10, H-.10)], [.012, .021, .023, .023, .021, .012], 'kosele', 7, ton=(1, .46, .32))      # sucuk kangalları
    m.boru([(-1.35, -d/2+.10, H-.09), (1.35, -d/2+.10, H-.09)], .008, 'demir', 4)
    for i in range(7): x = -1.3+i*.433; m.torna([(.006, 0), (.008, .03)], 'lak_siyah', (x, -d/2-.56, h-.40), 5, kapali=False); m.kure(.026, (x, -d/2-.56, h-.42), 'ampul', 7, 5)
    m.pano(.13, .13, (w/2-.045, -d/2-.003, 2.0), '#nazar'); m.pano(.13, .13, (-w/2+.045, -d/2-.003, 2.0), '#nazar'); return m
@esya(uzak=.6, kir=.3)
def e_gumruk_kulube():
    m = M(81); w, d = 2.0, 1.7; m.kutu((w+.5, d+.5, .15), (0, 0, 0), 'beton'); m.kutu((w, d, 1.02), (0, 0, .15), 'boya_beyaz'); m.kutu((w+.012, d+.012, .18), (0, 0, .84), 'boya_mavi', at='+z -z'); m.kutu((w+.012, d+.012, .12), (0, 0, .15), 'boya_gri', at='+z -z'); m.kutu((w-.08, d-.08, 1.02), (0, 0, 1.17), 'boya_beyaz', yuz={a: '#cam_pencere' for a in ('-y', '-x', '+x', '+y')}, at='+z -z')
    for a in (-1, 1):
        for b in (-1, 1): m.kutu((.11, .11, 1.03), (a*(w/2-.055), b*(d/2-.055), 1.16), 'boya_beyaz')
        m.kutu((.05, .06, 1.03), (a*(w/2-.03), 0, 1.16), 'boya_beyaz'); m.kutu((.06, .05, 1.03), (a*.46, -d/2+.03, 1.16), 'boya_beyaz')
    m.kutu((w, d, .32), (0, 0, 2.18), 'boya_beyaz'); m.kutu((w+.7, d+.8, .11), (0, -.05, 2.50), 'boya_mavi'); m.kutu((w+.2, .05, .43), (0, -d/2-.33, 2.60), 'boya_mavi', yuz={'-y': '#gumruk'}); m.kutu((1.0, .36, .04), (0, -d/2-.10, 1.16), 'galvaniz'); pass
    m.kutu((.09, .13, .02), (-.22, -d/2-.12, 1.20), 'kadife', rot=(0, 0, -15)); m.kutu((.09, .13, .02), (-.20, -d/2-.13, 1.22), 'pl_mavi', rot=(0, 0, 10)); m.kutu((.21, .29, .004), (.12, -d/2-.12, 1.20), 'saten', rot=(0, 0, 12)); m.torna([(.022, 0), (.028, .02), (.012, .035), (.018, .085), (0, .09)], 'ceviz', (.36, -d/2-.12, 1.20), 8, kapali=False)
    m.kutu((.74, .04, 1.88), (.30, d/2+.0, .16), 'boya_mavi'); m.pano(.48, .60, (.30, d/2+.0215, 1.60), '#cam_pencere', (0, 0, 180)); m.kure(.026, (.02, d/2+.045, 1.04), 'galvaniz', 7, 5); [m.pano(.11, .11, (s*(w/2-.18), -d/2-.356, 2.40), '#l_yesil' if s > 0 else '#l_kirmizi') for s in (-1, 1)]; [m.kutu((.13, .05, .13), (s*(w/2-.18), -d/2-.33, 2.335), 'pl_siyah') for s in (-1, 1)]
    with m.yerde((w/2-.10, d/2, .0), (0, 0, 180)): m.kutu((.42, .14, .30), (0, -.09, 2.02), 'boya_gri', yuz={'-y': '#klima_on'})
    m.boru([(-.8, .4, 2.6), (-.8, .4, 4.2)], .022, 'galvaniz', 7); m.kure(.035, (-.8, .4, 4.22), 'boya_sari', 7, 4); H = [[(-.78+.225*i, .4+.05*math.sin(i*1.5), zz-.012*i) for i in range(5)] for zz in (3.55, 4.15)]; m.orgu(H, '#bayrak', cift=1); return m
def e_bariyer():
    """Govde + Kol (kol Govde'nin tepesindeki mile göre döner)."""
    m = M(82); m.pah((.36, .36, 1.05), (0, 0, 0), 'boya_sari', r=.025); m.kutu((.42, .42, .05), (0, 0, 0), 'beton'); [m.kutu((.366, .366, .10), (0, 0, z), 'boya_koyu', at='+z -z') for z in (.72,)]; m.pano(.17, .227, (0, -.1815, .44), '#tehlike'); m.torna([(.065, 0), (.06, .03), (.045, .08), (0, .10)], 'bal', (0, .06, 1.05), 9, kapali=False, ton=(1, .75, .5)); g = m.nesne('Govde', kir=.5)
    k = M(83); L = 4.2; [k.kutu((L/4, .05, .10), (.35+L/4*(i+.5), 0, -.05), 'pl_beyaz', yuz={'-y': '#uyari_serit', '+y': '#uyari_serit'}) for i in range(4)]; k.kutu((.75, .08, .14), (-.02, 0, -.07), 'boya_koyu'); k.kutu((.24, .15, .26), (-.42, 0, -.13), 'beton'); k.torna([(.07, 0), (.06, .02), (0, .022)], 'galvaniz', (0, -.04, 0), 10, rot=(90, 0, 0), kapali=False); k.torna([(.15, 0), (0, .001)], '@dur', (2.45, -.030, 0), 16, rot=(90, 0, 0), kapali=False); k.torna([(0, 0), (.15, 0)], 'galvaniz', (2.45, -.028, 0), 16, rot=(90, 0, 0), kapali=False); o = k.nesne('Kol', zemin=False); o.location = (0, -.26, .92); return montaj('bariyer', [g, o])
ESYA['bariyer'] = (e_bariyer, {})
@esya(kir=.6)
def e_koni(): m = M(84); m.pah((.38, .38, .032), (0, 0, 0), 'pl_siyah', r=.012); m.torna([(.145, .032), (.118, .17), (.096, .27), (.070, .40), (.050, .50), (.030, .60), (.024, .605), (0, .600)], ['pl_turuncu', 'pl_beyaz', 'pl_turuncu', 'pl_beyaz', 'pl_turuncu', 'pl_turuncu', 'lak_siyah'], n=14, kapali=False); return m
@esya(kir=.3)
def e_tabela_bos(): m = M(85); m.boru([(0, 0, 0), (0, 0, 2.36)], .030, 'galvaniz', 7); m.torna([(.13, 0), (.12, .05), (.04, .08)], 'beton', n=9, kapali=False); m.kutu((.94, .035, .54), (0, -.045, 1.72), 'boya_koyu'); m.pano(.88, .48, (0, -.0635, 1.99), 'boya_beyaz'); [m.kutu((.10, .03, .03), (0, -.02, z), 'galvaniz') for z in (1.82, 2.12)]; return m

# ------------------------------------------------------------------ kız isteme (doku: esy_soz)
def fincan(m, x, y, z, rz=0, n=14, k=1.):
    """Türk kahvesi fincanı, tabağı ve köpüğü."""
    with m.yerde((x, y, z), (0, 0, rz), k):
        m.torna([(0, .004), (.030, .004), (.056, .011), (.059, .0135)], '@sz_f_tabak', n=n+2, kapali=False); m.torna([(.058, .0135), (.032, .0), (0, .0)], 'sz_porselen', n=max(8, n-2), kapali=False)
        m.torna([(.019, .005), (.0215, .009), (.0285, .022), (.0325, .040), (.0355, .058)], '*sz_fincan', n=n, kapali=False); m.torna([(.0355, .058), (.0335, .0585), (.0315, .051)], 'sz_porselen', n=n, kapali=False); m.torna([(.0318, .051), (0, .0515)], '@sz_kahve', n=n, kapali=False)
        m.boru([(.031, 0, .049), (.047, 0, .052), (.054, 0, .040), (.045, 0, .027), (.029, 0, .024)], .0034, 'sz_porselen', 5, uc=False)
def su_bardagi(m, x, y, z, n=10): m.torna([(.022, 0), (.024, .004), (.0285, .088)], '*sz_su', (x, y, z), n, kapali=False); m.torna([(.0285, .088), (.026, .076), (0, .076)], 'sz_su', (x, y, z), n, kapali=False)
def gumus_tepsi(m, a, b, n=26):
    """Oval gümüş tepsi: kabartmalı taban, kalkık kenar, iki kulp."""
    m.torna([(0, .005), (.80, .005), (.93, .012), (1, .030)], '@sz_gumus_tepsi', n=n, olc=(a, b), kapali=False); m.torna([(1.02, .031), (.94, .006), (.8, 0), (0, 0)], 'sz_gumus', n=n, olc=(a, b), kapali=False); m.torna([(1, .030), (1.01, .034), (1.02, .031)], 'sz_gumus', n=n, olc=(a, b), kapali=False)
    for s in (-1, 1): m.boru([(s*a*.97, -.062, .028), (s*(a+.022), -.056, .050), (s*(a+.034), 0, .056), (s*(a+.022), .056, .050), (s*a*.97, .062, .028)], [.006, .005, .0065, .005, .006], 'sz_gumus', 6)
def fiyonk(m, yer, k=1., rot=None, dok='sz_kurdele'):
    """Kurdele fiyonk: iki halka, iki kuyruk, düğüm."""
    with m.yerde(yer, rot, k):
        for s in (-1, 1):
            H = [[(s*x, y, z+dz) for x, z in ((.0, .004), (.020, .020), (.042, .020), (.050, .008), (.040, .001), (.018, .001), (.0, .003))] for y, dz in ((-.010, 0), (.010, .002))]; m.orgu(H if s < 0 else H[::-1], dok, cift=1)
            H = [[(s*(x+dx), y+dy, z) for x, y, z in ((.004, -.004, .004), (.018, -.028, .006), (.030, -.056, .002))] for dx, dy in ((-.007, -.004), (.009, .004))]; m.orgu(H if s > 0 else H[::-1], dok, cift=1)
        m.kure((.009, .010, .008), (0, 0, .007), dok, 7, 4)
@esya()
def e_fincan(): m = M(90); fincan(m, 0, 0, 0, 0, 16, 1.12); return m
@esya()
def e_kahve_tepsi():
    """Dört fincan, iki bardak su, lokum. Elif'in elindeki tepsi."""
    m = M(91); gumus_tepsi(m, .235, .160)
    for x, y, r in ((-.135, -.062, -35), (-.012, -.082, -70), (.118, -.062, -20), (-.145, .062, 40)): fincan(m, x, y, .0055, r, 12)
    su_bardagi(m, -.045, .062, .0055); su_bardagi(m, .022, .085, .0055)
    m.torna([(0, .004), (.03, .004), (.048, .012)], '@sz_f_tabak', (.118, .058, .0055), 14, kapali=False); m.torna([(.048, .012), (.03, 0)], 'sz_porselen', (.118, .058, .0055), 12, kapali=False)
    for i in range(6): a = i*60; m.kutu((.017, .017, .014), (.118+(.024*math.cos(math.radians(a)) if i else 0), .058+(.024*math.sin(math.radians(a)) if i else 0), .011), ('sz_gul_p', 'sz_bez')[i % 2], rot=(0, 0, a+15), at='-z')
    return m
@esya()
def e_soz_tepsi():
    """Söz tepsisi: kadife yastıkta kırmızı kurdeleyle bağlı iki yüzük, yanında makas."""
    m = M(92); gumus_tepsi(m, .205, .150)
    n = 8; H = [[((i/n-.5)*.256, (j/n-.5)*.168, .008+.030*(max(0, 1-(2*i/n-1)**4)*max(0, 1-(2*j/n-1)**4))**.5) for i in range(n+1)] for j in range(n+1)]; m.orgu(H, 'sz_kadife')
    m.boru([H[0][i] for i in range(n+1)]+[H[j][n] for j in range(1, n+1)]+[H[n][i] for i in range(n-1, -1, -1)]+[H[j][0] for j in range(n-1, 0, -1)], .0042, 'sz_altin', 5, kapali=True); [m.kure(.010, (s*.128, t*.084, .012), 'sz_altin', 6, 4) for s in (-1, 1) for t in (-1, 1)]
    zz = .0385
    for s in (-1, 1): m.torna([(.0205, 0), (.0225, .0), (.0232, .005), (.0225, .010), (.0205, .010)], 'sz_altin', (s*.075, .036, zz+.013), 20, rot=(40, 0, s*12), kapali=False); m.torna([(.0205, .010), (.0198, .005), (.0205, 0)], 'sz_altin', (s*.075, .036, zz+.013), 20, rot=(40, 0, s*12), kapali=False)
    P = [(-.064, .036, zz+.018), (-.050, .024, zz+.010), (-.028, .010, zz+.002), (0, .012, zz+.003), (.028, .010, zz+.002), (.050, .024, zz+.010), (.064, .036, zz+.018)]; m.orgu([[(x, y-.0055, z) for x, y, z in P], [(x, y+.0055, z+.002) for x, y, z in P]], 'sz_kurdele', cift=1); fiyonk(m, (0, .012, zz+.002), .95)
    with m.yerde((.0, -.040, zz-.001), (0, 0, 9)):                                                    # makas: x boyunca, hafif açık
        for s in (-1, 1):
            r = 7*s; q = lambda x, y: (x*math.cos(math.radians(r))-y*math.sin(math.radians(r)), x*math.sin(math.radians(r))+y*math.cos(math.radians(r)))
            m.orgu([[(*q(x, y0*s), .005+.0022*(s > 0)) for x, y0, y1 in ((-.006, -.0045, .0055), (.03, -.0045, .0055), (.078, -.0008, .0010))], [(*q(x, y1*s), .005+.0022*(s > 0)) for x, y0, y1 in ((-.006, -.0045, .0055), (.03, -.0045, .0055), (.078, -.0008, .0010))]][::s], 'sz_gumus', cift=1)
            m.boru([(*q(-.004, 0), .006), (*q(-.020, .004*-s), .006), (*q(-.030, .009*-s), .006)], .003, 'sz_altin', 5); x, y = q(-.044, .013*-s); m.halka(.0145, .0032, (x, y, .006), 'sz_altin', 12, 5)
        m.torna([(.0048, .004), (.0048, .010), (0, .0105)], 'sz_altin', n=8, kapali=False)
    return m
def gul(m, yer, rot, r, dok):
    """Katmer gül: sarmal göbek + dışa kıvrık taç yaprakları."""
    with m.yerde(yer, rot, r):
        m.torna([(.46, .05), (.40, .50), (.15, .62), (0, .54)], '*'+dok, n=6, kapali=False)
        for kat, (n, a0, R, boy, yat) in enumerate(((4, 20, .50, .95, .14), (5, 0, .62, .92, .52))):
            for i in range(n):
                g = 360/n*i+a0; W = 2*R*math.tan(math.pi/n)*1.12; H = [[(W*(u-.5)*(1 if v else .6)*(1.0 if v < 2 else .86), -(R*.72+yat*(v/2)**1.6+(.10*(1-(2*u-1)**2) if v else 0)), -.38+boy*v/2-(.10*(2*u-1)**2 if v == 2 else 0)) for u in (0, .5, 1)] for v in ((0, 1, 2) if kat else (0, 2))]; m.orgu(H, '#'+dok, mt((0, 0, 0), (0, 0, g)))
@esya()
def e_cicek_buket():
    """Kız isteme çiçeği: güller, yeşillik, desenli kâğıt, kırmızı kurdele. Tutma yeri z=.12."""
    m = M(93); q = m.q; L = [(0, 0, 0)]+[(24, a, 1) for a in range(0, 360, 60)]+[(43, a+20, 2) for a in range(0, 360, 45)]
    for i, (e, a, k) in enumerate(L):
        a += q.uniform(-7, 7); e += q.uniform(-3, 3); er, ar = math.radians(e), math.radians(a); d = V((math.sin(er)*math.cos(ar), math.sin(er)*math.sin(ar), math.cos(er))); p = V((0, 0, .245))+d*(.165-.01*(k == 2)); gul(m, p, (0, e, a), .054 if k < 2 else .050, ('sz_gul_k', 'sz_gul_b', 'sz_gul_k', 'sz_gul_p')[(i*3+k) % 4])
    for i in range(13): a = i*27.7+10; e = 47+q.uniform(-6, 5); er, ar = math.radians(e), math.radians(a); d = V((math.sin(er)*math.cos(ar), math.sin(er)*math.sin(ar), math.cos(er))); m.kart(.055, .10, V((0, 0, .235))+d*.112, '#sz_yaprak', (-e, 0, a-90), cift=True)
    n0 = len(m.bm.faces)
    for kat, (R, h, t) in enumerate(((.150, .375, 0), (.172, .335, .4))):                                 # iki kat kâğıt külah, ağzı dalgalı
        n = 16; f = lambda i, v: (lambda A, r: (r*math.cos(A), r*math.sin(A), .06+(h-.06)*v+(.030*math.sin(4*A+t) if v == 1 else 0)))(2*pi*i/n+t, .024+.008*kat+(R-.024)*v**1.15); m.orgu([[f(i, v) for i in range(n+1)] for v in (0, .5, 1)], '#sz_ambalaj', cift=1)
    m.bm.faces.ensure_lookup_table(); m.kart_ += [m.bm.faces[i] for i in range(n0, len(m.bm.faces))]       # kâğıt kendi arka yüzünü gölgeliyordu: örtme hesabına girmez
    n = 14; m.torna([(.050, 0), (.026, .06)], 'sz_ambalaj', n=n, kapali=False); m.torna([(.040, .001), (.024, .055)][::-1], 'sz_ambalaj', n=n, kapali=False); m.torna([(.030, .055), (.033, .066), (.034, .082)], 'sz_kurdele', n=n, kapali=False); fiyonk(m, (0, -.036, .072), 1.5, (90, 0, 0)); [m.boru([(.012*math.cos(a), .012*math.sin(a), .012), (.01*math.cos(a), .01*math.sin(a), .07)], .004, 'sz_yaprak', 4) for a in (0, 1.6, 3.1, 4.7)]; return m
@esya()
def e_defter():
    """Tayfun'un düğün defteri: kim ne taktı. Kapalı, arası pusula dolu, kalemi üstünde; kapağı yukarı bakar."""
    m = M(94); w, d, h = .150, .205, .022; m.kutu((w, d, .003), (0, 0, 0), 'sz_defter_arka'); m.kutu((w-.007, d-.008, h-.006), (.0015, 0, .003), 'sz_sayfa', at='+z -z'); m.kutu((w, d, .003), (0, 0, h-.003), 'sz_defter_arka', yuz={'+z': '#sz_defter_on'}, rot=(0, 0, 0))
    m.boru([(-w/2, -d/2, h/2), (-w/2, d/2, h/2)], h/2, 'sz_defter_arka', 8)
    for x, y, z, r in ((.052, .075, .009, 6), (.056, .02, .013, -9), (.05, -.045, .007, 4)): m.kutu((.075, .05, .0006), (x, y, z), 'sz_porselen', yuz={'+z': '#sz_pusula'}, rot=(0, 0, r))
    m.orgu([[(.028, -d/2-.026, .011), (.028, -d/2, .012), (.028, -d/2+.02, .012)], [(.038, -d/2-.030, .011), (.038, -d/2, .012), (.038, -d/2+.02, .012)]], 'sz_kurdele', cift=1)
    m.boru([(-.052, -.085, h+.0045), (-.046, .045, h+.0045)], .0042, 'sz_altin', 7); m.boru([(-.0523, -.092, h+.0045), (-.052, -.085, h+.0045)], [.0012, .0038], 'sz_siyah', 7); m.kutu((.0025, .034, .0018), (-.0468, .022, h+.0082), 'sz_gumus', rot=(0, 0, -2.6)); return m

# ------------------------------------------------------------------ üretim / önizleme
def yap(ad):
    f, ay = ESYA[ad]; r = f(); return r if isinstance(r, list) else [r.nesne(ad, **ay)]
def uret(sec):
    for a in sec or ESYA:
        temizle(); L = yap(a); fbx(CIK+a+'.fbx', L); ms = [o for o in L if o.type == 'MESH']; lo, hi = sinir(L); print('UCGEN', a, sum(ucgen(o) for o in ms), 'boy', [round(x, 2) for x in hi-lo], 'alt', round(lo.z, 3), 'malzeme', sorted({q.name for o in ms for q in o.data.materials}), flush=True)
def al(ad, yer=(0, 0, 0), rz=0, k=1.):
    """Önizlemede FBX'in kendisi okunur: dışa aktarım da denetlenmiş olur."""
    e = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=CIK+ad+'.fbx', colors_type='SRGB'); y = [o for o in bpy.data.objects if o not in e]; K = mt(yer, (0, 0, rz)) @ Matrix.Scale(k, 4); bpy.context.view_layer.update()
    for o in y:
        if not o.parent: o.matrix_world = K @ o.matrix_world
        if o.type == 'MESH':
            for s in o.material_slots: n = s.material.name.split('.')[0]; s.material = _mal(n)
    bpy.context.view_layer.update(); return y
def _mal(n):
    x = bpy.data.materials.get('_'+n)
    if not x: eski = bpy.data.materials.get(n); eski and setattr(eski, 'name', 'fbx_'+n); x = malzeme(n); x.name = '_'+n
    return x
def zemin(yol='parke'):
    """Taş döşeli zemin (yalnız önizleme)."""
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, -.001)); o = bpy.context.object; t = bpy.data.materials.new('zemin'); t.use_nodes = True; n = t.node_tree; b = n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .9; i = n.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(ZEMIN[yol]); k = n.nodes.new('ShaderNodeMapping'); k.inputs['Scale'].default_value = (.45,)*3; c = n.nodes.new('ShaderNodeTexCoord'); n.links.new(c.outputs['Object'], k.inputs[0]); n.links.new(k.outputs[0], i.inputs[0]); n.links.new(i.outputs[0], b.inputs['Base Color']); o.data.materials.append(t); return o
def raf(z, w, y=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, y, z-.02)); o = bpy.context.object; o.scale = (w, .5, .04); t = bpy.data.materials.get('raf') or bpy.data.materials.new('raf'); t.use_nodes = True; t.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.30, .19, .11, 1); o.data.materials.append(t)
ZEMIN = dict(parke=PH+'tex/concrete_wall_004.jpg', tahta=PH+'tex/terracotta_floor_tiles.jpg')
SAYFA = dict(
    raf1=[['cay_bardagi', 'cay_tepsisi', 'demlik', 'tavla', 'su_tasi', 'simit', 'nazar'], ['cikolata_kutu', 'kahve_paket', 'krem_kutu', 'parfum', 'deterjan', 'matkap_kutu', 'oyuncak_araba', 'telefon'], ['altin_kese', 'zurna', 'davul', 'salca_kovasi', 'tursu_bidon', 'poset', 'koli', 'bavul']],
    orta=[['kahve_masa', 'okey_masasi', 'kahve_sandalye', 'tabure', 'plastik_sandalye', 'sandalye_dugun', 'dugun_masa'], ['saksi', 'saksi_kil', 'cali', 'klima', 'canak_anten', 'plastik_kasa', 'cop_poseti', 'cop_konteyner'], ['el_arabasi', 'demir_filiz', 'tugla_yigini', 'cimento_torba', 'koni', 'bank', 'bariyer']],
    buyuk=[['simit_arabasi', 'buzdolabi_dondurma', 'meyve_tezgahi', 'guneslik_masa', 'tabela_bos', 'trafik_isigi'], ['kayik', 'balikci_olta', 'durak', 'gumruk_kulube'], ['sahne', 'tente', 'camasir_ipi', 'bayrak_ip']],
    uzun=[['agac_cinar', 'agac_servi', 'sokak_lambasi', 'elektrik_diregi']], soz=[['fincan', 'kahve_tepsi', 'soz_tepsi', 'cicek_buket', 'defter']], hayvan=[['kedi', 'guvercin', 'marti', 'kopek']])
def onizle(kls, sec):
    os.makedirs(kls, exist_ok=True)
    for s in sec or list(SAYFA)+['kahve', 'bufe']:
        temizle(); yol = f'{kls}/esy_{s}.jpg'
        if s == 'kahve':
            zemin('tahta'); al('okey_masasi', (0, 0, 0), 8); al('kahve_masa', (1.62, .75, 0), -14); [al('kahve_sandalye', (x, y, 0), r) for x, y, r in ((0, .80, 0), (-.82, .10, 90), (2.36, .72, -80))]; al('tabure', (.30, -.80, 0), 20); al('plastik_sandalye', (1.45, 1.6, 0), 6); al('demlik', (1.62, .92, .742), 40); al('tavla', (1.42, .62, .742), 10, .8); al('simit', (1.80, .62, .742)); al('cay_bardagi', (1.75, .75, .742), 60); al('kedi', (1.05, -.35, 0), 25); al('saksi', (.80, 1.75, 0), 15); al('nazar', (0, 0, -5)); sahne((1200, 800), (-.75, -2.0, 1.72), (.55, .25, .60), yol, 34, 24)
            sahne((1200, 760), (-.42, -.95, 1.28), (.02, -.02, .74), yol.replace('kahve', 'kahve_yakin'), 42, 20); sahne((1200, 760), (1.05, -.42, 1.28), (1.60, .72, .76), yol.replace('kahve', 'kahve_tavla'), 50, 20); continue
        if s == 'bufe': zemin(); al('tostci_bufe'); al('tabure', (-.9, -2.0, 0), 20); al('guvercin', (.9, -2.3, 0), 50); al('koni', (2.1, -1.2, 0)); l = bpy.data.objects.new('ampul', bpy.data.lights.new('ampul', 'AREA')); l.data.energy = 45; l.data.size = 2.2; l.data.color = (1, .86, .66); l.location = (0, -.2, 2.45); bpy.context.scene.collection.objects.link(l); sahne((1200, 860), (-2.1, -5.6, 1.75), (0, -.4, 1.45), yol, 40, 20); sahne((1200, 760), (-.45, -2.55, 1.85), (-.12, -.5, 1.58), yol.replace('bufe', 'bufe_yakin'), 30, 24); continue
        L = SAYFA[s]; zemin(); sat = []
        for r in L:
            x = 0; G = []; H = 0; D = 0
            for ad in r: o = al(ad, rz=-48 if s == 'hayvan' else 0); lo, hi = sinir(o); G.append((o, lo, hi)); H = max(H, hi.z-lo.z); D = max(D, hi.y-lo.y)
            bos = .10*H+.03; W = sum((h-l).x for o, l, h in G)+bos*(len(G)-1); x = -W/2
            for o, lo, hi in G: [setattr(q, 'matrix_world', Matrix.Translation((x-lo.x, 0, 0)) @ q.matrix_world) for q in o if not q.parent]; x += hi.x-lo.x+bos
            bpy.context.view_layer.update(); sat.append((G, W, H, D))
        W = max(w for g, w, h, d in sat)
        if s == 'raf1':
            t = 0
            for G, w, h, d in sat[::-1]:
                k = W/w
                for o, lo, hi in G: [setattr(q, 'matrix_world', Matrix.Translation((0, 0, t)) @ Matrix.Scale(k, 4) @ q.matrix_world) for q in o if not q.parent]
                raf(t, W*1.06); t += h*k*1.12+.05
            f = 50; D = max(W*1.1, t*1.08)*f/36*1.05; px = (1200, int(1200*min(1.1, t*1.06/(W*1.1)))); sahne(px, (0, -D, t*.60), (0, 0, t*.485), yol, f, 16); continue
        for i, (G, w, h, d) in enumerate(sat):
            for j, (G2, *_) in enumerate(sat): [setattr(q, 'hide_render', j != i) for o, *_ in G2 for q in o]
            f = 50; ek = h+d*.45; D = max(w*1.06, ek*1.9)*f/36+d*.5; sahne((1200, int(1200*min(.75, max(.36, ek*1.2/(w*1.06))))), (-w*.10, -D*.94, h*.5+D*.32), (0, 0, h*.46), yol.replace('.jpg', f'{i+1}.jpg'), f, 14)
if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['uret']
    if a[0] == 'uret': uret(a[1:])
    elif a[0] == 'onizle': onizle(a[1], a[2:])
    elif a[0] == 'hepsi': uret([]); onizle(a[1], a[2:])
