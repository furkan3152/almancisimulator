using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

public struct Madde { public string Yazi, Alt, Ikon; public bool Aktif; public Action Is; public Madde(string y, string a, Action i, bool ak = true, string ik = null) { Yazi = y; Alt = a; Is = i; Aktif = ak; Ikon = ik; } }

/// <summary>Bütün ekranlar. Konuşan etiketi AB plakası gibidir: Almanya'dan konuşana D, buradakine TR.</summary>
public class Arayuz : MonoBehaviour
{
    public static Arayuz I; public RectTransform Kok, Mini; Canvas kanvas;
    CanvasGroup hud, konusma, bildirim, karartma; RectTransform menu, duraklat, panel, yayaKontrol, arabaKontrol, hedefOk, secimKok, ucusKok, gunKarti; Button etki, konusAtla; Text etkiYazi, konusAd, konusUlke, konusMetin, konusAlt, bilB, bilM, gorevB, gorevM, euroT, tlT, saatT, hedefT, hizT, isT;
    Image havaD, foyaD, tokD, enD, isD, hedefIkon; RawImage mini; RectTransform miniOk, miniHedef; float altYaziBitis, bilBitis, hudH = 0; Vector3? hedef; float hudT; public bool PanelAcik => panel.gameObject.activeSelf; public bool Karanlik => karartma.blocksRaycasts; int sonM = -1; Action panelKapandi; bool atla; float gosHava, gosFoya; Texture haritaDoku; Vector4 haritaAlan;
    static readonly Vector2 SU = new(0, 1), SA = new(0, 0), GU = new(1, 1), GA = new(1, 0), O = new(.5f, .5f), OU = new(.5f, 1), OA = new(.5f, 0);

    void Awake()
    {
        I = this; kanvas = GetComponent<Canvas>(); Girdi.BakisHizi = PlayerPrefs.GetFloat("bakis", .5f) * 1.6f + .2f;
        haritaDoku = Resources.Load<Texture>("Arayuz/harita"); var ta = Resources.Load<TextAsset>("Data/harita_alan"); haritaAlan = ta ? JsonUtility.FromJson<Alan>(ta.text).V : new Vector4(-180, -160, 360, 320);
        Kok = UI.Dolu("Guvenli", transform); GuvenliAlan(); HudKur(); KonusmaKur(); BildirimKur(); Mini = UI.Dolu("Mini", Kok); Mini.gameObject.SetActive(false);
        ucusKok = UI.Kutu("Ucus", Kok, new Vector2(0, 1), new Vector2(0, 1), new Vector2(60, -396), new Vector2(500, 300)); panel = UI.Dolu("Panel", transform); UI.Boya(panel, new Color(.03f, .05f, .12f, .55f), null, true); panel.gameObject.SetActive(false);
        var k = UI.Dolu("Karartma", transform); UI.Boya(k, Color.black, null, true); karartma = k.gameObject.AddComponent<CanvasGroup>(); karartma.alpha = 0; karartma.blocksRaycasts = false; gunKarti = UI.Dolu("GunKarti", k); gunKarti.gameObject.SetActive(false);
        menu = UI.Dolu("Menu", transform); menu.gameObject.SetActive(false); duraklat = UI.Dolu("Duraklat", transform); UI.Boya(duraklat, new Color(.03f, .05f, .12f, .72f), null, true); duraklat.gameObject.SetActive(false); k.SetAsLastSibling();
    }
    [Serializable] class Alan { public float x, z, g, d; public Vector4 V => new(x, z, g, d); }
    void GuvenliAlan() { var s = Screen.safeArea; if (Screen.width > 0) { Kok.anchorMin = new Vector2(s.xMin / Screen.width, s.yMin / Screen.height); Kok.anchorMax = new Vector2(s.xMax / Screen.width, s.yMax / Screen.height); Kok.offsetMin = Kok.offsetMax = Vector2.zero; } }

