"""Dokulu araçlar -> Assets/Models/Arac/<id>.fbx. Ölçü ve atlas: araclar_doku.py
Sıra:  bl.sh -b -P araclar.py -- jant        (jant resimleri)      python3 araclar_doku.py      (dokular)
       bl.sh -b -P araclar.py -- [id ...]    (FBX)                 bl.sh -b -P araclar.py -- --onizle KLASÖR id ...
Düğümler: kök boş nesne > Govde, TekerFL/FR/RL/RR (motorda TekerF/TekerR), Direksiyon (+TavanYuk). Ön = -Y, sürücü solda = +X.
Malzemeler: arc_boya (gri taban x köşe rengi), arc_parca (atlas), arc_cam (saydam), arc_vapur."""
import bpy, bmesh, sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector as V, Matrix, Euler
from mathutils.bvhtree import BVHTree
import araclar_doku as D
from araclar_doku import SPEC, ara, boya_uv, parca_uv, cam_uv
pi = math.pi; rad = math.radians; MODEL = os.path.join(D.KOK, 'Assets', 'Models', 'Arac'); MALZ = ['arc_boya', 'arc_parca', 'arc_cam', 'arc_vapur']
def yum(t): t = max(0, min(1, t)); return t*t*(3-2*t)
def dogrusal(h): return tuple(((c/255+.055)/1.055)**2.4 if c > 10 else c/255/12.92 for c in h)

# ------------------------------------------------------------------ örgü toplayıcı
class Orgu:
    """Yüzleri (konum, normal, uv, renk, malzeme) olarak biriktirir."""
    def __init__(s): s.F = []
    def yuz(s, P, N, U, mal, renk=(1, 1, 1)): s.F.append([[V(p) for p in P], [V(n) for n in N], U, mal, renk])
    def ekle(s, bm, mal, uvf, renk=(1, 1, 1), aci=42, mat=None, ayna=False, norm=None, duzelt=True):
        """bm'yi kopyalar ve serbest bırakır. uvf(p,n)->(u,v) yerel koordinatta. norm(p,n)->normal verilirse o kullanılır."""
        if duzelt: bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.normal_update(); ca = math.cos(rad(aci)); L = []
        for f in bm.faces:
            N = []; U = []
            for l in f.loops:
                if norm: n = norm(l.vert.co, f.normal)
                else:
                    n = V((0, 0, 0))
                    for g in l.vert.link_faces:
                        if g.normal.dot(f.normal) > ca: n += g.normal*min(g.calc_area(), .05)
                    n = n.normalized() if n.length > 1e-9 else f.normal.copy()
                N.append(n); U.append(uvf(l.vert.co, f.normal))
            L.append(([l.vert.co.copy() for l in f.loops], N, U))
        bm.free(); r3 = mat.to_3x3().inverted().transposed() if mat else None
        for P, N, U in L:
            if mat: P = [mat @ p for p in P]; N = [(r3 @ n).normalized() for n in N]
            s.F.append([P, N, U, mal, renk])
            if ayna: s.F.append([[V((-p.x, p.y, p.z)) for p in P[::-1]], [V((-n.x, n.y, n.z)) for n in N[::-1]], U[::-1], mal, renk])
        return s
    def tasi(s, m):
        r = m.to_3x3(); s.F = [[[m @ p for p in P], [r @ n for n in N], U, a, c] for P, N, U, a, c in s.F]; return s
    def kat(s, o, m=None):
        for P, N, U, a, c in o.F: s.F.append([[m @ p for p in P], [m.to_3x3() @ n for n in N], U, a, c] if m else [P, N, U, a, c])
        return s
    def ucgen(s): return sum(len(f[0])-2 for f in s.F)
    # -- ilkel parçalar (hepsi arc_parca hücresi 'ad' ya da boya)
    def kutu(s, boy, yer, ad, r=0, rot=None, dar=(1, 1), kay=(0, 0), ayna=False, renk=(1, 1, 1), don=0, mal=1, id='duz', at=()):
        """Tabanı 'yer'de kutu; r pah; at: atılacak yüzler ('-z','+z'...)."""
        t = bmesh.new(); bmesh.ops.create_cube(t, size=1)
        if at: bmesh.ops.delete(t, geom=[f for f in t.faces if any(f.normal['xyz'.index(k[1])]*(1 if k[0] == '+' else -1) > .9 for k in at)], context='FACES')
        for v in t.verts:
            u = v.co.z > 0; v.co = V((v.co.x*boy[0]*(dar[0] if u else 1)+(kay[0] if u else 0), v.co.y*boy[1]*(dar[1] if u else 1)+(kay[1] if u else 0), (v.co.z+.5)*boy[2]))
        if r: bmesh.ops.bevel(t, geom=t.edges[:], offset=r, segments=1, profile=.5, affect='EDGES', clamp_overlap=True)
        m = Matrix.Translation(V(yer)) @ (Euler([rad(a) for a in rot]).to_matrix().to_4x4() if rot else Matrix())
        def uv(p, n):
            a = (p.x/boy[0]+.5, p.y/boy[1]+.5, p.z/boy[2]); k = max(range(3), key=lambda i: abs(n[i]))
            u, w = {0: (a[1] if n.x > 0 else 1-a[1], a[2]), 1: (a[0] if n.y < 0 else 1-a[0], a[2]), 2: (a[0], a[1])}[k]
            if don == 2: u, w = .023+.05*w, 1-u*.9
            elif don: u, w = w, 1-u
            return parca_uv(ad, u, w)
        if mal == 0: b = boyauv(id); r3 = m.to_3x3(); uv = lambda p, n: b(m @ p, r3 @ n)
        return s.ekle(t, mal, uv, renk, mat=m, ayna=ayna, duzelt=not at)
    def torna(s, prof, ad, yer=(0, 0, 0), n=12, eksen='z', rot=None, ayna=False, renk=(1, 1, 1), olc=(1, 1, 1), kapak=True, aci=42):
        """prof [(r,z)] alttan üste döner cisim; u çevre, v boy."""
        t = bmesh.new(); H = []; 
        for r, z in prof: H.append([t.verts.new((0, 0, z*olc[2]))]*n if r < 1e-6 else [t.verts.new((r*math.cos(2*pi*k/n)*olc[0], r*math.sin(2*pi*k/n)*olc[1], z*olc[2])) for k in range(n)])
        for a, b in zip(H, H[1:]):
            for k in range(n):
                q = []; [q.append(v) for v in (a[k], a[(k+1) % n], b[(k+1) % n], b[k]) if v not in q]; len(q) > 2 and t.faces.new(q)
        if kapak: [t.faces.new(h) for h, p in ((H[0], prof[0]), (H[-1], prof[-1])) if p[0] > 1e-6]
        z0, z1 = prof[0][1]*olc[2], prof[-1][1]*olc[2]; R = max(p[0] for p in prof)
        def uv(p, nn):
            if abs(nn.z) > .8: return parca_uv(ad, p.x/R/2+.5, p.y/R/2+.5)
            a = math.atan2(p.y, p.x)/pi; return parca_uv(ad, abs(a), (p.z-z0)/(z1-z0+1e-9))
        m = Matrix.Translation(V(yer)) @ (Euler([rad(a) for a in rot]).to_matrix().to_4x4() if rot else Matrix()) @ Euler({'z': (0, 0, 0), 'x': (0, pi/2, 0), 'y': (-pi/2, 0, 0)}[eksen]).to_matrix().to_4x4()
        return s.ekle(t, 1, uv, renk, mat=m, ayna=ayna, aci=aci)
    def boru(s, nok, r, ad, n=4, kapali=False, ayna=False, renk=(1, 1, 1), mal=1, tekrar=1, uc=True):
        t = bmesh.new(); N = [V(p) for p in nok]; k = len(N); H = []; R = r if isinstance(r, (list, tuple)) else [r]*k
        def yon(i): return ((N[(i+1) % k] if kapali or i < k-1 else N[i])-(N[i-1] if kapali or i > 0 else N[i])).normalized()
        d0 = yon(0); u = (V((0, 0, 1)) if abs(d0.z) < .9 else V((1, 0, 0))).cross(d0).normalized(); on = d0; boy = [0]
        for i in range(k):
            d = yon(i); u = on.rotation_difference(d) @ u; u = (u-d*u.dot(d)).normalized(); w = d.cross(u); on = d
            H.append([t.verts.new(N[i]+(u*math.cos(2*pi*(j+.5)/n)+w*math.sin(2*pi*(j+.5)/n))*R[i]) for j in range(n)])
        lay = {}
        for i in range(k if kapali else k-1):
            a, b = H[i], H[(i+1) % k]
            for j in range(n): t.faces.new((a[j], a[(j+1) % n], b[(j+1) % n], b[j]))
        for i, h in enumerate(H):
            for j, v in enumerate(h): lay[tuple(round(c, 5) for c in v.co)] = (i/(max(1, k-1)), j/n)
        if not kapali and uc: t.faces.new(H[0][::-1]); t.faces.new(H[-1])
        f = (lambda p, nn: parca_uv(ad, lay.get(tuple(round(c, 5) for c in p), (0, 0))[1], (lay.get(tuple(round(c, 5) for c in p), (0, 0))[0]*tekrar) % 1.0001)) if mal == 1 else boyauv('duz')
        return s.ekle(t, mal, f, renk, aci=80, ayna=ayna)
    def dortgen(s, P, ad, renk=(1, 1, 1), ayna=False, uv=((0, 0), (1, 0), (1, 1), (0, 1)), mal=1):
        """Tek yüzlü dörtgen; saat yönü tersi = ön yüz."""
        P = [V(p) for p in P]; n = (P[1]-P[0]).cross(P[2]-P[0]).normalized(); U = [parca_uv(ad, *q) for q in uv]; s.yuz(P, [n]*4, U, mal, renk)
        if ayna: s.yuz([V((-p.x, p.y, p.z)) for p in P[::-1]], [V((-n.x, n.y, n.z))]*4, U[::-1], mal, renk)
        return s
def boyauv(id):
    def f(p, n):
        a = (abs(n.x), abs(n.y), abs(n.z)); y = 'yan' if a[0] >= max(a[1], a[2])*.75 else ('ust' if a[2] >= a[1]*.8 else ('on' if n.y < 0 else 'arka'))
        if id == 'eski_sedan' or id == 'duz': y = ('yan', 'on' if n.y < 0 else 'arka', 'ust')[max(range(3), key=lambda i: a[i])]
        return boya_uv(id, y, p.y, p.x, p.z)
    return f

# ------------------------------------------------------------------ gövde yüzeyi
class Yuzey:
    XF = [0, .36, .68, .88, .965, 1.0]; KK = 3
    def __init__(s, id):
        S = s.S = SPEC[id]; s.id = id; s.f, s.a, s.W = S['f'], S['a'], S['W']; s.ym = (s.f+s.a)/2 if not S.get('tek') else s.a
    def plan(s, q):
        S = s.S; ey = lambda x, n: 1-(max(0, 1-x**n))**(1/n)
        if q <= 1: x = max(0, q); y = s.f+S['cf']*ey(x, S['nf'])
        elif q >= 2: x = max(0, 3-q); y = s.a-S['cr']*ey(x, S['nr'])
        else: x = 1; y = s.f+S['cf']+(q-1)*(s.a-S['cr']-s.f-S['cf'])
        return V((x*s.W*(1-.028*((y-s.ym)/(s.ym-s.f))**2), y))
    def nor(s, q):
        d = s.plan(min(3, q+.004))-s.plan(max(0, q-.004))
        if q <= 0: return V((0, -1))
        if q >= 3: return V((0, 1))
        return V((d.y, -d.x)).normalized()
    def p(s, q, t, dis=0):
        S = s.S; c = s.plan(q); n = s.nor(q); wo, wa, wy = max(0, -n.y)**2, max(0, n.y)**2, n.x**2
        i = ara(S['on'], t)*wo+ara(S['arka'], t)*wa+ara(S['yan'], t)*wy; c = c-n*(i-dis); x = max(0, c.x) if 0 < q < 3 else 0
        zb, zs = ara(S['zb'], c.y), ara(S['zs'], c.y); return V((x, c.y, zb+(zs-zb)*t))
    def q_y(s, y):
        a, b = 0., 3.
        for _ in range(40):
            m = (a+b)/2
            if s.plan(m).y < y: a = m
            else: b = m
        return a
    def t_z(s, q, z): y = s.plan(q).y; zb, zs = ara(s.S['zb'], y), ara(s.S['zs'], y); return (z-zb)/(zs-zb)
    def kubbe(s, y): S = s.S; return S['bombe']*yum((y-s.f)/.55)*(1 if S.get('tek') else yum((s.a-y)/.4))
    def deckz(s, x, y): e = s.W*.90; return ara(s.S['zs'], y)+s.kubbe(y)*(1-min(1, abs(x)/e)**2.2)
    def yarim(s, dense=False):
        """x>=0 yarısı: yan kabuk + kaput/bagaj güvertesi."""
        S = s.S
        if dense: XF = [i/18 for i in range(15)]+[.80, .84, .88, .94, .965, .985, .995, 1]; k = XF.index(.88); T = [i/44 for i in range(45)]; ad = .05
        else: XF = s.XF; k = s.KK; T = [0, .10, .34, .50, .59, .775, .91, 1]; ad = .46
        y0, y1 = s.f+S['cf'], s.a-S['cr']; n = max(2, round((y1-y0)/ad)); Q = XF+[1+i/n for i in range(1, n)]+[3-x for x in XF[::-1]]; t = bmesh.new()
        if not dense: s.Q, s.T = Q, T
        G = [[t.verts.new(s.p(q, w)) for w in T] for q in Q]
        for a, b in zip(G, G[1:]):
            for j in range(len(T)-1): t.faces.new((a[j], b[j], b[j+1], a[j+1]))
        uc = [g[-1] for g in G]; x_k = uc[k].co.x; K = [uc[i].co.x/x_k for i in range(k+1)]; R = []
        for i in range(k, len(Q)-k):
            e = uc[i]; zz = ara(S['zs'], e.co.y); R.append([t.verts.new((e.co.x*f, e.co.y, zz+s.kubbe(e.co.y)*(1-f**2.2))) for f in K[:-1]]+[e])
        def yz(*v):
            q = []; [q.append(w) for w in v if w not in q and not any((w.co-z.co).length < 1e-6 for z in q)]; len(q) > 2 and t.faces.new(q)
        for j in range(k): yz(uc[j], uc[j+1], R[0][j+1], R[0][j])
        for a, b in zip(R, R[1:]):
            for j in range(k): yz(a[j], a[j+1], b[j+1], b[j])
        son = uc[-(k+1):][::-1]
        for j in range(k): yz(R[-1][j], R[-1][j+1], son[j+1], son[j])
        bmesh.ops.remove_doubles(t, verts=t.verts, dist=1e-5); t.normal_update()
        return t
