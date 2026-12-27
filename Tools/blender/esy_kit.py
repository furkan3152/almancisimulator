"""Eşya modelleme kiti: her parça atlas hücresine (Tools/blender/esy_atlas.json) dünya ölçeğinde UV'lenir; AO köşe rengine ('Renk') pişer."""
import bpy, bmesh, json, math, os, random
from mathutils import Vector as V, Matrix, Euler
from mathutils.bvhtree import BVHTree
pi = math.pi; KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')); DOKU = KOK+'/Assets/Textures/esy/'; CIK = KOK+'/Assets/Models/Esya/'; PH = '/root/almanci_kaynak/ph/esy/'
KAY = json.load(open(os.path.dirname(os.path.abspath(__file__))+'/esy_atlas.json')) if os.path.exists(os.path.dirname(os.path.abspath(__file__))+'/esy_atlas.json') else {}
def mt(yer=(0, 0, 0), rot=None): m = Matrix.Translation(V(yer)); return m @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() if rot else m
YUZ = {'-y': ((0, 0, 0), (1, 0, 0), (1, 0, 1), (0, 0, 1)), '+y': ((1, 1, 0), (0, 1, 0), (0, 1, 1), (1, 1, 1)), '+x': ((1, 0, 0), (1, 1, 0), (1, 1, 1), (1, 0, 1)), '-x': ((0, 1, 0), (0, 0, 0), (0, 0, 1), (0, 1, 1)), '+z': ((0, 0, 1), (1, 0, 1), (1, 1, 1), (0, 1, 1)), '-z': ((0, 1, 0), (1, 1, 0), (1, 0, 0), (0, 0, 0))}
KARE = [(0, 0), (1, 0), (1, 1), (0, 1)]

