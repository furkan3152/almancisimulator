using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UI;

/// <summary>Ekran üstü küçük oyunlar. Her biri sonucu geri çağırmayla verir.</summary>
public class MiniOyun : MonoBehaviour
{
    public static MiniOyun I; static readonly Vector2 O = new(.5f, .5f), OU = new(.5f, 1), OA = new(.5f, 0); RectTransform K => Arayuz.I.Mini; bool Hizli => Oyun.I.Hizli;
    void Awake() => I = this;
    void Ac() { UI.Temizle(K); K.gameObject.SetActive(true); } void Kapa() { UI.Temizle(K); K.gameObject.SetActive(false); }
    static IEnumerator B(float s) { yield return new WaitForSeconds(Oyun.I.Hizli ? .02f : s); }
    Text Baslik(string b, string m) { var r = UI.Kutu("B", K, OU, OU, new Vector2(0, -24), new Vector2(1000, 124)); UI.Boya(r, new Color(.07f, .1f, .22f, .9f)); UI.YazKutu(r, b, 42, Renk.Altin, OU, OU, new Vector2(0, -10), new Vector2(960, 50), TextAnchor.MiddleCenter, true); return UI.YazKutu(r, m, 29, Renk.Krem, OA, OA, new Vector2(0, 12), new Vector2(960, 44)); }
    static void Karistir<T>(IList<T> l) { for (int i = l.Count - 1; i > 0; i--) { int j = UnityEngine.Random.Range(0, i + 1); (l[i], l[j]) = (l[j], l[i]); } }

