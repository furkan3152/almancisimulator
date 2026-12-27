using System.Collections;
using System.Collections.Generic;
using UnityEngine;

/// <summary>Sohbet akışı: sıra sıra konuşma, kamera açısı, seçim ve sonuçları.</summary>
public class SohbetYonetici : MonoBehaviour
{
    public static SohbetYonetici I; public string SonGit; public string SonBayrak; public bool Surer { get; private set; }
    void Awake() => I = this;
    public void Kes() { StopAllCoroutines(); Surer = false; Arayuz.I.SohbetModu(false); SesYonetici.I.Sus(); }
    static readonly HashSet<string> telefonda = new() { "melisa", "krueger" };

    /// <param name="durumDonus">Bitince oyuna dönülsün mü; sahne ardışıksa false.</param>
    public IEnumerator Oynat(string id, bool durumDonus = true, bool telefon = false)
    {
        var s = Veri.Sohbet(id); if (s == null) { Debug.LogError("Sohbet yok: " + id); yield break; }
        while (Surer) yield return null; Surer = true; SonGit = SonBayrak = null; var o = Oyun.I; o.DurumAyarla(OyunDurumu.Sohbet); Arayuz.I.SohbetModu(true);
        var et = new Dictionary<string, int>(); for (int j = 0; j < s.adimlar.Length; j++) if (!string.IsNullOrEmpty(s.adimlar[j].etiket)) et[s.adimlar[j].etiket] = j;
        var hazir = new HashSet<string>(); Karakter onceki = null; string oncekiKim = null; var eskiAnim = new Dictionary<Karakter, string>(); bool tel = telefon; foreach (var a in s.adimlar) if (a.k != null && telefonda.Contains(a.k)) tel = true;
        if (o.Araba.Iceride == false) o.Oyuncu.K.Oynat(tel ? "telefon" : o.Oyuncu.K.Simdiki is "otur" or "otur_cay" ? "otur" : "idle");
        int i = 0, guv = 0;
        while (i < s.adimlar.Length && guv++ < 400)
        {
            var a = s.adimlar[i];
            if (!string.IsNullOrEmpty(a.m))
            {
                bool uzaktan = telefonda.Contains(a.k) || telefon && a.k != "orhan"; Karakter k = uzaktan ? null : o.Kisi(a.k); Karakter dinleyen = k == null || k == o.Oyuncu.K ? (tel ? null : onceki && onceki != o.Oyuncu.K ? onceki : EnYakin(s, a.k)) : (onceki && onceki != k ? onceki : o.Oyuncu.K);
                if (k && k != o.Oyuncu.K && hazir.Add(a.k)) { AraAc(k); bool balkon = a.k == "mujgan" && o.IcMekan == "" && k.gameObject.activeInHierarchy; if (!balkon && Vector3.Distance(k.transform.position, o.Oyuncu.transform.position) > 9 || !k.gameObject.activeInHierarchy) Yanastir(k, hazir.Count); if (!eskiAnim.ContainsKey(k)) eskiAnim[k] = k.Simdiki; }
                if (a.k != oncekiKim) { if (!(o.Araba.Iceride && Mathf.Abs(o.Araba.Hiz) > 1)) KameraKur(k, dinleyen, onceki == null); if (k && dinleyen) { Don(k, dinleyen.transform.position); k.Bak(dinleyen.Kafa); dinleyen.Bak(k.Kafa); } }
                if (onceki && onceki != k && !Direksiyonda(onceki)) onceki.Oynat(Dinle(onceki, tel)); if (k && !(k == o.Oyuncu.K && o.Araba.Iceride)) { bool oturan = Oturuyor(k); k.Oynat(tel && k == o.Oyuncu.K ? "telefon" : oturan ? (a.anim == "otur_cay" ? "otur_cay" : "otur") : string.IsNullOrEmpty(a.anim) ? "konus1" : a.anim); }
                Arayuz.I.KonusmaGoster(Veri.Ad(a.k), a.m, a.alt); float sure = SesYonetici.I.Soyle(a.ses, k, a.m, uzaktan) + .18f; if (o.Hizli) sure = .05f; for (float t = 0; t < sure; t += Time.deltaTime) { yield return null; if (Arayuz.I.AtlaAl() && t > .15f) break; } SesYonetici.I.Sus(); if (k) { onceki = k; } oncekiKim = a.k;
            }
            if (a.secim != null && a.secim.Length > 0)
            {
                if (onceki && onceki != o.Oyuncu.K) onceki.Oynat(Dinle(onceki, tel)); int sec = -1; Arayuz.I.Secim(a.secim, x => sec = x); if (o.Hizli) sec = Random.Range(0, a.secim.Length); while (sec < 0) { yield return null; } if (o.Hizli) Arayuz.I.Secim(new Secenek[0], null);
                var c = a.secim[sec]; SonGit = c.git; if (!string.IsNullOrEmpty(c.bayrak)) { SonBayrak = c.bayrak; o.D.Isaretle(c.bayrak); } if (c.hava != 0) o.HavaEkle(c.hava); if (c.foya != 0) o.FoyaEkle(c.foya); o.Para(c.euro, c.tl); Arayuz.I.AtlaAl(); if (!Git(c.git, et, ref i)) i++; continue;
            }
            if (a.son) break; if (!string.IsNullOrEmpty(a.git)) { if (!Git(a.git, et, ref i)) i++; } else i++;
        }
        foreach (var e in eskiAnim) if (e.Key) { e.Key.Bak(null); e.Key.Oynat(string.IsNullOrEmpty(e.Value) ? "idle" : e.Value); } o.Oyuncu.K.Bak(null); if (o.Araba.Iceride) o.Oyuncu.K.Oynat("direksiyon"); else if (!Oturuyor(o.Oyuncu.K)) o.Oyuncu.K.Oynat("idle");
        Arayuz.I.SohbetModu(false); o.Kam.CekimBitir(); Surer = false; if (durumDonus) o.DurumAyarla(OyunDurumu.Oynuyor); else o.DurumAyarla(OyunDurumu.Sahne);
    }
    static bool Direksiyonda(Karakter k) => k == Oyun.I.Oyuncu.K && Oyun.I.Araba.Iceride;
    static bool Oturuyor(Karakter k) => k.Simdiki is "otur" or "otur_cay"; static string Dinle(Karakter k, bool tel) => Oturuyor(k) ? "otur" : tel && k == Oyun.I.Oyuncu.K ? "telefon" : "idle";
    static bool Git(string e, Dictionary<string, int> et, ref int i) { if (string.IsNullOrEmpty(e)) return false; if (et.TryGetValue(e, out int j)) { i = j; return true; } Debug.LogError("Etiket yok: " + e); return false; }
    Karakter EnYakin(SohbetVeri s, string k) { foreach (var a in s.adimlar) if (!string.IsNullOrEmpty(a.k) && a.k != k && a.k != "orhan" && !telefonda.Contains(a.k)) return Oyun.I.KisiVar(a.k) ? Oyun.I.Kisi(a.k) : null; return null; }
    void Yanastir(Karakter k, int n)
    {
        var o = Oyun.I.Oyuncu.transform; float a = n * 38 * (n % 2 == 0 ? 1 : -1); var p = o.position + Quaternion.Euler(0, a, 0) * o.forward * 1.9f; k.gameObject.SetActive(true); p = Oyun.Zemin(p); k.transform.SetPositionAndRotation(p, Quaternion.LookRotation(Duz(o.position - p)));
    }
    static Vector3 Duz(Vector3 v) { v.y = 0; return v.sqrMagnitude < .001f ? Vector3.forward : v; }
    void Don(Karakter k, Vector3 p) { if (Oturuyor(k) || k.Kim == "mujgan" || Oyun.I.Araba.Iceride) return; var t = k == Oyun.I.Oyuncu.K ? Oyun.I.Oyuncu.transform : k.transform; StartCoroutine(Donus(t, Quaternion.LookRotation(Duz(p - t.position)))); }
    IEnumerator Donus(Transform t, Quaternion h) { for (float a = 0; a < .3f && t; a += Time.deltaTime) { t.rotation = Quaternion.Slerp(t.rotation, h, a / .3f); yield return null; } }
    /// <summary>Oyuncu konuştuğu kişinin dibindeyse bir adım geri alınır; omuz üstü çekimde üst üste binmesinler.</summary>
    static void AraAc(Karakter k)
    {
        var o = Oyun.I; if (o.Araba.Iceride || o.IcMekan != "" || !k.gameObject.activeInHierarchy) return; var f = o.Oyuncu.transform.position - k.transform.position; f.y = 0; if (f.magnitude > 1.05f) return;
        var y0 = f.magnitude > .15f ? f.normalized : k.transform.forward;
        foreach (var a in new[] { 0, 45, -45, 90, -90, 180 }) { var y = Quaternion.Euler(0, a, 0) * y0; var p = Oyun.Zemin(k.transform.position + y * 1.3f); if (Mathf.Abs(p.y - k.transform.position.y) > .5f || Physics.CheckCapsule(p + Vector3.up * .5f, p + Vector3.up * 1.5f, .28f, Kamera.MaskeCekim)) continue; o.Oyuncu.Isinla(p, Quaternion.LookRotation(-y)); return; }
    }
    void KameraKur(Karakter k, Karakter d, bool ilk)
    {
        var o = Oyun.I; var kon = k ? k : o.Oyuncu.K; var kp = kon.Kafa.position; if (kon.Kim == "mujgan") { o.Kam.CekSabit(Vector3.Lerp(o.Oyuncu.transform.position + Vector3.up * 1.6f, kp, .35f) + kon.transform.right * .8f, kp, ilk, 40); return; }
        if (Direksiyonda(kon)) { var at = o.Araba.transform; o.Kam.CekSabit(kp - at.right * 1.45f + at.forward * .8f - Vector3.up * .2f, kp - Vector3.up * .04f, true, 38); return; } // açık camdan
        var dp = d ? d.Kafa.position : kp + kon.transform.forward * 1.6f; o.Kam.Cek(kp, dp, ilk || true, kon.Kim.StartsWith("cocuk") ? 1.3f : 1.5f);
    }
}