class M:
    """Doku adı: 'ad' = malzeme parçası (metreyle sığdırılır, rastgele kaydırılır); '#ad' = resmin tamamı (0-1 UV)."""
    def __init__(s, tohum=1, ton=(1, 1, 1)):
        s.bm = bmesh.new(); s.uv = s.bm.loops.layers.uv.new('UV'); s.rn = s.bm.loops.layers.float_color.new('Renk'); s.mat = []; s.q = random.Random(tohum); s.T = Matrix(); s.ton = ton; s.kart_ = []; s.cift_ = []; s.merkez = None
    def _mi(s, d):
        if d not in s.mat: s.mat.append(d)
        return s.mat.index(d)
    def ekle(s, P, F, U, D, mat=None, ton=None, kapali=True, grup=True, duz=False):
        """P noktalar, F yüz indeksleri, U yüz başına (u,v) listesi, D yüz başına doku adı. grup: aynı dokulu yüzler birlikte kaydırılır."""
        m = s.T @ mat if mat else s.T; vs = [s.bm.verts.new(m @ V(p)) for p in P]; yeni = []; G = {}
        for i, (f, u, d) in enumerate(zip(F, U, D)): G.setdefault((d, 0 if grup else i), []).append(i)
        UU = [None]*len(F)
        for (d, _), L in G.items():
            tam = d[0] == '#'; k = KAY[d.lstrip('#')]; r = (k['u0'], k['v0'], k['u1']-k['u0'], k['v1']-k['v0'])
            if tam:
                for i in L: UU[i] = [(r[0]+u*r[2], r[1]+v*r[3]) for u, v in U[i]]
                continue
            W, H = k['m'], k['m']*k['o']; us = [u for i in L for u, v in U[i]]; ve = [v for i in L for u, v in U[i]]; a, b = min(us), min(ve); eu, ev = max(max(us)-a, 1e-6), max(max(ve)-b, 1e-6); su, sv = min(1, W/eu), min(1, H/ev); ou = s.q.uniform(0, W-eu*su); ov = s.q.uniform(0, H-ev*sv)
            for i in L: UU[i] = [(r[0]+((u-a)*su+ou)/W*r[2], r[1]+((v-b)*sv+ov)/H*r[3]) for u, v in U[i]]
        t = ton or s.ton
        for f, u, d in zip(F, UU, D):
            ix = []; uu = []
            for a, b in zip(f, u):
                if vs[a] not in ix: ix.append(vs[a]); uu.append(b)
            if len(ix) < 3: continue
            try: g = s.bm.faces.new(ix)
            except ValueError: continue
            g.smooth = not duz; g.material_index = s._mi(KAY[d.lstrip('#')]['d']); yeni.append(g)
            for l, b in zip(g.loops, uu): l[s.uv].uv = b; l[s.rn] = (*t, 1)
        for v in vs:
            if not v.link_faces: s.bm.verts.remove(v)
        det = m.determinant() < 0
        if kapali and len(yeni) > 1: bmesh.ops.recalc_face_normals(s.bm, faces=yeni)
        elif det: bmesh.ops.reverse_faces(s.bm, faces=yeni)
        return yeni
    # -------- temel parçalar
    def kutu(s, boy, yer, dok, rot=None, dar=(1, 1), kay=(0, 0), yuz={}, at='', ton=None, dik=None):
        """yer = taban merkezi. yuz: {'-y': '#resim'}; at: atılacak yüzler ('-z +y'); dik: damarı düşey tut."""
        w, d, h = boy; P = {}; L = []
        for x in (0, 1):
            for y in (0, 1):
                for z in (0, 1): P[(x, y, z)] = len(L); L.append(((x-.5)*w*(dar[0] if z else 1)+(kay[0] if z else 0), (y-.5)*d*(dar[1] if z else 1)+(kay[1] if z else 0), z*h))
        F, U, D = [], [], []
        for a, c in YUZ.items():
            if a in at.split(): continue
            e = (w if a[1] != 'x' else d, h if a[1] != 'z' else d); k = yuz.get(a, dok); F.append([P[p] for p in c]); D.append(k)
            if k[0] == '#': U.append(KARE)
            else: cev = e[1] > e[0]*1.02 if dik is None else False; U.append([(y*e[1], x*e[0]) if cev else (x*e[0], y*e[1]) for x, y in KARE])
        return s.ekle(L, F, U, D, mt(yer, rot), ton, kapali=False, grup=False, duz=True)
    def pah(s, boy, yer, dok, r=.02, rot=None, dar=(1, 1), kay=(0, 0), seg=1, ton=None, at=''):
        """Köşesi pahlı kutu."""
        t = bmesh.new(); bmesh.ops.create_cube(t, size=1)
        for v in t.verts: k = v.co.z > 0; v.co = V((v.co.x*boy[0]*(dar[0] if k else 1)+(kay[0] if k else 0), v.co.y*boy[1]*(dar[1] if k else 1)+(kay[1] if k else 0), (v.co.z+.5)*boy[2]))
        bmesh.ops.bevel(t, geom=t.edges[:], offset=min(r, min(boy)*.45), segments=seg, profile=.6, affect='EDGES', clamp_overlap=True); t.normal_update(); t.verts.index_update(); F, U = [], []
        for f in t.faces:
            n = f.normal; a = max(range(3), key=lambda i: abs(n[i])); 
            if at and at == '-z' and n.z < -.7: continue
            i, j = [k for k in range(3) if k != a]; i, j = (i, j) if boy[i] >= boy[j] else (j, i); F.append([v.index for v in f.verts]); U.append([(v.co[i], v.co[j]) for v in f.verts])
        P = [v.co.copy() for v in t.verts]; t.free(); return s.ekle(P, F, U, [dok]*len(F), mt(yer, rot), ton)
    def torna(s, prof, dok, yer=(0, 0, 0), n=12, rot=None, ton=None, faz=0., aci=360, olc=(1, 1), kapali=True):
        """prof [(r,z)]. dok: ad ya da parça listesi. '#ad' çevreye sarılır, '@ad' üstten resim, '*ad' profil boyunca tüm yükseklik."""
        D0 = dok if isinstance(dok, list) else [dok]*(len(prof)-1); P = []; H = []; tam = aci == 360; m = n if tam else n+1
        for r, z in prof:
            if r < 1e-6: H.append([len(P)]*m); P.append((0, 0, z)); continue
            H.append(list(range(len(P), len(P)+m))); P += [(r*math.cos(math.radians(aci)*(k+faz)/n)*olc[0], r*math.sin(math.radians(aci)*(k+faz)/n)*olc[1], z) for k in range(m)]
        y = [0]; [y.append(y[-1]+math.hypot(prof[i+1][0]-prof[i][0], prof[i+1][1]-prof[i][1])) for i in range(len(prof)-1)]; R = max(r for r, z in prof); F, U, D = [], [], []; i = 0
        while i < len(prof)-1:
            j = i
            while j+1 < len(prof)-1 and D0[j+1] == D0[i]: j += 1
            d = D0[i]; a, b = y[i], y[j+1]; Rm = max(prof[q][0] for q in range(i, j+2)); ad = d.lstrip('#@*')
            for q in range(i, j+1):
                for k in range(n):
                    k2 = (k+1) % m; f = [H[q][k], H[q][k2], H[q+1][k2], H[q+1][k]]; F.append(f); v0, v1 = y[q], y[q+1]
                    if d[0] == '@': U.append([(P[p][0]/Rm/2/olc[0]+.5, P[p][1]/Rm/2/olc[1]+.5) if q or 1 else 0 for p in f]); D.append('#'+ad)
                    elif d[0] == '#': U.append([(u/n, (v-a)/(b-a)) for u, v in ((k, v0), (k+1, v0), (k+1, v1), (k, v1))]); D.append(d)
                    else: c = math.radians(aci)*Rm/n; o = KAY[ad]['m']*KAY[ad]['o']/(b-a)*.98 if d[0] == '*' else 1; U.append([(u*c, (v-a)*o) for u, v in ((k, v0), (k+1, v0), (k+1, v1), (k, v1))]); D.append(ad)
            i = j+1
        return s.ekle(P, F, U, D, mt(yer, rot), ton, kapali)
    def boru(s, pts, r, dok, n=6, kapali=False, uc=True, ton=None, basik=1.):
        """Nokta dizisi boyunca boru; basik: ikinci eksen oranı."""
        p = [V(a) for a in pts]; N = len(p); r = r if isinstance(r, (list, tuple)) else [r]*N; P, F, U = [], [], []; ref = None; y = 0; Y = []
        for i in range(N):
            a = p[i-1] if i or kapali else p[i]; b = p[(i+1) % N] if i < N-1 or kapali else p[i]; t = (b-a).normalized()
            if ref is None: ref = V((0, 0, 1)) if abs(t.z) < .9 else V((1, 0, 0))
            u = t.cross(ref); u = u.normalized() if u.length > 1e-6 else t.orthogonal().normalized(); w = u.cross(t).normalized(); ref = w; Y.append(y); y += (p[(i+1) % N]-p[i]).length
            P += [p[i]+u*(r[i]*math.cos(2*pi*k/n))+w*(r[i]*basik*math.sin(2*pi*k/n)) for k in range(n)]
        c = 2*pi*max(r)/n; Y.append(y)
        for i in range(N if kapali else N-1):
            j = (i+1) % N
            for k in range(n): q = (k+1) % n; F.append([i*n+k, i*n+q, j*n+q, j*n+k]); U.append([(Y[i], k*c), (Y[i], k*c+c), (Y[i+1], k*c+c), (Y[i+1], k*c)])
        if uc and not kapali:
            for i in (0, N-1): F.append([i*n+k for k in range(n)]); U.append([(math.cos(2*pi*k/n)*r[i], math.sin(2*pi*k/n)*r[i]) for k in range(n)])
        return s.ekle(P, F, U, [dok]*len(F), None, ton)
    def orgu(s, H, dok, mat=None, ton=None, cift=0, sar=False):
        """Izgara yüzey (açık). '#ad' resmi tümüne yayar. cift: bu kadar kaydırılmış arka yüz ekler. Ön yüz: satır x sütun sağ el."""
        R, C = len(H), len(H[0]); P = [V(p) for h in H for p in h]; F, U = [], []; tam = dok[0] == '#'; x = [0]; y = [0]
        for j in range(1, C): x.append(x[-1]+(V(H[0][j])-V(H[0][j-1])).length)
        for i in range(1, R): y.append(y[-1]+(V(H[i][0])-V(H[i-1][0])).length)
        if tam: x = [a/(x[-1] or 1) for a in x]; y = [a/(y[-1] or 1) for a in y]
        for i in range(R-1):
            for j in range(C-1): F.append([i*C+j, i*C+j+1, (i+1)*C+j+1, (i+1)*C+j]); U.append([(x[j], y[i]), (x[j+1], y[i]), (x[j+1], y[i+1]), (x[j], y[i+1])])
        s.ekle(P, F, U, [dok]*len(F), mat, ton, False)
        if cift:     # arka yüz 3 mm geride: çakışık yüzey olmasın
            N = [V() for _ in P]
            for a, b, c, d in F:
                n = (P[c]-P[a]).cross(P[d]-P[b])
                for k in (a, b, c, d): N[k] += n
            P = [q-(n.normalized()*.003 if n.length > 0 else n) for q, n in zip(P, N)]; s.ekle(P, [f[::-1] for f in F], [u[::-1] for u in U], [dok]*len(F), mat, ton or (.8, .8, .8), False)
    def pano(s, w, h, yer, dok, rot=None, cift=False, ton=None):
        """-Y'ye bakan düz levha; yer = merkez."""
        P = [(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)]; U = [KARE if dok[0] == '#' else [(x*w, y*h) for x, y in KARE]]; r = s.ekle(P, [[0, 1, 2, 3]], U, [dok], mt(yer, rot), ton, False, duz=True)
        if cift: s.ekle([(x, .003, z) for x, _, z in P], [[3, 2, 1, 0]], [U[0][::-1]], [dok], mt(yer, rot), ton, False, duz=True)
        return r
    def kart(s, w, h, yer, dok, rot, cift=False):
        """Yaprak kartı. cift: kesişen (merkezden geçen) kartlar için iki yüzü de ışık alan, 6 mm aralıklı çift kart."""
        P = [(-w/2, 0, 0), (w/2, 0, 0), (w/2, 0, h), (-w/2, 0, h)]
        if not cift: f = s.ekle(P, [[0, 1, 2, 3]], [KARE], [dok], mt(yer, rot), None, False); s.kart_ += f; return f
        f = s.ekle([(x, -.003, z) for x, _, z in P], [[0, 1, 2, 3]], [KARE], [dok], mt(yer, rot), None, False)+s.ekle([(x, .003, z) for x, _, z in P], [[3, 2, 1, 0]], [KARE[::-1]], [dok], mt(yer, rot), None, False); s.kart_ += f; s.cift_ += f; return f
    def prizma(s, P2, kal, yer, dok, rot=None, ton=None, resim=None, yan=None):
        """x-z düzleminde çokgen, y'de kalınlık; ön yüz -Y."""
        n = len(P2); xs = [p[0] for p in P2]; zs = [p[1] for p in P2]; a, b, w, h = min(xs), min(zs), max(xs)-min(xs), max(zs)-min(zs); P = [(x, -kal/2, z) for x, z in P2]+[(x, kal/2, z) for x, z in P2]; F = [list(range(n)), list(range(2*n-1, n-1, -1))]; f = lambda x, z: ((x-a)/w, (z-b)/h) if resim else (x, z); U = [[f(*p) for p in P2], [f(*p) for p in P2[::-1]]]; D = [resim or dok]*2
        for i in range(n): j = (i+1) % n; l = math.dist(P2[i], P2[j]); F.append([i, i+n, j+n, j]); U.append([(0, 0), (0, kal), (l, kal), (l, 0)]); D.append(yan or dok)
        return s.ekle(P, F, U, D, mt(yer, rot), ton)
    def kure(s, r, yer, dok, n=8, k=5, rot=None, ton=None, ust=1., alt=-1.):
        r = r if isinstance(r, tuple) else (r, r, r); a0, a1 = math.asin(alt), math.asin(ust); prof = [(max(0, math.cos(a0+(a1-a0)*i/k)), math.sin(a0+(a1-a0)*i/k)) for i in range(k+1)]; prof = [(0 if q < .001 else q, z) for q, z in prof]; T = s.T; s.T = T @ mt(yer, rot) @ Matrix.Diagonal((r[0], r[1], r[2], 1)); f = s.torna(prof, dok, n=n, ton=ton); s.T = T; return f
    def halka(s, R, r, yer, dok, n=12, k=5, rot=None, ton=None, bas=0, son=360, dal=0):
        A = [math.radians(bas+(son-bas)*i/n) for i in range(n if son-bas == 360 else n+1)]; T = s.T; s.T = T @ mt(yer, rot); s.boru([((R+dal*math.cos(6*a))*math.cos(a), (R+dal*math.cos(6*a))*math.sin(a), 0) for a in A], r, dok, k, son-bas == 360, ton=ton); s.T = T
    def ag(s, P, T_, UV, dok, mat=None, ton=None):
        """Hazır üçgen ağ (Poly Haven / hayvan); UV 0-1 -> '#dok'."""
        return s.ekle(P, T_, [[UV[t][c] for c in range(3)] for t in range(len(T_))], [dok]*len(T_), mat, ton, False)
    class _yer:
        def __init__(s, m, mat): s.m, s.a = m, mat
        def __enter__(s): s.e = s.m.T.copy(); s.m.T = s.m.T @ s.a; return s.m
        def __exit__(s, *a): s.m.T = s.e
    def yerde(s, yer=(0, 0, 0), rot=None, k=1.): return s._yer(s, mt(yer, rot) @ Matrix.Scale(k, 4))
    # -------- sonuç
    def nesne(s, ad, ao=.85, uzak=None, zemin=True, kir=.0, aci=38, isik=False):
        if s.merkez:     # kart ön yüzü taçtan dışa baksın (gölgelendirici arka yüzde normali çeviriyor)
            ck = set(s.cift_); ters = [f for f in s.kart_ if f not in ck and f.normal.dot((f.calc_center_median()-V(s.merkez[0]))*V(s.merkez[1])) < 0]; bmesh.ops.reverse_faces(s.bm, faces=ters)
        s.bm.normal_update(); bmesh.ops.triangulate(s.bm, faces=[f for f in s.bm.faces if len(f.verts) > 4]); s._ao(ao, uzak, zemin, kir); me = bpy.data.meshes.new(ad); N = None
        if s.merkez:     # yaprak normalleri taçtan dışa: yumuşak, dolgun ışık
            kk = set(s.kart_); s.bm.faces.ensure_lookup_table(); N = []
            for f in s.bm.faces:
                for l in f.loops: N.append(tuple(((l.vert.co-V(s.merkez[0]))*V(s.merkez[1])+V((0, 0, .25))).normalized()) if f in kk else tuple(l.vert.normal if f.smooth else f.normal))
        s.bm.to_mesh(me); s.bm.free()
        for d in s.mat: me.materials.append(malzeme(d))
        me.color_attributes.active_color = me.color_attributes['Renk']; me.color_attributes.render_color_index = 0
        if N: me.normals_split_custom_set(N)
        else: me.set_sharp_from_angle(angle=math.radians(aci))
        o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o); return o
    def _ao(s, guc, uzak, zemin, kir):
        """Köşe başına ışın atarak ortam örtmesi + yere yakın toz."""
        bm = s.bm; bm.verts.index_update(); bm.verts.ensure_lookup_table(); lo = [min(v.co[i] for v in bm.verts) for i in range(3)]; hi = [max(v.co[i] for v in bm.verts) for i in range(3)]; R = uzak or max(.04, min(.7, .35*max(hi[i]-lo[i] for i in range(3)))); kk = set(s.kart_); ag = BVHTree.FromPolygons([v.co for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces if f not in kk]) if len(kk) < len(bm.faces) else None; Y = []; q = random.Random(9); n = 20
        for i in range(n): u, a = (i+.5)/n, i*2.39996; r = math.sqrt(u); Y.append((r*math.cos(a), r*math.sin(a), math.sqrt(1-u)))
        for f in bm.faces:
            if f in kk or not ag: continue
            nn = f.normal; c = f.calc_center_median(); kb = nn.orthogonal().normalized(); kc = nn.cross(kb); D = [kb*a+kc*b+nn*d for a, b, d in Y]
            for l in f.loops:
                p = l.vert.co.lerp(c, .08)+nn*R*.012; d0 = 0
                for d in D:
                    h = ag.ray_cast(p, d, R)
                    if h[0] is not None: d0 += 1-(h[3]/R)*.75
                    elif zemin and d.z < 0 and p.z-lo[2] < -d.z*R: d0 += .8*(1-(p.z-lo[2])/(-d.z*R))
                a = 1-guc*min(1, d0/n*1.25); t = l[s.rn]; k = kir*max(0, 1-(p.z-lo[2])/.35); l[s.rn] = tuple(t[i]*(a+(1-a)*(.10, .06, .05)[i])*(1-k*(.45, .52, .62)[i]) for i in range(3))+(1,)
