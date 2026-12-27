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
        if (Var) { Birak(); A.Bildir("İşi bıraktın", "\"Tanıdığın işi çıkmış\" dersin."); return; }
        A.Liste("Gizli işler", "Kıyafet değişir. Tanıdıkların yanından geçme.", new List<Madde> { new("Turist gezdir", "Arabayla, araban yanında olsun · 90 € civarı", () => Basla(Turist()), O.IcMekan == "", "ikon_araba"), new("Simit sat", "Yaya · 1.500 TL civarı", () => Basla(Simit()), O.IcMekan == "" && O.D.enerji > 15, "ikon_simit"), new("Koli taşı", "Yaya, süreli · koli başı 550 TL", () => Basla(Koli()), O.IcMekan == "" && O.D.enerji > 20, "ikon_canta") });
    }
    void Basla(IEnumerator i) { if (Var) return; Var = true; yakT = Time.time + 15; StartCoroutine(Akis(i)); }
    IEnumerator Akis(IEnumerator i) { O.Oyuncu.KiyafetDegistir("orhan_is"); if (O.Araba.Iceride) O.Oyuncu.K.Oynat("direksiyon", 0); SesYonetici.I.Efekt("dugme"); yield return i; O.D.isSayisi++; Temizle(); O.Kaydet(); }
    public void Birak() { if (!Var) return; StopAllCoroutines(); Temizle(); }
    void Temizle() { Var = false; isveren = null; if (koli) Destroy(koli); O.Oyuncu.Tasiyor = false; O.Oyuncu.KiyafetDegistir("orhan"); if (O.Araba.Iceride) O.Oyuncu.K.Oynat("direksiyon", 0); Etkilesim.I.Cikar("is"); A.IsGoster(null, 0); A.Hedef(null); A.Gorev(null, null); foreach (var k in new[] { "turist_e", "turist_k" }) if (O.KisiVar(k)) O.KisiYerlestir(k); }
    IEnumerator Bekle(Vector3 p, string b, string m, string dugme, float r, bool arabayla, float sure = 0)
    {
        A.Gorev(b, m); A.Hedef(p); tetik = false; Sure = 0; Etkilesim.I.Ekle("is", () => p, r, () => arabayla == O.Araba.Iceride ? dugme : null, () => tetik = true, 7);
        while (!tetik) { if (sure > 0 && O.Durumu == OyunDurumu.Oynuyor) { Sure += Time.deltaTime; A.IsGoster($"{Mathf.Max(0, sure - Sure):0} sn", 1 - Sure / sure); if (Sure > sure) break; } yield return null; } Etkilesim.I.Cikar("is"); A.Hedef(null); A.IsGoster(null, 0);
    }
    float Sure;

    // ---------- Turist ----------
    struct Soru { public string S, A, D, Y1, Y2; } // soru (Almanca), altyazı, tarihen doğru cevap, iki palavra
    static readonly Soru[] sorular = {
        new() { S = "Wie alt ist die rote Schule?", A = "Kırmızı okul kaç yaşında?", D = "Yüz yılı çoktan geçti.", Y1 = "Bilmem ki, biz gelince vardı.", Y2 = "Benim dedem yaptı. Sıvasını." }, new() { S = "Warum so viele Katzen?", A = "Neden bu kadar çok kedi var?", D = "Mahalle bakar. Hepsinin adı var.", Y1 = "Onlar belediyede çalışıyor.", Y2 = "Kiracı onlar. Aidat ödüyorlar." },
        new() { S = "Ist der Tee kostenlos?", A = "Çay bedava mı?", D = "Bazen. Esnaf ikram ederse alın.", Y1 = "İlk çay bedava, kalkmak paralı.", Y2 = "Bedava ama halı almanız lazım." }, new() { S = "Was heißt eigentlich ‚hallederiz‘?", A = "'Hallederiz' tam olarak ne demek?", D = "Bir yolunu buluruz demek.", Y1 = "Daha başlamadık demek.", Y2 = "Termin gibi. Ama saatsiz." },
        new() { S = "Wie weit ist es noch?", A = "Daha ne kadar var?", D = "On dakika, trafik yoksa.", Y1 = "Şurası. Yarım saattir şurası.", Y2 = "İki sigara." }, new() { S = "Woher können Sie so gut Deutsch?", A = "Almancayı nereden bu kadar iyi biliyorsunuz?", D = "Kırk yıl Duisburg'da yaşadım.", Y1 = "Diziden.", Y2 = "Buzdolabının kullanma kılavuzundan." },
        new() { S = "Ist das da drüben schon Asien?", A = "Karşısı Asya mı?", D = "Yok, Haliç'in karşısı. Asya için vapur lazım.", Y1 = "Karşısı kayınvalidem. Gitmeyelim.", Y2 = "Haritada Avrupa, kirada İsviçre." }, new() { S = "Warum hupen alle?", A = "Neden herkes korna çalıyor?", D = "Selam da korna, kızgınlık da korna.", Y1 = "Akü bitmesin diye.", Y2 = "Düğün var. Her gün." } };
    readonly List<int> soruTorba = new();
    IEnumerator Turist()
    {
        var ot = Veri.Nokta("otel_kapi"); O.KisiKoy("turist_e", Oyun.Zemin(ot.P + ot.Q * new Vector3(.6f, 0, .3f)), ot.Q, "el_salla"); O.KisiKoy("turist_k", Oyun.Zemin(ot.P + ot.Q * new Vector3(-.6f, 0, .3f)), ot.Q, "idle"); yield return Bekle(ot.P, "Turist Turu", "Arabayla otelin önüne git", "Turistleri al", 11, true); O.Araba.Dur(); SesYonetici.I.Efekt("kapi_araba"); foreach (var k in new[] { "turist_e", "turist_k" }) O.Kisi(k).gameObject.SetActive(false);
        int kazanc = 45, once = -1; for (int d = 0; d < 2; d++)
        {
            int n; do n = Random.Range(1, 5); while (n == once); once = n; var p = Veri.Nokta("turist_" + n); yield return Bekle(p.P, "Turist Turu", $"{d + 1}. durak. Sarsmadan götür", "Burası işte", 12, true); O.Araba.Dur(); O.DurumAyarla(OyunDurumu.MiniOyun);
            if (soruTorba.Count == 0) for (int i = 0; i < sorular.Length; i++) soruTorba.Insert(Random.Range(0, soruTorba.Count + 1), i); var s = sorular[soruTorba[0]]; soruTorba.RemoveAt(0); int c = -1; SesYonetici.I.Efekt("mesaj"); yield return MiniOyun.I.Soru("Turist", s.S, s.A, new[] { s.D, s.Y1, s.Y2 }, x => c = x); int bah = c == 0 ? 12 : Random.value < .72f ? 24 : 2; kazanc += bah; A.Bildir(bah > 20 ? "Güldüler" : bah > 5 ? "Not aldılar" : "Telefondan baktılar...", $"Bahşiş: {bah} €"); O.Oyuncu.K.Oynat("direksiyon"); O.DurumAyarla(OyunDurumu.Oynuyor);
        }
        O.Para(kazanc, 0); O.D.enerji = Mathf.Max(5, O.D.enerji - 12); O.D.kir = Mathf.Min(100, O.D.kir + 8); A.Bildir("Tur bitti", $"{kazanc} € kazandın. Turistler vapurla dönecekmiş.");
    }
    // ---------- Simit ----------
    IEnumerator Simit() { int top = 0; for (int i = 1; i <= 3; i++) { var p = Veri.Nokta("simit_" + i); yield return Bekle(p.P, "Taze Simit", $"{i}/3 tezgâh yeri", "Tezgâhı aç", 3, false); int k = 0; O.DurumAyarla(OyunDurumu.MiniOyun); yield return MiniOyun.I.ParaUstu("Simit", 30, 4, x => k = x); O.DurumAyarla(OyunDurumu.Oynuyor); top += k; O.Para(0, k); O.D.enerji = Mathf.Max(5, O.D.enerji - 5); } A.Bildir("Simit bitti", $"Toplam {top:N0} TL. Bir tane de sen yedin."); O.D.tok = Mathf.Min(100, O.D.tok + 15); }
    // ---------- Koli ----------
    IEnumerator Koli()
    {
        int n = 0; isveren = "kadir"; for (int i = 0; i < 3; i++)
        {
            var al = Veri.Nokta("bakkal_kapi"); yield return Bekle(al.P, "Koli", $"{i + 1}/3 · Bakkalın önünden al", "Koliyi yüklen", 3, false); O.Oyuncu.Tasiyor = true; KoliTak(); var v = Veri.Nokta("koli_" + Random.Range(1, 7)); float u = Vector3.Distance(al.P, v.P); yield return Bekle(v.P, "Koli", $"{i + 1}/3 · Kapıya bırak, zile bas, kaç", "Koliyi bırak", 3, false, 22 + u * .95f); O.Oyuncu.Tasiyor = false; if (koli) Destroy(koli); if (tetik) { n++; O.Para(0, 550); } else { A.Bildir("Geç kaldın", "\"Şubeye teslim edildi\" yazdılar."); }
            O.D.enerji = Mathf.Max(5, O.D.enerji - 6);
        }
        A.Bildir("Koliler bitti", n == 3 ? "Üçte üç. Bel ayrı, para ayrı." : $"{n} koli teslim.");
    }
    void KoliTak() { var pf = Resources.Load<GameObject>("Esya/koli"); if (!pf) return; koli = Instantiate(pf, O.Oyuncu.transform); koli.transform.localPosition = new Vector3(0, .98f, .5f); foreach (var c in koli.GetComponentsInChildren<Collider>()) Destroy(c); }

    static readonly string[] tanidik = { "emre", "halime", "nevzat", "kadir", "tayfun", "bulent", "mujgan", "sercan", "rifat", "cenk", "dilara" };
    void Update()
    {
        if (O.Durumu != OyunDurumu.Oynuyor) return;
        if (O.IcMekan == "ic_kahvehane" && Random.value < Time.deltaTime * .08f) { string k = Random.value < .5f ? "rifat" : "nevzat"; if (O.KisiVar(k)) SesYonetici.I.LafAt("kahve", O.Kisi(k), k, 18); }
        if (O.IcMekan != "") return;
        if (Var && Time.time > yakT && (tanidikT -= Time.deltaTime) < 0) { tanidikT = .4f; bool araba = O.Araba.Iceride; if (araba && O.Araba.Hiz > 4) return; foreach (var k in tanidik) { if (k == "emre" || k == isveren || !O.KisiVar(k)) continue; var t = O.Kisi(k); var p = O.Oyuncu.transform.position; float d = Vector3.Distance(t.transform.position, p); if (d > (araba ? 6 : 7.5f) || Physics.Linecast(t.Kafa.position, p + Vector3.up * 1.5f, Oyun.MaskeEngel)) continue; yakT = Time.time + 16; t.Oynat("sasir"); t.Bak(O.Oyuncu.K.Kafa); O.FoyaEkle(9); A.Bildir("Yakalanıyordun!", $"{Veri.Ad(k)} \"Orhan'a ne kadar benziyor\" diye baktı."); StartCoroutine(Toparla(k)); break; } }
        else if (!Var && O.D.gorev > 1 && Random.value < Time.deltaTime * .05f) { Karakter en = null; string ek = null; float m = 81; foreach (var k in tanidik) { if (!O.KisiVar(k)) continue; var t = O.Kisi(k); float d = (t.transform.position - O.Oyuncu.transform.position).sqrMagnitude; if (d < m) { m = d; en = t; ek = k; } } if (en) { if (SesYonetici.I.LafAt("sokak", en, ek, 22)) { en.Bak(O.Oyuncu.K.Kafa); StartCoroutine(Toparla(ek)); } } }
    }
    IEnumerator Toparla(string k) { yield return new WaitForSeconds(4); if (O.KisiVar(k) && O.IcMekan == "" && O.Durumu == OyunDurumu.Oynuyor) { O.Kisi(k).Bak(null); O.Kisi(k).Oynat("idle"); } }

    /// <summary>Gözlük düğmesi. Kalabalıkta etkili; aynı yerde tekrarı işe yaramaz.</summary>
    public void HavaAt()
    {
        if (O.Durumu != OyunDurumu.Oynuyor || Var && Tasi()) return; float g = Time.time - havaT; if (g < 8) { A.Ucus("Biraz bekle, abartma", Renk.Krem); return; } var p = O.Oyuncu.transform.position; bool ayni = g < 120 && Vector3.Distance(p, havaYer) < 18; havaT = Time.time; havaYer = p; O.Oyuncu.Poz("hava_at", 2.6f); SesYonetici.I.Efekt("kilit_bip"); if (Var) { O.FoyaEkle(5); A.Ucus("Bu kıyafetle mi?", Renk.Kirmizi); return; }
        int n = Yayalar.I.Yakinda(p, 12); foreach (var k in tanidik) if (O.KisiVar(k) && O.Kisi(k).gameObject.activeInHierarchy && Vector3.Distance(O.Kisi(k).transform.position, p) < 12) n++; bool ar = Vector3.Distance(O.Araba.transform.position, p) < 9; if (n == 0) { A.Ucus("Kimse yok ki görsün", Renk.Krem); return; }
        float h = Mathf.Min(7, 1 + n * 1.3f + (ar ? (O.D.kir < 40 ? 2 : -1) : 0)); if (ayni) { h = .5f; O.FoyaEkle(2); A.Ucus("Burası gördü zaten", Renk.Krem); } O.HavaEkle(Mathf.Round(Mathf.Max(1, h))); if (!ayni) Yayalar.I.KornaDuy(p);
    }
    bool Tasi() => O.Oyuncu.Tasiyor;
}