    // ================= HUD =================
    Image Cubuk(Transform ust, string ad, string ikon, Color c, Vector2 yer, float gen, float yuk = 30)
    {
        var r = UI.Kutu(ad, ust, SU, SU, yer, new Vector2(gen, yuk)); UI.Boya(r, new Color(.07f, .1f, .22f, .78f), "kutu_kucuk"); var d = UI.Dolu("Dolu", r, 4, 4, 4, 4); var i = UI.Boya(d, c, "kutu_kucuk"); i.type = Image.Type.Filled; i.fillMethod = Image.FillMethod.Horizontal;
        if (ikon != null) UI.Ikon(r, ikon, Color.white, new Vector2(0, .5f), new Vector2(-28, 0), yuk + 18); if (yuk > 24) UI.Yaz(r, ad, 23, Renk.Krem, TextAnchor.MiddleLeft, true, true).rectTransform.offsetMin = new Vector2(18, 0); return i;
    }
    void HudKur()
    {
        var h = UI.Dolu("Hud", Kok); hud = h.gameObject.AddComponent<CanvasGroup>();
        var bak = UI.Dolu("Bakis", h); bak.anchorMin = new Vector2(.4f, 0); UI.Boya(bak, Color.clear, null, true); bak.gameObject.AddComponent<BakisAlani>();
        havaD = Cubuk(h, "HAVA", "ikon_gozluk", Renk.Altin, new Vector2(84, -26), 320, 36); foyaD = Cubuk(h, "ŞÜPHE", "ikon_goz", Renk.Kirmizi, new Vector2(84, -72), 320, 36);
        tokD = Cubuk(h, "Tok", "ikon_cay", new Color(.95f, .6f, .3f), new Vector2(84, -120), 138, 16); enD = Cubuk(h, "Enerji", "ikon_simsek", new Color(.45f, .8f, .95f), new Vector2(266, -120), 138, 16);
        foyaK = foyaD.transform.parent.gameObject; tokK = tokD.transform.parent.gameObject; enK = enD.transform.parent.gameObject;
        // Sağ üst: para, saat, harita
        var mh = UI.Kutu("MiniHarita", h, GU, GU, new Vector2(-24, -24), new Vector2(210, 210)); UI.Boya(mh, Renk.Krem, "daire", true); var mb = mh.gameObject.AddComponent<Button>(); mb.onClick.AddListener(() => { SesYonetici.I.Efekt("tik"); HaritaAc(); });
        var ma = UI.Dolu("Maske", mh, 7, 7, 7, 7); UI.Boya(ma, Color.white, "daire"); ma.gameObject.AddComponent<Mask>(); mini = UI.Dolu("Harita", ma).gameObject.AddComponent<RawImage>(); mini.texture = haritaDoku; mini.raycastTarget = false; miniHedef = UI.Ikon(ma, "daire", Renk.Kirmizi, O, Vector2.zero, 26).rectTransform; miniOk = UI.Ikon(ma, "ikon_ok", Renk.Mavi, O, Vector2.zero, 40).rectTransform;
        var pa = UI.Kutu("Para", h, GU, GU, new Vector2(-250, -30), new Vector2(236, 96)); UI.Boya(pa, new Color(.07f, .1f, .22f, .78f)); euroT = UI.YazKutu(pa, "", 38, Renk.Altin, new Vector2(1, 1), new Vector2(1, 1), new Vector2(-22, -6), new Vector2(200, 44), TextAnchor.MiddleRight, true); tlT = UI.YazKutu(pa, "", 32, Renk.Krem, new Vector2(1, 0), new Vector2(1, 0), new Vector2(-22, 6), new Vector2(200, 40), TextAnchor.MiddleRight, true);
        saatT = UI.YazKutu(h, "", 27, Renk.Krem, GU, GU, new Vector2(-256, -132), new Vector2(226, 36), TextAnchor.MiddleRight, true, true);
        IkonDugme(h, "ikon_duraklat", GU, new Vector2(-556, -72), 84, () => Oyun.I.Duraklat(true)); telefonD = IkonDugme(h, "ikon_telefon", GU, new Vector2(-660, -72), 84, TelefonAc).gameObject;
        // Görev şeridi (plaka)
        var g = UI.Kutu("Gorev", h, SU, SU, new Vector2(56, -164), new Vector2(500, 126)); UI.Boya(g, new Color(1, .98f, .93f, .95f), "kutu_kucuk"); var s = UI.Kutu("Serit", g, Vector2.zero, new Vector2(0, .5f), Vector2.zero, Vector2.zero); s.anchorMax = new Vector2(0, 1); s.sizeDelta = new Vector2(40, -8); s.anchoredPosition = new Vector2(4, 0); UI.Boya(s, new Color(.1f, .27f, .68f), "kutu_kucuk"); UI.Yaz(s, "D", 26, Color.white, TextAnchor.LowerCenter, true);
        gorevB = UI.YazKutu(g, "", 30, Renk.Lacivert, new Vector2(0, 1), new Vector2(0, 1), new Vector2(58, -8), new Vector2(430, 38), TextAnchor.MiddleLeft, true); gorevM = UI.YazKutu(g, "", 24, new Color(.25f, .3f, .42f), new Vector2(0, 1), new Vector2(0, 1), new Vector2(58, -44), new Vector2(430, 54), TextAnchor.UpperLeft); gorevKutu = g;
        // Düğün defteri: hikâyenin para hedefi hep görünür
        var df = UI.Kutu("Defter", h, SU, SU, new Vector2(56, -300), new Vector2(500, 74)); UI.Boya(df, new Color(.45f, .09f, .13f, .94f), "kutu_kucuk", true); var db = df.gameObject.AddComponent<Button>(); db.onClick.AddListener(() => { SesYonetici.I.Efekt("tik"); DefterAc(); }); var dd = UI.Dolu("D", df, 6, 6, 6, 46); defterD = UI.Boya(dd, Renk.Altin, "kutu_kucuk"); defterD.type = Image.Type.Filled; defterD.fillMethod = Image.FillMethod.Horizontal; defterT = UI.YazKutu(df, "", 27, Renk.Krem, new Vector2(0, 1), new Vector2(0, 1), new Vector2(18, -6), new Vector2(466, 40), TextAnchor.MiddleLeft, true); defterT.resizeTextForBestFit = true; defterT.resizeTextMinSize = 18; defterT.resizeTextMaxSize = 27; defterT.verticalOverflow = VerticalWrapMode.Truncate; defterKutu = df; df.gameObject.SetActive(false);
        // İş sayacı
        var iz = UI.Kutu("Is", h, OU, OU, new Vector2(0, -28), new Vector2(460, 64)); UI.Boya(iz, new Color(.07f, .1f, .22f, .85f)); var idr = UI.Dolu("D", iz, 6, 6, 6, 6); isD = UI.Boya(idr, new Color(.95f, .5f, .2f, .9f)); isD.type = Image.Type.Filled; isD.fillMethod = Image.FillMethod.Horizontal; isT = UI.Yaz(iz, "", 28, Color.white, TextAnchor.MiddleCenter, true, true); isKutu = iz; iz.gameObject.SetActive(false);
        // Yaya denetimi
        yayaKontrol = UI.Dolu("Yaya", h); JoystickKur(yayaKontrol);
        IkonBasili(yayaKontrol, "ikon_kos", GA, new Vector2(-150, 150), 150, v => Girdi.Kos = v); havaDug = IkonDugme(yayaKontrol, "ikon_gozluk", GA, new Vector2(-320, 120), 116, HavaAt).gameObject;
        // Araba denetimi
        arabaKontrol = UI.Dolu("Araba", h); JoystickKur(arabaKontrol); IkonBasili(arabaKontrol, "ikon_gaz", GA, new Vector2(-140, 210), 176, v => Girdi.Gaz = v); IkonBasili(arabaKontrol, "ikon_fren", GA, new Vector2(-330, 140), 146, v => Girdi.Fren = v); IkonDugme(arabaKontrol, "ikon_korna", GA, new Vector2(-330, 310), 110, () => { Oyun.I.Araba.Korna(); }); IkonDugme(arabaKontrol, "ikon_kapi", GA, new Vector2(-140, 396), 110, () => { if (Mathf.Abs(Oyun.I.Araba.Hiz) < 2) Oyun.I.Oyuncu.ArabadanIn(); else Ucus("Önce dur", Renk.Kirmizi); });
        hizT = UI.YazKutu(arabaKontrol, "", 40, Color.white, OA, OA, new Vector2(0, 26), new Vector2(300, 50), TextAnchor.MiddleCenter, true, true); arabaKontrol.gameObject.SetActive(false);
        var e = UI.Kutu("Etkilesim", h, GA, GA, new Vector2(-250, 262), new Vector2(400, 96)); etki = UI.Dugme(e, Renk.Altin, Girdi.EtkilesimBas); etkiYazi = UI.Yaz(e, "", 34, Renk.Lacivert, TextAnchor.MiddleCenter, true); etkiYazi.rectTransform.offsetMin = new Vector2(20, 0); etkiYazi.rectTransform.offsetMax = new Vector2(-20, 0); etkiYazi.resizeTextForBestFit = true; etkiYazi.resizeTextMinSize = 20; etkiYazi.resizeTextMaxSize = 34; e.gameObject.SetActive(false);
        hedefOk = UI.Kutu("Hedef", h, Vector2.zero, O, Vector2.zero, new Vector2(64, 64)); hedefIkon = UI.Boya(hedefOk, Renk.Altin, "ikon_hedef"); hedefT = UI.YazKutu(hedefOk, "", 25, Color.white, OA, OU, new Vector2(0, -2), new Vector2(160, 32), TextAnchor.MiddleCenter, true, true); hedefOk.gameObject.AddComponent<Canvas>(); hedefOk.gameObject.SetActive(false); // her karede oynar: ayrı Canvas, bütün arayüz yeniden toplanmasın
    }
    RectTransform gorevKutu, isKutu, defterKutu; Image defterD; Text defterT; GameObject telefonD, havaDug, foyaK, tokK, enK;
    void JoystickKur(RectTransform ust)
    {
        var a = UI.Dolu("Cubuk", ust); a.anchorMax = new Vector2(.4f, .62f); a.offsetMin = a.offsetMax = Vector2.zero; UI.Boya(a, Color.clear, null, true); var t = UI.Kutu("Taban", a, Vector2.zero, O, new Vector2(230, 215), new Vector2(250, 250)); UI.Boya(t, new Color(1, 1, 1, .22f), "halka"); var p = UI.Kutu("Topuz", t, O, O, Vector2.zero, new Vector2(110, 110)); UI.Boya(p, new Color(1, 1, 1, .72f), "daire"); var j = a.gameObject.AddComponent<Joystick>(); j.Taban = t; j.Topuz = p;
    }
    Button IkonDugme(Transform ust, string ikon, Vector2 ank, Vector2 yer, float boy, Action tik) { var r = UI.Kutu(ikon, ust, ank, O, yer, new Vector2(boy, boy)); var b = UI.Dugme(r, new Color(.07f, .1f, .22f, .74f), tik, "daire"); UI.Ikon(r, ikon, Renk.Krem, O, Vector2.zero, boy * .58f); return b; }
    void IkonBasili(Transform ust, string ikon, Vector2 ank, Vector2 yer, float boy, Action<bool> d) { var r = UI.Kutu(ikon, ust, ank, O, yer, new Vector2(boy, boy)); UI.Boya(r, new Color(.07f, .1f, .22f, .74f), "daire", true); UI.Ikon(r, ikon, Renk.Krem, O, Vector2.zero, boy * .58f); r.gameObject.AddComponent<BasiliTut>().Degisti = d; }

