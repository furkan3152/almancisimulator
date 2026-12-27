"""Eşya dokuları (sistem python3: PIL+numpy). Sıra: esyalar.py -- kaynak  ->  esy_doku.py  ->  esyalar.py -- uret
Çıktı: Assets/Textures/esy/{esy_atlas,esy_baski,esy_ph,esy_yaprak_kes,esy_cam,esy_isik}.png + Tools/blender/esy_atlas.json (ad -> dikdörtgen).
Kaynak fotoğraflar Poly Haven CC0: /root/almanci_kaynak/ph/esy (tex/, mod/, ara/)."""
import json, math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops
KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..')); PH = '/root/almanci_kaynak/ph/esy/'; CIK = KOK+'/Assets/Textures/esy/'
F = '/usr/share/fonts/truetype/'
YZ = dict(sans=F+'liberation/LiberationSans-Bold.ttf', egik=F+'liberation/LiberationSans-BoldItalic.ttf', serif=F+'crosextra/Caladea-Bold.ttf', serifi=F+'crosextra/Caladea-BoldItalic.ttf', karlito=F+'crosextra/Carlito-Bold.ttf', karlitoi=F+'crosextra/Carlito-BoldItalic.ttf', baloo=KOK+'/Assets/Resources/Arayuz/YaziKalin.ttf', dar=F+'dejavu/DejaVuSans-Bold.ttf')
KAY = {}