def agac(bm): b = BVHTree.FromBMesh(bm); return b
class NormalKaynak:
    """Sık örgünün yumuşak normallerini en yakın noktadan okur."""
    def __init__(s, bm, simetri=True):
        bmesh.ops.triangulate(bm, faces=bm.faces); bm.normal_update(); bm.faces.ensure_lookup_table(); s.n = []
        for v in bm.verts:
            if simetri and v.co.x < 1e-4: v.normal = V((0, v.normal.y, v.normal.z)).normalized()
        s.t = [([v.co.copy() for v in f.verts], [v.normal.copy() for v in f.verts]) for f in bm.faces]; s.b = BVHTree.FromBMesh(bm)
    def __call__(s, p, n):
        c, _, i, _ = s.b.find_nearest(p); P, N = s.t[i]; a = (P[1]-P[0]).cross(P[2]-P[0]); A = a.length_squared
        if A < 1e-16: return N[0]
        w = [(P[(k+2) % 3]-P[(k+1) % 3]).cross(c-P[(k+1) % 3]).dot(a)/A for k in range(3)]; r = (N[0]*w[0]+N[1]*w[1]+N[2]*w[2]).normalized()
        return r if r.dot(n) > .15 else n
def cerceve(bm, y, z, r, n=12):
    """Yarım gövdeden tekerlek boşluğunu kemer biçiminde keser."""
    ic = [f for f in bm.faces if any(v.co.x > .45 for v in f.verts) and f.calc_center_median().x > .5 and abs(f.normal.x) > .3 and any(abs(v.co.y-y) < r+.5 for v in f.verts)]
    A = [pi*i/n for i in range(n+1)]; pl = []
    for a, b in zip(A, A[1:]): m = (a+b)/2; pl.append((V((0, y+r*math.cos(m)*math.cos((b-a)/2), z+r*math.sin(m)*math.cos((b-a)/2))), V((0, math.cos(m), math.sin(m)))))
    pl += [(V((0, y+r, z)), V((0, 1, 0))), (V((0, y-r, z)), V((0, -1, 0)))]
    for co, no in pl:
        g = set(ic); [g.update(f.edges) for f in ic]; [g.update(f.verts) for f in ic]
        res = bmesh.ops.bisect_plane(bm, geom=list(g), plane_co=co, plane_no=no, dist=1e-5); ic = [f for f in res['geom'] if isinstance(f, bmesh.types.BMFace) and f.is_valid and (f.calc_center_median()-co).dot(no) < 0]
    bmesh.ops.delete(bm, geom=ic, context='FACES')

# ------------------------------------------------------------------ araç kurucu
class Arac:
    def __init__(s, id, renk, jant='spor', kulp='boya', krom=False, acik=False, koltuk='kumas', duz=False, sade=True):
        s.id = id; s.S = SPEC[id]; s.renk = dogrusal(renk); s.o = Orgu(); s.y = Yuzey(id); s.jant = jant; S = s.S; s.uv = boyauv(id); s.krom = krom; s.acik = acik; s.kol = koltuk
        s.nk = NormalKaynak(s.y.yarim(True)); b = s.y.yarim(); s.kabin_veri(); s.guverte_sil(b); s.dusuk = BVHTree.FromBMesh(b)
        for w in ((S['yf'],) if S.get('tek') else (S['yf'], S['yr'])): cerceve(b, w, S['r'], S['kr'])
        s.o.ekle(b, 0, s.uv, s.renk, norm=s.nk, ayna=True, duzelt=False); s.kabin(); s.davlumbaz()
    # -- kabin
    def kabin_veri(s):
        S, c, y = s.S, s.S['cab'], s.y; Wb, Wr = c['Wb'], c['Wr']; N = []; XF = [0, .42, .77, 1]; s.XC = XF
        for i, x in enumerate(XF): N.append([x*(Wb-.045), c['ws'][0]+(c['wsn'][0]-c['ws'][0])*x*x, x*(Wr-.045), c['ws'][1]+(c['wsn'][1]-c['ws'][1])*x*x, 'on' if i < 3 else 'direk'])
        N.append([Wb-.006, c['wsn'][0]+.05, Wr-.006, c['wsn'][1]+.05, 'direk']); Y = c['yan']; ym = (Y[0][0]+Y[-1][0])/2; L = Y[-1][0]-Y[0][0]; bx = lambda q: 1-.035*((q-ym)/(L/2))**2*.8
        for i, (a, b) in enumerate(Y):
            cam = i % 2 == 0; N.append([Wb*bx(a), a, Wr*bx(a), b, 'cam' if cam else 'direk'])
            if cam:
                a2, b2 = Y[i+1]; k = 2 if a2-a > .78 else 1
                for j in range(1, k): f = j/k; N.append([Wb*bx(a+(a2-a)*f), a+(a2-a)*f, Wr*bx(a+(a2-a)*f), b+(b2-b)*f, 'cam'])
        N.append([Wb*.955, c['son'][0], Wr*.955, c['son'][1], 'direk'])
        for i, x in enumerate(XF[::-1]): N.append([x*(Wb-.085), c['rr'][0]-.10*x*x, x*(Wr-.075), c['rr'][1]-.07*x*x, 'arka' if i < 3 else None])
        s.N = N
    def catiz(s, x, y): c = s.S['cab']; return ara(c['cati'], y)+c['bombe']*(1-min(1, abs(x)/c['Wr'])**2)
    def guverte_sil(s, b):
        c = s.S['cab']; k = [f for f in b.faces if f.normal.z > .5 and all(abs(v.co.x) < c['Wb']-.035 and c['ws'][0]+(c['wsn'][0]-c['ws'][0])*(v.co.x/c['Wb'])**2+.02 < v.co.y < c['rr'][0]-.05 for v in f.verts)]; bmesh.ops.delete(b, geom=k, context='FACES')
    def kabin(s):
        S, c, N = s.S, s.S['cab'], s.N; g0, g1 = c['g']; LV = [0, g0, g1, .955, 1]; t = bmesh.new(); VX = []
        for i, (xb, yb, xr, yr, tip) in enumerate(N):
            on, ar = i < 4, i > len(N)-5; zb = s.y.deckz(xb, yb)-.02; zt = s.catiz(xr, yr); T = V((xr, yr, zt-.012)); B = V((xb, yb, zb)); h = []
            d = V((0, -1, 0)) if on else V((0, 1, 0)) if ar else V((1, 0, 0))
            for w in LV:
                if w < 1: p = B.lerp(T, w/.955*.97 if w > .9 else w)+d*(.020 if not (on or ar) else .012)*math.sin(pi*min(1, w))
                else: ic = V((0 if on or ar else -.05, .055 if on else -.055 if ar else 0, 0)); p = V((max(0, xr+ic.x-(.03 if (on or ar) and xr > .4 else 0)), yr+ic.y, 0)); p.y = max(p.y, N[3][3]+.072) if i == 4 else min(p.y, N[-4][3]-.072) if i == len(N)-5 else p.y; p.z = s.catiz(p.x, p.y)      # köşede çatı kaburgaları kesişmesin
                if xb < 1e-6: p.x = 0
                h.append(t.verts.new(p))
            VX.append(h)
        tur = t.faces.layers.int.new('tur'); grup = {}
        for i in range(len(N)-1):
            tip = N[i][4]; a, b = VX[i], VX[i+1]
            for j in range(4):
                f = t.faces.new((a[j], b[j], b[j+1], a[j+1]))
                if j == 1 and tip in ('on', 'cam', 'arka') and not (tip == 'arka' and S.get('kapaliarka')): grup.setdefault(tip if tip != 'cam' else ('cam', s.camno(i)), []).append(f)
        # tavan
        us = [h[-1] for h in VX]; R = []; n4 = len(N)-5; xk = us[3].co.x; K = [us[i].co.x/xk for i in range(4)]
        for i in range(4, n4+1): e = us[i]; R.append([t.verts.new((e.co.x*f, e.co.y, s.catiz(e.co.x*f, e.co.y))) for f in K[:-1]]+[e])
        for j in range(3): t.faces.new((us[j], us[j+1], R[0][j+1], R[0][j]))
        for a, b in zip(R, R[1:]):
            for j in range(3): t.faces.new((a[j], a[j+1], b[j+1], b[j]))
        so = us[:-5:-1]
        for j in range(3): t.faces.new((R[-1][j], R[-1][j+1], so[j+1], so[j]))
        t.normal_update(); nk = s.nkab = NormalKaynak(t.copy()); s.kab_dusuk = nk.b; cam = set(f for g in grup.values() for f in g)
        govde = bmesh.new(); ic = bmesh.new()
        def aktar(hedef, fs, kay=0, ters=False):
            m = {}
            for f in fs:
                q = []
                for v in f.verts:
                    if v not in m: m[v] = hedef.verts.new(v.co-v.normal*kay)
                    q.append(m[v])
                hedef.faces.new(q[::-1] if ters else q)
        aktar(govde, [f for f in t.faces if f not in cam]); s.o.ekle(govde, 0, s.uv, s.renk, norm=nk, ayna=True, duzelt=False)
        aktar(ic, [f for f in t.faces if f not in cam and f.calc_center_median().z > s.y.deckz(0, 0)], .022, True); s.o.ekle(ic, 1, lambda p, n: parca_uv('gri' if s.id in ('araba_orhan', 'minibus', 'taksi') else 'ic', (p.y*.3) % .9+.05, (p.x+p.z)*.3 % .9+.05), (.55, .53, .50) if s.id == 'araba_orhan' else (.40, .39, .37) if s.id in ('minibus', 'taksi') else (.8, .8, .8), ayna=True, duzelt=False)
        Y = c['yan']; ymin, ymax = Y[0][0], Y[-1][0]
        for ad, fs in grup.items():
            b = bmesh.new(); aktar(b, fs); b.normal_update(); ac = s.acik and ad == ('cam', 0); tip = ad if isinstance(ad, str) else 'cam'
            def cerc(kal, der, hucre):
                r = bmesh.ops.inset_region(b, faces=[f for f in b.faces if f.is_valid and f.tag is False], thickness=kal, depth=der, use_even_offset=True, use_boundary=True)['faces']; c_ = bmesh.new(); aktar(c_, r); bmesh.ops.delete(b, geom=r, context='FACES')
                s.o.ekle(c_, 1, lambda p, n: parca_uv(hucre, .5, .75 if hucre == 'krom' else .5), ayna=True, duzelt=False, norm=None if der < -.01 else nk)
            if s.krom and tip == 'cam': cerc(.013, .003, 'krom')
            cerc(.020 if tip == 'cam' else .032, -.004, 'siyah')
            if ac: cerc(.002, -.03, 'siyah'); b.free(); continue
            z0 = min(v.co.z for v in b.verts); z1 = max(v.co.z for v in b.verts); Wb = c['Wb']; tn = tip == 'arka' or (tip == 'cam' and ad[1] > 0 and s.id in ('araba_orhan', 'hatchback_a'))
            h = 'koyu' if tn else 'on' if tip == 'on' else 'yan'; uu = (lambda p: .5+p.x/Wb/2) if tip in ('on', 'arka') else (lambda p: (p.y-ymin)/(ymax-ymin))
            s.o.ekle(b, 2, lambda p, n: cam_uv(h, uu(p), (p.z-z0)/(z1-z0)), ayna=True, duzelt=False, norm=nk)
        t.free()
    def camno(s, i): return sum(1 for k in range(i) if s.N[k][4] == 'direk' and s.N[k+1][4] == 'cam')-1
    # -- yardımcı yüzey örnekleme
    def yp(s, q, t, dis=.008):
        """Gövde yüzeyinde (q,t) noktası; düşük örgüye oturtulup dis kadar dışarı alınır."""
        p = s.y.p(q, t); n = s.nk(p, V((s.y.nor(q).x, s.y.nor(q).y, .2)).normalized()); h = s.dusuk.ray_cast(p+n*.12, -n, .3)[0]; return (h or p)+n*dis, n
    def x_yan(s, y, z):
        z = max(z, ara(s.S['zb'], y)+.012); h = s.dusuk.ray_cast(V((3, y, z)), V((-1, 0, 0)))[0]; return h.x if h else s.S['W']-.05
    def y_uc(s, x, z, on=True):
        h = s.dusuk.ray_cast(V((x, -9 if on else 9, z)), V((0, 1 if on else -1, 0)))[0]; return h.y if h else (s.S['f'] if on else s.S['a'])
    def q(s, k): return {'x': lambda v: v/s.S['W'], 'X': lambda v: 3-v/s.S['W'], 'y': s.y.q_y}[k[0]](k[1])
    def yama(s, A, B, ad, nu=4, nv=2, ayna=True, dis=.008, uv=(0, 1), ters=False, mal=1):
        """Gövdeye oturan yama. A=(yön, m, z_alt, z_üst) iç kenar, B dış kenar; yön: 'x' önden, 'X' arkadan, 'y' yandan."""
        qa, qb = s.q(A), s.q(B); G = []; lo, hi = min(qa, qb), max(qa, qb); z_ = lambda q: ((lambda f: (A[2]+(B[2]-A[2])*f, A[3]+(B[3]-A[3])*f))((q-qa)/(qb-qa)))
        S_ = sorted({qa, qb} | {q for q in s.y.Q if lo+.004 < q < hi-.004}, reverse=qb < qa); nu = len(S_)-1       # düşük örgünün kırılma çizgilerinde bölünür: içine gömülmez
        tz = [(s.y.t_z(q, z_(q)[0]), s.y.t_z(q, z_(q)[1])) for q in S_]; ic = [t for t in s.y.T if all(a+.004 < t < b-.004 for a, b in tz)]; nv = len(ic)+1
        for q, (t0, t1) in zip(S_, tz): G.append([(*s.yp(q, t, dis), parca_uv(ad, uv[0]+(uv[1]-uv[0])*(q-qa)/(qb-qa), (t-t0)/(t1-t0))) for t in [t0]+ic+[t1]])
        for i in range(nu):
            for j in range(nv):
                k = [G[i][j], G[i+1][j], G[i+1][j+1], G[i][j+1]]
                if qb < qa: k = k[::-1]
                P, N, U = zip(*k); s.o.yuz(P, N, list(U), mal); ayna and s.o.yuz([V((-p.x, p.y, p.z)) for p in P[::-1]], [V((-n.x, n.y, n.z)) for n in N[::-1]], list(U)[::-1], mal)
    def yanyazi(s, y0, y1, z0, z1, ad, dis=.009, nu=3):
        """İki yanda da düz okunan yazı bandı."""
        for sx in (1, -1):
            for i in range(nu):
                a, b = i/nu, (i+1)/nu; P = [V((s.x_yan(y, z)+dis, y, z)) for y, z in ((y0+(y1-y0)*a, z0), (y0+(y1-y0)*b, z0), (y0+(y1-y0)*b, z1), (y0+(y1-y0)*a, z1))]; n = (P[1]-P[0]).cross(P[3]-P[0]).normalized()
                if sx > 0: s.o.yuz(P, [n]*4, [parca_uv(ad, *q) for q in ((a, 0), (b, 0), (b, 1), (a, 1))], 1)
                else: s.o.yuz([V((-p.x, p.y, p.z)) for p in P[::-1]], [V((-n.x, n.y, n.z))]*4, [parca_uv(ad, *q) for q in ((1-a, 1), (1-b, 1), (1-b, 0), (1-a, 0))], 1)
    def davlumbaz(s):
        S = s.S; kr = S['kr']; r = S['r']
        for w in ((S['yf'],) if S.get('tek') else (S['yf'], S['yr'])):
            n = 9; H = [[], [], []]; bas = -.18
            for i in range(n+1):
                a = bas+(pi-2*bas)*i/n; cy, cz = math.cos(a), math.sin(a)
                for k, (dr, dx) in enumerate(((.040, .001), (.010, .014), (-.002, -.04))): y, z = w+(kr+dr)*cy, r+(kr+dr)*cz; z = max(z, .20); H[k].append(V((s.x_yan(w+(kr+.03)*cy if k > 0 else y, z)+dx, y, z)))
            t = bmesh.new(); G = [[t.verts.new(p) for p in h] for h in H]
            for a, b in zip(G, G[1:]):
                for i in range(n): t.faces.new((a[i], a[i+1], b[i+1], b[i]))
            t.normal_update(); t.faces.ensure_lookup_table()
            if t.faces[0].normal.x < 0: bmesh.ops.reverse_faces(t, faces=t.faces)
            s.o.ekle(t, 0, lambda p, n: boya_uv(s.id, 'yan', w+(p.y-w)*1.13, 0, max(p.z, .36)), s.renk, aci=60, ayna=True, duzelt=False)
            t = bmesh.new(); x1 = S['W']-.03; x0 = S['W']-.34; A = [pi*i/6 for i in range(7)]; a_ = [t.verts.new((x1, w+kr*math.cos(a), r+kr*math.sin(a))) for a in A]; b_ = [t.verts.new((x0, w+kr*math.cos(a), r+kr*math.sin(a))) for a in A]
            for i in range(6): t.faces.new((a_[i], a_[i+1], b_[i+1], b_[i]))
            t.faces.new(b_); d0, d1 = t.verts.new((x0, w+kr, .2)), t.verts.new((x0, w-kr, .2)); t.faces.new((b_[0], d0, d1, b_[-1])); t.normal_update()
            for f in t.faces:
                c = f.calc_center_median(); 
                if f.normal.dot(V((x1, w, r))-c) < 0: f.normal_flip()
            s.o.ekle(t, 1, lambda p, n: parca_uv('siyah', .5, .5), ayna=True, duzelt=False)
        zb = ara(S['zb'], 0)-.01; x = S['W']-.10; s.o.dortgen([(-x, S['f']+.55, zb), (-x, S['a']-.35, zb), (x, S['a']-.35, zb), (x, S['f']+.55, zb)], 'siyah')
    # -- iç mekân
    def ic(s, yd=-.72, kx=.37, ky=-.02, kz=.40, deri=False, arka=None, yarka=None, arka_kutu=True):
        """yd: göğüs yüzü; (kx,ky,kz): sürücü koltuğu minderi; arka: arka sıra y; yarka: iç kutunun arkası."""
        S, c, o = s.S, s.S['cab'], s.o; X = c['Wb']-.06; zt = ara(S['zs'], 0)-.01; y1 = yarka if yarka is not None else c['rr'][0]-.16; h = 'deri' if deri else 'ic'; zf = .30 if s.id not in ('minibus', 'kamyonet', 'cekici') else .52; R = (.80, .78, .76) if deri else (1, 1, 1)
        o.dortgen([(X, y1, zf), (X, yd-.06, zf), (X, yd-.06, zt), (X, y1, zt)], h, R, ayna=True); o.dortgen([(-X, yd-.06, zf), (X, yd-.06, zf), (X, y1, zf), (-X, y1, zf)], 'ic', (.6, .6, .6)); o.dortgen([(X, y1, zf), (-X, y1, zf), (-X, y1, zt), (X, y1, zt)][::-1], 'ic')
        o.dortgen([(X-.004, y1, zt-.20), (X-.004, yd, zt-.20), (X-.004, yd, zt-.13), (X-.004, y1, zt-.13)], 'ceviz' if deri else 'plastik', ayna=True)
        w0 = c['ws'][0]+.07; zg = zt+.035; Pr = [(w0, s.y.deckz(0, w0)-.03), (yd-.12, zg), (yd-.02, zg-.02), (yd, zg-.10), (yd-.05, zf)]; X2 = X+.01; XG = {w0: X2*.52}
        for (a, za), (b, zb) in zip(Pr, Pr[1:]):
            va, vb = [(zg-z)/(zg-zf) for z in (za, zb)]; ust = b < yd-.05 or za > zg-.03 and zb >= zg-.03
            xa = XG.get(a, X2); o.dortgen([(-xa, a, za), (xa, a, za), (X2, b, zb), (-X2, b, zb)], 'plastik' if ust else 'gosterge', uv=((0, 0), (1, 0), (1, 1), (0, 1)) if ust else ((1, 1-va), (0, 1-va), (0, 1-vb), (1, 1-vb)))
        kol = lambda x, y, ge=.50, bas=True: s.koltuk(x, y, kz, ge, bas)
        kol(kx, ky); kol(-kx, ky)
        if deri: o.kutu((.17, .80, .26), (0, ky-.05, zf), 'plastik', at=('-z',)); o.kutu((.13, .24, .012), (0, ky-.34, zf+.26), 'ceviz'); o.boru([(0, ky-.36, zf+.27), (0, ky-.40, zf+.37)], [.012, .022], 'siyah', 4); o.kutu((.15, .34, .09), (0, ky+.08, zf+.26), 'deri', dar=(.85, .95), renk=R)
        else: o.kutu((.15, .55, .22), (0, ky-.20, zf), 'plastik', at=('-z',))
        for y in (arka or []):
            o.kutu((2*X-.10, .50, .15), (0, y, kz-.02), s.kol, r=0, renk=R, at=('-z',)); o.kutu((2*X-.10, .13, .52), (0, y+.27, kz+.09), s.kol, rot=(-14, 0, 0), dar=(.97, .75), renk=R, at=('-z',))
            for x in (kx, -kx): o.kutu((.25, .09, .15), (x, y+.41, kz+.60), s.kol, renk=R)
        if yarka is not None and not S.get('tek'): o.dortgen([(-X, y1-.02, zt), (X, y1-.02, zt), (X*.9, c['rr'][0]-.02, zt+.01), (-X*.9, c['rr'][0]-.02, zt+.01)], 'plastik')
        m = V((0, c['ws'][1]+.02, s.catiz(0, c['ws'][1])-.10)); o.kutu((.20, .025, .06), m, 'plastik', rot=(10, 0, 0)); s.ayna_y = m
    def koltuk(s, x, y, z, w=.5, bas=True):
        o = s.o; deri = s.kol == 'deri'; r = .035 if deri else 0; R = (.80, .78, .76) if deri else (1, 1, 1)
        o.kutu((w, .50, .16), (x, y, z), s.kol, renk=R, dar=(1, .94), at=('-z',)); o.kutu((w, .13, .60), (x, y+.26, z+.10), s.kol, r=r, rot=(-15, 0, 0), dar=(.80, .8), renk=R); bas and o.kutu((.26, .09, .17), (x, y+.43, z+.70), s.kol, dar=(.8, .7), rot=(-10, 0, 0), renk=R)
    # -- dış ayrıntılar
    def ayna_(s, y, ad=None, dz=.0, boy=(.17, .11, .125), krom=False):
        z = ara(s.S['zs'], y)+.035+dz; x = s.S['cab']['Wb']+.03; o = s.o
        o.kutu(boy, (x+boy[0]*.55, y, z), ad or 'gri', r=.028, ayna=True, renk=(1, 1, 1) if ad else s.renk, mal=1 if ad else 0, dar=(.94, .8), rot=(0, 0, 8)); o.kutu((.10, .05, .03), (x+.0, y, z+.01), 'siyah', ayna=True)
        p = boy[1]/2+.003; o.dortgen([(x+boy[0]*.97, y+p+.012, z+.018), (x+boy[0]*.13, y+p-.010, z+.018), (x+boy[0]*.16, y+p-.016, z+boy[2]-.02), (x+boy[0]*.94, y+p+.006, z+boy[2]-.02)], 'krom', (.75, .85, .95), ayna=True, uv=((0, .55), (1, .55), (1, .9), (0, .9)))
    def kollar(s, ad=None):
        for y, z in D.kapi_kollari(s.id): s.o.kutu((.030, .17, .026), (s.x_yan(y, z)+.010, y, z-.013), ad or 'krom', ayna=True, mal=1 if ad else 0, renk=(1, 1, 1) if ad else s.renk, id=s.id, rot=(-3, 0, 0))
    def silecek(s, x=((.62, .10), (-.02, -.50))):
        for a, b in x:
            P = []
            for f in (0, .5, 1):
                xx = a+(b-a)*f; c = s.S['cab']; y0 = c['ws'][0]+(c['wsn'][0]-c['ws'][0])*(xx/c['Wb'])**2; h = s.kab_dusuk.find_nearest(V((abs(xx), y0+.05+.09*f, s.y.deckz(xx, y0)+.05+.05*f))); p = h[0]+h[1]*(.014 if h[1].z > 0 else -.014); P.append((xx, p.y, p.z))
            s.o.boru(P, .008, 'siyah', 3, uc=False)
    def plaka(s, ad, zo, za, w=.50, h=.108):
        o = s.o
        for on, z in ((1, zo), (0, za)):
            if z is None: continue
            y = min(s.y_uc(0, z+h/2, 1), s.y_uc(w/2, z+h/2, 1))-.004 if on else max(s.y_uc(0, z+h/2, 0), s.y_uc(w/2, z+h/2, 0))+.004; k = -1 if on else 1
            P = [(-w/2, y+k*.016, z), (w/2, y+k*.016, z), (w/2, y+k*.016, z+h), (-w/2, y+k*.016, z+h)] if on else [(w/2, y+.016, z), (-w/2, y+.016, z), (-w/2, y+.016, z+h), (w/2, y+.016, z+h)]
            o.dortgen(P, ad); o.kutu((w+.02, .016+.03, h+.02), (0, y-k*.010, z-.01), 'siyah', at=('+y',) if on else ('-y',))
    def teker(s, r=None, g=.215):
        S = s.S; r = r or S['r']; out = []
        for ad, sx, y in (('TekerFL', 1, S['yf']), ('TekerFR', -1, S['yf']), ('TekerRL', 1, S['yr']), ('TekerRR', -1, S['yr'])): out.append((ad, teker(r, g, s.jant, sx), V((sx*(S['W']-g/2-.018), y, r))))
        return out

