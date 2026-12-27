"""Araç ölçüleri (SPEC), atlas yerleşimi ve doku çizimi.
Dokuları üret: python3 Tools/blender/araclar_doku.py      (önce: araclar.py -- jant, jant resimlerini hazırlar)
Çıktı: Assets/Textures/arac/{arc_boya,arc_parca,arc_cam,arc_vapur}.png ve arc_parca_isima.png (gece ışıma haritası)."""
import os, math
KOK = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DOKU = os.path.join(KOK, 'Assets', 'Textures', 'arac')
ARA = '/root/almanci_kaynak/arac_ara'; PH = '/root/almanci_kaynak/ph/arc'

# ------------------------------------------------------------------ ölçüler (m; ön = -Y)
YAN = [(0, .10), (.07, .045), (.16, .022), (.36, .006), (.60, 0), (.755, .001), (.785, .013), (.90, .030), (.965, .058), (1, .10)]
YAN_KOSE = [(0, .06), (.08, .02), (.30, .006), (.60, 0), (.66, .012), (.90, .014), (.965, .022), (1, .05)]
YAN_KUTU = [(0, .06), (.07, .02), (.30, .004), (.60, 0), (.90, .004), (1, .012)]
ON = [(0, .14), (.08, .05), (.18, .01), (.42, 0), (.50, .012), (.58, .05), (.80, .085), (.93, .13), (1, .19)]
ON_KOSE = [(0, .10), (.10, .03), (.45, .02), (.60, .03), (.92, .04), (1, .07)]
ARKA = [(0, .12), (.08, .04), (.20, .005), (.44, 0), (.50, .012), (.55, .045), (.80, .05), (.93, .065), (1, .10)]
SPEC = {
 'araba_orhan': dict(f=-2.43, a=2.43, W=.91, zb=[(-2.43, .24), (-1.9, .20), (1.8, .20), (2.43, .27)], zs=[(-2.43, .70), (-2.2, .775), (-1.8, .845), (-1.2, .905), (-.8, .925), (.2, .945), (1.5, .965), (2.43, .985)],
   bombe=.045, cf=.72, nf=2.9, cr=.42, nr=3.6, yan=YAN, on=ON, arka=ARKA, yf=-1.46, yr=1.40, r=.335, kr=.385,
   cab=dict(ws=(-1.20, -.40), bow=(.22, .12), wsn=(-.98, -.29), yan=[(-.86, -.19), (.10, .13), (.19, .21), (1.03, .99), (1.12, 1.07), (1.98, 1.74)], son=(2.20, 1.90), rr=(2.31, 1.99), Wb=.835, Wr=.60, cati=[(-.45, 1.40), (-.1, 1.44), (.6, 1.465), (1.3, 1.455), (2.0, 1.41)], bombe=.035, g=(.07, .86))),
 'taksi': dict(f=-2.16, a=2.18, W=.87, zb=[(-2.16, .24), (-1.7, .20), (1.6, .20), (2.18, .28)], zs=[(-2.16, .74), (-1.95, .82), (-1.5, .90), (-1.0, .945), (.2, .965), (1.3, .985), (1.8, 1.02), (2.18, .995)],
   bombe=.05, cf=.62, nf=2.7, cr=.42, nr=3.2, yan=YAN, on=ON, arka=ARKA, yf=-1.30, yr=1.27, r=.315, kr=.365,
   cab=dict(ws=(-1.10, -.36), bow=(.20, .12), wsn=(-.90, -.25), yan=[(-.77, -.14), (.12, .14), (.21, .22), (1.02, .86)], son=(1.36, 1.02), rr=(1.56, 1.12), Wb=.79, Wr=.57, cati=[(-.4, 1.43), (0, 1.475), (.5, 1.49), (1.12, 1.44)], bombe=.035, g=(.07, .86))),
 'sedan_b': dict(f=-2.30, a=2.32, W=.89, zb=[(-2.3, .23), (-1.8, .19), (1.7, .19), (2.32, .27)], zs=[(-2.3, .68), (-2.08, .76), (-1.6, .845), (-1.1, .895), (.2, .925), (1.2, .955), (1.8, .985), (2.32, .955)],
   bombe=.045, cf=.75, nf=2.6, cr=.50, nr=3.0, yan=YAN, on=ON, arka=ARKA, yf=-1.38, yr=1.33, r=.325, kr=.375,
   cab=dict(ws=(-1.14, -.34), bow=(.22, .12), wsn=(-.92, -.22), yan=[(-.80, -.11), (.10, .12), (.19, .20), (1.00, .78)], son=(1.40, .98), rr=(1.64, 1.08), Wb=.81, Wr=.565, cati=[(-.4, 1.365), (0, 1.41), (.5, 1.42), (1.1, 1.365)], bombe=.03, g=(.07, .85))),
 'hatchback_a': dict(f=-1.98, a=1.98, W=.86, zb=[(-1.98, .24), (-1.5, .20), (1.5, .20), (1.98, .30)], zs=[(-1.98, .72), (-1.78, .81), (-1.4, .895), (-1.0, .935), (.2, .955), (1.2, .985), (1.98, 1.00)],
   bombe=.05, cf=.62, nf=2.5, cr=.42, nr=2.9, yan=YAN, on=ON, arka=ARKA, yf=-1.20, yr=1.28, r=.31, kr=.36,
   cab=dict(ws=(-1.08, -.34), bow=(.20, .12), wsn=(-.88, -.23), yan=[(-.75, -.12), (.14, .16), (.23, .24), (1.02, .92)], son=(1.62, 1.36), rr=(1.80, 1.47), Wb=.78, Wr=.56, cati=[(-.4, 1.40), (0, 1.445), (.5, 1.45), (1.5, 1.38)], bombe=.035, g=(.07, .86))),
 'eski_sedan': dict(f=-2.10, a=2.10, W=.81, zb=[(-2.1, .30), (-1.7, .24), (1.6, .24), (2.1, .32)], zs=[(-2.1, .80), (-1.98, .835), (-1.0, .885), (.2, .895), (1.2, .905), (2.1, .885)],
   bombe=.025, cf=.16, nf=4.5, cr=.16, nr=4.5, yan=YAN_KOSE, on=ON_KOSE, arka=ON_KOSE, yf=-1.24, yr=1.20, r=.30, kr=.35,
   cab=dict(ws=(-.90, -.44), bow=(.07, .05), wsn=(-.80, -.40), yan=[(-.70, -.29), (.10, .12), (.17, .18), (.94, .78)], son=(1.22, .92), rr=(1.31, .99), Wb=.745, Wr=.585, cati=[(-.45, 1.355), (0, 1.385), (.5, 1.385), (1.0, 1.355)], bombe=.02, g=(.06, .88))),
 'minibus': dict(f=-2.72, a=2.80, W=.98, zb=[(-2.72, .30), (-2.2, .26), (2.3, .26), (2.8, .34)], zs=[(-2.72, .90), (-2.55, 1.00), (-2.2, 1.10), (-1.7, 1.13), (2.8, 1.13)],
   bombe=.05, cf=.60, nf=2.8, cr=.20, nr=4, yan=YAN_KUTU, on=ON, arka=ON_KOSE, yf=-1.86, yr=1.80, r=.345, kr=.40,
   cab=dict(ws=(-2.36, -1.68), bow=(.20, .14), wsn=(-2.12, -1.56), yan=[(-1.98, -1.42), (-1.16, -1.14), (-1.05, -1.04), (.02, .02), (.12, .12), (1.18, 1.18), (1.28, 1.28), (2.32, 2.30)], son=(2.66, 2.60), rr=(2.755, 2.68), Wb=.955, Wr=.83, cati=[(-1.7, 2.21), (-1.2, 2.27), (0, 2.29), (2.7, 2.27)], bombe=.06, g=(.05, .70))),
 'kamyonet': dict(f=-2.52, a=-.18, W=.93, zb=[(-2.52, .30), (-2.1, .26), (-.18, .26)], zs=[(-2.52, .86), (-2.35, .95), (-2.0, 1.04), (-1.5, 1.085), (-.18, 1.10)],
   bombe=.05, cf=.58, nf=2.8, cr=.08, nr=6, yan=YAN_KUTU, on=ON, arka=ON_KOSE, yf=-1.72, yr=1.55, r=.335, kr=.39, tek=True,
   cab=dict(ws=(-1.88, -1.16), bow=(.18, .12), wsn=(-1.68, -1.05), yan=[(-1.55, -.94), (-.50, -.46)], son=(-.27, -.31), rr=(-.22, -.27), Wb=.875, Wr=.70, cati=[(-1.2, 1.80), (-.8, 1.85), (-.25, 1.84)], bombe=.04, g=(.06, .84))),
 'cekici': dict(f=-3.10, a=-.72, W=.96, zb=[(-3.1, .32), (-2.7, .28), (-.72, .28)], zs=[(-3.1, .92), (-2.93, 1.02), (-2.6, 1.11), (-2.1, 1.155), (-.72, 1.17)],
   bombe=.05, cf=.50, nf=3.4, cr=.08, nr=6, yan=YAN_KUTU, on=ON_KOSE, arka=ON_KOSE, yf=-2.26, yr=1.55, r=.36, kr=.415, tek=True,
   cab=dict(ws=(-2.46, -1.80), bow=(.16, .10), wsn=(-2.28, -1.69), yan=[(-2.15, -1.58), (-1.06, -1.02)], son=(-.81, -.86), rr=(-.76, -.81), Wb=.905, Wr=.74, cati=[(-1.8, 1.89), (-1.4, 1.93), (-.8, 1.92)], bombe=.04, g=(.06, .84))),
}
def ara(P, y):
    """Noktalardan yumuşak (monoton kübik) ara değer."""
    if y <= P[0][0]: return P[0][1]
    if y >= P[-1][0]: return P[-1][1]
    n = len(P); d = [(P[i+1][1]-P[i][1])/(P[i+1][0]-P[i][0]) for i in range(n-1)]
    m = [d[0]]+[0 if d[i-1]*d[i] <= 0 else 2*d[i-1]*d[i]/(d[i-1]+d[i]) for i in range(1, n-1)]+[d[-1]]
    for i in range(n-1):
        if y <= P[i+1][0]:
            h = P[i+1][0]-P[i][0]; t = (y-P[i][0])/h
            return (2*t**3-3*t*t+1)*P[i][1]+(t**3-2*t*t+t)*h*m[i]+(3*t*t-2*t**3)*P[i+1][1]+(t**3-t*t)*h*m[i+1]

