#!/usr/bin/env python3
"""Almancı Simulator - efekt ve müzik üreticisi.

Bütün sesler burada sıfırdan sentezlenir; dış örnek (sample) kullanılmaz, ezgiler özgündür.

    python3 efekt_muzik.py                 hepsini üretir
    python3 efekt_muzik.py menu korna      yalnız adı verilenleri üretir
    python3 efekt_muzik.py --denetle       üretilmiş ogg'leri ölçer (LUFS, tepe, döngü dikişi)

Gereken: numpy, scipy, numba, ffmpeg (libvorbis).

Döngüler "dairesel" kurulur: her nota ve yankı kuyruğu parçanın sonundan başına sarar, süzgeçler
dairesel FFT ile uygulanır. Bu yüzden döngü noktasında kesik kuyruk ya da sıçrama olmaz.
"""
import json, os, re, subprocess, sys, tempfile, time, zlib
os.environ.setdefault("NUMBA_NUM_THREADS", "2")
import numpy as np
from numba import njit
from scipy import fft as sfft
from scipy.ndimage import gaussian_filter1d as _gauss, maximum_filter1d
from scipy.signal import lfilter, butter, sosfilt, fftconvolve

SR = 44100
KOK = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
EFEKT = os.path.join(KOK, "Assets/Resources/Efekt")
MUZIK = os.path.join(KOK, "Assets/Resources/Muzik")
VERI = os.path.join(KOK, "Assets/Resources/Data")

R = np.random.default_rng(1)          # her ses kendi adıyla yeniden tohumlanır (bkz. main)


# ---------------------------------------------------------------- temel araçlar
def gaussian_filter1d(x, sigma, mode="nearest"):
    """Geniş çekirdekte FFT kullanan Gauss yumuşatma (scipy'ninki uzun çekirdekte çok yavaş)."""
    if sigma < 40:
        return _gauss(x, sigma, mode=mode)
    r = int(4 * sigma)
    k = np.exp(-.5 * (np.arange(-r, r + 1) / sigma) ** 2)
    pad = {"nearest": "edge", "constant": "constant", "wrap": "wrap"}[mode]
    x = np.asarray(x, float)
    return fftconvolve(np.pad(x, (r, r), mode=pad), k / k.sum(), "valid")


def db(x):
    return 10.0 ** (x / 20.0)


def hz(midi):
    return 440.0 * 2.0 ** ((np.asarray(midi, float) - 69.0) / 12.0)


def sn(t):
    return int(round(t * SR))


def zaman(sure):
    return np.arange(sn(sure)) / SR


def suz(x, tur, f, derece=2):
    return sosfilt(butter(derece, f, tur, fs=SR, output="sos"), x)


def tepe_suz(x, f, q):
    """Tepe kazancı 1 olan bant geçiren (rezonatör)."""
    w = 2 * np.pi * f / SR
    a = np.sin(w) / (2 * q)
    return lfilter([a / (1 + a), 0, -a / (1 + a)], [1, -2 * np.cos(w) / (1 + a), (1 - a) / (1 + a)], x)


def kenar(x, bas=0.001, son=0.01):
    x = x.copy()
    a, b = max(2, sn(bas)), max(2, sn(son))
    x[:a] *= 0.5 - 0.5 * np.cos(np.pi * np.arange(a) / a)
    x[-b:] *= 0.5 + 0.5 * np.cos(np.pi * np.arange(1, b + 1) / b)
    return x


def topla(parcalar, sure=None):
    """[(t, dizi, kazanç)] -> tek dizi"""
    parcalar = [(max(0.0, t), x, g) for t, x, g in parcalar]
    n = max(sn(t) + len(x) for t, x, _ in parcalar)
    if sure:
        n = max(n, sn(sure))
    y = np.zeros(n)
    for t, x, g in parcalar:
        i = sn(t)
        y[i:i + len(x)] += x * g
    return y[:sn(sure)] if sure else y


def yavas(n, f, genlik=1.0, daire=False):
    """Yavaş gezinen, düzgün rastgele eğri (yaklaşık birim varyans)."""
    m = max(4, int(np.ceil(n / SR * f)) + (0 if daire else 4))
    p = R.standard_normal(m)
    p = p - (p.mean() if daire else 0)
    if daire:
        xp = np.arange(-3, m + 4)
        yp = p[xp % m]
        x = np.arange(n) * m / n
    else:
        xp = np.arange(m)
        yp = p
        x = np.arange(n) * f / SR
    from scipy.interpolate import CubicSpline
    return genlik * CubicSpline(xp, yp)(x)


def gurultu(n, egri):
    """Tayfı egri(f) olan gürültü; dairesel, yani kendiliğinden kusursuz döngü."""
    f = sfft.rfftfreq(n, 1 / SR)
    X = egri(np.maximum(f, 1.0)) * (R.standard_normal(len(f)) + 1j * R.standard_normal(len(f)))
    X[0] = 0
    x = sfft.irfft(X, n)
    return x / (np.std(x) + 1e-12)


def bant(alt, ust, egim=2):
    return lambda f: 1 / np.sqrt((1 + (alt / f) ** (2 * egim)) * (1 + (f / ust) ** (2 * egim)))


def esitle(x, *islem):
    """Dairesel (döngü bozmayan) ekolayzır. islem: ('hp',f) ('lp',f) ('tepe',f,dB,q) ('raf',f,dB)"""
    n = x.shape[-1]
    f = np.maximum(sfft.rfftfreq(n, 1 / SR), 1.0)
    h = np.ones(len(f))
    for i in islem:
        if i[0] == "hp":
            h /= np.sqrt(1 + (i[1] / f) ** 4)
        elif i[0] == "lp":
            h /= np.sqrt(1 + (f / i[1]) ** 4)
        elif i[0] == "tepe":
            h *= db(i[2] * np.exp(-0.5 * (np.log2(f / i[1]) * i[3] * 1.6) ** 2))
        elif i[0] == "raf":
            h *= db(i[2] / (1 + (i[1] / f) ** 2))
    return sfft.irfft(sfft.rfft(x, axis=-1) * h, n, axis=-1)


def k_agirlik(x):
    y = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, 0.73248077421585], x)
    return lfilter([1, -2, 1], [1, -1.99004745483398, 0.99007225036621], y)


def lufs(x):
    """BS.1770 kapılı tümleşik gürlük (44.1k'da 48k katsayıları: sapma ~0.1 dB)."""
    x = np.atleast_2d(x)
    g = sum(k_agirlik(c) ** 2 for c in x)
    n, h = sn(0.4), sn(0.1)
    if len(g) < n:
        g = np.pad(g, (0, n - len(g)))
    c = np.concatenate([[0], np.cumsum(g)])
    i = np.arange(0, len(g) - n + 1, h)
    e = np.maximum((c[i + n] - c[i]) / n, 1e-12)
    l = -0.691 + 10 * np.log10(e)
    m = l > -70
    if not m.any():
        return -99.0
    r = -0.691 + 10 * np.log10(e[m].mean()) - 10
    return -0.691 + 10 * np.log10(e[m & (l > r)].mean())


# ---------------------------------------------------------------- numba çekirdekleri
@njit(cache=True, fastmath=True)
def _tel(exc, d, g, s):
    """Kesirli gecikmeli tel (dalga kılavuzu). d: gecikme (örnek), g: tur kazancı, s: sönüm süzgeci."""
    M = 8192
    b = np.zeros(M)
    y = np.empty(len(exc))
    v1 = 0.0
    for n in range(len(exc)):
        D = d[n] - s
        k = int(D)
        f = D - k
        a0 = b[(n - k + 1) % M]
        a1 = b[(n - k) % M]
        a2 = b[(n - k - 1) % M]
        a3 = b[(n - k - 2) % M]
        v = (-f * (f - 1) * (f - 2) / 6 * a0 + (f + 1) * (f - 1) * (f - 2) / 2 * a1
             - (f + 1) * f * (f - 2) / 2 * a2 + (f + 1) * f * (f - 1) / 6 * a3)
        o = exc[n] + g[n] * ((1 - s) * v + s * v1)
        v1 = v
        b[n % M] = o
        y[n] = o
    return y


@njit(cache=True, fastmath=True)
def _testere(f, faz):
    """polyBLEP testere (örtüşmesi bastırılmış)."""
    y = np.empty(len(f))
    p = faz
    for n in range(len(f)):
        dt = f[n]
        p += dt
        if p >= 1:
            p -= 1
        v = 2 * p - 1
        if p < dt:
            t = p / dt
            v -= t + t - t * t - 1
        elif p > 1 - dt:
            t = (p - 1) / dt
            v -= t * t + t + t + 1
        y[n] = v
    return y


@njit(cache=True, fastmath=True)
def _svf(x, fc, q):
    """Zamanla değişen alçak geçiren (TPT durum değişkenli)."""
    y = np.empty(len(x))
    a = b = 0.0
    k = 1.0 / q
    for n in range(len(x)):
        g = np.tan(np.pi * min(fc[n], 18000.0) / 44100.0)
        h = 1 / (1 + g * (g + k))
        v1 = h * (a + g * (x[n] - b))
        v2 = b + g * v1
        a = 2 * v1 - a
        b = 2 * v2 - b
        y[n] = v2
    return y


@njit(cache=True, fastmath=True)
def _izle(x, at, bi):
    y = np.empty(len(x))
    e = 0.0
    for n in range(len(x)):
        c = at if x[n] > e else bi
        e = c * e + (1 - c) * x[n]
        y[n] = e
    return y


@njit(cache=True, fastmath=True)
def _harmonik(faz, tablo, adim):
    """Toplamsal sentez. faz: tur cinsinden, tablo[k,m]: k+1. harmoniğin seyrek genliği."""
    n = len(faz)
    y = np.zeros(n)
    for k in range(tablo.shape[0]):
        if tablo[k].max() < 1e-5:
            continue
        w = 2 * np.pi * (k + 1)
        for i in range(n):
            j = i // adim
            f = (i - j * adim) / adim
            a = tablo[k, j] * (1 - f) + tablo[k, j + 1] * f
            if a > 1e-6:
                y[i] += a * np.sin(w * faz[i])
    return y


def harmonik(f0, zarf, H, kmax=40, parlak=0.0):
    """f0(t), zarf(t), H(k, f) -> genlik. parlak: zarf düştükçe üst harmonikler fazla düşer."""
    n = len(f0)
    ad = 64
    i = np.minimum(np.arange(0, n + 2 * ad, ad), n - 1)
    fs, zs = f0[i], np.maximum(zarf[i], 0)
    kmax = max(1, min(kmax, int(17000 / max(20.0, np.percentile(f0, 5)))))
    k = np.arange(1, kmax + 1)[:, None]
    fk = k * fs[None]
    t = H(k, fk) * zs[None] ** (1 + parlak * np.log2(k))
    t = t * np.clip((18500 - fk) / 3000, 0, 1)
    return _harmonik(np.cumsum(f0) / SR + R.random(), t.astype(float), ad)


def formant(fs, *fl):
    """Formant tepeleri: (f, bant genişliği, kazanç)"""
    y = 0.0
    for f, b, g in fl:
        y = y + g / (1 + ((fs - f) / (b / 2)) ** 2)
    return y


# ---------------------------------------------------------------- nota yazımı
DIZI = {
    "hicaz": [0, 1, 4, 5, 7, 8, 10],
    "kurdi": [0, 1, 3, 5, 7, 8, 10],
    "ussak": [0, 1.5, 3, 5, 7, 8, 10],
    "minor": [0, 2, 3, 5, 7, 8, 10],
    "major": [0, 2, 4, 5, 7, 9, 11],
}