# ------------------------------------------------------------------ yardımcılar
def gur(w, h, k, tohum=0, okt=4):
    """0-1 arası bulut gürültüsü; k = en iri leke sayısı."""
    r = np.random.RandomState(tohum); t = np.zeros((h, w)); a = 1; s = 0
    for o in range(okt):
        n = max(2, int(k*2**o)); g = Image.fromarray((r.rand(max(2, n*h//w)+1, n+1)*255).astype('uint8')).resize((w, h), Image.BICUBIC); t += a*np.asarray(g)/255.; s += a; a *= .55
    t /= s; return np.clip((t-t.min())/(np.ptp(t)+1e-6), 0, 1)
def foto(ad, w, h, kirp=None, don=False):
    im = Image.open(PH+'tex/'+ad+'.jpg').convert('RGB')
    if don: im = im.rotate(90, expand=True)
    if kirp: im = im.crop([int(k*im.width) for k in kirp])
    return np.asarray(im.resize((w, h), Image.LANCZOS)).astype(float)/255
def rk(h): return np.array([int(h[i:i+2], 16)/255 for i in (0, 2, 4)])
def tona(a, renk, guc=1., kont=1.):
    """Fotoğrafın ışıklılığını koru, rengi istenen tona çek."""
    l = a.mean(2, keepdims=True); l = l/l.mean(); l = 1+(l-1)*kont; b = rk(renk)*l
    return np.clip(a*(1-guc)+b*guc, 0, 1)
def kenar(w, h, p=.06):
    x = np.minimum(np.arange(w), np.arange(w)[::-1])/(p*w); y = np.minimum(np.arange(h), np.arange(h)[::-1])/(p*h); return np.clip(np.minimum(x[None, :], y[:, None]), 0, 1)
def boyali(renk, w=256, h=256, t=0, kir=.22, pas=.12, dokus='painted_metal_shutter'):
    """Boyalı sac: solma, akıntı, çizik, yer yer pas atmış kabarcık."""
    b = np.ones((h, w, 3))*rk(renk); b *= (1+.16*(gur(w, h, 3, t)-.5))[..., None]; b *= (1+.07*(gur(w, h, 40, t+1, 2)-.5))[..., None]
    ak = gur(w, h, 30, t+2, 2).mean(0)[None, :]*np.linspace(.5, 1, h)[:, None]; b *= (1-kir*np.clip(ak-.30, 0, 1)*2.0)[..., None]
    kirr = np.clip(gur(w, h, 5, t+3)-.55, 0, 1)*2; b = b*(1-kir*kirr[..., None])+rk('5a4a38')*(kir*kirr[..., None])
    if pas:
        m = np.clip((gur(w, h, 9, t+4, 5)-(1-pas))*14, 0, 1)[..., None]; hale = np.clip((gur(w, h, 9, t+4, 5)-(1-pas*1.6))*8, 0, 1)[..., None]
        b = b*(1-.35*hale)+rk('a2703f')*.35*hale; b = b*(1-m)+foto('rusty_metal_03', w, h)*.75*m
    d = Image.new('L', (w, h), 0); q = random.Random(t); g = ImageDraw.Draw(d)
    for i in range(9): x, y = q.randrange(w), q.randrange(h); a = q.uniform(0, 6.3); l = q.uniform(10, 50); g.line([x, y, x+l*math.cos(a), y+l*math.sin(a)], fill=q.randrange(40, 110))
    d = np.asarray(d)[..., None]/255.; return np.clip(b*(1-d)+np.clip(b*1.35+.08, 0, 1)*d, 0, 1)
def plastik(renk, w=256, h=256, t=0):
    b = np.ones((h, w, 3))*rk(renk); b *= (1+.12*(gur(w, h, 3, t)-.5)+.05*(gur(w, h, 60, t+1, 1)-.5))[..., None]; k = np.clip(gur(w, h, 6, t+2)-.6, 0, 1)[..., None]*.55; return np.clip(b*(1-k)+rk('6b5a45')*k, 0, 1)
def cizgili(r1, r2, n, w=256, h=256, t=0, kumas='rough_linen'):
    """Düşey çizgili branda."""
    x = (np.arange(w)*n*2//w) % 2; b = np.where(x[None, :, None] == 0, rk(r1), rk(r2))*np.ones((h, w, 3)); k = foto(kumas, w, h).mean(2); b *= (1+(k/k.mean()-1)*1.2)[..., None]
    b *= (1-.30*np.clip(gur(w, h, 5, t)-.45, 0, 1)*1.5)[..., None]; ak = gur(w, h, 22, t+5, 2).mean(0)[None, :]*np.linspace(0, 1, h)[:, None]; b *= (1-.28*ak)[..., None]; return np.clip(b, 0, 1)
def im(a): return Image.fromarray((np.clip(a, 0, 1)*255).astype('uint8'))
def dizi(i): return np.asarray(i.convert('RGB')).astype(float)/255
def yipran(i, k=.5, t=0, kn=.25):
    """Basılı yüzeye el kiri, solma, köşe koyulaşması."""
    a = dizi(i) if isinstance(i, Image.Image) else i; h, w = a.shape[:2]; a = a*(1-.18*k*gur(w, h, 3, t)[..., None]); m = np.clip(gur(w, h, 7, t+1)-.55, 0, 1)[..., None]*k; a = a*(1-m)+rk('6e5c46')*m
    a = a*(1-kn*k*(1-kenar(w, h)))[..., None]; a = a*(1+.05*k*(np.random.RandomState(t).rand(h, w)-.5))[..., None]; return np.clip(a, 0, 1)
def yaz(d, xy, s, boy, renk, font='sans', w=None, hiza='mm', kont=None, kk=0, golge=None):
    """Yazı; w verilirse sığana kadar küçülür."""
    while True:
        f = ImageFont.truetype(YZ[font], int(boy)); b = d.textbbox((0, 0), s, font=f, stroke_width=kk)
        if not w or b[2]-b[0] <= w or boy < 7: break
        boy *= .95
    if golge: d.text((xy[0]+golge[0], xy[1]+golge[1]), s, font=f, fill=golge[2], anchor=hiza, stroke_width=kk, stroke_fill=golge[2])
    d.text(xy, s, font=f, fill=renk, anchor=hiza, stroke_width=kk, stroke_fill=kont)
def tuval(w, h, renk, k=2): i = Image.new('RGB', (w*k, h*k), '#'+renk if isinstance(renk, str) else tuple(renk)); return i, ImageDraw.Draw(i)
def indir(i, k=2): return i.resize((i.width//k, i.height//k), Image.LANCZOS)
KIRP = dict(klima_on=(.015, .0, .955, .80), klima_yan=(.32, 0, .90, .80), klima_ust=(.02, .33, .965, .86), kasa_on=(0, .13, 1, 1), kasa_yan=(.01, .13, .99, 1), kasa_ust=(.03, .03, .97, .97), dal0=(.48, 0, .73, .4), dal1=(.44, 0, 1, .9))
def ara(ad):
    i = Image.open(PH+'ara/'+ad+'.png')
    if ad in KIRP: k = KIRP[ad]; i = i.crop((int(k[0]*i.width), int(k[1]*i.height), int(k[2]*i.width), int(k[3]*i.height)))
    if ad in ('tost', 'sucuk', 'ayran', 'cay'):      # fazla açık çekimi toparla: doygun, iştah açıcı
        a = np.asarray(i.convert('RGBA')).astype(float)/255; g = a[..., :3]**1.55*1.04; l = g.mean(2, keepdims=True); a[..., :3] = np.clip(l+(g-l)*1.12, 0, 1); i = Image.fromarray((a*255).astype('uint8')); i = i.crop(i.getbbox())
    return i

# ------------------------------------------------------------------ atlas yerleştirici
def paketle(ad, boy, hucre, alfa=False, pay=4, sik=False):
    """hucre: {ad: (dizi|Image, metre)}. Raf yerleşimi; kenarlar taşırılır ki mip sızmasın."""
    A = Image.new('RGBA' if alfa else 'RGB', (boy, boy), (60, 80, 40, 0) if alfa else (110, 105, 98)); L = []
    for k, (a, m) in hucre.items(): i = a if isinstance(a, Image.Image) else im(a); L.append((k, (i.resize((i.width-2*pay, i.height-2*pay), Image.LANCZOS) if sik else i).convert(A.mode), m))
    L.sort(key=lambda t: (-t[1].height, -t[1].width)); raf = []; y = 0
    for k, i, m in L:
        w, h = i.width+2*pay, i.height+2*pay; r = next((r for r in raf if r[1]+w <= boy and h <= r[2]), None)
        if not r:
            if y+h > boy: raise SystemExit(f'{ad}: {k} sığmadı ({y}+{h})')
            r = [y, 0, h]; raf.append(r); y += h
        x0, y0 = r[1], r[0]; r[1] += w
        if not alfa:
            g = np.pad(np.asarray(i), ((pay, pay), (pay, pay), (0, 0)), 'edge'); A.paste(Image.fromarray(g), (x0, y0))
        else: A.paste(i, (x0+pay, y0+pay))
        x, yy = x0+pay, y0+pay; KAY[k] = dict(d=ad, u0=(x+.5)/boy, v0=1-(yy+i.height-.5)/boy, u1=(x+i.width-.5)/boy, v1=1-(yy+.5)/boy, m=m, o=i.height/i.width)
    os.makedirs(CIK, exist_ok=True)
    if alfa:        # saydam yerlere komşu yaprak rengini yay (kenar beyazlaması olmasın)
        a = np.asarray(A).copy(); rgb = Image.fromarray(a[..., :3]); al = Image.fromarray(a[..., 3]); prem = np.asarray(rgb).astype(float)*(a[..., 3:]/255.); t = prem; s = a[..., 3].astype(float)/255; son = prem.copy(); ag = s.copy()
        for r in (2, 5, 12, 40):
            bl = np.stack([np.asarray(Image.fromarray(prem[..., c].astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(float) for c in range(3)], 2); bs = np.asarray(Image.fromarray((s*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(float)/255
            m = (ag < .02) & (bs > .01); son[m] = bl[m]/bs[m][:, None]; ag[m] = 1
        d = s > .02; son[d] = np.asarray(rgb)[d]; a[..., :3] = np.clip(son, 0, 255); A = Image.fromarray(a)
    A.save(CIK+ad+'.png', optimize=True); print(ad, 'dolu yükseklik', y, '/', boy)

# ------------------------------------------------------------------ 1) malzeme atlası
def malzeme_atlasi():
    H = {}; W = lambda a, r, k=1., g=.8, dn=True, kr=None: tona(foto(a, 512, 256, kr or (0, 0, 1, .5), dn), r, g, k)
    H['ceviz'] = W('oak_veneer_01', '6b3f22', 1.7), 1.0; H['mese'] = W('oak_veneer_01', 'b98a54', 1.3, .7), 1.0; H['masa_ust'] = foto('wood_table_worn', 512, 256, (0, 0, 1, .5))*np.array([1.45, 1.3, 1.15]), .9
    H['tahta_boz'] = foto('brown_planks_03', 512, 256, (0, 0, 1, .5), True)*np.array([1.35, 1.22, 1.05]), 1.0; H['tahta_mavi'] = foto('blue_painted_planks', 512, 256, (0, 0, 1, .5))*np.array([1.05, 1.15, 1.2]), 1.0; H['tahta_yesil'] = foto('green_rough_planks', 512, 256, (0, 0, 1, .5))*1.15, 1.0
    H['kirmizi_ahsap'] = tona(foto('blue_painted_planks', 512, 256, (0, 0, 1, .5)), 'b03226', .85, 1.1), 1.0; H['kontra'] = foto('plywood', 512, 256, (0, 0, 1, .5))*np.array([1.5, 1.42, 1.25]), 1.0
    for a, r, p in (('boya_kirmizi', 'b8261f', .1), ('boya_yesil', '2f7a45', .1), ('boya_beyaz', 'e4ddcd', .08), ('boya_mavi', '2b5f96', .09), ('boya_sari', 'e0a524', .1), ('boya_koyu', '33363a', .1), ('boya_turkuaz', '3c9a96', .1), ('boya_gri', '9a9c99', .09), ('boya_krem', 'e6cf9f', .07)): H[a] = boyali(r, t=len(H)*7, pas=p*2.2), .8
    for a, r in (('pl_beyaz', 'ece8dd'), ('pl_siyah', '2a2a2c'), ('pl_kirmizi', 'c22c25'), ('pl_mavi', '2a6cab'), ('pl_turuncu', 'e0671f')): H[a] = plastik(r, 128, 128, len(H)), .5
    H['pas'] = foto('metal_plate_02', 256, 256)*np.array([1.5, 1.0, .72])*1.1, .6; H['galvaniz'] = np.clip(tona(foto('grey_plaster', 256, 256), 'a3a8ab', .85, .8), 0, 1), .8; H['demir'] = tona(foto('metal_plate_02', 256, 256), '3a3d3f', .85, .9), .6
    H['beton'] = foto('concrete', 256, 256)*np.array([1.18, 1.14, 1.05]), 1.4; H['tugla'] = tugla(), .25; H['toprak'] = foto('dirt', 256, 256)*.8, .6; H['kum'] = foto('sand_01', 256, 256)*np.array([1.1, 1.0, .85]), .8; H['terakota'] = tona(foto('clay_plaster', 256, 256), 'b5673f', .85, 2.4)*(.86+.28*gur(256, 256, 5, 9))[..., None], .5
    H['lastik'] = tona(foto('riet_01', 128, 128), '2b2a2a', .9, .5), .3; H['cuha'] = tona(foto('velour_velvet', 256, 256), '2f7048', 1, 2.)*(.85+.3*gur(256, 256, 4, 3))[..., None], .9; H['kadife'] = tona(foto('velour_velvet', 256, 256), '8e1c2c', 1, 2.)*(.8+.35*np.abs(np.sin(np.arange(256)/256*math.pi*8))[None, :])[..., None], .8
    H['saten'] = np.clip(tona(foto('rough_linen', 256, 256), 'efe8dc', 1, 1.3)*(.9+.14*gur(256, 256, 4, 5))[..., None], 0, 1), .8; H['pembe_saten'] = tona(foto('crepe_satin', 128, 128), 'd98aa0', 1)*(.85+.3*gur(128, 128, 4, 6))[..., None], .5; H['kot'] = foto('denim_fabric', 256, 256), .5; H['cuval'] = foto('hessian_230', 256, 256)*1.1, .3
    H['hasir'] = hasir(), .30; H['havlu'] = cizgili('d9e4ea', '3b77ad', 3, t=4), .7; H['basma'] = basma(), .5; H['carsaf'] = basma(False), .8; H['ekose'] = foto('gingham_check', 128, 128)*np.array([1.05, .95, .95]), .4
    H['tente_kb'] = cizgili('b8271f', 'ece2cd', 4, 512, 256), 2.; H['tente_yb'] = cizgili('2c7a4a', 'ece2cd', 4, 512, 256, 3), 2.; H['tente_mb'] = cizgili('2b6399', 'ece2cd', 4, 512, 256, 6), 2.
    H['cinar_kabuk'] = cinar_kabuk(), 1.2; H['servi_kabuk'] = foto('bark_brown_02', 128, 256)*np.array([.95, .82, .72]), .5; H['deri'] = np.clip(tona(foto('leather_white', 256, 256), 'd9c39a', .9, 2)*(.8+.35*gur(256, 256, 3, 8))[..., None], 0, 1), .6; H['kosele'] = foto('brown_leather', 128, 128)*1.15, .4
    H['simit'] = simit(), .16; H['ekmek'] = np.clip(tona(foto('clay_plaster', 128, 128), 'c98438', .9, 3)*(.75+.5*gur(128, 128, 4, 11))[..., None], 0, 1), .2; H['cam_pencere'] = pencere(), 1.0; H['fayans'] = fayans(), .6; H['kilim'] = kilim(), .7; H['yesil_ot'] = foto('green_metal_rust', 128, 128)*np.array([.8, 1.1, .7]), .5
    for a, r in (('yaprak_y', '4d7a2a'), ('dem', '7a2a10')): H[a] = plastik(r, 64, 64, 3), .2
    paketle('esy_atlas', 2048, H, sik=True)
def tugla():
    b = tona(foto('red_brick', 256, 256, (.05, .02, .14, .07)), 'b85a35', .9, .7)*(.85+.3*gur(256, 256, 8, 2))[..., None]; i = im(b); d = ImageDraw.Draw(i)
    for r in range(3):
        for c in range(4): x, y = 14+c*60, 16+r*80; d.rounded_rectangle([x, y, x+48, y+64], 5, fill=(74, 32, 20)); d.rounded_rectangle([x+7, y+9, x+48, y+64], 5, fill=(44, 20, 14))
    return dizi(i)
def hasir():
    """Örme hasır oturak: köşegenlerde birleşen dört üçgen dilim."""
    n = 256; y, x = np.mgrid[0:n, 0:n]/n-.5; yt = np.abs(x) > np.abs(y); t = np.where(yt, x, y); a = .62+.38*np.abs(np.sin(t*n/7*math.pi*.5)); s = np.where(yt, y, x); a *= .88+.12*np.sin(s*160+np.floor(t*n/14)*2); a *= .72+.4*gur(n, n, 6, 4); a *= np.clip(np.abs(np.abs(x)-np.abs(y))*40, .55, 1); return np.clip(rk('d3a860')*a[..., None], 0, 1)
def basma(cicek=True):
    """Pazen/çarşaf: serpme çiçek."""
    i, d = tuval(256, 256, 'c94b5a' if cicek else 'e9e1d2', 2); q = random.Random(5)
    for k in range(46):
        x, y, r = q.randrange(512), q.randrange(512), q.uniform(9, 19); c = q.choice(('#f3d6c0', '#f0b84c', '#ffffff') if cicek else ('#c5506a', '#5b7fb8', '#d9943a'))
        for p in range(5): a = p*1.257+k; d.ellipse([x+r*math.cos(a)-r*.6, y+r*math.sin(a)-r*.6, x+r*math.cos(a)+r*.6, y+r*math.sin(a)+r*.6], fill=c)
        d.ellipse([x-r*.45, y-r*.45, x+r*.45, y+r*.45], fill='#7a3420'); a = q.uniform(0, 6); d.ellipse([x+2*r*math.cos(a)-5, y+2*r*math.sin(a)-9, x+2*r*math.cos(a)+5, y+2*r*math.sin(a)+9], fill='#4f7a45')
    return yipran(indir(i), .35, 2, 0)
def cinar_kabuk():
    """Çınarın alacalı kabuğu: krem, zeytin, gri-kahve pul pul."""
    n = 256; a = gur(n, n, 5, 21, 3); b = gur(n, n, 6, 22, 3); c = np.ones((n, n, 3))*rk('a89f83'); c[a > .52] = rk('7f7a5e'); c[b > .60] = rk('d3c8a6'); c[(a < .36)] = rk('6a5f4c'); e = np.asarray(im(c).filter(ImageFilter.FIND_EDGES).convert('L'))/255.; f = foto('bark_platanus', n, n).mean(2); c *= (.62+.38*f/f.mean())[..., None]*(1-.5*np.clip(e*2, 0, 1))[..., None]; return np.clip(c, 0, 1)
def simit():
    """Pekmezli kabuk + sık susam."""
    n = 256; b = np.ones((n, n, 3))*rk('9c4f1b')*(.7+.55*gur(n, n, 5, 31))[..., None]; i = im(b).resize((n*2, n*2)); d = ImageDraw.Draw(i); q = random.Random(4)
    for k in range(1500):
        x, y, a = q.randrange(n*2), q.randrange(n*2), q.uniform(0, 3.1); l = q.uniform(4, 6); s = Image.new('L', (1, 1)); dx, dy = l*math.cos(a), l*math.sin(a); d.line([x-dx+2, y-dy+3, x+dx+2, y+dy+3], fill=(88, 40, 14), width=6); c = q.choice(((238, 208, 150), (225, 184, 118), (246, 226, 178))); d.line([x-dx, y-dy, x+dx, y+dy], fill=c, width=5); d.ellipse([x-3, y-3, x+3, y+3], fill=c)
    return dizi(indir(i))
def pencere():
    n = 256; y, x = np.mgrid[0:n, 0:n]/n; g = (rk('8fb4c4')*(1-y)[..., None]+rk('39525c')*y[..., None]); s = np.clip(1-np.abs((x+y*.7) % .9-.35)*9, 0, 1)*.28+np.clip(1-np.abs((x+y*.7) % .9-.55)*22, 0, 1)*.2; g = g+s[..., None]; return np.clip(g*(.86+.2*gur(n, n, 3, 5))[..., None], 0, 1)
def fayans():
    """Mavi-beyaz çini kuşak (rumi/lale motifi)."""
    i, d = tuval(256, 256, 'e9e6da', 2)
    for a in range(2):
        for b in range(2):
            X, Y = a*256+128, b*256+128; d.rectangle([X-126, Y-126, X+126, Y+126], fill='#ece8dc')
            for t in range(4):
                an = t*math.pi/2; R = lambda u, v: (X+u*math.cos(an)-v*math.sin(an), Y+u*math.sin(an)+v*math.cos(an)); d.polygon([R(*p) for p in ((8, 0), (40, -26), (66, -20), (92, 0), (66, 20), (40, 26))], fill='#1f4f9a'); d.polygon([R(*p) for p in ((36, 0), (54, -11), (72, 0), (54, 11))], fill='#c8362b'); d.polygon([R(*p) for p in ((60, 60), (100, 84), (118, 118), (84, 100))], fill='#2a8a8e'); d.arc([X-112, Y-112, X+112, Y+112], t*90+12, t*90+34, fill='#1f4f9a', width=8)
            d.ellipse([X-15, Y-15, X+15, Y+15], fill='#2a8a8e'); d.rectangle([X-127, Y-127, X+127, Y+127], outline='#b9b2a0', width=4)
    return yipran(indir(i), .5, 8, .1)
def kilim():
    n = 256; i, d = tuval(n, n, '8c1f22', 1); q = ['#d9a441', '#1f3f5e', '#efe3c8', '#2f6a4f', '#8c1f22']
    for y in range(0, n, 32):
        for x in range(-16, n, 32):
            o = (y//32 % 2)*16
            for k, r in enumerate((15, 11, 7, 3)): c = q[(k+y//32) % 5]; [d.rectangle([x+o+16-r+abs(s), y+16+s*1, x+o+16+r-abs(s), y+16+s+1], fill=c) for s in range(-r, r, 2)]
    a = dizi(i); a *= (.84+.2*np.abs(np.sin(np.arange(n)*1.57)))[None, :, None]; return yipran(a, .5, 3, 0)

# ------------------------------------------------------------------ 2) parlak yüzeyler (esy_cam)
def cam_atlasi():
    H = {}; n = 256
    def metal(ac, ko, t, w=n, h=n):
        """Yansıması boyanmış maden: ufuk çizgisi, gök, zemin."""
        y = np.linspace(0, 1, h); e = np.interp(y, [0, .18, .40, .47, .50, .56, .75, 1], [.75, 1, .82, .55, .28, .38, .62, .45]); g = e[:, None]*np.ones((h, w))*(.93+.12*gur(w, h, 40, t, 1).mean(0)[None, :]); g += .07*(gur(w, h, 4, t+1)-.5); g = np.clip(g, 0, 1)[..., None]; c = rk(ko)*(1-g)+rk(ac)*g; k = np.clip(gur(w, h, 7, t+2)-.66, 0, 1)[..., None]; return c*(1-k)+rk('4a3c2c')*k
    H['krom'] = metal('f2f1ec', '4a4e55', 1), .3; H['pirinc'] = metal('f0cf72', '6a4412', 4), .3; H['bakir'] = metal('eda06c', '6a2c14', 7), .3; H['altin'] = metal('ffd95e', '8a5510', 10), .3
    H['celik'] = np.clip(tona(foto('oak_veneer_01', n, n, (0, 0, .5, .5), True), 'b9bdbf', 1, .35)*(.88+.2*gur(n, n, 3, 6))[..., None], 0, 1), .6
    for a, r in (('emaye_beyaz', 'efeae0'), ('emaye_kirmizi', 'bd241f'), ('emaye_mavi', '2a5d9c'), ('lak_siyah', '1d1c1e'), ('emaye_turkuaz', '2f9c9c'), ('lak_ceviz', '5e2f17')): H[a] = plastik(r, 64, 64, len(H)), .3
    # çay bardağı yan yüzü: altta demli çay, üstte saydam cam bandı, altın yaldız çizgi
    y = np.linspace(0, 1, n)[:, None]; x = np.linspace(0, 1, n)[None, :]; g = np.ones((n, n, 3))*rk('d8dfdd'); cay = rk('d2571a')*(1-y[..., None])+rk('7c1c08')*y[..., None]; g = np.where(y[..., None] > .24, cay, g); g[int(.235*n):int(.255*n)] = rk('f0a050'); g[int(.06*n):int(.085*n)] = rk('d9b04c'); s = (np.exp(-((x % .25-.06)/.018)**2)*.55+np.exp(-((x % .25-.17)/.03)**2)*.18); g = g+s[..., None]*np.where(y > .24, .75, .5)[..., None]; g *= (1-.35*np.exp(-((x % .25-.24)/.02)**2))[..., None]; H['cay_bardak'] = np.clip(g, 0, 1), .1
    # tabak: üstten, kırmızı-beyaz dilimli kenar
    i, d = tuval(n, n, 'f3efe6', 2); c = n
    d.ellipse([4, 4, 2*n-4, 2*n-4], fill='#c3201c'); d.ellipse([22, 22, 2*n-22, 2*n-22], fill='#f6f2ea')
    for k in range(16): a = k*22.5; d.pieslice([30, 30, 2*n-30, 2*n-30], a, a+11.25, fill='#c3201c')
    d.ellipse([118, 118, 2*n-118, 2*n-118], fill='#f6f2ea'); d.ellipse([140, 140, 2*n-140, 2*n-140], outline='#d8a63a', width=5); d.ellipse([174, 174, 2*n-174, 2*n-174], fill='#e6e0d4'); H['cay_tabak'] = yipran(indir(i), .25, 1, 0), .12
    i, d = tuval(128, 128, '173f9e', 2); [d.ellipse([128-r, 128-r, 128+r, 128+r], fill=c) for r, c in ((128, '#143a94'), (84, '#f4f4ee'), (56, '#4fa9dc'), (28, '#0d0f16'))]; d.ellipse([84, 60, 112, 82], fill='#ffffff'); H['nazar'] = dizi(indir(i)), .1
    i, d = tuval(128, 128, 'e9b93a', 2); d.ellipse([2, 2, 254, 254], fill='#8f5c14'); d.ellipse([8, 8, 248, 248], fill='#f2c84c'); d.ellipse([26, 26, 230, 230], outline='#a8701c', width=5)
    for k in range(40): a = k*.157; d.ellipse([128+111*math.cos(a)-4, 128+111*math.sin(a)-4, 128+111*math.cos(a)+4, 128+111*math.sin(a)+4], fill='#b57a1e')
    d.ellipse([74, 66, 170, 162], fill='#c08a26'); d.ellipse([92, 60, 178, 146], fill='#f2c84c'); d.polygon([(158+22*math.cos(a*.6283-1.57)*(1 if a % 2 == 0 else .42), 106+22*math.sin(a*.6283-1.57)*(1 if a % 2 == 0 else .42)) for a in range(10)], fill='#b57a1e'); yaz(d, (128, 188), 'ÇEYREK', 28, '#8f5c14', 'serif'); H['ceyrek'] = dizi(indir(i)), .06
    # tepsi üstü: dövme çelik
    m = np.hypot(*(np.mgrid[0:n, 0:n]/n-.5))*2; t = tona(foto('grey_plaster', n, n), 'c3c6c6', 1, .5)*(.93+.07*np.sin(m*42))[..., None]*np.where(m > .8, .85, 1)[..., None]; an = np.arctan2(*(np.mgrid[0:n, 0:n]/n-.5)); H['tepsi'] = np.clip(t*(.9+.2*np.cos(an*2+1)[..., None]), 0, 1), .4
    H['bal'] = np.clip(plastik('c97a14', 64, 64, 2), 0, 1), .1; H['tursu'] = tursu(), .8
    paketle('esy_cam', 1024, H, sik=True)
def tursu():
    """Bidonun içinden görünen turşu: hıyar, havuç, biber, lahana."""
    i, d = tuval(512, 256, '9aa84a', 2); q = random.Random(8)
    for k in range(520):
        x, y, a = q.randrange(1024), q.randrange(512), q.uniform(0, 3.14); c, l, r = q.choice((('5f7a22', 58, 20), ('6f8a2c', 50, 18), ('87983a', 46, 20), ('d96a1c', 26, 15), ('c5301f', 40, 12), ('d8d6a0', 30, 26), ('c9b63a', 44, 13))); al = Image.new('L', (160, 80), 0); e = ImageDraw.Draw(al); e.rounded_rectangle([80-l, 40-r, 80+l, 40+r], r, fill=255); g = np.ones((80, 160, 3))*rk(c); g *= np.clip(1.25-np.abs(np.arange(80)-32)/40, .45, 1.3)[:, None, None]; o = im(g).rotate(math.degrees(a), expand=True); i.paste(o, (x-80, y-60), al.rotate(math.degrees(a), expand=True))
    a = dizi(indir(i)); a = a*.86+rk('b9c46a')*.14; return np.clip(a*(.75+.4*gur(512, 256, 5, 3))[..., None], 0, 1)

# ------------------------------------------------------------------ 3) baskılar
def tavla():
    n = 512; i = im(np.clip(tona(foto('oak_veneer_01', n*2, n*2), 'c89a5c', .8, 1.4), 0, 1)); d = ImageDraw.Draw(i); w = n*2; b = 34; orta = w//2
    d.rectangle([0, 0, w, w], outline='#4a2814', width=b*2-8); d.rectangle([orta-26, 0, orta+26, w], fill='#4a2814'); d.line([orta, 0, orta, w], fill='#1c0d06', width=5)
    for yy in (0, 1):
        for h in (0, 1):
            x0 = b+30+h*(orta-4); g = (orta-b-62)/6
            for k in range(6):
                c = ('#5a1f16', '#efd9ae')[(k+yy) % 2]; X = x0+k*g; Y = b+6 if yy == 0 else w-b-6; T = Y+(1 if yy == 0 else -1)*360; d.polygon([(X+3, Y), (X+g-3, Y), (X+g/2, T)], fill=c, outline='#2a120a'); d.ellipse([X+g/2-5, T-5, X+g/2+5, T+5], fill='#d9b04c')
    for cx in (orta//2+10, orta+orta//2-10):      # sedef kakma göbek
        for k in range(8): a = k*math.pi/4; d.polygon([(cx, orta), (cx+34*math.cos(a-.25), orta+34*math.sin(a-.25)), (cx+58*math.cos(a), orta+58*math.sin(a)), (cx+34*math.cos(a+.25), orta+34*math.sin(a+.25))], fill=('#e9e4d6', '#8a2f1c')[k % 2])
    for k in range(0, w, 34): [d.polygon([(k+17+s*0, yy-9), (k+28, yy), (k+17, yy+9), (k+6, yy)], fill='#d8c79c') for s in (0,) for yy in (17, w-17)]
    return yipran(indir(i), .5, 4, .2)
def okey_serit(n=14, t=0, w=512, h=74):
    i, d = tuval(w, h, '4a2a16', 3); q = random.Random(t); g = w*3/n
    for k in range(n):
        if q.random() < .10: continue
        x = k*g; d.rounded_rectangle([x+3, 8, x+g-3, h*3-4], 10, fill='#efe6cf', outline='#a89a78', width=3); c = q.choice(('#c1231c', '#1b1b1d', '#1f4f9e', '#d8961a')); yaz(d, (x+g/2, h*1.15), str(q.randint(1, 13)), 82, c, 'sans', g-24); d.ellipse([x+g/2-11, h*2.25, x+g/2+11, h*2.25+22], outline=c, width=6)
    return yipran(indir(i, 3), .3, t, 0)
def ornek_cerceve(d, w, h, r, k=2, ic=14):
    for a, q in ((ic, 6), (ic+12, 3)): d.rounded_rectangle([a, a, w*k-a, h*k-a], 18, outline=r, width=q)
def tabela_simit(w=512, h=128):
    i, d = tuval(w, h, 'a81f1a'); g = ImageDraw.Draw(i); ornek_cerceve(d, w, h, '#e9c15a'); yaz(d, (w, h*.92), 'SICAK SİMİT', 118, '#f8ecc8', 'serifi', w*2-230, golge=(5, 6, '#5c0d0b'))
    for x in (66, w*2-66): d.ellipse([x-40, h-40, x+40, h+40], outline='#d08a35', width=20); [d.ellipse([x+40*math.cos(a)-3-0, h+40*math.sin(a)-3, x+40*math.cos(a)+4, h+40*math.sin(a)+4], fill='#f6e2ac') for a in [k*.45 for k in range(14)]]
    return yipran(indir(i), .8, 5)
def bufe_tabela(w=900, h=150):
    i, d = tuval(w, h, 'f0b52a'); a = np.asarray(i).astype(float); a *= np.linspace(1.08, .82, h*2)[:, None, None]; i = Image.fromarray(np.clip(a, 0, 255).astype('uint8')); d = ImageDraw.Draw(i); d.rectangle([0, 0, w*2, 16], fill='#a81f1a'); d.rectangle([0, h*2-16, w*2, h*2], fill='#a81f1a')
    yaz(d, (w+40, h*.98), 'DUISBURG TOST', 190, '#a81814', 'karlitoi', w*2-560, kont='#fff3d2', kk=10, golge=(9, 10, '#6b3a06')); yaz(d, (w+40, h*1.74), 'Kaşarlı · Sucuklu · Karışık · Ayran', 44, '#5a1c0c', 'karlito')
    t = ara('tost').convert('RGBA'); t.thumbnail((300, 300)); i.paste(t, (6, h-t.height//2-4), t); t = ara('ayran').convert('RGBA'); t.thumbnail((250, 270)); i.paste(t, (w*2-t.width-18, h-t.height//2), t); return yipran(indir(i), .55, 6, .15)
def menu(satir, baslik, w=384, h=300, resim=None, t=0):
    i, d = tuval(w, h, '20201f'); a = dizi(i)*(.9+.5*gur(w*2, h*2, 4, t))[..., None]; i = im(a); d = ImageDraw.Draw(i); d.rectangle([0, 0, w*2, 96], fill='#b3221b'); yaz(d, (w, 48), baslik, 70, '#ffe9b0', 'karlitoi', w*2-60); y = 140; g = (h*2-(300 if resim else 160))/len(satir); sag = w*2-30
    if resim: r = ara(resim).convert('RGBA'); r.thumbnail((w*1.1, h*.9)); i.paste(r, (int(w-r.width/2), int(h*2-r.height-14)), r); 
    for s, f in satir: yaz(d, (28, y), s, 50, '#f6f0de', 'karlito', w*1.15, 'lm'); yaz(d, (sag, y), f, 52, '#ffc83a', 'karlito', None, 'rm'); y += g
    d.rectangle([4, 4, w*2-5, h*2-5], outline='#d8b25a', width=8); return yipran(indir(i), .45, t, .2)
def bufe_on(w=800, h=256):
    """Tezgâh altı ön yüz: kırmızı boya, çini kuşak, tost resmi, el yazısı duyuru."""
    a = boyali('b0241d', w, h, 41, .3, .07); f = dizi(im(fayans()).resize((64, 64), Image.LANCZOS)); f = np.tile(f, (1, w//64+1, 1))[:, :w]; a[14:78] = f; a[10:14] = rk('e3b54a'); a[78:82] = rk('e3b54a'); i = im(a); d = ImageDraw.Draw(i)
    for k, (s1, s2, r) in enumerate((('KARIŞIK', 'TOST', 'tost'), ('SUCUK', 'EKMEK', 'sucuk'), ('YAYIK', 'AYRANI', 'ayran'))):
        x = 20+k*262; d.rounded_rectangle([x, 96, x+236, 242], 10, fill='#f6ead0', outline='#e3b54a', width=4); r = ara(r).convert('RGBA'); r.thumbnail((122, 124)); i.paste(r, (x+110+(122-r.width)//2, 170-r.height//2), r); yaz(d, (x+12, 146), s1, 30, '#a81f1a', 'karlitoi', 92, 'lm'); yaz(d, (x+12, 178), s2, 30, '#a81f1a', 'karlitoi', 92, 'lm')
    return yipran(i, .6, 9)
def siseler(w=512, h=128, t=1):
    """Raf resmi: gazoz, ayran, şalgam, kola şişeleri, konserveler."""
    i, d = tuval(w, h, '3a2016'); a = dizi(i)*np.linspace(.6, 1.3, h*2)[:, None, None]; i = im(a); d = ImageDraw.Draw(i); q = random.Random(t); x = 8
    while x < w*2-40:
        tip = q.choice('ssskkab'); c = q.choice(('#d9641a', '#2f7a3a', '#5a1f10', '#e2b32c', '#b3271f', '#6d1f4a', '#e9e4d8')); k = {'s': 38, 'k': 46, 'a': 44, 'b': 56}[tip]; b = h*2-6; ust = b-{'s': 196, 'k': 110, 'a': 96, 'b': 150}[tip]
        if tip == 's': d.rounded_rectangle([x, ust+66, x+k, b], 8, fill=c); d.polygon([(x+2, ust+72), (x+13, ust+30), (x+k-13, ust+30), (x+k-2, ust+72)], fill=c); d.rectangle([x+12, ust+6, x+k-12, ust+34], fill=c); d.rectangle([x+10, ust, x+k-10, ust+12], fill='#d8b25a')
        else: d.rounded_rectangle([x, ust, x+k, b], 7, fill=c); d.rectangle([x, ust, x+k, ust+10], fill='#cfcac0')
        d.rectangle([x, b-70, x+k, b-30], fill='#f2e8d0'); yaz(d, (x+k/2, b-50), q.choice(('GAZOZ', 'ŞALGAM', 'AYRAN', 'SODA', 'NANE', 'BAL')), 20, '#8c1f1a', 'karlito', k-4); d.line([x+7, ust+(74 if tip == 's' else 16), x+7, b-6], fill='#ffffff', width=3); x += k+q.randint(4, 9)
    return yipran(indir(i), .5, t, .3)
def dondurma_on(w=400, h=216):
    i, d = tuval(w, h, 'eef1ee'); d.rectangle([0, h*.62, w*2, h*1.5], fill='#e24a86'); d.polygon([(0, h*.62), (w*2, h*.40), (w*2, h*.66), (0, h*.9)], fill='#2fa6b8'); d.rectangle([0, h*1.5, w*2, h*1.6], fill='#f2c53a'); yaz(d, (w*.86, h*1.12), 'DONDURMA', 132, '#ffffff', 'karlitoi', w*1.5, kont='#8a1c4c', kk=7); x, y = w*1.72, h*1.02
    d.polygon([(x-44, y), (x+44, y), (x, y+150)], fill='#d9963c', outline='#8a5418'); [d.line([x-44+j*22, y, x-10+j*8, y+130], fill='#a8691f', width=4) for j in range(5)]
    for dx, dy, r, c in ((-26, -18, 40, '#f7e6c0'), (26, -18, 40, '#e0567a'), (0, -64, 42, '#7a4a2a')): d.ellipse([x+dx-r, y+dy-r, x+dx+r, y+dy+r], fill=c); d.ellipse([x+dx-r*.6, y+dy-r*.7, x+dx-r*.1, y+dy-r*.25], fill='#ffffff')
    return yipran(indir(i), .6, 11)
def dondurma_ic(w=256, h=200):
    i, d = tuval(w, h, 'cfe0e6'); q = random.Random(2)
    for r in range(4):
        for c in range(7): x, y = 8+c*72, 10+r*98; k = q.choice(('#7a3f1e', '#d8352c', '#f0b83a', '#3a8a4c', '#e06a9a', '#2f5fa8')); a = Image.new('RGBA', (76, 96), (0, 0, 0, 0)); e = ImageDraw.Draw(a); e.rounded_rectangle([6, 4, 64, 90], 8, fill=k); e.rectangle([6, 34, 64, 58], fill='#f7f0de'); e.ellipse([22, 10, 48, 32], fill='#f7f0de'); a = a.rotate(q.uniform(-14, 14)); i.paste(a, (x, y), a)
    a = dizi(indir(i)); a = a*.82+pencere_ek(w, h)*.18; return np.clip(a*np.linspace(.8, 1.05, h)[:, None, None], 0, 1)
def pencere_ek(w, h): return dizi(im(pencere()).resize((w, h)))
def etiket(w, h, zemin, ciz, t=0, k=.45, kat=2): i, d = tuval(w, h, zemin, kat); i = ciz(i, d, w*kat, h*kat) or i; return yipran(indir(i, kat), k, t, .18)
def bayrak(d, x, y, g):
    """Ay yıldız; g = bayrak boyu (yüksekliği G). Oranlar resmî şemadan."""
    G = g; cx = x+G*.5; cy = y+G/2; r = G*.25; d.ellipse([cx-r, cy-r, cx+r, cy+r], fill='#ffffff'); r2 = G*.2; c2 = cx+G*.0625; d.ellipse([c2-r2, cy-r2, c2+r2, cy+r2], fill='#d01c22'); sx = c2-r2+G/3+G*.125; R = G*.125; d.polygon([(sx-R*math.cos(k*.62832)*(1 if k % 2 == 0 else .382), cy-R*math.sin(k*.62832)*(1 if k % 2 == 0 else .382)) for k in range(10)], fill='#ffffff')
def simit_yigini(w, h, t=3):
    """Üst üste atılmış simit halkaları: yükseklik haritasından ışıklı."""
    k = 2; W, Hh = w*k, h*k; q = np.random.RandomState(t); y, x = np.mgrid[0:Hh, 0:W].astype(float); Z = np.full((Hh, W), -99.); C = np.zeros((Hh, W, 3)); R, r = 50., 19.
    for n in range(150):
        cx, cy = q.uniform(-20, W+20), q.uniform(-20, Hh+20); a, b = q.uniform(-.45, .45, 2); d = np.hypot(x-cx, (y-cy)*1.12); u = np.arctan2(y-cy, x-cx); e = (d-R)/(r*(1+.07*np.sin(9*u+2*(d-R)/r+n))); zz = np.where(abs(e) < 1, r*np.sqrt(np.clip(1-e*e, 0, 1))+a*(x-cx)+b*(y-cy)+n*.42, -99); m = zz > Z; Z[m] = zz[m]; g = q.uniform(.82, 1.12); renk = np.array(((.70, .38, .13), (.62, .31, .10), (.78, .46, .18))[q.randint(3)])*g; C[m] = (renk*(1-.35*np.clip(abs(e), 0, 1)**2)[..., None])[m]
        for _ in range(42): v = q.uniform(0, 6.28); f = (R+q.uniform(-.75, .75)*r); sx, sy = cx+f*np.cos(v), cy+f*np.sin(v)/1.12; o = q.uniform(0, 3.14); dx, dy = (x-sx)*np.cos(o)+(y-sy)*np.sin(o), (y-sy)*np.cos(o)-(x-sx)*np.sin(o); s = m & ((dx/4.6)**2+(dy/2.5)**2 < 1); C[s] = np.array((.95, .83, .58))*q.uniform(.85, 1.05)
    gy, gx = np.gradient(np.where(Z < -50, 0, Z)); L = np.clip((gx*.45+gy*.75+1)/np.sqrt(1+gx**2+gy**2), .10, 1.5); return np.clip(dizi(im(np.clip(C*L[..., None]*1.12, 0, 1)).resize((w, h), Image.LANCZOS)), 0, 1)
def kasa_t(ad): a = dizi(ara(ad)).copy(); m = a.min(-1) > .42; a[m] = (.10, .02, .02); return a
def baski_atlasi():
    H = {}; E = etiket
    H['tavla_ic'] = tavla(), .48; H['okey1'] = okey_serit(14, 1), .5; H['okey2'] = okey_serit(14, 5), .5
    H['okey_yigin'] = E(128, 64, 'e9dfc6', lambda i, d, w, h: [d.line([0, y, w, y], fill='#8f8262', width=4) for y in range(0, h, 26)] and None, 3), .1
    H['simit_tabela'] = tabela_simit(), 1.; H['bufe_tabela'] = bufe_tabela(), 3.; H['bufe_on'] = bufe_on(), 2.9
    H['menu1'] = menu((('Kaşarlı Tost', '90 ₺'.replace(' ₺', '')), ('Sucuklu Tost', '110'), ('Karışık Tost', '120'), ('Bol Malzemos', '150'), ('Yengen', '140')), 'TOSTLAR', t=1), 1.; H['menu2'] = menu((('Sucuk Ekmek', '130'), ('Köfte Ekmek', '140'), ('Ayran', '40'), ('Çay', '20')), 'EKMEK ARASI', resim='sucuk', t=2), 1.
    H['siseler'] = siseler(), 1.6; H['dondurma_on'] = dondurma_on(), 1.3; H['dondurma_ic'] = dondurma_ic(), 1.2
    for k in range(8): a = dizi(ara(f'yigin{k}')).copy(); H[f'yigin{k}'] = im(np.clip(a*1.12, 0, 1)).resize((192, 160), Image.LANCZOS), .56
    for k, (a, f) in enumerate((('Elma', '35'), ('Portakal', '30'), ('Limon', '40'), ('Domates', '28'), ('Nar', '55'), ('Patlıcan', '32'), ('Muz', '70'), ('Soğan', '15'))): H[f'fiyat{k}'] = E(80, 56, 'fbf3da', lambda i, d, w, h, a=a, f=f: (d.rectangle([0, 0, w, h*.38], fill='#c3251d'), yaz(d, (w/2, h*.19), a.upper().replace('I', 'I'), 34, '#ffffff', 'karlito', w-12), yaz(d, (w/2, h*.69), f+' TL', 60, '#1c1c1c', 'karlitoi', w-10)) and None, k), .16
    H['simitler'] = im(simit_yigini(336, 240)), .6
    # gurbet hediyeleri: Almanca ürün adları kurmaca
    def cik(i, d, w, h):
        d.rectangle([0, 0, w, h], fill='#4b1f6e'); d.polygon([(0, h*.62), (w, h*.42), (w, h), (0, h)], fill='#6d3a1c'); d.polygon([(0, h*.62), (w, h*.42), (w, h*.46), (0, h*.67)], fill='#e6c25a'); yaz(d, (w*.44, h*.26), 'Schokoglück', 100, '#f6dc8a', 'serifi', w*.78, golge=(4, 5, '#220b36')); yaz(d, (w*.34, h*.47), 'Vollmilch', 40, '#ffffff', 'karlitoi')
        for k in range(4): x, y = w*.10+k*w*.16, h*.80-k*h*.045; d.polygon([(x, y), (x+62, y-16), (x+96, y+10), (x+34, y+30)], fill='#8a4c26', outline='#3a1a0a'); d.polygon([(x, y), (x+34, y+30), (x+34, y+58), (x, y+28)], fill='#54290f'); d.polygon([(x+34, y+30), (x+96, y+10), (x+96, y+36), (x+34, y+58)], fill='#3f1d0a')
        d.rectangle([w*.86, 0, w*.93, h], fill='#c8202a'); [d.ellipse([w*.895+s*40-34, h*.2-20, w*.895+s*40+34, h*.2+20], fill='#e23a40', outline='#8a1016', width=4) for s in (-1, 1)]; d.ellipse([w*.895-14, h*.2-14, w*.895+14, h*.2+14], fill='#a8141c')
    H['cikolata'] = E(256, 172, '4b1f6e', cik, 5, .25), .24
    def det(i, d, w, h): d.rectangle([0, h*.72, w, h], fill='#f0c22e'); d.ellipse([w*.08, h*.08, w*.92, h*.80], fill='#ffffff'); d.ellipse([w*.13, h*.13, w*.87, h*.75], fill='#1c4fa0'); yaz(d, (w/2, h*.40), 'WEISSOL', 74, '#ffffff', 'karlitoi', w*.68); yaz(d, (w/2, h*.60), 'Vollwaschmittel', 26, '#ffd94a', 'karlito', w*.55); yaz(d, (w/2, h*.86), '40 WL · 3 Liter', 40, '#143a80', 'karlito', w*.8)
    H['deterjan'] = E(192, 150, '49b6c4', det, 6, .3), .16
    def krem(i, d, w, h): d.ellipse([2, 2, w-2, h-2], fill='#163a86'); d.ellipse([18, 18, w-18, h-18], outline='#dfe6f2', width=6); yaz(d, (w/2, h*.46), 'SANFTA', 84, '#ffffff', 'serif', w*.74); yaz(d, (w/2, h*.66), 'Creme · 250 ml', 30, '#dfe6f2', 'karlito', w*.6); d.arc([60, 60, w-60, h-60], 200, 340, fill='#dfe6f2', width=4)
    H['krem_ust'] = E(160, 160, '163a86', krem, 7, .25), .15
    def kah(i, d, w, h): d.rectangle([0, 0, w, h*.12], fill='#c9a24a'); d.ellipse([w*.10, h*.20, w*.90, h*.62], fill='#e8d3a0'); d.ellipse([w*.30, h*.24, w*.70, h*.52], fill='#5a2c12'); d.arc([w*.40, h*.22, w*.62, h*.54], 100, 280, fill='#2c1206', width=9); yaz(d, (w/2, h*.70), 'Morgenrot', 60, '#f2dda0', 'serifi', w*.88); yaz(d, (w/2, h*.81), 'KAFFEE', 46, '#ffffff', 'karlito', w*.7); yaz(d, (w/2, h*.92), '500 g · gemahlen', 26, '#f2dda0', 'karlito', w*.8)
    H['kahve_on'] = E(128, 224, '17492f', kah, 8, .3), .1
    def par(i, d, w, h): d.rectangle([14, 14, w-14, h-14], outline='#8a6a24', width=5); yaz(d, (w/2, h*.36), 'Rhein', 58, '#6b4a12', 'serifi', w*.7); yaz(d, (w/2, h*.62), 'KÖLNISCH', 28, '#6b4a12', 'serif', w*.72); yaz(d, (w/2, h*.80), '1974', 22, '#6b4a12', 'serif')
    H['parfum'] = E(112, 112, 'f1e5c4', par, 9, .25), .06
    def mat(i, d, w, h):
        d.rectangle([0, h*.74, w, h], fill='#e3b528'); yaz(d, (w*.04, h*.88), 'BOHRMASCHINE 850 W', 40, '#1c2a24', 'karlito', w*.52, 'lm'); yaz(d, (w*.04, h*.15), 'KRAFTMANN', 78, '#f4d44c', 'karlitoi', w*.7, 'lm'); X, Y = w*.50, h*.43
        d.rounded_rectangle([X-150, Y-46, X+120, Y+34], 24, fill='#e3b528', outline='#1a1a1a', width=5); d.polygon([(X+20, Y+30), (X+104, Y+30), (X+140, Y+150), (X+50, Y+150)], fill='#e3b528', outline='#1a1a1a'); d.rectangle([X-210, Y-28, X-150, Y+18], fill='#2a2a2a'); d.rectangle([X-330, Y-10, X-210, Y], fill='#c6cbd0'); d.rectangle([X-130, Y-20, X+90, Y-4], fill='#1a1a1a'); d.rectangle([X+6, Y+36, X+26, Y+70], fill='#c3251d')
    H['matkap'] = E(256, 176, '1e5a46', mat, 10, .4), .4
    H['koli_ust'] = E(192, 128, 'c39a62', lambda i, d, w, h: (d.rectangle([0, h*.42, w, h*.58], fill='#b89058'), d.line([0, h*.5, w, h*.5], fill='#5c4022', width=4)) and None, 11, .8), .46
    def koli(i, d, w, h): yaz(d, (w*.5, h*.24), 'ALMANYA', 84, '#3a2412', 'dar', w*.72); d.rectangle([w*.10, h*.44, w*.56, h*.86], fill='#f4eedd', outline='#8a7a5a', width=3); [yaz(d, (w*.12, h*(.51+.11*k)), s, 26, '#20408a', 'egik', w*.42, 'lm') for k, s in enumerate(('Kime: Halime Hala', 'Fıstıklı Mah. No: 7', 'İSTANBUL'))]; d.rectangle([w*.64, h*.46, w*.90, h*.84], outline='#b3221b', width=7); yaz(d, (w*.77, h*.56), 'DİKKAT', 34, '#b3221b', 'karlito', w*.22); yaz(d, (w*.77, h*.73), 'KIRILIR', 34, '#b3221b', 'karlito', w*.22)
    H['koli_on'] = E(256, 176, 'bd935b', koli, 12, .8), .46
    H['koli_etiket'] = None
    del H['koli_etiket']
    def pos(i, d, w, h): d.ellipse([w*.14, h*.10, w*.86, h*.90], outline='#c3251d', width=12); yaz(d, (w/2, h*.36), 'KADİR', 56, '#c3251d', 'karlitoi', w*.56); yaz(d, (w/2, h*.56), 'BAKKALİYESİ', 34, '#c3251d', 'karlito', w*.6); yaz(d, (w/2, h*.72), 'Yine bekleriz', 24, '#2a5d9c', 'serifi', w*.5)
    H['poset_baski'] = E(144, 112, 'f0eee6', pos, 13, .3), .16
    def sal(i, d, w, h): d.rectangle([0, 0, w, h*.10], fill='#d8b25a'); d.rectangle([0, h*.90, w, h], fill='#d8b25a'); [(d.ellipse([w*x-66, h*.34-50, w*x+66, h*.34+66], fill='#e0301f', outline='#8a140c', width=5), d.ellipse([w*x-40, h*.34-34, w*x-10, h*.34-10], fill='#ff8a6a'), [d.polygon([(w*x, h*.34-40), (w*x+36*math.cos(a), h*.34-46+18*math.sin(a)), (w*x+30*math.cos(a+.4), h*.34-42+16*math.sin(a+.4))], fill='#3f7a2a') for a in (0, 1.2, 2.4, 3.6, 4.8)]) for x in (.14, .39, .64, .89)]; [yaz(d, (w*x, h*.68), 'SALÇA', 82, '#fff2cf', 'serif', w*.44, kont='#6b0f0a', kk=6) for x in (.26, .76)]; [yaz(d, (w*x, h*.83), 'Ev yapımı · 5 kg', 28, '#ffe9b0', 'karlitoi', w*.4) for x in (.26, .76)]
    H['salca'] = E(384, 176, 'b3201a', sal, 14, .4), .9
    def tur(i, d, w, h): d.rectangle([8, 8, w-8, h-8], outline='#2f6a34', width=6); yaz(d, (w/2, h*.36), 'TURŞU', 78, '#2f6a34', 'serif', w*.84); yaz(d, (w/2, h*.70), 'karışık · acılı', 34, '#b3271f', 'serifi', w*.8)
    H['tursu_et'] = E(128, 80, 'f6eed6', tur, 15, .5), .12
    def yag(i, d, w, h):
        a = np.asarray(i).astype(float); d.rectangle([0, 0, w, h*.09], fill='#c3251d'); d.rectangle([0, h*.91, w, h], fill='#c3251d'); X, Y = w/2, h*.40; [d.polygon([(X+44*math.cos(k*.349-.12), Y+44*math.sin(k*.349-.12)), (X+98*math.cos(k*.349), Y+98*math.sin(k*.349)), (X+44*math.cos(k*.349+.12), Y+44*math.sin(k*.349+.12))], fill='#e8871a') for k in range(18)]; d.ellipse([X-52, Y-52, X+52, Y+52], fill='#5a2f12'); yaz(d, (X, h*.16), 'GÜNEBAKAN', 50, '#a81f1a', 'karlitoi', w*.86); yaz(d, (X, h*.72), 'AYÇİÇEK', 58, '#1f5a34', 'karlito', w*.84); yaz(d, (X, h*.83), 'YAĞI · 18 L', 36, '#1f5a34', 'karlito', w*.8)
    H['yag'] = E(176, 208, 'f2c62e', yag, 16, .9), .22
    def tel(i, d, w, h):
        a = im(np.clip(gur(w, h, 3, 4)[..., None]*rk('e07a4a')+(1-gur(w, h, 3, 4))[..., None]*rk('2a3f7a'), 0, 1)); d = ImageDraw.Draw(a); yaz(d, (w/2, h*.13), '19:42', 74, '#ffffff', 'karlito'); d.rounded_rectangle([14, h*.24, w-14, h*.42], 18, fill='#f4f1ea'); yaz(d, (30, h*.29), 'Halime Hala', 30, '#1c1c1c', 'karlito', w-50, 'lm'); yaz(d, (30, h*.36), 'Oğlum geldin mi?', 26, '#4a4a4a', 'karlito', w-50, 'lm')
        for r in range(3):
            for c in range(4): x, y = 20+c*56, h*.50+r*66; d.rounded_rectangle([x, y, x+42, y+42], 11, fill=('#36a852', '#e8702a', '#f4f1ea', '#d8352c', '#2f7fd0', '#e8b62c')[(r*3+c*2) % 6])
        return a
    H['telefon'] = etiket(120, 250, '1c1c2a', tel, 17, .1), .07
    H['gumruk'] = E(384, 80, '16305e', lambda i, d, w, h: (d.rectangle([6, 6, w-6, h-6], outline='#e8e4d8', width=4), yaz(d, (w/2, h*.40), 'T.C. GÜMRÜK KONTROL', 64, '#f4f1e6', 'karlito', w*.86), yaz(d, (w/2, h*.77), 'PASAPORTLARINIZI HAZIRLAYINIZ', 28, '#f0c23a', 'karlito', w*.8)) and None, 18, .5), 2.2
    H['durak_ust'] = E(400, 40, '1f5796', lambda i, d, w, h: (yaz(d, (w*.30, h*.5), 'FISTIKLI MAHALLESİ', 52, '#ffffff', 'karlito', w*.55), yaz(d, (w*.80, h*.5), '48E · 99A · 36CE', 40, '#f4d44c', 'karlito', w*.3)) and None, 19, .6), 3.4
    H['durak_d'] = E(112, 150, '1f5796', lambda i, d, w, h: (d.ellipse([w*.12, h*.06, w*.88, h*.62], fill='#ffffff'), yaz(d, (w/2, h*.34), 'D', 130, '#1f5796', 'sans'), d.rectangle([10, h*.70, w-10, h-10], fill='#ffffff'), yaz(d, (w/2, h*.84), '48E 99A', 50, '#1c1c1c', 'karlito', w*.8)) and None, 20, .6), .46
    def rek(i, d, w, h):
        a = im((np.linspace(1, 0, h)[:, None, None]*rk('e8913a')+np.linspace(0, 1, h)[:, None, None]*rk('8a1f1a'))*np.ones((h, w, 3))); d = ImageDraw.Draw(a); c = ara('cay').convert('RGBA'); c.thumbnail((w*.86, h*.5)); a.paste(c, ((w-c.width)//2, int(h*.36)), c); yaz(d, (w/2, h*.12), 'DEMLİ', 92, '#fff1cf', 'serif', w*.85, golge=(4, 5, '#5c0d0b')); yaz(d, (w/2, h*.24), 'BİR ÇAYA', 62, '#fff1cf', 'serif', w*.8); yaz(d, (w/2, h*.92), 'Fıstıklı Çay Bahçesi', 36, '#ffdf9a', 'serifi', w*.88); return a
    H['reklam'] = E(176, 340, '8a1f1a', rek, 21, .35), .8
    H['kiralik'] = E(96, 128, 'f6f1e2', lambda i, d, w, h: (d.rectangle([0, 0, w, h*.30], fill='#c3251d'), yaz(d, (w/2, h*.15), 'KİRALIK', 46, '#ffffff', 'karlito', w*.9), yaz(d, (w/2, h*.44), 'SAHİBİNDEN', 32, '#1c1c1c', 'karlito', w*.88), yaz(d, (w/2, h*.60), '2+1 deniz gören', 24, '#1c1c1c', 'karlito', w*.88), [d.line([w*(k+1)/7, h*.74, w*(k+1)/7, h], fill='#8a8272', width=2) for k in range(6)]) and None, 22, .9), .22
    H['tehlike'] = E(72, 96, 'f0c22e', lambda i, d, w, h: (d.polygon([(w*.58, h*.08), (w*.24, h*.44), (w*.48, h*.44), (w*.36, h*.72), (w*.78, h*.32), (w*.54, h*.32)], fill='#1c1c1c'), yaz(d, (w/2, h*.86), 'ÖLÜM TEHLİKESİ', 22, '#1c1c1c', 'karlito', w*.9)) and None, 23, .8), .2
    H['mutluluklar'] = E(400, 88, '7a1c4a', lambda i, d, w, h: yaz(d, (w/2, h*.48), 'Mutluluklar', 150, '#f6d67a', 'serifi', w*.86, golge=(5, 6, '#34061c')) and None, 24, .2), 2.6
    def org(i, d, w, h): [d.rectangle([k*w/21, h*.34, (k+1)*w/21-2, h], fill='#f0ebdf', outline='#6a6458') for k in range(21)]; [d.rectangle([(k+1)*w/21-8, h*.34, (k+1)*w/21+8, h*.74], fill='#141416') for k in range(20) if k % 7 not in (2, 6)]; [d.rectangle([20+k*36, 12, 44+k*36, h*.22], fill=('#c3251d', '#e8b62c', '#d8d4c8')[k % 3]) for k in range(20)]
    H['org'] = E(384, 72, '1c1c1f', org, 25, .3), 1.3
    def hop(i, d, w, h): [(d.ellipse([w/2-r, y-r, w/2+r, y+r], fill='#3a3a3e'), d.ellipse([w/2-r*.86, y-r*.86, w/2+r*.86, y+r*.86], fill='#17171a'), d.ellipse([w/2-r*.36, y-r*.36, w/2+r*.36, y+r*.36], fill='#4a4a50'), [d.ellipse([w/2+r*.93*math.cos(a)-4, y+r*.93*math.sin(a)-4, w/2+r*.93*math.cos(a)+4, y+r*.93*math.sin(a)+4], fill='#8a8a8e') for a in (.4, 1.97, 3.54, 5.1)]) for r, y in ((w*.40, h*.68), (w*.22, h*.24))]; d.rectangle([w*.34, h*.93, w*.66, h*.965], fill='#d8b25a')
    H['hoparlor'] = E(112, 224, '232326', hop, 26, .5), .55
    H['nazli'] = E(160, 56, '1d6f7c', lambda i, d, w, h: yaz(d, (w/2, h*.48), 'NAZLI', 84, '#f6efdc', 'serifi', w*.85) and None, 27, .9), .5
    H['bayrak'] = E(192, 128, 'd01c22', lambda i, d, w, h: bayrak(d, h*.06, 0, h) and None, 28, .3), .3
    def cim(i, d, w, h): d.rectangle([0, 0, w, h*.10], fill='#8a2018'); d.rectangle([0, h*.90, w, h], fill='#8a2018'); d.rectangle([0, h*.30, w, h*.62], fill='#b3271f'); yaz(d, (w/2, h*.46), 'ÇİMENTO', 104, '#f6ead0', 'karlito', w*.86); yaz(d, (w/2, h*.21), 'BOĞAZ', 60, '#8a2018', 'karlitoi', w*.7); yaz(d, (w/2, h*.76), 'PORTLAND · 50 KG', 46, '#4a3a2a', 'karlito', w*.8)
    c = E(232, 160, 'cdb48a', cim, 29, .6); c *= (.86+.28*gur(232, 160, 18, 5))[..., None]; H['cimento'] = np.clip(c, 0, 1), .62
    H['zar'] = E(64, 32, 'f6f2e6', lambda i, d, w, h: ([d.ellipse([w*x-7, h*y-7, w*x+7, h*y+7], fill='#16161a') for x, y in ((.12, .24), (.38, .24), (.12, .76), (.38, .76), (.25, .5), (.63, .24), (.87, .24), (.63, .76), (.87, .76), (.63, .5), (.87, .5))]) and None, 30, .1), .03
    H['pencere_ev'] = None; del H['pencere_ev']
    H['belediye'] = E(176, 72, 'e9e6d8', lambda i, d, w, h: (yaz(d, (w/2, h*.33), 'FISTIKLI BELEDİYESİ', 38, '#1f6a3a', 'karlito', w*.9), yaz(d, (w/2, h*.70), 'Temiz mahalle, temiz sokak', 26, '#1f6a3a', 'karlitoi', w*.88)) and None, 31, 1.), .5
    H['uyari_serit'] = E(192, 32, 'f2f0e6', lambda i, d, w, h: [d.polygon([(k*w/4, 0), (k*w/4+w/8, 0), (k*w/4+w/8-h*.6, h), (k*w/4-h*.6, h)], fill='#c3251d') for k in range(5)] and None, 32, .7), .8
    H['dur'] = E(96, 96, 'c3251d', lambda i, d, w, h: (d.ellipse([3, 3, w-3, h-3], fill='#f4f1e6'), d.ellipse([9, 9, w-9, h-9], fill='#c3251d'), yaz(d, (w/2, h/2), 'DUR', 74, '#f4f1e6', 'karlito', w*.7)) and None, 33, .5), .3
    H['klima_on'] = dizi(ara('klima_on')), .8; H['klima_yan'] = dizi(ara('klima_yan')), .3; H['klima_ust'] = dizi(ara('klima_ust')), .8
    H['kasa_on'] = kasa_t('kasa_on'), .5; H['kasa_yan'] = kasa_t('kasa_yan'), .4; H['kasa_ust'] = kasa_t('kasa_ust'), .5
    H['etiketler'] = E(160, 100, '4a3a2a', lambda i, d, w, h: [(lambda g: i.paste(g, (x, y), g))(rozet(s, r, a)) for s, r, a, x, y in (('KÖLN', '#1f4f9a', 8, 0, 0), ('İSTANBUL', '#c3251d', -7, 150, 6), ('SİRKECİ', '#2f7a45', -5, 6, 96), ('1974', '#d8961a', 9, 190, 100))] and None, 34, .6), .3
    paketle('esy_baski', 2048, H)
def rozet(s, r, a): i = Image.new('RGBA', (150, 84), (0, 0, 0, 0)); d = ImageDraw.Draw(i); d.rounded_rectangle([4, 8, 144, 74], 14, fill='#f4ecd6'); d.rounded_rectangle([10, 14, 138, 68], 10, fill=r); yaz(d, (74, 41), s, 36, '#ffffff', 'karlitoi', 112); return i.rotate(a, Image.BICUBIC)

# ------------------------------------------------------------------ 4) Poly Haven modelleri + hayvanlar
def ph_doku(m, k=None, boy=512, renk=None, parlat=1., kont=1.35):
    """Yayılım x AO x normal haritasından çıkarılan oyuk/kabartı gölgesi."""
    y = f'{PH}mod/{m}/textures/{k or m}'; a = dizi(Image.open(y+'_diff_1k.jpg')); ao = dizi(Image.open(y+'_arm_1k.jpg'))[..., 0]; n = dizi(Image.open(y+'_nor_gl_1k.jpg'))*2-1; e = np.gradient(n[..., 0], axis=1)-np.gradient(n[..., 1], axis=0); e = np.asarray(im(np.clip(.5+e*1.5, 0, 1)[..., None].repeat(3, 2)).filter(ImageFilter.GaussianBlur(1.2)))[..., 0]/255.-.5
    a = a*(ao**kont)[..., None]*(1+.9*e+.22*n[..., 1])[..., None]
    if renk: a = tona(a, renk, .8, 1.1)
    return np.asarray(im(np.clip(a*parlat, 0, 1)).resize((boy, boy), Image.LANCZOS)).astype(float)/255
def ph_atlasi():
    H = dict(ph_sandalye=(ph_doku('plastic_monobloc_chair_01', parlat=1.12), 1), ph_poset=(ph_doku('trashbag', boy=512, parlat=2.2), 1), ph_bavul=(ph_doku('vintage_suitcase', 'vintage_suitcase_01', renk=None, parlat=1.35)*np.array([1.5, .95, .75]), 1), ph_koli=(ph_doku('cardboard_box_01', parlat=1.05), 1), ph_iskemle=(ph_doku('painted_wooden_chair_02', renk=None, parlat=1.0)*np.array([1.55, 1.0, .62]), 1))
    for k in ('kedi', 'kopek', 'marti', 'guvercin'):
        if os.path.exists(f'{PH}ara/{k}_d.png'): i = ara(k+'_d').convert('RGB'); H['hy_'+k] = (i, 1)
    paketle('esy_ph', 2048, H)

# ------------------------------------------------------------------ 5) yaprak kartları
def cinar_yaprak(r, renk):
    """Tek çınar yaprağı (5 loblu, damarlı), şeffaf zemin."""
    s = 160; i = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(i); c = s/2; P = []
    for a, u in ((-90, 1), (-68, .52), (-48, .86), (-30, .80), (-20, .46), (4, .78), (18, .70), (34, .38), (62, .48), (90, .20), (118, .48), (146, .38), (162, .70), (176, .78), (200, .46), (210, .80), (228, .86), (248, .52)): P.append((c+u*r*math.cos(math.radians(a)), c+u*r*math.sin(math.radians(a))))
    d.polygon(P, fill=renk); k = tuple(min(255, int(x*1.28)+12) for x in renk[:3])+(255,)
    for a in (-90, -46, -2, 182, 226): d.line([c, c+r*.2, c+r*.78*math.cos(math.radians(a)), c+r*.78*math.sin(math.radians(a))], fill=k, width=3)
    return i
def cinar_dal(w, h, t):
    k = 2; W, Hh = w*k, h*k; i = Image.new('RGBA', (W, Hh), (0, 0, 0, 0)); d = ImageDraw.Draw(i); q = random.Random(t)
    for b in range(4):
        x, y = W/2, Hh*.97; a = -90+(b-1.5)*13+q.uniform(-5, 5)
        for s in range(5): nx, ny = x+Hh*.105*math.cos(math.radians(a)), y+Hh*.12*math.sin(math.radians(a)); d.line([x, y, nx, ny], fill=(92, 74, 52, 255), width=max(3, 11-s)); x, y = nx, ny; a += q.uniform(-10, 10)
    N = 330
    for j in range(N):
        f = j/N; a, u = q.uniform(0, 6.283), q.random()**.55; x = W/2+u*(W/2-64)*math.cos(a)*(1+.12*math.sin(3*a+t)); y = Hh*.47+u*(Hh*.47-60)*math.sin(a)*(1+.1*math.cos(4*a)); x = min(max(x, 62), W-62); y = max(62, y)
        b = .42+.62*f+q.uniform(-.08, .08)+.16*(.5-y/Hh); c = q.choice(((104, 138, 52), (92, 128, 46), (122, 148, 58), (84, 118, 50), (138, 150, 60), (96, 132, 50))); L = cinar_yaprak(q.uniform(34, 50), tuple(min(255, int(v*b)) for v in c)+(255,)).rotate(q.uniform(-75, 75)+(180 if q.random() < .3 else 0), Image.BICUBIC); L = L.resize((124, int(124*q.uniform(.6, 1))), Image.LANCZOS); i.alpha_composite(L, (int(x-62), max(0, int(y-L.height/2))))
    return i.resize((w, h), Image.LANCZOS)
def servi_dal(w, h, t):
    """Servi sürgünü: aşağıdan yukarı yatan sık pul yaprak."""
    k = 2; i = Image.new('RGBA', (w*k, h*k), (0, 0, 0, 0)); d = ImageDraw.Draw(i); q = random.Random(t); W, Hh = w*k, h*k; N = 2600
    for j in range(N):
        f = j/N; v = q.random(); en = W*.46*(1-v**2.2)*(.55+.45*min(1, v*5)); x = W/2+q.uniform(-1, 1)*en; y = Hh*(1-v*.93)-8; a = -90+(x-W/2)/W*70+q.uniform(-22, 22); l = q.uniform(16, 36); b = .42+.75*f*q.uniform(.75, 1.15); c = q.choice(((58, 88, 46), (48, 78, 44), (74, 100, 50), (64, 92, 58))); x2, y2 = x+l*math.cos(math.radians(a)), y+l*math.sin(math.radians(a)); d.line([x, y, x2, y2], fill=tuple(int(z*b) for z in c)+(255,), width=q.choice((4, 5, 6)))
    return i.resize((w, h), Image.LANCZOS)
def cicekli(ad, w, h, t, cicek, n=26, parlak=1.):
    """Poly Haven bitki kartından alınma dal + üstüne boyanmış çiçek."""
    q = random.Random(t); i = Image.new('RGBA', (w*2, h*2), (0, 0, 0, 0)); L = [ara(a) for a in ad]
    for j in range(n): p = q.choice(L); s = q.uniform(.7, 1.0)*h*1.5/max(p.size); p = p.resize((int(p.width*s), int(p.height*s)), Image.LANCZOS); p = p.rotate(q.uniform(-55, 55), Image.BICUBIC, expand=True); b = (.55+.5*j/n)*parlak; a = np.asarray(p).astype(float); a[..., :3] = np.clip(a[..., :3]*b*np.array([.80, .92, .72]), 0, 255); p = Image.fromarray(a.astype('uint8')); x = int(w+q.gauss(0, w*.34)-p.width/2); y = int(h*1.12+q.gauss(0, h*.24)-p.height/2); T = Image.new('RGBA', i.size, (0, 0, 0, 0)); T.paste(p, (x, y)); i.alpha_composite(T)
    d = ImageDraw.Draw(i)
    for j in range(cicek[1] if cicek else 0):
        x, y = w+q.gauss(0, w*.36), h*.95+q.gauss(0, h*.30); x, y = min(max(x, 24), 2*w-24), min(max(y, 24), 2*h-24); b = q.uniform(.75, 1.1)
        if i.getpixel((int(x), int(y)))[3] < 90: continue
        for z in range(7): a = z*.9+j; r = cicek[2]; c = tuple(min(255, int(v*b*(.85+.05*z))) for v in cicek[0])+(255,); d.ellipse([x+r*math.cos(a)-r*.75, y+r*math.sin(a)-r*.65, x+r*math.cos(a)+r*.75, y+r*math.sin(a)+r*.65], fill=c)
        d.ellipse([x-r*.3, y-r*.3, x+r*.3, y+r*.3], fill=tuple(int(v*.55) for v in cicek[0])+(255,))
    return i.resize((w, h), Image.LANCZOS)
def jant(n=256):
    """Simit arabası tekeri: pirinç renkli tel."""
    k = 3; i = Image.new('RGBA', (n*k, n*k), (0, 0, 0, 0)); d = ImageDraw.Draw(i); c = n*k/2; R = c-4; d.ellipse([c-R, c-R, c+R, c+R], fill=(38, 36, 35, 255)); d.ellipse([c-R*.86, c-R*.86, c+R*.86, c+R*.86], fill=(190, 40, 32, 255)); d.ellipse([c-R*.76, c-R*.76, c+R*.76, c+R*.76], fill=(0, 0, 0, 0))
    for j in range(12): a = j*math.pi/6; d.line([c+R*.10*math.cos(a), c+R*.10*math.sin(a), c+R*.79*math.cos(a), c+R*.79*math.sin(a)], fill=(178, 38, 30, 255) if j % 2 else (150, 30, 24, 255), width=24); d.line([c+R*.10*math.cos(a)-4, c+R*.10*math.sin(a)-4, c+R*.79*math.cos(a)-4, c+R*.79*math.sin(a)-4], fill=(232, 178, 70, 255), width=6)
    d.ellipse([c-R*.18, c-R*.18, c+R*.18, c+R*.18], fill=(212, 160, 62, 255)); d.ellipse([c-R*.09, c-R*.09, c+R*.09, c+R*.09], fill=(110, 74, 24, 255)); return i.resize((n, n), Image.LANCZOS)
def yaprak_atlasi():
    H = {'cinar1': (cinar_dal(340, 400, 1), 1), 'cinar2': (cinar_dal(340, 400, 2), 1), 'servi1': (servi_dal(150, 500, 3), 1), 'servi2': (servi_dal(150, 500, 4), 1), 'jant': (jant(), .54)}
    H['cali1'] = cicekli(['dal1'], 340, 270, 5, None, 30, 1.0), .8; H['begonvil'] = cicekli(['dal1'], 340, 270, 6, ((206, 46, 120), 150, 9), 30, 1.0), .8; H['sardunya'] = cicekli(['dal1'], 256, 230, 7, ((214, 40, 34), 70, 11), 18, .95), .4
    paketle('esy_yaprak_kes', 1024, H, True)
def isik_atlasi():
    n = 128; y, x = np.mgrid[0:n, 0:n]/n; g = np.exp(-((x-.5)**2+(y-.5)**2)*5)[..., None]; H = {'fener': (rk('fff1c4')*g+rk('e0a858')*(1-g), .2)}
    for a, r in (('l_kirmizi', 'ff3a24'), ('l_sari', 'ffb52a'), ('l_yesil', '35e07a')): m = np.hypot(x-.5, y-.5)*2; b = rk(r)*(.75+.35*np.exp(-m**2*2))[..., None]*(.88+.12*np.sin(x*60)*np.sin(y*60))[..., None]; H[a] = b[::2, ::2], .1
    H['ampul'] = np.ones((32, 32, 3))*rk('ffe2a0'), .1; paketle('esy_isik', 256, H)
if __name__ == '__main__':
    sec = sys.argv[1:]; y = KOK+'/Tools/blender/esy_atlas.json'
    if sec and os.path.exists(y): KAY.update(json.load(open(y)))
    for ad, f in (('atlas', malzeme_atlasi), ('cam', cam_atlasi), ('baski', baski_atlasi), ('ph', ph_atlasi), ('yaprak', yaprak_atlasi), ('isik', isik_atlasi)):
        if not sec or ad in sec: f()
    json.dump({k: {a: (round(b, 6) if isinstance(b, float) else b) for a, b in v.items()} for k, v in sorted(KAY.items())}, open(y, 'w'), ensure_ascii=False, indent=0)
