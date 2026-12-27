using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public enum OyunDurumu { Menu, Oynuyor, Sohbet, MiniOyun, Sahne, Duraklat }

/// <summary>Oyunun kalbi: durum makinesi, zaman, mekân geçişi, kişilerin tekil örnekleri, kayıt.</summary>
public class Oyun : MonoBehaviour
{
    public static Oyun I;
    public Durum D = new();
    public OyunDurumu Durumu { get; private set; } = OyunDurumu.Menu;
    public Oyuncu Oyuncu; public Kamera Kam; public Araba Araba;
    public Transform Mekanlar; public Transform SehirKok;
    public string IcMekan = ""; Vector3 donusYeri; Quaternion donusYonu;
    readonly Dictionary<string, Karakter> kisiler = new(); public readonly System.Random Rast = new();
    public static int MaskeZemin, MaskeEngel; OyunDurumu onceki; float kayitT; bool uyuyor;
    public bool Hizli;   // otomatik denemede bekleme sürelerini kısaltır

    void Awake()
    {
        Physics.queriesHitTriggers = false; I = this; MaskeZemin = LayerMask.GetMask("Zemin", "Ic"); MaskeEngel = LayerMask.GetMask("Zemin", "Bina", "Ic");
        System.Globalization.CultureInfo.CurrentCulture = new System.Globalization.CultureInfo("tr-TR"); // 1.500 TL, 55,30
        Application.targetFrameRate = PlayerPrefs.GetInt("fps", 60); QualitySettings.vSyncCount = 0; Screen.sleepTimeout = SleepTimeout.NeverSleep;
        Physics.IgnoreLayerCollision(LayerMask.NameToLayer("Karakter"), LayerMask.NameToLayer("Karakter"));
    }
    IEnumerator Start()
    {
        Gemi.Filo(SehirKok); MekanKapat(); yield return null;
        foreach (var id in SabitKisiler.Keys) KisiYerlestir(id);
        MenuAc();
    }

