using System;
using System.Collections;
using UnityEngine;

/// <summary>13 bölümlük hikâye. Her bölüm bir eşyordam; bitince kayıt alınır.</summary>
public class Hikaye : MonoBehaviour
{
    public static Hikaye I; public bool IcKilit, ArabaIster; Coroutine akis; readonly System.Collections.Generic.List<GameObject> kuyruk = new(); Oyun O => Oyun.I; Durum D => Oyun.I.D; Arayuz A => Arayuz.I; SesYonetici S => SesYonetici.I; SohbetYonetici Y => SohbetYonetici.I; bool tetik;
    void Awake() => I = this;
    public void Durdur() { StopAllCoroutines(); KuyrukSil(); Y.StopAllCoroutines(); IcKilit = false; Y.Kes(); Etkilesim.I.Cikar("gorev"); A.Mini.gameObject.SetActive(false); UI.Temizle(A.Mini); }
    public void Basla() { if (akis != null) StopCoroutine(akis); akis = StartCoroutine(Akis()); }
    IEnumerator Akis()
    {
        while (D.gorev <= 12)
        {
            IEnumerator b = D.gorev switch { 0 => B0(), 1 => B1(), 2 => B2(), 3 => B3(), 4 => B4(), 5 => B5(), 6 => B6(), 7 => B7(), 8 => B8(), 9 => B9(), 10 => B10(), 11 => B11(), _ => B12() };
            yield return b; D.gorev++; A.Gorev(null, null); A.Hedef(null); if (O.IcMekan == "") O.Kaydet();
            if (D.gorev is > 1 and <= 12 and not 11) { S.Efekt("gorev"); yield return Bekle(1.2f); }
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
    void Diz(string mekan, string nokta, string kisi, string anim) => O.KisiKoy(kisi, O.MekanP(mekan, nokta), O.MekanQ(mekan, nokta), anim);
    void OyuncuOtur(string mekan, string anim = "otur") { O.Oyuncu.Isinla(O.MekanP(mekan, "oyuncu_otur"), O.MekanQ(mekan, "oyuncu_otur")); O.Oyuncu.K.Oynat(anim, 0); O.Oyuncu.Otur(true); }
    void Genel(string mekan, float f = 52) { var p = O.MekanP(mekan, "kamera"); O.Kam.CekSabit(p, p + O.MekanQ(mekan, "kamera") * Vector3.forward * 4, true, f); }
    /// <summary>Kişiyi oyuncunun önüne, konuşma mesafesine koyar.</summary>
    void Karsi(string kisi, float aci, float u = 1.8f, string anim = "idle") { var t = O.Oyuncu.transform; var p = Oyun.Zemin(t.position + Quaternion.Euler(0, aci, 0) * t.forward * u); var y = t.position - p; y.y = 0; O.KisiKoy(kisi, p, Quaternion.LookRotation(y), anim); }

    public IEnumerator Egitim()
    {
        yield return Bekle(6); A.Bildir("Nasıl oynanır?", "Sol çubukla yürü, sağ tarafı sürükleyip etrafa bak."); yield return Bekle(7);
        A.Bildir("Hava at!", "Gözlük düğmesi: yanında insan varken bas. Hava artar ama esnafın fiyatı da artar."); yield return Bekle(7); A.Bildir("Şüphe çubuğu", "Gizli işte tanıdığa yakalanma. Dolarsa foyan çıkar."); D.Isaretle("egitim");
    }

    // ---------- 0: Sınır ----------
    IEnumerator B0()
    {
        O.DurumAyarla(OyunDurumu.Sahne); yield return Karart(1); S.Muzik("araba", .6f); S.Ortam("");
        yield return A.GunKarti(0, "Duisburg – İstanbul. Otuz bir saat.\nDört termos çay, üç otoban kahvesi, sıfır uyku.", "2.740 km");
        yield return A.GunKarti(0, "Bagajda on dört kilo çikolata, dokuz şişe losyon, bir matkap\nve kimseye söylenmeyen bir mektup.", "Orhan Dönmez, 48");
        O.MekanaGir("sahne_sinir"); D.saat = 7.2f; O.Araba.Isinla(O.MekanP("sahne_sinir", "araba"), O.MekanQ("sahne_sinir", "araba")); O.Araba.YukGoster(true); O.Oyuncu.Bin(); GunDongusu.I.Uygula(true);
        string[] tip = { "hatchback_a", "sedan_b", "minibus", "sedan_b", "hatchback_a", "kamyonet", "sedan_b", "eski_sedan" }; for (int i = 1; i <= 8; i++) { var g = Resources.Load<GameObject>("Arac/" + tip[i - 1]); if (g) kuyruk.Add(Instantiate(g, O.MekanP("sahne_sinir", "araba_" + i), O.MekanQ("sahne_sinir", "araba_" + i))); }
        Diz("sahne_sinir", "memur", "gumruk", "idle"); Genel("sahne_sinir", 50); yield return Karart(0); O.StartCoroutine(YavasKay(5)); yield return Bekle(4.5f); S.Efekt("korna", .3f, .8f); yield return Bekle(.8f);
        yield return Y.Oynat("q0_sinir", false); S.Efekt("tik"); yield return Bekle(.4f); yield return Karart(1);
        KuyrukSil(); O.Oyuncu.ArabadanIn(); O.MekandanCik(); D.saat = 15; D.gun = 1;
    }
    IEnumerator YavasKay(float s) { var c = O.Kam.transform; var p = c.position; for (float t = 0; t < s && !Y.Surer; t += Time.deltaTime) { O.Kam.CekSabit(p + c.forward * t * .35f + Vector3.up * t * .06f, p + c.forward * 12, false, 50); yield return null; } }

    // ---------- 1: Kornayla Giriş ----------
    IEnumerator B1()
    {
        O.DurumAyarla(OyunDurumu.Sahne); yield return Karart(1); D.saat = 15; O.KisileriToparla(); var g = Veri.Nokta("giris_araba"); O.Araba.Isinla(g.P, g.Q); O.Araba.YukGoster(true); if (!O.Araba.Iceride) O.Oyuncu.Bin(); GunDongusu.I.Uygula(true); S.Muzik("araba");
        var hp = Veri.Nokta("hala_park"); var hk = Veri.Nokta("hala_kapi"); O.KisiKoy("halime", Oyun.Zemin(hk.P + hk.Q * new Vector3(0, 0, .3f)), hk.Q, "el_salla"); O.KisiKoy("saban", Oyun.Zemin(hk.P + hk.Q * new Vector3(1.3f, 0, .3f)), hk.Q, "alkis"); O.KisiKoy("emre", Oyun.Zemin(hk.P + hk.Q * new Vector3(-1.3f, 0, .3f)), hk.Q, "telefon");
        yield return A.GunKarti(0, "Bir gün ve on bir çay sonra", "Fıstıklı, İstanbul"); O.Kam.ArabaModu(); yield return Karart(0); S.Efekt("telefon_cal"); yield return Bekle(1.6f); yield return Y.Oynat("q1_emre_telefon", true, true);
        O.Kam.ArabaModu(); A.Bildir("Mahalleye giriş", "Sağdaki pedalla git, sol çubukla dön. Yavaş geç ve kornaya bas: herkes görsün.", 8);
        A.Gorev("Kornayla Giriş", "Halanın kapısına kadar ağır ağır gel"); A.Hedef(hp.P); float sonK = O.Araba.KornaT; int n = 0; float hizli = 0;
        while (true)
        {
            if (O.Durumu == OyunDurumu.Oynuyor) { if (O.Araba.KornaT > sonK + 3.5f) { sonK = O.Araba.KornaT; if (n < 6) { n++; O.HavaEkle(3); S.LafAt("kornali", null, null, 6); } } if (O.Araba.Hiz > 12) { hizli += Time.deltaTime; if (hizli > 4) { hizli = -20; A.Bildir("Yavaş", "Bu hızla geçersen kim görecek?"); } } }
            if (!O.Araba.Iceride && Vector3.Distance(O.Oyuncu.transform.position, O.Araba.transform.position) > 6) A.Hedef(O.Araba.transform.position); else A.Hedef(hp.P);
            if (O.Araba.Iceride && Vector3.Distance(O.Araba.transform.position, hp.P) < 7 && Mathf.Abs(O.Araba.Hiz) < .8f) break; yield return null;
        }
        O.DurumAyarla(OyunDurumu.Sahne); yield return Karart(1); O.Araba.Isinla(hp.P, hp.Q); O.Oyuncu.ArabadanIn(); O.Oyuncu.Isinla(Oyun.Zemin(hp.P + hp.Q * new Vector3(-1.75f, 0, .4f)), hp.Q * Quaternion.Euler(0, -90, 0)); Karsi("halime", 0, 1.35f); Karsi("saban", 38, 1.9f); Karsi("emre", -40, 2.1f, "telefon"); S.Muzik("mahalle"); yield return Karart(0);
        O.Oyuncu.K.Oynat("el_op"); yield return Bekle(1.8f); yield return Y.Oynat("q1_karsilama", false); O.HavaEkle(5); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    // ---------- 2: Bagaj ----------
    IEnumerator B2()
    {
        if (!D.Var("egitim")) A.Bildir("Nasıl yürünür?", "Sol çubukla yürü, sağ tarafı sürükleyip etrafa bak.", 8);
        O.Araba.YukGoster(true); foreach (var k in new[] { "halime", "emre", "saban" }) O.KisiYerlestir(k); yield return GitP(() => O.Araba.transform.position - O.Araba.transform.forward * 3.1f, "Bagaj Açılıyor", "Arabanın arkasına geç", "Bagajı aç", 2.4f);
        S.Efekt("kilit_bip"); O.Oyuncu.transform.rotation = Quaternion.Euler(0, O.Araba.transform.eulerAngles.y, 0); Karsi("saban", 70, 1.7f); Karsi("emre", -75, 1.7f); Karsi("nurten", 150, 1.9f); yield return Y.Oynat("q2_bagaj", false);
        int dogru = 0; yield return MiniOyun.I.Hediye(x => dogru = x); O.HavaEkle(dogru * 2 - 2); if (dogru >= 5) { Karsi("nurten", 20, 1.6f); yield return Y.Oynat("q2_hediye_iyi", false); } else { Karsi("saban", 20, 1.6f); yield return Y.Oynat("q2_hediye_kotu", false); O.FoyaEkle(3); }
        O.Araba.YukGoster(false); O.KisileriToparla(); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    void Sofra() { Diz("ic_hala", "halime", "halime", "idle"); Diz("ic_hala", "nurten", "nurten", "otur"); Diz("ic_hala", "saban", "saban", "otur"); Diz("ic_hala", "emre", "emre", "otur"); OyuncuOtur("ic_hala"); Genel("ic_hala"); }
    // ---------- 3: Bir Tabak Daha ----------
    IEnumerator B3()
    {
        yield return Git("hala_kapi", "Bir Tabak Daha", "Hala sofrayı kurmuş, bekletme", "Eve gir"); yield return Karart(1); D.saat = 19.5f; IcKilit = true; O.MekanaGir("ic_hala"); O.DurumAyarla(OyunDurumu.Sahne); Sofra(); S.Muzik("mahalle"); yield return Karart(0); yield return Bekle(1.2f);
        yield return Y.Oynat("q3_sofra", false); Genel("ic_hala"); int yok = 0; yield return MiniOyun.I.Ikram(x => yok = x); D.tok = 100; D.enerji = Mathf.Max(20, D.enerji - (5 - yok) * 6); O.HavaEkle(yok >= 3 ? 4 : 1); yield return Y.Oynat("q3_ikram_bitti", false);
        O.Oyuncu.Otur(false); IcKilit = false; yield return O.Uyu(); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    void KahveDiz() { Diz("ic_kahvehane", "npc_1", "nevzat", "otur"); Diz("ic_kahvehane", "npc_2", "emre", "otur"); Diz("ic_kahvehane", "npc_3", "saban", "otur_cay"); Diz("ic_kahvehane", "rifat", "rifat", "idle"); OyuncuOtur("ic_kahvehane"); }
    // ---------- 4: Oralar Nasıl? ----------
    IEnumerator B4()
    {
        if (!D.Var("egitim")) { D.Isaretle("egitim"); A.Bildir("Hava at!", "Gözlük düğmesi: yanında insan varken bas. Hava artar ama esnafın fiyatı da artar.", 8); }
        yield return Git("kahvehane_kapi", "Oralar Nasıl?", "Kıraathanede seni bekliyorlar", "İçeri gir"); yield return Karart(1); IcKilit = true; O.MekanaGir("ic_kahvehane"); O.DurumAyarla(OyunDurumu.Sahne); KahveDiz(); Genel("ic_kahvehane"); S.Muzik("kahve_radyo"); yield return Karart(0); S.Efekt("cay_dok"); yield return Bekle(2);
        yield return Y.Oynat("q4_kahve", false); D.cayIsmarlama++; O.Harca(D.Fiyat(120)); A.Bildir("Masanın çayı sana yazıldı", "Kurulu düzenin var diye.");
        O.Oyuncu.Otur(false); IcKilit = false; var g = O.MekanP("ic_kahvehane", "giris"); O.Oyuncu.Isinla(g + O.MekanQ("ic_kahvehane", "giris") * Vector3.forward * 1.2f, O.MekanQ("ic_kahvehane", "giris")); O.Oyuncu.K.Oynat("idle", 0); O.Kam.IcModu("ic_kahvehane"); O.DurumAyarla(OyunDurumu.Oynuyor);
        A.Gorev("Oralar Nasıl?", "İstersen tavla at, çay iç. Sonra dışarı çık."); while (O.IcMekan != "") yield return null; S.Muzik("mahalle");
    }
    // ---------- 5: Kur Kaç? ----------
    IEnumerator B5()
    {
        yield return Git("doviz_kapi", "Kur Kaç?", "Döviz bürosuna uğra", "Camdaki kura bak"); Karsi("emre", 60, 1.6f); yield return Y.Oynat("q5_doviz", false); int e = Mathf.Min(100, D.euro); int t = D.Bozdur(e); A.Ucus($"−{e} €", Renk.Kirmizi); A.Ucus($"+{t:N0} TL", Renk.Yesil); S.Efekt("para"); O.KisiYerlestir("emre");
        yield return Git("bakkal_kapi", "Kur Kaç?", "Kadir'den domates al, hala istedi", "Bakkala gir"); yield return Karart(1); IcKilit = true; O.MekanaGir("ic_bakkal"); O.DurumAyarla(OyunDurumu.Sahne); Diz("ic_bakkal", "kadir", "kadir", "idle"); O.Oyuncu.Isinla(O.MekanP("ic_bakkal", "oyuncu"), O.MekanQ("ic_bakkal", "oyuncu")); O.Oyuncu.K.Oynat("idle", 0); Genel("ic_bakkal", 49); yield return Karart(0); yield return Bekle(1.4f); yield return Y.Oynat("q5_bakkal", false); yield return Karart(1); IcKilit = false; O.MekandanCik(); yield return Karart(0); A.Bildir("Gurbetçi tarifesi", "Havan ne kadar yüksekse esnaf o kadar yüksek yazar. Şu an: %" + Mathf.RoundToInt((D.Tarife - 1) * 100) + " zam.", 7); O.KisileriToparla(); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    // ---------- 6: Senin Daire ----------
    IEnumerator B6()
    {
        yield return Git("insaat", "Senin Daire", "On yıldır para yolladığın daireye bak", "Daireyi gör", 4); S.Muzik("", 1); Karsi("saban", 0, 1.9f); yield return Y.Oynat("q6_insaat", false); O.Oyuncu.K.Oynat("idle"); O.Kam.CekSabit(O.Oyuncu.transform.position - O.Oyuncu.transform.forward * 5 + Vector3.up * 3.2f, O.Oyuncu.transform.position + Vector3.up, false, 55); yield return Bekle(2.4f); D.Isaretle("insaat"); O.KisileriToparla(); O.KisiYerlestir("saban"); O.Kam.CekimBitir(); O.DurumAyarla(OyunDurumu.Oynuyor); S.Muzik("mahalle");
    }
    // ---------- 7: Taksit Günü ----------
    IEnumerator B7()
    {
        if (!D.Var("krueger")) { yield return Bekle(3); while (O.Durumu != OyunDurumu.Oynuyor || O.IcMekan != "" || O.Araba.Iceride && Mathf.Abs(O.Araba.Hiz) > 1) yield return null; if (O.Araba.Iceride) O.Oyuncu.ArabadanIn(); O.DurumAyarla(OyunDurumu.Sahne); S.Efekt("telefon_cal"); O.Oyuncu.K.Oynat("telefon"); yield return Bekle(2); yield return Y.Oynat("q7_krueger"); D.Isaretle("krueger"); D.bayrak.Remove("taksit_odendi"); D.taksitGunu = D.gun + 4; O.FoyaEkle(4); }
        if (!D.Var("is_acik")) { yield return GitP(O.Kisi("emre").transform.position, "Taksit Günü", "Emre'nin haberi varmış, bir uğra", "Emre'yle konuş"); yield return Y.Oynat("q7_emre_is"); D.Isaretle("is_acik"); A.Bildir("Gizli işler açıldı", "Telefon > Gizli işler. Tanıdığa yakalanma: şüphe çubuğu dolarsa foyan çıkar.", 8); }
        bool ipucu = false; A.Hedef(null);
        while (!D.Var("taksit_odendi")) { if (!Isler.I.Var) A.GorevSessiz("Taksit Günü", D.euro + D.tl / (D.kur * 1.02f) >= Durum.Taksit ? "Paran yetiyor: Telefon > Taksit öde" : $"{Durum.Taksit} € topla ({D.euro} € var). Telefon > Gizli işler"); if (!ipucu && D.isSayisi > 0) { ipucu = true; A.Bildir("Aferin tanıdığa", "Böyle böyle taksit çıkar."); } yield return new WaitForSeconds(.5f); }
        while (O.Durumu != OyunDurumu.Oynuyor || Isler.I.Var) yield return null; if (O.IcMekan == "") { if (O.Araba.Iceride) O.Oyuncu.ArabadanIn(); Karsi("emre", 0); yield return Y.Oynat("q7_bitti"); O.KisiYerlestir("emre"); }
    }
    // ---------- 8: Dayı Bi Tur ----------
    IEnumerator B8()
    {
        yield return GitP(O.Kisi("emre").transform.position, "Dayı Bi Tur", "Emre'nin gözü arabada, bir sor", "Emre'yle konuş"); yield return Y.Oynat("q8_tur", false); S.Efekt("motor_devir", .5f); yield return Karart(1); S.Efekt("fren"); yield return Bekle(.9f); S.Efekt("polis_siren", .5f); yield return Bekle(.8f);
        var kp = Veri.Nokta("kahvehane_park"); O.Araba.Isinla(kp.P, kp.Q); O.Oyuncu.Isinla(Oyun.Zemin(kp.P + kp.Q * new Vector3(-2.2f, 0, .8f)), kp.Q * Quaternion.Euler(0, 180, 0)); Karsi("polis", 0, 1.6f); Karsi("emre", 65, 1.7f); O.Kam.TakipModu(); yield return Karart(0); yield return Y.Oynat("q8_polis", false); O.KisiYerlestir("polis"); O.KisiYerlestir("emre"); O.DurumAyarla(OyunDurumu.Oynuyor);
        yield return Git("hala_park", "Dayı Bi Tur", "Arabayı eve sen götür", "Park et", 7, true); O.Araba.Dur(); O.Oyuncu.ArabadanIn(); O.HavaEkle(3); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    // ---------- 9: Düğün ----------
    IEnumerator B9()
    {
        if (O.Oyuncu.Kiyafet != "orhan_takim") { yield return Git("hala_kapi", "Düğün", "Eve uğra, takımı giy", "Takımı giy"); yield return Karart(1); O.Oyuncu.KiyafetDegistir("orhan_takim"); D.saat = 19.3f; GunDongusu.I.Uygula(true); yield return Karart(0); O.HavaEkle(6); O.DurumAyarla(OyunDurumu.Oynuyor); }
        yield return Git("dugun_kapi", "Düğün", "Salona geç, davul başladı", "Salona gir", 3.4f); yield return Karart(1); IcKilit = true; O.Oyuncu.KiyafetDegistir("orhan_takim"); O.MekanaGir("ic_dugun"); O.DurumAyarla(OyunDurumu.Sahne); string M = "ic_dugun"; Diz(M, "gelin", "gelin", "idle"); Diz(M, "damat", "ozan", "idle"); Diz(M, "sahne", "sercan", "idle"); Diz(M, "taki_sirasi", "saban", "idle"); Diz(M, "masa_1", "mujgan", "otur"); Diz(M, "masa_2", "nevzat", "otur"); Diz(M, "masa_3", "kadir", "otur"); Diz(M, "masa_4", "nurten", "otur"); Diz(M, "masa_5", "halime", "otur");
        O.Oyuncu.Isinla(O.MekanP(M, "taki_sirasi") + O.MekanQ(M, "taki_sirasi") * new Vector3(0, 0, 1.5f), O.MekanQ(M, "taki_sirasi") * Quaternion.Euler(0, 180, 0)); O.Oyuncu.K.Oynat("idle", 0); Genel(M); S.Muzik("mahalle"); yield return Karart(0); yield return Bekle(1.6f); yield return Y.Oynat("q9_dugun_giris", false);
        O.Oyuncu.Isinla(O.MekanP(M, "damat") + O.MekanQ(M, "damat") * new Vector3(.4f, 0, 1.5f), O.MekanQ(M, "damat") * Quaternion.Euler(0, 180, 0)); O.Oyuncu.K.Oynat("idle", 0); Genel(M, 46); S.Efekt("alkis"); yield return Bekle(1.2f); yield return Y.Oynat("q9_taki", false); S.Efekt("alkis"); foreach (var k in new[] { "nurten", "nevzat", "kadir" }) O.Kisi(k).Oynat("alkis"); yield return Bekle(1.4f);
        yield return Karart(1); string[] hal = { "saban", "emre", "nurten", "ozan", "gelin", "kadir", "sercan" }; for (int i = 0; i < hal.Length; i++) if (i != 3) Diz(M, "halay_" + (i + 1), hal[i], "halay"); O.KisiKoy("ozan", O.MekanP(M, "damat"), O.MekanQ(M, "damat"), "alkis"); O.Oyuncu.Isinla(O.MekanP(M, "halay_4"), O.MekanQ(M, "halay_4")); O.Oyuncu.K.Oynat("halay", 0); Genel(M, 50); yield return Karart(0);
        float puan = 0; yield return MiniOyun.I.Halay(x => puan = x); O.HavaEkle(Mathf.Round(puan * 14)); S.Efekt("alkis"); Diz(M, "masa_1", "mujgan", "otur"); O.Oyuncu.Isinla(O.MekanP(M, "masa_1") + O.MekanQ(M, "masa_1") * new Vector3(.9f, 0, 1.1f), O.MekanQ(M, "masa_1") * Quaternion.Euler(0, 200, 0)); O.Oyuncu.K.Oynat("idle", 0); S.Muzik("mahalle"); yield return Y.Oynat("q9_halay_sonra", false);
        IcKilit = false; yield return O.Uyu(); foreach (var k in new[] { "gelin", "ozan", "nurten", "saban" }) O.KisiYerlestir(k); O.Oyuncu.KiyafetDegistir("orhan"); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    // ---------- 10: Kaba İnşaat Gerçeği ----------
    IEnumerator B10()
    {
        yield return Git("emlakci_kapi", "Kaba İnşaat", "Tayfun sana daire gösterecekmiş", "Tayfun'la konuş"); Karsi("tayfun", 0, 1.7f); yield return Y.Oynat("q10_tayfun", false); S.Muzik("", 2); O.Oyuncu.K.Oynat("idle"); yield return Bekle(1.6f); O.KisiYerlestir("tayfun");
        var h = Veri.Nokta("hala_kapi"); O.KisiKoy("nurten", Oyun.Zemin(h.P + h.Q * new Vector3(-.4f, 0, .2f)), h.Q); yield return Git("hala_kapi", "Kaba İnşaat", "Nurten ablayla konuş", "Ablanla konuş", 3.4f); O.Oyuncu.Isinla(Oyun.Zemin(h.P + h.Q * new Vector3(0, 0, 1.6f)), h.Q * Quaternion.Euler(0, 180, 0)); O.Oyuncu.K.Oynat("idle", 0); S.Muzik("huzun", 2); yield return Bekle(1); yield return Y.Oynat("q10_nurten", false);
        O.Kam.CekSabit(O.Oyuncu.transform.position + h.Q * new Vector3(3.5f, 2.6f, 4), O.Oyuncu.transform.position + Vector3.up * 1.1f, false, 45); yield return Bekle(3.4f); O.D.Isaretle("gercek"); O.KisiYerlestir("nurten"); O.Kam.CekimBitir(); O.DurumAyarla(OyunDurumu.Oynuyor);
    }
    // ---------- 11: Foya ----------
    IEnumerator B11()
    {
        O.DurumAyarla(OyunDurumu.Sahne); yield return Karart(1); D.saat = 25.5f; var h = Veri.Nokta("hala_kapi"); O.Oyuncu.Isinla(h.P + h.Q * Vector3.forward * .4f, h.Q); O.Oyuncu.K.Oynat("telefon", 0); GunDongusu.I.Uygula(true); S.Muzik("gece"); O.KisiYerlestir("nurten"); yield return A.GunKarti(0, "Uyku tutmadı.", "Gece bir buçuk"); O.Kam.TakipModu(); yield return Karart(0); S.Efekt("telefon_cal", .5f); yield return Bekle(1.6f); yield return Y.Oynat("q11_melisa", false); yield return Bekle(1); yield return O.Uyu();
        O.DurumAyarla(OyunDurumu.Oynuyor); yield return Git("hala_kapi", "Foya", "Akşam sofrası. Herkes orada", "Eve gir"); yield return Karart(1); D.saat = 19.5f; IcKilit = true; O.MekanaGir("ic_hala"); O.DurumAyarla(OyunDurumu.Sahne); Sofra(); Diz("ic_hala", "halime", "halime", "idle"); S.Muzik("", 1); yield return Karart(0); S.Efekt("tabak", .6f); yield return Bekle(2.6f); O.StartCoroutine(MuzikGec("huzun", 9)); yield return Y.Oynat("q11_sofra", false); Genel("ic_hala"); S.Efekt("tabak"); yield return Bekle(3.2f); D.foya = 0; D.Isaretle("itiraf_bitti"); O.Oyuncu.Otur(false); IcKilit = false; yield return O.Uyu(); foreach (var k in new[] { "saban", "nurten" }) O.KisiYerlestir(k); O.DurumAyarla(OyunDurumu.Oynuyor); S.Muzik("mahalle");
    }
    IEnumerator MuzikGec(string m, float s) { yield return new WaitForSeconds(s); S.Muzik(m, 4); }
    // ---------- 12: Karar ----------
    IEnumerator B12()
    {
        var isk = Veri.Nokta("iskele"); O.KisiKoy("emre", Oyun.Zemin(isk.P + isk.Q * new Vector3(-1.8f, 0, .3f)), isk.Q, "telefon");
        yield return Git("iskele", "Karar", "Emre iskelede bekliyor", "Denize bak", 4); D.saat = 18.6f; GunDongusu.I.Uygula(true); S.Muzik("gece", 2); Karsi("emre", 30, 1.7f); D.bayrak.RemoveAll(b => b.StartsWith("karar_")); D.bufeSeviye = 0; Dukkan.I.Uygula(); yield return Y.Oynat("q12_karar", false); string k = D.Var("karar_kal") ? "kal" : D.Var("karar_alti") ? "alti" : "don"; if (!D.Var("karar_" + k)) k = "don"; D.son = k; yield return Karart(1);
        var h = Veri.Nokta("hala_park"); D.saat = 9.5f; O.KisileriToparla(); GunDongusu.I.Uygula(true); S.Muzik("huzun");
        if (k == "kal") { var b = Veri.Nokta("bufe_yeri"); D.bufeSeviye = 1; Dukkan.I.Uygula(); yield return A.GunKarti(0, "Köşedeki boş dükkân artık boş değil.", "Üç ay sonra"); O.Oyuncu.Isinla(Oyun.Zemin(b.P), b.Q); O.Oyuncu.K.Oynat("idle", 0); Karsi("nevzat", 0, 1.7f); Karsi("emre", 45, 1.9f); S.Muzik("mahalle"); }
        else { yield return A.GunKarti(0, k == "don" ? "İzin bitti. Bagaj yine dolu; bu sefer ters yöne." : "Kasımda gidilecek, mayısta dönülecek.\nTerlikler kapıda kalıyor.", k == "don" ? "Dönüş günü" : "Altı ay orda, altı ay burda"); O.Araba.Isinla(h.P, h.Q); O.Araba.YukGoster(true); O.Oyuncu.Isinla(Oyun.Zemin(h.P + h.Q * new Vector3(-1.8f, 0, .5f)), h.Q * Quaternion.Euler(0, -90, 0)); O.Oyuncu.K.Oynat("idle", 0); Karsi("halime", 0, 1.4f); Karsi("nurten", 40, 1.9f); Karsi(k == "don" ? "emre" : "nevzat", -42, 2); }
        yield return Karart(0); yield return Bekle(1); yield return Y.Oynat("son_" + k, false);
        if (k != "kal") yield return Ugurlama(h); else { S.Efekt("cay_dok"); yield return Bekle(1); }
        yield return Karart(1); yield return A.GunKarti(0, k == "don" ? "Melisa: \"Baba, çiçekleri suladım. Kaktüse az.\"" : k == "kal" ? "Duisburg Tost, ilk ay kırk yedi tost sattı. Otuzu Nevzat amcaya, veresiye." : "Komşular hâlâ soruyor: \"Ne zaman gidiyosun?\"", "Son"); yield return A.GunKarti(0, "Oynadığın için sağ ol.\nTanıdık geldiyse bir ara, hal hatır sor.", "Almancı Simulator");
        O.Araba.YukGoster(false); O.Araba.Isinla(h.P, h.Q); O.Oyuncu.Isinla(Oyun.Zemin(h.P + h.Q * Vector3.left * 2), h.Q); O.KisileriToparla(); foreach (var x in new[] { "nurten", "saban" }) O.KisiYerlestir(x); D.taksitGunu = D.gun + 5; O.Kam.TakipModu(); yield return Karart(0); O.DurumAyarla(OyunDurumu.Oynuyor); S.Muzik("mahalle"); A.Bildir(k == "don" ? "Bir yıl sonra: yine Urlaub" : "Hayat devam ediyor", "Mahalle açık. İş, kahve, tavla, sohbet. İstediğin kadar kal.", 8);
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
/// <summary>"Kal" sonunda açılan büfenin görünürlüğü.</summary>
public class Dukkan : MonoBehaviour { public static Dukkan I; public GameObject Bufe; void Awake() => I = this; public void Uygula() { if (Bufe) Bufe.SetActive(Oyun.I.D.bufeSeviye > 0); } }