# ------------------------------------------------------------------ arc_boya yerleşimi: araç başına yan / üst / ön / arka izdüşümleri
def _boya_yerleri():
    Y = {}
    def blok(id, bx, by, w):
        s = SPEC[id]; L = s['a']-s['f']+.1; H = max(z for _, z in s['cab']['cati'])+.06; tam = w > 600
        o = min((w-8)/L, 200, 300/H if H < 1.6 else 420/H); hs = int(H*o)+2; st = min((700 if tam else 280)/L, 195/(s['W']+.03)); sk = min((150 if tam else 110)/(s['W']+.02), 198/H)
        y2 = by+hs+6; Y[id] = dict(yan=(bx+4, by+hs, o), ust=(bx+4, y2, st), on=(bx+w-2*int(sk*(s['W']+.02))-8, y2+200, sk), arka=(bx+w-int(sk*(s['W']+.02))-2, y2+200, sk)); return y2+202
    y = 2
    for i in ('araba_orhan', 'taksi', 'sedan_b', 'hatchback_a'): y = blok(i, 0, y, 1024)
    y = 2
    for i in ('eski_sedan', 'minibus'): y = blok(i, 1024, y, 1024)
    y2 = max(blok('kamyonet', 1024, y, 512), blok('cekici', 1536, y, 512)); return Y, y2
BOYA, BOYA_DUZ_Y = _boya_yerleri(); BOYA_PX = 2048
def boya_uv(id, yon, y, x, z):
    """Dünya noktasını araç boyası atlasına çevirir."""
    if id == 'duz':          # düz boyalı parçalar (kasa, motor, ayna): kutu izdüşümü
        a, b = {'yan': (y, z), 'ust': (y, x), 'on': (x, z), 'arka': (x, z)}[yon]; h = 2044-BOYA_DUZ_Y-8
        u = 1030+((a*150+500) % 1000); v = BOYA_DUZ_Y+4+h/2-max(-h/2+2, min(h/2-2, (b-(.6 if yon != 'ust' else 0))*150)); return u/2048, 1-v/2048
    x0, y0, s = BOYA[id][yon]; S = SPEC[id]
    if yon == 'yan': u, v = x0+(y-S['f']+.05)*s, y0-z*s
    elif yon == 'ust': u, v = x0+(y-S['f']+.05)*s, y0+abs(x)*s
    else: u, v = x0+abs(x)*s, y0-z*s
    return u/2048, 1-v/2048

# ------------------------------------------------------------------ arc_parca atlası: ad -> (x, y, g, y) piksel, 2048
def _parca():
    R = {}
    def sira(y, h, L):
        x = 2
        for ad, w in L: assert x+w <= 2047, (ad, x, w); R[ad] = (x, y, w, h); x += w+4
        return y+h+4
    y = sira(2, 334, [(j, 334) for j in ('jant_orhan', 'jant_spor', 'jant_kapak', 'jant_klasik', 'jant_kamyon', 'jant_motor')])
    y = sira(y, 180, [('far_orhan', 360), ('far_taksi', 320), ('far_sedan', 360), ('far_hatch', 320), ('far_eski', 300), ('far_kamyon', 300)])
    y = sira(y, 180, [('stop_orhan', 300), ('stop_taksi', 260), ('stop_sedan', 300), ('stop_hatch', 200), ('stop_eski', 260), ('stop_minibus', 120), ('stop_kamyon', 160), ('sis', 120), ('sinyal', 100), ('tepe', 120)])
    y = sira(y, 150, [('izgara_orhan', 380), ('izgara_taksi', 380), ('izgara_sedan', 380), ('izgara_hatch', 380), ('izgara_eski', 460)])
    y = sira(y, 150, [('izgara_kamyon', 460), ('alt_izgara', 380), ('taksi_lamba', 300), ('hat', 420), ('kagit', 240), ('ekran', 200)])
    y = sira(y, 74, [('plaka_orhan', 336), ('plaka_taksi', 336), ('plaka_sedan', 336), ('plaka_hatch', 336), ('plaka_eski', 336), ('plaka_minibus', 336)])
    y = sira(y, 74, [('plaka_kamyonet', 336), ('plaka_cekici', 336), ('plaka_motor', 200), ('yazi_nakliyat', 440), ('yazi_cekici', 340), ('yazi_taksi', 340)])
    y = sira(y, 256, [('deri', 256), ('kumas', 256), ('kumas_eski', 256), ('gosterge', 500), ('ceviz', 256), ('kasa', 500)])
    y = sira(y, 256, [('branda', 512), ('valiz', 256), ('valiz2', 256), ('ekose', 256), ('hali', 256), ('cuval', 256), ('paket', 226)])
    y = sira(y, 128, [('plastik', 124), ('lastik', 250), ('krom', 124), ('metal', 124), ('siyah', 60), ('ip', 60), ('ic', 124), ('nazar', 124), ('gri', 124), ('serit', 380), ('yan_serit', 380), ('mavi', 60)])
    y = sira(y, 2044-y-4, [('dorse', 1000), ('pas', 500), ('koli', 260), ('mont', 250)])
    return R
PARCA = _parca()
def parca_uv(ad, u, v):
    x, y, w, h = PARCA[ad]; p = 2; u = min(1, max(0, u)); v = min(1, max(0, v))
    return (x+p+u*(w-2*p))/2048, 1-(y+h-p-v*(h-2*p))/2048
CAM = {'on': (0, 0, 512, 170), 'yan': (0, 171, 512, 170), 'koyu': (0, 342, 512, 169)}     # arc_cam 512
def cam_uv(ad, u, v):
    x, y, w, h = CAM[ad]; return (x+3+u*(w-6))/512, 1-(y+h-3-v*(h-6))/512

# arc_vapur atlası 2048x1024: yan görünüş (y: -17.2..17.2, z: -.7..9.7, 59 px/m), ön/arka görünüş (|x|<=4.3) ve düz parçalar
VAP = {'on': (2, 622, 256, 398), 'arka': (262, 622, 256, 398), 'guverte': (522, 622, 400, 398), 'beyaz': (926, 622, 196, 398), 'baca': (1126, 622, 300, 398), 'ahsap': (1430, 622, 240, 196), 'filika': (1430, 822, 240, 198), 'ad': (1674, 622, 370, 90), 'hat': (1674, 716, 370, 70), 'simit': (1674, 790, 110, 110), 'bayrak': (1788, 790, 165, 110), 'koyu': (1957, 790, 87, 110), 'pas': (1674, 904, 370, 116)}
def vap_uv(ad, u, v):
    x, y, w, h = VAP[ad]; u = min(1, max(0, u)); v = min(1, max(0, v)); return (x+2+u*(w-4))/2048, 1-(y+h-2-v*(h-4))/1024
def vap_yan(y, z): return (1024+y*59)/2048, 1-(614-(z+.7)*59)/1024
def vap_uc(on, x, z): return vap_uv('on' if on else 'arka', abs(x)/4.3, (z+.7)/10.4)