    // ---------- Kişiler ----------
    static readonly Dictionary<string, (string nokta, string anim, float yan)> SabitKisiler = new()
    {
        ["halime"] = ("hala_kapi", "idle", 1.4f), ["emre"] = ("hala_kapi", "telefon", 3.4f), ["rifat"] = ("kahvehane_kapi", "idle", 1.6f), ["nevzat"] = ("meydan", "otur", 0),
        ["kadir"] = ("bakkal_kapi", "yaslan", 1.6f), ["tayfun"] = ("emlakci_kapi", "telefon", 1.5f), ["bulent"] = ("taksi_duragi", "yaslan", 1.2f), ["mujgan"] = ("balkon_mujgan", "yaslan", 0),
        ["sercan"] = ("berber_kapi", "idle", 1.5f), ["dilara"] = ("iskele", "telefon", 2.6f), ["cenk"] = ("cay_bahcesi", "telefon", 2.8f), ["elif"] = ("bakkal_kapi", "idle", -1.7f), ["rustem"] = ("lokanta_kapi", "telefon", 1.8f)
    };
    public Karakter Kisi(string id)
    {
        if (id == "orhan") return Oyuncu.K;
        if (kisiler.TryGetValue(id, out var k) && k) return k;
        var y = Veri.Nokta(SabitKisiler.TryGetValue(id, out var s) ? s.nokta : "meydan");
        k = kisiler[id] = Karakter.Yarat(id, y.P, y.Q, transform, kilik.TryGetValue(id, out var kl) ? kl : null); k.CarpanEkle(); return k;
    }
    readonly Dictionary<string, string> kilik = new();
    /// <summary>Kişinin kıyafetini değiştirir (damatlık, gelinlik). null: gündelik.</summary>
    public void Kilik(string id, string model) { if ((kilik.TryGetValue(id, out var e) ? e : null) == model) return; if (model == null) kilik.Remove(id); else kilik[id] = model; if (kisiler.TryGetValue(id, out var k) && k) { bool acik = k.gameObject.activeSelf; var p = k.transform.position; var q = k.transform.rotation; string a = k.Simdiki; Destroy(k.gameObject); kisiler.Remove(id); if (acik) KisiKoy(id, p, q, string.IsNullOrEmpty(a) ? "idle" : a); } }
    public void KilikSifirla() { foreach (var id in new List<string>(kilik.Keys)) Kilik(id, null); }
    public bool KisiVar(string id) => kisiler.TryGetValue(id, out var k) && k;
    public Karakter KisiKoy(string id, Vector3 p, Quaternion q, string anim = "idle")
    {
        var k = Kisi(id); k.gameObject.SetActive(true); k.transform.SetPositionAndRotation(p, q); k.Oynat(anim, 0); k.Bak(null); return k;
    }
    public void KisiYerlestir(string id)
    {
        if (!SabitKisiler.TryGetValue(id, out var s) || id == "rustem" && D.gorev < 5) { if (KisiVar(id)) Destroy(kisiler[id].gameObject); kisiler.Remove(id); return; }
        var y = Veri.Nokta(s.nokta); var p = y.P + y.Q * Vector3.right * s.yan; if (id != "mujgan") p = Zemin(p);
        var q = y.Q;
        if (id == "nevzat") { float en = 900; foreach (var e in Veri.Harita.esya) if (e.m == "bank" && (e.P - y.P).sqrMagnitude < en) { en = (e.P - y.P).sqrMagnitude; q = e.Q; p = e.P + q * new Vector3(.3f, -.02f, .04f); } } // çınarın altındaki bankta oturur
        KisiKoy(id, p, q, s.anim);
    }
    public void KisileriToparla() { foreach (var id in new List<string>(kisiler.Keys)) KisiYerlestir(id); }
    /// <summary>Kişiyi oyuncunun yanına, boş ve düz bir yere koyar.</summary>
    public Karakter KisiYanina(string id, float u = 1.7f)
    {
        var t = Oyuncu.transform; Vector3 iyi = t.position + t.right * u; foreach (var a in new[] { 65, -65, 100, -100, 140, -140, 35, -35, 180 }) { var p = Zemin(t.position + Quaternion.Euler(0, a, 0) * t.forward * u); if (Mathf.Abs(p.y - t.position.y) > .5f || Physics.CheckCapsule(p + Vector3.up * .5f, p + Vector3.up * 1.5f, .3f, Kamera.MaskeCekim)) continue; iyi = p; break; }
        var y = t.position - iyi; y.y = 0; return KisiKoy(id, iyi, Quaternion.LookRotation(y), "dinle");
    }
    static Transform kopru; /// <summary>Boğaz köprüsünün ortası; manzara çekimleri buraya bakar.</summary>
    public static Vector3 KopruYeri { get { if (!kopru) foreach (Transform t in I.SehirKok) if (t.name.StartsWith("ufuk_kopru")) kopru = t; if (!kopru) return new Vector3(260, 20, 420); var r = kopru.GetComponentInChildren<Renderer>(); return r ? r.bounds.center : kopru.position; } }
    public static Vector3 IcZeminli(Vector3 p) => Zemin(p);
    public static Vector3 Zemin(Vector3 p) => Physics.Raycast(p + Vector3.up * 2.5f, Vector3.down, out var h, 12, MaskeZemin) ? h.point : p;