def teker(r, w, jant, sx=1, n=15):
    o = Orgu(); h = w/2; rj = r*.70; uvj = lambda p, n_: parca_uv('jant_'+jant, .5+p.y/(2*r)*.98, .5+p.z/(2*r)*.98)
    def halka(P, uvf, aci=50):
        t = bmesh.new(); H = [[t.verts.new((x, q*math.cos(2*pi*k/n), q*math.sin(2*pi*k/n))) for k in range(n)] if q > 1e-6 else [t.verts.new((x, 0, 0))]*n for q, x in P]
        for a, b in zip(H, H[1:]):
            for k in range(n): q = []; [q.append(v) for v in (a[k], a[(k+1) % n], b[(k+1) % n], b[k]) if v not in q]; t.faces.new(q)
        o.ekle(t, 1, uvf, aci=aci, duzelt=False)
    halka([(r*.945, h), (r, h-.03), (r, -h)], lambda p, n_: parca_uv('lastik', abs(math.atan2(p.z, p.y)/pi*8 % 2-1), p.x/w+.5))
    halka([(0, h-.012), (rj*.90, h-.045), (rj*.99, h-.004), (r*.945, h)], uvj, 65)
    t = bmesh.new(); f = t.faces.new([t.verts.new((-h, r*math.cos(2*pi*k/n), r*math.sin(2*pi*k/n))) for k in range(n)]); f.normal_update(); f.normal.x > 0 and f.normal_flip(); o.ekle(t, 1, lambda p, n_: parca_uv('siyah', .5, .5), duzelt=False)
    # yüz yönleri: dışarı
    for F in o.F:
        c = sum(F[0], V())/len(F[0]); g = (F[0][1]-F[0][0]).cross(F[0][2]-F[0][0]); d = V((0, c.y, c.z)).normalized()*.5+V((1 if c.x > 0 else -1, 0, 0))*(1 if abs(c.x) > h-.05 else 0)
        if g.dot(d) < 0: F[0].reverse(); F[1].reverse(); F[2].reverse()
        F[1] = [(-n if n.dot(d) < 0 else n) for n in F[1]]
    if sx < 0:
        for F in o.F: F[0] = [V((-p.x, p.y, p.z)) for p in F[0][::-1]]; F[1] = [V((-q.x, q.y, q.z)) for q in F[1][::-1]]; F[2] = F[2][::-1]
    return o
def direksiyon(R=.185, ad='siyah', orta='plastik'):
    """Simidi yerel XZ düzleminde: Unity'de yerel Z ekseni direksiyon mili olur (Araba.cs bununla döndürür)."""
    o = Orgu(); o.boru([(R*math.cos(2*pi*i/12), 0, R*math.sin(2*pi*i/12)) for i in range(12)], .016, ad, 3, kapali=True)
    for a in (0, 180, 270): o.boru([(0, -.02, 0), (R*math.cos(rad(a)), 0, R*math.sin(rad(a)))], [.022, .013], orta, 3, uc=False)
    o.torna([(.062, -.035), (.055, .012), (0, .018)], orta, n=8, eksen='y'); o.boru([(0, -.03, 0), (0, -.24, 0)], .024, 'siyah', 4, uc=False); return o

# ------------------------------------------------------------------ sahneye yazma
def malzeme(ad):
    m = bpy.data.materials.get(ad)
    if m: return m
    m = bpy.data.materials.new(ad); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; t = nt.nodes.new('ShaderNodeTexImage'); p = os.path.join(D.DOKU, ad+'.png')
    if os.path.exists(p): t.image = bpy.data.images.load(p)
    c = nt.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Renk'; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(t.outputs[0], x.inputs[6]); nt.links.new(c.outputs[0], x.inputs[7]); nt.links.new(x.outputs[2], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = {'arc_boya': .32, 'arc_parca': .55, 'arc_cam': .08, 'arc_vapur': .5}.get(ad, .6)
    if ad == 'arc_boya': b.inputs['Coat Weight'].default_value = .8; b.inputs['Coat Roughness'].default_value = .06
    if ad == 'arc_cam': nt.links.new(t.outputs[1], b.inputs['Alpha'])
    return m