# ================================================================== çizim (yalnız sistem python'u)
def kapi_cizgileri(id):
    """Yan görünüşte panel aralıkları (y,z) çoklu çizgileri."""
    S = SPEC[id]; c = S['cab']; Y = c['yan']; cz = lambda y: ara(c['cati'], y)-.045; zs = lambda y: ara(S['zs'], y); al = ara(S['zb'], 0)+.10; L = []
    if id == 'minibus':
        L.append([(Y[0][0]-.10, zs(-2)), (Y[0][0]-.02, .62), (Y[0][0]+.18, .50), (Y[0][0]+.62, .42), (Y[1][0]+.05, .42), (Y[1][0]+.05, zs(0)), (Y[1][1]+.05, 2.16), (Y[0][1]-.05, 2.16)])
        L.append([(Y[3][0]+.05, 2.16), (Y[3][0]+.05, .42), (Y[1][0]+.05, .42)]); L.append([(Y[1][0]+.05, 2.16), (Y[3][0]+.05, 2.16)]); L.append([(Y[3][0]+.05, .78), (2.70, .78)]); L.append([(Y[5][0]+.05, .36), (Y[5][0]+.05, 1.12)]); return L
    x0 = Y[0][0]-.07; b = (Y[1][0]+(Y[2][0] if len(Y) > 2 else Y[1][0]+.06))/2; bt = (Y[1][1]+(Y[2][1] if len(Y) > 2 else Y[1][1]+.06))/2
    L.append(([(Y[0][1]-.04, cz(Y[0][1])-.03), (x0+.02, zs(x0)+.02), (x0-.02, zs(x0)-.12), (x0-.01, al+.10), (x0+.05, al), (b, al)] if not S.get('tek') else [(Y[0][1]-.04, cz(Y[0][1])-.03), (x0+.02, zs(x0)+.02), (x0+.0, .90), (x0+.12, .80), (S['yf']+S['kr']+.06, .52), (S['yf']+S['kr']+.09, al), (b, al)])+[(b, zs(b)), (bt, cz(bt)), (Y[0][1]+.02, cz(Y[0][1])), (Y[0][1]-.04, cz(Y[0][1])-.03)])
    if len(Y) > 2:
        e = Y[3][0]+.05; et = Y[3][1]+.045; kr = S['kr']+.05; yr = S['yr']; r = S['r']
        yay = [(yr-kr*math.cos(math.radians(q)), r+kr*math.sin(math.radians(q))) for q in range(0, 71, 10)]; yay = [p for p in yay if p[0] < e and p[1] > al]
        L.append([(b, al), (yr-kr-.01, al)]+yay+[(e, max(yay[-1][1]+.12, .74)), (e, zs(e)), (et, cz(et)), (bt, cz(bt))])
        L.append([(yr+.18, zs(yr)-.10), (yr+.34, zs(yr)-.10), (yr+.34, zs(yr)-.25), (yr+.18, zs(yr)-.25), (yr+.18, zs(yr)-.10)])      # depo kapağı
        L.append([(yr+S['kr'], .52), (S['a']-.02, .52)])
    L.append([(S['yf']-S['kr'], .50), (S['f']+.3, .50), (S['f'], .50)]); L.append([(S['f']+.42, zs(S['f']+.42)-.03), (x0-.05, zs(x0)-.035)])
    return L
def yumusat(L, r=.07):
    """Çoklu çizginin köşelerini yuvarlar."""
    K = [L[0]]
    for a, b, c in zip(L, L[1:], L[2:]):
        u, v = math.dist(a, b), math.dist(b, c)
        if min(u, v) < .02: K.append(b); continue
        p = [b[i]+(a[i]-b[i])*min(r, u*.45)/u for i in (0, 1)]; q = [b[i]+(c[i]-b[i])*min(r, v*.45)/v for i in (0, 1)]; K += [tuple((1-t)**2*p[i]+2*t*(1-t)*b[i]+t*t*q[i] for i in (0, 1)) for t in (0, .25, .5, .75, 1)]
    return K+[L[-1]]
def kapi_kollari(id):
    c = SPEC[id]['cab']['yan']; z = ara(SPEC[id]['zs'], 0)-.115
    if id == 'minibus': return [(c[1][0]-.10, .98), (c[1][0]+.22, .98)]
    return [(c[1][0]-.07, z)]+([(c[3][0]-.05, z+.012)] if len(c) > 2 else [])

