using System.Collections;
using System.Collections.Generic;
using UnityEngine;

/// <summary>Gizli işler (turist, simit, koli), yakalanma riski ve "hava at" hareketi.</summary>
public class Isler : MonoBehaviour
{
    public static Isler I; public bool Var { get; private set; } public bool Acik => Oyun.I.D.Var("is_acik"); Oyun O => Oyun.I; Arayuz A => Arayuz.I; float yakT, havaT = -99, tanidikT; Vector3 havaYer; GameObject koli; bool tetik; string isveren;   // işi veren tanıdık seni zaten biliyor, yakalamaz
    void Awake() => I = this;
    public void ListeAc()
    {
        if (O.D.hikaye && O.D.gorev == 11) { A.Bildir("Bugün olmaz", "Düğün var, iş beklesin."); return; }
        if (!Var && O.Oyuncu.Kiyafet == "orhan_is") { A.Bildir("Elin dolu", "Önce elindeki işi bitir."); return; }
        if (Var) { Birak(); A.Bildir("İşi bıraktın", "Yarım kalan işin parası yok."); return; }
        A.Liste("Gizli işler", "İş kıyafeti giyersin. Tanıdıkların yanından geçme, seni tanırlar.", new List<Madde> { new("Turist gezdir", "Arabayla · 150 € civarı", () => Basla(Turist()), O.IcMekan == "", "ikon_araba"), new("Simit sat", "Yürüyerek · 3.500 TL civarı", () => Basla(Simit()), O.IcMekan == "" && O.D.enerji > 15, "ikon_simit"), new("Koli taşı", "Yürüyerek, süreli · koli başı 1.300 TL", () => Basla(Koli()), O.IcMekan == "" && O.D.enerji > 20, "ikon_canta"), new("Gelin arabası", "Arabayla · yavaş git, kornaya bas · 6.000 TL civarı", () => Basla(Gelin()), O.IcMekan == "", "ikon_korna") });
    }
    void Basla(IEnumerator i) { if (Var) return; Var = true; yakT = Time.time + 15; StartCoroutine(Akis(i)); }
    IEnumerator Akis(IEnumerator i) { O.Oyuncu.KiyafetDegistir("orhan_is"); if (O.Araba.Iceride) O.Oyuncu.K.Oynat("direksiyon", 0); SesYonetici.I.Efekt("dugme"); yield return i; O.D.isSayisi++; Temizle(); O.Kaydet(); }
    public void Birak() { if (!Var) return; StopAllCoroutines(); Temizle(); }
    void Temizle() { Var = false; if (konvoy) konvoy.Bitir(); konvoy = null; isveren = null; if (koli) Destroy(koli); O.Oyuncu.Tasiyor = false; O.Oyuncu.KiyafetDegistir("orhan"); if (O.Araba.Iceride) O.Oyuncu.K.Oynat("direksiyon", 0); Etkilesim.I.Cikar("is"); A.IsGoster(null, 0); A.Hedef(null); A.Gorev(null, null); foreach (var k in new[] { "turist_e", "turist_k" }) if (O.KisiVar(k)) O.KisiYerlestir(k); }
    IEnumerator Bekle(Vector3 p, string b, string m, string dugme, float r, bool arabayla, float sure = 0)
    {
        A.Gorev(b, m); A.Hedef(p); tetik = false; Sure = 0; Etkilesim.I.Ekle("is", () => p, r, () => arabayla == O.Araba.Iceride ? dugme : null, () => tetik = true, 7);
        while (!tetik) { if (sure > 0 && O.Durumu == OyunDurumu.Oynuyor) { Sure += Time.deltaTime; A.IsGoster($"{Mathf.Max(0, sure - Sure):0} sn", 1 - Sure / sure); if (Sure > sure) break; } yield return null; } Etkilesim.I.Cikar("is"); A.Hedef(null); A.IsGoster(null, 0);
    }
    float Sure;