def ao_hesapla(parcalar, ornek=40, mesafe=1.6, zemin=True):
    """Bütün parçaların köşelerine ortam gölgesi; cam ışığı kesmez."""
    P = []; F = []
    for o, m in parcalar:
        for f in o.F:
            if f[3] == 2: continue
            i = len(P); P += [m @ p for p in f[0]]; F.append(list(range(i, i+len(f[0]))))
    if zemin: i = len(P); P += [V((-20, -20, 0)), V((20, -20, 0)), V((20, 20, 0)), V((-20, 20, 0))]; F.append([i, i+1, i+2, i+3])
    b = BVHTree.FromPolygons(P, F); Y = [V((math.cos(i*2.39996)*math.sqrt(max(0, 1-z*z)), math.sin(i*2.39996)*math.sqrt(max(0, 1-z*z)), z)) for i in range(ornek*2) for z in [1-(i+.5)/ornek]]; bel = {}
    for o, m in parcalar:
        r = m.to_3x3()
        for f in o.F:
            A = []; c = sum(f[0], V())/len(f[0])
            for p, n in zip(f[0], f[1]):
                w = m @ (p*.94+c*.06); nn = (r @ n).normalized(); k = tuple(round(q, 3) for q in (*w, *nn))
                if k not in bel:
                    t = s_ = 0
                    for d in Y:
                        q = d.dot(nn)
                        if q < .05: continue
                        t += q; h = b.ray_cast(w+nn*.012, d, mesafe); s_ += q*(1 if h[0] is None else min(1, h[3]/mesafe)*.55)
                    bel[k] = s_/max(t, 1e-6)
                A.append(bel[k])
            f.append(A)
def nesne(ad, o, yer=V((0, 0, 0)), rot=None, ao=(.42, 1.05)):
    """Orgu -> Blender örgüsü; köşeler kaynaklı, özel normaller + 'Renk' köşe rengi."""
    vs = {}; P = []; Fi = []; U = []; N = []; C = []; M_ = []
    for f in o.F:
        ix = []
        for p in f[0]:
            k = (round(p.x, 4), round(p.y, 4), round(p.z, 4))
            if k not in vs: vs[k] = len(P); P.append(p)
            ix.append(vs[k])
        if len(set(ix)) < len(ix):
            tut = [i for i in range(len(ix)) if ix[i] != ix[i-1]]
            if len(tut) < 3 or len(set(ix[i] for i in tut)) < len(tut): continue
        else: tut = range(len(ix))
        A = f[5] if len(f) > 5 else [1]*len(ix); Fi.append([ix[i] for i in tut]); M_.append(f[3])
        for i in tut:
            U.append(f[2][i]); N.append(f[1][i]); g = 1 if f[3] == 2 else min(1, ao[0]+(ao[1]-ao[0])*A[i]); g = g*.5+.5 if f[3] == 2 else g; t = 1-g; C.append((f[4][0]*g, f[4][1]*(g-t*.02), f[4][2]*(g-t*.03), 1))
    me = bpy.data.meshes.new(ad); me.from_pydata(P, [], Fi); kul = sorted(set(M_)); [me.materials.append(malzeme(MALZ[k])) for k in kul]
    uv = me.uv_layers.new(name='UV'); uv.data.foreach_set('uv', [c for u in U for c in u]); ca = me.color_attributes.new('Renk', 'FLOAT_COLOR', 'CORNER'); ca.data.foreach_set('color', [max(0, c) for u in C for c in u])
    me.polygons.foreach_set('material_index', [kul.index(m) for m in M_]); me.polygons.foreach_set('use_smooth', [True]*len(Fi)); me.normals_split_custom_set([n.normalized() if n.length > 1e-6 else V((0, 0, 1)) for n in N]); me.update()
    ob = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(ob); ob.location = yer
    if rot: ob.rotation_euler = [rad(a) for a in rot]
    return ob
def kur(id, L, ao=True, zemin=True, **k):
    """L: [(ad, Orgu, yer, rot)] -> kök + çocuklar. bake_space_transform eksen çevrimini örgülere işler; kök ve çocuklar FBX'te kimlik dönüşümlü kalır (direksiyon eğimi hariç)."""
    L = [(a, o, V(y), r[0] if r else None) for a, o, y, *r in L]; MT = lambda y, r: Matrix.Translation(y) @ (Euler([rad(a) for a in r]).to_matrix().to_4x4() if r else Matrix())
    if ao: ao_hesapla([(o, MT(y, r)) for a, o, y, r in L if a != 'TavanYuk'], zemin=zemin); ty = [(o, MT(y, r)) for a, o, y, r in L if a == 'TavanYuk']; ty and ao_hesapla(ty, zemin=False)
    kok = bpy.data.objects.new(id, None); bpy.context.scene.collection.objects.link(kok); bpy.context.view_layer.update(); obs = [nesne(a, o, y, r, **k) for a, o, y, r in L]; bpy.context.view_layer.update()
    for p in obs: w = p.matrix_world.copy(); p.parent = kok; p.matrix_parent_inverse = kok.matrix_world.inverted(); p.matrix_world = w
    bpy.context.view_layer.update(); return [kok]+obs
def fbx(id, obs):
    os.makedirs(MODEL, exist_ok=True); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]
    bpy.ops.export_scene.fbx(filepath=os.path.join(MODEL, id+'.fbx'), use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=True, use_mesh_modifiers=True, add_leaf_bones=False, bake_anim=False, path_mode='STRIP', mesh_smooth_type='OFF')
def temizle():
    for c in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.lights, bpy.data.cameras):
        for x in list(c): c.remove(x)

# ================================================================== araçlar
def bitir(A, dir_yer, dir_rot=(-24, 0, 0), g=.215, ek=(), r=None):
    return kur(A.id_, [('Govde', A.o, (0, 0, 0))]+A.teker(r, g)+[('Direksiyon', direksiyon(ad='siyah'), dir_yer, dir_rot)]+list(ek))
def yap_araba_orhan():
    A = Arac('araba_orhan', (27, 28, 32), jant='orhan', krom=True, acik=True, koltuk='deri'); A.id_ = 'araba_orhan'; o = A.o; f, a = A.S['f'], A.S['a']
    A.yama(('x', 0, .445, .675), ('x', .35, .455, .672), 'izgara_orhan', 3, 2, uv=(.5, 1), dis=.014)
    A.yama(('x', .415, .515, .675), ('y', f+.40, .60, .765), 'far_orhan', 7, 2, dis=.010)
    A.yama(('x', 0, .27, .345), ('x', .36, .27, .345), 'alt_izgara', 3, 1, uv=(.5, 1)); A.yama(('x', .44, .27, .36), ('x', .74, .29, .375), 'alt_izgara', 3, 1); A.yama(('x', .55, .285, .355), ('x', .67, .295, .36), 'sis', 1, 1, dis=.014)
    A.yama(('X', .60, .66, .90), ('y', a-.30, .69, .92), 'stop_orhan', 6, 2, uv=(1, 0), dis=.012); A.yama(('X', 0, .875, .905), ('X', .52, .872, .902), 'krom', 4, 1, dis=.012, uv=(0, 1))
    A.plaka('plaka_orhan', .335, .69, .52)
    q0, q1 = A.S['yf']+A.S['kr']+.06, A.S['yr']-A.S['kr']-.05
    A.yama(('y', q0, .47, .545), ('y', q1, .47, .545), 'plastik', 6, 1, dis=.014); A.yama(('y', q0, .530, .548), ('y', q1, .530, .548), 'krom', 6, 1, dis=.018)
    for u in (('x', .40, .53, .55), ('y', f+.62, .53, .55)), (('X', .30, .555, .575), ('y', a-.62, .53, .55)): A.yama(*u, 'krom', 6, 1, dis=.012)
    A.yama(('X', 0, .29, .37), ('X', .62, .29, .37), 'plastik', 4, 1, dis=.010); [o.torna([(.036, 0), (.042, .10), (.034, .10), (.030, .02)], 'krom', (.50, a-.13, .285), 7, 'y', ayna=True, kapak=False)]
    A.ayna_(-.80); A.kollar('krom'); A.silecek(); A.ic(yd=-.74, kx=.37, ky=-.02, kz=.41, deri=True, arka=[.86], yarka=2.16)
    c = lambda x, y: A.catiz(x, y)
    o.boru([(.555, -.10, c(.555, -.1)+.0), (.55, .0, c(.55, 0)+.045), (.55, .9, c(.55, .9)+.045), (.535, 1.66, c(.535, 1.66)+.045), (.53, 1.76, c(.53, 1.76))], .015, 'krom', 3, ayna=True)      # tavan rayı
    for y in (.12, 1.42): o.boru([(-.60, y, c(.55, y)+.062), (.60, y, c(.55, y)+.062)], .017, 'siyah', 4)
    # dikiz aynasından sarkan tesbih, arka camda nazar boncuğu, göğüste kâğıt mendil
    m = A.ayna_y; T = [(.0+.030*math.sin(k), m.y+.028, m.z-.075-.055*(1-math.cos(k))*1.0+.055) for k in [2*pi*i/9 for i in range(9)]]; o.boru([(x, y, z-.02) for x, y, z in T], .0075, 'ceviz', 3, kapali=True, renk=(1, .5, .35)); o.boru([(0, m.y+.028, m.z-.15), (0, m.y+.028, m.z-.21)], [.010, .014], 'ip', 4)
    y = A.S['cab']['rr'][0]-.10; h = A.kab_dusuk.ray_cast(V((.40, 5, 1.28)), V((0, -1, 0)))[0]; o.torna([(.046, -.007), (.046, .007)], 'nazar', (.40, h.y-.03, 1.24), 10, 'y'); o.boru([(.40, h.y-.03, 1.285), (.40, h.y-.055, 1.36)], .003, 'ip', 3, uc=False)
    o.kutu((.24, .13, .09), (-.42, 1.92, .955), 'kagit', renk=(.9, .75, .8)); o.kutu((.42, .22, .14), (.30, 1.98, .90), 'ekose')      # arka camda kutu mendil, yastık
    return bitir(A, (.37, -.49, .92), g=.225, ek=[('TavanYuk', tavan_yuku(), (0, .77, c(.55, .77)+.075))])
def tavan_yuku():
    """Brandalı, ipli valiz yığını. Orijin: tavan bagajı düzlemi."""
    o = Orgu(); q = random.Random(5); K = [(-.02, -.40, .50, .36, .30), (-.10, .06, .44, .34, .47), (.20, -.10, .26, .30, .40), (.06, .32, .44, .22, .30)]     # örtünün altındaki kutular: x,y,yarı g,yarı d,h
    nx, ny = 10, 13; X, Y = .60, .84
    def h(x, y):
        z = .05
        for cx, cy, a, b, u in K: d = max(abs(x-cx)-a, abs(y-cy)-b); z = max(z, u*(1-yum((d+.02)/.15)))
        kir = .010*math.sin(17*x+9*y)+.008*math.sin(31*y-13*x)+.007*math.sin(23*x+3); return z+kir*(1 if z > .1 else .3)
    def yer(i, j):
        u, v = -1+2*i/(nx-1), -1+2*j/(ny-1); x, y = X*u, -.02+(Y-.10)*v*.92; k = max(abs(u), abs(v)); z = h(x, y)
        if k > .99: z = .0+.012*math.sin(i*2.1+j*1.7); x *= .97; y *= .985
        return V((x+.012*math.sin(9*y+z*20), y+.010*math.sin(11*x+z*18), z))
    t = bmesh.new(); G = [[t.verts.new(yer(i, j)) for j in range(ny)] for i in range(nx)]
    for i in range(nx-1):
        for j in range(ny-1): t.faces.new((G[i][j], G[i+1][j], G[i+1][j+1], G[i][j+1]))
    b = BVHTree.FromBMesh(t); o.ekle(t, 1, lambda p, n: parca_uv('branda', .5+(p.y*.55), .5+(p.x*.9+(p.z*.35 if p.x > 0 else -p.z*.35))*.8), aci=75, duzelt=False)
    def ip(L, r=.0095, renk=(1, 1, 1)):
        P = []
        for a, c in zip(L, L[1:]):
            n = max(2, round((V(c)-V(a)).length/.24))
            for k in range(n): x, y = a[0]+(c[0]-a[0])*k/n, a[1]+(c[1]-a[1])*k/n; hh = b.ray_cast(V((x, y, 2)), V((0, 0, -1)))[0]; P.append((x, y, (hh.z if hh else -.01)+.010))
        s, e = P[0], (L[-1][0], L[-1][1], -.01); P = [(s[0]*1.03, s[1], -.02)]+P[1:]+[(e[0]*1.03, e[1], -.02)]; o.boru(P, r, 'ip', 3, uc=False, renk=renk, tekrar=6)
    for y in (-.44, .02, .36): ip([(-.585, y+.03), (.585, y-.03)])
    ip([(-.585, -.62), (.0, -.10), (.585, .52)], renk=(.95, .35, .25)); pass
    # örtüye sığmayanlar: arkada ekose göçmen çantası + deri valiz, üstte rulo halı
    o.kutu((.56, .24, .34), (-.27, .80, -.01), 'ekose', r=.045, rot=(-4, 0, 3), dar=(.92, .9)); o.boru([(-.40, .79, .32), (-.38, .79, .40), (-.16, .80, .40), (-.14, .80, .32)], .011, 'siyah', 3, uc=False)
    o.kutu((.50, .17, .36), (.31, .79, -.01), 'valiz', r=.03, rot=(0, 0, -4)); o.boru([(.22, .78, .345), (.24, .78, .39), (.38, .775, .39), (.40, .775, .345)], .011, 'siyah', 3, uc=False)
    o.torna([(.085, -.52), (.085, .52)], 'hali', (.40, -.06, .44), 9, 'y', rot=(3, 0, 5)); [o.boru([(.40-.004*k+.095*math.cos(a), -.06+k, .44+.02*(-1 if k > 0 else 1)*0+.095*math.sin(a)) for a in [2*pi*i/8 for i in range(6)]], .009, 'ip', 3, kapali=True) for k in (-.30, .28)]
    return o
