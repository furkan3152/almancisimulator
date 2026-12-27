"""Sokak hayvanları: işaretli uzaklık alanı -> yüzey ağı -> seyreltme -> UV -> 3B konumdan boyanmış tüy dokusu.
Kullanım: bl.sh -b -P esy_hayvan.py -- [kedi kopek marti guvercin]   Çıktı: ara/<ad>_d.png, ara/<ad>.npz"""
import bpy, math, os, sys
import numpy as np
ARA = '/root/almanci_kaynak/ph/esy/ara/'; A = np.array
def sm(a, b, k): h = np.clip(.5+.5*(b-a)/k, 0, 1); return b*(1-h)+a*h-k*h*(1-h)
def kon(p, a, b, ra, rb):       # yuvarlak uçlu koni
    a, b = A(a, float), A(b, float); d = b-a; t = np.clip(((p-a)@d)/(d@d), 0, 1); return np.linalg.norm(p-a-t[..., None]*d, axis=-1)-(ra+(rb-ra)*t)
def eli(p, c, r, rot=None):
    q = p-A(c, float); r = A(r, float)
    if rot: x, y, z = [math.radians(v) for v in rot]; R = A([[1, 0, 0], [0, math.cos(x), -math.sin(x)], [0, math.sin(x), math.cos(x)]]); R = A([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]])@R; R = A([[math.cos(z), -math.sin(z), 0], [math.sin(z), math.cos(z), 0], [0, 0, 1]])@R; q = q@R
    k0 = np.linalg.norm(q/r, axis=-1); k1 = np.linalg.norm(q/r**2, axis=-1); return k0*(k0-1)/np.maximum(k1, 1e-6)
def ay(p): return np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1)
def topla(L):
    d = L[0][0]
    for a, k in L[1:]: d = sm(d, a, k)
    return d
def boru(p, P, r, k=.01): d = kon(p, P[0], P[1], r[0], r[1]); return topla([(d, 0)]+[(kon(p, P[i], P[i+1], r[i], r[i+1]), k) for i in range(1, len(P)-1)])

def kedi(p):
    s = ay(p); return topla([(kon(p, (0, .085, .105), (0, -.02, .235), .088, .064), 0), (eli(p, (0, -.045, .19), (.058, .05, .09)), .03), (kon(p, (0, -.035, .27), (0, -.07, .335), .048, .040), .03), (eli(p, (0, -.088, .358), (.060, .057, .050)), .02), (eli(s, (.030, -.115, .342), (.022, .022, .018)), .014), (eli(p, (0, -.139, .339), (.022, .017, .014)), .012),
        (eli(s, (.042, -.078, .408), (.023, .011, .042), (0, 14, 14)), .008), (eli(s, (.070, .065, .085), (.046, .085, .078)), .03), (kon(s, (.078, .0, .022), (.080, -.065, .018), .021, .019), .014), (kon(s, (.034, -.055, .19), (.032, -.082, .03), .028, .017), .018), (eli(s, (.032, -.095, .016), (.020, .028, .016)), .01),
        (boru(p, [(0, .16, .05), (.09, .19, .026), (.165, .12, .024), (.165, .02, .023), (.125, -.055, .022)], [.028, .025, .024, .022, .014]), .02)])
def kopek(p):
    s = ay(p); return topla([(kon(p, (0, .28, .545), (0, -.20, .555), .112, .135), 0), (eli(p, (0, -.17, .50), (.115, .15, .14)), .05), (kon(p, (0, -.24, .60), (0, -.405, .775), .098, .070), .06), (eli(p, (0, -.44, .815), (.078, .092, .070)), .03), (kon(p, (0, -.50, .795), (0, -.605, .768), .047, .032), .025), (eli(p, (0, -.60, .748), (.026, .035, .018)), .015), (eli(s, (.080, -.405, .815), (.018, .040, .062), (12, -20, 0)), .012),
        (eli(s, (.075, -.20, .47), (.060, .085, .13)), .04), (boru(s, [(.080, -.215, .42), (.078, -.205, .25), (.078, -.225, .05)], [.050, .032, .026]), .03), (eli(s, (.078, -.248, .026), (.034, .050, .026)), .02), (eli(s, (.078, .25, .46), (.062, .105, .15), (-14, 0, 0)), .04), (boru(s, [(.085, .235, .36), (.085, .345, .215), (.085, .315, .05)], [.055, .029, .025]), .03), (eli(s, (.085, .288, .026), (.034, .050, .026)), .02),
        (boru(p, [(0, .35, .60), (0, .45, .605), (.01, .505, .53), (.02, .53, .42), (.03, .565, .33)], [.036, .034, .036, .032, .014], .02), .03)])