    public void HudGoster(bool v) { hudH = v ? 1 : 0; hud.interactable = hud.blocksRaycasts = v; if (!v) EtkilesimGoster(null); }
    public void Gorev(string b, string m) { gorevB.text = b ?? ""; gorevM.text = m ?? ""; gorevKutu.gameObject.SetActive(!string.IsNullOrEmpty(b)); if (!string.IsNullOrEmpty(b)) StartCoroutine(Zipla(gorevKutu)); }
    public void GorevSessiz(string b, string m) { gorevB.text = b; gorevM.text = m; if (!gorevKutu.gameObject.activeSelf) gorevKutu.gameObject.SetActive(true); }
    public Vector3? HedefAl => hedef; public void MenuKapat() { menu.gameObject.SetActive(false); }
    public void Hedef(Vector3? p) { hedef = p; }
    public void IsGoster(string m, float oran) { isKutu.gameObject.SetActive(m != null); if (m == null) return; isT.text = m; isD.fillAmount = oran; }
    public void EtkilesimGoster(string m) { bool v = !string.IsNullOrEmpty(m); if (etki.gameObject.activeSelf != v) { etki.gameObject.SetActive(v); if (v) StartCoroutine(Zipla(etki.transform)); } if (v) etkiYazi.text = m; }
    IEnumerator Zipla(Transform t) { for (float a = 0; a < .25f; a += Time.unscaledDeltaTime) { float s = 1 + Mathf.Sin(a / .25f * Mathf.PI) * .08f; t.localScale = new Vector3(s, s, 1); yield return null; } t.localScale = Vector3.one; }
    public void HudYenile() { hudT = 0; gosHava = Oyun.I.D.hava; gosFoya = Oyun.I.D.foya; }
    static void Ac(GameObject g, bool v) { if (g.activeSelf != v) g.SetActive(v); }
    void HavaAt() => Isler.I.HavaAt();

