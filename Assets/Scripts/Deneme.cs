using System;
using System.Collections;
using System.IO;
using Unity.Profiling;
using UnityEngine;

/// <summary>Otomatik deneme: "-deneme klasör" ile açılırsa ekran görüntüsü alır, hikâyeyi hızlı oynar ve sonucu yazar. Normal oyunda etkisizdir.</summary>
public class Deneme : MonoBehaviour
{
    string kl; int hata; StreamWriter gun;
    void Start() { var a = Environment.GetCommandLineArgs(); int i = Array.IndexOf(a, "-deneme"); if (i < 0 || i + 1 >= a.Length) { enabled = false; return; } Debug.developerConsoleEnabled = false; kl = a[i + 1]; Directory.CreateDirectory(kl); gun = new StreamWriter(Path.Combine(kl, "gunluk.txt")) { AutoFlush = true }; Application.logMessageReceived += (m, s, t) => { if (t is LogType.Error or LogType.Exception or LogType.Assert) { hata++; gun.WriteLine($"HATA {m}\n{s}"); } }; StartCoroutine(Array.IndexOf(a, "-hizli") >= 0 ? HikayeHizli() : Array.IndexOf(a, "-yuz") >= 0 ? Yuzler() : Gezi()); }
    IEnumerator Foto(string ad) { if (Application.isBatchMode) yield break; yield return new WaitForEndOfFrame(); ScreenCapture.CaptureScreenshot(Path.Combine(kl, ad + ".png")); yield return null; yield return null; }
    IEnumerator Gezi()
    {
        var o = Oyun.I; yield return new WaitForSeconds(3); yield return Foto("00_menu"); o.YeniOyun(false); Arayuz.I.MenuKapat(); yield return new WaitForSeconds(2); yield return Foto("01_serbest");
        foreach (var n in new[] { "kahvehane_kapi", "bakkal_kapi", "meydan", "iskele", "insaat", "dugun_kapi", "cay_bahcesi", "otel_kapi", "giris_araba", "turist_1", "turist_3" }) { var y = Veri.Nokta(n); o.Oyuncu.Isinla(Oyun.Zemin(y.P), y.Q * Quaternion.Euler(0, 180, 0)); o.Kam.Arkaya(); yield return new WaitForSeconds(1.2f); yield return Foto("02_" + n); yield return Yuk(n); }
        o.D.saat = 21.5f; GunDongusu.I.Uygula(true); { var y = Veri.Nokta("meydan"); o.Oyuncu.Isinla(Oyun.Zemin(y.P), y.Q); o.Kam.Arkaya(); } yield return new WaitForSeconds(1.5f); yield return Foto("03_gece"); o.D.saat = 19; { var y = Veri.Nokta("giris_araba"); o.Araba.Isinla(y.P, y.Q); o.Oyuncu.Bin(); } yield return new WaitForSeconds(1); Girdi.Gaz = true; yield return new WaitForSeconds(4); yield return Foto("04_araba"); gun.WriteLine($"Araba hızı {o.Araba.Hiz * 3.6f:0} km/s"); Girdi.Gaz = false; o.Araba.Dur(); o.Oyuncu.ArabadanIn();
        foreach (var m in new[] { "ic_kahvehane", "ic_hala", "ic_dugun", "ic_bakkal", "ic_kadir" }) { o.MekanaGir(m); yield return new WaitForSeconds(1.2f); yield return Foto("05_" + m); yield return Yuk(m); o.MekandanCik(); } yield return Olc(); Bitir();
    }
    /// <summary>Bütün kişileri gün ışığında yakından çeker, sonra sofra ve kıraathane sahnesini.</summary>
    IEnumerator Yuzler()
    {
        var o = Oyun.I; yield return new WaitForSeconds(2); o.YeniOyun(false); Arayuz.I.MenuKapat(); yield return new WaitForSeconds(1); o.DurumAyarla(OyunDurumu.Sahne); o.D.saat = 11; GunDongusu.I.Uygula(true); var m = Veri.Nokta("meydan"); o.Oyuncu.Isinla(Oyun.Zemin(m.P - m.Q * Vector3.forward * 30), m.Q);
        string[] k = { "orhan", "orhan_is", "orhan_takim", "halime", "saban", "nurten", "emre", "cenk", "melisa", "dilara", "rifat", "nevzat", "kadir", "sercan", "bulent", "tayfun", "mujgan", "gelin", "ozan", "simitci", "krueger", "gumruk", "polis", "amca2", "dayi2", "teyze2", "genc_e", "genc_k", "turist_e", "turist_k", "cocuk_e", "cocuk_k", "rustem", "elif", "emre_takim", "kadir_takim" }; var q = m.Q * Quaternion.Euler(0, 180, 0);
        for (int i = 0; i < k.Length; i += 4)
        {
            var l = new System.Collections.Generic.List<Karakter>(); for (int j = 0; j < 4 && i + j < k.Length; j++) { var c = Karakter.Yarat(k[i + j], Oyun.Zemin(m.P + m.Q * new Vector3((j - 1.5f) * .95f, 0, 0)), q, null); c.Oynat("idle", 0); if (j % 2 == 1) c.Agiz(1); l.Add(c); }
            o.Kam.CekSabit(m.P + m.Q * new Vector3(0, 1.35f, -4.2f), m.P + Vector3.up * .95f, true, 42); yield return new WaitForSeconds(.7f); yield return Foto($"y_{i / 4}_boy"); o.Kam.CekSabit(m.P + m.Q * new Vector3(0, 1.62f, -2.3f), m.P + Vector3.up * 1.5f, true, 38); yield return new WaitForSeconds(.4f); yield return Foto($"y_{i / 4}_yuz"); foreach (var c in l) Destroy(c.gameObject);
        }
        Bitir();
    }
    /// <summary>Telefonun çizeceği yükü sayar: üçgen, çizim çağrısı, malzeme değişimi, bellek.</summary>
    IEnumerator Yuk(string ad)
    {
        ProfilerRecorder R(ProfilerCategory c, string n) => ProfilerRecorder.StartNew(c, n); using var u = R(ProfilerCategory.Render, "Triangles Count"); using var c = R(ProfilerCategory.Render, "Draw Calls Count"); using var s = R(ProfilerCategory.Render, "SetPass Calls Count"); using var b = R(ProfilerCategory.Memory, "Total Used Memory");
        yield return null; yield return null; yield return null; gun.WriteLine($"YÜK {ad}: {u.LastValue / 1000}k üçgen, {c.LastValue} çizim, {s.LastValue} malzeme değişimi, {b.LastValue >> 20} MB");
    }
    IEnumerator Olc() { int n = 0; float t = 0; while (t < 5) { t += Time.unscaledDeltaTime; n++; yield return null; } gun.WriteLine($"Kare/sn {n / t:0.0}"); }
    IEnumerator HikayeHizli()
    {
        var o = Oyun.I; o.Hizli = true; yield return new WaitForSeconds(2); o.YeniOyun(true); Arayuz.I.MenuKapat(); int son = -1; float t = 0, s = 0;
        int soz = 0; // söz ilerliyorsa takılma sayılmaz
        while (o.D.gorev < 99 && t < 2700) { t += Time.unscaledDeltaTime; if (o.D.gorev != son) { son = o.D.gorev; s = 0; gun.WriteLine($"[{t:0}s] bölüm {son}  gün {o.D.gun}  hava {o.D.hava:0} şüphe {o.D.foya:0}  {o.D.euro} € {o.D.tl} TL"); } if (SohbetYonetici.I.SozSayisi != soz) { soz = SohbetYonetici.I.SozSayisi; s = 0; } s += Time.unscaledDeltaTime; if (s > 45) { gun.WriteLine($"HATA takıldı: bölüm {son} durum {o.Durumu} oyuncu {o.Oyuncu.transform.position} araba {o.Araba.transform.position} içeride {o.Araba.Iceride} hedef {Arayuz.I.HedefAl} mekan '{o.IcMekan}' {Etkilesim.I.Bilgi} iş {Isler.I.Var}"); hata++; break; } if (o.Durumu == OyunDurumu.Oynuyor) Yardim(o, ref s); if (Time.frameCount % 7 == 0) yield return Foto($"h_{o.D.gorev:00}_{Time.frameCount:0000}"); yield return null; }
        gun.WriteLine(o.D.gorev >= 99 ? $"HİKÂYE BİTTİ: son={o.D.son}" : "HİKÂYE BİTMEDİ"); yield return Foto("son"); Bitir();
    }
    float bek; void Yardim(Oyun o, ref float s)
    {
        if ((bek -= Time.unscaledDeltaTime) > 0) return; bek = .4f; if (o.IcMekan != "") { o.MekandanCik(); return; } if (o.D.DefterAcik && o.D.Var("is_acik") && !Arayuz.I.HedefAl.HasValue && o.D.gorev < 10) { if (o.D.defter < Durum.KalemToplam(Mathf.Min(4, o.D.gorev - 5))) { o.D.euro += 200; o.D.isSayisi++; o.D.DefterOde(5000); } return; }
        var h = Arayuz.I.HedefAl; if (!h.HasValue) return; if (o.D.gorev == 1 && !o.Araba.Iceride) o.Oyuncu.Bin(); if (o.Araba.Iceride && o.D.gorev != 1 && !Hikaye.I.ArabaIster) { o.Oyuncu.ArabadanIn(); return; } if (Hikaye.I.ArabaIster && !o.Araba.Iceride) { o.Oyuncu.Bin(); return; } if (o.Araba.Iceride) { o.Araba.Isinla(h.Value, Veri.Nokta("hala_park").Q); if (o.D.gorev == 1) return; } else o.Oyuncu.Isinla(Oyun.Zemin(h.Value), Quaternion.identity); Etkilesim.I.Calistir();
    }
    void Bitir() { gun.WriteLine($"SONUÇ {hata} hata"); gun.Close(); Application.Quit(hata > 0 ? 1 : 0); }
}