def marti(p):
    s = ay(p); return topla([(eli(p, (0, 0, .235), (.078, .155, .072), (10, 0, 0)), 0), (kon(p, (0, -.10, .27), (0, -.165, .375), .056, .040), .04), (eli(p, (0, -.178, .392), (.040, .048, .038)), .02), (kon(p, (0, -.215, .386), (0, -.275, .378), .015, .010), .008), (eli(p, (0, -.284, .370), (.009, .012, .013)), .006), (eli(s, (.066, .05, .262), (.022, .165, .050), (9, -7, 8)), .012), (kon(p, (0, .15, .235), (0, .235, .245), .034, .014), .03), (kon(s, (.032, .0, .18), (.032, .0, .15), .018, .010), .015)])
def guvercin(p):
    s = ay(p); return topla([(eli(p, (0, 0, .135), (.052, .098, .050), (12, 0, 0)), 0), (kon(p, (0, -.062, .165), (0, -.088, .225), .040, .025), .03), (eli(p, (0, -.098, .240), (.025, .031, .025)), .012), (kon(p, (0, -.123, .238), (0, -.147, .230), .008, .004), .005), (eli(s, (.044, .03, .150), (.013, .100, .034), (8, -7, 8)), .008), (kon(p, (0, .09, .13), (0, .165, .128), .026, .013), .02), (kon(s, (.020, .0, .10), (.020, .0, .075), .014, .007), .01)])

def ag(f, lo, hi, n):
    """Yüzey ağları (surface nets)."""
    lo, hi = A(lo, float), A(hi, float); h = max(hi-lo)/n; N = [int(math.ceil(v/h))+1 for v in hi-lo]; G = np.stack(np.meshgrid(*[lo[i]+h*np.arange(N[i]) for i in range(3)], indexing='ij'), -1); d = f(G.reshape(-1, 3)).reshape(N); S = d < 0; C = [(0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 0), (0, 0, 1), (1, 0, 1), (0, 1, 1), (1, 1, 1)]; sl = lambda c: tuple(slice(c[i], N[i]-1+c[i]) for i in range(3)); K = [d[sl(c)] for c in C]; ic = sum((k < 0).astype(int) for k in K); m = (ic > 0) & (ic < 8); T = np.zeros(m.shape+(3,)); W = np.zeros(m.shape)
    for a in range(8):
        for b in range(a+1, 8):
            if sum(abs(C[a][i]-C[b][i]) for i in range(3)) != 1: continue
            e = (K[a] < 0) != (K[b] < 0); t = np.where(e, K[a]/np.where(e, K[a]-K[b], 1), 0); T += np.where(e[..., None], A(C[a])+t[..., None]*(A(C[b])-A(C[a])), 0); W += e
    ix = -np.ones(m.shape, int); ix[m] = np.arange(m.sum()); V = lo+h*(np.argwhere(m)+T[m]/W[m][:, None]); F = []
    for ax in range(3):
        u, v = (ax+1) % 3, (ax+2) % 3; a = [slice(1, N[i]-1) for i in range(3)]; b = a.copy(); a[ax] = slice(0, N[ax]-1); b[ax] = slice(1, N[ax]); e = S[tuple(a)] != S[tuple(b)]; P = np.argwhere(e); P[:, u] += 1; P[:, v] += 1; yon = S[tuple(P.T)]
        def o(du, dv): q = P.copy(); q[:, u] -= du; q[:, v] -= dv; return ix[tuple(q.T)]
        Q = np.stack([o(1, 1), o(0, 1), o(0, 0), o(1, 0)], 1); Q[~yon] = Q[~yon][:, ::-1]; F.append(Q)
    return V, np.concatenate(F)