def ciz():
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
    from scipy.ndimage import gaussian_filter
    os.makedirs(DOKU, exist_ok=True); rs = np.random.RandomState(7)
    def gurultu(h, w, olcek, tek=False):
        """0-1 arası çok katmanlı benek."""
        t = np.zeros((h, w)); g = 1; top = 0
        for o in ((olcek,) if tek else (olcek, olcek/2.3, olcek/5)):
            a = rs.rand(int(h/o)+3, int(w/o)+3); im = Image.fromarray((a*255).astype('uint8')).resize((int((a.shape[1])*o), int((a.shape[0])*o)), Image.BICUBIC); t += g*np.asarray(im)[:h, :w]/255.; top += g; g *= .5
        t /= top; return np.clip((t-t.min())/(t.max()-t.min()+1e-6), 0, 1)
    def yazitipi(b, kalin=True): return ImageFont.truetype(os.path.join(KOK, 'Assets/Resources/Arayuz', 'YaziKalin.ttf') if kalin == 2 else '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', b)
    def yaz(im, metin, kutu, renk, tip=True, dar=1.0):
        """Metni kutuya sığdırıp ortalar."""
        x, y, w, h = kutu; f = yazitipi(200, tip); b = f.getbbox(metin); t = Image.new('L', (b[2]-b[0]+8, b[3]-b[1]+8), 0); ImageDraw.Draw(t).text((4-b[0], 4-b[1]), metin, font=f, fill=255)
        k = min(w/(t.width*dar), h/t.height); t = t.resize((max(1, int(t.width*k*dar)), max(1, int(t.height*k))), Image.LANCZOS); im.paste(Image.new('RGB', t.size, renk), (int(x+(w-t.width)/2), int(y+(h-t.height)/2)), t)

    # ---------------------------------------------------------------- arc_boya
    K = 2; N = 2048; cizgi = Image.new('L', (N*K, N*K), 0); isil = Image.new('L', (N*K, N*K), 0); siyah = Image.new('L', (N*K, N*K), 0); dc, di, ds = ImageDraw.Draw(cizgi), ImageDraw.Draw(isil), ImageDraw.Draw(siyah)
    kir = np.zeros((N, N)); golge = np.zeros((N, N)); kirg = gurultu(N, N, 60); akinti = gaussian_filter(rs.rand(N, N), (28, .8)); akinti = (akinti-akinti.min())/np.ptp(akinti)
    def P(id, yon, L): 
        return [((lambda q: (q[0]*N*K, (1-q[1])*N*K))(boya_uv(id, yon, y, x, z))) for y, x, z in L]
    def cz(p, w=3.0):
        dc.line(p, fill=255, width=int(w), joint='curve'); di.line([(x+2.6, y+3.0) for x, y in p], fill=255, width=2)
    for id, S in SPEC.items():
        x0, y0, s = BOYA[id]['yan']; Ls = S['a']-S['f']
        for L in kapi_cizgileri(id): cz(P(id, 'yan', [(y, 0, z) for y, z in yumusat(L)]))
        for y, z in kapi_kollari(id): p = P(id, 'yan', [(y-.09, 0, z+.028), (y+.09, 0, z-.03)]); ds.ellipse(p[0]+p[1], fill=90)
        yy, xx = np.mgrid[0:N, 0:N]; X = (xx-x0)/s+S['f']-.05; Z = (y0-yy)/s; H = max(z for _, z in S['cab']['cati'])+.06; m = (xx >= x0-4) & (xx < x0+(Ls+.1)*s+2) & (yy <= y0+2) & (yy > y0-H*s-2)
        k = np.clip((.52-Z)/.34, 0, 1)**1.5*(.45+.55*kirg)*.62     # marşpiyel tozu
        for w in ((S['yf'],) if S.get('tek') else (S['yf'], S['yr'])):
            d = np.hypot(X-w, Z-S['r']); k = np.maximum(k, np.clip(1-(d-S['kr'])/.16, 0, 1)**2*(.25+.4*kirg)); ark = np.clip(1-np.abs(X-w-S['kr']-.15)/.32, 0, 1)*np.clip((.62-Z)/.3, 0, 1); k = np.maximum(k, ark*.55*kirg)
        ak = np.clip((akinti-.55)*3, 0, 1)*np.clip((ara(S['zs'], 0)-Z)/.4, 0, 1)*np.clip((Z-.3)/.3, 0, 1)*.10; kir[m] = np.maximum(k, ak)[m]
        golge[m] = (np.clip((.36-Z)/.20, 0, 1)*.30)[m]
        # üst
        x1, y1, st = BOYA[id]['ust']; zc = lambda y: 0
        c = S['cab']; f, a, W = S['f'], S['a'], S['W']; ka = c['ws'][0]
        cz(P(id, 'ust', [(y, x, 0) for y, x in yumusat([(f+.10, 0), (f+.12, W*.45), (f+.24, W*.70), (f+.6, W*.80), (ka+.10, W*.86)], .18)]), 2)
        cz(P(id, 'ust', [(f+.5, W*.40, 0), (ka-.05, W*.55, 0)]), 1) if id not in ('eski_sedan',) else [cz(P(id, 'ust', [(f+.2, W*.42, 0), (ka-.05, W*.42, 0)]), 1)]
        cz(P(id, 'ust', [(c['wsn'][1]+.05, c['Wr']*.88, 0), (c['son'][1]-.05, c['Wr']*.88, 0)]), 3)
        if id in ('taksi', 'sedan_b', 'eski_sedan'): cz(P(id, 'ust', [(c['rr'][0]+.10, 0, 0), (c['rr'][0]+.10, W*.78, 0), (a-.12, W*.80, 0)]))
        m = (xx >= x1-4) & (xx < x1+(Ls+.1)*st+2) & (yy >= y1-3) & (yy < y1+(W+.03)*st+3); kir[m] = (.10+.16*kirg)[m]*.8
        # ön / arka
        for yon in ('on', 'arka'):
            x2, y2, sk = BOYA[id][yon]; m = (xx >= x2-3) & (xx < x2+(W+.02)*sk+3) & (yy <= y2) & (yy > y2-199); Z2 = (y2-yy)/sk
            kir[m] = (np.clip((.60-Z2)/.45, 0, 1)*(.35+.45*kirg)*.55+.05*kirg)[m]
            z1 = ara(S['zs'], f if yon == 'on' else a); zb = ara(S['zb'], f if yon == 'on' else a); zt = zb+(z1-zb)*(.54 if yon == 'on' else .535)
            if id not in ('eski_sedan',): cz(P(id, yon, [(0, 0, zt), (0, W, zt)]), 2)
            if yon == 'arka' and not S.get('tek'):
                kx = W*.80; cz(P(id, yon, [(0, kx-.02, zt), (0, kx, zt+.04), (0, kx-.02, z1+(.0 if id in ('taksi', 'sedan_b', 'eski_sedan') else .5))]), 2)
                if id == 'minibus': cz(P(id, yon, [(0, .012, zt), (0, .012, 2.2)]), 3)
    A = lambda im: np.asarray(im.resize((N, N), Image.LANCZOS))/255.
    c_, i_, s_ = A(cizgi), A(isil), A(siyah); ben = gurultu(N, N, 9)
    t = .86+.025*(kirg-.5)+.02*(ben-.5); t = np.repeat(t[..., None], 3, 2)
    t = t*(1-golge[..., None]*.8); kr = np.array([.52, .45, .36]); q = np.clip(kir, 0, .8)[..., None]; t = t*(1-q)+t*kr*q*1.0
    cy = gaussian_filter(c_, 2.2); t *= (1-np.clip(cy*1.1, 0, .30))[..., None]; t = t*(1-i_*.0)[..., None]+(i_*.16)[..., None]; t *= (1-np.clip(c_*1.05, 0, .93))[..., None]; t *= (1-s_*.6)[..., None]
    # taş izi ve kılcal çizik
    ch = (rs.rand(N, N) > .9999).astype(float); ch = gaussian_filter(ch, .7)*3; t *= (1-np.clip(ch, 0, .35))[..., None]
    bo = Image.fromarray((np.clip(t, 0, 1)*255).astype('uint8'))
    # taksi damalı kuşağı (köşe rengi sarı: beyaz kareler sarı görünür)
    d = ImageDraw.Draw(bo); x0, y0, s = BOYA['taksi']['yan']; S = SPEC['taksi']; kb = .072
    zz = lambda y: ara(S['zs'], y)-.27
    y = -1.02
    while y < 1.12:
        for j in range(2):
            k0 = y+(j % 2)*kb; z = zz(y)+j*kb; p = [(x0+(yy_-S['f']+.05)*s, y0-(z+dz)*s) for yy_, dz in ((k0, 0), (k0+kb, 0), (k0+kb, kb), (k0, kb))]; d.polygon(p, fill=(24, 23, 22))
        y += 2*kb
    bo.save(os.path.join(DOKU, 'arc_boya.png'), optimize=True)

    # ---------------------------------------------------------------- arc_parca
    pa = Image.new('RGB', (N, N), (40, 40, 42)); isi = Image.new('RGB', (N, N), (0, 0, 0))
    def koy(ad, im, isima=None):
        x, y, w, h = PARCA[ad]; g = im.convert('RGB').resize((w, h), Image.LANCZOS); pa.paste(g.resize((w+4, h+4)), (x-2, y-2)); pa.paste(g, (x, y))
        if isima is not None: isi.paste(isima.convert('RGB').resize((w, h), Image.LANCZOS), (x, y))
    def tuval(w, h, renk): return Image.new('RGB', (w, h), renk)
    def doku_ph(ad, w, h, olc=1.0, renk=None, k=1.0):
        p = os.path.join(PH, ad+'.jpg'); im = Image.open(p).convert('RGB'); im = im.crop((0, 0, int(1024*olc), int(1024*olc*h/w))) if h <= w else im.crop((0, 0, int(1024*olc*w/h), int(1024*olc))); a = np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float)/255
        if renk is not None: g = a.mean(2, keepdims=True); g = g/g.mean(); a = np.clip(np.array(renk)/255*(1+(g-1)*k), 0, 1)
        return Image.fromarray((a*255).astype('uint8'))
    def lekeli(w, h, renk, g=.12, o=24): a = np.array(renk)/255*(1+g*(gurultu(h, w, o)-.5)[..., None]*2); a *= 1+.05*(rs.rand(h, w)-.5)[..., None]; return Image.fromarray((np.clip(a, 0, 1)*255).astype('uint8'))
    for j in ('orhan', 'spor', 'kapak', 'klasik', 'kamyon', 'motor'):
        p = os.path.join(ARA, 'jant_'+j+'.png'); im = Image.open(p).convert('RGB') if os.path.exists(p) else tuval(334, 334, (120, 120, 124)); a = np.asarray(im.resize((334, 334), Image.LANCZOS)).astype(float); g_ = a.mean(2, keepdims=True); a = g_*.88+a*.12; a = np.clip(((a/255)**1.25)*255*1.02, 0, 255); k = gurultu(334, 334, 40); yy, xx = np.mgrid[0:334, 0:334]; r = np.hypot(xx-167, yy-167)/167
        q = (np.clip((r-.35)*1.2, 0, .8)*(.25+.5*k)*.6)[..., None]; a = a*(1-q)+np.array([118, 104, 86])*q*(.55+.45*a/180); koy('jant_'+j, Image.fromarray(np.clip(a, 0, 255).astype('uint8')))
    # -- lambalar: karanlık yuva + yuvarlak reflektörler + cam çizgileri
    def far(w, h, toplar, sinyal=None, yuva=(150, 154, 160), kose=.3, cizgili=False, krom=False):
        S_ = 3; im = tuval(w*S_, h*S_, (14, 14, 16)); d = ImageDraw.Draw(im); e = tuval(w*S_, h*S_, (0, 0, 0)); de = ImageDraw.Draw(e); pay = int(h*S_*.05); R = int(h*S_*kose)
        if krom: d.rounded_rectangle((0, 0, w*S_-1, h*S_-1), R, fill=(205, 208, 212)); pay = int(h*S_*.09)
        d.rounded_rectangle((pay, pay, w*S_-pay, h*S_-pay), R, fill=yuva)
        a = np.asarray(im).astype(float); yy, xx = np.mgrid[0:h*S_, 0:w*S_]; a *= (.72+.45*(1-yy/(h*S_)))[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype('uint8')); d = ImageDraw.Draw(im)
        if sinyal: x0, x1 = sinyal; d.rounded_rectangle((x0*w*S_, pay*1.6, x1*w*S_, h*S_-pay*1.6), R*.7, fill=(226, 128, 30)); [d.line((x, pay*2, x, h*S_-pay*2), fill=(190, 98, 18), width=3) for x in range(int(x0*w*S_), int(x1*w*S_), 14)]
        for cx, cy, r in toplar:
            cx, cy, r = cx*w*S_, cy*h*S_, r*h*S_
            for k, c in ((1.0, (62, 64, 68)), (.93, (182, 187, 194)), (.80, (112, 118, 126)), (.66, (188, 194, 202)), (.42, (84, 89, 96)), (.34, (238, 238, 230)), (.18, (255, 252, 236))): d.ellipse((cx-r*k, cy-r*k, cx+r*k, cy+r*k), fill=c)
            d.pieslice((cx-r*.9, cy-r*.9, cx+r*.9, cy+r*.9), 200, 250, fill=(245, 248, 250)); d.ellipse((cx-r*.34, cy-r*.34, cx+r*.34, cy+r*.34), fill=(252, 250, 240)); de.ellipse((cx-r*.9, cy-r*.9, cx+r*.9, cy+r*.9), fill=(120, 110, 86)); de.ellipse((cx-r*.5, cy-r*.5, cx+r*.5, cy+r*.5), fill=(255, 244, 214))
        if cizgili: [d.line((x, pay*1.5, x, h*S_-pay*1.5), fill=(176, 182, 188), width=2) for x in range(pay*2, int((sinyal[0] if sinyal and sinyal[0] > .5 else 1)*w*S_)-pay, 16)]
        g = Image.new('L', im.size, 0); ImageDraw.Draw(g).polygon([(w*S_*.05, h*S_*.12), (w*S_*.8, h*S_*.12), (w*S_*.6, h*S_*.3), (w*S_*.05, h*S_*.42)], fill=60); im.paste(Image.new('RGB', im.size, (255, 255, 255)), (0, 0), g.filter(ImageFilter.GaussianBlur(6)))
        return im.filter(ImageFilter.GaussianBlur(1)), e.filter(ImageFilter.GaussianBlur(5))
    koy('far_orhan', *far(360, 180, [(.27, .52, .40), (.60, .55, .33)], (.80, .97), kose=.42)); koy('far_taksi', *far(320, 180, [(.30, .52, .36), (.62, .55, .28)], (.80, .97), kose=.3))
    koy('far_sedan', *far(360, 180, [(.25, .55, .32), (.52, .52, .32)], (.75, .97), yuva=(90, 94, 100), kose=.28)); koy('far_hatch', *far(320, 180, [(.38, .54, .40)], (.72, .96), yuva=(120, 124, 130), kose=.4))
    koy('far_eski', *far(300, 180, [(.38, .5, .36)], (.78, 1.0), yuva=(196, 200, 204), kose=.06, cizgili=True, krom=True)); koy('far_kamyon', *far(300, 180, [(.38, .5, .40)], (.77, .97), yuva=(170, 174, 180), kose=.12, cizgili=True))
    def stop(w, h, bol, kose=.15, dikey=False, krom=False):
        """bol: (oran, renk, isima)"""
        S_ = 3; W_, H_ = w*S_, h*S_; im = tuval(W_, H_, (200, 202, 206) if krom else (64, 8, 10)); d = ImageDraw.Draw(im); e = tuval(W_, H_, (0, 0, 0)); de = ImageDraw.Draw(e); p = int(min(W_, H_)*.045); x = p; top = (H_ if dikey else W_)-2*p
        for o, r, is_ in bol:
            b = o*top; k = (p, x, W_-p, x+b-4) if dikey else (x, p, x+b-4, H_-p); d.rounded_rectangle(k, min(W_, H_)*kose, fill=r); de.rounded_rectangle(k, min(W_, H_)*kose, fill=is_); x += b
        a = np.asarray(im).astype(float); yy, xx = np.mgrid[0:H_, 0:W_]; a *= (1+.10*np.sin(xx*.42)*np.sin(yy*.42)+.22*np.cos((yy/H_-.25)*3))[..., None]; a = np.clip(a, 0, 255); im = Image.fromarray(a.astype('uint8')); g = Image.new('L', im.size, 0); ImageDraw.Draw(g).rounded_rectangle((p*2, p*2, W_-p*2, H_*.26), p, fill=70); im.paste(Image.new('RGB', im.size, (255, 235, 230)), (0, 0), g.filter(ImageFilter.GaussianBlur(8))); return im, e.filter(ImageFilter.GaussianBlur(4))
    KR, SI, BE = (168, 14, 18), (224, 118, 24), (226, 224, 220); kI, sI, bI = (150, 8, 6), (0, 0, 0), (0, 0, 0)
    koy('stop_orhan', *stop(300, 180, [(.34, (150, 10, 14), kI), (.30, (224, 214, 210), bI), (.36, KR, kI)], .2)); koy('stop_taksi', *stop(260, 180, [(.30, BE, bI), (.30, SI, sI), (.40, KR, kI)], .2)); koy('stop_sedan', *stop(300, 180, [(.38, KR, kI), (.24, BE, bI), (.38, KR, kI)], .28))
    koy('stop_hatch', *stop(200, 180, [(.52, KR, kI), (.24, SI, sI), (.24, BE, bI)], .22, True)); koy('stop_eski', *stop(300, 180, [(.24, BE, bI), (.42, KR, kI), (.34, SI, sI)], .02, krom=True)); koy('stop_minibus', *stop(120, 180, [(.44, KR, kI), (.30, SI, sI), (.26, BE, bI)], .15, True)); koy('stop_kamyon', *stop(200, 180, [(.4, KR, kI), (.32, SI, sI), (.28, BE, bI)], .06))
    koy('sis', *far(120, 180, [(.5, .5, .30)], kose=.2, yuva=(30, 30, 32))); koy('sinyal', *stop(100, 180, [(1, SI, sI)], .1)); koy('tepe', *stop(120, 180, [(1, (240, 126, 16), (255, 130, 10))], .04))
    # -- ızgaralar
    def izgara(w, h, yatay, dikey, cer=True, yay=0, siyah_=(16, 16, 18), cita=(190, 194, 200), kal=.12):
        S_ = 3; W_, H_ = w*S_, h*S_; im = tuval(W_, H_, siyah_); d = ImageDraw.Draw(im); p = H_*.07 if cer else 0
        for i in range(dikey): x = p+(W_-2*p)*(i+.5)/dikey; d.rectangle((x-2, 0, x+2, H_), fill=(40, 40, 43))
        for i in range(yatay):
            y = p+(H_-2*p)*(i+1)/(yatay+1); k = H_*kal/2; d.rectangle((p, y-k, W_-p, y+k), fill=tuple(int(c*.62) for c in cita)); d.rectangle((p, y-k, W_-p, y-k*.1), fill=cita); d.line((p, y+k, W_-p, y+k), fill=(6, 6, 6), width=5)
        if cer: d.rounded_rectangle((0, 0, W_-1, H_-1), H_*.12, outline=(212, 215, 220), width=int(p)); d.line((p, p*.35, W_-p, p*.35), fill=(250, 250, 250), width=5); d.rounded_rectangle((p, p, W_-p, H_-p), H_*.08, outline=(70, 72, 76), width=4)
        return im
    koy('izgara_orhan', izgara(380, 150, 4, 3)); koy('izgara_taksi', izgara(380, 150, 3, 26, cita=(70, 72, 76))); koy('izgara_sedan', izgara(380, 150, 2, 0, cita=(150, 154, 160), kal=.10)); koy('izgara_hatch', izgara(380, 150, 5, 16, cer=False, cita=(52, 53, 56), kal=.07)); koy('izgara_eski', izgara(460, 150, 7, 9, cita=(168, 170, 172), kal=.05)); koy('izgara_kamyon', izgara(460, 150, 3, 20, cer=False, cita=(66, 67, 70), kal=.10)); koy('alt_izgara', izgara(380, 150, 4, 24, cer=False, siyah_=(10, 10, 11), cita=(38, 38, 41), kal=.08))
    # -- plakalar
    def plaka(metin, ulke, w=336, kare=False):
        S_ = 3; W_, H_ = w*S_, 74*S_; im = tuval(W_, H_, (24, 24, 26)); d = ImageDraw.Draw(im); d.rounded_rectangle((5, 5, W_-6, H_-6), 16, fill=(238, 238, 234)); d.rounded_rectangle((12, 12, W_-13, H_-13), 12, outline=(20, 20, 22), width=5); mb = int(W_*(.10 if not kare else .15)); d.rectangle((14, 14, mb, H_-15), fill=(20, 60, 150))
        if ulke == 'D':
            for i in range(12): a = i*math.pi/6; cx, cy = (14+mb)/2, H_*.33; q = (mb-14)*.32; d.ellipse((cx+q*math.cos(a)-4, cy+q*math.sin(a)-4, cx+q*math.cos(a)+4, cy+q*math.sin(a)+4), fill=(250, 214, 40))
            yaz(im, 'D', (20, H_*.60, mb-26, H_*.27), (255, 255, 255)); a, b = metin.split('-'); yaz(im, a, (mb+16, H_*.17, W_*.20, H_*.66), (16, 16, 18), dar=.86)
            cx = mb+16+W_*.255; d.ellipse((cx-26, H_*.20, cx+26, H_*.20+52), fill=(214, 120, 30)); d.ellipse((cx-22, H_*.52, cx+22, H_*.52+44), fill=(140, 150, 160)); d.ellipse((cx-12, H_*.20+14, cx+12, H_*.20+38), fill=(238, 238, 234)); yaz(im, b, (cx+34, H_*.17, W_-cx-34-28, H_*.66), (16, 16, 18), dar=.86)
        else: yaz(im, 'TR', (18, H_*.58, mb-24, H_*.26), (255, 255, 255)); yaz(im, metin, (mb+14, H_*.17, W_-mb-40, H_*.66), (16, 16, 18), dar=.86)
        return Image.blend(im, lekeli(W_, H_, (150, 140, 120), .3, 90), .10)
    for ad, m, u in (('orhan', 'DU-OD 1978', 'D'), ('taksi', '34 TBF 58', 0), ('sedan', '34 FN 2946', 0), ('hatch', '34 BLT 73', 0), ('eski', '34 HV 619', 0), ('minibus', '34 M 0948', 0), ('kamyonet', '34 NK 4107', 0), ('cekici', '34 CK 1553', 0)): koy('plaka_'+ad, plaka(m, u))
    koy('plaka_motor', plaka('34 KR 525', 0, 200, True))
    # -- yazılı parçalar
    im = lekeli(900, 450, (246, 206, 40), .03); d = ImageDraw.Draw(im); yaz(im, 'TAKSİ', (60, 60, 780, 290), (18, 18, 20)); [d.rectangle((i*50, 385+(i % 2)*32, i*50+50, 417+(i % 2)*32), fill=(18, 18, 20)) for i in range(18)]; e = tuval(900, 450, (200, 150, 20)); yaz(e, 'TAKSİ', (60, 60, 780, 290), (10, 6, 0)); koy('taksi_lamba', im, e)
    im = tuval(1260, 450, (18, 20, 26)); e = tuval(1260, 450, (0, 0, 0)); [yaz(q, m, k, r) for q in (im, e) for m, k, r in (('FISTIKLI', (50, 40, 1160, 200), (255, 176, 46)), ('MEYDAN - İSKELE', (50, 262, 1160, 140), (255, 176, 46)))]; koy('hat', im, e)
    im = lekeli(480, 300, (236, 232, 220), .06); d = ImageDraw.Draw(im); [d.line((40, 90+i*34, 440-(i*53 % 130), 90+i*34), fill=(90, 90, 100), width=7) for i in range(5)]; d.rectangle((40, 26, 300, 60), fill=(170, 40, 34)); koy('kagit', im)
    im = tuval(600, 450, (12, 16, 22)); d = ImageDraw.Draw(im); [d.line(p, fill=c, width=w) for p, c, w in (([(0, 330), (260, 250), (600, 300)], (90, 110, 120), 30), ([(180, 450), (260, 250), (330, 0)], (70, 150, 220), 34), ([(330, 0), (420, 260), (600, 200)], (90, 110, 120), 18))]; d.polygon([(250, 210), (225, 275), (275, 275)], fill=(250, 250, 250)); koy('ekran', im, im)
    # yazı şeritleri (kamyonet branda önü, çekici kapısı, taksi kapısı)
    im = lekeli(1320, 222, (38, 74, 120), .10); yaz(im, 'EVDEN EVE NAKLİYAT', (40, 36, 1240, 150), (240, 236, 222), dar=.8); koy('yazi_nakliyat', im)
    im = lekeli(1020, 222, (226, 104, 28), .08); yaz(im, 'YOL YARDIM', (40, 30, 940, 162), (250, 246, 236)); koy('yazi_cekici', im)
    im = lekeli(1020, 222, (240, 190, 26), .06); yaz(im, '34 TBF 58', (90, 34, 840, 154), (22, 22, 24)); koy('yazi_taksi', im)
    # -- iç mekân
    def dikis(im, dikey, renk, w=5):
        d = ImageDraw.Draw(im)
        for x in dikey: d.line((x*im.width, 0, x*im.width, im.height), fill=tuple(int(c*.35) for c in renk), width=w); d.line((x*im.width+w, 0, x*im.width+w, im.height), fill=tuple(min(255, int(c*1.35)) for c in renk), width=max(1, w//2))
        return im
    im = np.asarray(doku_ph('brown_leather', 512, 512, .8, (168, 136, 100), .9)).astype(float); t = (np.arange(512) % 64)/64; ka = np.clip(np.minimum(np.arange(512)-100, 412-np.arange(512))/10, 0, 1); im *= (1-ka[None, :]*(.30*(1-np.sin(np.pi*t)**.45))[:, None])[..., None]      # orta bölüm yumuşak yatay kabartma
    koy('deri', dikis(Image.fromarray(np.clip(im, 0, 255).astype('uint8')), (.19, .81), (120, 96, 70), 3)); koy('kumas', dikis(doku_ph('denim_fabric', 512, 512, .5, (62, 66, 74), .8), (.2, .8), (62, 66, 74)))
    im = np.asarray(doku_ph('poly_wool_herringbone', 512, 512, .6, (120, 78, 58), 1)).copy(); koy('kumas_eski', Image.fromarray(im))
    G = tuval(1500, 768, (38, 37, 38)); G.paste(doku_ph('fabric_leather_01', 1500, 768, .7, (44, 42, 42), .7)); d = ImageDraw.Draw(G); G.paste(doku_ph('european_walnut_veneer_04', 1500, 90, 1, (112, 66, 36), 2.2), (0, 420)); d.line((0, 418, 1500, 418), fill=(190, 190, 192), width=5); d.line((0, 511, 1500, 511), fill=(20, 18, 16), width=6)
    for cx in (60, 1440, 640, 860): d.rounded_rectangle((cx-46, 300, cx+46, 380), 14, fill=(12, 12, 13), outline=(120, 122, 126), width=4); [d.line((cx-40, 316+i*16, cx+40, 316+i*16), fill=(56, 56, 60), width=5) for i in range(4)]
    d.rounded_rectangle((180, 120, 560, 370), 60, fill=(8, 8, 9))
    for cx, r in ((280, 78), (455, 78), (368, 40)):
        d.ellipse((cx-r, 250-r, cx+r, 250+r), fill=(16, 16, 18), outline=(150, 152, 156), width=4)
        for k in range(11): a = math.radians(140+k*26); d.line((cx+r*.74*math.cos(a), 250+r*.74*math.sin(a), cx+r*.92*math.cos(a), 250+r*.92*math.sin(a)), fill=(236, 236, 230), width=4)
        a = math.radians(190); d.line((cx, 250, cx+r*.8*math.cos(a), 250+r*.8*math.sin(a)), fill=(230, 60, 30), width=5)
    d.rounded_rectangle((660, 540, 840, 640), 8, fill=(14, 16, 18), outline=(96, 98, 100), width=4); d.text((684, 566), 'KANAL 98.6', font=yazitipi(22), fill=(255, 150, 40)); [d.ellipse((676+i*52, 664, 712+i*52, 700), fill=(24, 24, 26), outline=(130, 132, 134), width=4) for i in range(4)]; d.rounded_rectangle((980, 540, 1400, 720), 18, outline=(18, 17, 17), width=7); d.rounded_rectangle((1150, 556, 1230, 576), 6, fill=(120, 122, 126)); koy('gosterge', G)
    koy('ceviz', doku_ph('european_walnut_veneer_04', 512, 512, .6, (112, 66, 36), 2.2)); koy('kasa', doku_ph('weathered_planks' if os.path.exists(PH+'/weathered_planks.jpg') else 'weathered_brown_planks', 1000, 512, 1, (176, 156, 128), 1.1))
    # -- tavan yükü: branda (yeşil-mavi çizgili naylon), valizler, kareli göçmen çantası, halı, çuval
    w, h = 1024, 512; a = np.zeros((h, w, 3)); a[:] = np.array((40, 82, 128))/255; yy, xx = np.mgrid[0:h, 0:w]; se = ((xx//64) % 4 == 0); a[se] = np.array((52, 104, 150))/255; a *= (1+.10*((xx % 6) < 2)*1.0-.06*((yy % 6) < 2))[..., None]; kr_ = np.abs(gurultu(h, w, 70)-.5); a *= (.80+.7*np.clip(kr_*2.2, 0, .4))[..., None]; a = a*(1-.14*gurultu(h, w, 120)[..., None])+.14*gurultu(h, w, 120)[..., None]*np.array([.62, .55, .44]); im = Image.fromarray((np.clip(a, 0, 1)*255).astype('uint8')); koy('branda', im)
    def valiz(renk, serit): 
        im = doku_ph('fabric_leather_01', 512, 512, .5, renk, .9); d = ImageDraw.Draw(im); d.rounded_rectangle((14, 14, 498, 498), 40, outline=tuple(int(c*.45) for c in renk), width=12)
        for x in (130, 382): d.rectangle((x-22, 0, x+22, 512), fill=serit); d.line((x-20, 0, x-20, 512), fill=(20, 14, 8), width=3); d.line((x+20, 0, x+20, 512), fill=(20, 14, 8), width=3); d.rounded_rectangle((x-32, 228, x+32, 288), 8, fill=(196, 160, 84), outline=(90, 68, 26), width=5); d.rectangle((x-14, 244, x+14, 272), fill=serit)
        [d.pieslice(k, *q, fill=tuple(int(c*.6) for c in serit)) for k, q in (((-70, -70, 70, 70), (0, 90)), ((442, -70, 582, 70), (90, 180)), ((-70, 442, 70, 582), (270, 360)), ((442, 442, 582, 582), (180, 270)))]
        return Image.blend(im, lekeli(512, 512, (90, 78, 60), .5, 60), .16)
    koy('valiz', valiz((128, 74, 40), (70, 38, 20))); koy('valiz2', valiz((112, 34, 34), (46, 30, 24)))
    a = np.ones((512, 512, 3))*.90; yy, xx = np.mgrid[0:512, 0:512]
    for q in (xx, yy): m = (q % 128) < 46; a[m] *= np.array([.45, .55, .86]); m = ((q+44) % 128) < 14; a[m] *= np.array([.86, .32, .34])
    a *= (.92+.08*(((xx//4)+(yy//4)) % 2))[..., None]*(.78+.35*gurultu(512, 512, 90))[..., None]; koy('ekose', Image.fromarray((np.clip(a, 0, 1)*255).astype('uint8')))
    im = lekeli(512, 512, (128, 26, 30), .14, 8); d = ImageDraw.Draw(im)
    for i in range(4): q = 22+i*20; d.rectangle((q, q, 512-q, 512-q), outline=((226, 202, 156), (28, 40, 72), (190, 130, 50), (226, 202, 156))[i], width=7)
    for i in range(3):
        for j in range(3): cx, cy = 156+i*100, 156+j*100; d.polygon([(cx, cy-40), (cx+34, cy), (cx, cy+40), (cx-34, cy)], fill=(28, 40, 72), outline=(226, 202, 156)); d.ellipse((cx-13, cy-13, cx+13, cy+13), fill=(200, 140, 52))
    koy('hali', im); koy('cuval', doku_ph('hessian_230', 512, 512, .5, (190, 160, 112), 1.2))
    im = lekeli(460, 512, (214, 92, 26), .07); d = ImageDraw.Draw(im); d.rectangle((0, 0, 460, 60), fill=(34, 33, 34)); d.rectangle((14, 74, 446, 498), outline=(150, 58, 12), width=6); yaz(im, 'SICAK', (60, 130, 340, 90), (250, 244, 230)); yaz(im, 'PAKET', (40, 236, 380, 120), (250, 244, 230)); d.arc((150, 380, 310, 470), 0, 180, fill=(250, 244, 230), width=12); d.line((140, 424, 320, 424), fill=(250, 244, 230), width=12); koy('paket', im)
    # -- düz malzemeler
    koy('plastik', lekeli(248, 256, (44, 44, 46), .18, 14)); L = np.asarray(lekeli(500, 256, (34, 33, 33), .16, 30)).copy(); yy, xx = np.mgrid[0:256, 0:500]; L[((yy % 64) < 9)] = 10; L[(((xx+(yy//64)*17) % 30) < 6)] = (L*.45)[(((xx+(yy//64)*17) % 30) < 6)]; koy('lastik', Image.fromarray(L))
    g = np.interp(np.linspace(0, 1, 256), [0, .30, .46, .52, .75, 1], [.95, .82, .60, .26, .52, .80])[:, None, None]*np.array([.98, 1.0, 1.03]); koy('krom', Image.fromarray((np.clip(np.repeat(g, 248, 1)*(1-.10*gurultu(256, 248, 30)[..., None]), 0, 1)*255).astype('uint8')))
    koy('metal', lekeli(248, 256, (140, 142, 144), .16, 20)); koy('siyah', tuval(60, 128, (13, 13, 14))); I = np.zeros((256, 120, 3)); yy, xx = np.mgrid[0:256, 0:120]; q = .62+.38*np.sin((yy+xx*.8)*.35); I[:] = np.array([.86, .70, .40]); I *= q[..., None]; koy('ip', Image.fromarray((I*255).astype('uint8')))
    koy('ic', lekeli(248, 256, (36, 35, 36), .2, 40)); im = tuval(372, 384, (20, 62, 158)); d = ImageDraw.Draw(im); [d.ellipse((186-r, 192-r, 186+r, 192+r), fill=c) for r, c in ((120, (240, 244, 248)), (84, (96, 178, 226)), (44, (12, 14, 20)))]; d.ellipse((150, 120, 180, 150), fill=(255, 255, 255)); koy('nazar', im); koy('gri', lekeli(248, 256, (188, 188, 184), .14, 30)); koy('mavi', lekeli(120, 256, (30, 74, 150), .15, 20))
    im = tuval(760, 256, (232, 230, 224)); d = ImageDraw.Draw(im); [d.polygon([(x, 0), (x+95, 0), (x-33, 256), (x-128, 256)], fill=(196, 26, 28)) for x in range(0, 1000, 190)]; koy('serit', Image.blend(im, lekeli(760, 256, (120, 105, 84), .5, 40), .18))
    im = tuval(760, 256, (30, 84, 158)); d = ImageDraw.Draw(im); d.rectangle((0, 150, 760, 190), fill=(236, 236, 230)); d.rectangle((0, 206, 760, 256), fill=(40, 150, 170)); koy('yan_serit', Image.blend(im, lekeli(760, 256, (120, 105, 84), .5, 40), .14))
    x, y, w, h = PARCA['dorse']; D = np.asarray(lekeli(w, h, (126, 124, 120), .22, 50)).copy().astype(float); yy, xx = np.mgrid[0:h, 0:w]; bk = ((np.abs((xx+yy) % 26-13) < 3) & ((xx//13) % 2 == 0)) | ((np.abs((xx-yy) % 26-13) < 3) & ((xx//13) % 2 == 1)); D[bk] *= 1.22; D[((np.roll(bk, 1, 0)) & ~bk)] *= .7; ps = np.asarray(doku_ph('rusty_metal_02', w, h, 1)).astype(float); q = np.clip((gurultu(h, w, 110)-.55)*4, 0, 1)[..., None]*.7; koy('dorse', Image.fromarray(np.clip(D*(1-q)+ps*q, 0, 255).astype('uint8'))); x, y, w, h = PARCA['pas']; koy('pas', doku_ph('rusty_metal_02', w, h, 1)); im = lekeli(520, 440, (186, 140, 90), .12, 60); d = ImageDraw.Draw(im); [d.line((x, 0, x, 440), fill=(176, 131, 83), width=2) for x in range(0, 520, 14)]; d.rectangle((0, 196, 520, 244), fill=(204, 172, 122)); d.rectangle((0, 0, 519, 439), outline=(120, 84, 50), width=6); yaz(im, 'KIRILIR', (300, 290, 180, 50), (96, 50, 36)); yaz(im, 'MUTFAK', (40, 60, 220, 60), (50, 46, 48)); koy('koli', im)
    im = lekeli(500, 440, (206, 84, 26), .22, 34); d = ImageDraw.Draw(im); d.rectangle((0, 210, 500, 262), fill=(206, 210, 206)); d.rectangle((0, 200, 500, 210), fill=(40, 40, 44)); d.rectangle((0, 262, 500, 272), fill=(40, 40, 44)); d.rectangle((0, 400, 500, 440), fill=(44, 44, 48)); d.line((250, 0, 250, 440), fill=(60, 34, 20), width=7); koy('mont', im)
    pa.save(os.path.join(DOKU, 'arc_parca.png'), optimize=True); isi.resize((1024, 1024), Image.LANCZOS).save(os.path.join(DOKU, 'arc_parca_isima.png'), optimize=True)

    # ---------------------------------------------------------------- arc_cam (RGBA: alfa = örtücülük)
    C = np.zeros((512, 512, 4)); yy, xx = np.mgrid[0:512, 0:512]
    for ad, al, renk in (('on', .30, (.10, .13, .14)), ('yan', .46, (.07, .10, .105)), ('koyu', .72, (.045, .055, .06))):
        x, y, w, h = CAM[ad]; m = np.zeros((512, 512), bool); m[y:y+h, x:x+w] = 1; v = 1-(yy-y)/h; u = (xx-x)/w; g = np.clip(v, 0, 1)
        yan = np.clip(1-np.abs(((u*2.2-v*.55) % 1)-.42)/.13, 0, 1)*np.clip(1-np.abs(((u*2.2-v*.55) % 1)-.42)/.13, 0, 1)**.3*np.clip(v*1.4, 0, 1)
        c = np.array(renk)[None, None]*(1-.55*g[..., None])+np.array([.46, .58, .68])*(.55*g**2)[..., None]; c = c+yan[..., None]*.16; k = gurultu(512, 512, 40); toz = np.clip((.22-v)/.22, 0, 1)*.5*k
        c = c*(1-toz[..., None])+np.array([.50, .44, .35])*toz[..., None]; C[m, :3] = np.clip(c, 0, 1)[m]; C[m, 3] = np.clip(al+.12*g+yan*.14+toz*.35, 0, 1)[m]
    Image.fromarray((C*255).astype('uint8'), 'RGBA').save(os.path.join(DOKU, 'arc_cam.png'), optimize=True)
    try: vapur_ciz(np, Image, ImageDraw, ImageFilter, gaussian_filter, gurultu, lekeli, doku_ph, yaz, rs)
    except NameError: pass
def vapur_ciz(np, Image, ImageDraw, ImageFilter, gaussian_filter, gurultu, lekeli, doku_ph, yaz, rs):
    W, H, K = 2048, 1024, 2; im = Image.new('RGB', (W*K, H*K), (234, 232, 224)); d = ImageDraw.Draw(im); e = Image.new('RGB', (W*K, H*K)); de = ImageDraw.Draw(e)
    BEY, LAC, SAR, KIR = (234, 232, 224), (24, 30, 40), (232, 160, 34), (120, 36, 30)
    def ku(y0, z0, y1, z1): a = vap_yan(y0, z1); b = vap_yan(y1, z0); return (a[0]*W*K, (1-a[1])*H*K, b[0]*W*K, (1-b[1])*H*K)
    def kx(on, x0, z0, x1, z1): a = vap_uc(on, x0, z1); b = vap_uc(on, x1, z0); return (a[0]*W*K, (1-a[1])*H*K, b[0]*W*K, (1-b[1])*H*K)
    def govde(k, sol, sag):
        d.rectangle(k(sol, -.7, sag, .10), fill=KIR); d.rectangle(k(sol, .10, sag, 1.12), fill=LAC); d.rectangle(k(sol, 1.12, sag, 1.24), fill=BEY); d.rectangle(k(sol, 1.24, sag, 1.38), fill=SAR)
        d.rectangle(k(sol, 4.38, sag, 4.60), fill=(206, 204, 196)); d.rectangle(k(sol, 6.84, sag, 7.04), fill=(206, 204, 196))
    def cam(k, a, z0, b, z1, isik=True):
        d.rounded_rectangle(k(a-.07, z0-.07, b+.07, z1+.07), 7, fill=(150, 100, 56)); q = k(a, z0, b, z1); d.rounded_rectangle(q, 6, fill=(30, 42, 50)); h = q[3]-q[1]; d.rectangle((q[0]+2, q[1]+2, q[2]-2, q[1]+h*.45), fill=(66, 88, 104)); d.polygon([(q[0]+4, q[1]+h*.8), (q[0]+(q[2]-q[0])*.7, q[1]+4), (q[0]+(q[2]-q[0])*.9, q[1]+4), (q[0]+(q[2]-q[0])*.25, q[3]-4), (q[0]+4, q[3]-4)], fill=(88, 110, 124)); d.line((q[0], q[1]+h*.26, q[2], q[1]+h*.26), fill=(150, 100, 56), width=5)
        if isik: de.rounded_rectangle(q, 6, fill=(200, 140, 66))
    y = lambda *a: ku(*a); govde(y, -17.3, 17.3)
    n = 13; g = 20.4/n; [cam(y, -9.7+g*i+.20, 2.85, -9.7+g*(i+1)-.20, 3.95) for i in range(n) if i not in (3, 9)]
    for i in (3, 9): c = -9.7+g*(i+.5); d.rectangle(y(c-.52, 1.95, c+.52, 4.05), fill=(150, 100, 56)); d.rectangle(y(c-.44, 1.98, c+.44, 3.98), fill=(40, 34, 30)); de.rectangle(y(c-.44, 1.98, c+.44, 3.98), fill=(120, 80, 36))
    n = 10; g = 14.6/n; [cam(y, -7.4+g*i+.20, 5.45, -7.4+g*(i+1)-.20, 6.45) for i in range(n)]; [cam(y, a, 8.0, b, 8.75, False) for a, b in ((-6.4, -5.3), (-5.15, -4.4))]; d.rectangle(y(-4.2, 7.1, -3.5, 8.85), fill=(150, 100, 56))
    for i in range(18): c = -14.5+i*1.7; q = y(c-.13, 1.55, c+.13, 1.81); d.ellipse(q, fill=(170, 150, 100)); d.ellipse((q[0]+4, q[1]+4, q[2]-4, q[3]-4), fill=(26, 36, 44))
    for on in (True, False):
        k = lambda *a, on=on: kx(on, *a); govde(k, 0, 4.4); [cam(k, a, 2.85, b, 3.95) for a, b in ((.12, .95), (1.1, 1.95), (2.1, 2.8))]; [cam(k, a, 5.45, b, 6.45) for a, b in ((.12, .9), (1.05, 1.8), (1.95, 2.6))]; [cam(k, a, 8.0, b, 8.75, False) for a, b in ((.05, .75), (.85, 1.5))]
    def ko(ad, i): x, y_, w, h = VAP[ad]; im.paste(i.convert('RGB').resize((w*K, h*K), Image.LANCZOS), (x*K, y_*K))
    # sac dikişleri, perçin, pas akıntısı
    for z in (.62, 1.95, 4.38, 6.84): d.line((0, ku(0, z, 0, z)[1], W*K, ku(0, z, 0, z)[1]), fill=(120, 116, 106), width=2)
    for c in np.arange(-17, 17.2, 2.4): d.line((ku(c, 1.38, c, 1.95)[0], ku(0, 0, 0, 1.95)[1], ku(c, 0, c, 0)[0], ku(0, 1.38, 0, 1.95)[3]), fill=(200, 196, 186), width=2)
    a = np.asarray(im).astype(float)/255; h, w = a.shape[:2]; ak = np.zeros((h//2, w//2)); 
    for _ in range(420):
        yy = rs.randint(-165, 165)/10; zz = rs.choice([1.95, 1.55, 4.40, 2.80, 5.40, 6.85, 1.12]); q = ku(yy, zz, yy, zz); x0, y0 = int(q[0]/2), int(q[1]/2); L = rs.randint(8, 46); 
        if 0 <= x0 < w//2-3: ak[y0:y0+L, x0:x0+rs.randint(1, 4)] += np.linspace(1, 0, L)[:, None]*rs.uniform(.25, .8)
    for _ in range(80): x0 = rs.randint(4, 516); y0 = rs.randint(640, 960); L = rs.randint(8, 40); ak[y0:y0+L, x0:x0+2] += np.linspace(.6, 0, L)[:, None]
    ak = np.clip(gaussian_filter(ak, (1.2, .8)), 0, .75); ak = np.kron(ak, np.ones((2, 2)))[..., None]; a = a*(1-ak)+np.array([.46, .24, .11])*ak
    su = np.zeros((h, w)); y0 = int(ku(0, .1, 0, .1)[1]); y1 = int(ku(0, .5, 0, .5)[1]); su[y1:y0+30] = np.linspace(0, 1, y0+30-y1)[:, None]; su = (su*(.3+.7*gurultu(h, w, 40)))[..., None]*.6; su[int(616*K):] = 0; a = a*(1-su)+np.array([.26, .30, .20])*su
    a *= (.93+.11*gurultu(h, w, 220))[..., None]; im = Image.fromarray((np.clip(a, 0, 1)*255).astype('uint8')); d = ImageDraw.Draw(im)
    ko('guverte', doku_ph('weathered_planks', 800, 796, 1, (176, 140, 98), 1.1)); ko('beyaz', lekeli(392, 796, (232, 230, 222), .07, 60)); ko('ahsap', doku_ph('brown_planks_03', 480, 392, .6, (158, 98, 48), 1.0)); ko('koyu', lekeli(174, 220, (38, 40, 44), .15)); ko('pas', doku_ph('rusty_metal_02', 740, 232, 1))
    b = lekeli(600, 796, SAR, .08, 70); q = ImageDraw.Draw(b); q.rectangle((0, 0, 600, 190), fill=(28, 28, 30)); q.rectangle((0, 190, 600, 214), fill=BEY); q.rectangle((0, 214, 600, 300), fill=(176, 34, 30)); q.rectangle((0, 300, 600, 324), fill=BEY); c = np.asarray(b).astype(float); ku_ = gaussian_filter(rs.rand(796, 600), (60, 2)); ku_ = (ku_-ku_.min())/np.ptp(ku_); c *= (1-.35*np.clip(ku_*2-1, 0, 1)*np.linspace(1, .1, 796)[:, None])[..., None]; ko('baca', Image.fromarray(c.astype('uint8')))
    b = lekeli(480, 396, (226, 96, 28), .10, 60); q = ImageDraw.Draw(b); q.rectangle((0, 150, 480, 176), fill=BEY); [q.line((x, 0, x, 396), fill=(150, 60, 16), width=3) for x in range(0, 480, 80)]; ko('filika', b)
    b = lekeli(740, 180, BEY, .05); yaz(b, 'GURBET', (30, 26, 680, 128), (26, 36, 62)); ko('ad', b); b = lekeli(740, 140, (26, 58, 110), .08); yaz(b, 'FISTIKLI VAPUR HATTI', (24, 30, 692, 80), (244, 240, 226)); ko('hat', b)
    b = Image.new('RGB', (220, 220), (240, 238, 230)); q = ImageDraw.Draw(b); [q.pieslice((0, 0, 220, 220), k*90+22, k*90+68, fill=(214, 66, 26)) for k in range(4)]; ko('simit', b)
    b = Image.new('RGB', (660, 440), (206, 18, 28)); q = ImageDraw.Draw(b); q.ellipse((110, 110, 330, 330), fill=(250, 250, 250)); q.ellipse((160, 132, 336, 308), fill=(206, 18, 28)); q.polygon([(362+(56 if i % 2 == 0 else 21.4)*math.cos(math.pi+i*math.pi/5), 220+(56 if i % 2 == 0 else 21.4)*math.sin(math.pi+i*math.pi/5)) for i in range(10)], fill=(250, 250, 250)); ko('bayrak', b)
    im.resize((W, H), Image.LANCZOS).save(os.path.join(DOKU, 'arc_vapur.png'), optimize=True); e.resize((1024, 512), Image.LANCZOS).save(os.path.join(DOKU, 'arc_vapur_isima.png'), optimize=True)
if __name__ == '__main__': ciz()