    Rect sonAlan;
    void Start() => Kalite.Uygula(PlayerPrefs.GetInt("kalite", 9));
    void Update()
    {
        if (Screen.safeArea != sonAlan) { sonAlan = Screen.safeArea; GuvenliAlan(); }
        float dt = Time.unscaledDeltaTime; hud.alpha = Mathf.MoveTowards(hud.alpha, hudH, dt * 5); if (konusma.alpha > 0 && Time.unscaledTime > altYaziBitis && !sohbette) konusma.alpha = Mathf.MoveTowards(konusma.alpha, 0, dt * 4);
        if (Time.unscaledTime < bilBitis && !(Oyun.I.Durumu is OyunDurumu.Oynuyor or OyunDurumu.Menu)) bilBitis += dt; // gizliyken süresi işlemesin
        bildirim.alpha = Mathf.MoveTowards(bildirim.alpha, Time.unscaledTime < bilBitis && Oyun.I.Durumu is OyunDurumu.Oynuyor or OyunDurumu.Menu && Time.unscaledTime < bilBitis ? 1 : 0, dt * 4); if (hud.alpha <= 0) return;
        var d = Oyun.I.D; gosHava = Mathf.Lerp(gosHava, d.hava, dt * 4); gosFoya = Mathf.Lerp(gosFoya, d.foya, dt * 4); havaD.fillAmount = gosHava / 100; foyaD.fillAmount = gosFoya / 100; foyaD.color = d.foya > 75 ? Color.Lerp(Renk.Kirmizi, Color.white, Mathf.PingPong(Time.unscaledTime * 2, .5f)) : Renk.Kirmizi;
        bool ar = Oyun.I.Araba.Iceride; if (arabaKontrol.gameObject.activeSelf != ar) { arabaKontrol.gameObject.SetActive(ar); yayaKontrol.gameObject.SetActive(!ar); ((RectTransform)etki.transform).anchoredPosition = new Vector2(ar ? -440 : -250, 262); }
        HedefGuncelle(); hudT -= dt; if (hudT > 0) return; hudT = .2f;
        // Hikâyede göstergeler sırası geldikçe açılır; oyuncu ilk dakikada boğulmasın
        Ac(foyaK, d.Var("is_acik")); Ac(tokK, d.gorev > 5); Ac(enK, d.gorev > 5); Ac(telefonD, d.gorev > 5); Ac(havaDug, d.gorev > 3); bool df = d.DefterAcik; Ac(defterKutu.gameObject, df);
        if (df) { int kg = d.dugunGunu - d.gun; defterT.text = $"Düğün defteri  {d.defter:N0} / {d.DefterHedef:N0} TL · {(kg <= 0 ? "bugün" : kg + " gün")}"; defterD.fillAmount = d.defter / (float)d.DefterHedef; }
        euroT.text = $"{d.euro:N0} €"; tlT.text = $"{d.tl:N0} TL"; int s = Mathf.FloorToInt(Mathf.Repeat(d.saat, 24)), dk = Mathf.FloorToInt(d.saat % 1 * 60); saatT.text = $"{d.gun}. gün  {s:00}:{dk / 5 * 5:00}"; tokD.fillAmount = d.tok / 100; enD.fillAmount = d.enerji / 100; if (ar) hizT.text = $"{Mathf.Abs(Oyun.I.Araba.Hiz) * 3.6f:0} km/s";
        bool ic = Oyun.I.IcMekan != ""; mini.transform.parent.parent.gameObject.SetActive(!ic); if (ic) return; var p = Oyun.I.Oyuncu.transform; var uv = HaritaUV(p.position); float w = 90 / haritaAlan.z, h = 90 / haritaAlan.w; mini.uvRect = new Rect(uv.x - w / 2, uv.y - h / 2, w, h); miniOk.localRotation = Quaternion.Euler(0, 0, -p.eulerAngles.y);
        miniHedef.gameObject.SetActive(hedef.HasValue); if (hedef.HasValue) { var f = hedef.Value - p.position; var m = Vector2.ClampMagnitude(new Vector2(f.x, f.z) * (196 / 90f), 84); miniHedef.anchoredPosition = m; }
    }
    Vector2 HaritaUV(Vector3 p) => new((p.x - haritaAlan.x) / haritaAlan.z, (p.z - haritaAlan.y) / haritaAlan.w);
    void HedefGuncelle()
    {
        bool v = hedef.HasValue && Oyun.I.Durumu == OyunDurumu.Oynuyor; float m = v ? Vector3.Distance(hedef.Value, Oyun.I.Oyuncu.transform.position) : 0; v &= m > 2.5f; if (hedefOk.gameObject.activeSelf != v) hedefOk.gameObject.SetActive(v); if (!v) return;
        var c = Oyun.I.Kam.GetComponent<Camera>(); var s = c.WorldToScreenPoint(hedef.Value + Vector3.up * 2.3f); var o = Kok.rect; RectTransformUtility.ScreenPointToLocalPointInRectangle(Kok, s, null, out var q); if (s.z < 0) { q = -q; if (q.sqrMagnitude < 1) q = Vector2.down; q = q.normalized * 2000; }
        float x = o.width / 2 - 130, y = o.height / 2 - 150; float k = Mathf.Max(Mathf.Abs(q.x) / x, Mathf.Abs(q.y) / y); if (k > 1) q /= k; float ust = o.height / 2 - 350; if (q.y > ust && (q.x < 620 - o.width / 2 || q.x > o.width / 2 - 330)) q.y = ust; /* köşedeki yazıların üstüne binmez */ hedefOk.anchorMin = hedefOk.anchorMax = O; hedefOk.anchoredPosition = q + Vector2.up * Mathf.Sin(Time.unscaledTime * 4) * 6; int mt = Mathf.RoundToInt(m); if (mt != sonM) { sonM = mt; hedefT.text = mt + " m"; }
    }

    // ================= KONUŞMA =================
    bool sohbette; Image konusSerit;
    void KonusmaKur()
    {
        var k = UI.Kutu("Konusma", Kok, OA, OA, new Vector2(0, 34), new Vector2(1180, 168)); konusma = k.gameObject.AddComponent<CanvasGroup>(); konusma.alpha = 0; konusma.blocksRaycasts = false; UI.Boya(k, new Color(.05f, .08f, .18f, .88f));
        var pl = UI.Kutu("Plaka", k, SU, new Vector2(0, .5f), new Vector2(36, 2), new Vector2(340, 54)); UI.Boya(pl, Color.white, "kutu_kucuk"); var s = UI.Kutu("Serit", pl, new Vector2(0, .5f), new Vector2(0, .5f), new Vector2(3, 0), new Vector2(46, 48)); konusSerit = UI.Boya(s, new Color(.1f, .27f, .68f), "kutu_kucuk"); konusUlke = UI.Yaz(s, "D", 24, Color.white, TextAnchor.LowerCenter, true); konusAd = UI.Yaz(pl, "", 30, new Color(.08f, .08f, .1f), TextAnchor.MiddleCenter, true); konusAd.rectTransform.offsetMin = new Vector2(50, 0);
        konusMetin = UI.Yaz(k, "", 40, Renk.Krem, TextAnchor.MiddleLeft); konusMetin.rectTransform.offsetMin = new Vector2(44, 14); konusMetin.rectTransform.offsetMax = new Vector2(-44, -30); konusAlt = UI.YazKutu(k, "", 29, Renk.Altin, new Vector2(0, 0), new Vector2(0, 0), new Vector2(44, 8), new Vector2(1090, 38), TextAnchor.MiddleLeft);
        var a = UI.Dolu("Atla", Kok); UI.Boya(a, Color.clear, null, true); konusAtla = a.gameObject.AddComponent<Button>(); konusAtla.transition = Selectable.Transition.None; konusAtla.onClick.AddListener(() => atla = true); a.gameObject.SetActive(false); secimKok = UI.Kutu("Secim", Kok, new Vector2(1, .5f), new Vector2(1, .5f), new Vector2(-50, 40), new Vector2(720, 520));
    }
    void KonusmaYaz(string ad, string m, string alt)
    {
        bool de = ad is "Orhan" or "Melisa (kızın)" or "Frau Krüger" or "Turist" or "Dilara (Köln)"; bool nl = ad is "Hollandalı Rüstem" or "Ozan"; konusUlke.text = nl ? "NL" : de ? "D" : "TR"; konusSerit.color = de || nl ? new Color(.1f, .27f, .68f) : new Color(.8f, .15f, .15f); konusAd.text = ad; konusMetin.text = m; bool var_ = !string.IsNullOrEmpty(alt); konusAlt.text = alt ?? ""; konusMetin.alignment = var_ ? TextAnchor.UpperLeft : TextAnchor.MiddleLeft; konusMetin.fontSize = m.Length > 105 ? 34 : 40; ((RectTransform)konusma.transform).sizeDelta = new Vector2(1180, var_ ? 270 : 168); konusAlt.rectTransform.sizeDelta = new Vector2(1090, 92); konusma.alpha = 1;
    }
    public void AltYazi(string ad, string m, float sure) { if (sohbette) return; KonusmaYaz(ad, m, null); altYaziBitis = Time.unscaledTime + sure; }
    public void SohbetModu(bool v) { sohbette = v; konusAtla.gameObject.SetActive(v); atla = false; if (!v) { konusma.alpha = 0; UI.Temizle(secimKok); } }
    public void KonusmaGoster(string ad, string m, string alt) { atla = false; KonusmaYaz(ad, m, alt); }
    public bool AtlaAl() { bool a = atla || Input.GetKeyDown(KeyCode.Space); atla = false; return a; }
    /// <summary>Paralı seçenek için cepte para var mı? Hiçbiri olmuyorsa ilk seçenek açık kalır, konuşma tıkanmaz.</summary>
    static bool Yeter(Secenek x) { var d = Oyun.I.D; return (x.euro >= 0 || d.euro + d.tl / (d.kur * 1.02f) >= -x.euro) && (x.tl >= 0 || d.Odeyebilir(-x.tl)); }
    public void Secim(Secenek[] s, Action<int> sec)
    {
        UI.Temizle(secimKok); float y = (s.Length - 1) * 58; bool hicbiri = !Array.Exists(s, Yeter);
        for (int i = 0; i < s.Length; i++)
        {
            int j = i; var r = UI.Kutu("Secim" + i, secimKok, new Vector2(1, .5f), new Vector2(1, .5f), new Vector2(0, y - i * 116), new Vector2(700, 102)); UI.Dugme(r, Renk.Krem, () => { UI.Temizle(secimKok); sec(j); }, "kutu", "onay").interactable = Yeter(s[i]) || hicbiri && i == 0; var t = UI.Yaz(r, s[i].m, 34, Renk.Lacivert, TextAnchor.MiddleLeft, true); t.rectTransform.offsetMin = new Vector2(34, 0); t.rectTransform.offsetMax = new Vector2(-110, 0); t.resizeTextForBestFit = true; t.resizeTextMaxSize = 34; t.resizeTextMinSize = 22;
            string e = s[i].euro != 0 ? $"{s[i].euro:+#;−#} €" : s[i].tl != 0 ? $"{s[i].tl:+#;−#} TL" : ""; if (e != "") UI.YazKutu(r, e, 26, s[i].euro + s[i].tl < 0 ? Renk.Kirmizi : new Color(.1f, .5f, .25f), new Vector2(1, .5f), new Vector2(1, .5f), new Vector2(-24, 0), new Vector2(150, 50), TextAnchor.MiddleRight, true); StartCoroutine(Kay(r, i * .05f));
        }
    }
    IEnumerator Kay(RectTransform r, float g) { var h = r.anchoredPosition; float t = -g; while (t < .22f) { if (!r) yield break; t += Time.unscaledDeltaTime; float k = 1 - Mathf.Pow(1 - Mathf.Clamp01(t / .22f), 3); r.anchoredPosition = h + Vector2.right * 260 * (1 - k); yield return null; } }

