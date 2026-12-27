using System;
using System.Collections;
using UnityEngine;

/// <summary>13 bölümlük hikâye. Her bölüm bir eşyordam; bitince kayıt alınır.</summary>
public class Hikaye : MonoBehaviour
{
    public static Hikaye I; public bool IcKilit, ArabaIster; Coroutine akis; readonly System.Collections.Generic.List<GameObject> kuyruk = new(); Oyun O => Oyun.I; Durum D => Oyun.I.D; Arayuz A => Arayuz.I; SesYonetici S => SesYonetici.I; SohbetYonetici Y => SohbetYonetici.I; bool tetik;
    void Awake() => I = this;
    public void Durdur() { StopAllCoroutines(); KuyrukSil(); Y.StopAllCoroutines(); IcKilit = false; Y.Kes(); O.Oyuncu.Tasiyor = false; Etkilesim.I.Cikar("gorev"); ElBosalt(); if (konvoy) konvoy.Bitir(); konvoy = null; A.Mini.gameObject.SetActive(false); UI.Temizle(A.Mini); }
    public void Basla() { if (akis != null) StopCoroutine(akis); akis = StartCoroutine(Akis()); }
    IEnumerator Akis()
    {
        while (D.gorev <= 12)
        {
            IEnumerator b = D.gorev switch { 0 => B0(), 1 => B1(), 2 => B2(), 3 => B3(), 4 => B4(), 5 => B5(), 6 => B6(), 7 => B7(), 8 => B8(), 9 => B9(), 10 => B10(), 11 => B11(), _ => B12() };
            yield return b; D.gorev++; A.Gorev(null, null); A.Hedef(null); if (O.IcMekan == "") O.Kaydet();
            if (D.gorev is > 1 and <= 12) { S.Efekt("gorev"); yield return Bekle(1.2f); }
        }
        D.gorev = 99; O.Kaydet();
    }
    void KuyrukSil() { foreach (var g in kuyruk) if (g) Destroy(g); kuyruk.Clear(); }
    WaitForSeconds Bekle(float s) => new(O.Hizli ? .02f : s);

    // ---------- Yardımcılar ----------
    /// <summary>Oyuncu noktaya gidip düğmeye basana kadar bekler.</summary>
    IEnumerator Git(string nokta, string baslik, string metin, string dugme, float r = 2.8f, bool arabayla = false) => GitP(Veri.Nokta(nokta).P, baslik, metin, dugme, r, arabayla);
    IEnumerator GitP(Vector3 p, string baslik, string metin, string dugme, float r = 2.8f, bool arabayla = false) => GitP(() => p, baslik, metin, dugme, r, arabayla);
    /// <summary>Hedef hareketliyse (araba gibi) her karede yeniden sorulur; iş bitince silinen görev yazısı da geri gelir.</summary>
    IEnumerator GitP(System.Func<Vector3> p, string baslik, string metin, string dugme, float r = 2.8f, bool arabayla = false)
    {
        ArabaIster = arabayla; A.Gorev(baslik, metin); A.Hedef(p()); tetik = false; if (O.Durumu != OyunDurumu.Oynuyor) O.DurumAyarla(OyunDurumu.Oynuyor);
        Etkilesim.I.Ekle("gorev", p, r, () => Isler.I.Var ? null : arabayla ? (O.Araba.Iceride ? dugme : null) : O.Araba.Iceride ? "Arabadan in" : dugme, () => { if (!arabayla && O.Araba.Iceride) O.Oyuncu.ArabadanIn(); else tetik = true; }, 6);
        while (!tetik) { if (!Isler.I.Var) { if (A.HedefAl == null) A.GorevSessiz(baslik, metin); A.Hedef(p()); } yield return null; } Etkilesim.I.Cikar("gorev"); A.Hedef(null); O.DurumAyarla(OyunDurumu.Sahne);
    }
    IEnumerator Karart(float v) => A.Karart(v);
    Konvoy konvoy; readonly System.Collections.Generic.List<GameObject> elde = new();
    /// <summary>Kişinin eline eşya verir (tepsi, koli, çiçek).</summary>
    void Eline(Karakter k, string esya, Vector3 yer, float olcek = 1) { var pf = Resources.Load<GameObject>("Esya/" + esya); if (!pf || !k) return; var g = Instantiate(pf, k.transform); g.transform.localPosition = yer; g.transform.localScale *= olcek; foreach (var c in g.GetComponentsInChildren<Collider>()) Destroy(c); elde.Add(g); }
    /// <summary>Eşyayı kişinin yanına, yere bırakır.</summary>
    void Yere(Karakter k, string esya, Vector3 yer) { var pf = Resources.Load<GameObject>("Esya/" + esya); if (!pf || !k) return; var g = Instantiate(pf, Oyun.Zemin(k.transform.TransformPoint(yer)), k.transform.rotation * Quaternion.Euler(0, 20, 0)); foreach (var c in g.GetComponentsInChildren<Collider>()) Destroy(c); elde.Add(g); }
    void ElBosalt() { foreach (var g in elde) if (g) Destroy(g); elde.Clear(); }
    void Diz(string mekan, string nokta, string kisi, string anim) => O.KisiKoy(kisi, O.MekanP(mekan, nokta), O.MekanQ(mekan, nokta), anim);
    void OyuncuOtur(string mekan, string anim = "otur") { O.Oyuncu.Isinla(O.MekanP(mekan, "oyuncu_otur"), O.MekanQ(mekan, "oyuncu_otur")); O.Oyuncu.K.Oynat(anim, 0); O.Oyuncu.Otur(true); }
    void Genel(string mekan, float f = 52) { var p = O.MekanP(mekan, "kamera"); O.Kam.CekSabit(p, p + O.MekanQ(mekan, "kamera") * Vector3.forward * 4, true, f); }
    /// <summary>Kişiyi oyuncunun önüne, konuşma mesafesine koyar.</summary>
    void Karsi(string kisi, float aci, float u = 1.8f, string anim = "idle") {
        var t = O.Oyuncu.transform; var p = Oyun.Zemin(t.position + Quaternion.Euler(0, aci, 0) * t.forward * u); float yon = aci >= 0 ? 1 : -1; // duvarın, tezgâhın içine düşerse boş açı bulunana kadar döndürülür
        foreach (var ek in new[] { 0, 30, -30, 60, -60, 95, -95, 130, -130, 165 }) { var h = Oyun.Zemin(t.position + Quaternion.Euler(0, aci + ek * yon, 0) * t.forward * u); if (Mathf.Abs(h.y - t.position.y) > .6f || Physics.CheckCapsule(h + Vector3.up * .5f, h + Vector3.up * 1.5f, .26f, Kamera.MaskeCekim) || Physics.Linecast(t.position + Vector3.up * 1.2f, h + Vector3.up * 1.2f, Kamera.MaskeCekim)) continue; bool dolu = false; foreach (var id in karsida) if (id != kisi && O.KisiVar(id) && O.Kisi(id).gameObject.activeSelf && (O.Kisi(id).transform.position - h).sqrMagnitude < .3f) dolu = true; if (dolu) continue; p = h; break; }
        karsida.Add(kisi); var y = t.position - p; y.y = 0; O.KisiKoy(kisi, p, Quaternion.LookRotation(y), anim);
    }
    readonly System.Collections.Generic.HashSet<string> karsida = new();