    // ---------- Turist ----------
    struct Soru { public string S, A, D, Y1, Y2; } // soru (Almanca), altyazı, tarihen doğru cevap, iki palavra
    static readonly Soru[] sorular = {
        new() { S = "Warum gibt es hier so viele Katzen?", A = "Burada neden bu kadar çok kedi var?", D = "Mahalleli besliyor, hepsinin adı var.", Y1 = "Onlar buranın sahibi, biz kiracıyız.", Y2 = "Gündüz kedi, gece bekçi." }, new() { S = "Ist das da drüben schon Asien?", A = "Karşı kıyı Asya mı?", D = "Evet, vapurla yirmi dakika.", Y1 = "Evet, pasaportları hazırlayın.", Y2 = "Evet. Kaynanam orada oturuyor, gitmeyelim." },
        new() { S = "Wie heißt diese Brücke?", A = "Bu köprünün adı ne?", D = "Boğaz köprüsü. İki kıtayı bağlıyor.", Y1 = "Adını boş verin, siz hiç böyle köprü gördünüz mü?", Y2 = "Uzun köprü. Karşısı daha da uzun." }, new() { S = "Ist der Tee kostenlos?", A = "Çay bedava mı?", D = "Esnaf ikram ederse bedava.", Y1 = "Çay bedava, ama halı almadan çıkamazsınız.", Y2 = "İlki bedava. On ikincide hesap gelir." },
        new() { S = "Wie weit ist es noch?", A = "Daha ne kadar yolumuz var?", D = "Trafik yoksa on dakika.", Y1 = "Şurası. Yarım saattir şurası.", Y2 = "İstanbul'da yol kilometreyle ölçülmez, çayla ölçülür." }, new() { S = "Woher können Sie so gut Deutsch?", A = "Almancayı nereden bu kadar iyi biliyorsunuz?", D = "Almanya'da çalışıyorum, izindeyim.", Y1 = "Televizyondan öğrendim.", Y2 = "Çamaşır makinesinin kılavuzundan." },
        new() { S = "Warum hupen hier alle?", A = "Burada neden herkes korna çalıyor?", D = "Selam verirken de kızarken de çalarız.", Y1 = "Korna bizde sinyal yerine geçer.", Y2 = "Düğün var. Burada her gün düğün var." }, new() { S = "Was soll ich hier unbedingt essen?", A = "Burada mutlaka ne yemeliyim?", D = "Balık ekmek ve simit.", Y1 = "Halamın dolması. Ama hayır diyemezsiniz.", Y2 = "Ne verirlerse. Reddederseniz iki tabak gelir." } };
    readonly List<int> soruTorba = new();
    IEnumerator Turist()
    {
        var ot = Veri.Nokta("otel_kapi"); O.KisiKoy("turist_e", Oyun.Zemin(ot.P + ot.Q * new Vector3(.6f, 0, .3f)), ot.Q, "el_salla"); O.KisiKoy("turist_k", Oyun.Zemin(ot.P + ot.Q * new Vector3(-.6f, 0, .3f)), ot.Q, "idle"); yield return Bekle(ot.P, "Turist Turu", "Arabayla otelin önüne git", "Turistleri al", 11, true); O.Araba.Dur(); SesYonetici.I.Efekt("kapi_araba"); foreach (var k in new[] { "turist_e", "turist_k" }) O.Kisi(k).gameObject.SetActive(false);
        int kazanc = 85, once = -1; for (int d = 0; d < 2; d++)
        {
            int n; do n = Random.Range(1, 5); while (n == once); once = n; var p = Veri.Nokta("turist_" + n); yield return Bekle(p.P, "Turist Turu", $"{d + 1}. durak. Sarsmadan götür", "Burası işte", 12, true); O.Araba.Dur(); O.DurumAyarla(OyunDurumu.MiniOyun);
            if (soruTorba.Count == 0) for (int i = 0; i < sorular.Length; i++) soruTorba.Insert(Random.Range(0, soruTorba.Count + 1), i); var s = sorular[soruTorba[0]]; soruTorba.RemoveAt(0); int c = -1; SesYonetici.I.Efekt("mesaj"); yield return MiniOyun.I.Soru("Turist", s.S, s.A, new[] { s.D, s.Y1, s.Y2 }, x => c = x); int bah = c == 0 ? 22 : Random.value < .72f ? 38 : 5; kazanc += bah; A.Bildir(bah > 30 ? "Çok güldüler" : bah > 10 ? "Teşekkür ettiler" : "Şakayı anlamadılar", $"Bahşiş: {bah} €"); O.Oyuncu.K.Oynat("direksiyon"); O.DurumAyarla(OyunDurumu.Oynuyor);
        }
        O.Para(kazanc, 0); O.D.enerji = Mathf.Max(5, O.D.enerji - 12); O.D.kir = Mathf.Min(100, O.D.kir + 8); A.Bildir("Tur bitti", $"{kazanc} € kazandın. Turistler seni arkadaşlarına önerecek.");
    }
    // ---------- Simit ----------
    IEnumerator Simit() { int top = 0; for (int i = 1; i <= 3; i++) { var p = Veri.Nokta("simit_" + i); yield return Bekle(p.P, "Taze Simit", $"{i}/3 tezgâh yeri", "Tezgâhı aç", 3, false); int k = 0; O.DurumAyarla(OyunDurumu.MiniOyun); yield return MiniOyun.I.ParaUstu("Simit", 30, 4, x => k = x); O.DurumAyarla(OyunDurumu.Oynuyor); top += k; O.Para(0, k); O.D.enerji = Mathf.Max(5, O.D.enerji - 5); } O.Para(0, 2500); A.Bildir("Simit bitti", $"Satış {top:N0} TL, yevmiye 2.500 TL. Bir simit de sen yedin."); O.D.tok = Mathf.Min(100, O.D.tok + 15); }
    // ---------- Koli ----------
    IEnumerator Koli()
    {
        int n = 0; isveren = "kadir"; for (int i = 0; i < 3; i++)
        {
            var al = Veri.Nokta("bakkal_kapi"); yield return Bekle(al.P, "Koli", $"{i + 1}/3 · Bakkalın önünden al", "Koliyi yüklen", 3, false); O.Oyuncu.Tasiyor = true; KoliTak(); var v = Veri.Nokta("koli_" + Random.Range(1, 7)); float u = Vector3.Distance(al.P, v.P); yield return Bekle(v.P, "Koli", $"{i + 1}/3 · Kapıya bırak", "Koliyi bırak", 3, false, 22 + u * .95f); O.Oyuncu.Tasiyor = false; if (koli) Destroy(koli); if (tetik) { n++; O.Para(0, 1300); } else { A.Bildir("Geç kaldın", "Müşteri beklemekten vazgeçti, bu kolinin parası yok."); }
            O.D.enerji = Mathf.Max(5, O.D.enerji - 6);
        }
        A.Bildir("Koliler bitti", n == 3 ? "Üçünü de yetiştirdin. Belin ağrıyor ama değdi." : $"{n} koliyi teslim ettin.");
    }
    void KoliTak() { var pf = Resources.Load<GameObject>("Esya/koli"); if (!pf) return; koli = Instantiate(pf, O.Oyuncu.transform); koli.transform.localPosition = new Vector3(0, .98f, .5f); foreach (var c in koli.GetComponentsInChildren<Collider>()) Destroy(c); }