# ---- tüy boyası: f(p, n, gürültü) -> renk
def gr(p, f, t=0):
    """Ucuz 3B gürültü (0-1)."""
    r = np.random.RandomState(t); s = np.zeros(len(p))
    for i in range(7): k = r.randn(3)*f*(1+.35*i); s += np.sin(p@k*2+r.uniform(0, 6.3)+1.3*np.sin(p@(r.randn(3)*f)*1.4+i))/(1+.25*i)
    return np.clip(.5+s/6.5, 0, 1)
def kar(c, r, m): m = np.clip(m, 0, 1)[:, None]; return c*(1-m)+A(r)*m
def yum(x, a, b): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)
def leke(p, c, r, y=1.4): return yum(-np.linalg.norm((p-A(c))/A(r), axis=1), -y, -.7)
def goz(c, p, mer, r, ir, dik=False):
    q = np.stack([np.abs(p[:, 0])-mer[0], (p[:, 1]-mer[1])*.35, p[:, 2]-mer[2]], 1); d = np.linalg.norm(q/A(r), axis=1); on = p[:, 1] < mer[1]+.022; c = kar(c, (.05, .035, .03), (d < 1.32)*on); c = kar(c, ir, (d < 1)*on); b = (np.linalg.norm(q/A((r[0]*(.34 if dik else .62), r[1], r[2]*(.9 if dik else .62))), axis=1) < 1)*on; c = kar(c, (.012, .01, .012), b); e = np.linalg.norm((q-A((-r[0]*.3, 0, r[2]*.38)))/(r[0]*.26), axis=1) < 1; return kar(c, (.97, .97, .95), e*on)
def b_kedi(p, n):
    x = np.abs(p[:, 0]); y, z = p[:, 1], p[:, 2]; c = np.ones((len(p), 3))*A((.60, .47, .32)); c *= (.82+.36*gr(p, 60, 1))[:, None]; w = gr(p, 14, 2)*.05
    s = np.sin((z*.8+y*.75+w)*165); c = kar(c, (.17, .125, .085), yum(s, .2, .8)*.72*(z > .03)); kf = yum(z, .325, .345); alin = kf*(y > -.142); c = kar(c, (.62, .49, .34), kf*.95); c = kar(c, (.17, .125, .085), kf*yum(np.sin(x*330+1.6), .1, .6)*(z > .378)*.85); yan = kf*(x > .034)*yum(np.sin(z*330+y*90), .2, .6); c = kar(c, (.18, .13, .09), yan*.8*(z < .385))
    sirt = yum(-x, -.018, -.006)*(y > .03)*(z > .1); c = kar(c, (.13, .095, .07), sirt*.85); kuyr = (z < .055)*(x > .09); t = np.arctan2(p[:, 1]-.07, p[:, 0]-.06); c = kar(c, (.15, .11, .075), kuyr*yum(np.sin(t*17), 0, .5)*.85)
    beyaz = np.maximum(leke(p, (0, -.10, .21), (.042, .055, .085)), leke(ay(p), (.018, -.142, .334), (.026, .024, .018))); beyaz = np.maximum(beyaz, yum(-z, -.052, -.036)*(y < .0)*(x < .11)); c = kar(c, (.93, .90, .84), beyaz*(.95+.05*gr(p, 80, 3))); c *= (.90+.16*gr(p, 240, 4))[:, None]
    c = kar(c, (.80, .50, .45), leke(ay(p), (.043, -.090, .407), (.012, .010, .026), 1.1)*(n[:, 1] < -.2)); c = kar(c, (.78, .42, .38), leke(p, (0, -.157, .347), (.0075, .012, .006), 1.1)); c = kar(c, (.25, .13, .10), (np.abs(x-.004-(.339-z)*.9) < .0018)*(z < .341)*(z > .329)*(y < -.148))
    return goz(c, p, (.0275, -.138, .366), (.0125, .02, .0115), (.60, .66, .18), True)