def binek(id, renk, id_=None, **k): A = Arac(id, renk, **k); A.id_ = id_ or id; return A
def yap_taksi():
    A = binek('taksi', (247, 178, 12), jant='kapak'); o = A.o; f, a = A.S['f'], A.S['a']
    A.yama(('x', 0, .56, .70), ('x', .34, .575, .69), 'izgara_taksi', 4, 1, uv=(.5, 1), dis=.012); A.yama(('x', .40, .56, .725), ('y', f+.42, .65, .81), 'far_taksi', 6, 2); A.yama(('x', 0, .29, .42), ('x', .50, .30, .41), 'alt_izgara', 4, 1, uv=(.5, 1)); A.yama(('x', .58, .32, .40), ('x', .70, .33, .40), 'sis', 1, 1, dis=.012)
    A.yama(('X', .50, .70, .90), ('y', a-.30, .72, .93), 'stop_taksi', 6, 2, uv=(1, 0)); A.yama(('X', 0, .885, .915), ('X', .38, .882, .912), 'krom', 3, 1, dis=.012); A.plaka('plaka_taksi', .435, .72); A.yama(('X', 0, .30, .38), ('X', .60, .30, .38), 'plastik', 4, 1)
    A.yama(('y', -.86, .46, .52), ('y', .84, .46, .52), 'plastik', 5, 1, dis=.013); A.yanyazi(-.40, .06, .535, .635, 'yazi_taksi', nu=2)
    A.ayna_(-.74); A.kollar(); A.silecek(((.58, .10), (-.02, -.46))); A.ic(yd=-.66, kx=.36, ky=.02, kz=.44, arka=[.80], yarka=1.24)
    z = A.catiz(0, .15); o.kutu((.62, .20, .03), (0, .15, z-.012), 'siyah'); o.kutu((.56, .16, .16), (0, .15, z+.016), 'gri', r=.02, mal=0, renk=A.renk); o.dortgen([(-.27, .067, z+.024), (.27, .067, z+.024), (.27, .067, z+.170), (-.27, .067, z+.170)], 'taksi_lamba'); o.dortgen([(.27, .233, z+.024), (-.27, .233, z+.024), (-.27, .233, z+.170), (.27, .233, z+.170)], 'taksi_lamba')
    return bitir(A, (.36, -.42, .94))
def yap_sedan_b(renk=(150, 156, 164), id_='sedan_b'):
    A = binek('sedan_b', renk, id_, jant='spor', kulp='boya', krom=True); f, a = A.S['f'], A.S['a']
    A.yama(('x', 0, .50, .645), ('x', .33, .52, .64), 'izgara_sedan', 4, 1, uv=(.5, 1), dis=.012); A.yama(('x', .40, .53, .665), ('y', f+.50, .63, .765), 'far_sedan', 7, 2); A.yama(('x', 0, .25, .37), ('x', .62, .27, .36), 'alt_izgara', 5, 1, uv=(.5, 1)); A.yama(('x', .66, .29, .36), ('x', .76, .30, .365), 'sis', 1, 1, dis=.012)
    A.yama(('X', .44, .70, .86), ('y', a-.36, .73, .88), 'stop_sedan', 7, 2, uv=(1, 0)); A.yama(('X', 0, .855, .885), ('X', .36, .852, .882), 'krom', 3, 1, dis=.012); A.plaka('plaka_sedan', .385, .69); A.yama(('X', 0, .28, .36), ('X', .62, .28, .36), 'plastik', 4, 1); A.o.torna([(.036, 0), (.040, .09), (.030, .09), (.028, .02)], 'krom', (-.50, a-.12, .275), 8, 'y', kapak=False)
    A.ayna_(-.76); A.kollar('krom'); A.silecek(); A.ic(yd=-.70, kx=.37, ky=-.02, kz=.40, arka=[.80], yarka=1.24); return bitir(A, (.37, -.47, .90))
def yap_hatchback_a(renk=(176, 24, 26), id_='hatchback_a'):
    A = binek('hatchback_a', renk, id_, jant='spor'); f, a = A.S['f'], A.S['a']
    A.yama(('x', 0, .60, .675), ('x', .34, .60, .675), 'izgara_hatch', 4, 1, uv=(.5, 1), dis=.010); A.yama(('x', .42, .56, .71), ('y', f+.44, .66, .82), 'far_hatch', 6, 2); A.yama(('x', 0, .27, .43), ('x', .48, .29, .41), 'alt_izgara', 4, 1, uv=(.5, 1)); A.yama(('x', .57, .32, .40), ('x', .69, .33, .40), 'sis', 1, 1, dis=.012)
    A.yama(('X', .56, .68, .97), ('y', a-.24, .74, .975), 'stop_hatch', 5, 2, uv=(1, 0)); A.plaka('plaka_hatch', .44, .735); A.yama(('X', 0, .32, .40), ('X', .58, .32, .40), 'plastik', 4, 1); c = A.S['cab']; A.o.kutu((.82, .16, .025), (0, c['rr'][1]-.0, A.catiz(0, c['rr'][1])-.045), 'gri', renk=A.renk, mal=0, rot=(-5, 0, 0))
    A.o.boru([(-.10, c['rr'][0]-.05, 1.06), (.36, c['rr'][0]-.09, 1.10)], .008, 'siyah', 3)
    A.ayna_(-.72); A.kollar(); A.silecek(((.58, .10), (-.02, -.46))); A.ic(yd=-.64, kx=.35, ky=.04, kz=.42, arka=[.86], yarka=1.66); return bitir(A, (.35, -.40, .92))
def yap_eski_sedan(renk=(226, 219, 198), id_='eski_sedan'):
    A = binek('eski_sedan', renk, id_, jant='klasik', koltuk='kumas_eski', krom=True); o = A.o; f, a = A.S['f'], A.S['a']
    A.yama(('x', 0, .585, .755), ('x', .46, .585, .755), 'izgara_eski', 3, 1, uv=(.5, 1), dis=.010); A.yama(('x', .47, .58, .76), ('x', .775, .58, .76), 'far_eski', 3, 1, dis=.012)
    A.yama(('X', .44, .62, .79), ('X', .775, .62, .79), 'stop_eski', 3, 1, uv=(1, 0), dis=.012); A.yama(('X', 0, .60, .81), ('X', .43, .60, .81), 'plastik', 2, 1, dis=.006)
    for on in (1, 0):       # krom tampon, lastik takozlu
        y = f-.055 if on else a+.055; k = 1 if on else -1; o.boru([(-.80, y+k*.36, .47), (-.80, y+k*.09, .47), (-.74, y+k*.015, .47), (0, y, .47), (.74, y+k*.015, .47), (.80, y+k*.09, .47), (.80, y+k*.36, .47)], .055, 'krom', 6); o.kutu((.05, .05, .15), (.34, y-k*.055, .395), 'siyah', r=.012, ayna=True)
        o.kutu((.10, .06, .05), (.60, y-k*.02, .545), 'sinyal' if on else 'siyah', ayna=True) if on else None
    A.plaka('plaka_eski', None, .64); y = f-.115; o.dortgen([(-.25, y, .42), (.25, y, .42), (.25, y, .525), (-.25, y, .525)], 'plaka_eski'); o.kutu((.51, .012, .115), (0, y+.008, .415), 'siyah', at=('-y',))
    A.yama(('y', f+.12, .57, .59), ('y', a-.12, .57, .59), 'krom', 8, 1, dis=.012)
    A.ayna_(-.70, 'krom', dz=.02, boy=(.12, .07, .09)); A.kollar('krom'); A.silecek(((.52, .08), (-.04, -.44))); A.ic(yd=-.58, kx=.34, ky=.02, kz=.43, arka=[.72], yarka=1.10)
    o.boru([(.70, -.82, .90), (.72, -.66, 1.55)], .006, 'krom', 3); y = 1.18; o.kutu((.30, .14, .11), (-.30, y, .905), 'kagit', renk=(.7, .85, .75)); o.torna([(.05, 0), (.06, .05), (.03, .10), (0, .12)], 'ekose', (.30, y, .905), 7)
    return bitir(A, (.34, -.36, .92), g=.185)
def yap_minibus():
    A = binek('minibus', (232, 231, 224), jant='kamyon'); o = A.o; f, a = A.S['f'], A.S['a']
    A.yama(('x', 0, .66, .85), ('x', .46, .68, .84), 'izgara_kamyon', 4, 1, uv=(.5, 1), dis=.012); A.yama(('x', .50, .65, .86), ('y', f+.34, .69, .93), 'far_kamyon', 5, 2); A.yama(('x', 0, .36, .50), ('x', .74, .375, .50), 'plastik', 5, 1, dis=.024, uv=(.5, 1))
    A.yama(('X', .80, .76, 1.10), ('y', a-.14, .76, 1.10), 'stop_minibus', 3, 2, uv=(1, 0)); A.yama(('X', 0, .38, .52), ('X', .80, .38, .52), 'plastik', 4, 1, dis=.014); A.plaka('plaka_minibus', .52, .60)
    q = A.S; L = [(f+.44, q['yf']-q['kr']-.05), (q['yf']+q['kr']+.05, q['yr']-q['kr']-.05), (q['yr']+q['kr']+.05, a-.20)]
    A.yama(('y', f+.44, .80, .96), ('y', a-.16, .80, .96), 'yan_serit', 12, 1, dis=.010); [A.yama(('y', u, .46, .52), ('y', v, .46, .52), 'plastik', 4, 1, dis=.014) for u, v in L[1:2]]
    A.ayna_(-1.98, 'siyah', dz=.10, boy=(.13, .10, .26)); A.kollar('siyah'); A.silecek(((.70, .10), (-.02, -.60))); A.ic(yd=-1.86, kx=.46, ky=-1.12, kz=.66, arka=None, yarka=2.50)
    for y in (-.30, .50, 1.30, 2.10):       # yolcu koltukları
        for x in (.60, .18, -.62): A.koltuk(x, y, .66, .42, False)
    o.boru([(.0, -.9, 2.14), (.0, 2.2, 2.14)], .014, 'krom', 4); z = 2.02; y = A.kab_dusuk.ray_cast(V((0, -9, z)), V((0, 1, 0)))[0].y
    # ön camın üstünde hat tabelası, tavanda havalandırma ve merdiven
    yb = A.kab_dusuk.ray_cast(V((0, -9, 2.23)), V((0, 1, 0)))[0]; yy = yb.y if yb else -1.62; o.kutu((.92, .16, .24), (0, yy+.02, 2.185), 'siyah', at=('-y',)); o.dortgen([(-.46, yy-.06, 2.185), (.46, yy-.06, 2.185), (.46, yy-.06, 2.425), (-.46, yy-.06, 2.425)], 'hat')
    o.kutu((.80, .90, .09), (0, .9, A.catiz(.3, .9)-.01), 'gri', r=.02, dar=(.9, .92)); [o.boru([(x, a+.0, .95), (x, a+.03, 2.0), (x, a-.10, A.catiz(x, a-.2)+.02)], .014, 'metal', 4) for x in (-.66, -.36)]; [o.boru([(-.66, a+.02, z), (-.36, a+.02, z)], .010, 'metal', 3, uc=False) for z in (1.15, 1.45, 1.75, 2.0)]
    return bitir(A, (.46, -1.60, 1.13), (-38, 0, 0), g=.23)
def kamyon_arka(A, y1, a, z, W, yr):
    o = A.o; [o.kutu((.09, a-y1-.05, .15), (.36, (y1+a)/2, z-.17), 'siyah', ayna=True)]; o.boru([(-W+.15, yr, .345), (W-.15, yr, .345)], .055, 'siyah', 5, uc=False); o.torna([(.10, -.12), (.13, -.06), (.13, .06), (.10, .12)], 'siyah', (0, yr, .345), 8, 'x'); [o.boru([(.42, yr-.55, z-.06), (.42, yr, .40), (.42, yr+.55, z-.06)], .025, 'pas', 4, ayna=True)]
def camurluk(o, y, x0, x1, r, z, ad='siyah'):
    t = bmesh.new(); A = [pi*.06+pi*.88*i/8 for i in range(9)]; P = [[t.verts.new((x, y+r*math.cos(a), z+r*math.sin(a))) for a in A] for x in (x0, x1, x1)]
    for v in P[2]: v.co.z -= .05
    for a_, b in zip(P, P[1:]): [t.faces.new((a_[i], a_[i+1], b[i+1], b[i])) for i in range(8)]
    t.normal_update(); [f.normal_flip() for f in t.faces if f.normal.dot(f.calc_center_median()-V((x0-.3, y, z))) < 0]; o.ekle(t, 1, lambda p, n: parca_uv(ad, .5, .5), ayna=True, duzelt=False)
def yap_kamyonet():
    A = binek('kamyonet', (222, 224, 222), jant='kamyon'); o = A.o; S = A.S; f = S['f']; a, y1, z = 2.52, -.10, .74; W = .93; yr = S['yr']
    A.yama(('x', 0, .62, .80), ('x', .44, .64, .79), 'izgara_kamyon', 4, 1, uv=(.5, 1), dis=.012); A.yama(('x', .48, .61, .81), ('y', f+.32, .66, .88), 'far_kamyon', 5, 2); A.yama(('x', 0, .33, .50), ('x', .72, .36, .50), 'plastik', 5, 1, dis=.012, uv=(.5, 1)); A.plaka('plaka_kamyonet', .36, None)
    A.ayna_(-1.52, 'siyah', dz=.09, boy=(.12, .09, .24)); A.kollar(); A.silecek(((.62, .10), (-.02, -.52))); A.ic(yd=-1.36, kx=.40, ky=-.82, kz=.56, yarka=-.30); kamyon_arka(A, y1, a, z, W, yr)
    L = a-y1; yc = (a+y1)/2; o.kutu((1.86, L, .05), (0, yc, z-.05), 'kasa', don=1)
    B = dogrusal((44, 92, 150))
    for sx in (1, -1):         # yan kapaklar: iki tahta sıra + demir dikmeler
        for k in range(3): o.kutu((.030, L-.02, .118), (sx*(W-.012), yc, z+.005+k*.135), 'kasa', don=2, renk=(.30, .52, .92) if k != 1 else (.42, .64, 1), at=())
        for y in (y1+.04, yc, a-.04): o.kutu((.05, .06, .50), (sx*(W+.018), y, z-.07), 'metal', renk=(.5, .5, .5))
        o.dortgen([(sx*(W+.045), y, .40) for y in (0, 0)]+[(sx*(W+.045), 0, .41)]*2, 'siyah') if False else None
    for k in range(3): o.kutu((1.84, .030, .118), (0, a-.012, z+.005+k*.135), 'kasa', don=2, renk=(.30, .52, .92) if k != 1 else (.42, .64, 1)); o.kutu((1.84, .030, .118), (0, y1+.012, z+.005+k*.135), 'kasa', don=2, renk=(.30, .52, .92))
    o.boru([(-.88, y1+.02, z), (-.88, y1+.02, 1.92), (.88, y1+.02, 1.92), (.88, y1+.02, z)], .024, 'metal', 4, renk=(.4, .4, .4)); [o.boru([(x, y1+.02, z), (x, y1+.02, 1.92)], .014, 'metal', 4, renk=(.4, .4, .4), uc=False) for x in (-.44, 0, .44)]
    camurluk(o, yr, .66, .95, .42, .335); o.kutu((1.5, .06, .11), (0, a-.05, .50), 'siyah'); P = [(.25, a+.004, .50), (-.25, a+.004, .50), (-.25, a+.004, .61), (.25, a+.004, .61)]; o.dortgen(P, 'plaka_kamyonet'); o.kutu((.52, .02, .12), (0, a-.012, .495), 'siyah'); o.kutu((.24, .05, .11), (.64, a-.02, .505), 'stop_kamyon', ayna=True)
    A.yanyazi(-1.02, -.36, .56, .67, 'yazi_nakliyat', nu=2); o.kutu((.22, .55, .26), (.74, y1+.55, .36), 'plastik', r=.03); o.torna([(.14, -.35), (.16, -.33), (.16, .33), (.14, .35)], 'metal', (-.72, y1+.60, .52), 10, 'y', renk=(.6, .6, .62))
    # yük: çuvallar, koliler, eski dolap, rulo halı
    q = random.Random(3); o.kutu((.62, .50, 1.02), (-.52, .30, z), 'ceviz', renk=(.8, .7, .6)); o.kutu((.30, .012, .96), (-.67, .045, z+.03), 'ceviz', renk=(1.0, .85, .7)); o.kutu((.60, .52, .42), (.38, .34, z), 'koli', renk=(1, .95, .9)); o.kutu((.46, .44, .36), (.34, .36, z+.42), 'koli', renk=(.92, .86, .8), rot=(0, 0, 14))
    for x, y, zz, d in ((.52, 1.10, 0, 12), (.02, 1.16, 0, -20), (.30, 1.14, .20, 70)): o.torna([(.10, 0), (.21, .05), (.23, .14), (.16, .24), (.05, .27)], 'cuval', (x, y, z+zz), 8, olc=(1.35, .95, .9), rot=(0, 0, d))
    o.torna([(.09, -.60), (.10, -.58), (.10, .58), (.09, .60)], 'hali', (-.60, 1.35, z+.10), 9, 'y'); o.torna([(.08, -.55), (.09, -.53), (.09, .53), (.08, .55)], 'ekose', (-.40, 1.32, z+.09), 8, 'y', rot=(0, 0, 3)); o.kutu((.50, .24, .36), (.42, 1.72, z), 'valiz2', r=.03, rot=(0, 0, 8)); o.kutu((.44, .40, .30), (.0, 1.98, z), 'ekose', r=.05, rot=(0, 0, -12))
    return bitir(A, (.40, -1.14, 1.04), (-34, 0, 0), g=.22)