    // ---------- Gelin arabası ----------
    /// <summary>En yakın yol noktası: kapıya araba buradan yanaşır.</summary>
    public static Vector3 YolNoktasi(string nokta) { var ag = new YolAgi(Veri.Harita.yol); return ag.D[ag.Yakin(Veri.Nokta(nokta).P)]; }
    IEnumerator Gelin()
    {
        yield return Bekle(YolNoktasi("kahvehane_kapi"), "Gelin Arabası", "Arabayla kıraathanenin önüne git, düğün konvoyu orada", "Konvoyun başına geç", 11, true); O.Araba.Dur(); var kv = konvoy = Konvoy.Kur("sedan_b_2", "hatchback_a_3", "eski_sedan"); SesYonetici.I.Efekt("korna_dugun", .7f); var p = YolNoktasi("dugun_kapi"); A.Gorev("Gelin Arabası", "Düğün salonuna yavaş sür, yolda kornaya bas"); A.Hedef(p); int n = 0; float son = O.Araba.KornaT, hizli = 0;
        while (Vector3.Distance(O.Araba.transform.position, p) > 13 || Mathf.Abs(O.Araba.Hiz) > 2 || !O.Araba.Iceride) { if (O.Durumu == OyunDurumu.Oynuyor) { if (O.Araba.KornaT > son + 2.5f && n < 6) { son = O.Araba.KornaT; n++; } if (O.Araba.Hiz > 11 && (hizli += Time.deltaTime) > 3) { hizli = -8; A.Bildir("Yavaş sür", "Arkadakiler yetişemiyor, gelin de korkuyor.", 3); } A.IsGoster($"Korna {n}/6", n / 6f); } yield return null; }
        A.IsGoster(null, 0); kv.Bitir(); int k = 3600 + n * 400; O.Para(0, k); O.HavaEkle(2); O.D.enerji = Mathf.Max(5, O.D.enerji - 10); A.Bildir("Konvoy bitti", $"{k:N0} TL kazandın. {(n >= 6 ? "Bütün semt duydu!" : "Biraz daha kornaya basabilirdin.")}");
    }
    Konvoy konvoy;
    static readonly string[] tanidik = { "emre", "halime", "nevzat", "kadir", "elif", "rustem", "tayfun", "bulent", "mujgan", "sercan", "rifat", "cenk", "dilara" };
    void Update()
    {
        if (O.Durumu != OyunDurumu.Oynuyor) return;
        if (O.IcMekan == "ic_kahvehane" && Random.value < Time.deltaTime * .08f) { string k = Random.value < .5f ? "rifat" : "nevzat"; if (O.KisiVar(k)) SesYonetici.I.LafAt("kahve", O.Kisi(k), k, 18); }
        if (O.IcMekan != "") return;
        if (Var && Time.time > yakT && (tanidikT -= Time.deltaTime) < 0) { tanidikT = .4f; bool araba = O.Araba.Iceride; if (araba && O.Araba.Hiz > 4) return; foreach (var k in tanidik) { if (k == "emre" || k == isveren || !O.KisiVar(k)) continue; var t = O.Kisi(k); var p = O.Oyuncu.transform.position; float d = Vector3.Distance(t.transform.position, p); if (d > (araba ? 6 : 7.5f) || Physics.Linecast(t.Kafa.position, p + Vector3.up * 1.5f, Oyun.MaskeEngel)) continue; yakT = Time.time + 16; string eski = t.Simdiki; t.Oynat(t.Oturuyor ? "otur_sasir" : "sasir"); t.Bak(O.Oyuncu.K.Kafa); O.FoyaEkle(9); A.Bildir("Yakalanıyordun!", $"{Veri.Ad(k)} \"Bu adam Orhan'a ne kadar benziyor!\" dedi."); StartCoroutine(Toparla(k, eski)); break; } }
        else if (!Var && !O.Araba.Iceride && O.D.gorev > 4 && Random.value < Time.deltaTime * .05f) { Karakter en = null; string ek = null; float m = 81; foreach (var k in tanidik) { if (!O.KisiVar(k)) continue; var t = O.Kisi(k); float d = (t.transform.position - O.Oyuncu.transform.position).sqrMagnitude; if (d < m) { m = d; en = t; ek = k; } } if (en) { string eski = en.Simdiki; if (SesYonetici.I.LafAt("sokak", en, ek, 22)) { en.Bak(O.Oyuncu.K.Kafa); StartCoroutine(Toparla(ek, eski)); } } }
    }
    IEnumerator Toparla(string k, string anim) { yield return new WaitForSeconds(4); if (O.KisiVar(k) && O.IcMekan == "" && O.Durumu == OyunDurumu.Oynuyor) { O.Kisi(k).Bak(null); O.Kisi(k).Oynat(string.IsNullOrEmpty(anim) ? "idle" : anim); } }