    // ================= BİLDİRİM =================
    void BildirimKur()
    {
        var b = UI.Kutu("Bildirim", Kok, OU, OU, new Vector2(0, -110), new Vector2(770, 146)); bildirim = b.gameObject.AddComponent<CanvasGroup>(); bildirim.alpha = 0; bildirim.blocksRaycasts = false; UI.Boya(b, Renk.Krem); bilB = UI.YazKutu(b, "", 40, Renk.Kirmizi, OU, OU, new Vector2(0, -12), new Vector2(720, 48), TextAnchor.MiddleCenter, true); bilM = UI.YazKutu(b, "", 28, Renk.Lacivert, OA, OA, new Vector2(0, 14), new Vector2(720, 70), TextAnchor.MiddleCenter);
    }
    public void Bildir(string b, string m, float sure = 5) { bilB.text = b; bilM.text = m; bilBitis = Time.unscaledTime + sure; SesYonetici.I.Efekt("gorev", .7f); }
    public void Ucus(string m, Color c) => StartCoroutine(UcusAk(m, c)); int ucusN;
    IEnumerator UcusAk(string m, Color c)
    {
        int n = ucusN++; yield return new WaitForSecondsRealtime(n * .18f); var t = UI.YazKutu(ucusKok, m, 40, c, SU, SU, Vector2.zero, new Vector2(480, 50), TextAnchor.MiddleLeft, true, true); for (float a = 0; a < 1.7f; a += Time.unscaledDeltaTime) { t.rectTransform.anchoredPosition = new Vector2(0, -n * 48 + Mathf.Sin(Mathf.Min(1, a * 4) * Mathf.PI / 2) * 24); t.color = new Color(c.r, c.g, c.b, Mathf.Clamp01((1.7f - a) * 2)); yield return null; } Destroy(t.gameObject); ucusN = Mathf.Max(0, ucusN - 1);
    }
    /// <summary>Duraklatınca kararma ve kart da durur.</summary>
    static float Akan => Time.timeScale == 0 ? 0 : Time.unscaledDeltaTime;
    public IEnumerator Karart(float h) { karartma.blocksRaycasts = true; float b = karartma.alpha; for (float t = 0; t < .35f; t += Akan) { karartma.alpha = Mathf.Lerp(b, h, t / .35f); yield return null; } karartma.alpha = h; karartma.blocksRaycasts = h > 0; }
    /// <summary>Siyah ekranda kart: gün başlangıcı ve bölüm adı.</summary>
    public IEnumerator GunKarti(int gun, string m, string baslik = null)
    {
        UI.Temizle(gunKarti); gunKarti.gameObject.SetActive(true); UI.YazKutu(gunKarti, baslik ?? $"{gun}. Gün", 110, Renk.Altin, O, O, new Vector2(0, 80), new Vector2(1600, 140), TextAnchor.MiddleCenter, true); UI.YazKutu(gunKarti, m, 40, Renk.Krem, O, O, new Vector2(0, -80), new Vector2(1300, 220)); yield return Bekle(Oyun.I.Hizli ? .2f : Mathf.Max(2.8f, 1.2f + (m ?? "").Length * .06f)); gunKarti.gameObject.SetActive(false);
    }
    IEnumerator Bekle(float s) { for (float t = 0; t < s; t += Akan) { if (t > .6f && Akan > 0 && Input.GetMouseButtonDown(0)) break; yield return null; } }