def b_kopek(p, n):
    x = np.abs(p[:, 0]); y, z = p[:, 1], p[:, 2]; c = np.ones((len(p), 3))*A((.72, .50, .28)); c *= (.80+.38*gr(p, 16, 1))[:, None]; sirt = yum(z+.05*gr(p, 14, 2), .60, .70)*(y > -.36)*yum(-x, -.12, -.05); c = kar(c, (.26, .17, .10), sirt*.75); alt = yum(-z, -.47, -.40)*(np.abs(y) < .30)*(z > .33); c = kar(c, (.90, .80, .62), alt); c = kar(c, (.93, .87, .76), leke(p, (0, -.33, .53), (.075, .09, .15))*.95); c = kar(c, (.93, .87, .76), yum(-z, -.17, -.09)*(.6+.6*gr(p, 40, 5)))
    c = kar(c, (.12, .085, .065), leke(p, (0, -.58, .765), (.055, .085, .045))*.92); c = kar(c, (.24, .15, .09), leke(ay(p), (.085, -.40, .81), (.03, .055, .07))*.85); c = kar(c, (.22, .13, .08), leke(ay(p), (.036, -.505, .842), (.022, .03, .018))*.6); c *= (.86+.24*gr(p*A((1, .35, 1)), 170, 4))[:, None]; c = kar(c, (.03, .025, .025), leke(p, (0, -.636, .782), (.020, .018, .014), 1.1)); c = kar(c, (.06, .03, .03), (np.abs(z-.752-(y+.63)*.15) < .0035)*(y < -.535)); c = kar(c, (.25, .2, .16), (z < .018)*(np.abs(np.sin(x*150)) < .25))
    return goz(c, p, (.0375, -.512, .826), (.0135, .02, .0115), (.46, .24, .08))
def b_marti(p, n):
    x = np.abs(p[:, 0]); y, z = p[:, 1], p[:, 2]; c = np.ones((len(p), 3))*A((.94, .93, .90))*(.92+.1*gr(p, 40, 1))[:, None]; kan = (x > .052+.10*np.clip(-y-.02, 0, 1))*(y > -.115)*(z > .205)*(z < .33); us = (z > .283-.10*(y-.0))*(y > -.09)*(y < .19)*(z < .335); g = np.clip(kan+us, 0, 1); c = kar(c, (.56, .60, .64), g); c = kar(c, (.36, .39, .43), g*yum(np.sin(y*150+z*70), .55, .95)*.7); c = kar(c, (.07, .07, .08), g*(y > .125)); c = kar(c, (.95, .95, .93), g*(y > .125)*(np.sin(y*240) > .82))
    ga = y < -.224; c = kar(c, (.93, .68, .12), ga); c = kar(c, (.80, .13, .06), ga*(y < -.262)*(z < .374)); c = kar(c, (.35, .22, .05), ga*(np.abs(z-.379) < .0018)); c = kar(c, (.86, .55, .16), z < .165); return goz(c, p, (.026, -.202, .402), (.0085, .02, .008), (.93, .80, .35))
def b_guvercin(p, n):
    x = np.abs(p[:, 0]); y, z = p[:, 1], p[:, 2]; c = np.ones((len(p), 3))*A((.44, .49, .56))*(.88+.22*gr(p, 60, 1))[:, None]; boy = yum(-np.abs(z-.195+(y+.07)*.4), -.036, -.012)*(y < -.035); par = gr(p, 40, 3)[:, None]; c = c*(1-boy[:, None])+(A((.10, .42, .30))*par+A((.42, .18, .46))*(1-par))*boy[:, None]; c = kar(c, (.30, .34, .42), z > .222); kan = (x > .036)*(y > -.06)*(z > .118); c = kar(c, (.66, .69, .72), kan*.9); [None]
    for a in (.045, .085): c = kar(c, (.10, .10, .13), kan*(np.abs(y-a-(z-.15)*.5) < .009))
    c = kar(c, (.16, .17, .20), (y > .125)); c = kar(c, (.72, .74, .77), (np.abs(y-.115) < .01)*(z > .14)*(x < .03)); c = kar(c, (.15, .13, .13), y < -.127); c = kar(c, (.92, .90, .86), leke(p, (0, -.126, .245), (.008, .006, .005), 1.)); c = kar(c, (.72, .22, .18), z < .088); return goz(c, p, (.0175, -.110, .247), (.0062, .02, .006), (.88, .36, .08))