    /// <summary>Gözlük düğmesi. Kalabalıkta etkili; aynı yerde tekrarı işe yaramaz.</summary>
    public void HavaAt()
    {
        if (O.Durumu != OyunDurumu.Oynuyor || Var && Tasi()) return; float g = Time.time - havaT; if (g < 8) { A.Ucus("Biraz bekle, çok olmasın", Renk.Krem); return; } var p = O.Oyuncu.transform.position; bool ayni = g < 120 && Vector3.Distance(p, havaYer) < 18; havaT = Time.time; havaYer = p; O.Oyuncu.Poz("hava_at", 2.6f); SesYonetici.I.Efekt("kilit_bip"); if (Var) { O.FoyaEkle(5); A.Ucus("Bu kıyafetle mi?", Renk.Kirmizi); return; }
        int n = Yayalar.I.Yakinda(p, 12); foreach (var k in tanidik) if (O.KisiVar(k) && O.Kisi(k).gameObject.activeInHierarchy && Vector3.Distance(O.Kisi(k).transform.position, p) < 12) n++; bool ar = Vector3.Distance(O.Araba.transform.position, p) < 9; if (n == 0) { A.Ucus("Etrafta görecek kimse yok", Renk.Krem); return; }
        float h = Mathf.Min(7, 1 + n * 1.3f + (ar ? (O.D.kir < 40 ? 2 : -1) : 0)); if (ayni) { h = .5f; O.FoyaEkle(2); A.Ucus("Buradakiler gördü, başka yere git", Renk.Krem); } O.HavaEkle(Mathf.Round(Mathf.Max(1, h))); if (!ayni) Yayalar.I.KornaDuy(p);
    }
    bool Tasi() => O.Oyuncu.Tasiyor;
}
