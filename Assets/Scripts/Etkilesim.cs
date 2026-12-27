using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>Yakındaki en uygun etkileşimi bulur, düğmeyi gösterir.</summary>
public class Etkilesim : MonoBehaviour
{
    public static Etkilesim I; class Nokta { public Func<Vector3> P; public float R; public Func<string> Yazi; public Action Is; public int Onc; public string Ad; }
    readonly List<Nokta> hepsi = new(); Nokta secili; float t;
    void Awake() => I = this;
    public void Ekle(string ad, Func<Vector3> p, float r, Func<string> yazi, Action is_, int onc = 0) { Cikar(ad); hepsi.Add(new Nokta { Ad = ad, P = p, R = r, Yazi = yazi, Is = is_, Onc = onc }); }
    public void Cikar(string ad) { hepsi.RemoveAll(x => x.Ad == ad); if (secili != null && secili.Ad == ad) { secili = null; Arayuz.I.EtkilesimGoster(null); } }
    void Start()
    {
        var o = Oyun.I;
        Ekle("araba", () => o.Araba.transform.position, 3.1f, () => Dis && !o.Araba.Iceride && !o.Oyuncu.Tasiyor ? "Arabaya bin" : null, () => o.Oyuncu.Bin(), 1);
        Yer("hala_kapi", "Halamın evi", Esnaf.Hala); Yer("kahvehane_kapi", "Kıraathaneye gir", Esnaf.KahveGir); Yer("bakkal_kapi", "Bakkal Kadir", Esnaf.Bakkal); Yer("doviz_kapi", "Döviz bürosu", Esnaf.Doviz); Yer("berber_kapi", "Berber Sercan", Esnaf.Berber); Yer("lokanta_kapi", "Lokanta", Esnaf.Lokanta); Yer("kuyumcu_kapi", "Kuyumcu", Esnaf.Kuyumcu);
        Yer("emlakci_kapi", "Emlakçı Tayfun", Esnaf.Emlakci); Yer("taksi_duragi", "Taksici Bülent", Esnaf.Taksi, 3.2f); Yer("cay_bahcesi", "Çay bahçesi", Esnaf.CayBahcesi, 3.4f); Yer("oto_yikama", "Araba yıkat", Esnaf.Yikama, 7); Yer("iskele", "Vapuru izle", Esnaf.Iskele, 3.4f); Yer("bufe_yeri", "Duisburg Tost", Esnaf.Bufe, 3, () => o.D.bufeSeviye > 0);
        foreach (var id in new[] { "nevzat", "mujgan", "emre", "dilara", "cenk", "elif", "rustem" }) { var k = id; Ekle("kisi_" + k, () => o.KisiVar(k) ? o.Kisi(k).transform.position + (k == "mujgan" ? Vector3.down * 3.2f : Vector3.zero) : Vector3.down * 999, k == "mujgan" ? 6.5f : 2.6f, () => Dis && !Isler.I.Var && o.D.gorev > 5 && o.KisiVar(k) && o.Kisi(k).gameObject.activeInHierarchy ? Veri.Ad(k) : null, () => { if (k == "cenk") Esnaf.CenkMenu(); else Esnaf.Sohbet(k); }); }
        foreach (var v in Esnaf.Ovgu) { var ov = v; if (!Veri.NoktaVar(ov.nokta)) continue; var op = Veri.Nokta(ov.nokta).P; Ekle(ov.id, () => op, ov.r, () => Dis && !Isler.I.Var && !o.Araba.Iceride && o.D.gorev > 5 && !o.D.Var(ov.id) ? ov.yazi : null, () => Esnaf.Ov(ov), 3); }
        Ekle("ic_cikis", () => o.IcMekan != "" ? o.MekanP(o.IcMekan, "giris") : Vector3.down * 999, 1.5f, () => o.IcMekan != "" && !Hikaye.I.IcKilit ? "Dışarı çık" : null, () => StartCoroutine(o.Gecis(o.MekandanCik)));
        Ekle("ic_tavla", () => o.IcMekan == "ic_kahvehane" ? o.MekanP("ic_kahvehane", "npc_1") : Vector3.down * 999, 2.4f, () => o.IcMekan == "ic_kahvehane" && !Hikaye.I.IcKilit ? "Masaya otur" : null, Esnaf.KahveMasa);
        Ekle("ic_rifat", () => o.IcMekan == "ic_kahvehane" ? o.MekanP("ic_kahvehane", "rifat") : Vector3.down * 999, 2.6f, () => o.IcMekan == "ic_kahvehane" && !Hikaye.I.IcKilit ? "Rıfat'a seslen" : null, Esnaf.RifatMenu);
    }
    bool Dis => Oyun.I.IcMekan == "";
    void Yer(string n, string yazi, Action is_, float r = 2.4f, Func<bool> kosul = null) { if (!Veri.NoktaVar(n)) return; var p = Veri.Nokta(n).P; Ekle(n, () => p, r, () => Dis && !Isler.I.Var && Oyun.I.D.gorev > 5 && (kosul == null || kosul()) ? yazi : null, is_); }
    void Update()
    {
        var o = Oyun.I; if (o.Durumu != OyunDurumu.Oynuyor) { if (secili != null) { secili = null; Arayuz.I.EtkilesimGoster(null); } return; }
        if (secili != null && Girdi.EtkilesimAl()) { var s = secili; secili = null; Arayuz.I.EtkilesimGoster(null); SesYonetici.I.Efekt("onay", .6f); s.Is(); return; }
        t -= Time.deltaTime; if (t > 0) return; t = .1f; Girdi.EtkilesimAl(); var p = o.Oyuncu.transform.position; Nokta en = null; float iyi = float.MaxValue; string y = null;
        bool ar = o.Araba.Iceride;
        foreach (var n in hepsi) { if (ar && n.Onc < 5 && n.Ad != "oto_yikama") continue; if (ar && Mathf.Abs(o.Araba.Hiz) > 1.5f) continue; var q = n.P(); float d = Vector2.Distance(new Vector2(q.x, q.z), new Vector2(p.x, p.z)); if (d > n.R || Mathf.Abs(q.y - p.y) > 3.5f) continue; var m = n.Yazi(); if (string.IsNullOrEmpty(m)) continue; float puan = d / n.R - n.Onc; if (puan < iyi) { iyi = puan; en = n; y = m; } }
        if (en != secili) { secili = en; Arayuz.I.EtkilesimGoster(y); } else if (en != null) Arayuz.I.EtkilesimGoster(y); // aynı noktanın yazısı değişebilir
    }
    /// <summary>Otomatik deneme için: seçiliyi çalıştırır.</summary>
    public string Bilgi => secili == null ? "seçili yok" : "seçili " + secili.Ad;
    public bool Calistir() { if (secili == null || secili.Onc < 5) return false; Girdi.EtkilesimBas(); return true; }
}