    // ---------- Hediye ----------
    public IEnumerator Hediye(Action<int> son)
    {
        Ac(); (string h, string ikon, string ipucu, string kim)[] g = { ("Diz kremi", "h_krem", "Yokuş çıkarken dizleri ağrıyor", "halime"), ("Akülü matkap", "h_matkap", "Evdeki rafı üç senedir tamir edecek", "saban"), ("Filtre kahve", "h_kahve", "Çaydan çok kahve sever", "nurten"), ("Parfüm", "h_parfum", "Elif'e güzel kokmak istiyor", "emre"), ("Çamaşır deterjanı", "h_deterjan", "Balkona her gün çamaşır asıyor", "mujgan"), ("Oyuncak araba", "h_araba", "Sekiz yaşında, arabalara bayılıyor", "cocuk_e") };
        string[] kim = { "halime", "saban", "nurten", "emre", "mujgan", "cocuk_e" }; string[] ad = { "Halime Hala", "Şaban Enişte", "Nurten Abla", "Yeğen Emre", "Müjgan Teyze", "Komşunun oğlu" }; var sira = new List<int> { 0, 1, 2, 3, 4, 5 }; Karistir(sira); int dogru = 0; var m = Baslik("Kime ne getirdin?", "Paketi kime vereceksin?"); var kart = UI.Kutu("Kart", K, OU, OU, new Vector2(0, -178), new Vector2(780, 250)); UI.Boya(kart, Renk.Krem); var alan = UI.Dolu("Icerik", kart); int sec = -1; var dug = new Button[6];
        for (int i = 0; i < 6; i++) { int j = i; var r = UI.Kutu(kim[i], K, OA, OA, new Vector2((i % 3 - 1) * 440, 196 - i / 3 * 160), new Vector2(420, 142)); dug[i] = UI.Dugme(r, Renk.Lacivert, () => sec = j); UI.Ikon(r, "yuz_" + kim[i], Color.white, new Vector2(0, .5f), new Vector2(76, 0), 122); var t = UI.Yaz(r, ad[i], 33, Renk.Krem, TextAnchor.MiddleLeft, true); t.rectTransform.offsetMin = new Vector2(150, 0); }
        foreach (int s in sira)
        {
            UI.Temizle(alan); UI.Ikon(alan, g[s].ikon, Color.white, new Vector2(0, .5f), new Vector2(130, 0), 190); UI.YazKutu(alan, g[s].h, 50, Renk.Lacivert, new Vector2(0, 1), new Vector2(0, 1), new Vector2(250, -34), new Vector2(500, 60), TextAnchor.MiddleLeft, true); UI.YazKutu(alan, g[s].ipucu, 33, new Color(.35f, .38f, .5f), new Vector2(0, 0), new Vector2(0, 0), new Vector2(250, 34), new Vector2(500, 100), TextAnchor.MiddleLeft); SesYonetici.I.Efekt("dugme"); sec = Hizli ? s : -1; while (sec < 0) yield return null;
            bool d = kim[sec] == g[s].kim; if (d) dogru++; SesYonetici.I.Efekt(d ? "onay" : "iptal"); m.text = d ? new[] { "\"Tam da lazımdı!\"", "\"Nereden bildin?\"", "\"Zahmet ettin.\" (Etmesen küserdi)" }[UnityEngine.Random.Range(0, 3)] : $"\"Aa... {g[s].h.ToLower(new System.Globalization.CultureInfo("tr-TR"))}. Sağ ol, ne diyeyim.\""; dug[Array.IndexOf(kim, g[s].kim)].interactable = false; yield return B(1.1f);
        }
        m.text = $"{dogru}/6 doğru kişiye gitti"; yield return B(1.4f); Kapa(); son(dogru);
    }
    // ---------- İkram ----------
    public IEnumerator Ikram(Action<int> son)
    {
        Ac(); (string soru, string red)[] l = { ("\"Bir kepçe daha koyayım\"", "Hayır demek için doğru anda bas"), ("\"Dolmayı beğenmedin mi yoksa?\"", "\"Beğendim, ondan yavaş yiyorum\""), ("\"Bu son, bak küçücük\"", "\"Hala o küçük değil, tepsi!\""), ("\"Yoldan geldin sen\"", "\"Yolda da yedim\""), ("\"Baklava da mı yemeyeceksin?\"", "\"Çayla yerim onu, sonra\"") }; int red = 0; var m = Baslik("Bir tabak daha!", "İşaret yeşildeyken bas, yoksa tabak dolar"); var kut = UI.Kutu("Cubuk", K, OA, OA, new Vector2(0, 230), new Vector2(900, 70)); UI.Boya(kut, new Color(.07f, .1f, .22f, .92f), "kutu_kucuk"); var yes = UI.Kutu("Yesil", kut, new Vector2(0, .5f), new Vector2(.5f, .5f), Vector2.zero, new Vector2(170, 58)); UI.Boya(yes, Renk.Yesil, "kutu_kucuk"); var ibre = UI.Kutu("Ibre", kut, new Vector2(0, .5f), O, Vector2.zero, new Vector2(16, 92)); UI.Boya(ibre, Renk.Krem, "kutu_kucuk"); bool bas = false; var d = UI.YaziDugme(K, "", Renk.Altin, Renk.Lacivert, OA, OA, new Vector2(0, 70), new Vector2(760, 116), () => bas = true, 38); var dy = d.GetComponentInChildren<Text>(); var hy = UI.YazKutu(K, "", 46, Color.white, OA, OA, new Vector2(0, 320), new Vector2(1200, 70), TextAnchor.MiddleCenter, true, true);
        for (int i = 0; i < l.Length; i++)
        {
            hy.text = l[i].soru; dy.text = l[i].red; float g = 190 - i * 24, yer = UnityEngine.Random.Range(150f, 750f), hiz = 1.1f + i * .22f, t = 0; yes.sizeDelta = new Vector2(g, 58); yes.anchoredPosition = new Vector2(yer, 0); bas = Hizli; float x = 0; Oyun.I.Kisi("halime").Oynat("el_uzat"); while (!bas && t < 7) { t += Time.deltaTime; x = Mathf.PingPong(t * hiz * 420, 868) + 16; ibre.anchoredPosition = new Vector2(x, 0); yield return null; }
            bool ok = bas && Mathf.Abs(x - yer) < g / 2 + 8; if (Hizli) ok = true; if (ok) { red++; SesYonetici.I.Efekt("onay"); hy.text = "Bu seferlik kurtuldun"; } else { SesYonetici.I.Efekt("tabak"); hy.text = new[] { "Tabak doldu", "İki kepçe geldi", "Yanına pilav da koydu", "\"Afiyet olsun\"" }[i % 4]; Oyun.I.Oyuncu.K.Oynat("otur"); } Oyun.I.Kisi("halime").Oynat("idle"); m.text = $"Reddedilen: {red} / {i + 1}"; yield return B(1.1f);
        }
        Kapa(); son(red);
    }
    // ---------- Pazarlık ----------
    public IEnumerator Pazarlik(string mal, int fiyat, int yerli, Action<int> son)
    {
        Ac(); float sabir = 100; int f = fiyat; var m = Baslik(mal, "Satıcının sabrı bitmeden indir"); var kart = UI.Kutu("Kart", K, O, O, new Vector2(0, 90), new Vector2(720, 250)); UI.Boya(kart, Renk.Krem); var ft = UI.YazKutu(kart, "", 96, Renk.Lacivert, OU, OU, new Vector2(0, -14), new Vector2(700, 120), TextAnchor.MiddleCenter, true); var sk = UI.Kutu("Sabir", kart, OA, OA, new Vector2(0, 34), new Vector2(600, 38)); UI.Boya(sk, new Color(0, 0, 0, .2f), "kutu_kucuk"); var sd = UI.Boya(UI.Dolu("D", sk, 4, 4, 4, 4), Renk.Yesil, "kutu_kucuk"); sd.type = Image.Type.Filled; sd.fillMethod = Image.FillMethod.Horizontal; UI.Yaz(sk, "Sabır", 23, Color.white, TextAnchor.MiddleCenter, true, true); int sec = -1; string[] y = { "\"Son ne olur?\"", "\"Karşı bakkal yarısına veriyor\"", "Gider gibi yap", "Tamam, ver" }; for (int i = 0; i < 4; i++) { int j = i; UI.YaziDugme(K, y[i], i == 3 ? Renk.Altin : Color.white, Renk.Lacivert, OA, OA, new Vector2((i % 2 == 0 ? -1 : 1) * 330, 190 - i / 2 * 126), new Vector2(640, 112), () => sec = j, 35); } bool gitti = false; var kullan = new int[3];
        while (true)
        {
            ft.text = $"{f:N0} TL"; sd.fillAmount = sabir / 100; sd.color = sabir > 50 ? Renk.Yesil : sabir > 25 ? Renk.Altin : Renk.Kirmizi; sec = Hizli ? 3 : -1; while (sec < 0) yield return null; if (sec == 3) break; float tek = 1f / (1 + kullan[sec]++);
            if (sec == 0) { f = Yuv(Mathf.Lerp(f, yerli * .92f, .22f * tek)); sabir -= 14; m.text = tek < 1 ? "\"Dedim ya abi, son bu\"" : "\"Senin hatırına biraz inerim\""; } else if (sec == 1) { bool tut = UnityEngine.Random.value < .6f * tek + .1f; if (tut) f = Yuv(Mathf.Lerp(f, yerli * .9f, .42f)); sabir -= tut ? 20 : 38; m.text = tut ? "\"O tartıda hile yapıyor ama hadi\"" : "\"Karşıda bakkal yok ki abi\""; } else { bool cag = UnityEngine.Random.value < (sabir > 45 ? .75f : .35f) * tek + .05f; if (cag) { f = Yuv(Mathf.Lerp(f, yerli * .88f, .6f)); sabir -= 18; m.text = "\"Dur dur, gel. Gel ya.\""; } else { m.text = "Çağırmadı. Geri dönmek de ayıp."; gitti = true; } }
            SesYonetici.I.Efekt(gitti ? "kayip" : "para", .5f); if (gitti) break; if (sabir <= 0) { m.text = "\"Satmıyorum abi, teyzeye vereceğim\""; gitti = true; sd.fillAmount = 0; break; } yield return B(.35f);
        }
        ft.text = gitti ? "Olmadı" : $"{f:N0} TL"; yield return B(1.4f); Kapa(); son(gitti ? -1 : f);
    }
    static int Yuv(float f) => Mathf.RoundToInt(f / 5) * 5;
    // ---------- Zar ----------
    public static string ZarAdi(int a, int b) { int x = Mathf.Max(a, b), y = Mathf.Min(a, b); if (x == y) return new[] { "", "Hepyek", "Dubara", "Düse", "Dörtcihar", "Dübeş", "Düşeş" }[x]; if (x == 6 && y == 5) return "Şeşbeş"; string[] k = { "", "yek", "dü", "se", "cihar", "penç", "şeş" }; var oz = (x, y) switch { (2, 1) => "İki bir", (3, 1) => "Seyek", (3, 2) => "Seba-i dü", (4, 1) => "Cihar-ı yek", (4, 2) => "Cihar-ı dü", (4, 3) => "Cihar-ı se", _ => null }; if (oz != null) return oz; string s = x == 5 ? "penc" : k[x]; return char.ToUpper(s[0], new System.Globalization.CultureInfo("tr-TR")) + s[1..] + "-i " + k[y]; }
    public IEnumerator Zar(Action<bool> son, string rakip = "nevzat")
    {
        string rAd = rakip == "nevzat" ? "Nevzat amca" : "Rüstem";
        Ac(); int ben = 0, o = 0; var m = Baslik("İki alan kazanır", "Büyük atan alır. Çift gelirse yedi puan fazla."); var sk = UI.YazKutu(K, "", 60, Color.white, O, O, new Vector2(0, 250), new Vector2(1200, 80), TextAnchor.MiddleCenter, true, true); var z = new Image[4]; for (int i = 0; i < 4; i++) { var r = UI.Kutu("Zar", K, O, O, new Vector2((i < 2 ? -420 : 420) + (i % 2 == 0 ? -82 : 82), 70), new Vector2(148, 148)); z[i] = UI.Boya(r, Color.white, "zar_1"); z[i].gameObject.SetActive(false); } var a1 = UI.YazKutu(K, "", 44, Renk.Altin, O, O, new Vector2(-420, -60), new Vector2(500, 60), TextAnchor.MiddleCenter, true, true); var a2 = UI.YazKutu(K, "", 44, Renk.Altin, O, O, new Vector2(420, -60), new Vector2(500, 60), TextAnchor.MiddleCenter, true, true); UI.YazKutu(K, "Sen", 36, Renk.Krem, O, O, new Vector2(-420, 175), new Vector2(300, 44), TextAnchor.MiddleCenter, true, true); UI.YazKutu(K, rAd, 36, Renk.Krem, O, O, new Vector2(420, 175), new Vector2(300, 44), TextAnchor.MiddleCenter, true, true);
        bool bas = false; var br = UI.Kutu("Salla", K, OA, OA, new Vector2(0, 60), new Vector2(480, 130)); UI.Boya(br, Renk.Altin, "kutu", true); UI.Yaz(br, "Basılı tut: salla", 38, Renk.Lacivert, TextAnchor.MiddleCenter, true); br.gameObject.AddComponent<BasiliTut>().Degisti = v => bas = v; sk.text = "0 – 0"; System.Random r2 = Oyun.I.Rast;
        while (ben < 2 && o < 2)
        {
            while (!bas && !Hizli) yield return null; float t = 0, s = 0; z[0].gameObject.SetActive(true); z[1].gameObject.SetActive(true); while (bas || t < .4f) { t += Time.deltaTime; s -= Time.deltaTime; if (s < 0) { s = .09f; for (int i = 0; i < 2; i++) { z[i].sprite = UI.Resim("zar_" + r2.Next(1, 7)); z[i].rectTransform.localRotation = Quaternion.Euler(0, 0, r2.Next(-30, 30)); } SesYonetici.I.Efekt("zar", .25f, 1.2f); } if (Hizli && t > .02f) break; yield return null; } bas = false;
            int a = r2.Next(1, 7), b = r2.Next(1, 7); Koy(z[0], a); Koy(z[1], b); a1.text = ZarAdi(a, b); SesYonetici.I.Efekt("zar"); yield return B(.9f); int c = r2.Next(1, 7), d = r2.Next(1, 7); Oyun.I.Kisi(rakip).Oynat("zar_at"); yield return B(.6f); z[2].gameObject.SetActive(true); z[3].gameObject.SetActive(true); Koy(z[2], c); Koy(z[3], d); a2.text = ZarAdi(c, d); SesYonetici.I.Efekt("zar"); int pb = a + b + (a == b ? 7 : 0), po = c + d + (c == d ? 7 : 0); if (pb > po) { ben++; m.text = "\"Zar tuttun sen!\""; } else if (po > pb) { o++; m.text = "\"Almanya'da tavla yok galiba!\""; } else m.text = "Berabere. Yeniden."; sk.text = $"{ben} – {o}"; SesYonetici.I.Efekt(pb > po ? "onay" : "tavla_pul"); yield return B(1.5f); Oyun.I.Kisi(rakip).Oynat("otur");
        }
        m.text = ben > o ? $"Kazandın! Çaylar {rAd}'{(rakip == "nevzat" ? "dan" : "den")}." : "Kaybettin. Çaylar senden."; SesYonetici.I.Efekt(ben > o ? "kazanc" : "kayip"); yield return B(1.8f); Kapa(); son(ben > o);
        static void Koy(Image i, int n) { i.sprite = UI.Resim("zar_" + n); i.rectTransform.localRotation = Quaternion.Euler(0, 0, UnityEngine.Random.Range(-12, 12)); }
    }
    // ---------- Tuzlu kahve ----------
    /// <summary>Basılı tutunca içer, yüz ekşir; herkes bakarken içersen daha çok ekşir. Sonuç 0-1.</summary>
    public IEnumerator Tuzlu(Action<float> son)
    {
        Ac(); var m = Baslik("Tuzlu kahve", "Basılı tut: iç. Yüzün ekşimeden bitir!"); RectTransform Cub(string ad, float y, Color c, out Image d) { var r = UI.Kutu(ad, K, OA, OA, new Vector2(0, y), new Vector2(820, 62)); UI.Boya(r, new Color(.07f, .1f, .22f, .92f), "kutu_kucuk"); d = UI.Boya(UI.Dolu("D", r, 5, 5, 5, 5), c, "kutu_kucuk"); d.type = Image.Type.Filled; d.fillMethod = Image.FillMethod.Horizontal; UI.Yaz(r, ad, 30, Color.white, TextAnchor.MiddleCenter, true, true); return r; }
        Cub("Fincan", 330, new Color(.5f, .32f, .2f), out var fd); Cub("Yüzün ekşiyor", 252, Renk.Kirmizi, out var yd); var uy = UI.YazKutu(K, "", 50, Renk.Altin, O, O, new Vector2(0, 150), new Vector2(1300, 70), TextAnchor.MiddleCenter, true, true); bool bas = false; var br = UI.Kutu("Ic", K, OA, OA, new Vector2(0, 70), new Vector2(560, 140)); UI.Boya(br, Renk.Altin, "kutu", true); UI.Yaz(br, "Basılı tut: iç", 42, Renk.Lacivert, TextAnchor.MiddleCenter, true); br.gameObject.AddComponent<BasiliTut>().Degisti = v => bas = v;
        float kal = 100, yuz = 0, t = 0, bakT = 3; bool bak = false; int oks = 0; var k = Oyun.I.Oyuncu.K; string[] kim = { "Kadir sana bakıyor!", "Rüstem sana bakıyor!", "Herkes sana bakıyor!", "Halan sana bakıyor!" }; bool once = false;
        while (kal > 0 && !Hizli)
        {
            float dt = Time.deltaTime; t += dt; bool ic = bas || Input.GetKey(KeyCode.Space); if ((bakT -= dt) < 0) { bak = !bak; bakT = bak ? UnityEngine.Random.Range(1.3f, 2f) : UnityEngine.Random.Range(1.8f, 3.4f); uy.text = bak ? kim[UnityEngine.Random.Range(0, 4)] + " Bırak, gülümse." : ""; if (bak) SesYonetici.I.Efekt("tik"); }
            if (ic) { kal -= 13 * dt; yuz += (bak ? 95 : 34) * dt; } else yuz = Mathf.Max(0, yuz - 40 * dt); if (ic != once) { once = ic; k.Oynat(ic ? "otur_tuzlu" : bak ? "otur_gul" : "otur_dinle"); }
            if (yuz >= 100) { oks++; yuz = 35; kal = Mathf.Min(100, kal + 8); bas = false; m.text = new[] { "Öksürdün! \"Boğazıma kaçtı\" dedin.", "Yine öksürdün. Elif gülmemek için dışarı bakıyor.", "Gözünden yaş geldi. \"Duygulandım\" dedin." }[Mathf.Min(2, oks - 1)]; SesYonetici.I.Efekt("iptal"); k.Oynat("otur_sasir"); once = false; }
            fd.fillAmount = kal / 100; yd.fillAmount = yuz / 100; yield return null;
        }
        uy.text = oks == 0 ? "Hiç belli etmedin!" : oks < 3 ? "Bitti. Biraz belli oldu." : "Bitti. Herkes anladı."; SesYonetici.I.Efekt(oks < 2 ? "kazanc" : "kayip"); k.Oynat("otur_dinle"); yield return B(1.8f); Kapa(); son(Mathf.Clamp01(1 - oks * .3f));
    }
    // ---------- Halay ----------
    public IEnumerator Halay(Action<float> son)
    {
        Ac(); var v = Veri.Halay(); var m = Baslik("Halay!", "Halka çembere değince bas. Sol ayak, sağ ayak."); SesYonetici.I.Muzik("halay", .05f); yield return null; float t0 = Time.time; const float Once = 1.1f; int n = 0, iyi = 0, seri = 0, top = 0; bool sol = false, sag = false; var hal = new List<(RectTransform r, float t, bool sag)>(); var hed = new RectTransform[2]; for (int i = 0; i < 2; i++) { int j = i; var r = UI.Kutu("Hedef", K, new Vector2(i == 0 ? .16f : .84f, .3f), O, Vector2.zero, new Vector2(230, 230)); UI.Dugme(r, i == 0 ? Renk.Mavi : Renk.Kirmizi, null, "daire", "yok"); r.GetComponent<Button>().onClick.RemoveAllListeners(); r.gameObject.AddComponent<BasiliTut>().Degisti = d => { if (d) { if (j == 0) sol = true; else sag = true; } }; UI.Yaz(r, i == 0 ? "SOL" : "SAĞ", 50, Color.white, TextAnchor.MiddleCenter, true); hed[i] = r; }
        var st = UI.YazKutu(K, "", 66, Renk.Altin, O, O, new Vector2(0, 160), new Vector2(900, 90), TextAnchor.MiddleCenter, true, true); float sure = Hizli ? .1f : Mathf.Min(38, v.sure - 1); var vur = new List<float>(); float son_ = -1; foreach (var b in v.vuruslar) if (b > 1.6f && b < sure - .3f && b - son_ > .45f) { vur.Add(b); son_ = b; } top = Mathf.Max(1, vur.Count); float Z() { float z = SesYonetici.I.MuzikZamani; return z > .02f ? z : Time.time - t0; }
        float z0 = Time.time; while (Time.time - z0 < sure)
        {
            float z = Z(); while (n < vur.Count && vur[n] - z < Once) { bool sg = n % 4 >= 2; var r = UI.Kutu("Halka", hed[sg ? 1 : 0], O, O, Vector2.zero, new Vector2(230, 230)); UI.Boya(r, Color.white, "halka"); hal.Add((r, vur[n], sg)); n++; }
            if (Input.GetKeyDown(KeyCode.LeftArrow)) sol = true; if (Input.GetKeyDown(KeyCode.RightArrow)) sag = true; foreach (bool sg in new[] { false, true }) { if (!(sg ? sag : sol)) continue; int en = -1; for (int i = 0; i < hal.Count; i++) if (hal[i].sag == sg && Mathf.Abs(hal[i].t - z) < .2f) { en = i; break; } if (en >= 0) { float f = Mathf.Abs(hal[en].t - z); iyi++; seri++; st.text = f < .08f ? (seri > 7 ? "Hadi hop hop!" : "Tam!") : "Olur"; Destroy(hal[en].r.gameObject); hal.RemoveAt(en); SesYonetici.I.Efekt("tavla_pul", .4f); } else { seri = 0; st.text = "Eniştenin ayağı!"; iyi = Mathf.Max(0, iyi - 1); } } sol = sag = false;
            for (int i = hal.Count - 1; i >= 0; i--) { float k = hal[i].t - z; if (k < -.2f) { Destroy(hal[i].r.gameObject); hal.RemoveAt(i); seri = 0; st.text = "Kaçtı"; continue; } float s = 1 + Mathf.Max(0, k) / Once * 1.5f; hal[i].r.localScale = new Vector3(s, s, 1); } m.text = $"Tutan adım: {iyi}/{top}   Seri: {seri}"; yield return null;
        }
        float p = Hizli ? .8f : (float)iyi / top; st.text = p > .8f ? "Halay başı sensin" : p > .5f ? "Tabak kurtuldu" : "Mendili bari düşürme"; yield return B(2); Kapa(); SesYonetici.I.Muzik("mahalle"); son(p);
    }
    // ---------- Soru ----------
    public IEnumerator Soru(string kim, string m, string alt, string[] c, Action<int> son)
    {
        Ac(); var r = UI.Kutu("Soru", K, OU, OU, new Vector2(0, -90), new Vector2(1060, 210)); UI.Boya(r, Renk.Krem); UI.YazKutu(r, kim, 28, Renk.Kirmizi, OU, OU, new Vector2(0, -14), new Vector2(900, 36), TextAnchor.MiddleCenter, true); UI.YazKutu(r, m, 46, Renk.Lacivert, O, O, new Vector2(0, 6), new Vector2(980, 60), TextAnchor.MiddleCenter, true); UI.YazKutu(r, alt, 31, new Color(.35f, .38f, .5f), OA, OA, new Vector2(0, 18), new Vector2(980, 44)); var s = new List<int>(); for (int i = 0; i < c.Length; i++) s.Add(i); Karistir(s); int sec = Hizli ? 0 : -1; for (int i = 0; i < s.Count; i++) { int j = s[i]; UI.YaziDugme(K, c[j], Color.white, Renk.Lacivert, OA, OA, new Vector2(0, 330 - i * 124), new Vector2(900, 110), () => sec = j, 36); } while (sec < 0) yield return null; Kapa(); son(sec);
    }
    // ---------- Para üstü ----------
    static readonly string[] musteri = { "Teyze", "Öğrenci", "Takım elbiseli", "Taksici", "Çocuk", "Aceleci abla", "Balıkçı", "Memur" };
    public IEnumerator ParaUstu(string mal, int fiyat, int kisi, Action<int> son)
    {
        Ac(); int kasa = 0, yanlis = 0; var m = Baslik($"{mal} · tanesi {fiyat} TL", "Para üstünü doğru ver"); var kart = UI.Kutu("Kart", K, O, O, new Vector2(0, 130), new Vector2(900, 240)); UI.Boya(kart, Renk.Krem); var ic = UI.Dolu("Ic", kart); var sb = UI.Kutu("Sure", K, O, O, new Vector2(0, -20), new Vector2(900, 26)); UI.Boya(sb, new Color(0, 0, 0, .4f), "kutu_kucuk"); var sd = UI.Boya(UI.Dolu("D", sb, 3, 3, 3, 3), Renk.Altin, "kutu_kucuk"); sd.type = Image.Type.Filled; sd.fillMethod = Image.FillMethod.Horizontal; var dg = UI.Dolu("Dugmeler", K); int[] kupur = { 50, 100, 200, 500, 1000, 2000 };
        for (int k = 0; k < kisi; k++)
        {
            int ad = UnityEngine.Random.Range(1, 5), tut = ad * fiyat, ver = 0; foreach (int q in kupur) if (q >= tut) { ver = q; break; } if (ver == tut) ver = tut + 50; int us = ver - tut; UI.Temizle(ic); UI.YazKutu(ic, $"{musteri[UnityEngine.Random.Range(0, musteri.Length)]}: \"{ad} tane\"", 46, Renk.Lacivert, OU, OU, new Vector2(0, -30), new Vector2(860, 60), TextAnchor.MiddleCenter, true); UI.YazKutu(ic, $"{ver} TL uzattı", 56, new Color(.12f, .5f, .28f), OA, OA, new Vector2(0, 40), new Vector2(860, 80), TextAnchor.MiddleCenter, true);
            var se = new HashSet<int> { us }; int gv = 0; while (se.Count < 3 && gv++ < 50) { int y = us + new[] { -30, -20, -10, 10, 20, 30, fiyat, -fiyat }[UnityEngine.Random.Range(0, 8)]; if (y >= 0) se.Add(y); } var sl = new List<int>(se); Karistir(sl); UI.Temizle(dg); int sec = Hizli ? us : -1; for (int i = 0; i < sl.Count; i++) { int j = sl[i]; UI.YaziDugme(dg, $"{j} TL", Color.white, Renk.Lacivert, OA, OA, new Vector2((i - 1) * 340, 150), new Vector2(320, 140), () => sec = j, 50); } float sure = 9 - k * .5f, t = 0; while (sec < 0 && t < sure) { t += Time.deltaTime; sd.fillAmount = 1 - t / sure; yield return null; }
            UI.Temizle(dg); if (sec == us) { kasa += tut; m.text = $"\"Bereket versin\" · kasa {kasa:N0} TL"; SesYonetici.I.Efekt("kasa", .7f); } else { yanlis++; if (sec > us) { kasa += tut - (sec - us); m.text = "Fazla verdin. Hiç sesini çıkarmadı."; } else m.text = sec < 0 ? "Bekletme, gitti" : "\"Eksik bu abi!\" Almadan gitti."; SesYonetici.I.Efekt("iptal"); } yield return B(.9f);
        }
        if (yanlis == 0) { int b = Mathf.RoundToInt(kasa * .25f); kasa += b; m.text = $"Hiç şaşmadın: +{b} TL bahşiş"; SesYonetici.I.Efekt("kazanc"); yield return B(1.4f); } Kapa(); son(kasa);
    }
}