    // ---------- Durum ----------
    public void DurumAyarla(OyunDurumu d)
    {
        // Duraklatmadayken akan bir sahne durumu ezmesin; devam edilince yeni duruma dönülür.
        if (Durumu == OyunDurumu.Duraklat && d != OyunDurumu.Menu) { onceki = d; Arayuz.I.HudGoster(d == OyunDurumu.Oynuyor); return; }
        Durumu = d; Girdi.Sifirla(); Arayuz.I.HudGoster(d == OyunDurumu.Oynuyor);
    }
    public void Duraklat(bool ac)
    {
        if (ac) { if (Durumu == OyunDurumu.Duraklat || Durumu == OyunDurumu.Menu || Arayuz.I.Karanlik) return; onceki = Durumu; Durumu = OyunDurumu.Duraklat; Time.timeScale = 0; AudioListener.pause = true; Arayuz.I.DuraklatmaGoster(true); }
        else { if (Durumu != OyunDurumu.Duraklat) return; Time.timeScale = 1; AudioListener.pause = false; Durumu = onceki; Arayuz.I.DuraklatmaGoster(false); }
    }
    public void MenuAc()
    {
        StopAllCoroutines(); Hikaye.I.Durdur(); Isler.I.Birak(); Time.timeScale = 1; AudioListener.pause = false; SesYonetici.I.Sus(); uyuyor = false; KilikSifirla();
        if (IcMekan != "") MekanKapat(); if (Araba.Iceride) Oyuncu.ArabadanIn();
        DurumAyarla(OyunDurumu.Menu); Arayuz.I.MenuGoster(); SesYonetici.I.Muzik("menu"); SesYonetici.I.Ortam("ortam_sokak");
        Oyuncu.KiyafetDegistir("orhan"); D.saat = 17.6f; GunDongusu.I.Uygula(true);
        var m = Veri.Nokta("hala_park"); Araba.Isinla(m.P, m.Q); Oyuncu.Isinla(Zemin(m.P + m.Q * new Vector3(-1.5f, 0, -.5f)), m.Q * Quaternion.Euler(0, -82, 0)); Oyuncu.K.Oynat("hava_at"); Kam.MenuModu(m.P + Vector3.up * 1.1f, m.Q.eulerAngles.y + 90);
    }
    public void YeniOyun(bool hikaye)
    {
        D = new Durum { hikaye = hikaye }; if (!hikaye) { D.gorev = 99; D.euro = 700; D.taksitGunu = 5; D.Isaretle("serbest"); D.Isaretle("is_acik"); }
        else D.konumVar = false;
        Basla();
    }
    public void DevamEt() { D = Durum.Yukle() ?? new Durum(); Basla(); }
    void Basla()
    {
        foreach (var id in SabitKisiler.Keys) KisiYerlestir(id); KisileriToparla(); Oyuncu.KiyafetDegistir("orhan"); DurumAyarla(OyunDurumu.Oynuyor);
        var y = Veri.Nokta("hala_park"); Araba.Isinla(y.P, y.Q); Araba.YukGoster(D.gorev < 2); Dukkan.I.Uygula(); SesYonetici.I.Ortam("ortam_sokak"); Araba.gameObject.SetActive(true);
        Oyuncu.Isinla(D.konumVar ? Zemin(new Vector3(D.x, D.y, D.z)) : Zemin(y.P + y.Q * Vector3.right * 2.2f), y.Q); Oyuncu.K.Oynat("idle", 0);
        Kam.TakipModu(); GunDongusu.I.Uygula(true); SesYonetici.I.Muzik(""); Arayuz.I.HudYenile();
        if (D.hikaye) Hikaye.I.Basla(); else { Arayuz.I.Bildir("Serbest mod", "Mahalle senin. Telefondan iş bul, kahveye uğra, hava at."); if (!D.Var("egitim")) Hikaye.I.StartCoroutine(Hikaye.I.Egitim()); }
    }

    // ---------- Kaynaklar ----------
    public void HavaEkle(float d) { if (d == 0) return; D.HavaEkle(d); Arayuz.I.Ucus(d > 0 ? $"Hava +{d:0}" : $"Hava {d:0}", d > 0 ? Renk.Altin : Renk.Kirmizi); SesYonetici.I.Efekt(d > 0 ? "kazanc" : "kayip", .6f); }
    public void FoyaEkle(float d)
    {
        if (d == 0) return; bool cikti = D.FoyaEkle(d); if (d > 0) SesYonetici.I.Efekt("tukenmez", .5f);
        Arayuz.I.Ucus(d > 0 ? $"Şüphe +{d:0}" : $"Şüphe {d:0}", d > 0 ? Renk.Kirmizi : Renk.Yesil);
        if (cikti) { Arayuz.I.Bildir("Foyan çıktı!", "Mahalle konuşuyor: \"Orhan gizli gizli çalışıyormuş.\" Havan yarıya indi."); SesYonetici.I.LafAt("foya", null, null, 0); Titret(); }
    }
    public void Para(int euro, int tl)
    {
        if (euro == 0 && tl == 0) return;
        if (euro < 0) { if (!D.EuroOde(-euro)) D.euro = 0; } else D.euro += euro;
        if (tl < 0) { if (!D.TlOde(-tl)) D.tl = 0; } else D.tl += tl;
        string s = (euro != 0 ? $"{(euro > 0 ? "+" : "−")}{Mathf.Abs(euro)} €" : "") + (tl != 0 ? $" {(tl > 0 ? "+" : "−")}{Mathf.Abs(tl):N0} TL" : "");
        Arayuz.I.Ucus(s.Trim(), euro + tl > 0 ? Renk.Yesil : Renk.Kirmizi); SesYonetici.I.Efekt(euro + tl > 0 ? "kasa" : "para", .7f);
    }
    /// <summary>TL ile satın alma. Para yetmiyorsa haber verir.</summary>
    public bool Harca(int tl)
    {
        if (!D.TlOde(tl)) { Arayuz.I.Ucus("Para yetmiyor", Renk.Kirmizi); SesYonetici.I.Efekt("iptal"); return false; }
        Arayuz.I.Ucus($"−{tl:N0} TL", Renk.Kirmizi); SesYonetici.I.Efekt("para", .8f); return true;
    }
    public static void Titret() {
#if UNITY_ANDROID && !UNITY_EDITOR
        if (PlayerPrefs.GetInt("titresim", 1) == 1) Handheld.Vibrate();
#endif
    }