def malzeme(d):
    """Önizleme malzemesi: doku x köşe rengi; oyundaki gölgelendiricinin karşılığı."""
    m = bpy.data.materials.get(d)
    if m: return m
    m = bpy.data.materials.new(d); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; i = t.nodes.new('ShaderNodeTexImage'); y = DOKU+d+'.png'
    if os.path.exists(y): i.image = bpy.data.images.load(y, check_existing=True)
    c = t.nodes.new('ShaderNodeVertexColor'); c.layer_name = 'Renk'; x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; t.links.new(i.outputs[0], x.inputs[6]); t.links.new(c.outputs[0], x.inputs[7]); t.links.new(x.outputs[2], b.inputs['Base Color']); cam = d.endswith('_cam'); b.inputs['Roughness'].default_value = .22 if cam else .75; b.inputs['Specular IOR Level'].default_value = .6 if cam else .25
    if d.endswith('_kes'): z = t.nodes.new('ShaderNodeMath'); z.operation = 'GREATER_THAN'; z.inputs[1].default_value = .42; t.links.new(i.outputs[1], z.inputs[0]); t.links.new(z.outputs[0], b.inputs['Alpha'])
    if d.endswith('_isik'): t.links.new(x.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .35
    return m
def ucgen(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def temizle(): bpy.ops.wm.read_factory_settings(use_empty=True)
def fbx(yol, obs):
    os.makedirs(os.path.dirname(yol), exist_ok=True); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in obs]
    bpy.ops.export_scene.fbx(filepath=yol, use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=True, use_mesh_modifiers=True, add_leaf_bones=False, bake_anim=False, path_mode='STRIP', mesh_smooth_type='OFF', colors_type='SRGB')
def montaj(ad, L):
    """Kök boş nesne + çocuklar; kök dönüşümü öyle ki Unity'de tüm yerel dönüşler sıfır."""
    k = bpy.data.objects.new(ad, None); bpy.context.scene.collection.objects.link(k); k.matrix_world = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))); bpy.context.view_layer.update()
    for p in L: w = p.matrix_world.copy(); p.parent = k; p.matrix_parent_inverse = k.matrix_world.inverted(); p.matrix_world = w
    bpy.context.view_layer.update(); return [k]+L