def perde(dizi, d):
    s = DIZI[dizi]
    return s[(d - 1) % 7] + 12 * ((d - 1) // 7)


def oku(metin, dizi, karar, olcu=4.0):
    """'5:.5^ 4:1~ r:1 | ...' -> nota listesi. ^ çarpma, ~ titreşim, / kaydırma, * vurgu, , kesik, t tezene titretme, #/b arıza"""
    out = []
    t = 0.0
    for no, o in enumerate(metin.strip().strip("|").split("|")):
        t0 = t
        for tk in o.split():
            m = re.fullmatch(r"(r|-?\d+)([#b]?):([\d.]+)([\^~/*,t]*)", tk)
            assert m, f"nota okunamadı: {tk!r}"
            sure = float(m[3])
            if m[1] != "r":
                d = int(m[1])
                p = karar + perde(dizi, d) + {"#": 1, "b": -1, "": 0}[m[2]]
                ust = karar + perde(dizi, d + 1)
                if ust - p < 0.9:
                    ust = p + 1
                out.append(dict(t=t, sure=sure, p=p, ust=ust, m=m[4], v=0.8, bas=abs(t - t0) < 1e-6))
            t += sure
        assert abs(t - t0 - olcu) < 1e-6, f"ölçü {no + 1} toplamı {t - t0}, beklenen {olcu}: {o}"
    return out


def insani(notalar, spb, t0=0.0, sapma=0.006, sallan=0.0, guc=0.08):
    """Vuruşu saniyeye çevirir; zamanlama ve şiddet insan elinden çıkmış gibi oynar."""
    out = []
    kay = 0.0
    for a in notalar:
        b = dict(a)
        kesir = a["t"] % 1.0
        kay = 0.6 * kay + R.normal(0, sapma)               # el bir anda değil, yavaş yavaş kayar
        t = a["t"] + (sallan if abs(kesir - 0.5) < 0.01 else 0)
        b["t"] = t0 + t * spb + kay
        b["sure"] = a["sure"] * spb
        v = 0.80 + (0.12 if a.get("bas") else 0) - (0.10 if kesir > 0.01 else 0) - (0.06 if (kesir * 2) % 1 > 0.01 else 0)
        b["v"] = float(np.clip(v + (0.15 if "*" in a["m"] else 0) + R.normal(0, guc), 0.35, 1.1))
        out.append(b)
    ilk = min(b["t"] for b in out)
    return out, ilk


# ---------------------------------------------------------------- çalgılar
def govde(x, modlar, kuru=0.5):
    y = kuru * x
    for f, q, g in modlar:
        y = y + g * tepe_suz(x, f, q)
    return y


SAZ = [(185, 5, 1.0), (290, 6, .9), (430, 6, .8), (640, 5, .7), (980, 5, .8), (1500, 4, .8), (2400, 3, .7), (3700, 3, .5)]
UD = [(110, 5, 1.2), (190, 5, 1.2), (310, 5, 1.0), (480, 5, .7), (750, 4, .5), (1200, 4, .35), (2200, 3, .2)]
KANUN = [(260, 5, .7), (520, 5, .8), (900, 4, .9), (1700, 4, .9), (3000, 3, .8), (4800, 3, .5)]


def tel(notalar, kuyruk=2.0, t60=2.6, s=0.18, parlak=5200, mizrap=0.13, tahta=0.25, gur=0.35, detune=0.0, bagli=True,
        titre_hz=11.5):
    """Tek telde kesintisiz icra: tezene vuruşu, çarpma, çekme, boğma. Notalar saniye cinsinden, t>=0."""
    n = sn(max(a["t"] + a["sure"] for a in notalar) + kuyruk)
    p = np.full(n, notalar[0]["p"], float)
    exc = np.zeros(n + SR // 5)
    disi = np.zeros(n + SR // 5)
    T = np.full(n, t60)
    vur = []
    for k, a in enumerate(notalar):
        i = max(0, sn(a["t"]))
        j = sn(notalar[k + 1]["t"]) if k + 1 < len(notalar) else n
        son = sn(a["t"] + a["sure"])
        p[i:j] = a["p"]
        L = max(1, j - i)
        if "~" in a["m"]:
            tt = np.arange(L) / SR
            p[i:j] += 0.13 * np.clip((tt - 0.12) / 0.3, 0, 1) * (1 - np.cos(2 * np.pi * (5.3 + R.normal(0, .3)) * tt)) * np.exp(-tt * 0.7)
        if "/" in a["m"] and k:
            m = min(L, sn(0.09))
            p[i:i + m] = np.interp(np.arange(m), [0, m * .75, m], [notalar[k - 1]["p"], a["p"], a["p"]])
        if "t" in a["m"]:
            adet = max(2, int(round(a["sure"] * titre_hz)))
            for q in range(adet):
                vur.append((i + int(L * q / adet) + int(R.normal(0, 60)) * (q > 0), a["v"] * (0.95 if q % 2 == 0 else 0.68) * (0.8 + 0.2 * q / adet), a["p"], q % 2))
        else:
            vur.append((i, a["v"], a["p"], k % 2))
        if "^" in a["m"]:
            c = min(sn(0.052 + R.normal(0, .005)), L // 2)
            c0 = min(sn(0.004), c // 3)
            p[i + c0:i + c] = a["ust"]
            vur.append((i + c, a["v"] * 0.38, a["p"], 2))
        if "," in a["m"]:
            T[min(n, i + int(L * .45)):j] = 0.07
        elif j - son > sn(0.03):
            T[son:j] = 0.12
        if not bagli and k + 1 < len(notalar):
            T[max(i, j - sn(0.012)):j] = 0.05
    vur = [v for v in vur if 0 <= v[0] < n]
    for i, v, pp, yon in vur:
        P = SR / hz(pp + detune)
        m = int(P * 1.6) + 60
        e = np.zeros(m)
        be = mizrap * (1 + R.normal(0, .12))
        e[4] += 1.0
        e[min(m - 1, 4 + int(P * be))] -= 0.92
        w = int(P * .95)
        e[4:4 + w] += gur * R.standard_normal(w) * np.hanning(w) * 0.42
        fc = min(16000, parlak * (0.35 + 0.8 * v) * (1.0 if yon == 0 else 0.82 if yon == 1 else 0.35))
        c = np.exp(-2 * np.pi * fc / SR)
        e = lfilter([1 - c], [1, -c], lfilter([1 - c], [1, -c], e))
        e /= np.sqrt((e ** 2).sum()) + 1e-9
        exc[i:i + m] += e * v * np.sqrt(P) * 0.12
        if tahta and yon != 2:
            q = sn(0.012)
            disi[i:i + q] += tahta * v * 0.10 * R.standard_normal(q) * np.exp(-np.arange(q) / (SR * 0.0022)) * np.minimum(1, np.arange(q) / 25)
    p = gaussian_filter1d(p, SR * 0.0016, mode="nearest")
    d = SR / hz(p + detune)
    T = np.maximum(gaussian_filter1d(T, SR * 0.002, mode="nearest"), .02) * (hz(p) / 300.0) ** -0.35
    g = 10 ** (-3 * d / (SR * T))
    y = _tel(exc[:n], d, g, s)
    y = y + tepe_suz(disi[:n], 1900, 1.1) * 2 + 0.4 * suz(disi[:n], "highpass", 3500)
    return kenar(y, 0.0005, 0.08)


def baglama(notalar, detune=0.045, bam=0.35, kuyruk=2.2, sert=0.0, **k):
    """Çift telli bağlama; bam: bir oktav pes telin payı."""
    a = tel(notalar, kuyruk, detune=-detune, **k)
    b = tel(notalar, kuyruk, detune=+detune, **k)
    y = a + 0.9 * np.roll(b, sn(0.0011))
    if bam:
        pes = [dict(x, p=x["p"] - 12, ust=x["ust"] - 12) for x in notalar]
        y = y + bam * np.roll(tel(pes, kuyruk, detune=0.02, **{**k, "tahta": 0}), sn(0.0022))
    y = govde(y, SAZ, 0.45)
    if sert:                                           # elektro bağlama: hafif doyum
        y = y / (np.percentile(np.abs(y), 99.5) + 1e-9)
        y = np.tanh(y * (1 + 3 * sert) + 0.12) - np.tanh(0.12)
        y = suz(suz(y, "lowpass", 6500), "highpass", 140)
    return y


def nefes(notalar, tur, kuyruk=0.35, kaydir=0.045):
    """Üflemeli icra: legato, çarpma, gecikmeli vibrato, nefes gürültüsü."""
    n = sn(max(a["t"] + a["sure"] for a in notalar) + kuyruk)
    p = np.full(n, float(notalar[0]["p"]))
    z = np.zeros(n)
    vib = np.zeros(n)
    for k, a in enumerate(notalar):
        i = max(0, sn(a["t"]))
        j = sn(notalar[k + 1]["t"]) if k + 1 < len(notalar) else n
        son = min(j, sn(a["t"] + a["sure"] * (0.55 if "," in a["m"] else 1.0)))
        L = son - i
        if L < 8:
            continue
        p[i:j] = a["p"]
        bosluk = k == 0 or a["t"] - (notalar[k - 1]["t"] + notalar[k - 1]["sure"]) > 0.04
        if bosluk and tur in ("klarnet", "zurna", "ney"):
            m = min(L // 2, sn(0.09))
            p[i:i + m] -= {"klarnet": 0.9, "zurna": 0.5, "ney": 0.6}[tur] * (1 - np.arange(m) / m) ** 1.6
        elif "/" in a["m"] or (tur == "klarnet" and a["sure"] > 0.4 and R.random() < 0.6):
            m = min(L // 2, sn(kaydir * 2.4))
            p[i:i + m] = notalar[k - 1]["p"] + (a["p"] - notalar[k - 1]["p"]) * (0.5 - 0.5 * np.cos(np.pi * np.arange(m) / m))
        if "^" in a["m"]:
            c = min(sn(0.055), L // 2)
            p[i + sn(0.012):i + c] = a["ust"]
        tt = np.arange(L) / SR
        z[i:son] = a["v"] * (0.86 + 0.14 * np.sin(np.pi * np.minimum(1, tt / max(0.2, L / SR)) ** 0.8))
        if not bosluk:                                  # dil vuruşu / parmak geçişi
            m = min(L, sn(0.022))
            z[i:i + m] *= 0.72 + 0.28 * np.arange(m) / m
        if L > sn(0.28):
            ger = 0.16 if "~" in a["m"] else 0.3
            der = {"klarnet": .34, "zurna": .22, "ney": .24, "akordeon": .05}[tur] * (1.0 if "~" in a["m"] else 0.45)
            vib[i:son] = der * np.clip((tt - ger) / 0.35, 0, 1)
    yum = {"klarnet": .010, "zurna": .006, "ney": .014, "akordeon": .003}[tur]
    p = gaussian_filter1d(p, SR * yum, mode="nearest")
    z = gaussian_filter1d(z, SR * {"klarnet": .012, "zurna": .007, "ney": .020, "akordeon": .010}[tur], mode="constant")
    vib = gaussian_filter1d(vib, SR * .03)
    hiz = {"klarnet": 5.6, "zurna": 6.2, "ney": 4.9, "akordeon": 5}[tur]
    lfo = np.sin(2 * np.pi * np.cumsum(hiz * (1 + 0.07 * yavas(n, 1.5))) / SR)
    f0 = hz(p + vib * lfo + 0.045 * yavas(n, 2.5))
    z = z * (1 + 0.35 * vib * np.roll(lfo, sn(.03))) * (1 + 0.04 * yavas(n, 9))
    z = np.maximum(z, 0)
    if tur == "klarnet":
        def H(k, f):
            tek = k % 2 == 1
            return np.where(tek, k ** -0.95, 0.10 * k ** -0.25) * (0.55 + formant(f, (1250, 900, .7), (3000, 1400, .5))) / (1 + (f / 5200) ** 2)
        y = harmonik(f0, z, H, 36, .35)
        h = suz(R.standard_normal(n), "bandpass", [1500, 7000], 1) * z ** 1.3 * 0.018
    elif tur == "zurna":
        def H(k, f):
            return k ** -0.35 * (0.18 + formant(f, (1050, 700, 1.0), (2700, 1100, .75), (4300, 1500, .28))) / (1 + (f / 6500) ** 3)
        y = harmonik(f0, z, H, 26, .22)
        h = suz(R.standard_normal(n), "bandpass", [1500, 6500], 1) * z * 0.02
    elif tur == "ney":
        def H(k, f):
            return np.select([k == 1, k == 2, k == 3, k == 4], [1.0, .42, .30, .07], .16 * k ** -1.2) / (1 + (f / 4500) ** 2)
        y = harmonik(f0, z, H, 14, .5)
        ham = suz(R.standard_normal(n), "bandpass", [350, 5200], 1) * z
        d = SR / f0
        ton = _tel(ham * .10, d, np.full(n, .93), .35)     # nefes borunun içinde çınlar
        h = .16 * ton + .035 * ham
    else:
        def H(k, f):
            return k ** -0.62 * (.5 + formant(f, (700, 700, .5), (1900, 1300, .5))) / (1 + (f / 5500) ** 2)
        y = 0
        for ce, g in ((-.075, .8), (0, 1), (.085, .8)):    # müzet akort
            y = y + g * harmonik(hz(p + ce), z, H, 30, .12)
        y = y + .5 * harmonik(hz(p - 12), z, H, 30, .12)
        h = 0
    return kenar(y + h, .002, .03)


def yayli(notalar, ses=7, kuyruk=.5, fc=3600, oktav=0.0, kaydir=.07, atak=.05):
    """Yaylı grubu: her sesin akordu, titreşimi, zamanlaması ayrı."""
    n = sn(max(a["t"] + a["sure"] for a in notalar) + kuyruk)
    y = np.zeros(n)
    for s in range(ses):
        gec = max(0, R.normal(.010, .010))
        p = np.full(n, float(notalar[0]["p"]))
        z = np.zeros(n)
        for k, a in enumerate(notalar):
            i = max(0, sn(a["t"] + gec))
            j = sn(notalar[k + 1]["t"] + gec) if k + 1 < len(notalar) else n
            son = min(j, n, sn(a["t"] + a["sure"] * (.5 if "," in a["m"] else 1) + gec))
            if son - i < 8:
                continue
            p[i:min(j, n)] = a["p"]
            if "^" in a["m"]:
                p[i + sn(.015):i + min(sn(.075), (son - i) // 2)] = a["ust"]
            tt = np.arange(son - i) / SR
            z[i:son] = a["v"] * (.75 + .25 * np.minimum(1, tt / .25))
            if k and a["t"] - notalar[k - 1]["t"] - notalar[k - 1]["sure"] < .04:
                m = min(son - i, sn(.03))
                z[i:i + m] *= .7 + .3 * np.arange(m) / m
        p = gaussian_filter1d(p, SR * kaydir / 3.2, mode="nearest")
        z = gaussian_filter1d(z, SR * atak / 2, mode="constant")
        vib = .16 * np.sin(2 * np.pi * np.cumsum(5.4 + R.normal(0, .3) + .3 * yavas(n, 1)) / SR + R.random() * 6)
        f = hz(p + vib + R.normal(0, .06) + .03 * yavas(n, 2) - (12 if oktav and s % 3 == 2 else 0))
        y += _testere(f / SR, R.random()) * z * (1 + .05 * yavas(n, 7))
    y = suz(y, "lowpass", fc, 2)
    y = govde(y, [(290, 3, .5), (480, 3, .5), (1100, 2, .4), (2600, 2, .6)], .7)
    return kenar(suz(y, "highpass", 160), .003, .05) / ses


def piyano(p, v, sure, kuyruk=1.2):
    f = hz(p)
    n = sn(sure + kuyruk)
    t = np.arange(n) / SR
    B = 0.00032 * (f / 262) ** 1.3
    y = np.zeros(n)
    for k in range(1, 26):
        fk = k * f * np.sqrt(1 + B * k * k)
        if fk > 11000:
            break
        a = k ** -1.05 * np.exp(-(fk / (1100 + 2600 * v))) * abs(np.sin(np.pi * k / 8.2) + .15)
        T = 5.5 * (262 / f) ** .5 / (1 + .32 * (k - 1))
        for d in (-.18, .2):
            y += a * np.sin(2 * np.pi * (fk + d * k ** .5 * R.uniform(.6, 1.2)) * t + R.random() * 6) * (.7 * np.exp(-6.9 * t / (T * .35)) + .3 * np.exp(-6.9 * t / T))
    y *= np.minimum(1, t / .003)
    m = sn(.05)
    y[:m] += .05 * v * suz(R.standard_normal(m), "bandpass", [150, 900], 1) * np.exp(-np.arange(m) / (SR * .01)) * np.minimum(1, np.arange(m) / 60)
    son = sn(sure)
    y[son:] *= np.exp(-np.arange(n - son) / (SR * .16))
    return kenar(y * v, .0005, .05)


def zil_mod(f0, oran, T, g, sure, v=1.0, atak=.0004, saf=.004):
    """Kipsel (modal) vuruş: cam, çan, tahta, porselen."""
    t = zaman(sure)
    y = np.zeros(len(t))
    for o, tt, gg in zip(oran, T, g):
        f = f0 * o * (1 + R.normal(0, saf))
        if f < 19000:
            y += gg * (1 + R.normal(0, .15)) * np.sin(2 * np.pi * f * t + R.uniform(-.4, .4)) * np.exp(-6.9 * t / tt)
    return kenar(y * v * np.minimum(1, t / atak), .0003, min(.02, sure / 4))


# --- vurmalılar
def dum(v=1.0, f=92):
    t = zaman(.42)
    ff = f * (1 + .55 * np.exp(-t / .018))
    fz = 2 * np.pi * np.cumsum(ff) / SR
    y = np.sin(fz) * np.exp(-t / .105) + .5 * np.sin(fz * 2.27) * np.exp(-t / .05) + .28 * np.sin(fz * 3.6 + 1) * np.exp(-t / .03)
    y += .5 * suz(R.standard_normal(len(t)), "bandpass", [250, 1400], 1) * np.exp(-t / .009)
    return kenar(y * v * np.minimum(1, t / .0012), .0008, .05)


def tek(v=1.0, f=640, kis=1.0):
    t = zaman(.22)
    y = np.zeros(len(t))
    for o, T, g in ((1, .055, .55), (1.63, .05, .8), (2.31, .04, .9), (3.4, .03, .6), (4.9, .022, .45), (6.8, .015, .3)):
        y += g * np.sin(2 * np.pi * f * o * (1 + R.normal(0, .015)) * t + R.random() * 6) * np.exp(-t / (T * kis))
    y += .9 * suz(R.standard_normal(len(t)), "bandpass", [1800, 8500], 1) * np.exp(-t / .007)
    return kenar(y * .55 * v * np.minimum(1, t / .0006), .0004, .04)


def tokmak(v=1.0):
    """Davulun kalın yüzü."""
    t = zaman(.7)
    ff = 66 * (1 + .5 * np.exp(-t / .03) + R.normal(0, .008))
    fz = 2 * np.pi * np.cumsum(ff) / SR
    y = np.sin(fz) * np.exp(-t / .19) + .75 * np.sin(fz * 1.72) * np.exp(-t / .12) + .5 * np.sin(fz * 2.6 + .5) * np.exp(-t / .08) + .3 * np.sin(fz * 4.1 + 2) * np.exp(-t / .045)
    y += .75 * suz(R.standard_normal(len(t)), "bandpass", [180, 1100], 1) * np.exp(-t / .016)
    return kenar(np.tanh(1.3 * y * v) * np.minimum(1, t / .0012), .0006, .08)


def cubuk(v=1.0):
    """Davulun ince yüzü: çubuk şaklaması."""
    t = zaman(.16)
    y = .5 * np.sin(2 * np.pi * 310 * t) * np.exp(-t / .03) + .35 * np.sin(2 * np.pi * 540 * t + 1) * np.exp(-t / .02)
    y += 1.2 * suz(R.standard_normal(len(t)), "bandpass", [1300, 5200], 1) * (np.exp(-t / .010) + .25 * np.exp(-t / .04))
    return kenar(y * v * .7 * np.minimum(1, t / .0006), .0004, .03)


def kick(v=1.0):
    t = zaman(.36)
    fz = 2 * np.pi * np.cumsum(47 + 120 * np.exp(-t / .022) + 260 * np.exp(-t / .005)) / SR
    y = np.tanh(1.9 * np.sin(fz) * np.exp(-t / .13)) + .12 * suz(R.standard_normal(len(t)), "highpass", 2500) * np.exp(-t / .003)
    return kenar(y * v * np.minimum(1, t / .0008), .0005, .06)


def alkis_vurus(v=1.0, kisi=3, yay=.012):
    y = np.zeros(sn(.3))
    for _ in range(kisi):
        i = sn(abs(R.normal(0, yay)))
        n = sn(.11)
        t = np.arange(n) / SR
        fc = R.uniform(900, 1900)
        e = R.standard_normal(n) * np.exp(-t / R.uniform(.006, .014)) * np.minimum(1, t / .0008)
        y[i:i + n] += (tepe_suz(e, fc, 1.8) * 2.2 + .35 * suz(e, "highpass", 2500)) * R.uniform(.6, 1)
    return kenar(y * v / kisi ** .5, .0004, .03)


def zilli(v=1.0, T=.03, f=7000):
    t = zaman(min(.5, T * 7))
    y = suz(R.standard_normal(len(t)), "highpass", f, 3) * np.exp(-t / T)
    return kenar(y * v * np.minimum(1, t / .0008), .0004, .01)


def trampet(v=1.0):
    t = zaman(.25)
    y = .7 * np.sin(2 * np.pi * np.cumsum(185 * (1 + .3 * np.exp(-t / .01))) / SR) * np.exp(-t / .05)
    y += .9 * suz(R.standard_normal(len(t)), "bandpass", [900, 7500], 1) * np.exp(-t / .065)
    return kenar(y * v * np.minimum(1, t / .0008), .0005, .03)


def bas(p, v, sure, tur="parmak"):
    n = sn(sure + .12)
    f = np.full(n, float(hz(p)))
    t = np.arange(n) / SR
    if tur == "tekno":
        x = .6 * _testere(f / SR, R.random()) + .6 * _testere(f * 1.006 / SR, R.random()) + .5 * np.sin(2 * np.pi * np.cumsum(f) / SR)
        y = np.tanh(1.4 * _svf(x, 160 + 1700 * v * np.exp(-t / .075), 1.6))
        z = np.minimum(1, t / .003)
    elif tur == "tuba":
        z = np.minimum(1, t / .022) * (.6 + .4 * np.exp(-t / .09))
        f = f * (1 - .02 * np.exp(-t / .02))
        y = harmonik(f, z, lambda k, ff: k ** -.75 * (.35 + formant(ff, (260, 260, 1), (520, 400, .5))) / (1 + (ff / 1300) ** 2), 22, .4)
        y += .03 * suz(R.standard_normal(n), "bandpass", [200, 1500], 1) * np.exp(-t / .03)
        z = 1.0
    else:
        x = .75 * _testere(f / SR, R.random()) + .55 * np.sin(2 * np.pi * np.cumsum(f) / SR)
        y = _svf(x, 230 + 1500 * v * np.exp(-t / .06), .9)
        z = np.minimum(1, t / .004) * np.exp(-t / 1.1)
    son = sn(sure)
    y = y * z
    y[son:] *= np.exp(-np.arange(n - son) / (SR * .018))
    return kenar(y * v, .001, .02)


def pus(perdeler, sure, fc=1500, atak=.8, bir=1.2, ses=3):
    """Yumuşak zemin (pad)."""
    n = sn(sure + bir)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for p in perdeler:
        for _ in range(ses):
            y += _testere(hz(p + R.normal(0, .07) + .04 * yavas(n, .7)) / SR, R.random())
    z = np.minimum(1, t / atak) ** 1.3 * np.clip((sure + bir - t) / bir, 0, 1) ** 1.3
    return kenar(suz(y, "lowpass", fc, 2) * z / len(perdeler), .004, .05)


# ---------------------------------------------------------------- yankı ve karıştırma
def yanki_ir(t60, ilk=.012, parlak=1.0):
    n = sn(t60 * 1.15)
    t = np.arange(n) / SR
    out = []
    for _ in range(2):
        y = 0
        for lo, hi, m, g in ((90, 400, 1.05, .9), (400, 1800, 1.0, 1.0), (1800, 5000, .7, .8 * parlak), (5000, 11000, .42, .55 * parlak)):
            y = y + g * suz(R.standard_normal(n), "bandpass", [lo, hi], 1) * np.exp(-6.9 * t / (t60 * m))
        y *= np.clip((t - ilk) / .012, 0, 1)
        for _ in range(9):
            y[sn(ilk * .5 + R.random() * .045)] += R.choice([-1, 1]) * R.uniform(1.2, 2.6)
        out.append(kenar(y, .0005, .05))
    y = np.array(out)
    return y / np.sqrt((y ** 2).sum(axis=1).mean())


def odala(x, t60=.35, islak=.25, parlak=.8):
    """Tek atımlık mono efektlere küçük mekân."""
    ir = yanki_ir(t60, .004, parlak)[0]
    return topla([(0, x, 1.0), (0, fftconvolve(x, ir), islak)])


class Parca:
    """Dairesel çok kanallı karıştırıcı."""

    def __init__(self, vurus, bpm):
        self.spb = 60.0 / bpm
        self.sure = vurus * self.spb
        self.N = int(round(self.sure * SR))
        self.kanal = {}

    def koy(self, ad, x, t, g=1.0, pan=0.0):
        k = self.kanal.setdefault(ad, np.zeros((2, self.N)))
        a = (pan + 1) * np.pi / 4
        i = int(round(t * SR)) % self.N
        x = np.asarray(x)
        sol, sag = g * np.cos(a) * 1.414, g * np.sin(a) * 1.414
        b = 0
        while b < len(x):
            m = min(len(x) - b, self.N - i)
            k[0, i:i + m] += sol * x[b:b + m]
            k[1, i:i + m] += sag * x[b:b + m]
            b += m
            i = 0

    def ez(self, ad, calgi, metin, dizi, karar, vurus0, olcu=4.0, g=1.0, pan=0.0, sapma=.006, sallan=0.0, **k):
        """Ezgi: metni oku, insanileştir, çal, yerine koy."""
        nt, _ = insani(oku(metin, dizi, karar, olcu), self.spb, 0.1, sapma, sallan)
        self.koy(ad, calgi(nt, **k), vurus0 * self.spb - 0.1, g, pan)

    def karistir(self, ayar, yanki=(1.4, .014, .8), hedef=-18.0, sikistir=2.0, eq=()):
        """ayar: {kanal: (gürlük dB, yankı payı, [ekolayzır])} - kanallar önce gürlüğe göre eşitlenir."""
        kuru = np.zeros((2, self.N))
        islak = np.zeros((2, self.N))
        eksik = set(self.kanal) ^ set(ayar)
        assert not eksik, eksik
        for ad, (g, y, e) in ayar.items():
            x = self.kanal[ad]
            if e:
                x = esitle(x, *e)
            x = x * db(g - lufs(x))
            kuru += x
            islak += x * y
        ir = yanki_ir(*yanki)
        IR = np.zeros((2, self.N))
        m = min(ir.shape[1], self.N)
        IR[:, :m] = ir[:, :m]
        w = sfft.irfft(sfft.rfft(islak) * sfft.rfft(IR), self.N)
        w = esitle(w, ("hp", 220), ("lp", 8500))
        w = np.array([w[0] + .25 * w[1], w[1] + .25 * w[0]])
        y = esitle(kuru + w, ("hp", 32), *eq)
        return ustala(y, hedef, sikistir)


def ustala(y, hedef=-18.0, oran=2.0, tavan=-1.6):
    """Yapıştırıcı kompresör + gürlük + yumuşak sınırlayıcı; döngü korunur (iki tur işlenir, ikincisi alınır)."""
    N = y.shape[1]
    y = y * db(-18 - lufs(y))
    ik = np.tile(y, (1, 2))
    e = _izle(np.abs(k_agirlik(ik.mean(0))) ** 2, np.exp(-1 / (SR * .015)), np.exp(-1 / (SR * .18)))
    sv = 10 * np.log10(e + 1e-9)
    kaz = -np.maximum(0, sv + 19) * (1 - 1 / oran)
    ik = ik * db(gaussian_filter1d(kaz, SR * .004))
    for _ in range(3):
        z = ik[:, N:]
        ik = ik * db(hedef - lufs(z))
        T = db(tavan)
        tepe = maximum_filter1d(np.abs(ik).max(0), sn(.006), mode="wrap")
        ik = ik * gaussian_filter1d(np.minimum(1, T / np.maximum(tepe, 1e-9)), SR * .0015, mode="wrap")
    return np.clip(ik[:, N:], -.98, .98)


# ================================================================ MÜZİK
KANCA = """1:.5* 1:.25 1:.25 3:.5 4:.5 5:.75^ 4:.25 5:.5 r:.5 | 6:.5 5:.5 4:.5 3:.5 4:.75^ 3:.25 2:.5 r:.5
 | 1:.5* 1:.25 1:.25 3:.5 4:.5 5:.75^ 6:.25 7:.5 6:.5 | 5:.25 6:.25 5:.25 4:.25 3:.5 2:.5 1:.75* -2:.25 1:.5 r:.5"""


def m_menu():
    """130 BPM, 28 ölçü. Bağlama kancası -> tekno -> Alman bandosu (umpa) aynı ezgiyi majörden çalar -> bağlama geri alır."""
    P = Parca(112, 130)
    s = P.spb
    D = 62
    saz = dict(t60=1.5, parlak=6500, bam=.4)
    for b0, g in ((0, 1), (16, .95), (32, 1), (64, 1), (80, 1), (96, 1)):
        if b0 in (0, 64):
            P.ez("saz", baglama, KANCA, "hicaz", D, b0, g=g, pan=-.12, **saz)
        else:                                                # tekno bölümünde iki ayrı kayıt gibi: sol ve sağ
            P.ez("saz", baglama, KANCA, "hicaz", D, b0, g=.62 * g, pan=-.6, **saz)
            P.ez("saz", baglama, KANCA, "hicaz", D, b0, g=.62 * g, pan=.6, **{**saz, "mizrap": .17, "bam": .3})
    # karar teli: yanında tınlayan açık teller
    for b in list(range(0, 48, 4)) + list(range(64, 112, 4)):
        for q, p in enumerate((38, 45, 50)):
            P.koy("dem", tel([dict(t=.02, sure=1.7, p=p, ust=p + 1, m="", v=.6)], 1.0, t60=1.8, parlak=3000), b * s - .02 + q * .012 + R.normal(0, .003), 1, .2)
    # tekno bölümleri
    tekno = [(16, 48), (80, 111)]
    for a, z in tekno:
        for b in range(a, z):
            P.koy("kick", kick(R.normal(1, .02)), b * s)
            P.koy("hat", zilli(R.normal(.9, .08), .05), (b + .5) * s, 1, .25)
            for q in (.25, .75):
                P.koy("hat", zilli(R.normal(.4, .06), .018, 8500), (b + q) * s, 1, -.2)
            if b % 2 == 1:
                P.koy("alkis", alkis_vurus(1, 5, .007), b * s)
    for b in range(8, 16):                                   # girişte ayak vuruşu
        P.koy("kick", kick(.7), b * s, .7)
    for q in np.arange(14, 16, .25):
        P.koy("alkis", alkis_vurus(.35 + .3 * (q - 14), 3), q * s)
    kok = {0: 38, 1: 39, 2: 38, 3: 36}
    kor = {0: (62, 66, 69), 1: (63, 67, 70), 2: (62, 66, 69), 3: (60, 63, 67)}
    for a, z in tekno:
        for b in range(a, z):
            k = kok[(b // 4) % 4] if not ((b // 4) % 4 == 3 and b % 4 >= 2) else 38
            for q, v in ((.25, .75), (.5, 1), (.75, .8)):
                P.koy("bas", bas(k + (12 if q == .75 and b % 2 else 0), v * R.normal(.95, .04), s * .22, "tekno"), (b + q) * s)
        for o in range(a // 4, (z + 3) // 4):
            if o * 4 < a + (16 if a == 16 else 0):
                continue
            for q in (0, .75, 1.5, 2.5, 3.25):
                ak = kor[o % 4] if not (o % 4 == 3 and q >= 2) else kor[0]
                n = sn(.32)
                t = np.arange(n) / SR
                x = sum(_testere(np.full(n, hz(p + d)) / SR, R.random()) for p in ak for d in (-.11, 0, .1))
                x = _svf(x, 500 + 5200 * np.exp(-t / .09), .9) * np.exp(-t / .12)
                for pan in (-.6, .6):
                    P.koy("stab", kenar(x, .002, .05), (o * 4 + q) * s + (pan + .6) * .008, R.normal(1, .05), pan)
    # umpa bölümü: 48-80
    P.ez("akordeon", nefes, KANCA, "major", D + 12, 48, tur="akordeon", pan=.2, sapma=.008)
    P.ez("akordeon", nefes, "r:4 | r:4 | r:4 | 5:.5, 5:.5, 4:.5, 3:.5, 1:.5, r:.5 8:.5, r:.5", "major", D, 64, tur="akordeon", pan=.2)
    uk = {0: (38, 45), 1: (45, 40), 2: (38, 45), 3: (45, 38)}
    uh = {0: (38, 45), 1: (39, 46), 2: (38, 45), 3: (36, 38)}
    for b in range(48, 80):
        o = (b // 4) % 4
        tab = uk if b < 64 else uh
        if b % 2 == 0:
            P.koy("tuba", bas(tab[o][(b % 4) // 2], R.normal(.95, .05), s * .62, "tuba"), b * s + R.normal(.004, .005))
            P.koy("bando", kick(.8), b * s, .8)
        else:
            maj = {0: (62, 66, 69), 1: (61, 64, 67), 2: (62, 66, 69), 3: (62, 66, 69) if b % 4 == 3 else (61, 64, 67)}
            ak = maj[o] if b < 64 else kor[o] if o != 3 else kor[0]
            for q in (0, .5) if b % 8 == 7 else (0,):
                for p in ak:
                    x = nefes([dict(t=0, sure=s * .3, p=p, ust=p + 1, m="", v=.8)], "akordeon", .08)
                    P.koy("pah", x, (b + q) * s + R.normal(.003, .004), 1, -.3)
                P.koy("bando", trampet(R.normal(.55, .05)), (b + q) * s, 1, .1)
    # darbuka: umpanın ikinci yarısında kavgaya karışır, sonda dolduruş
    for b in range(64, 80, 2):
        for q, v, h in ((0, 1, dum), (.5, .8, tek), (1, .55, tek), (1.5, .8, tek), (1.25, .35, tek)):
            P.koy("darbuka", h(v * R.normal(1, .07)), (b + q) * s + R.normal(0, .004), 1, -.15)
    for a in (46, 78, 110):
        for i, q in enumerate(np.arange(0, 2, .25)):
            P.koy("darbuka", (dum if i in (0, 3, 6) else tek)(.6 + .05 * i), (a + q) * s, 1.1, -.15)
    for a in (15, 79):                                       # yükselen hışırtı
        n = sn(s * 2)
        t = np.arange(n) / n
        P.koy("hisirti", kenar(suz(R.standard_normal(n), "bandpass", [1500, 9000], 1) * t ** 2.5, .01, .02), (a - 1) * s)
    # emniyet: kick vurdukça bas ve stab geri çekilir (sidechain)
    env = np.ones(P.N)
    for a, z in tekno:
        for b in range(a, z):
            i = sn(b * s)
            m = min(sn(s * .8), P.N - i)
            env[i:i + m] = np.minimum(env[i:i + m], 1 - .8 * np.exp(-np.arange(m) / (SR * .07)))
    env = gaussian_filter1d(env, 60, mode="wrap")
    P.kanal["bas"] *= env
    P.kanal["stab"] *= env
    return P.karistir({
        "saz": (-19, .16, [("hp", 150), ("tepe", 2600, 2.5, 1)]), "dem": (-31, .15, [("hp", 80)]), "kick": (-21, .02, [("hp", 38)]),
        "hat": (-35, .06, [("hp", 4000)]), "alkis": (-28, .25, [("hp", 500)]), "bas": (-23.5, .02, [("hp", 45), ("tepe", 700, 3, 1)]), "stab": (-28, .3, [("hp", 300)]),
        "akordeon": (-19.5, .14, [("hp", 200)]), "pah": (-26.5, .14, [("hp", 250)]), "tuba": (-22, .1, [("tepe", 300, 3, 1)]), "bando": (-26, .1, []),
        "darbuka": (-24, .14, []), "hisirti": (-31, .3, [])}, yanki=(1.1, .012, .9), sikistir=1.3)


def makam_kalip(P, kanal, b0, b1, kalip, uzun=4, pan=0.0, sapma=.005, guc=1.0):
    """kalip: [(vuruş, şiddet, 'd'|'t'|'k')]"""
    for b in np.arange(b0, b1, uzun):
        for q, v, h in kalip:
            if b + q >= b1 or (v < .45 and R.random() < .18):
                continue
            x = dum(v * R.normal(1, .06), 92) if h == "d" else tek(v * R.normal(1, .08), 640 if h == "t" else 560, 1 if h == "t" else .7)
            P.koy(kanal, x, (b + q) * P.spb + R.normal(0, sapma), guc, pan)


MAKSUM = [(0, 1, "d"), (.5, .75, "t"), (1.25, .3, "k"), (1.5, .8, "t"), (1.75, .3, "k"), (2, .95, "d"), (2.5, .35, "k"), (2.75, .35, "k"), (3, .85, "t"), (3.5, .4, "k"), (3.75, .35, "k")]


def m_araba():
    """90'lar arabesk-pop: yaylı cevapları, elektro bağlama, darbuka + ritim makinesi. 104 BPM, 24 ölçü, La kürdi/hicaz."""
    P = Parca(96, 104)
    s = P.spb
    A = 57
    GIR = """8:.75* 7:.25 6:.5 7:.5 8:1.5^ r:.5 | 7:.75 6:.25 5:.5 6:.5 7:1.5^ r:.5 | 6:.75 5:.25 4:.5 5:.5 6:1^ 5:.5 4:.5 | 5:1~ 6:.5 5:.5 4:.5 3:.5 2:.5 r:.5"""
    CEV = """r:3 8:.25 9:.25 10:.25 9:.25 | r:3 7:.25 8:.25 9:.25 8:.25 | r:4 | r:2.5 7#:.5 8:.5 9:.5"""
    KITA = """1:.5 3:.5 5:1.5^ 6:.5 5:.5 4:.5 | 4:1~ 3:.5 4:.5 5:.5 4:.5 3:.5 2:.5 | 2:1^ 4:.5 3:.5 2:.5 3:.5 4:.5 5:.5 | 5:1.5^~ 3:.5 5:1t r:1
     | 6:.5 8:.5 8:1^ 7:.5 6:.5 5:.5 6:.5 | 6:.75 5:.25 4:1~ 5:.5 4:.5 3:.5 4:.5 | 5:1^ 4:.5 3:.5 2:.5 3:.5 2:.5 0#:.5 | 1:2~ r:.5 5:.5 6:.5 7:.5"""
    NAK = """10:1.5~ 9:.5 8:.5 7:.5 6:1 | 9:1.5~ 8:.5 7:.5 6:.5 5:1 | 8:.5 7:.5 8:.5 10:.5 12:2~ | 12:.5 11:.5 10:.5 11:.5 10:.5 9:.5 8:1
     | 10:.5* 10:.5 10:.5 9:.5 8:.5 7:.5 6:1 | 9:.5* 9:.5 9:.5 8:.5 7:.5 6:.5 5:1 | 5:.5 6:.5 7#:.5 8:.5 9:1~ 8:.5 7#:.5 | 7#:.5 8:.5 9:.5 7#:.5 5:2~"""
    for pan in (-.55, .55):
        P.ez("yayli", yayli, GIR, "kurdi", A + 12, 0, oktav=1, ses=5, pan=pan, sapma=.007)
    for pan in (-.55, .55):
        P.ez("yayli", yayli, NAK, "kurdi", A + 12, 48, oktav=1, ses=5, pan=pan, sapma=.007)
    for pan in (-.55, .55):
        P.ez("yayli", yayli, GIR, "kurdi", A + 12, 80, oktav=1, ses=5, pan=pan, sapma=.007)
    P.ez("elektro", baglama, CEV, "kurdi", A + 12, 0, sert=.5, t60=2.2, pan=.15)
    P.ez("elektro", baglama, KITA, "kurdi", A + 12, 16, sert=.5, t60=2.4, pan=.1, sallan=.02)
    P.ez("elektro", baglama, "r:4|r:4|r:4|r:2 5:.5 4:.5 3:.5 2:.5|r:4|r:4|r:4|r:2 5:.25 6:.25 7#:.25 8:.25 9:.5 8:.5", "kurdi", A + 12, 48, sert=.5, t60=2.2, pan=.15)
    P.ez("elektro", baglama, CEV, "kurdi", A + 12, 80, sert=.5, t60=2.2, pan=.15)
    # nakarata doğru karşı ezgi
    P.ez("karsi", yayli, "r:4|r:3 12:.5, 11:.5,|r:4|r:2 12:.5 10:.5 9:.5 8:.5|r:4|r:3 11:.5, 12:.5,|r:4|r:4", "kurdi", A + 12, 16, ses=5)
    AK = {"Am": (57, 60, 64, 45), "Gm": (55, 58, 62, 43), "F": (57, 60, 65, 41), "E": (56, 59, 64, 40), "Dm": (57, 62, 65, 38), "C": (55, 60, 64, 48)}
    dizi = "Am Gm F E Am Dm Gm C F Dm E Am F Gm Am Am F Gm E E Am Gm F E".split()
    for o, a in enumerate(dizi):
        *ak, kb = AK[a]
        P.koy("zemin", pus([p + 12 for p in ak], 4 * s, 2200, .12, .35), o * 4 * s)
        for q, v, d, y in ((0, 1, .7, 0), (.75, .7, .22, 0), (1.5, .85, .45, 12), (2, .95, .45, 0), (2.5, .7, .3, 7), (3, .8, .4, 12), (3.5, .75, .35, 0)):
            if y == 7:
                y = 7
            P.koy("bas", bas(kb + y - (12 if kb + y > 57 else 0), v * R.normal(1, .05), d * s), (o * 4 + q) * s + R.normal(0, .004))
        for q in (.5, 1.5, 2.5, 3.5):                      # ters vuruşta kuru gitar
            for i, p in enumerate(ak):
                P.koy("gitar", tel([dict(t=.01, sure=.16, p=p + 12, ust=p + 13, m=",", v=.6)], .2, t60=.8, parlak=5000), (o * 4 + q) * s - .01 + i * .006, 1, -.45)
        for q in range(4):
            if o >= 4:
                P.koy("makine", kick(.9) if q % 2 == 0 else trampet(.9), (o * 4 + q) * s, .9 if q % 2 == 0 else .7)
        for q in np.arange(0, 4, .5):
            P.koy("shaker", zilli(R.normal(.8 if q % 1 else .5, .06), .03, 6000), (o * 4 + q) * s + R.normal(0, .004), 1, .4)
    makam_kalip(P, "darbuka", 0, 96, MAKSUM, pan=-.2)
    for a in (14, 46, 78, 94):
        for i, q in enumerate(np.arange(0, 2, .25)):
            P.koy("darbuka", tek(.45 + .06 * i, 600 + 20 * i), (a + q) * s + R.normal(0, .003), 1, -.2)
    return P.karistir({
        "yayli": (-20, .3, [("hp", 180), ("tepe", 3000, 2, 1)]), "karsi": (-27, .35, [("hp", 300)]), "elektro": (-19.5, .22, [("hp", 160), ("tepe", 2200, 2, 1)]),
        "zemin": (-31, .3, [("hp", 200)]), "bas": (-23, .02, [("hp", 40), ("tepe", 800, 3, 1)]), "gitar": (-33, .2, [("hp", 300)]), "makine": (-26, .12, []),
        "shaker": (-39, .1, []), "darbuka": (-23.5, .16, [])}, yanki=(1.7, .018, .8), sikistir=1.3)


def m_mahalle():
    """Sakin gündüz: ud eşliği, bağlama, klarnet, hafif darbuka. 92 BPM, 24 ölçü, La uşşak."""
    P = Parca(96, 92)
    s = P.spb
    A1 = """5:1 5:.5 4:.5 5:.5 6:.5 5:1^ | 4:1 4:.5 3:.5 4:.5 5:.5 4:1^ | 3:.5 4:.5 5:.5 4:.5 3:.5 2:.5 3:1~ | 2:.5 3:.5 2:.5 1:.5 1:2~
     | 8:1 7:.5 6:.5 7:.5 6:.5 5:1^ | 6:1 5:.5 4:.5 5:.5 4:.5 3:1^ | 3:.5 4:.5 5:.5 4:.5 3:.5 4:.5 3:.5 2:.5 | 2:.5 3:.25 2:.25 1:1 1:1.5~ r:.5"""
    B1 = """5:1.5 6:.5 7:1 8:1~ | 7:1.5~ 6:.5 5:1 4:1 | 4:.5 5:.5 6:1^ 8:.5 7:.5 6:1~ | 5:3~ r:1
     | 8:1.5 7:.5 6:1 5:1~ | 5:1 6:.5 5:.5 4:.5 3:.5 5:1^ | 4:1 5:.5 4:.5 3:.5 2:.5 3:.5 2:.5 | 1:3~ r:1"""
    C1 = """5:1 5:.5 6:.5 7:.5 6:.5 5:1 | 4:1~ 5:.5 4:.5 3:.5 4:.5 4:1 | 3:1 5:.5 4:.5 3:.5 2:.5 3:1 | 2:.5 3:.5 2:.5 1:.5 1:2~
     | 8:1.5~ 7:.5 6:.5 7:.5 5:1 | 6:1.5~ 5:.5 4:.5 5:.5 3:1 | 3:.5 4:.5 5:.5 4:.5 3:1 2:1 | 2:.5 3:.25 2:.25 1:3~"""
    P.ez("saz", baglama, A1, "ussak", 69, 0, t60=2.0, parlak=4200, bam=.5, pan=-.15, sallan=.03, sapma=.009)
    P.ez("saz", baglama, C1, "ussak", 69, 64, t60=2.0, parlak=4200, bam=.5, pan=-.15, sallan=.03, sapma=.009)
    P.ez("klarnet", nefes, B1, "ussak", 69, 32, tur="klarnet", pan=.2, sapma=.012)
    P.ez("klarnet", nefes, C1, "ussak", 57, 64, tur="klarnet", pan=.25, sapma=.014, g=.6)
    P.ez("saz2", baglama, "r:4|r:3 5:.5 4:.5|r:4|r:1 1:.5 3:.5 5:.5 4:.5 3:.5 2:.5|r:4|r:4|r:4|r:1 1:.5 1:.5 3:.5 4:.5 5:.5 5:.5", "ussak", 69, 32, t60=2, parlak=3600, pan=-.3)
    AK = {"Am": (45, 52, 57, 60, 64), "Dm": (50, 57, 62, 65, 69), "C": (48, 55, 60, 64, 67), "G": (43, 55, 60, 62, 67), "F": (41, 53, 57, 60, 65)}
    dizi = "Am Dm C Am Am Dm C Am C G Dm Am F C Dm Am Am Dm C Am F Dm C Am".split()
    for o, a in enumerate(dizi):
        k = AK[a]
        for q, i, v in ((0, 0, .9), (.5, 2, .5), (1, 3, .6), (1.5, 4, .55), (2, 1, .7), (2.5, 3, .5), (3, 4, .6), (3.5, 2, .5)):
            p = k[i]
            x = govde(tel([dict(t=.01, sure=s * (2.2 if i < 2 else 1.4), p=p, ust=p + 1, m="", v=v * R.normal(1, .08))], .6, t60=1.5, parlak=2300, s=.35, gur=.15, tahta=.1, mizrap=.2), UD, .35)
            P.koy("ud", x, (o * 4 + q + (.03 if q % 1 else 0)) * s - .01 + R.normal(0, .007), 1, .3 if i > 2 else .1)
        for q, v, d in ((0, .9, 1.4), (2, .7, .9), (3.5, .5, .4)):
            P.koy("bas", bas(k[0] - (12 if k[0] > 47 else 0), v, d * s), (o * 4 + q) * s + R.normal(.003, .005))
    makam_kalip(P, "darbuka", 0, 96, [(0, .7, "d"), (1, .4, "t"), (1.5, .25, "k"), (2, .6, "d"), (2.5, .22, "k"), (3, .45, "t"), (3.5, .25, "k")], pan=-.1, sapma=.007)
    for q in np.arange(0, 96, .5):
        P.koy("shaker", zilli(R.normal(.7 if q % 1 else .4, .08), .035, 5500), (q + (.03 if q % 1 else 0)) * s + R.normal(0, .005), 1, .35)
    return P.karistir({
        "saz": (-19.5, .22, [("hp", 150)]), "saz2": (-28, .3, [("hp", 200)]), "klarnet": (-20, .28, [("hp", 180)]), "ud": (-22.5, .2, [("tepe", 1500, 2, 1)]),
        "bas": (-26, .03, [("hp", 40), ("tepe", 500, 3, 1)]), "darbuka": (-28.5, .2, []), "shaker": (-43, .1, [])}, yanki=(1.3, .014, .7), sikistir=1.6)


def m_gece():
    """Gece: ney, uzak pus, seyrek bağlama. 66 BPM, 16 ölçü, Re kürdi."""
    P = Parca(64, 66)
    s = P.spb
    NEY = """r:4 | r:2 5:1 6:1^ | 5:3~ 4:1 | 3:1.5 2:.5 1:2~ | r:1 1:1 3:1 4:1 | 4:2.5~ 5:.5 3:1 | 2:2~ 3:.5 2:.5 0:1 | 1:3.5~ r:.5
     | r:1 8:2~ 7:.5 6:.5 | 7:1.5~ 6:.5 5:2~ | 6:1 5:.5 4:.5 5:2~ | 4:1 3:1 2:1.5~ r:.5 | r:4 | r:1 5:1 4:.5 3:.5 4:1 | 3:1.5~ 2:.5 3:.5 2:.5 0:1 | 1:3.5~ r:.5"""
    P.ez("ney", nefes, NEY, "kurdi", 62, 0, tur="ney", sapma=.02, kaydir=.06, pan=.1)
    AK = {"Dm": (50, 57, 62, 65), "Gm": (43, 55, 62, 67), "Cm": (48, 55, 60, 63), "Eb": (51, 58, 63, 67), "Bb": (46, 58, 62, 65)}
    dizi = "Dm Dm Gm Dm Gm Gm Cm Dm Dm Bb Gm Eb Eb Gm Cm Dm".split()
    for o, a in enumerate(dizi):
        k = AK[a]
        P.koy("pus", pus((k[1], k[2], k[3], k[3] + 12 if o % 2 else k[2] + 12), 4 * s, 1100, 1.3, 1.6), o * 4 * s - .3, 1, 0)
        ar = ((0, 0, .8), (1, 2, .5), (1.5, 3, .5), (2, 1, .55), (3, 3, .45)) if o % 2 == 0 else ((0, 0, .75), (.5, 2, .4), (1, 3, .5), (2.5, 2, .45), (3, 1, .5), (3.5, 3, .4))
        for q, i, v in ar:
            p = k[i] + (12 if i > 1 else 0)
            P.koy("saz", baglama([dict(t=.02, sure=s * 2.5, p=p, ust=p + 1, m="", v=v * R.normal(1, .08))], bam=0, t60=3.2, parlak=2200, tahta=.08, gur=.15, mizrap=.24),
                  (o * 4 + q) * s - .02 + R.normal(0, .012), 1, -.35 + .2 * i)
        P.koy("bas", bas(k[0] - 12 if k[0] > 45 else k[0], .6, 3.2 * s), o * 4 * s)
    return P.karistir({"ney": (-19.5, .55, [("hp", 200)]), "pus": (-26, .3, [("hp", 130)]), "saz": (-22.5, .4, [("hp", 90)]), "bas": (-28, .05, [("tepe", 400, 3, 1)])},
                      yanki=(2.8, .025, .65), sikistir=1.5)


def m_halay():
    """Davul-zurna, 118 BPM sabit, 2/4, 128 vuruş. İlk vuruş tam t=0'da. Vuruş zamanları halay.json'a yazılır."""
    P = Parca(128, 118)
    s = P.spb
    A = """1:.5* 1:.5 3:.5 4:.5 5:.5 4:.5 5:1^ | 5:.5 6:.5 5:.5 4:.5 3:.5 4:.5 3:.5 2:.5 | 3:.5* 3:.5 4:.5 3:.5 2:.5 3:.5 2:.5 1:.5 | 2:.25 3:.25 2:.5 1:1 1:1.5~ 0:.5"""
    B = """5:1^* 5:.5 4:.5 5:.5 6:.5 7:1~ | 8:.5 7:.5 6:.5 7:.5 6:.5 5:.5 5:1^ | 4:.5* 5:.5 6:.5 5:.5 4:.5 3:.5 4:1^ | 3:.5 4:.5 3:.5 2:.5 1:2~"""
    C = """8:2~* 8:.5 9:.5 8:.5 7:.5 | 8:1^ 7:.5 6:.5 5:2~ | 6:.5* 7:.5 8:.5 7:.5 6:.5 5:.5 6:.5 5:.5 | 4:.5 5:.5 4:.5 3:.5 2:.5 3:.5 2:.5 1:.5"""
    C2 = """8:2~* 8:.5 9:.5 10:.5 9:.5 | 8:1^ 7:.5 6:.5 5:2~ | 6:.5* 7:.5 8:.5 7:.5 6:.5 5:.5 4:.5 3:.5 | 2:.25 3:.25 2:.5 1:1 1:2~"""
    A2 = """1:.5* 1:.25 1:.25 3:.5 4:.5 5:.5 4:.5 5:1^ | 5:.5 6:.5 5:.5 4:.5 3:.25 4:.25 3:.25 4:.25 3:.5 2:.5 | 3:.5* 3:.25 3:.25 4:.5 3:.5 2:.5 3:.5 2:.5 1:.5 | 2:.25 3:.25 2:.5 1:1 1:1.5~ 0:.5"""
    for i, m in enumerate((A, A, B, B, A2, C, C2, B)):
        P.ez("zurna", nefes, m, "ussak", 69, i * 16, tur="zurna", sapma=.005, pan=.12)
    # dem zurna: tek sesi tutar (nefes çevirerek)
    n = P.N + sn(.5)
    f = hz(57 + .05 * yavas(n, 2)) * 1.0
    dem = harmonik(f, np.ones(n) * (1 + .06 * yavas(n, 5)), lambda k, ff: k ** -.35 * (.18 + formant(ff, (1000, 700, 1), (2600, 1100, .6))) / (1 + (ff / 5500) ** 3), 30)
    m = sn(.5)
    r = np.linspace(0, 1, m)
    dem[:m] = dem[:m] * np.sin(r * np.pi / 2) + dem[P.N:P.N + m] * np.cos(r * np.pi / 2)
    P.koy("dem", dem[:P.N], 0, 1, -.35)
    basit = [(0, 1, "D"), (.5, .45, "c"), (1, .85, "D"), (1.5, .5, "c"), (1.75, .35, "c")]
    dolu = [(0, 1, "D"), (.25, .35, "c"), (.5, .6, "c"), (.75, .4, "c"), (1, .85, "D"), (1.25, .35, "c"), (1.5, .75, "D"), (1.75, .5, "c")]
    for b in range(0, 128, 2):
        bolum = b // 16
        kal = dolu if bolum >= 4 or b % 8 == 6 else basit
        for q, v, h in kal:
            t = (b + q) * s
            if h == "D":
                if q == int(q):
                    P.koy("tokmak", tokmak(v * R.normal(1, .03)), t, .78 if bolum < 2 else .88 if bolum < 4 else 1)                 # ana vuruşlar kaymaz
                else:
                    P.koy("tokmak", tokmak(v * .7), t + R.normal(0, .004))
                P.koy("cubuk", cubuk(v * .7), t + .002, 1, .15)
            else:
                P.koy("cubuk", cubuk(v * R.normal(1, .1)), t + R.normal(0, .005), 1, .15)
        if b % 16 == 14:
            for q in np.arange(1, 2, 1 / 6):
                P.koy("cubuk", cubuk(.5 + .3 * (q - 1)), (b + q) * s, 1, .15)
    for b in range(64, 128):
        P.koy("alkis", alkis_vurus(R.normal(.9, .1), 7, .014), b * s + .004, 1, R.uniform(-.4, .4))
    y = P.karistir({"zurna": (-19, .2, [("hp", 300), ("tepe", 3200, -2, 1)]), "dem": (-31, .2, [("hp", 180)]), "tokmak": (-20, .1, [("hp", 45), ("tepe", 180, 2, 1)]), "cubuk": (-25, .14, [("hp", 180)]),
                    "alkis": (-29, .25, [("hp", 400)])}, yanki=(.9, .010, .7), sikistir=1.25)
    os.makedirs(VERI, exist_ok=True)
    with open(os.path.join(VERI, "halay.json"), "w") as f:
        json.dump({"bpm": 118, "vuruslar": [round(i * s, 4) for i in range(128)], "sure": round(P.N / SR, 4)}, f)
    return y


def m_huzun():
    """Final: piyano + bağlama, sonda yaylı kabarması. 58 BPM, 16 ölçü, Re minör / La hicaz."""
    P = Parca(64, 58)
    s = P.spb
    EZ = """r:4 | r:4 | 1:1 3:.5 4:.5 5:2~ | 6:1.5^ 5:.5 4:.5 3:.5 4:1~ | 4:1 5:.5 4:.5 3:1 2:1~ | 2:.5 3:.5 2:2.5~ r:.5 | 1:1 3:.5 5:.5 8:2~ | 8:1^ 7:.5 6:.5 7:.5 6:.5 5:1~
     | 4:.5 5:.5 6:1^ 5:.5 4:.5 3:.5 2:.5 | 3:.5 2:.5 1:.5 0#:.5 1:2~ | 5:1 8:1.5~ 7:.5 6:.5 7:.5 | 7:1.5~ 6:.5 5:1 4:1 | 6:1.5^ 5:.5 4:1 3:.5 4:.5 | 7#:1^ 6:.5 7#:.5 6:.5 5:.5 5:1~ | 4:.5 3:.5 2:.5 3:.5 1:2~ | r:4"""
    P.ez("saz", baglama, EZ, "minor", 62, 0, t60=3.4, parlak=3300, bam=.45, tahta=.12, gur=.2, mizrap=.19, pan=-.12, sapma=.016)
    AK = {"Dm": (38, 50, 57, 62, 65), "Bb": (34, 46, 58, 62, 65), "Gm": (31, 43, 58, 62, 67), "A": (33, 45, 57, 61, 64), "F": (41, 53, 57, 60, 65), "C": (36, 48, 55, 60, 64)}
    dizi = [("Dm",), ("Bb", "A"), ("Dm",), ("Bb",), ("Gm",), ("A",), ("Dm",), ("Bb", "F"), ("Gm",), ("A", "Dm"), ("F",), ("C",), ("Gm",), ("A",), ("Gm", "Dm"), ("Dm",)]
    ust = "5:2 6:1 5:1 | 4:1.5 3:.5 2:2"
    for a in oku(ust, "minor", 74):
        P.koy("piyano", piyano(a["p"], .62 * R.normal(1, .06), a["sure"] * s * 1.2), a["t"] * s + R.normal(0, .012), 1.1, .2)
    for a in oku("5:1.5 4:.5 3:1 2:1", "minor", 74):
        P.koy("piyano", piyano(a["p"], .45, a["sure"] * s * 1.2), (60 + a["t"]) * s, 1, .2)
    for o, ak in enumerate(dizi):
        for h, a in enumerate(ak):
            k = AK[a]
            uz = 4 // len(ak)
            sirali = ((0, 0, .6), (0, 1, .5), (.5, 2, .38), (1, 3, .42), (1.5, 4, .45), (2, 3, .42), (2.5, 2, .36), (3, 4, .42), (3.5, 3, .36))
            din = .8 + .35 * np.exp(-((o - 12) / 3) ** 2)
            for q, i, v in sirali:
                if q < uz:
                    P.koy("piyano", piyano(k[i], v * din * R.normal(1, .07), (uz - q) * s * .98), (o * 4 + h * uz + q) * s + R.normal(.0, .009) + i * .002, 1, -.25 + .14 * i)
            if o >= 6:
                P.koy("pus", pus((k[2], k[3], k[4]), uz * s, 1700, .7, .9), (o * 4 + h * uz) * s - .1, .55 + .75 * np.exp(-((o - 12) / 2.6) ** 2))
    KEM = """r:4|r:4|r:4|r:4|r:4|r:4|r:4|r:4|r:4|r:4| 8:2~ 10:2~ | 9:3~ 8:1 | 8:2~ 6:2~ | 7#:2~ 9:1 7#:1 | 8:3.5~ r:.5 | r:4"""
    P.ez("yayli", yayli, KEM, "minor", 62, 0, ses=8, fc=2600, atak=.22, kaydir=.11, pan=.2)
    return P.karistir({"saz": (-19.5, .32, [("hp", 110)]), "piyano": (-20.5, .25, [("hp", 45)]), "pus": (-27.5, .4, [("hp", 160)]), "yayli": (-24, .45, [("hp", 180)])},
                      yanki=(2.6, .022, .7), sikistir=1.5)


def m_kahve_radyo():
    """Kahvedeki eski radyo: klarnet + kanun, 9/8 (2+2+2+3), La hicaz; dar bant, hışırtı, hafif dalgalanma."""
    P = Parca(216, 60 / .222)
    s = P.spb
    A = """5:2* 4:1 3:1 4:2^ 3:1 2:1 3:1 | 2:2 3:1 2:1 1:2 1:3~ | 5:2* 6:1 5:1 4:2^ 5:1 4:1 3:1 | 2:2 3:1 2:1 1:2 1:3~
     | 8:2^* 7:1 6:1 7:2^ 6:1 5:1 6:1 | 5:2 6:1 5:1 4:2 5:3~ | 4:1* 5:1 6:1 5:1 4:1 3:1 4:1 3:1 2:1 | 2:2 3:1 2:1 1:2 1:3~"""
    B = """1:2 3:2 5:2 5:3~ | 6:2^ 5:1 4:1 5:2 5:3~ | 6:1 7:1 8:2~ 7:1 6:1 5:3~ | 4:2^ 3:1 4:1 3:2 2:3~ | 5:6~ 4:1 3:1 2:1 | 3:2/ 4:2/ 5:2/ 4:3~ | 3:1 4:1 3:1 2:1 3:1 2:1 1:1 2:1 0:1 | 1:6~ r:3"""
    P.ez("klarnet", nefes, A, "hicaz", 69, 0, 9, tur="klarnet", sapma=.008)
    P.ez("klarnet", nefes, B, "hicaz", 69, 72, 9, tur="klarnet", sapma=.012)
    P.ez("klarnet", nefes, A, "hicaz", 69, 144, 9, tur="klarnet", sapma=.008)
    P.ez("kanun", lambda n: govde(tel(n, 1.2, t60=1.3, s=.1, parlak=8000, mizrap=.1) + tel(n, 1.2, t60=1.3, s=.1, parlak=8000, detune=.05), KANUN), A, "hicaz", 69, 0, 9)
    P.ez("kanun", lambda n: govde(tel(n, 1.2, t60=1.3, s=.1, parlak=8000, mizrap=.1) + tel(n, 1.2, t60=1.3, s=.1, parlak=8000, detune=.05), KANUN), A, "hicaz", 69, 144, 9)
    CV = "r:6 5:1 4:1 3:1 | r:6 4:1 3:1 2:1 | r:6 5:1 6:1 5:1 | r:6 2:1 1:1 0:1 | r:2 5:1 4:1 5:1 4:1 5:1 4:1 5:1 | r:9 | r:9 | r:4 1:1 3:1 5:1 4:1 2:1"
    P.ez("kanun", lambda n: govde(tel(n, 1.2, t60=1.3, s=.1, parlak=8000) + tel(n, 1.2, t60=1.3, s=.1, parlak=8000, detune=.05), KANUN), CV, "hicaz", 81, 72, 9, g=.8)
    kok = "A Bb A A A D Gm A A D D Bb A D Gm A A Bb A A A D Gm A".split()
    kk = {"A": 45, "Bb": 46, "D": 50, "Gm": 43}
    for o, a in enumerate(kok):
        for q, v, d in ((0, .9, 1.6), (2, .7, 1.4), (4, .75, 1.4), (6, .8, 2.2)):
            P.koy("bas", bas(kk[a] + (7 if q == 2 and a != "Gm" else 0), v, d * s), (o * 9 + q) * s + R.normal(0, .005))
    makam_kalip(P, "darbuka", 0, 216, [(0, 1, "d"), (1, .35, "k"), (2, .8, "t"), (3, .35, "k"), (4, .9, "d"), (5, .35, "k"), (6, .85, "t"), (7, .45, "k"), (8, .6, "t")], 9, sapma=.005)
    y = P.karistir({"klarnet": (-19, .25, []), "kanun": (-23, .2, []), "bas": (-23, .05, [("tepe", 500, 4, 1)]), "darbuka": (-23, .15, [])}, yanki=(1.0, .012, .7))
    # radyo: tek hoparlör, dar bant, doyum, uğultu, dalgalanma
    m = y.mean(0)
    N = P.N
    kay = 9 * yavas(N, .9, daire=True) + 1.5 * yavas(N, 6, daire=True)
    x = np.arange(N) + kay
    i = np.floor(x).astype(int)
    f = x - i
    m = m[i % N] * (1 - f) + m[(i + 1) % N] * f
    m = esitle(m, ("hp", 330), ("hp", 260), ("lp", 3300), ("lp", 4200), ("tepe", 1300, 5, 1.2), ("tepe", 520, 3, 2))
    m = m / np.abs(m).max()
    m = np.tanh(2.2 * m) * (1 + .05 * yavas(N, .5, daire=True))
    m = esitle(m, ("hp", 240), ("lp", 4300), ("tepe", 1300, 2, 1.2))
    his = gurultu(N, bant(500, 3600)) * (1 + .25 * yavas(N, .4, daire=True))
    t = np.arange(N) / SR
    ug = sum(a * np.sin(2 * np.pi * round(f * N / SR) * SR / N * t) for f, a in ((100, .5), (200, .5), (300, .3)))
    m = m / np.std(m) + .030 * his + .012 * ug
    oda = yanki_ir(.5, .006, .5)
    kutu = np.zeros((2, N))
    kutu[:, :oda.shape[1]] = oda
    w = sfft.irfft(sfft.rfft(m)[None] * sfft.rfft(kutu), N)
    return ustala(np.array([m + .16 * w[0], m + .16 * w[1]]), -18, 1.3)


# ================================================================ EFEKTLER
def motor(devir, sure, gaz):
    """Dört silindirli motor: ateşleme darbeleri + egzoz/gövde rezonansları + supap tıkırtısı. Dairesel."""
    N = sn(sure)
    cevrim = int(round(devir / 120 * sure))                 # iki turda bir çevrim, tam sayıda
    y = np.zeros(N)
    tik_ = np.zeros(N)
    sil = 1 + np.array([.10, -.07, .04, -.09])
    for c in range(cevrim):
        for k in range(4):
            t = ((c + (k + [0, .012, -.008, .006][k]) / 4) / cevrim * sure + R.normal(0, .0005 if gaz < .5 else .00018)) * SR
            L = int(SR * 120 / devir / 4 * 1.3)
            x = np.arange(L) / SR
            e = (np.exp(-x / .0045) - np.exp(-x / .0011)) * sil[k] * R.normal(1, .06) + .10 * R.standard_normal(L) * np.exp(-x / .005) * np.minimum(1, x / .001)
            i = (int(t) + np.arange(L)) % N
            np.add.at(y, i, e)
            tl = sn(.009)
            tx = np.arange(tl) / SR
            np.add.at(tik_, (int(t + SR * .004) + np.arange(tl)) % N, R.standard_normal(tl) * np.exp(-tx / .0016) * np.minimum(1, tx / .0005) * R.uniform(.5, 1))
    f = np.maximum(sfft.rfftfreq(N, 1 / SR), 1)
    h = .10 + formant(f, (62, 50, .45), (118, 60, .8), (205, 90, 1.0), (340, 130, 1.1), (560, 220, 1.0), (950, 420, .65 + .25 * gaz), (1700, 900, .30 + .12 * gaz))
    h = h * (np.maximum(f, 40) / 100) ** .6 / np.sqrt(1 + (f / (1500 + 2200 * gaz)) ** 4) / np.sqrt(1 + (45 / f) ** 4)
    y = sfft.irfft(sfft.rfft(y - y.mean()) * h, N)
    y /= np.std(y)
    y = np.tanh(y * (.55 + .35 * gaz))
    tik_ = esitle(tik_, ("hp", 1800), ("lp", 6000))
    hava = gurultu(N, bant(250, 1500)) * (1 + .15 * yavas(N, 6, daire=True))
    y = y + (.10 - .04 * gaz) * tik_ / np.std(tik_) + (.05 + .07 * gaz) * hava
    return esitle(y, ("hp", 45), ("lp", 7000))


def e_motor_rolanti():
    return motor(840, 3.0, .15) * (1 + 0.0)


def e_motor_devir():
    return motor(2400, 2.0, .8)


def e_fren():
    t = zaman(1.25)
    n = len(t)
    z = np.minimum(1, t / .05) * np.clip((1.25 - t) / .45, 0, 1) ** 1.4
    y = np.zeros(n)
    for f, g in ((780, .8), (1010, 1.0), (1330, .5), (1840, .25)):     # lastik ötmesi: birkaç kararsız kip
        ff = f * (1.04 - .13 * (t / 1.25) ** 1.5) * (1 + .012 * yavas(n, 40) + .02 * yavas(n, 7))
        fz = np.cumsum(ff) / SR
        am = np.clip(.75 + .4 * yavas(n, 18), .05, 2)
        y += g * am * (np.sin(2 * np.pi * fz) + .35 * np.sin(4 * np.pi * fz) + .12 * np.sin(6 * np.pi * fz))
    hs = suz(R.standard_normal(n), "bandpass", [350, 2600], 1)
    y = y / np.std(y) * .8 + .38 * hs / np.std(hs) * np.clip(1 + .3 * yavas(n, 25), .2, 2)
    k = suz(R.standard_normal(n), "lowpass", 160) * 1.2
    y = (y + k) * z
    return odala(suz(y, "lowpass", 5500), .35, .22, .5)


def korna_ses(sure, f=(415, 522), v=1.0, uzak=0.0):
    t = zaman(sure + .10)
    n = len(t)
    z = np.minimum(1, t / .012) * np.clip((sure + .05 - t) / .05, 0, 1)
    y = 0
    for ff in f:
        f0 = ff * (1 - .035 * np.exp(-t / .012) - .02 * np.clip((t - sure) / .05, 0, 1)) * (1 + .0012 * yavas(n, 20))
        y = y + harmonik(f0, z, lambda k, x: k ** -.55 * (.3 + formant(x, (1200, 900, 1), (2500, 1300, .8))) / (1 + (x / 5200) ** 3), 24, .15)
    y = np.tanh(y * .8)
    if uzak:
        y = suz(y, "lowpass", 6000 * (1 - uzak) + 900)
    return kenar(y * v, .002, .02)


def e_korna():
    return odala(korna_ses(.55), .5, .16, .6)


def e_korna_dugun():
    """Konvoy: 'düt - düt - dü-dü-düt' ; arkadaki arabalar biraz geç ve başka perdeden katılır."""
    vur = [(0, .26), (.42, .26), (.84, .12), (1.05, .12), (1.26, .34)]
    p = []
    for tek_, f, v, uz, tk in ((0, (415, 522), 1, 0, (0, 1)), (.035, (370, 466), .5, .45, (0, 1)), (.11, (494, 622), .36, .6, (1,)), (-.02, (330, 415), .30, .7, (1,))):
        for r in tk:
            for t, d in vur:
                p.append((.05 + r * 1.85 + t + tek_ + R.normal(0, .010), korna_ses(d * R.normal(1, .08), f, v, uz), 1))
    p.append((3.62, korna_ses(.85, (370, 466), .5, .4), 1))
    p.append((3.55, korna_ses(1.0, (415, 522), .9), 1))
    return odala(topla(p), .8, .20, .5)


def carpma(sure, modlar, gur_f, gur_T, v=1.0, gur=.8):
    """Genel darbe: alçak modlar + bant gürültüsü."""
    t = zaman(sure)
    y = sum(g * np.sin(2 * np.pi * f * t * (1 + .15 * np.exp(-t / .01)) + R.random()) * np.exp(-t / T) for f, T, g in modlar)
    y = y + gur * suz(R.standard_normal(len(t)), "bandpass", gur_f, 1) * np.exp(-t / gur_T)
    return kenar(y * v * np.minimum(1, t / .001), .0005, .03)


def e_kapi_araba():
    p = [(.0, carpma(.05, [(1900, .006, .3), (3100, .004, .2)], [1500, 6000], .004), .35),
         (.055, carpma(.45, [(68, .07, 1.0), (112, .06, .9), (190, .04, .7), (330, .025, .4)], [150, 1300], .022), 1.0),
         (.062, carpma(.12, [(780, .012, .4), (1450, .01, .3)], [900, 4500], .010), .45),
         (.098, carpma(.08, [(1250, .01, .3), (2300, .007, .2)], [1500, 5000], .006), .16)]
    return odala(topla(p), .28, .22, .5)


def e_kilit_bip():
    def bip(f):
        t = zaman(.075)
        return kenar(harmonik(np.full(len(t), f), np.ones(len(t)), lambda k, x: np.select([k == 1, k == 3], [1, .22], .06), 5), .004, .012)
    kl = lambda v: carpma(.12, [(160, .02, .8), (420, .012, .5), (1300, .006, .3)], [600, 3800], .008, v)
    return odala(topla([(0, bip(2150), .55), (.13, bip(2150), .55), (.02, kl(1), .8), (.045, kl(.7), .5), (.15, kl(.8), .55)]), .4, .2, .6)


def adim(i):
    ka = R.uniform(.9, 1.12)
    topuk = carpma(.13, [(105 * ka, .016, .35), (215 * ka, .012, .45), (420 * ka, .008, .4)], [350, 2600], .010, 1, 1.5)
    n = sn(.13)
    t = np.arange(n) / SR
    cakil = np.zeros(n)
    for _ in range(26):                                      # taban altında kum tanesi
        q = int(R.random() ** 1.3 * (n - 200))
        cakil[q:q + 90] += R.uniform(.1, .5) * R.standard_normal(90) * np.exp(-np.arange(90) / 22)
    cakil = suz(cakil, "bandpass", [1400, 6500], 1) * np.exp(-t / .05)
    burun = carpma(.09, [(170 * ka, .012, .3), (340 * ka, .009, .35)], [400, 3200], .009, .5, 1.2)
    return odala(topla([(0, topuk, 1), (.012, cakil, 1.5), (.062 + R.normal(0, .006), burun, .55)]), .2, .14, .5)


def bardak(v=1.0, ka=1.0, T=.35):
    """İnce belli bardağa kaşık değmesi (çay dolu: boğuk ama berrak)."""
    y = zil_mod(2350 * ka, [1, 1.52, 2.34, 3.31, 4.42, 5.6], np.array([1, .8, .6, .42, .3, .2]) * T, [.5, 1.0, .7, .45, .25, .12], T * 1.5, v, saf=.006)
    m = sn(.006)
    y[:m] += .25 * v * suz(R.standard_normal(m), "highpass", 4000) * np.exp(-np.arange(m) / 60) * np.minimum(1, np.arange(m) / 20)
    return y


def e_cay_kasik():
    p = []
    t = .02
    for i in range(11):                                      # karıştırma: tur başına iki değme, hız dalgalı
        p.append((t, bardak(R.uniform(.45, .9) * (1 if i % 2 == 0 else .6), 1.0 if i % 2 == 0 else 1.035, R.uniform(.16, .30)), 1))
        if R.random() < .4:
            p.append((t + R.uniform(.018, .035), bardak(.25, 1.02, .15), 1))
        t += R.uniform(.125, .165)
    p.append((t + .12, bardak(.95, 1.0, .55), 1))
    p.append((t + .27, bardak(.75, 1.0, .6), 1))
    p.append((t + .62, bardak(.6, .74, .28), 1))               # kaşık tabağa
    p.append((t + .655, bardak(.3, .74, .22), 1))
    return odala(topla(p), .3, .14, .7)


def kabarcik(n, adet, falt, fust, yogun=None, T=(.006, .03), yuks=.5):
    """Su sesi: çok sayıda Minnaert kabarcığı."""
    y = np.zeros(n + SR // 4)
    for _ in range(adet):
        i = int((R.random() if yogun is None else yogun()) * (n - 1))
        f = np.exp(R.uniform(np.log(falt), np.log(fust)))
        T_ = R.uniform(*T) * (900 / f) ** .3
        m = sn(T_ * 6)
        t = np.arange(m) / SR
        ff = f * (1 + yuks * R.uniform(0, 1) * t / (T_ * 6))
        y[i:i + m] += R.exponential(.5) * (400 / f) ** .15 * np.sin(2 * np.pi * np.cumsum(ff) / SR) * np.exp(-t / T_) * np.minimum(1, t / .0012)
    return y[:n]


def e_cay_dok():
    s_ = 2.4
    n = sn(s_)
    t = np.arange(n) / SR
    z = np.minimum(1, t / .12) * np.clip((s_ - .25 - t) / .22, 0, 1)
    dolu = np.clip(t / 2.0, 0, 1)
    ak = suz(R.standard_normal(n), "bandpass", [700, 7000], 1)
    fr = 620 + 1500 * dolu ** 1.6                              # bardak doldukça ses incelir
    rez = np.zeros(n)
    for k, g in ((1, 1.0), (2.7, .35)):
        rez += g * (_svf(ak, fr * k, 7.0) - _svf(ak, fr * k * .7, 1.0))
    kb = sum(kabarcik(n, 130, lo, hi, lambda a=a: a + R.random() * .25) for lo, hi, a in ((600, 1500, .02), (750, 1900, .22), (950, 2400, .42), (1200, 3000, .62)))
    y = (.35 * rez / np.std(rez) + .10 * ak / np.std(ak) + .75 * kb / np.std(kb)) * z * (1 + .12 * yavas(n, 12))
    dam = [(2.22, 1500), (2.33, 1750)]
    p = [(0, y, 1)] + [(a, kenar(np.sin(2 * np.pi * np.cumsum(f * (1 + 4 * zaman(.05))) / SR) * np.exp(-zaman(.05) / .01), .001, .01), 1.0) for a, f in dam]
    return odala(suz(topla(p, 2.55), "highpass", 250), .25, .12, .6)


def tabak(v=1.0, ka=1.0):
    y = zil_mod(1180 * ka, [1, 1.63, 2.41, 3.52, 4.9, 6.3], [.20, .16, .12, .09, .06, .04], [.8, 1, .75, .5, .3, .2], .3, v, saf=.01)
    d = carpma(.08, [(240, .012, .6), (480, .008, .5)], [500, 3500], .006, v, .7)
    y[:len(d)] += .5 * d
    return y


def e_tabak():
    return odala(topla([(0, tabak(1), 1), (.055, tabak(.42, 1.05), 1), (.095, tabak(.22, .98), 1), (.30, bardak(.3, .68, .16), 1)]), .28, .18, .6)


def tahta_tik(v=1.0, f=780, sert=1.0):
    y = zil_mod(f, [1, 1.78, 2.9, 4.6], [.055, .038, .025, .014], [1, .8, .55, .35 * sert], .11, v, saf=.03)
    d = carpma(.07, [(190, .016, .8), (330, .01, .5)], [700, 5000], .004 * sert, v, .8)
    y[:len(d)] += .6 * d
    return y


def e_zar():
    p = []
    for z0, f in ((0.0, 1250), (.045, 1380)):                    # iki zar tavlanın içinde seker
        t, ara, v = .02 + z0, R.uniform(.12, .15), 1.0
        while ara > .013:
            p.append((t, tahta_tik(v, f * R.uniform(.9, 1.1), 1.2), 1))
            t += ara * R.uniform(.85, 1.1)
            ara *= .70
            v *= .76
        for _ in range(3):
            t += R.uniform(.03, .06)
            p.append((t, tahta_tik(.13, f * R.uniform(.8, .95)), 1))
    return odala(topla(p), .22, .2, .6)


def e_tavla_pul():
    p = [(0, tahta_tik(1, 640, 1.3), 1), (.034, tahta_tik(.35, 700), 1)]
    n = sn(.09)
    p.insert(0, (.0, tahta_tik(.0, 600), 1))
    kay = suz(R.standard_normal(n), "bandpass", [900, 3500], 1) * np.hanning(n) * .10   # tahtada kısa sürtünme
    return odala(topla([(0, kay, 1)] + [(t + .075, x, g) for t, x, g in p]), .22, .22, .5)


def okey(v=1.0, ka=1.0):
    y = zil_mod(1850 * ka, [1, 1.47, 2.2, 3.3, 4.7], [.035, .03, .022, .016, .01], [.8, 1, .8, .5, .3], .08, v, saf=.02)
    d = carpma(.06, [(300, .01, .6)], [1200, 6500], .003, v, .8)
    y[:len(d)] += .5 * d
    return y


def e_okey_tas():
    p = [(0, okey(.9, 1), 1), (.075, okey(.6, 1.08), 1), (.10, okey(.35, .94), 1), (.21, okey(1, .97), 1), (.236, okey(.4, 1.1), 1), (.262, okey(.2, 1.02), 1)]
    return odala(topla(p), .22, .2, .6)


def bozuk(v=1.0, f=4300, T=.22):
    return zil_mod(f, [1, 1.38, 1.74, 2.31, 2.9, 3.6], np.array([1, .8, .7, .5, .35, .25]) * T, [1, .8, .7, .5, .35, .2], T * 1.4, v, saf=.012)


def kagit(sure, v=1.0):
    n = sn(sure)
    y = np.zeros(n + 400)
    for _ in range(int(sure * 900)):                         # kâğıt hışırtısı: çok küçük kırışmalar
        i = int(R.random() * (n - 1))
        m = int(R.uniform(20, 160))
        y[i:i + m] += R.exponential(.3) * R.standard_normal(m) * np.hanning(m)
    y = suz(y[:n], "bandpass", [1600, 7500], 1)
    return y * v * np.hanning(n) ** .6 / (np.abs(y).max() + 1e-9)


def e_para():
    p = [(.0, kagit(.13), .55), (.12, kagit(.12), .65), (.235, kagit(.12), .6), (.35, kagit(.17), .7)]
    for t, v, f in ((.50, .55, 4300), (.545, .3, 4750), (.60, .22, 4350), (.635, .13, 4700)):
        p.append((t, bozuk(v, f, .20), .8))
    return odala(topla(p), .22, .12, .6)


def e_kasa():
    p = [(0, carpma(.07, [(420, .01, .6), (900, .008, .4)], [900, 5000], .006), .6), (.06, carpma(.07, [(520, .01, .6), (1100, .007, .4)], [900, 5000], .006), .5)]
    zil_ = zil_mod(2093, [1, 2.01, 2.76, 4.07, 5.4], [1.1, .8, .5, .35, .2], [1, .6, .5, .3, .15], 1.3, 1, atak=.0008)
    p.append((.12, zil_, .5))
    p.append((.13, carpma(.35, [(95, .05, .8), (210, .03, .6)], [300, 2500], .03), .55))      # çekmece
    for t, v, f in ((.20, .3, 3900), (.24, .22, 4500), (.30, .15, 4200)):
        p.append((t, bozuk(v, f, .14), .6))
    return odala(topla(p), .35, .15, .6)


def marimba(p, v=1.0, T=.5):
    y = zil_mod(float(hz(p)), [1, 3.93, 9.2], [T, T * .32, T * .12], [1, .28, .08], T * 1.3, v, atak=.0015, saf=.0006)
    return y


def ding(p, v=1.0, T=.7):
    """Arayüz sesi: marimba + ince tel; oyunun bağlama havasını taşır."""
    x = govde(tel([dict(t=.004, sure=T, p=p, ust=p + 1, m="", v=.7)], .25, t60=T * 1.1, parlak=4000, tahta=.1, gur=.12), SAZ, .4)
    x = x / (np.abs(x).max() + 1e-9)
    m = marimba(p, .75, T * .8)
    return topla([(0, m, v), (0, x, .45 * v)])


def e_telefon_cal():
    """Zil sesi: iki kez çalan, hicaz kokan kısa motif."""
    s_ = .115
    mot = [(0, 74), (1, 78), (2, 79), (3, 81), (5, 81), (6, 79), (7, 78), (8, 79), (10, 75), (11, 74)]
    p = [(r * 1.85 + t * s_, marimba(q, .8 if t % 4 else 1, .34), 1) for r in (0, 1) for t, q in mot]
    p += [(r * 1.85 + t * s_, marimba(q + 12, .28, .2), 1) for r in (0, 1) for t, q in mot]
    return odala(topla(p, 3.7), .25, .12, .6)


def e_mesaj():
    return odala(topla([(0, marimba(81, .8, .28), 1), (.10, marimba(86, 1, .45), 1), (.10, marimba(98, .2, .25), 1)]), .3, .12)


def e_tik():
    return topla([(0, marimba(88, .6, .07), 1), (0, carpma(.03, [(1500, .004, .6)], [1500, 6000], .0025), .5)])


def e_dugme():
    t = zaman(.11)
    y = np.sin(2 * np.pi * np.cumsum(330 + 260 * np.exp(-t / .012)) / SR) * np.exp(-t / .024)
    return topla([(0, kenar(y, .002, .03), 1), (0, marimba(79, .35, .1), 1)])


def e_onay():
    return odala(topla([(0, ding(74, .8, .3), 1), (.085, ding(81, 1, .5), 1)]), .3, .12)


def e_iptal():
    return odala(topla([(0, ding(70, .85, .25), 1), (.10, ding(63, .9, .35), 1)]), .25, .10)


def e_gorev():
    """Yeni görev: hicaz tırmanış ve açık akor."""
    p = [(i * .10, ding(q, .7 + .05 * i, .5), 1) for i, q in enumerate((62, 66, 67, 69))]
    p += [(.44 + i * .016, ding(q, .75, 1.3), 1) for i, q in enumerate((62, 69, 74, 78, 81))]
    p += [(.44, dum(.8), .8), (0, dum(.55), .6), (.22, tek(.5), .4), (.33, tek(.5), .4)]
    return odala(topla(p), .9, .2)


def e_kazanc():
    p = [(i * .07, ding(q, .8, .45), 1) for i, q in enumerate((74, 78, 81, 86))]
    p += [(.27, bozuk(.35, 4300, .3), 1), (.31, bozuk(.25, 4800, .3), 1), (.37, bozuk(.18, 4500, .25), 1)]
    return odala(topla(p), .6, .16)


def e_kayip():
    """Kayıp: boynu bükük klarnet (üzgün ama komik)."""
    nt = [dict(t=.05, sure=.24, p=70, ust=71, m="", v=.8, bas=1), dict(t=.29, sure=.24, p=69, ust=70, m="", v=.75), dict(t=.53, sure=.24, p=66, ust=67, m="", v=.75), dict(t=.77, sure=.85, p=62.6, ust=63, m="/~", v=.85)]
    y = nefes(nt, "klarnet", .3)
    n = len(y)
    return odala(topla([(0, y / np.abs(y).max(), 1), (.77, dum(.7), .6)], n / SR + .2), .7, .2)


def e_alkis():
    """Salon alkışı: her kişinin kendi temposu ve eli var; hafif 'oo' uğultusu."""
    S = 4.2
    n = sn(S)
    p = np.zeros(n + SR)
    for k in range(38):
        ara = R.uniform(.17, .27)
        bas_, son = abs(R.normal(0, .22)), S - .3 - abs(R.normal(.5, .6))
        yakin = R.uniform(.25, 1) ** 1.6
        fc = R.uniform(800, 2100)
        t = bas_
        while t < son:
            m = sn(.06)
            tx = np.arange(m) / SR
            e = R.standard_normal(m) * np.exp(-tx / R.uniform(.004, .010)) * np.minimum(1, tx / .0008)
            e = tepe_suz(e, fc * R.uniform(.94, 1.06), 1.6) * 2 + .3 * yakin * suz(e, "highpass", 2500)
            i = sn(t)
            p[i:i + m] += e * yakin * R.uniform(.6, 1)
            t += ara * R.normal(1, .07)
    y = p[:n]
    t = np.arange(n) / SR
    ug = ugultu(n, 9, "karisik", canli=.9) * np.minimum(1, t / .3) * np.clip((S - t) / 1.2, 0, 1)
    y = y / np.std(y) + .32 * ug
    y = y * np.clip((S - t) / 1.3, 0, 1) ** .8
    return odala(y, .9, .35, .6)


def ugultu(n, kisi, tur="karisik", canli=.6, kapi=2200):
    """Anlaşılmaz insan uğultusu. Dairesel. Her kişi: cümle, hece, ezgi, soluk; hiçbir kelime yoktur."""
    UNLU = [(750, 1250, 2500), (480, 1850, 2550), (320, 2250, 2950), (480, 900, 2450), (330, 800, 2300), (450, 1450, 2300), (310, 1750, 2300), (400, 1300, 2400)]
    top = np.zeros(n)
    S = n / SR
    for k in range(kisi):
        kadin = tur == "karisik" and R.random() < .45
        f0 = R.uniform(175, 235) if kadin else R.uniform(95, 150)
        boy = 1.15 if kadin else 1.0
        t = R.random() * 2
        y = np.zeros(n)
        while t < S:
            soz = R.uniform(.7, 2.8)
            m = min(sn(soz), n)
            tx = np.arange(m) / SR
            he = R.uniform(4.6, 6.4)
            nh = max(2, int(soz * he))
            kt = np.linspace(0, soz, nh + 1) + np.concatenate([[0], R.normal(0, .025, nh - 1), [0]])
            u = [UNLU[R.integers(8)] for _ in range(nh + 1)]
            F = [gaussian_filter1d(np.interp(tx, kt, [a[q] * boy * R.normal(1, .04) for a in u]), SR * .02) for q in range(3)]
            hz_ = np.zeros(m)
            for a, b in zip(kt[:-1], kt[1:]):
                i, j = max(0, sn(a)), min(m, sn(b))
                if j > i + 4:
                    hz_[i:j] = np.sin(np.pi * np.linspace(0, 1, j - i)) ** .6 * R.uniform(.45, 1)
            hz_ = gaussian_filter1d(hz_, SR * .008) * np.minimum(1, (soz - tx) / .15)
            pp = f0 * 2 ** ((2.5 * canli * (1 - 1.6 * tx / soz) + 1.6 * canli * yavas(m, 3.2) + .25 * yavas(m, 12)) / 12)
            ad = 256
            i = np.minimum(np.arange(0, m + 2 * ad, ad), m - 1)
            K = np.arange(1, int(3200 / f0) + 1)[:, None]
            ff = K * pp[i][None]
            tb = K ** -.9 * (.02 + formant(ff, (F[0][i], 110, 1), (F[1][i], 150, .5), (F[2][i], 220, .25))) * hz_[i][None]
            x = _harmonik(np.cumsum(pp) / SR + R.random(), np.maximum(tb, 0), ad)
            x += .02 * suz(R.standard_normal(m), "bandpass", [600, 3000], 1) * np.maximum(hz_, 0)
            i0 = sn(t)
            np.add.at(y, (i0 + np.arange(m)) % n, x)
            t += soz + R.exponential(1.0) + .25
            if t + 1.0 > S:
                break
        s_ = np.std(y)
        if s_ > 0:
            top += y / s_ * R.uniform(.35, 1)
    ir = yanki_ir(.9, .015, .5)[0]
    top = daire_konv(top, ir) * .8 + .45 * top
    top = esitle(top, ("hp", 130), ("lp", kapi))
    return top / np.std(top)


def daire_konv(x, ir):
    n = len(x)
    if len(ir) > n:
        ir = ir[:n]
    return sfft.irfft(sfft.rfft(x) * sfft.rfft(ir, n), n)


def cigirt(f, z, form, kmax=30, hava=.03, puruz=0.0):
    """Hayvan sesi: ezgili kaynak + formant + pürüz."""
    n = len(f)
    f = f * (1 + .008 * yavas(n, 30))
    y = harmonik(f, z, lambda k, x: k ** -.4 * (.06 + formant(x, *form)) / (1 + (x / 9000) ** 3), kmax, .15)
    if puruz:
        y = y * (1 - puruz + puruz * np.abs(np.sin(np.pi * np.cumsum(R.uniform(48, 62) * (1 + .1 * yavas(n, 12))) / SR)))
    h = suz(R.standard_normal(n), "bandpass", [1500, 7000], 1) * z
    return kenar(y / (np.abs(y).max() + 1e-9) + hava * h, .003, .02)


def marti_ses(d=.34, v=1.0, ka=1.0):
    t = zaman(d)
    u = t / d
    f = ka * np.interp(u, [0, .12, .35, .7, 1], [820, 1350, 1240, 980, 760])
    z = np.interp(u, [0, .08, .5, .85, 1], [0, 1, .8, .35, 0])
    return v * cigirt(gaussian_filter1d(f, 300), z, ((1500, 900, .8), (2900, 1200, 1), (4600, 1500, .4)), 12, .05, .22)


def e_marti():
    p = []
    t = 0
    for i, (d, a) in enumerate(((.62, .70), (.36, .43), (.31, .38), (.29, .36), (.27, .36), (.30, .4))):
        p.append((t, marti_ses(d, 1 - .08 * i, 1.0 + .03 * np.sin(i * 2)), 1))
        t += a * R.normal(1, .04)
    return odala(topla(p), 1.0, .22, .6)


def kedi_ses(ka=1.0, d=.85):
    t = zaman(d)
    u = t / d
    f = ka * np.interp(u, [0, .15, .45, .8, 1], [480, 640, 720, 600, 430])
    z = np.interp(u, [0, .06, .2, .55, .85, 1], [0, .35, .9, 1, .4, 0]) * (1 + .06 * np.sin(2 * np.pi * 7 * t))
    n = len(t)
    a = np.clip((u - .1) / .35, 0, 1) * np.clip((1.0 - u) / .35, 0, 1)      # ağız m-i-ya-v diye açılıp kapanır
    F1, F2 = 380 + 750 * a, 2300 - 700 * a - 600 * np.clip((u - .75) / .25, 0, 1)
    f = gaussian_filter1d(f, 800) * (1 + .006 * yavas(n, 25))
    ad = 64
    i = np.minimum(np.arange(0, n + 2 * ad, ad), n - 1)
    K = np.arange(1, 25)[:, None]
    ff = K * f[i][None]
    tb = K ** -.45 * (.03 + formant(ff, (F1[i], 350, 1), (F2[i], 500, .8), (3600, 900, .3))) * z[i][None] * np.clip((15000 - ff) / 4000, 0, 1)
    y = _harmonik(np.cumsum(f) / SR, tb, ad)
    y = y / np.abs(y).max() + .02 * suz(R.standard_normal(n), "bandpass", [2000, 7000], 1) * z
    return kenar(y, .005, .03)


def e_kedi():
    return odala(topla([(0, kedi_ses(1, .8), 1)]), .3, .12)


def hav(v=1.0, ka=1.0, d=.20):
    t = zaman(d)
    u = t / d
    f = ka * np.interp(u, [0, .18, .5, 1], [260, 430, 360, 210])
    z = np.interp(u, [0, .05, .3, .7, 1], [0, 1, .85, .3, 0])
    y = cigirt(gaussian_filter1d(f, 200), z, ((620, 400, 1), (1300, 600, .8), (2500, 1000, .35)), 26, .10, .35)
    h = suz(R.standard_normal(len(t)), "bandpass", [400, 2600], 1) * z ** 1.5
    return v * (y + .5 * h)


def e_kopek():
    return odala(topla([(0, hav(1), 1), (.36, hav(.95, 1.04), 1), (.66, hav(.8, .97, .17), 1)]), .6, .2, .6)


def vapur_ses(d=2.6):
    t = zaman(d + .3)
    n = len(t)
    z = np.interp(t, [0, .10, .3, d - .1, d + .25], [0, .7, 1, .95, 0])
    y = 0
    for f, g in ((147, 1), (185, .7), (220, .45)):
        ff = f * (1 - .05 * np.exp(-t / .12) - .03 * np.clip((t - d) / .3, 0, 1)) * (1 + .0015 * yavas(n, 8))
        y = y + g * harmonik(ff, z, lambda k, x: k ** -.6 * (.3 + formant(x, (420, 400, 1), (950, 700, .6))) / (1 + (x / 2600) ** 2), 26, .25)
    h = suz(R.standard_normal(n), "bandpass", [250, 1800], 1) * z
    return kenar(np.tanh(y * .5) + .05 * h, .01, .08)


def e_vapur():
    x = vapur_ses()
    y = odala(x, 2.6, .35, .4)
    eko = suz(x, "lowpass", 900)
    return kenar(topla([(0, y, 1), (.62, eko, .16), (1.15, eko, .08)]), .005, .5)


def e_kamera_deklanson():
    a = carpma(.07, [(700, .008, .5), (1600, .006, .5)], [1500, 7500], .006)
    b = carpma(.09, [(520, .01, .6), (1250, .007, .5)], [1200, 6500], .009)
    n = sn(.055)
    vz = suz(R.standard_normal(n), "bandpass", [2000, 6000], 1) * np.hanning(n) * .22
    return odala(topla([(0, a, .7), (.02, vz, 1), (.075, b, 1), (.10, a * .5, .5)]), .2, .12)


def e_polis_siren():
    """Yükselip alçalan siren; 4 sn'de tam devir, fazı da kapanır: istenirse döngü."""
    n = sn(4.0)
    u = np.arange(n) / n
    f = 640 * 2 ** (1.12 * (.5 - .5 * np.cos(2 * np.pi * np.mod(u, 1))) ** .85)
    f *= round(f.sum() / SR) / (f.sum() / SR)
    fz = np.cumsum(f) / SR
    y = sum(k ** -.8 * (.35 + formant(k * f, (1300, 900, 1), (2700, 1400, .6))) * np.sin(2 * np.pi * k * fz) for k in range(1, 10))
    y = np.tanh(.9 * y)
    ir = yanki_ir(1.1, .02, .4)[0]
    return esitle(y + .28 * daire_konv(y, ir), ("hp", 350), ("lp", 5200))


def e_su_dok():
    """Arkasından bir tas su dökmek: savurma, şapırtı, damlalar."""
    S = 1.9
    n = sn(S)
    t = np.arange(n) / SR
    sav = suz(R.standard_normal(n), "bandpass", [300, 1600], 1) * np.exp(-((t - .13) / .07) ** 2) * .5
    zar_ = np.where(t < .24, 0, np.exp(-(t - .24) / .13)) * np.clip((t - .24) / .012, 0, 1)
    sap = suz(R.standard_normal(n), "bandpass", [450, 6500], 1) * zar_ * (1 + .5 * np.clip(yavas(n, 60), -1.5, 2))
    kb = kabarcik(n, 520, 450, 3800, lambda: min(.98, .14 + R.exponential(.10)), (.004, .02))
    dm = kabarcik(n, 45, 900, 3600, lambda: min(.98, .30 + R.exponential(.22)), (.006, .018), 1.2)
    gov = np.sin(2 * np.pi * 120 * t) * zar_ * np.exp(-np.maximum(t - .24, 0) / .03) * .6
    y = sav + 1.0 * sap + .9 * kb / np.abs(kb).max() + .5 * dm / np.abs(dm).max() + gov
    return kenar(odala(y, .3, .12, .6), .005, .2)


def e_poset():
    """Bakkal poşeti: iki kısa hışırtı, tezgâha konuş."""
    p = []
    for t0, d, v in ((0, .22, .8), (.27, .34, 1), (.66, .16, .5)):
        n = sn(d)
        x = suz(R.standard_normal(n), "bandpass", [1800, 9500], 1)
        cit = np.repeat(R.random(n // 90 + 1) ** 5, 90)[:n]        # naylonun kırışma çıtırtısı
        p.append((t0, kenar(x * (.12 + cit) * np.sin(np.pi * np.linspace(0, 1, n)) ** .6, .006, .03), v))
    p.append((.70, carpma(.12, [(170, .02, .8), (310, .012, .4)], [300, 2500], .008), .5))
    return odala(topla(p), .2, .12, .6)


def e_tukenmez():
    """Tükenmez kalem: çıt, kâğıtta imza, çıt."""
    cit = lambda ka: topla([(0, zil_mod(2700 * ka, [1, 1.7, 2.6], [.02, .014, .008], [1, .7, .4], .05), .7), (0, carpma(.05, [(600, .006, .5)], [1500, 7000], .003), .5)])
    p = [(0, cit(1), 1), (.028, cit(1.15), .5)]
    t = .30
    for d in (.10, .07, .13, .08, .06, .22):
        n = sn(d)
        x = suz(R.standard_normal(n), "bandpass", [900, 5200], 1)
        hizi = np.sin(np.pi * np.linspace(0, 1, n)) ** .7 * (1 + .25 * yavas(n, 45))
        p.append((t, kenar(x * hizi, .004, .01), .26 * R.uniform(.7, 1.1)))
        t += d + R.uniform(.012, .04)
    p += [(t + .14, cit(.93), .9), (t + .165, cit(1.1), .45)]
    return odala(topla(p), .18, .12)


# --- ortamlar (30 sn, dairesel)
def serp(y, x, t, g):
    i = (sn(t) + np.arange(len(x))) % len(y)
    np.add.at(y, i, x * g)


def uzak(x, lp=2500, oda=1.2, islak=.8):
    return odala(suz(x, "lowpass", lp), oda, islak, .4)


def serce(v=1.0):
    p = []
    t = 0
    for _ in range(R.integers(2, 6)):
        d = R.uniform(.04, .08)
        tx = zaman(d)
        f0 = R.uniform(3600, 4800)
        f = f0 * (1 + .22 * np.sin(np.pi * tx / d * R.uniform(.8, 1.3)) - .1 * tx / d)
        p.append((t, np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tx / d) ** 1.2, v * R.uniform(.5, 1)))
        t += d + R.uniform(.03, .12)
    return topla(p)


def kumru():
    """'gu-guuk-gu' - İstanbul sabahı."""
    p = []
    for t, d, f in ((0, .22, 520), (.30, .52, 610), (.95, .30, 515)):
        tx = zaman(d)
        z = np.sin(np.pi * tx / d) ** .7
        ff = f * (1 + .05 * np.sin(np.pi * tx / d)) * (1 + .01 * np.sin(2 * np.pi * 22 * tx))
        fz = np.cumsum(ff) / SR
        p.append((t, (np.sin(2 * np.pi * fz) + .12 * np.sin(4 * np.pi * fz)) * z, 1))
    return topla(p)


def seviye(x):
    """Olayın duyulan tepe seviyesi: K ağırlıklı, 80 ms pencere."""
    e = k_agirlik(np.concatenate([x, np.zeros(sn(.08))])) ** 2
    c = np.concatenate([[0], np.cumsum(e)])
    w = sn(.08)
    return 10 * np.log10((c[w:] - c[:-w]).max() / w + 1e-12)


def olay(y, x, t, d):
    """x'i, duyulan seviyesi d dB olacak şekilde t anına koyar (dairesel)."""
    serp(y, x * db(d - seviye(x)), t % (len(y) / SR), 1.0)


def yatak(x, d):
    return x * db(d - lufs(x))


def e_ortam_sokak():
    N = sn(30)
    y = yatak(gurultu(N, lambda f: bant(90, 420, 1)(f) / (1 + (f / 1500) ** 1.3)) * (1 + .22 * yavas(N, .25, daire=True)), -35)
    y += yatak(ugultu(N, 8, "karisik", .8, 1900), -32)
    for t, g in ((3.0, -25), (11.5, -28), (19.5, -24), (26.0, -29)):       # geçen araba
        n = sn(R.uniform(4.2, 5.5))
        u = np.linspace(-1, 1, n)
        z = np.exp(-(u / .30) ** 2)
        x = suz(R.standard_normal(n), "bandpass", [220, 1500], 1)
        f = 96 * (1 - .06 * np.tanh(u * 6))
        m = sum(k ** -.5 * np.sin(2 * np.pi * k * np.cumsum(f) / SR + k) for k in range(1, 9))
        olay(y, kenar((x + .22 * m) * z, .05, .05), t, g)
    for t in (1.2, 2.3, 7.4, 8.3, 9.3, 14.8, 15.9, 16.4, 23.0, 24.1, 25.2, 28.6):
        olay(y, odala(serce(), .6, .3, .6), t + R.uniform(-.2, .2), R.uniform(-29, -24))
    for t, g in ((5.2, -25), (6.9, -26), (17.6, -26), (29.0, -28)):
        olay(y, uzak(kumru(), 2500, .9, .5), t, g)
    for t, d, g in ((10.3, .13, -25), (10.55, .17, -25), (21.9, .45, -29)):
        olay(y, uzak(korna_ses(d, (440, 554)), 1800, 1.4, .8), t, g)
    olay(y, uzak(topla([(i * .42, marti_ses(.33), 1) for i in range(3)]), 4000, 1.5, .8), 13.2, -27)
    for t in (18.9, 19.3):
        olay(y, uzak(hav(1), 1600, 1.2, .8), t, -28)
    return esitle(y, ("hp", 90))


def e_ortam_kahve():
    N = sn(30)
    y = yatak(ugultu(N, 11, "erkek", .85, 2600), -31) + yatak(gurultu(N, bant(150, 900, 1)), -44)
    k = np.zeros(N)
    for _ in range(12):
        olay(k, bardak(1, R.uniform(.94, 1.06), R.uniform(.12, .3)), R.random() * 30, R.uniform(-33, -25))
    for t0 in (4.2, 17.5, 25.1):                                  # çay karıştıran
        d = R.uniform(-29, -25)
        for i in range(7):
            olay(k, bardak(1, 1 if i % 2 else 1.03, .16), t0 + i * .145 + R.normal(0, .012), d - (i % 2) * 3)
    for t0 in (2.0, 5.5, 8.7, 13.1, 16.4, 20.2, 24.0, 27.4):      # okey masası
        for _ in range(R.integers(2, 5)):
            olay(k, okey(1, R.uniform(.92, 1.1)), t0 + R.uniform(0, .8), R.uniform(-30, -23))
    for t in (6.3, 7.1, 11.4, 15.8, 22.6):
        olay(k, tahta_tik(1, 640, 1.2), t, R.uniform(-29, -25.5))
    for t in (10.6, 21.9):
        x = topla([(i * .07 * (1 - i * .07), tahta_tik(.75 ** i, 1300 * R.uniform(.92, 1.08)), 1) for i in range(7)])
        olay(k, x, t, -25)
    olay(k, tabak(1), 14.6, -28)
    for t in (9.6, 23.4):                                         # sandalye çekme
        n = sn(.35)
        f = 210 * (1 + .1 * yavas(n, 8))
        x = _testere(f / SR, 0) * np.hanning(n) * (1 + .5 * yavas(n, 30))
        olay(k, suz(x, "bandpass", [300, 1600], 1), t, -30)
    k = esitle(k + .45 * daire_konv(k, yanki_ir(.6, .008, .6)[0]), ("lp", 7500))
    return np.tanh((y + k) / .30) * .30                           # tek tük taş vuruşu tepeyi yukarı çekmesin


def cirkula(N, f, hiz, uzun, ara, v):
    """Cırcır: kısa atımlar, öbek öbek."""
    y = np.zeros(N)
    S = N / SR
    ob = int(round(S / (uzun + ara)))
    for o in range(ob):
        t0 = o * S / ob + R.normal(0, .02)
        for i in range(int(uzun * hiz)):
            d = .55 / hiz
            tx = zaman(d)
            ff = f * (1 + R.normal(0, .002)) * (1 - .015 * tx / d)
            x = (np.sin(2 * np.pi * np.cumsum(ff) / SR) + .12 * np.sin(4 * np.pi * np.cumsum(ff) / SR)) * np.sin(np.pi * tx / d) ** 1.5
            serp(y, x, (t0 + i / hiz) % S, v * min(1, .5 + i * .25) * R.uniform(.85, 1))
    return y


def e_ortam_gece():
    N = sn(30)
    y = yatak(gurultu(N, bant(90, 500, 1)) * (1 + .25 * yavas(N, .2, daire=True)), -39)
    c = cirkula(N, 4150, 17, .34, .46, .5) + cirkula(N, 3820, 15, .52, .70, .28) + cirkula(N, 4480, 21, .22, .53, .2)
    c = c * (1 + .18 * yavas(N, .15, daire=True))
    y += yatak(esitle(c + .5 * daire_konv(c, yanki_ir(.8, .02, .4)[0]), ("lp", 6500)), -34)
    for t, g in ((6.0, -27), (6.45, -28), (6.95, -28), (19.2, -31), (19.7, -31)):
        olay(y, uzak(hav(1, R.uniform(.92, 1.05)), 1300, 1.6, 1.0), t, g)
    for t, g in ((9.6, -31), (23.4, -33)):                        # gece geçen tek araba
        n = sn(6)
        u = np.linspace(-1, 1, n)
        olay(y, kenar(suz(R.standard_normal(n), "bandpass", [160, 900], 1) * np.exp(-(u / .33) ** 2), .05, .05), t, g)
    olay(y, suz(uzak(vapur_ses(1.8), 700, 2.8, 1.0), "highpass", 90), 15.0, -31)
    return esitle(y, ("hp", 80))


def e_ortam_sahil():
    N = sn(30)
    y = yatak(gurultu(N, bant(120, 700, 1)), -41)
    for i in range(6):                                            # dalgalar: kabarma, kırılma, köpük çekilmesi
        t0 = i * 5.0 + R.normal(0, .35)
        n = sn(6.0)
        t = np.arange(n) / SR
        z = gaussian_filter1d(np.interp(t, [0, 1.6, 2.1, 3.0, 5.8], [0, .5, 1, .4, 0]) ** 1.6, SR * .08)
        g = suz(R.standard_normal(n), "bandpass", [220, 1500], 1) * z
        zk = gaussian_filter1d(np.interp(t, [0, 1.7, 2.3, 5.7], [0, 0, 1, 0]) ** 1.8, SR * .06)
        kop = suz(R.standard_normal(n), "bandpass", [1500, 7000], 1) * zk * np.clip(1 + .3 * yavas(n, 15), .2, 2)
        kb = kabarcik(n, 110, 400, 1800, lambda: min(.95, .33 + R.exponential(.13)), (.008, .03))
        olay(y, kenar(g / np.std(g) + .55 * kop / np.std(kop) + .35 * kb / np.std(kb), .05, .1), t0, R.uniform(-28, -23))
    for t, k, d in ((4.4, 4, -25), (12.8, 3, -29), (14.6, 2, -27), (23.6, 5, -26)):
        x = topla([(i * .42 + R.normal(0, .02), marti_ses(R.uniform(.28, .4), 1 - .1 * i, R.uniform(.95, 1.05)), 1) for i in range(k)])
        olay(y, uzak(x, 5000, 1.5, .6), t, d)
    olay(y, suz(uzak(vapur_ses(1.6), 900, 2.6, .9), "highpass", 100), 8.9, -28)
    return esitle(y, ("hp", 80))


EFEKTLER = {k[2:]: v for k, v in list(globals().items()) if k.startswith("e_")}
for _i in range(1, 5):
    EFEKTLER[f"adim_{_i}"] = (lambda i=_i: adim(i))
MUZIKLER = {k[2:]: v for k, v in list(globals().items()) if k.startswith("m_")}
DONGU = {"motor_rolanti", "motor_devir", "ortam_sokak", "ortam_kahve", "ortam_gece", "ortam_sahil", "polis_siren"}
ORTAM_LUFS = -24.0        # ortam yatakları konuşmanın altında kalsın; tepe yine -3 dB'yi aşmaz


# ================================================================ yazma ve denetim
def yaz(yol, x):
    x = np.atleast_2d(x)
    os.makedirs(os.path.dirname(yol), exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", str(x.shape[0]), "-i", "-", "-map_metadata", "-1",
                    "-c:a", "libvorbis", "-q:a", "4", yol], input=x.T.astype("<f4").tobytes(), check=True)


def coz(yol):
    k = int(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=channels", "-of", "csv=p=0", yol], capture_output=True, text=True).stdout.strip())
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", yol, "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(b, "<f4").reshape(-1, k).T.astype(float)


def efekt_bitir(ad, x):
    if ad in DONGU:
        x = x - x.mean()
    else:
        x = suz(np.concatenate([x, np.zeros(200)]), "highpass", 35)
        e = np.abs(x) > np.abs(x).max() * 1e-3                # sessiz kuyruğu kes
        x = kenar(x[:min(len(x), np.nonzero(e)[0][-1] + sn(.02))], .0008, .02)
    x = x / np.abs(x).max() * db(-3.3)
    if ad.startswith("ortam"):
        x = x * min(1.0, db(ORTAM_LUFS - lufs(x)))
    elif not ad.startswith("korna"):                          # sürekli tonlu sesler kısa vuruşlardan baskın çıkmasın
        x = x * min(1.0, db(-16.0 - lufs(x)))
    return x


def dikis(x):
    """Döngü dikişi: son->ilk örnek atlaması ve dikişteki tiz enerjisi, parçanın olağan değerlerine oranla."""
    m = x.mean(0)
    d = np.abs(np.diff(m))
    atla = abs(m[0] - m[-1]) / (np.percentile(d, 99.9) + 1e-12)
    ik = np.concatenate([m[-SR:], m[:SR]])
    h = suz(suz(ik, "highpass", 6000), "highpass", 6000) ** 2
    w = sn(.004)
    e = np.convolve(h, np.ones(w) / w, "same")
    tiz = 10 * np.log10(e[SR - w:SR + w].max() / (np.percentile(e, 99) + 1e-15))
    return atla, tiz


def denetle(adlar=None):
    kotu = 0
    print(f"{'ad':20s} {'sure':>7s} {'kan':>3s} {'LUFS':>6s} {'tepe':>6s} {'DC':>8s} {'dikis':>6s} {'dikTiz':>6s} {'KB':>5s}")
    for kl, liste in ((EFEKT, EFEKTLER), (MUZIK, MUZIKLER)):
        for ad in liste:
            if adlar and ad not in adlar:
                continue
            y = os.path.join(kl, ad + ".ogg")
            if not os.path.exists(y):
                print(ad, "YOK")
                kotu += 1
                continue
            x = coz(y)
            muz = kl == MUZIK
            tp = 20 * np.log10(np.abs(x).max())
            l = lufs(x)
            a, t = dikis(x) if muz or ad in DONGU else (0, 0)
            sorun = (tp > (-.5 if muz else -2.5)) or a > 1.5 or abs(x.mean()) > .003 or (muz and abs(l + 18) > 1)
            kotu += sorun
            print(f"{ad:20s} {x.shape[1] / SR:7.3f} {x.shape[0]:3d} {l:6.1f} {tp:6.1f} {x.mean():8.5f} {a:6.2f} {t:6.1f} {os.path.getsize(y) // 1024:5d}{'  <-- SORUN' if sorun else ''}")
    print("sorunlu:", kotu)


def main():
    global R
    arg = [a for a in sys.argv[1:]]
    if "--denetle" in arg:
        return denetle([a for a in arg if a[0] != "-"])
    bilinmeyen = [a for a in arg if a not in EFEKTLER and a not in MUZIKLER]
    if bilinmeyen:
        sys.exit("bilinmeyen: " + ", ".join(bilinmeyen))
    for ad in arg or list(EFEKTLER) + list(MUZIKLER):
        R = np.random.default_rng(zlib.crc32(ad.encode()))
        t = time.time()
        if ad in EFEKTLER:
            yaz(os.path.join(EFEKT, ad + ".ogg"), efekt_bitir(ad, EFEKTLER[ad]()))
        else:
            yaz(os.path.join(MUZIK, ad + ".ogg"), MUZIKLER[ad]())
        print(f"{ad:20s} {time.time() - t:5.1f} sn", flush=True)


if __name__ == "__main__":
    main()