    // ---------- Mekân ----------
    public Transform MekanObj(string ad) => Mekanlar.Find(ad);
    public Vector3 MekanP(string mekan, string nokta) { foreach (var n in Veri.Mekan(mekan).noktalar) if (n.ad == nokta) return MekanObj(mekan).TransformPoint(n.P); Debug.LogError($"{mekan}/{nokta} yok"); return MekanObj(mekan).position; }
    public Quaternion MekanQ(string mekan, string nokta) { foreach (var n in Veri.Mekan(mekan).noktalar) if (n.ad == nokta) return MekanObj(mekan).rotation * n.Q; return Quaternion.identity; }
    public void MekanaGir(string ad)
    {
        if (IcMekan == "") { donusYeri = Oyuncu.transform.position; donusYonu = Oyuncu.transform.rotation; }
        foreach (Transform t in Mekanlar) t.gameObject.SetActive(t.name == ad);
        SehirKok.gameObject.SetActive(false); IcMekan = ad; Oyuncu.Isinla(MekanP(ad, "giris"), MekanQ(ad, "giris")); if (ad != "sahne_sinir") Oyuncu.IceriAdim(1.3f);
        Kam.IcModu(ad); GunDongusu.I.Uygula(true); Yayalar.I.Temizle(); Trafik.I.Durdur(true);
        SesYonetici.I.Ortam(ad is "ic_kahvehane" or "ic_dugun" ? "ortam_kahve" : ad == "sahne_sinir" ? "ortam_sokak" : "");
    }
    public void MekandanCik()
    {
        if (IcMekan == "") return; MekanKapat(); Oyuncu.Isinla(Zemin(donusYeri), donusYonu * Quaternion.Euler(0, 180, 0));
        Kam.TakipModu(); GunDongusu.I.Uygula(true); KisileriToparla(); SesYonetici.I.Ortam("ortam_sokak");
    }
    void MekanKapat() { foreach (Transform t in Mekanlar) t.gameObject.SetActive(false); SehirKok.gameObject.SetActive(true); IcMekan = ""; if (Trafik.I) Trafik.I.Durdur(false); }
    public IEnumerator Gecis(System.Action is_) { yield return Arayuz.I.Karart(1); is_(); yield return null; yield return Arayuz.I.Karart(0); }