def sinir(obs):
    bpy.context.view_layer.update(); P = [o.matrix_world @ V(c) for o in obs if o.type == 'MESH' for c in o.bound_box]; return V([min(p[i] for p in P) for i in range(3)]), V([max(p[i] for p in P) for i in range(3)])
def sahne(px, konum, hedef, yol, mercek=50, ornek=14, zemin='gri', gun=3.6):
    """Güneş + mavi gök, AgX."""
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.samples = ornek; s.cycles.use_denoising = True; s.render.threads_mode = 'FIXED'; s.render.threads = 2; s.render.resolution_x, s.render.resolution_y = px; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.view_settings.exposure = .35; s.cycles.max_bounces = 4; s.cycles.transparent_max_bounces = 16
    c = bpy.data.objects.get('_k') or bpy.data.objects.new('_k', bpy.data.cameras.new('_k'))
    if c.name not in s.collection.objects: s.collection.objects.link(c)
    c.location = konum; c.data.lens = mercek; c.data.clip_start = .01; c.rotation_euler = (V(hedef)-V(konum)).to_track_quat('-Z', 'Y').to_euler(); s.camera = c
    if not bpy.data.objects.get('_g'):
        l = bpy.data.objects.new('_g', bpy.data.lights.new('_g', 'SUN')); l.data.energy = gun; l.data.angle = .03; l.data.color = (1, .93, .82); l.rotation_euler = (.72, .12, .62); s.collection.objects.link(l); w = bpy.data.worlds.new('w'); w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.50, .66, .92, 1); b.inputs[1].default_value = .8; s.world = w
    s.render.image_settings.file_format = 'JPEG'; s.render.image_settings.quality = 90; s.render.filepath = yol; bpy.ops.render.render(write_still=True)