    // ================= PANEL =================
    RectTransform PanelAc(string baslik, float g, float y, Action kapandi = null)
    {
        UI.Temizle(panel); panel.gameObject.SetActive(true); panelKapandi = kapandi; if (Oyun.I.Durumu == OyunDurumu.Oynuyor) { Oyun.I.DurumAyarla(OyunDurumu.Sahne); paneldenDon = true; }
        var k = UI.Kutu("Kutu", panel, O, O, Vector2.zero, new Vector2(g, y)); UI.Boya(k, Renk.Krem, "kutu", true); UI.YazKutu(k, baslik, 50, Renk.Lacivert, OU, OU, new Vector2(0, -18), new Vector2(g - 220, 70), TextAnchor.MiddleCenter, true); var c = UI.Kutu("Kapat", k, GU, O, new Vector2(-54, -54), new Vector2(76, 76)); UI.Dugme(c, Renk.Kirmizi, PanelKapat, "daire", "iptal"); UI.Ikon(c, "ikon_carpi", Color.white, O, Vector2.zero, 40); StartCoroutine(Zipla(k)); return k;
    }
    bool paneldenDon;
    public void PanelKapat() { panel.gameObject.SetActive(false); if (paneldenDon) { paneldenDon = false; if (Oyun.I.Durumu == OyunDurumu.Sahne) Oyun.I.DurumAyarla(OyunDurumu.Oynuyor); } var a = panelKapandi; panelKapandi = null; a?.Invoke(); }
    public void Liste(string baslik, string aciklama, List<Madde> m, Action kapandi = null)
    {
        bool cift = m.Count > 5; float g = cift ? 1500 : 980; int sat = cift ? (m.Count + 1) / 2 : m.Count; float y = 190 + sat * 118 + (string.IsNullOrEmpty(aciklama) ? 0 : 60); var k = PanelAc(baslik, g, Mathf.Min(980, y), kapandi); float yy = -104; if (!string.IsNullOrEmpty(aciklama)) { UI.YazKutu(k, aciklama, 29, new Color(.3f, .34f, .46f), OU, OU, new Vector2(0, yy), new Vector2(g - 120, 64)); yy -= 72; }
        for (int i = 0; i < m.Count; i++)
        {
            var e = m[i]; float w = cift ? g / 2 - 60 : g - 90, x = cift ? (i % 2 == 0 ? -g / 4 + 8 : g / 4 - 8) : 0; var r = UI.Kutu("Madde", k, OU, OU, new Vector2(x, yy - (cift ? i / 2 : i) * 116), new Vector2(w, 104)); var b = UI.Dugme(r, e.Aktif ? Color.white : new Color(.88f, .86f, .82f), () => { PanelKapat(); e.Is?.Invoke(); }); b.interactable = e.Aktif; float sol = 34; if (e.Ikon != null) { UI.Ikon(r, e.Ikon, Renk.Lacivert, new Vector2(0, .5f), new Vector2(60, 0), 62); sol = 110; }
            var t = UI.Yaz(r, e.Yazi, 34, e.Aktif ? Renk.Lacivert : Renk.Gri, e.Alt == null ? TextAnchor.MiddleLeft : TextAnchor.UpperLeft, true); t.rectTransform.offsetMin = new Vector2(sol, 8); t.rectTransform.offsetMax = new Vector2(-20, -10); if (e.Alt != null) { var a = UI.Yaz(r, e.Alt, 25, new Color(.38f, .42f, .54f), TextAnchor.LowerLeft); a.rectTransform.offsetMin = new Vector2(sol, 12); a.rectTransform.offsetMax = new Vector2(-20, 0); }
        }
    }
    /// <summary>Düğün defteri: kalemler, kalan borç ve ödeme.</summary>
    public void DefterAc()
    {
        var d = Oyun.I.D; if (Oyun.I.Durumu != OyunDurumu.Oynuyor || !d.DefterAcik) return; int kal = d.DefterHedef - d.defter, ak = d.AcikKalem; var s = ""; for (int i = 0; i < Durum.Kalem.Length; i++) s += (i > 0 ? "  ·  " : "") + (i < ak ? $"{Durum.KalemAd[i]}: ödendi" : $"{Durum.KalemAd[i]}: {Durum.Kalem[i]:N0} TL"); if (d.Var("bin_kisi")) s += $"  ·  Bin kişilik yemek: {Durum.EkYemek:N0} TL";
        int siradaki = ak < Durum.Kalem.Length ? Durum.KalemToplam(ak + 1) - d.defter : kal; var l = new List<Madde>(); void Ode(string ad, int t) { int x = Mathf.Min(t, kal); if (x > 0) l.Add(new(ad, $"{x:N0} TL", () => { int o = d.DefterOde(x); if (o > 0) { Ucus($"Deftere {o:N0} TL", Renk.Altin); SesYonetici.I.Efekt("kasa"); Bildir("Deftere yazıldı", d.defter >= d.DefterHedef ? "Bütün kalemler kapandı!" : $"Kalan: {d.DefterHedef - d.defter:N0} TL"); } }, d.Odeyebilir(x), "ikon_para")); }
        if (d.Var("bin_kisi")) { l.Add(new("Halan bekliyor", "Otuz bin lira cebinden çıkmaz. Önce sofraya git, konuş", null, false, "ikon_tabak")); }
        else if (kal > 0) { Ode(ak < Durum.Kalem.Length ? $"Sıradakini kapat: {Durum.KalemAd[ak]}" : "Kalanı kapat", siradaki); if (siradaki > 5000) Ode("5.000 TL yatır", 5000); int hepsi = Mathf.Min(d.Servet, kal); if (hepsi > 0 && hepsi != siradaki) Ode("Cebindekinin hepsini yatır", hepsi); }
        l.Add(new("Kapat", kal > 0 ? "Euroyu önce dövizcide bozdur, daha çok TL eder" : "Defter tamam, düğüne hazırsın", null, true, "ikon_carpi")); Liste("Düğün Defteri", s, l);
    }
    void TelefonAc()
    {
        var d = Oyun.I.D; if (d.DefterAcik) { Liste("Telefon", $"Bugün 1 € = {d.kur:0.00} TL", new List<Madde> { new("Düğün defteri", $"{d.defter:N0} / {d.DefterHedef:N0} TL", DefterAc, true, "ikon_banka"), IsMadde(), new("Harita", "Nerede ne var", HaritaAc, true, "ikon_hedef"), ArabaMadde() }); return; }
        Liste("Telefon", $"Bugün 1 € = {d.kur:0.00} TL  ·  {(d.taksitGunu > 500 ? "Araba kirası henüz istenmedi" : $"Araba kirası: {Durum.Taksit} €, {Mathf.Max(0, d.taksitGunu - d.gun)} gün kaldı")}", new List<Madde> {
            new("Harita", "Nerede ne var", HaritaAc, true, "ikon_hedef"), IsMadde(),
            new("Araba kirasını öde", $"Frau Krüger bekliyor · {Durum.Taksit} €", () => { if (d.TaksitOde()) { Bildir("Kira ödendi", "Frau Krüger: \"Vielen Dank!\" (Çok teşekkürler!)"); SesYonetici.I.Efekt("onay"); Oyun.I.FoyaEkle(-6); } else Ucus("Para yetmiyor", Renk.Kirmizi); }, d.taksitGunu < 500, "ikon_banka"), ArabaMadde() });
    }
    Madde IsMadde() => new("Gizli işler", Isler.I.Var ? "Elindeki işi bırak" : "Kimse görmeden para kazan", Isler.I.ListeAc, Isler.I.Acik, "ikon_canta");
    Madde ArabaMadde() => new("Arabayı çağır", "Emre getirsin · 150 TL", () => { if (Oyun.I.IcMekan == "" && !Isler.I.Var && Oyun.I.Harca(150)) StartCoroutine(Oyun.I.Gecis(() => { var g = Oyun.I.Oyuncu.transform.position; var ag = new YolAgi(Veri.Harita.yol); var n = ag.Yakin(g); Oyun.I.Araba.Isinla(ag.D[n], Quaternion.LookRotation(Vector3.ProjectOnPlane(ag.D[ag.K[n][0]] - ag.D[n], Vector3.up))); })); }, !Oyun.I.Araba.Iceride && Oyun.I.D.gorev > 1 && Oyun.I.IcMekan == "" && !Isler.I.Var, "ikon_araba");
    void HaritaAc()
    {
        var k = PanelAc("Fıstıklı Mahallesi", 1500, 990); var r = UI.Kutu("Harita", k, O, O, new Vector2(0, -34), new Vector2(1000, 1000 * haritaAlan.w / haritaAlan.z)); float ol = Mathf.Min(1, 850 / r.sizeDelta.y); r.sizeDelta *= ol; var im = r.gameObject.AddComponent<RawImage>(); im.texture = haritaDoku; im.raycastTarget = false;
        void Isaret(Vector3 p, string ad, Color c, float b) { var u = HaritaUV(p); var i = UI.Ikon(r, "daire", c, u, Vector2.zero, b); if (ad != null) UI.YazKutu(i.transform, ad, 23, Color.white, O, new Vector2(.5f, 0), new Vector2(0, b / 2), new Vector2(240, 30), TextAnchor.MiddleCenter, true, true).gameObject.AddComponent<Outline>().effectColor = Renk.Gece; }
        foreach (var (n, a) in new[] { ("hala_kapi", "Halamın evi"), ("kahvehane_kapi", "Kıraathane"), ("bakkal_kapi", "Bakkal"), ("doviz_kapi", "Döviz"), ("berber_kapi", "Berber"), ("lokanta_kapi", "Lokanta"), ("kuyumcu_kapi", "Kuyumcu"), ("oto_yikama", "Oto yıkama"), ("insaat", "Senin daire"), ("dugun_kapi", "Düğün salonu"), ("taksi_duragi", "Taksi"), ("cay_bahcesi", "Çay bahçesi"), ("otel_kapi", "Otel") }) Isaret(Veri.Nokta(n).P, a, Renk.Altin, 20);
        if (hedef.HasValue) Isaret(hedef.Value, "Hedef", Renk.Kirmizi, 32); Isaret(Oyun.I.Araba.transform.position, "Araban", Renk.Yesil, 24); var o = UI.Ikon(r, "ikon_ok", Renk.Mavi, HaritaUV(Oyun.I.Oyuncu.transform.position), Vector2.zero, 54); o.transform.localRotation = Quaternion.Euler(0, 0, -Oyun.I.Oyuncu.transform.eulerAngles.y);
        UI.YazKutu(k, "© OpenStreetMap katkıcıları", 22, Renk.Gri, GA, GA, new Vector2(-30, 14), new Vector2(420, 30), TextAnchor.MiddleRight);
    }