T = dict(kedi=(kedi, b_kedi, (-.18, -.2, -.01), (.22, .25, .48), 560, 120), kopek=(kopek, b_kopek, (-.2, -.7, -.01), (.2, .55, .95), 780, 130), marti=(marti, b_marti, (-.14, -.33, .1), (.14, .3, .46), 300, 110), guvercin=(guvercin, b_guvercin, (-.09, -.18, .05), (.09, .2, .29), 220, 110))
def yap(ad, B=512):
    f, boya, lo, hi, hed, n = T[ad]; bpy.ops.wm.read_factory_settings(use_empty=True); P, F = ag(f, lo, hi, n); me = bpy.data.meshes.new(ad); me.from_pydata(P.tolist(), [], F.tolist()); o = bpy.data.objects.new(ad, me); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.objects.active = o; o.select_set(True)
    m = o.modifiers.new('t', 'TRIANGULATE'); m = o.modifiers.new('d', 'DECIMATE'); m.ratio = hed/(2*len(F)); [bpy.ops.object.modifier_apply(modifier=x) for x in ('t', 'd')]; me = o.data
    # seyreltilmiş köşeleri gerçek yüzeye geri oturt
    p = A([v.co for v in me.vertices]); e = 1e-3
    for _ in range(2): d = f(p); g = np.stack([(f(p+A(q)*e)-f(p-A(q)*e))/(2*e) for q in np.eye(3)], 1); g /= np.linalg.norm(g, axis=1)[:, None]+1e-9; p = p-g*np.clip(d, -.01, .01)[:, None]
    me.vertices.foreach_set('co', p.ravel()); me.update(); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=.012); bpy.ops.object.mode_set(mode='OBJECT'); me = o.data
    UV = A([l.uv for l in me.uv_layers[0].data]).reshape(-1, 3, 2); TR = A([q.vertices for q in me.polygons]); pos = np.zeros((B, B, 3)); say = np.zeros((B, B), bool)
    for t in range(len(TR)):
        q = UV[t]*B-.5; a, b = np.floor(q.min(0)-1.5).astype(int), np.ceil(q.max(0)+1.5).astype(int); a = np.clip(a, 0, B-1); b = np.clip(b, 0, B-1); yy, xx = np.mgrid[a[1]:b[1]+1, a[0]:b[0]+1]; D = (q[1][1]-q[2][1])*(q[0][0]-q[2][0])+(q[2][0]-q[1][0])*(q[0][1]-q[2][1])
        if abs(D) < 1e-9: continue
        l0 = ((q[1][1]-q[2][1])*(xx-q[2][0])+(q[2][0]-q[1][0])*(yy-q[2][1]))/D; l1 = ((q[2][1]-q[0][1])*(xx-q[2][0])+(q[0][0]-q[2][0])*(yy-q[2][1]))/D; L = np.stack([l0, l1, 1-l0-l1], -1); ic = L.min(-1); sinir = 1.6/np.sqrt(abs(D)); m = ic > -sinir; tam = ic >= -1e-6; yaz = m & (~say[yy, xx] | tam); v = L@p[TR[t]]; pos[yy[yaz], xx[yaz]] = v[yaz]; say[yy[tam], xx[tam]] = True
    q = pos.reshape(-1, 3); g = np.stack([(f(q+A(k)*e)-f(q-A(k)*e))/(2*e) for k in np.eye(3)], 1); g /= np.linalg.norm(g, axis=1)[:, None]+1e-9
    ao = np.ones(len(q))                 # oyuklarda koyulaşma
    for h in (.012, .03, .06): ao -= np.clip(h-f(q+g*h), 0, h)/h*.22
    c = boya(q, g)*np.clip(ao, .3, 1)[:, None]; im = bpy.data.images.new(ad+'_d', B, B); im.pixels.foreach_set(np.concatenate([np.clip(c, 0, 1), np.ones((B*B, 1))], 1).astype('f').ravel()); im.filepath_raw = ARA+ad+'_d.png'; im.file_format = 'PNG'; im.save(); np.savez(ARA+ad+'.npz', p=p, t=TR, uv=UV); print('HAYVAN', ad, len(TR), p.min(0).round(3), p.max(0).round(3), flush=True)
for a in (sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []) or list(T): yap(a)
