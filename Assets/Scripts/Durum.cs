using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

/// <summary>Kaydedilen oyun durumu ve ekonomi kuralları. Unity sahnesine bağımlı değildir; testleri doğrudan bunu dener.</summary>
[Serializable]
public class Durum
{
    public int surum = 2;
    public bool hikaye = true;
    public int gorev;              // sıradaki hikâye görevi
    public string son = "";        // don / kal / alti
    public int gun = 1; public float saat = 10f;
    public int euro = 320, tl = 1500;
    public float kur = 55.3f;
    public float hava = 25, foya = 5, tok = 80, enerji = 90;
    public int taksitGunu = 999, taksitKacti; public const int Taksit = 480;
    /// <summary>Düğün defteri: hikâyenin para hedefi. Kalemler sırayla kapanır.</summary>
    public int defter, dugunGunu, erteleme;
    public static readonly int[] Kalem = { 20000, 15000, 12000, 13000 }; public static readonly string[] KalemAd = { "Salon", "Takı", "Gelinlik ve damatlık", "Yemek ve orkestra" }; public const int EkYemek = 30000;
    public int DefterHedef => 60000 + (Var("bin_kisi") ? EkYemek : 0);
    public bool DefterAcik => dugunGunu > 0 && string.IsNullOrEmpty(son);
    /// <summary>İlk n kalemin toplamı.</summary>
    public static int KalemToplam(int n) { int t = 0; for (int i = 0; i < n && i < Kalem.Length; i++) t += Kalem[i]; return t; }
    public int AcikKalem { get { for (int i = 1; i <= Kalem.Length; i++) if (defter < KalemToplam(i)) return i - 1; return Kalem.Length; } }
    /// <summary>Deftere en çok kalan borç kadar yatırır; ödenen tutarı döndürür.</summary>
    public int DefterOde(int t) { t = Mathf.Min(t, DefterHedef - defter); if (t <= 0 || !TlOde(t)) return 0; defter += t; return t; }
    public int Servet => tl + Mathf.FloorToInt(euro * kur * .92f);
    /// <summary>Gün doldu, para tamam değil: düğün üç gün ertelenir, mahalle konuşur.</summary>
    public bool DugunErtele() { if (DefterAcik && gorev < 11 && gun >= dugunGunu && (defter >= DefterHedef || Var("bin_kisi")) && !Var("mahalle_yapti")) { dugunGunu = gun + 2; return false; } /* para tamam ya da son borcu mahalle kapatacak, ama hikâye düğüne gelmedi: ceza yok */ if (!DefterAcik || gun <= dugunGunu || defter >= DefterHedef) return false; dugunGunu = gun + 3; erteleme++; HavaEkle(-12); return true; }
    public float kir;              // arabanın tozu 0-100
    public List<string> bayrak = new();
    public int isSayisi, cayIsmarlama, zarGalibiyet, turMetre, bufeSeviye;
    public float x, y, z; public bool konumVar;

    public bool Var(string b) => bayrak.Contains(b);
    public void Isaretle(string b) { if (!string.IsNullOrEmpty(b) && !bayrak.Contains(b)) bayrak.Add(b); }

    /// <summary>Hava arttıkça esnaf "gurbetçi tarifesi" uygular: 1.0 – 1.9.</summary>
    public float Tarife => 1f + .9f * Mathf.Clamp01(hava / 100f);
    public int Fiyat(int yerli) => Mathf.Max(5, Mathf.RoundToInt(yerli * Tarife / 5f) * 5);

    public void HavaEkle(float d) => hava = Mathf.Clamp(hava + d, 0, 100);
    /// <summary>Şüpheyi artırır. Foyanın bu çağrıyla meydana çıkıp çıkmadığını döndürür.</summary>
    public bool FoyaEkle(float d)
    {
        foya = Mathf.Clamp(foya + d, 0, 100);
        if (foya < 100) return false;
        foya = 40; hava *= .5f; return true;
    }
    public bool TlOde(int t)
    {
        if (t < 0) return false;
        if (tl >= t) { tl -= t; return true; }
        // TL yetmezse esnaf euroyu "kafadan" bozar: kurun %92'si.
        int eksik = t - tl, e = Mathf.CeilToInt(eksik / (kur * .92f));
        if (euro < e) return false;
        euro -= e; tl = tl + Mathf.RoundToInt(e * kur * .92f) - t; if (tl < 0) tl = 0; return true;
    }
    public bool Odeyebilir(int t) => tl + euro * kur * .92f >= t;
    public bool EuroOde(int e)
    {
        if (e < 0) return false;
        if (euro < e)
        {
            int eksik = e - euro, t = Mathf.CeilToInt(eksik * kur * 1.02f);
            if (tl < t) return false;
            tl -= t; euro = 0; return true;
        }
        euro -= e; return true;
    }
    public int Bozdur(int e) { e = Mathf.Clamp(e, 0, euro); int t = Mathf.FloorToInt(e * kur * .99f); euro -= e; tl += t; return t; }

    /// <summary>Gün döner: kur oynar, ihtiyaç toparlar, taksit denetlenir. Taksit kaçtıysa true.</summary>
    public bool GunAtla(System.Random r)
    {
        gun++; saat = 9f; enerji = 100; tok = Mathf.Max(45, tok - 20);
        kur = Mathf.Clamp(kur * (1f + (float)(r.NextDouble() * .024 - .007)), 40, 120);
        hava = Mathf.Max(0, hava - 2); foya = Mathf.Max(0, foya - 4); kir = Mathf.Min(100, kir + 14);
        if (bufeSeviye > 0) tl += 900 * bufeSeviye;
        if (gun > taksitGunu) { taksitKacti++; taksitGunu = gun + 2; return true; }
        return false;
    }
    public bool TaksitOde() { if (!EuroOde(Taksit)) return false; taksitGunu = Mathf.Max(gun, taksitGunu) + 5; taksitKacti = 0; Isaretle("taksit_odendi"); return true; }

    static string Yol => Path.Combine(Application.persistentDataPath, "kayit.json");
    public static bool KayitVar => File.Exists(Yol) || File.Exists(Yol + ".tmp"); // taşıma yarıda kaldıysa kayıt .tmp dosyasındadır
    public void Kaydet()
    {
        try { var g = Yol + ".tmp"; File.WriteAllText(g, JsonUtility.ToJson(this)); if (File.Exists(Yol)) File.Delete(Yol); File.Move(g, Yol); }
        catch (Exception e) { Debug.LogWarning("Kayıt yazılamadı: " + e.Message); }
    }
    public static Durum Yukle()
    {
        try { var d = JsonUtility.FromJson<Durum>(File.ReadAllText(File.Exists(Yol) ? Yol : Yol + ".tmp")); if (d != null && d.surum < 2) { if (d.hikaye && d.gorev < 99) d = new Durum(); d.surum = 2; } return d; } // eski hikâyenin yarım kaydı yeni hikâyeye uymaz
        catch (Exception e) { Debug.LogWarning("Kayıt okunamadı: " + e.Message); try { File.Copy(Yol, Yol + ".bozuk", true); } catch { } return null; }
    }
}