    /// <summary>Kişiyi arabaya binmiş gibi ortadan kaldırır.</summary>
    void Gizle(params string[] k) { foreach (var x in k) if (O.KisiVar(x)) O.Kisi(x).gameObject.SetActive(false); }
    void Uste(string mekan, string nokta, string anim = "dinle") { O.Oyuncu.Isinla(O.MekanP(mekan, nokta), O.MekanQ(mekan, nokta)); O.Oyuncu.K.Oynat(anim, 0); }
    /// <summary>Oyuncu dışarıda, arabasız ve boştayken telefon çalar.</summary>
    IEnumerator Telefon(string sohbet)
    {
        while (O.Durumu != OyunDurumu.Oynuyor || O.IcMekan != "" || Isler.I.Var || O.Araba.Iceride && Mathf.Abs(O.Araba.Hiz) > 1) yield return null; if (O.Araba.Iceride) O.Oyuncu.ArabadanIn(); O.DurumAyarla(OyunDurumu.Sahne); S.Efekt("telefon_cal"); O.Oyuncu.K.Oynat("telefon"); yield return Bekle(1.9f); yield return Y.Oynat(sohbet, true, true);
    }
    /// <summary>Defterin ilk n kalemi ödenene kadar oyuncu serbestçe çalışır.</summary>
    IEnumerator Topla(int n, string baslik, string ne)
    {
        O.DurumAyarla(OyunDurumu.Oynuyor); A.Hedef(null); int h = Durum.KalemToplam(n); bool ipucu = false, yeter = false;
        while (D.defter < h) { int k = h - D.defter; bool y = D.Servet >= k; if (!Isler.I.Var) A.GorevSessiz(baslik, y ? $"Paran yetiyor! Soldaki düğün defterine dokun, {ne.ToLowerInvariant()} parasını öde" : $"{ne} için {k:N0} TL lazım. Telefon > Gizli işler"); if (y && !yeter && O.Durumu == OyunDurumu.Oynuyor) { yeter = true; A.Bildir("Para tamam", $"Düğün defterine dokun, {ne.ToLowerInvariant()} parasını öde."); } if (!ipucu && D.isSayisi > 0 && !D.Var("ipucu_ovgu")) { ipucu = true; D.Isaretle("ipucu_ovgu"); A.Bildir("Memleketi öv", "Sahilde, meydanda, iskelede memleketi öv. Havan artar, mahalle seni sever.", 7); } yield return new WaitForSeconds(O.Hizli ? .1f : .5f); }
        while (O.Durumu != OyunDurumu.Oynuyor || Isler.I.Var) yield return null; S.Efekt("onay");
    }

    public IEnumerator Egitim()
    {
        yield return Bekle(6); A.Bildir("Nasıl oynanır?", "Sol çubukla yürü, sağ tarafı sürükleyip etrafa bak."); yield return Bekle(7);
        A.Bildir("Hava at!", "Gözlük düğmesi: yanında insan varken bas. Hava artar ama esnafın fiyatı da artar."); yield return Bekle(7); A.Bildir("Şüphe çubuğu", "Gizli işte tanıdıklara yakalanma. Dolarsa foyan çıkar."); D.Isaretle("egitim");
    }

    // ---------- 0: Sınır ----------
    IEnumerator B0()
    {
        O.DurumAyarla(OyunDurumu.Sahne); yield return Karart(1); S.Muzik("araba", .6f); S.Ortam("");
        yield return A.GunKarti(0, "Orhan Dönmez, 48 yaşında. Almanya'da fabrikada çalışıyor.\nHer yaz izne, İstanbul'daki halasına gelir.", "Kapıkule, Türkiye sınırı");
        O.MekanaGir("sahne_sinir"); D.saat = 7.2f; O.Araba.Isinla(O.MekanP("sahne_sinir", "araba"), O.MekanQ("sahne_sinir", "araba")); O.Araba.YukGoster(true); O.Oyuncu.Bin(); GunDongusu.I.Uygula(true);
        string[] tip = { "hatchback_a", "sedan_b", "minibus", "sedan_b", "hatchback_a", "kamyonet", "sedan_b", "eski_sedan" }; for (int i = 1; i <= 8; i++) { var g = Resources.Load<GameObject>("Arac/" + tip[i - 1]); if (g) kuyruk.Add(Instantiate(g, O.MekanP("sahne_sinir", "araba_" + i), O.MekanQ("sahne_sinir", "araba_" + i))); }
        Genel("sahne_sinir", 50); yield return Karart(0); O.StartCoroutine(YavasKay(5)); yield return Bekle(3f); S.Efekt("telefon_cal", .6f); yield return Bekle(1.6f);
        yield return Y.Oynat("q0_telefon", false, true); Diz("sahne_sinir", "memur", "gumruk", "idle"); Genel("sahne_sinir", 46); /* memur telefon çekiminde camın önünü kapatmasın */ S.Efekt("korna", .3f, .8f); yield return Bekle(1.2f); yield return Y.Oynat("q0_gumruk", false); yield return Bekle(.4f); yield return Karart(1);
        KuyrukSil(); O.Oyuncu.ArabadanIn(); O.MekandanCik(); D.saat = 15; D.gun = 1;
    }
    IEnumerator YavasKay(float s) { var c = O.Kam.transform; var p = c.position; for (float t = 0; t < s && !Y.Surer; t += Time.deltaTime) { O.Kam.CekSabit(p + c.forward * t * .35f + Vector3.up * t * .06f, p + c.forward * 12, false, 50); yield return null; } }