def yap_cekici():
    A = binek('cekici', (222, 92, 22), jant='kamyon'); o = A.o; S = A.S; f = S['f']; a, y1, z = 3.12, -.64, .82; W = .99; yr = S['yr']
    A.yama(('x', 0, .66, .86), ('x', .46, .66, .86), 'izgara_kamyon', 4, 1, uv=(.5, 1), dis=.012); A.yama(('x', .49, .64, .87), ('y', f+.26, .68, .92), 'far_kamyon', 5, 2); A.yama(('x', 0, .35, .54), ('x', .78, .37, .54), 'plastik', 5, 1, dis=.014, uv=(.5, 1)); A.plaka('plaka_cekici', .39, None)
    A.ayna_(-2.10, 'siyah', dz=.09, boy=(.12, .09, .26)); A.kollar(); A.silecek(((.62, .10), (-.02, -.52))); A.ic(yd=-1.98, kx=.42, ky=-1.40, kz=.60, yarka=-.84); kamyon_arka(A, y1, a, z, W, yr)
    A.yanyazi(-1.66, -.96, .60, .74, 'yazi_cekici', nu=2)
    L = a-y1-.30; yc = (a+y1+.30)/2; o.kutu((1.92, L, .06), (0, yc, z), 'dorse', don=1)
    for sx in (1, -1):
        o.kutu((.06, L, .12), (sx*.965, yc, z-.03), 'gri', mal=0, renk=A.renk); o.dortgen([(.997, yc-L/2+.1, z-.018), (.997, yc+L/2-.1, z-.018), (.997, yc+L/2-.1, z+.075), (.997, yc-L/2+.1, z+.075)], 'serit', ayna=True) if sx > 0 else None
        o.kutu((.05, L-.3, .05), (sx*.58, yc+.1, z+.055), 'metal', renk=(.6, .6, .6))
        o.kutu((.36, .05, .90), (sx*.58, a-.05, z+.05), 'dorse', rot=(-5, 0, 0)); o.kutu((.42, 1.0, .36), (sx*.74, .36, .40), 'gri', r=.02, mal=0, renk=A.renk); o.dortgen([(sx*.952, y, zz) for y, zz in ((-.06, .44), (.78, .44), (.78, .72), (-.06, .72))][::sx], 'metal')
    camurluk(o, yr, .70, .98, .44, .36); o.boru([(-.86, y1+.12, z-.06), (-.86, y1+.12, 1.98), (.86, y1+.12, 1.98), (.86, y1+.12, z-.06)], .035, 'metal', 5, renk=(.35, .35, .35)); [o.boru([(-.86, y1+.12, h), (.86, y1+.12, h)], .02, 'metal', 4, renk=(.35, .35, .35), uc=False) for h in (1.25, 1.62)]; o.kutu((1.76, .06, .30), (0, y1+.12, z-.03), 'gri', mal=0, renk=A.renk)
    y = y1+.62; o.kutu((.66, .30, .12), (0, y, z+.06), 'metal', renk=(.5, .5, .5)); o.torna([(.17, -.22), (.17, -.19), (.10, -.18), (.10, .18), (.17, .19), (.17, .22)], 'metal', (0, y, z+.28), 10, 'x', renk=(.75, .72, .70)); o.kutu((.20, .24, .24), (.34, y, z+.16), 'mavi', r=.02); o.boru([(0, y+.10, z+.30), (.03, 1.4, z+.10)], .010, 'metal', 3, uc=False); o.boru([(.03, 1.4, z+.10), (.03, 1.50, z+.09), (.08, 1.56, z+.09), (.03, 1.60, z+.09), (-.01, 1.55, z+.09)], .018, 'pas', 4)
    zc = A.catiz(0, -1.40); o.kutu((1.24, .26, .04), (0, -1.40, zc-.005), 'siyah'); [o.kutu((.42, .22, .12), (x, -1.40, zc+.032), 'tepe', r=.022, dar=(.96, .8)) for x in (.38, -.38)]; o.kutu((.32, .18, .10), (0, -1.40, zc+.032), 'gri', dar=(1, .8)); o.torna([(.05, 0), (.11, .13)], 'metal', (0, -1.60, zc+.10), 8, 'y', rot=(180, 0, 0), renk=(.8, .8, .8))
    o.kutu((1.8, .07, .13), (0, a-.14, .50), 'siyah'); o.kutu((.26, .05, .12), (.74, a-.09, .505), 'stop_kamyon', ayna=True); o.dortgen([(.25, a-.095, .51), (-.25, a-.095, .51), (-.25, a-.095, .62), (.25, a-.095, .62)], 'plaka_cekici'); q = [(.66, y1+.62, z+.06), (.72, y1+1.0, z+.06)]
    for k, (x, yy, zz) in enumerate(q): o.torna([(.20, -.07), (.29, -.08), (.31, 0), (.29, .08), (.20, .07)], 'lastik', (-.66, y1+.72, z+.14+k*.16), 12, 'z', rot=(0, 0, k*20)) if k < 2 else None
    return bitir(A, (.42, -1.76, 1.12), (-34, 0, 0), g=.23)

def kabuk(o, L, renk=(1, 1, 1), n=8, ad=None, ust=1.15):
    """(y, z_alt, z_üst, yarı genişlik[, x]) kesitlerinden yumuşak kabuk; ad yoksa boya."""
    t = bmesh.new(); H = []
    for y, z0, z1, w, *x in L: c = (z0+z1)/2; h = (z1-z0)/2; H.append([t.verts.new(((x[0] if x else 0)+w*max(-1, min(1, ust*math.cos(2*pi*(k+.5)/n))), y, c+h*max(-1, min(1, ust*math.sin(2*pi*(k+.5)/n))))) for k in range(n)])
    for a, b in zip(H, H[1:]):
        for k in range(n): t.faces.new((a[k], a[(k+1) % n], b[(k+1) % n], b[k]))
    t.faces.new(H[0][::-1]); t.faces.new(H[-1]); y0, y1 = L[0][0], L[-1][0]; z0 = min(q[1] for q in L); z1 = max(q[2] for q in L); W = max(q[3] for q in L)
    o.ekle(t, 0 if not ad else 1, boyauv('duz') if not ad else lambda p, n_: parca_uv(ad, (p.y-y0)/(y1-y0), (p.z-z0)/(z1-z0) if abs(n_.x) > .6 else p.x/W/2+.5), renk, aci=60)
def yap_motor_kurye():
    R = dogrusal((186, 26, 24)); o = Orgu(); r = .275; yf, yr = -.68, .57
    kabuk(o, [(-.02, .40, .70, .11), (.14, .36, .76, .155), (.42, .40, .79, .165), (.70, .56, .80, .12), (.88, .66, .79, .055)], R)
    kabuk(o, [(-.08, .74, .79, .09), (.02, .74, .845, .13), (.30, .75, .835, .155), (.52, .77, .87, .125)], ad='plastik'); o.kutu((.30, .46, .06), (0, -.20, .28), 'plastik'); o.kutu((.10, .42, .14), (0, -.06, .20), 'metal', r=.02)
    t = bmesh.new(); H = [[t.verts.new((x*w, y, z)) for x, y in ((-1, y0+.09), (-.62, y0+.01), (0, y0-.01), (.62, y0+.01), (1, y0+.09), (.62, y0+.07), (0, y0+.06), (-.62, y0+.07))] for z, y0, w in ((.29, -.44, .13), (.42, -.54, .20), (.66, -.54, .205), (.90, -.47, .13), (.97, -.44, .09))]
    for a, b in zip(H, H[1:]): [t.faces.new((a[k], a[(k+1) % 8], b[(k+1) % 8], b[k])) for k in range(8)]
    t.faces.new(H[-1]); t.faces.new(H[0][::-1]); o.ekle(t, 0, boyauv('duz'), R)          # bacak siperi
    kabuk(o, [(.28, .20, .40, .10, .10), (.44, .17, .42, .11, .11), (.60, .22, .36, .08, .11)], ad='metal', n=6); o.boru([(-.12, .40, .22), (-.15, .62, .26), (-.17, .92, .36)], [.022, .04, .048], 'krom', 6); o.boru([(.09, .66, .58), (.10, .58, .30)], .022, 'krom', 5, ayna=True)
    o.boru([(.05, .16, .24), (.17, .22, .03)], .012, 'metal', 3); camurluk(o, yr, .0, .075, .315, r); o.kutu((.13, .05, .07), (0, .885, .69), 'stop_orhan'); o.kutu((.05, .05, .045), (.11, .87, .70), 'sinyal', ayna=True); o.dortgen([(.10, .955, .47), (-.10, .955, .47), (-.10, .94, .60), (.10, .94, .60)], 'plaka_motor'); o.kutu((.21, .012, .14), (0, .935, .465), 'siyah', at=('+y',), rot=(6, 0, 0))
    o.kutu((.40, .40, .03), (0, .62, .875), 'metal'); o.kutu((.48, .46, .46), (0, .64, .905), 'paket', r=.03); o.kutu((.485, .465, .05), (0, .64, 1.33), 'siyah', r=.012)
    q = bpy.context; d = Orgu()          # dönen ön takım, orijin direksiyon mili
    d.boru([(.065, .0, .02), (.065, -.18, -.53)], .02, 'krom', 5, ayna=True); t = bmesh.new(); H = []
    for i in range(8): a = rad(30+125*i/7); y, z = -.18-.292*math.cos(a), -.53+.292*math.sin(a); H.append([t.verts.new((x*(1-.25*abs(i-3)/4), y+k*math.cos(a), z-k*math.sin(a))) for x, k in ((-.062, .045), (-.045, -.004), (.045, -.004), (.062, .045))])
    for a, b in zip(H, H[1:]): [t.faces.new((a[k], a[k+1], b[k+1], b[k])) for k in range(3)]
    t.normal_update(); [f.normal_flip() for f in t.faces if f.normal.dot(f.calc_center_median()-V((0, -.18, -.525))) < 0]; d.ekle(t, 0, boyauv('duz'), R, duzelt=False)
    kabuk(d, [(-.10, .05, .17, .06), (-.06, .0, .21, .105), (.05, .0, .22, .12), (.12, .06, .19, .09)], R); d.torna([(.072, 0), (.068, .02), (0, .03)], 'sis', (0, -.095, .115), 10, 'y', rot=(180, 0, 0)); d.boru([(-.34, .14, .21), (-.14, .05, .20), (.14, .05, .20), (.34, .14, .21)], .013, 'krom', 4)
    d.boru([(.22, .088, .205), (.35, .145, .212)], .020, 'siyah', 5, ayna=True); d.boru([(.19, .07, .21), (.26, .04, .37)], .007, 'siyah', 3, ayna=True); d.kutu((.13, .022, .085), (.28, .04, .355), 'siyah', r=.008, ayna=True); d.dortgen([(.225, .053, .365), (.335, .053, .365), (.335, .053, .43), (.225, .053, .43)][::-1], 'krom', (.75, .85, .95), ayna=True, uv=((0, .9), (1, .9), (1, .6), (0, .6)))
    P = [[(x*w, y, z) for x in (-1, -.4, .4, 1)] for z, y, w in ((.17, -.09, .15), (.34, .0, .17), (.46, .08, .12))]
    for a, b in zip(P, P[1:]):
        for k in range(3):
            for f in (1, -1): p = [V(v) for v in (a[k], a[k+1], b[k+1], b[k])][::f]; n = (p[1]-p[0]).cross(p[2]-p[0]).normalized(); d.yuz(p, [n]*4, [cam_uv('on', .5+v.x, (v.z-.15)/.35) for v in p], 2)
    # kurye: kasklı sürücü (park edilmiş motorda gizlenebilir)
    s = Orgu(); MONT = (.95, .42, .16)
    kabuk_z(s, [(.80, .10, .15, .02), (.90, .11, .165, .03), (1.10, .115, .18, -.02), (1.28, .11, .205, -.07), (1.38, .08, .13, -.08), (1.43, .055, .06, -.08)], 'mont', (1, 1, 1))
    for sx in (1, -1):
        s.boru([(sx*.18, -.05, 1.33), (sx*.27, -.12, 1.10), (sx*.27, -.33, 1.03)], [.062, .055, .04], 'mont', 6); s.boru([(sx*.27, -.33, 1.03), (sx*.27, -.40, 1.02)], [.04, .045], 'siyah', 6)
        s.boru([(sx*.09, .10, .87), (sx*.15, -.26, .84), (sx*.13, -.22, .40)], [.085, .078, .055], 'kumas', 7); s.kutu((.09, .25, .09), (sx*.13, -.27, .31), 'gri', r=.02, dar=(.85, .7), kay=(0, .02))
    s.torna([(.0, 0), (.095, .02), (.135, .10), (.142, .19), (.115, .28), (.055, .325), (0, .335)], 'gri', (0, -.09, 1.42), 10, olc=(.95, 1.08, 1), renk=(1, .98, .95)); 
    P = [[(.138*math.sin(rad(a))*k, -.09-.156*math.cos(rad(a))*k, z) for a in (-65, -35, 0, 35, 65)] for z, k in ((1.51, 1.0), (1.57, 1.06), (1.65, 1.02))]
    for a, b in zip(P, P[1:]):
        for k in range(4): p = [V(v) for v in (a[k], a[k+1], b[k+1], b[k])]; s.yuz(p, [(v-V((0, -.09, v.z))).normalized() for v in p], [parca_uv('ekran', .1, .9)]*4, 1)
    T = []
    for ad, y in (('TekerF', yf), ('TekerR', yr)): w = Orgu(); w.kat(teker(r, .10, 'motor', 1, 14)); w.kat(teker(r, .10, 'motor', -1, 14)); w.F = [f for f in w.F if not all(abs(p.x) > .049 for p in f[0]) or len(f[0]) < 9]; T.append((ad, w, (0, y, r)))
    return kur('motor_kurye', [('Govde', o, (0, 0, 0))]+T+[('Direksiyon', d, (0, -.50, .80)), ('Surucu', s, (0, .06, 0))])