    // ================= MENÜ =================
    public void MenuGoster()
    {
        UI.Temizle(menu); menu.gameObject.SetActive(true); duraklat.gameObject.SetActive(false); panel.gameObject.SetActive(false); Mini.gameObject.SetActive(false); SohbetModu(false); Hedef(null); Gorev(null, null); IsGoster(null, 0);
        var g = UI.Dolu("Golge", menu); g.anchorMax = new Vector2(.62f, 1); UI.Boya(g, new Color(.04f, .06f, .16f, .9f), "gecis");
        var pl = UI.Kutu("Plaka", menu, new Vector2(0, .5f), new Vector2(0, .5f), new Vector2(110, 300), new Vector2(830, 190)); UI.Boya(pl, new Color(.98f, .97f, .94f)); pl.localRotation = Quaternion.Euler(0, 0, 1.6f); var se = UI.Kutu("Serit", pl, new Vector2(0, .5f), new Vector2(0, .5f), new Vector2(8, 0), new Vector2(92, 174)); UI.Boya(se, new Color(.1f, .27f, .68f)); UI.Yaz(se, "D", 60, Color.white, TextAnchor.LowerCenter, true); UI.Ikon(se, "ikon_yildizlar", Renk.Altin, new Vector2(.5f, .7f), Vector2.zero, 74); var bt = UI.Yaz(pl, "ALMANCI", 142, new Color(.09f, .09f, .11f), TextAnchor.MiddleCenter, true); bt.rectTransform.offsetMin = new Vector2(96, 0); bt.horizontalOverflow = HorizontalWrapMode.Overflow;
        UI.YazKutu(menu, "SIMULATOR", 58, Renk.Altin, new Vector2(0, .5f), new Vector2(0, .5f), new Vector2(218, 172), new Vector2(700, 66), TextAnchor.MiddleLeft, true, true); UI.YazKutu(menu, "\"Oralar kötü yeğenim. Ama kurulu düzenim var.\"", 32, Renk.Krem, new Vector2(0, .5f), new Vector2(0, .5f), new Vector2(120, 112), new Vector2(860, 44), TextAnchor.MiddleLeft, false, true);
        float y = 10; bool kayit = Durum.KayitVar; if (kayit) { MenuDugme("Devam et", Renk.Altin, Renk.Lacivert, ref y, () => MenudenCik(() => Oyun.I.DevamEt())); }
        MenuDugme(kayit ? "Baştan başla" : "Oyna", kayit ? Renk.Krem : Renk.Altin, Renk.Lacivert, ref y, () => YeniSor(kayit, true)); bool ser = SerbestAcik; MenuDugme(ser ? "Serbest gezinti" : "Serbest gezinti (kilitli)", ser ? Renk.Krem : new Color(.55f, .57f, .63f, .85f), Renk.Lacivert, ref y, () => { if (ser) YeniSor(kayit, false); else { Liste("Önce mahalleyle tanış", "Serbest gezinti, hikâyede kız isteme bölümünü bitirince açılır.", new List<Madde> { new("Tamam", null, null) }); panel.SetSiblingIndex(menu.GetSiblingIndex() + 1); } }); MenuDugme("Ayarlar", new Color(.2f, .27f, .46f, .95f), Renk.Krem, ref y, AyarAc);
        UI.YazKutu(menu, "Bu oyundaki bütün kişiler ve olaylar kurgudur. Tanıdık geldiyse sizin enişteniz de böyledir.", 23, new Color(1, 1, 1, .6f), SA, SA, new Vector2(120, 26), new Vector2(1100, 34), TextAnchor.MiddleLeft);
        UI.YaziDugme(menu, "Kaynaklar", new Color(.2f, .27f, .46f, .95f), Renk.Krem, GA, GA, new Vector2(-40, 26), new Vector2(230, 72), KaynakAc, 28);
    }
    /// <summary>Serbest gezinti, mahalleyle tanışma bölümleri bitince açılır.</summary>
    public static bool SerbestAcik { get => PlayerPrefs.GetInt("serbest", 0) == 1; set { PlayerPrefs.SetInt("serbest", value ? 1 : 0); PlayerPrefs.Save(); } }
    /// <summary>Lisansların istediği kaynak yazısı. Ayrıntılı liste: docs/KAYNAKLAR.md</summary>
    void KaynakAc()
    {
        var k = PanelAc("Kaynaklar", 1500, 900); panel.SetSiblingIndex(transform.childCount - 2);
        UI.YazKutu(k, "Harita verisi: © OpenStreetMap katkıcıları, ODbL 1.0 (openstreetmap.org/copyright)\nKarakter ve giysi parçaları: MakeHuman / MPFB topluluğu (CC0). CC BY parçalar: Elvaerwyn (CC BY, CC BY 4.0), Mindfront (CC BY 4.0), culturalibre (CC BY), punkduck (CC BY 3.0, CC BY 4.0). Birleştirildi, sadeleştirildi, yeniden boyandı.\ncreativecommons.org/licenses/by/3.0 · creativecommons.org/licenses/by/4.0\nDokular ve bazı eşyalar: Poly Haven (CC0)\nHareketler: mocap.cs.cmu.edu, NSF EIA-0196217 desteğiyle\nYazı tipi: Baloo 2, SIL OFL 1.1", 28, Renk.Lacivert, OU, OU, new Vector2(0, -110), new Vector2(1380, 740), TextAnchor.UpperLeft);
    }
    void MenuDugme(string m, Color c, Color yc, ref float y, Action a) { UI.YaziDugme(menu, m, c, yc, new Vector2(0, .5f), new Vector2(0, .5f), new Vector2(116, y), new Vector2(480, 98), a, 44); y -= 114; }
    void YeniSor(bool kayit, bool hikaye) { if (!kayit) { MenudenCik(() => Oyun.I.YeniOyun(hikaye)); return; } Liste("Baştan mı?", "Kayıtlı oyunun üstüne yazılacak.", new List<Madde> { new("Evet, sıfırdan başla", null, () => MenudenCik(() => Oyun.I.YeniOyun(hikaye))), new("Yok, dursun", null, null) }); panel.SetSiblingIndex(menu.GetSiblingIndex() + 1); }
    void MenudenCik(Action a) => StartCoroutine(MenuCikis(a)); bool cikiyor;
    IEnumerator MenuCikis(Action a) { if (cikiyor) yield break; cikiyor = true; yield return Karart(1); menu.gameObject.SetActive(false); a(); cikiyor = false; if (!(Oyun.I.D.hikaye && (Oyun.I.D.gorev is 0 or 1))) yield return Karart(0); }
    public void DuraklatmaGoster(bool v)
    {
        duraklat.gameObject.SetActive(v); if (!v) return; UI.Temizle(duraklat); var k = UI.Kutu("Kutu", duraklat, O, O, Vector2.zero, new Vector2(680, 640)); UI.Boya(k, Renk.Krem); UI.YazKutu(k, "Çay molası", 60, Renk.Lacivert, OU, OU, new Vector2(0, -28), new Vector2(600, 80), TextAnchor.MiddleCenter, true);
        float y = -140; Button B(string m, Color c, Color yc, Action a) { var b = UI.YaziDugme(k, m, c, yc, OU, OU, new Vector2(0, y), new Vector2(540, 98), a, 40); y -= 114; return b; } Button kb = null;
        B("Devam", Renk.Altin, Renk.Lacivert, () => Oyun.I.Duraklat(false)); kb = B("Kaydet", Color.white, Renk.Lacivert, () => { bool u = Oyun.I.KayitUygun; if (u) Oyun.I.Kaydet(); kb.GetComponentInChildren<Text>().text = u ? "Kaydedildi" : "Konuşma bitince kaydet"; }); B("Ayarlar", Color.white, Renk.Lacivert, AyarAc); B("Ana menü", Color.white, Renk.Kirmizi, () => { if (Oyun.I.KayitUygun) Oyun.I.Kaydet(); Oyun.I.MenuAc(); });
    }
    void AyarAc()
    {
        var k = PanelAc("Ayarlar", 1060, 900); panel.SetSiblingIndex(transform.childCount - 2); float y = -130; var s = SesYonetici.I;
        RectTransform Satir(string m) { var r = UI.Kutu(m, k, OU, OU, new Vector2(0, y), new Vector2(920, 84)); UI.Yaz(r, m, 36, Renk.Lacivert, TextAnchor.MiddleLeft, true); y -= 96; return r; }
        UI.Kaydirgac(Satir("Konuşma sesi"), Vector2.zero, new Vector2(480, 54), s.KonusmaSes, v => { s.KonusmaSes = v; s.AyarKaydet(); }); UI.Kaydirgac(Satir("Müzik"), Vector2.zero, new Vector2(480, 54), s.MuzikSes, v => { s.MuzikSes = v; s.AyarKaydet(); }); UI.Kaydirgac(Satir("Efektler"), Vector2.zero, new Vector2(480, 54), s.EfektSes, v => { s.EfektSes = v; s.AyarKaydet(); });
        UI.Kaydirgac(Satir("Kamera hızı"), Vector2.zero, new Vector2(480, 54), PlayerPrefs.GetFloat("bakis", .5f), v => { PlayerPrefs.SetFloat("bakis", v); Girdi.BakisHizi = v * 1.6f + .2f; });
        void Sec(string m, string ad, (string, int)[] d, int vars, Action<int> uy) { var r = Satir(m); for (int i = 0; i < d.Length; i++) { int v = d[i].Item2; bool sec = PlayerPrefs.GetInt(ad, vars) == v; UI.YaziDugme(r, d[i].Item1, sec ? Renk.Altin : Color.white, Renk.Lacivert, new Vector2(1, .5f), new Vector2(1, .5f), new Vector2(-(d.Length - 1 - i) * 164, 0), new Vector2(154, 72), () => { PlayerPrefs.SetInt(ad, v); uy(v); PlayerPrefs.Save(); AyarAc(); }, 30); } }
        Sec("Akıcılık", "fps", new[] { ("30", 30), ("60", 60) }, 60, v => Application.targetFrameRate = v); Sec("Görüntü", "kalite", new[] { ("Oto", 9), ("Hafif", 0), ("Orta", 1), ("Güzel", 2) }, 9, Kalite.Uygula); Sec("Titreşim", "titresim", new[] { ("Kapalı", 0), ("Açık", 1) }, 1, v => { });
    }
}