    /// <summary>Boğaz: köprü, karşı kıyı ve gemiler. Kamera sahilden ağır ağır kayar.</summary>
    IEnumerator Bogaz(float s)
    {
        var k = Veri.Nokta("cay_bahcesi").P + Vector3.up * 5.5f; var y = Oyun.KopruYeri - k; y.y = 0; y.Normalize(); var yan = Vector3.Cross(Vector3.up, y); S.Efekt("vapur", .5f); S.Ortam("ortam_sahil"); GunDongusu.I.Uygula(true);
        for (float t = 0; t < (O.Hizli ? .05f : s); t += Time.deltaTime) { float u = Mathf.SmoothStep(0, 1, t / s); var p = k + yan * Mathf.Lerp(-7, 6, u) + Vector3.up * u * 1.5f; O.Kam.CekSabit(p, p + y * 60 + Vector3.up * 2.5f, true, 50); yield return null; } S.Ortam("ortam_sokak");
    }

    // ---------- 1: Kornayla Giriş ----------
    IEnumerator B1()
    {
        O.DurumAyarla(OyunDurumu.Sahne); yield return Karart(1); D.saat = 15; O.KisileriToparla(); var g = Veri.Nokta("giris_araba"); O.Araba.Isinla(g.P, g.Q); O.Araba.YukGoster(true); if (!O.Araba.Iceride) O.Oyuncu.Bin(); GunDongusu.I.Uygula(true); S.Muzik("araba");
        var hp = Veri.Nokta("hala_park"); var hk = Veri.Nokta("hala_kapi"); O.KisiKoy("halime", Oyun.Zemin(hk.P + hk.Q * new Vector3(0, 0, .3f)), hk.Q, "el_salla"); O.KisiKoy("saban", Oyun.Zemin(hk.P + hk.Q * new Vector3(1.3f, 0, .3f)), hk.Q, "alkis"); O.KisiKoy("emre", Oyun.Zemin(hk.P + hk.Q * new Vector3(-1.3f, 0, .3f)), hk.Q, "telefon");
        O.StartCoroutine(Bogaz(6.5f)); yield return A.GunKarti(0, "Dokuz saat sonra", "İstanbul"); yield return Karart(0); yield return Bekle(5); yield return Karart(1); O.Kam.ArabaModu(); yield return Karart(0); S.Efekt("telefon_cal"); yield return Bekle(1.6f); yield return Y.Oynat("q1_emre_telefon", true, true);
        O.Kam.ArabaModu(); A.Bildir("Mahalleye giriş", "Sağdaki pedalla git, sol çubukla dön. Yavaş geç ve kornaya bas: herkes görsün.", 8);
        A.Gorev("Kornayla Giriş", "Halanın evine sür, yolda kornaya bas"); A.Hedef(hp.P); float sonK = O.Araba.KornaT; int n = 0; float hizli = 0;
        while (true)
        {
            if (O.Durumu == OyunDurumu.Oynuyor) { if (O.Araba.KornaT > sonK + 3.5f) { sonK = O.Araba.KornaT; if (n < 6) { n++; O.HavaEkle(3); S.LafAt("kornali", null, null, 6); } } if (O.Araba.Hiz > 12) { hizli += Time.deltaTime; if (hizli > 4) { hizli = -20; A.Bildir("Yavaş", "Bu hızla geçersen kim görecek?"); } } }
            if (!O.Araba.Iceride && Vector3.Distance(O.Oyuncu.transform.position, O.Araba.transform.position) > 6) A.Hedef(O.Araba.transform.position); else A.Hedef(hp.P);
            if (O.Araba.Iceride && Vector3.Distance(O.Araba.transform.position, hp.P) < 7 && Mathf.Abs(O.Araba.Hiz) < .8f) break; yield return null;
        }
        O.DurumAyarla(OyunDurumu.Sahne); yield return Karart(1); O.Araba.Isinla(hp.P, hp.Q); O.Oyuncu.ArabadanIn(); O.Oyuncu.Isinla(Oyun.Zemin(hp.P + hp.Q * new Vector3(-1.75f, 0, .4f)), hp.Q * Quaternion.Euler(0, -90, 0)); Karsi("halime", 0, 1.5f); Karsi("saban", 38, 1.9f); Karsi("emre", -40, 2.1f, "dinle"); S.Muzik("mahalle"); yield return Karart(0);
        yield return Bekle(.6f); yield return Y.Oynat("q1_karsilama", false); O.HavaEkle(5); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    // ---------- 2: Bagaj ----------
    IEnumerator B2()
    {
        A.Bildir("Nasıl yürünür?", "Sol çubukla yürü, sağ tarafı sürükleyip etrafa bak.", 8);
        O.Araba.YukGoster(true); foreach (var k in new[] { "halime", "emre", "saban" }) O.KisiYerlestir(k); yield return GitP(() => O.Araba.transform.position - O.Araba.transform.forward * 3.1f, "Hediyeler", "Arabanın arkasına geç, bagajı aç", "Bagajı aç", 2.4f);
        S.Efekt("kilit_bip"); O.Oyuncu.transform.rotation = Quaternion.Euler(0, O.Araba.transform.eulerAngles.y, 0); Karsi("saban", 70, 1.7f); Karsi("emre", -75, 1.7f); Karsi("nurten", 150, 1.9f); yield return Y.Oynat("q2_bagaj", false);
        int dogru = 0; yield return MiniOyun.I.Hediye(x => dogru = x); O.HavaEkle(dogru * 2 - 2); if (dogru >= 5) { Karsi("nurten", 20, 1.6f); yield return Y.Oynat("q2_hediye_iyi", false); } else { Karsi("saban", 20, 1.6f); yield return Y.Oynat("q2_hediye_kotu", false); }
        O.Araba.YukGoster(false); O.KisileriToparla(); O.KisiYerlestir("nurten"); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    void Sofra() { Diz("ic_hala", "halime", "halime", "idle"); Diz("ic_hala", "nurten", "nurten", "otur"); Diz("ic_hala", "saban", "saban", "otur"); Diz("ic_hala", "emre", "emre", "otur"); OyuncuOtur("ic_hala"); Genel("ic_hala"); }
    // ---------- 3: Sofra ----------
    IEnumerator B3()
    {
        yield return Git("hala_kapi", "Akşam Sofrası", "Halan sofrayı kurdu, eve gir", "Eve gir"); yield return Karart(1); D.saat = 19.5f; IcKilit = true; O.MekanaGir("ic_hala"); O.DurumAyarla(OyunDurumu.Sahne); Sofra(); S.Muzik("mahalle"); yield return Karart(0); yield return Bekle(1.2f);
        yield return Y.Oynat("q3_sofra", false); Genel("ic_hala"); int yok = 0; yield return MiniOyun.I.Ikram(x => yok = x); D.tok = 100; D.enerji = Mathf.Max(20, D.enerji - (5 - yok) * 6); O.HavaEkle(yok >= 3 ? 4 : 1); S.Efekt("cay_dok"); yield return Bekle(.8f); yield return Y.Oynat("q3_emre", false);
        O.Oyuncu.Otur(false); IcKilit = false; yield return O.Uyu(); foreach (var k in new[] { "saban", "nurten" }) O.KisiYerlestir(k); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    void KahveDiz(bool rustem = false) { Diz("ic_kahvehane", "npc_1", "nevzat", "otur"); Diz("ic_kahvehane", "npc_2", "emre", "otur"); Diz("ic_kahvehane", "npc_4", "saban", "otur_cay"); Diz("ic_kahvehane", "rifat", "rifat", "idle"); if (rustem) Diz("ic_kahvehane", "npc_3", "rustem", "otur"); OyuncuOtur("ic_kahvehane"); }
    // ---------- 4: Bakkal ve Kahve ----------
    IEnumerator B4()
    {
        if (!D.Var("q4_bakkal"))
        {
        yield return Git("bakkal_kapi", "Mahalleyle Tanış", "Elif'in babasına selam ver: Bakkal Kadir", "Bakkala gir"); yield return Karart(1); IcKilit = true; O.MekanaGir("ic_bakkal"); O.DurumAyarla(OyunDurumu.Sahne); Diz("ic_bakkal", "kadir", "kadir", "idle"); O.Oyuncu.Isinla(O.MekanP("ic_bakkal", "oyuncu"), O.MekanQ("ic_bakkal", "oyuncu")); O.Oyuncu.K.Oynat("dinle", 0);
        { var q = O.MekanQ("ic_bakkal", "oyuncu"); var p = O.MekanP("ic_bakkal", "oyuncu") + q * new Vector3(-1.45f, 0, -.35f); O.KisiKoy("elif", p, Quaternion.LookRotation(O.MekanP("ic_bakkal", "oyuncu") - p), "dinle"); } Genel("ic_bakkal", 49); yield return Karart(0); yield return Bekle(1.2f); yield return Y.Oynat("q4_bakkal", false); D.Isaretle("q4_bakkal"); yield return Karart(1); IcKilit = false; O.MekandanCik(); O.KisiYerlestir("elif"); yield return Karart(0); O.DurumAyarla(OyunDurumu.Oynuyor); A.Bildir("Hava at!", "Yanında insan varken gözlük düğmesine bas. Havan artar ama esnaf da fiyatı artırır.", 8);
        }
        yield return Git("kahvehane_kapi", "Mahalleyle Tanış", "Kıraathanede herkes seni bekliyor", "İçeri gir"); yield return Karart(1); IcKilit = true; O.MekanaGir("ic_kahvehane"); O.DurumAyarla(OyunDurumu.Sahne); KahveDiz(); Genel("ic_kahvehane"); S.Muzik("kahve_radyo"); yield return Karart(0); S.Efekt("cay_dok"); yield return Bekle(1.8f); yield return Y.Oynat("q4_kahve", false);
        { var g = O.MekanP("ic_kahvehane", "giris"); var q = O.MekanQ("ic_kahvehane", "giris"); var h = O.MekanP("ic_kahvehane", "oyuncu_otur"); h.y = g.y; var y = (h - g).normalized; O.KisiKoy("rustem", g + y * .8f, Quaternion.LookRotation(y), "selam"); O.Kam.CekSabit(g + y * 3.4f + Vector3.up * 1.55f, g + y * .8f + Vector3.up * 1.35f, true, 42); S.Efekt("kapi_araba", .3f); yield return Bekle(1.5f); O.KisiKoy("rustem", h - y * 1.7f, Quaternion.LookRotation(y), "dinle"); } yield return Y.Oynat("q4_rustem", false);
        yield return Karart(1); Diz("ic_kahvehane", "npc_3", "rustem", "otur"); Genel("ic_kahvehane"); yield return Karart(0); bool kaz = false; yield return MiniOyun.I.Zar(x => kaz = x, "rustem"); if (kaz) O.HavaEkle(6); else { O.HavaEkle(-2); O.Harca(120); } D.cayIsmarlama++; yield return Y.Oynat(kaz ? "q4_iyi" : "q4_kotu", false);
        yield return Karart(1); O.Oyuncu.Otur(false); IcKilit = false; O.MekandanCik(); S.Muzik("mahalle"); yield return Karart(0); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    IEnumerator Takim(string baslik) { if (O.Oyuncu.Kiyafet == "orhan_takim") yield break; yield return Git("hala_kapi", baslik, "Eve git, takım elbiseni giy", "Takımı giy"); yield return Karart(1); O.Oyuncu.KiyafetDegistir("orhan_takim"); O.Oyuncu.K.Oynat("idle", 0); yield return Karart(0); O.HavaEkle(4); O.DurumAyarla(OyunDurumu.Oynuyor); }
    // ---------- 5: Kız İsteme ----------
    IEnumerator B5()
    {
        if (!D.Var("q5_berber")) { yield return Git("berber_kapi", "Kız İsteme", "Berber Sercan'a uğra, saçını sakalını düzelt", "Tıraş ol"); Karsi("sercan", 0, 1.6f); yield return Y.Oynat("q5_berber", false); yield return Karart(1); S.Efekt("su_dok", .4f); yield return Bekle(1); O.KisiYerlestir("sercan"); yield return Karart(0); O.HavaEkle(4); O.Harca(400); D.Isaretle("q5_berber"); O.DurumAyarla(OyunDurumu.Oynuyor); }
        yield return Takim("Kız İsteme"); D.saat = Mathf.Max(D.saat, 18.9f); GunDongusu.I.Uygula(true); const string M = "ic_kadir";
        yield return Git("bakkal_kapi", "Kız İsteme", "Kadir'in evi bakkalın üstünde. Aile kapıda bekliyor", "Zile bas"); yield return Karart(1); IcKilit = true; O.MekanaGir(M); O.DurumAyarla(OyunDurumu.Sahne);
        O.Kilik("emre", "emre_takim"); Diz(M, "kadir", "kadir", "otur"); Diz(M, "halime", "halime", "otur"); Diz(M, "saban", "saban", "otur"); Diz(M, "nurten", "nurten", "otur"); Diz(M, "emre", "emre", "otur"); Diz(M, "rustem", "rustem", "otur"); Diz(M, "ozan", "ozan", "otur"); Diz(M, "elif", "elif", "cay_tasi"); Eline(O.Kisi("elif"), "kahve_tepsi", new Vector3(0, 1.02f, .42f)); OyuncuOtur(M); Genel(M); S.Muzik("mahalle", .5f); yield return Karart(0); yield return Bekle(1.8f);
        yield return Y.Oynat("q5_isteme", false); ElBosalt(); O.Kisi("elif").Oynat("dinle"); { var t = O.Oyuncu.transform; O.Kam.CekSabit(t.position + t.forward * 1.75f + t.right * .3f + Vector3.up * 1.25f, t.position + Vector3.up * 1.08f, true, 44); }
        float puan = 0; yield return MiniOyun.I.Tuzlu(x => puan = x); O.HavaEkle(Mathf.Round(puan * 10)); Genel(M); yield return Y.Oynat("q5_soz", false); Genel(M); S.Efekt("alkis"); foreach (var k in new[] { "halime", "saban", "kadir", "ozan" }) O.Kisi(k).Oynat("otur_gul"); O.Kisi("elif").Oynat("alkis"); yield return Bekle(2.6f); yield return Y.Oynat("q5_alkis", false);
        yield return Karart(1); O.Oyuncu.Otur(false); IcKilit = false; O.MekandanCik(); O.KilikSifirla(); D.Isaretle("serbest"); Arayuz.SerbestAcik = true; yield return A.GunKarti(0, "Düğün için altmış bin lira lazım. On günün var.\nSende o para yok. Ama bunu kimse bilmiyor.", "Büyük adam Orhan"); O.Oyuncu.KiyafetDegistir("orhan"); yield return O.Uyu(); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    // ---------- 6: Salon ----------
    IEnumerator B6()
    {
        if (!D.Var("q6_1")) { yield return Bekle(1.5f); yield return Telefon("q6_melisa"); D.Isaretle("q6_1"); }
        if (D.dugunGunu == 0)
        {
            yield return Git("emlakci_kapi", "Düğün Hesabı", "Tayfun düğün işine de bakıyormuş, fiyat sor", "Tayfun'la konuş"); Karsi("tayfun", 0, 1.7f); yield return Y.Oynat("q6_tayfun", false); O.KisiYerlestir("tayfun"); D.dugunGunu = D.gun + 10; D.defter = 0; S.Efekt("gorev"); A.Bildir("Düğün defteri açıldı", "60.000 TL, 10 gün. Yetişmezse düğün ertelenir, mahalle konuşur.", 8);
        }
        if (!D.Var("is_acik")) { yield return GitP(O.Kisi("emre").transform.position, "Para Lazım", "Emre'ye danış, kimse duymasın", "Emre'yle konuş"); Karsi("emre", 0, 1.6f); yield return Y.Oynat("q6_emre_is", false); O.KisiYerlestir("emre"); D.Isaretle("is_acik"); O.DurumAyarla(OyunDurumu.Oynuyor); A.Bildir("Gizli işler açıldı", "Telefon > Gizli işler. Tanıdıklara yakalanma: şüphe dolarsa foyan çıkar.", 8); }
        yield return Topla(1, "Salonu Tut", "Salon"); yield return Git("emlakci_kapi", "Salonu Tut", "Tayfun'a haber ver", "Tayfun'la konuş"); Karsi("tayfun", 0, 1.7f); yield return Y.Oynat("q6_salon", false); O.KisiYerlestir("tayfun"); O.HavaEkle(4); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    // ---------- 7: Takılar ----------
    IEnumerator B7()
    {
        if (!D.Var("q7_kuyumcu")) { yield return Topla(2, "Takılar", "Takı"); yield return Git("kuyumcu_kapi", "Takılar", "Elif'le Emre kuyumcuda bekliyor", "Takı seç"); Karsi("elif", 0, 1.7f); Karsi("emre", 48, 1.8f); Karsi("kadir", -46, 1.9f); yield return Y.Oynat("q7_kuyumcu", false); yield return Karart(1); O.KisileriToparla(); yield return Karart(0); D.Isaretle("q7_kuyumcu"); O.DurumAyarla(OyunDurumu.Oynuyor); }
        yield return Bekle(5); yield return Telefon("q7_krueger"); O.FoyaEkle(4);
    }
    // ---------- 8: Emre ve Araba ----------
    IEnumerator B8()
    {
        if (D.Var("q8_polis")) Gizle("emre"); else
        {
        yield return Topla(3, "Gelinlik ve Damatlık", "Gelinlik");
        yield return GitP(O.Kisi("emre").transform.position, "Emre'nin İsteği", "Emre seni çağırıyor", "Emre'yle konuş"); Karsi("emre", 0, 1.6f); yield return Y.Oynat("q8_tur", false); S.Efekt("motor_devir", .5f); yield return Karart(1); S.Efekt("fren"); yield return Bekle(.9f); S.Efekt("polis_siren", .5f); yield return Bekle(.8f);
        var kp = Veri.Nokta("kahvehane_park"); O.Araba.Isinla(kp.P, kp.Q); O.Oyuncu.Isinla(Oyun.Zemin(kp.P + kp.Q * new Vector3(-2.2f, 0, .8f)), kp.Q * Quaternion.Euler(0, 180, 0)); Karsi("polis", 0, 1.6f); Karsi("emre", 65, 1.7f); O.Kam.TakipModu(); yield return Karart(0); yield return Y.Oynat("q8_polis", false); O.KisiYerlestir("polis"); Gizle("emre"); D.Isaretle("q8_polis"); O.DurumAyarla(OyunDurumu.Oynuyor);
        }
        yield return Git("hala_park", "Emre'nin İsteği", "Arabayı eve sen götür", "Park et", 7, true); O.Araba.Dur(); O.Oyuncu.ArabadanIn(); Karsi("emre", 0, 1.6f); yield return Y.Oynat("q8_soz", false); O.KisiYerlestir("emre"); O.HavaEkle(3); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    // ---------- 9: Gece İşi ----------
    IEnumerator B9()
    {
        if (!D.Var("gece_isi"))
        {
            yield return GitP(O.Kisi("emre").transform.position, "Gece İşi", "Emre yeni bir iş bulmuş", "Emre'yle konuş"); Karsi("emre", 0, 1.6f); yield return Y.Oynat("q9_emre", false); yield return Karart(1); O.KisiYerlestir("emre"); O.Oyuncu.KiyafetDegistir("orhan_is"); D.saat = 22.2f; GunDongusu.I.Uygula(true); S.Muzik("gece"); yield return Karart(0); O.DurumAyarla(OyunDurumu.Oynuyor);
            var ip = Veri.Nokta("iskele"); O.KisiKoy("rustem", Oyun.Zemin(ip.P + ip.Q * new Vector3(1.4f, 0, .6f)), ip.Q * Quaternion.Euler(0, 180, 0), "tasi"); Eline(O.Kisi("rustem"), "koli", new Vector3(0, .98f, .5f));
            yield return Git("iskele", "Gece İşi", "İskeleye in, yük seni bekliyor", "İşe başla", 3.6f); ElBosalt(); Karsi("rustem", 0, 1.6f); Yere(O.Kisi("rustem"), "koli", new Vector3(.75f, 0, .2f)); yield return Y.Oynat("q9_rustem", false); ElBosalt(); O.DurumAyarla(OyunDurumu.Oynuyor);
            for (int i = 0; i < 3; i++)
            {
                yield return Git("iskele", "Gece İşi", $"Koli {i + 1}/3: iskeleden al", "Koliyi yüklen", 3.4f); O.Oyuncu.Tasiyor = true; Eline(O.Oyuncu.K, "koli", new Vector3(0, .98f, .5f)); var r = O.KisiYanina("rustem", 1.5f); r.Oynat("tasi"); Eline(r, "koli", new Vector3(0, .98f, .5f)); var yol = O.StartCoroutine(YaninaYuru(r));
                yield return Git("bufe_yeri", "Gece İşi", $"Koli {i + 1}/3: sahildeki dükkâna taşı", "Koliyi bırak", 3.4f); O.StopCoroutine(yol); O.Oyuncu.Tasiyor = false; ElBosalt(); r.Oynat("idle"); S.Efekt("onay"); O.DurumAyarla(OyunDurumu.Oynuyor);
            }
            O.DurumAyarla(OyunDurumu.Sahne); Karsi("rustem", 0, 1.6f); yield return Y.Oynat("q9_bitti", false); O.Para(0, 12000); D.enerji = Mathf.Max(15, D.enerji - 25); D.Isaretle("gece_isi"); D.isSayisi++; yield return Karart(1); O.Oyuncu.KiyafetDegistir("orhan"); yield return O.Uyu(); O.KisiYerlestir("rustem"); S.Muzik("mahalle");
        }
        yield return Topla(4, "Yemek ve Orkestra", "Yemek"); A.Bildir("Defter tamam!", "Altmış bin lirayı tamamladın. Düğüne hazırsın.", 6); S.Efekt("alkis"); O.HavaEkle(8); yield return Bekle(3);
    }
    /// <summary>Rüstem kolisiyle Orhan'ın yanında yürür.</summary>
    IEnumerator YaninaYuru(Karakter r)
    {
        while (r) { var o = O.Oyuncu.transform; var h = o.position + o.right * 1.2f - o.forward * .4f; var d = h - r.transform.position; d.y = 0; bool yuru = d.magnitude > .15f; r.Oynat("tasi", .2f, yuru ? 1 : .01f); if (yuru) { var p = Vector3.MoveTowards(r.transform.position, h, Mathf.Max(3, d.magnitude * 3) * Time.deltaTime); p.y = Mathf.Lerp(r.transform.position.y, Oyun.Zemin(p).y, 10 * Time.deltaTime); r.transform.position = p; } r.transform.rotation = Quaternion.Slerp(r.transform.rotation, o.rotation, 6 * Time.deltaTime); yield return null; }
    }
    // ---------- 10: Foya ----------
    IEnumerator B10()
    {
        if (!D.Var("bin_kisi")) { yield return Telefon("q10_tayfun"); D.Isaretle("bin_kisi"); D.dugunGunu = D.gun + 2; S.Efekt("kayip"); A.Bildir("Deftere 30.000 TL eklendi", "Düğüne bin kişi geliyor. İki günün var.", 7); }
        if (!D.Var("itiraf_bitti"))
        {
            yield return Bekle(2); yield return Git("hala_kapi", "Akşam Sofrası", "Halan yemeğe çağırıyor, herkes orada", "Eve gir"); yield return Karart(1); D.saat = 19.5f; IcKilit = true; O.MekanaGir("ic_hala"); O.DurumAyarla(OyunDurumu.Sahne); Sofra(); S.Muzik("mahalle", .5f); yield return Karart(0); S.Efekt("tabak", .6f); yield return Bekle(1.6f); O.StartCoroutine(MuzikGec("huzun", 24)); yield return Y.Oynat("q10_sofra", false); Genel("ic_hala"); O.Kisi("halime").Oynat("idle"); yield return Bekle(2.4f); yield return Y.Oynat("q10_para", false); Genel("ic_hala"); yield return Bekle(1.2f);
            D.foya = 0; D.Isaretle("itiraf_bitti"); O.Oyuncu.Otur(false); IcKilit = false; yield return O.Uyu(); foreach (var k in new[] { "saban", "nurten" }) O.KisiYerlestir(k); O.DurumAyarla(OyunDurumu.Oynuyor); S.Muzik("mahalle");
        }
        yield return Git("kahvehane_kapi", "Bütün Mahalle Duydu", "Kıraathaneye git, yüzleş", "İçeri gir"); yield return Karart(1); IcKilit = true; O.MekanaGir("ic_kahvehane"); O.DurumAyarla(OyunDurumu.Sahne); KahveDiz(); { var h = O.MekanP("ic_kahvehane", "oyuncu_otur"); var g = O.MekanP("ic_kahvehane", "giris"); g.y = h.y; var y = (g - h).normalized; var zy = O.MekanP("ic_kahvehane", "giris").y; void Ayakta(string k, float a, float u) { var p = h + Quaternion.Euler(0, a, 0) * y * u; p.y = zy; var b = h - p; b.y = 0; O.KisiKoy(k, p, Quaternion.LookRotation(b), "dinle"); } Ayakta("kadir", 14, 1.8f); Ayakta("rustem", -22, 2.1f); }
        Genel("ic_kahvehane"); S.Muzik("", 1); yield return Karart(0); yield return Bekle(1.8f); O.StartCoroutine(MuzikGec("mahalle", 16)); yield return Y.Oynat("q10_kahve", false); Genel("ic_kahvehane"); D.defter = D.DefterHedef; D.Isaretle("mahalle_yapti"); S.Efekt("alkis"); foreach (var k in new[] { "kadir", "rifat", "rustem" }) O.Kisi(k).Oynat("alkis"); O.HavaEkle(20); yield return Bekle(2.6f);
        yield return Karart(1); O.Oyuncu.Otur(false); IcKilit = false; O.MekandanCik(); yield return A.GunKarti(0, "O gün kazanlar sokağa çıktı.\nPilavı Nevzat amca yaptı. Biraz dibi tuttu, kimse söylemedi.", "Mahalle iş başında"); yield return O.Uyu(); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    IEnumerator MuzikGec(string m, float s) { yield return Bekle(s); S.Muzik(m, 4); }
    // ---------- 11: Düğün ----------
    IEnumerator B11()
    {
        D.dugunGunu = D.gun; yield return Takim("Düğün Günü"); D.saat = Mathf.Max(D.saat, 17.2f); GunDongusu.I.Uygula(true); O.Kilik("emre", "emre_takim"); O.Kilik("elif", "gelin"); O.Kilik("kadir", "kadir_takim");
        yield return GitP(() => O.Araba.transform.position, "Düğün Günü", "Gelinle damat arabanın yanında", "Gelini al", 4.5f); yield return Karart(1); var hp = Veri.Nokta("hala_park"); O.Araba.Isinla(hp.P, hp.Q); O.Oyuncu.Isinla(Oyun.Zemin(hp.P + hp.Q * new Vector3(-1.75f, 0, .4f)), hp.Q * Quaternion.Euler(0, -90, 0)); Karsi("emre", 14, 1.7f); Karsi("elif", -26, 1.8f); O.Kam.TakipModu(); yield return Karart(0); yield return Y.Oynat("q11_konvoy", false);
        yield return Karart(1); Gizle("emre", "elif"); O.Oyuncu.Bin(); konvoy = Konvoy.Kur("sedan_b_2", "hatchback_a_3", "eski_sedan", "taksi"); S.Muzik("halay", .7f); O.Kam.ArabaModu(); yield return Karart(0); S.Efekt("korna_dugun"); O.DurumAyarla(OyunDurumu.Oynuyor); A.Bildir("Düğün konvoyu", "Yavaş sür, arkandakiler yetişsin. Kornaya bas!", 7); O.StartCoroutine(KonvoyKorna());
        yield return GitP(Isler.YolNoktasi("dugun_kapi"), "Düğün Günü", "Konvoyla düğün salonuna sür", "Salona gir", 11, true); O.Araba.Dur();
        yield return Karart(1); if (konvoy) konvoy.Bitir(); konvoy = null; O.Oyuncu.ArabadanIn(); D.saat = 20; IcKilit = true; O.MekanaGir("ic_dugun"); O.DurumAyarla(OyunDurumu.Sahne); const string M = "ic_dugun"; Diz(M, "gelin", "elif", "idle"); Diz(M, "damat", "emre", "idle"); Diz(M, "sahne", "sercan", "idle"); Diz(M, "taki_sirasi", "saban", "idle"); Diz(M, "masa_1", "mujgan", "otur"); Diz(M, "masa_2", "nevzat", "otur"); Diz(M, "masa_3", "rustem", "otur"); Diz(M, "masa_4", "nurten", "otur"); Diz(M, "masa_5", "halime", "otur"); Diz(M, "masa_6", "kadir", "otur");
        O.Oyuncu.Isinla(O.MekanP(M, "taki_sirasi") + O.MekanQ(M, "taki_sirasi") * new Vector3(0, 0, 1.5f), O.MekanQ(M, "taki_sirasi") * Quaternion.Euler(0, 180, 0)); O.Oyuncu.K.Oynat("idle", 0); Genel(M); S.Muzik("mahalle"); yield return Karart(0); yield return Bekle(1.8f); yield return Y.Oynat("q11_giris", false);
        O.Oyuncu.Isinla(O.MekanP(M, "damat") + O.MekanQ(M, "damat") * new Vector3(.4f, 0, 1.5f), O.MekanQ(M, "damat") * Quaternion.Euler(0, 180, 0)); O.Oyuncu.K.Oynat("idle", 0); Genel(M, 46); S.Efekt("alkis"); yield return Bekle(1.2f); yield return Y.Oynat("q11_taki", false); S.Efekt("alkis"); foreach (var k in new[] { "nurten", "nevzat", "kadir", "halime" }) O.Kisi(k).Oynat("otur_gul"); yield return Bekle(1.6f);
        yield return Karart(1); string[] hal = { "saban", "emre", "rustem", null, "elif", "kadir", "sercan" }; for (int i = 0; i < hal.Length; i++) if (hal[i] != null) Diz(M, "halay_" + (i + 1), hal[i], "halay"); Uste(M, "halay_4", "halay"); Genel(M, 50); yield return Karart(0);
        float puan = 0; yield return MiniOyun.I.Halay(x => puan = x); O.HavaEkle(Mathf.Round(puan * 14)); S.Efekt("alkis"); yield return Karart(1); O.Oyuncu.Isinla(O.MekanP(M, "masa_1") + O.MekanQ(M, "masa_1") * new Vector3(.9f, 0, 1.1f), O.MekanQ(M, "masa_1") * Quaternion.Euler(0, 200, 0)); O.Oyuncu.K.Oynat("idle", 0); { var t = O.Oyuncu.transform; var p = t.position - t.right * 1.6f; O.KisiKoy("kadir", p, Quaternion.LookRotation(t.position - p), "dinle"); } S.Muzik("mahalle"); yield return Karart(0); yield return Y.Oynat("q11_sonra", false);
        yield return Karart(1); IcKilit = false; O.MekandanCik(); O.KilikSifirla(); D.dugunGunu = 0; yield return O.Uyu(); foreach (var k in new[] { "nurten", "saban", "emre", "elif", "kadir", "rustem" }) O.KisiYerlestir(k); O.Oyuncu.KiyafetDegistir("orhan"); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    IEnumerator KonvoyKorna() { float son = O.Araba.KornaT; int n = 0; while (konvoy) { if (O.Araba.KornaT > son + 3 && n < 5) { son = O.Araba.KornaT; n++; O.HavaEkle(2); S.LafAt("kornali", null, null, 6); } yield return null; } }
    // ---------- 12: Karar ----------
    IEnumerator B12()
    {
        var isk = Veri.Nokta("iskele"); O.KisiKoy("emre", Oyun.Zemin(isk.P + isk.Q * new Vector3(-1.8f, 0, .3f)), isk.Q, "idle");
        yield return Git("iskele", "İzin Bitiyor", "Emre iskelede seni bekliyor", "Boğaz'a bak", 4); yield return Karart(1); D.saat = 19.1f; GunDongusu.I.Uygula(true); S.Muzik("gece", 2); { var t = O.Oyuncu.transform; var y = Oyun.KopruYeri - t.position; y.y = 0; y.Normalize(); O.Oyuncu.Isinla(t.position, Quaternion.LookRotation(y)); O.KisiYanina("emre"); O.Kam.CekSabit(t.position - y * 4.5f + Vector3.up * 2.3f, t.position + y * 14 + Vector3.up * 1.8f, true, 55); } yield return Karart(0); yield return Bekle(3);
        D.bayrak.RemoveAll(b => b.StartsWith("karar_")); D.bufeSeviye = 0; Dukkan.I.Uygula(); Y.GenisBasla = true; yield return Y.Oynat("q12_karar", false); string k = D.Var("karar_kal") ? "kal" : D.Var("karar_alti") ? "alti" : "don"; if (!D.Var("karar_" + k)) k = "don"; D.son = k; yield return Karart(1);
        var h = Veri.Nokta("hala_park"); D.saat = 9.5f; O.KisileriToparla(); GunDongusu.I.Uygula(true); S.Muzik("huzun");
        if (k == "kal") { var b = Veri.Nokta("bufe_yeri"); D.bufeSeviye = 1; Dukkan.I.Uygula(); yield return A.GunKarti(0, "Orhan sahildeki boş dükkâna tostçu açtı.", "Üç ay sonra"); O.Oyuncu.Isinla(Oyun.Zemin(b.P), b.Q); O.Oyuncu.K.Oynat("idle", 0); Karsi("nevzat", 0, 1.7f); Karsi("emre", 45, 1.9f); S.Muzik("mahalle"); }
        else { yield return A.GunKarti(0, k == "don" ? "İzin bitti. Bagaj yine dolu: bu sefer salça, turşu, tarhana." : "Kasımda Almanya'ya, mayısta İstanbul'a.", k == "don" ? "Dönüş günü" : "Altı ay orada, altı ay burada"); O.Araba.Isinla(h.P, h.Q); O.Araba.YukGoster(true); O.Oyuncu.Isinla(Oyun.Zemin(h.P + h.Q * new Vector3(-1.8f, 0, .5f)), h.Q * Quaternion.Euler(0, -90, 0)); O.Oyuncu.K.Oynat("idle", 0); Karsi("halime", 0, 1.5f); if (k == "don") { Karsi("nurten", 40, 1.9f); Karsi("saban", -42, 2); } else Karsi("nevzat", -42, 2); }
        yield return Karart(0); yield return Bekle(1); yield return Y.Oynat("son_" + k, false);
        if (k != "kal") yield return Ugurlama(h); else { S.Efekt("cay_dok"); yield return Bekle(1); }
        yield return Karart(1); yield return A.GunKarti(0, k == "don" ? "Ertesi yaz Şabanlar altı kişi geldi.\nOrhan üç hafta küvette uyudu. Mutluydu." : k == "kal" ? "İlk ay kırk yedi tost sattı.\nOtuzunu Nevzat amca yedi. Hesaba yazdırdı." : "Müjgan teyze hâlâ soruyor:\n\"Ne zaman gidiyorsun?\"", "Son"); yield return A.GunKarti(0, "Oynadığın için sağ ol.\nHalanı ara, sesini duysun.", "Almancı Simulator");
        O.Araba.YukGoster(false); O.Araba.Isinla(h.P, h.Q); O.Oyuncu.Isinla(Oyun.Zemin(h.P + h.Q * Vector3.left * 2), h.Q); O.KisileriToparla(); foreach (var x in new[] { "nurten", "saban", "elif", "rustem" }) O.KisiYerlestir(x); D.taksitGunu = D.gun + 5; O.Kam.TakipModu(); yield return Karart(0); O.DurumAyarla(OyunDurumu.Oynuyor); S.Muzik("mahalle"); A.Bildir("Mahalle açık", "İş, kahve, tavla, sohbet: istediğin kadar kal. Araba kirasını beş günde bir öde.", 8);
    }
    /// <summary>Araba uzaklaşırken Nurten'in arkasından su dökülür.</summary>
    IEnumerator Ugurlama(Yer h)
    {
        // Araba park yerinden şeride alınır (öndeki park arabası ve kaldırım hattın dışında kalır), uğurlayanlar kaldırımda durur.
        yield return Karart(1); O.Oyuncu.Bin(); O.Araba.Isinla(h.P + h.Q * new Vector3(-2.7f, 0, 0), h.Q); var bk = h.Q * Quaternion.Euler(0, -60, 0);
        O.KisiKoy("halime", Oyun.Zemin(h.P + h.Q * new Vector3(1.6f, 0, -.6f)), bk, "el_salla"); O.KisiKoy("nurten", Oyun.Zemin(h.P + h.Q * new Vector3(-.7f, 0, -1.6f)), bk, "el_uzat"); O.KisiKoy("emre", Oyun.Zemin(h.P + h.Q * new Vector3(1.6f, 0, .7f)), bk, "el_salla"); O.Kam.CekSabit(h.P + h.Q * new Vector3(-3.6f, 1.9f, -6.5f), h.P + h.Q * new Vector3(0, .9f, 5), true, 46); yield return Karart(0);
        S.Efekt("su_dok"); yield return Bekle(.8f); O.Araba.Korna(); float t = 0; var a = O.Araba; while (t < 4.5f) { t += Time.deltaTime; a.SahneSur(h.Q * Vector3.forward, Mathf.Min(6, t * 2.4f)); yield return null; } yield return Karart(1); a.Dur(); O.Oyuncu.ArabadanIn();
    }
}