def kabuk_z(o, L, ad, renk, n=8):
    """(z, yarı derinlik, yarı genişlik, y kayması) yatay kesitlerden gövde."""
    t = bmesh.new(); H = [[t.verts.new((w*math.cos(2*pi*(k+.5)/n), y+d*math.sin(2*pi*(k+.5)/n), z)) for k in range(n)] for z, d, w, y in L]
    for a, b in zip(H, H[1:]): [t.faces.new((a[k], a[(k+1) % n], b[(k+1) % n], b[k])) for k in range(n)]
    t.faces.new(H[0][::-1]); t.faces.new(H[-1]); o.ekle(t, 1, lambda p, q: parca_uv(ad, p.x*2+.5, (p.z-L[0][0])/(L[-1][0]-L[0][0])), renk, aci=70)

def yap_vapur():
    """Şehir hattı vapuru; orijin su hattında, gemi boyu 34 m."""
    o = Orgu(); vu = D.vap_uv; B = lambda ad: (lambda p, n: vu(ad, (p.y*.13) % .96+.02, ((p.z if abs(n.z) < .6 else p.x)*.2) % .96+.02))
    def pr(p, n): return D.vap_yan(p.y, p.z) if abs(n.x) > abs(n.y)*.75 else D.vap_uc(n.y < 0, p.x, p.z)
    gv = lambda p, n: vu('guverte', (p.x+4.3)/8.6, (p.y*.155) % 1)
    def dz(P, uvf, ayna=False, cift=False):
        P = [V(p) for p in P]; n = (P[1]-P[0]).cross(P[2]-P[0]).normalized(); o.yuz(P, [n]*len(P), [uvf(p, n) for p in P], 3)
        if cift: o.yuz(P[::-1], [-n]*len(P), [uvf(p, n) for p in P[::-1]], 3)
        if ayna: q = [V((-p.x, p.y, p.z)) for p in P[::-1]]; o.yuz(q, [V((-n.x, n.y, n.z))]*len(P), [uvf(p, V((-n.x, n.y, n.z))) for p in q], 3)
    def kutu(boy, yer, ad, at=(), ayna=False):
        t = Orgu(); t.kutu(boy, yer, 'gri', at=at, ayna=ayna)
        for f in t.F: f[2] = [vu(ad, *( ((p.y*.5) % .9+.05, (p.z*.5) % .9+.05) if abs(f[1][0].x) > .5 else ((p.x*.5) % .9+.05, ((p.y if abs(f[1][0].z) > .5 else p.z)*.5) % .9+.05))) for p in f[0]]; f[3] = 3; o.F.append(f)
    def boru(P, r, ad='beyaz', n=3, ayna=False, uc=False):
        t = Orgu(); t.boru(P, r, 'gri', n, ayna=ayna, uc=uc)
        for f in t.F: f[2] = [vu(ad, .2+.6*(i % 2), .3+.3*(i > 1)) for i in range(len(f[0]))]; f[3] = 3; o.F.append(f)
    # tekne
    Y = [-17, -16.3, -15, -12.8, -9.5, -5, 0, 5, 9.5, 12.8, 15, 16.3, 16.9]
    def yg(y, z): t = abs(y)/17.0; k = 2.3 if y < 0 else 3.4; h = 4.15*max(0, 1-t**k)**(.80 if y < 0 else .50); h *= 1-.30*(1-yum((z+.7)/2.4))*(1.2 if y < 0 else .8)*t; return max(.02, h*(.93+.07*yum((z+.7)/1.6)))
    zu = lambda y: 1.95+(.95*yum((-y-9)/7) if y < -9 else .35*yum((y-11)/5) if y > 11 else 0); Z = [-.7, .10, 1.12, 1.6, None]; t = bmesh.new(); G = [[t.verts.new((yg(y, z if z is not None else zu(y)), y*(1+(.012*((z if z is not None else zu(y))-.5) if abs(y) > 14 else 0)), z if z is not None else zu(y))) for z in Z] for y in Y]
    for a, b in zip(G, G[1:]): [t.faces.new((a[j], b[j], b[j+1], a[j+1])) for j in range(4)]
    t.faces.new(G[-1][::1]) if False else None; ic = [(g[-1].co.copy(), g[-2].co.copy()) for g in G]; o.ekle(t, 3, lambda p, n: D.vap_yan(p.y, p.z), aci=60, ayna=True, duzelt=False)
    hb = BVHTree.FromPolygons([V((yg(y, z or zu(y)), y*(1+(.012*((z or zu(y))-.5) if abs(y) > 14 else 0)), z or zu(y))) for y in Y for z in Z], [[i*5+j, i*5+5+j, i*5+6+j, i*5+1+j] for i in range(12) for j in range(4)])
    dz([(-ic[-1][0].x, ic[-1][0].y, ic[-1][0].z), (ic[-1][0].x, ic[-1][0].y, ic[-1][0].z), (ic[-1][0].x, 16.9, -.7), (-ic[-1][0].x, 16.9, -.7)][::-1], lambda p, n: D.vap_uc(False, p.x, p.z))
    for (a, _), (b, _) in zip(ic, ic[1:]): dz([(a.x-.06, a.y, a.z), (b.x-.06, b.y, b.z), (max(0, b.x-.08), b.y, 1.9), (max(0, a.x-.08), a.y, 1.9)], B('beyaz'), True); dz([(a.x, a.y, a.z), (b.x, b.y, b.z), (b.x-.08, b.y, b.z), (a.x-.08, a.y, a.z)], B('ahsap'), True); dz([(0, a.y, 1.9), (a.x, a.y, 1.9), (b.x, b.y, 1.9), (0, b.y, 1.9)], gv, True)
    # kat evleri ve güverte tablaları (yarım plan, simetrik)
    def plan(y0, y1, w, r): return [(0, y0-.35), (w*.55, y0-.12), (w-.25, y0+r*.6), (w, y0+r*1.5), (w, y1-r), (w-r*.7, y1), (0, y1)]
    def duvar(P, z0, z1, uvf=pr):
        for a, b in zip(P, P[1:]): dz([(*a, z0), (*b, z0), (*b, z1), (*a, z1)], uvf, True)
    def tabla(P, z, k=.16):
        for a, b in zip(P, P[1:]): dz([(*a, z), (*b, z), (*b, z+k), (*a, z+k)], B('beyaz'), True)
        ym = [a for a in P[1:-1]]
        for a, b in zip(P, P[1:]): dz([(0, a[1], z+k), (*a, z+k), (*b, z+k), (0, b[1], z+k)], gv, True); dz([(0, b[1], z), (*b, z), (*a, z), (0, a[1], z)], B('beyaz'), True)
    duvar(plan(-10.5, 11.5, 3.3, .9), 1.9, 4.42); tabla(plan(-12.6, 13.4, 3.98, 1.1), 4.42); duvar(plan(-8.2, 8.0, 2.95, .8), 4.58, 6.88); tabla(plan(-9.7, 11.9, 3.62, 1.0), 6.88)
    kp = [(0, -7.0), (1.15, -6.75), (1.75, -5.6), (1.75, -3.5), (0, -3.5)]; duvar(kp, 7.04, 9.0); tabla([(x*1.14, y+(-.18 if y < -5 else .16)) for x, y in kp], 9.0, .12); y = -7.03; [dz([(sx*.0-1.1, -6.98, 6.90), (1.1, -6.98, 6.90), (1.1, -6.98, 7.0), (-1.1, -6.98, 7.0)], B('beyaz')) for sx in (1,)]
    # direkler ve küpeşteler
    for z0, z1, x, L in ((1.9, 4.42, 3.78, (-11.2, -8, -4.6, -1.2, 2.2, 5.6, 9, 12)), (4.58, 6.88, 3.45, (-8.6, -5, -1.4, 2.2, 5.8, 9.4, 11))): [boru([(x if abs(y) < 11.1 or z0 < 3 else x-.3, y, z0), (x if abs(y) < 11.1 or z0 < 3 else x-.3, y, z1)], .045, n=4, ayna=True) for y in L]
    def kupeste(P, z, d=(.35, .68, 1.0), dik=1):
        for h in d: boru([(x, y, z+h) for x, y in P], .035 if h == d[-1] else .018, 'ahsap' if h == d[-1] else 'beyaz', 3, ayna=True)
        for a, b in zip(P, P[1:]):
            n = max(1, round(math.dist(a, b)/2.1)); [boru([(a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n, z), (a[0]+(b[0]-a[0])*i/n, a[1]+(b[1]-a[1])*i/n, z+d[-1])], .022, ayna=True) for i in range(n)]
    kupeste([(x*.975, y+(.08 if y < 0 else -.08)) for x, y in plan(-12.6, 13.4, 3.98, 1.1)], 4.58); kupeste([(x*.97, y+(.08 if y < 0 else -.08)) for x, y in plan(-9.7, 11.9, 3.62, 1.0)][3:], 7.04, (.5, 1.0)); kupeste([(3.92, -9.2), (3.92, 11.2)], 1.9, (.55, .95)) if False else None
    # baca, direk, bayrak
    t = Orgu(); t.torna([(1.12, 0), (1.12, 1.4), (1.10, 2.2), (1.10, 2.9), (1.17, 3.0), (1.05, 3.05), (.98, 2.75)], 'gri', (0, .5, 7.0), 14, rot=(-8, 0, 0), olc=(.92, 1.4, 1), aci=55)
    for f in t.F:
        for i, p in enumerate(f[0]): f[2][i] = vu('baca', abs(math.atan2(p.x, p.y-.5-(p.z-7)*.14))/pi, (p.z-7)/3.05)
        f[3] = 3; f[4] = (.25, .25, .25) if min(p.z for p in f[0]) > 9.6 and f[1][0].z > -.2 and max(math.hypot(p.x, 0) for p in f[0]) < 1.0 and False else (1, 1, 1); o.F.append(f)
    dz([(-.8, -.2, 9.62), (.8, -.2, 9.62), (.8, 2.0, 9.95), (-.8, 2.0, 9.95)], B('koyu')); boru([(0, -2.7, 7), (0, -2.35, 12.6)], .075, 'beyaz', 5); boru([(-1.2, -2.45, 11.1), (1.2, -2.45, 11.1)], .035, 'beyaz', 4); kutu((.9, .16, .16), (0, -4.6, 9.45), 'beyaz'); kutu((.10, .10, .34), (0, -4.6, 9.12), 'beyaz'); boru([(0, 16.4, 2.2), (0, 17.3, 5.0)], .04, 'beyaz', 4)
    def bayrak(x, y, z, L, H):
        n = 5; P = [[V((x+.10*math.sin(i*1.5)*i/n, y+L*i/n, z-(1-j)*H-.10*i/n)) for j in (0, 1)] for i in range(n+1)]
        for i in range(n):
            for f in (1, -1): p = [P[i][0], P[i+1][0], P[i+1][1], P[i][1]][::f]; q = [(i/n, 0), ((i+1)/n, 0), ((i+1)/n, 1), (i/n, 1)][::f]; nn = (p[1]-p[0]).cross(p[2]-p[0]).normalized(); o.yuz(p, [nn]*4, [vu('bayrak', *(v if f > 0 else (v[0], v[1]))) for v in q], 3)
    bayrak(0, 17.25, 4.95, 1.5, 1.0); bayrak(0, -2.33, 12.5, .9, .6)
    # banklar, filikalar, can simitleri, usturmaça lastikleri, babalar
    for y in (3.9, 5.6, 7.3, 9.0): kutu((2.3, .50, .07), (1.75, y, 7.46), 'ahsap', ayna=True); kutu((2.3, .07, .50), (1.75, y+.27, 7.55), 'ahsap', ayna=True); kutu((2.0, .34, .42), (1.75, y, 7.04), 'beyaz', at=('-z', '+z'), ayna=True)
    for y in (-15.0, 13.9): kutu((1.7, .46, .45), (0, y+(1.9 if y < 0 else 0), 1.9), 'ahsap', at=('-z',))
    for y in (-10.8, 10.3): kutu((1.5, .46, .45), (1.4, y, 4.58), 'ahsap', at=('-z',), ayna=True)
    for y in (.2, 5.2):
        t = bmesh.new(); H = [[t.verts.new((3.62+x*w, y+dy, z)) for x, z in ((0, z0), (.8, z0+.28), (1, 8.62), (0, 8.80 if w > .2 else 8.66), (-1, 8.62), (-.8, z0+.28))] for dy, w, z0 in ((-1.75, .06, 8.3), (-1.2, .42, 8.05), (0, .55, 7.95), (1.2, .42, 8.05), (1.75, .06, 8.3))]
        for a, b in zip(H, H[1:]): [t.faces.new((a[k], a[(k+1) % 6], b[(k+1) % 6], b[k])) for k in range(6)]
        t.faces.new(H[0]); t.faces.new(H[-1]); o.ekle(t, 3, lambda p, n: vu('filika', (p.y-y+1.8)/3.6, (p.z-7.9)/.95), ayna=True); [boru([(3.1, y+q, 7.04), (3.05, y+q, 9.0), (3.35, y+q, 9.25), (3.65, y+q, 9.1), (3.65, y+q, 8.7)], .05, 'beyaz', 4, ayna=True) for q in (-1.05, 1.05)]
    for y in (-9.4, -2.9, 3.9, 10.6):
        for x, z in ((4.02, 4.95),): t = bmesh.new(); f = t.faces.new([t.verts.new((x, y+.36*math.cos(2*pi*k/10), z+.36*math.sin(2*pi*k/10))) for k in range(10)]); f.normal_update(); f.normal.x < 0 and f.normal_flip(); o.ekle(t, 3, lambda p, n: vu('simit', (p.y-y)/.74+.5, (p.z-z)/.74+.5), ayna=True, duzelt=False)
    for y in (-10.5, -6, -1.5, 3, 7.5, 11.5):
        t = Orgu(); t.torna([(.24, -.13), (.40, -.09), (.40, .09), (.24, .13)], 'gri', (yg(y, 1.3)+.06, y, 1.18), 9, 'x', ayna=True, kapak=False)
        for f in t.F: f[2] = [vu('koyu', .5, .5)]*len(f[0]); f[3] = 3; o.F.append(f)
    for y in (-13.4, 14.6): [boru([(1.1, y+k, 1.9), (1.1, y+k, 2.28)], .13, 'koyu', 6, True, True) for k in (0, .5)]
    # ad ve hat yazıları (iki yanda düz okunur)
    def tab(y0, z0, y1, z1, ad, xf):
        for sx in (1, -1): n = 4; [dz([(sx*(xf(a, z0)+.03), a, z0), (sx*(xf(b, z0)+.03), b, z0), (sx*(xf(b, z1)+.03), b, z1), (sx*(xf(a, z1)+.03), a, z1)][::sx], lambda p, n_: vu(ad, ((p.y-y0)/(y1-y0)) if sx > 0 else ((y1-p.y)/(y1-y0)), (p.z-z0)/(z1-z0))) for a, b in [(y0+(y1-y0)*i/n, y0+(y1-y0)*(i+1)/n) for i in range(n)]]
    tab(-15.0, 1.52, -12.6, 2.05, 'ad', lambda y, z: hb.ray_cast(V((9, y, z)), V((-1, 0, 0)))[0].x+.01); tab(-3.6, 6.90, 1.4, 7.55, 'hat', lambda y, z: 3.66)
    return kur('vapur', [('Govde', o, (0, 0, 0))], zemin=False)