    // ---------- Gün ----------
    public IEnumerator Uyu(bool mecbur = false)
    {
        if (uyuyor) yield break; uyuyor = true; var eski = Durumu; DurumAyarla(OyunDurumu.Sahne);
        yield return Arayuz.I.Karart(1);
        if (IcMekan != "") MekandanCik(); if (Araba.Iceride) Oyuncu.ArabadanIn();
        Isler.I.Birak(); float eskiKur = D.kur; bool kacti = D.GunAtla(Rast);
        var h = Veri.Nokta("hala_kapi"); Oyuncu.Isinla(h.P, h.Q); Kam.Arkaya();
        bool ertele = D.DugunErtele(); string not = ertele ? "Para yetişmedi. Tayfun düğünü üç gün erteledi, mahalle konuşuyor." : D.DefterAcik ? DugunNot() : kacti ? "Araba kirası gecikti! Frau Krüger hiç memnun değil." : D.gun == D.taksitGunu ? $"Araba kirası için son gün: {Durum.Taksit} €." : D.taksitGunu > 500 ? "Halan kahvaltıyı hazırlamış, sesleniyor." : $"Araba kirasına {D.taksitGunu - D.gun} gün var.";
        yield return Arayuz.I.GunKarti(D.gun, $"1 € = {D.kur:0.00} TL  ({(D.kur >= eskiKur ? "yükseldi" : "düştü")})\n{not}{(mecbur ? "\nYolda uyuyakaldın, Emre seni eve taşıdı." : "")}");
        GunDongusu.I.Uygula(true); if (kacti) { FoyaEkle(12); if (D.taksitKacti >= 2) { D.HavaEkle(-15); Arayuz.I.Bildir("Çekici geldi", "Arabayı herkesin önünde çektiler. 150 € verip geri aldın."); if (!D.EuroOde(150)) D.euro = 0; D.taksitKacti = 0; } }
        Kaydet(); yield return Arayuz.I.Karart(0); DurumAyarla(eski == OyunDurumu.Sahne ? OyunDurumu.Sahne : OyunDurumu.Oynuyor); uyuyor = false;
    }
    string DugunNot() { int k = D.dugunGunu - D.gun; return k <= 0 ? D.defter >= D.DefterHedef ? "Düğün bugün!" : $"Düğün için son gün! Deftere daha {D.DefterHedef - D.defter:N0} TL lazım." : D.defter >= D.DefterHedef ? (k == 1 ? "Düğün yarın." : $"Düğüne {k} gün var. Defter tamam.") : $"Düğüne {k} gün var. Deftere daha {D.DefterHedef - D.defter:N0} TL lazım."; }
    public void Kaydet() { var p = IcMekan == "" ? Oyuncu.transform.position : donusYeri; D.x = p.x; D.y = p.y; D.z = p.z; D.konumVar = true; D.Kaydet(); }

    void Update()
    {
        if (Input.GetKeyDown(KeyCode.Escape)) { if (Arayuz.I.PanelAcik) Arayuz.I.PanelKapat(); else if (Durumu == OyunDurumu.Duraklat) Duraklat(false); else if (Durumu == OyunDurumu.Menu) Application.Quit(); else Duraklat(true); }
        if (Durumu != OyunDurumu.Oynuyor) return;
        float dt = Time.deltaTime; D.saat += dt / 60f;                       // 1 gerçek saniye = 1 oyun dakikası
        D.tok = Mathf.Max(0, D.tok - dt * .055f); D.enerji = Mathf.Max(0, D.enerji - dt * (Oyuncu.Kosuyor ? .22f : .05f));
        if (D.saat >= 26 && !Isler.I.Var) { if (Oyuncu.Kiyafet == "orhan_is") D.saat = 25.9f; else StartCoroutine(Uyu(true)); } // hikâyedeki gece işi yarıda kesilmez
        kayitT += dt; if (kayitT > 45 && IcMekan == "" && !Isler.I.Var) { kayitT = 0; Kaydet(); }
    }
    /// <summary>Sahne ortasında alınan kayıt ödemeyi iki kez yaptırır; yalnız serbest andayken kaydedilir.</summary>
    public bool KayitUygun => Durumu == OyunDurumu.Oynuyor || Durumu == OyunDurumu.Duraklat && onceki == OyunDurumu.Oynuyor;
    void OnApplicationPause(bool p) { if (!p) return; if (KayitUygun) Kaydet(); if (Durumu != OyunDurumu.Menu && !Arayuz.I.PanelAcik) Duraklat(true); }
    void OnApplicationQuit() { if (KayitUygun) Kaydet(); }
}

public static class Renk
{
    static Color H(string s) { ColorUtility.TryParseHtmlString(s, out var c); return c; }
    public static readonly Color Lacivert = H("#1D2B4F"), Gece = H("#131C36"), Krem = H("#FFF3DC"), Altin = H("#FFC23C"), Kirmizi = H("#E8443A"), Yesil = H("#3FBF6B"), Mavi = H("#3C8DF0"), Gri = H("#8E97AD"), Beyaz = Color.white;
}