def _renkli(f, r, ad): return lambda: f(r, ad)
def _liste():
    A = {k[4:]: v for k, v in globals().items() if k.startswith('yap_')}
    # aynı kalıbın başka renkleri: sokakta çeşit olsun
    A.update({'hatchback_a_2': _renkli(yap_hatchback_a, (226, 226, 222), 'hatchback_a_2'), 'hatchback_a_3': _renkli(yap_hatchback_a, (30, 58, 110), 'hatchback_a_3'), 'sedan_b_2': _renkli(yap_sedan_b, (232, 232, 228), 'sedan_b_2'), 'sedan_b_3': _renkli(yap_sedan_b, (70, 22, 28), 'sedan_b_3'), 'eski_sedan_2': _renkli(yap_eski_sedan, (92, 128, 104), 'eski_sedan_2'), 'eski_sedan_3': _renkli(yap_eski_sedan, (164, 52, 34), 'eski_sedan_3')}); return A

# ------------------------------------------------------------------ önizleme
def sahne(px, ornek=14):
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = ornek; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.cycles.transparent_max_bounces = 8; s.render.threads_mode = 'FIXED'; s.render.threads = 2; s.render.resolution_x, s.render.resolution_y = px; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 92
    w = bpy.data.worlds.get('G') or bpy.data.worlds.new('G'); s.world = w; w.use_nodes = True; nt = w.node_tree; b = nt.nodes['Background']
    if not nt.nodes.get('gok'): k = nt.nodes.new('ShaderNodeTexSky'); k.name = 'gok'; k.sky_type = 'NISHITA'; k.sun_disc = False; k.sun_elevation = rad(42); k.sun_rotation = rad(140); nt.links.new(k.outputs[0], b.inputs[0])
    b.inputs[1].default_value = .30; l = bpy.data.lights.new('G', 'SUN'); l.energy = 3.6; l.angle = .02; l.color = (1, .93, .82); g = bpy.data.objects.new('G', l); g.rotation_euler = (rad(48), 0, rad(-38)); s.collection.objects.link(g)
    me = bpy.data.meshes.new('z'); me.from_pydata([(-80, -80, 0), (80, -80, 0), (80, 80, 0), (-80, 80, 0)], [], [(0, 1, 2, 3)]); z = bpy.data.objects.new('z', me); s.collection.objects.link(z); m = bpy.data.materials.new('z'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']; no = m.node_tree.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 60; no.inputs['Detail'].default_value = 8; rp = m.node_tree.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (.10, .10, .105, 1); rp.color_ramp.elements[1].color = (.30, .29, .28, 1); m.node_tree.links.new(no.outputs[0], rp.inputs[0]); m.node_tree.links.new(rp.outputs[0], bs.inputs[0]); bs.inputs['Roughness'].default_value = .9; me.materials.append(m)
def cek(yol, hedef, konum, mercek=50):
    s = bpy.context.scene; c = bpy.data.objects.get('K') or bpy.data.objects.new('K', bpy.data.cameras.new('K'))
    if c.name not in s.collection.objects: s.collection.objects.link(c)
    c.data.lens = mercek; c.location = konum; c.rotation_euler = (V(hedef)-V(konum)).to_track_quat('-Z', 'Y').to_euler(); s.camera = c; s.render.filepath = yol; bpy.ops.render.render(write_still=True)
def rapor(id, obs):
    U = {o.name: sum(len(p.vertices)-2 for p in o.data.polygons) for o in obs if o.type == 'MESH'}; P = [o.matrix_world @ V(c) for o in obs if o.type == 'MESH' for c in o.bound_box]; mal = sorted({m.name for o in obs if o.type == 'MESH' for m in o.data.materials})
    M_ = {}; [M_.__setitem__(o.data.materials[p.material_index].name, M_.get(o.data.materials[p.material_index].name, 0)+len(p.vertices)-2) for o in obs if o.name == 'Govde' for p in o.data.polygons]
    print('UCGEN', id, sum(U.values()), U, 'boy', [round(max(p[i] for p in P)-min(p[i] for p in P), 2) for i in range(3)], 'taban', round(min(p.z for p in P), 3), mal, M_, flush=True)
def jantlar():
    """Jant yüzlerini ayrıntılı modelden dik bakışla resme çevirir."""
    os.makedirs(D.ARA, exist_ok=True)
    def mal(ad, r, met, p): m = bpy.data.materials.new(ad); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value = (*r, 1); b.inputs['Metallic'].default_value = met; b.inputs['Roughness'].default_value = p; return m
    for ad in ('orhan', 'spor', 'kapak', 'klasik', 'kamyon', 'motor'):
        temizle(); sahne((400, 400), 48); bpy.data.objects['z'].hide_render = True; bpy.data.objects['G'].rotation_euler = (rad(35), rad(-25), 0); bpy.data.objects['G'].data.energy = 2.2; bpy.data.objects['G'].data.angle = .4; bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .32; bpy.context.scene.world.node_tree.nodes['gok'].sun_elevation = rad(80)
        L, G, K, S = mal('l', (.018, .018, .019), 0, .75), mal('g', (.50, .51, .53) if ad != 'kamyon' else (.62, .62, .60), .35, .38), mal('k', (.80, .80, .82), .8, .2), mal('s', (.012, .012, .013), 0, .8); C = bpy.context
        def ob(f, m, **k): f(**k); o = C.object; o.data.materials.append(m); bpy.ops.object.shade_smooth_by_angle(angle=.7); return o
        def dondur(P, m, n=64):
            v = []; F = []
            for r, z in P: v += [(r*math.cos(2*pi*i/n), r*math.sin(2*pi*i/n), z) for i in range(n)]
            for j in range(len(P)-1): F += [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for i in range(n)]
            me = bpy.data.meshes.new('d'); me.from_pydata(v, [], F); me.materials.append(m); o = bpy.data.objects.new('d', me); C.scene.collection.objects.link(o); [setattr(p, 'use_smooth', True) for p in me.polygons]; me.set_sharp_from_angle(angle=.8); return o
        rj = .72; dondur([(.99, .12), (.97, .19), (.93, .215), (.88, .22), (.87, .235), (.80, .235), (.79, .22), (.745, .20), (.735, .15)], L); dondur([(.74, .13), (.735, .21), (.715, .225), (.695, .21), (.665, .12), (.64, -.10)], G if ad != 'klasik' else K); dondur([(.66, -.10), (.001, -.10)], S)
        bpy.ops.object.text_add() if False else None
        if ad in ('orhan', 'spor', 'motor'):
            dondur([(.50, -.05), (.50, .0), (.16, .0)], mal('d', (.07, .068, .065), .5, .5)); n = {'orhan': 9, 'spor': 5, 'motor': 3}[ad]
            for i in range(n):
                a = 2*pi*i/n
                for d in ((-.085, .085) if ad == 'spor' else (0,)):
                    me = bpy.data.meshes.new('k'); w0, w1 = {'orhan': (.052, .062), 'spor': (.045, .035), 'motor': (.10, .075)}[ad]; v = []
                    for r, w, z in ((.10, w0, .06), (.35, (w0+w1)*.45, .13), (.70, w1, .18)):
                        c = d*(.6 if r < .2 else 1 if r < .5 else 1.75); v += [(r, c-w, z-.06), (r, c-w*.6, z), (r, c+w*.6, z), (r, c+w, z-.06)]
                    me.from_pydata(v, [], [(j*4+i_, j*4+i_+1, j*4+i_+5, j*4+i_+4) for j in range(2) for i_ in range(3)]); me.materials.append(G); o = bpy.data.objects.new('k', me); C.scene.collection.objects.link(o); o.rotation_euler = (0, 0, a); o.modifiers.new('b', 'BEVEL').width = .008
            dondur([(.17, .0), (.165, .09), (.14, .11), (.09, .10), (.085, .115), (.001, .12)], G); [setattr(ob(bpy.ops.mesh.primitive_cylinder_add, S, radius=.016, depth=.06, location=(.125*math.cos(2*pi*i/5), .125*math.sin(2*pi*i/5), .085)), 'name', 'v') for i in range(5)]
        elif ad == 'kapak':
            dondur([(.67, .15), (.60, .19), (.40, .20), (.20, .235), (.001, .245)], G)
            for i in range(10): o = ob(bpy.ops.mesh.primitive_cube_add, S, size=1, location=(.50*math.cos(2*pi*i/10), .50*math.sin(2*pi*i/10), .195)); o.scale = (.17, .055, .05); o.rotation_euler = (0, 0, 2*pi*i/10); o.modifiers.new('b', 'BEVEL').width = .02
        elif ad == 'klasik':
            dondur([(.66, .05), (.55, .10), (.46, .11), (.40, .07), (.34, .06)], mal('g2', (.42, .43, .44), .2, .45)); dondur([(.36, .05), (.355, .14), (.33, .17), (.22, .20), (.20, .23), (.001, .25)], K)
            for i in range(12): o = ob(bpy.ops.mesh.primitive_cylinder_add, S, radius=.036, depth=.08, location=(.51*math.cos(2*pi*i/12), .51*math.sin(2*pi*i/12), .09))
        else:
            dondur([(.66, .10), (.60, .02), (.42, .0), (.30, .08), (.20, .10), (.17, .20), (.001, .21)], G)
            for i in range(8): ob(bpy.ops.mesh.primitive_cylinder_add, S, radius=.062, depth=.1, location=(.50*math.cos(2*pi*i/8), .50*math.sin(2*pi*i/8), .0))
            for i in range(6): ob(bpy.ops.mesh.primitive_cylinder_add, K, radius=.026, depth=.06, vertices=6, location=(.25*math.cos(2*pi*i/6), .25*math.sin(2*pi*i/6), .11))
        c = bpy.data.cameras.new('O'); c.type = 'ORTHO'; c.ortho_scale = 2.0*1/.98; k = bpy.data.objects.new('O', c); C.scene.collection.objects.link(k); k.location = (0, 0, 3); C.scene.camera = k; C.scene.render.image_settings.file_format = 'PNG'; C.scene.render.filepath = os.path.join(D.ARA, 'jant_'+ad+'.png'); bpy.ops.render.render(write_still=True)
def calistir():
    ar = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; L = _liste()
    if ar and ar[0] == 'jant': return jantlar()
    if ar and ar[0] == 'say':
        for id in ar[1:] or list(L): temizle(); rapor(id, L[id]())
        return
    if ar and ar[0] == '--sira':          # --sira resim.jpg satır1 / satır2 ...
        temizle(); sahne((1400, 820), 12); yb = 0
        for sat in ' '.join(ar[2:]).split(' / '):
            I = sat.split(); d = 2.75; 
            for i, id in enumerate(I):
                obs = L[id](); k = obs[0]; bpy.context.view_layer.update(); k.matrix_world = Matrix.Translation(((i-(len(I)-1)/2)*d, yb, 0)) @ Matrix.Rotation(rad(24), 4, 'Z') @ k.matrix_world
            yb += 7.4
        return cek(ar[1], (0, yb/2-4.3, .4), (0, -19, 9.6), 46)
    if ar and ar[0] == '--onizle':
        kls = ar[1]; os.makedirs(kls, exist_ok=True)
        for a in ar[2:]:
            id, *ac = a.split(':'); temizle()
            try: obs = L[id]()
            except Exception: import traceback; traceback.print_exc(); continue
            rapor(id, obs); sahne((760, 460), int(os.environ.get('ORNEK', 7))); b = max(o.dimensions.y if o.dimensions.y > o.dimensions.z else o.dimensions.z for o in obs[1:2]); u = 4.9 if id not in ('motor_kurye', 'vapur') else (2.0 if id == 'motor_kurye' else 34); k = {'on': (V((.62, -.92, .36)), .60), 'arka': (V((-.68, .92, .44)), .60), 'yan': (V((1, -.05, .16)), .6), 'arka2': (V((.68, .92, .40)), .6), 'ust': (V((.5, .5, 1)), .6), 'yakin': (V((.45, -.9, .22)), .6), 'burun': (V((.1, -1, .15)), .6)}
            for q in ac or ('on', 'arka'): cek(os.path.join(kls, f'{id}_{q}.jpg'), (0, 0, .68 if u == 4.9 else .85 if u == 2 else 4), k[q][0].normalized()*{4.9: 8.4, 2.0: 4.6, 34: 52}[u]*max(1, b/4.9 if u == 4.9 else 1)+V((0, 0, .5)), 50) if ',' not in q else (setattr(bpy.context.scene.view_settings, 'exposure', float(q.split(',')[7]) if q.count(',') > 6 else 0), cek(os.path.join(kls, f'{id}_{q}.jpg'), *(lambda n: (n[:3], n[3:6], n[6]))([float(v) for v in q.split(',')])))
        return
    for id in ar or list(L): temizle(); obs = L[id](); rapor(id, obs); fbx(id, obs)
if __name__ == '__main__': calistir()
