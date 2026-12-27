using System;
using System.Collections.Generic;
using UnityEngine;

[Serializable] public class Secenek { public string m, git, bayrak; public int hava, foya, euro, tl; }
[Serializable] public class Adim { public string k, m, alt, ses, duygu, anim, kime, etiket, git; public bool son; public Secenek[] secim; }
[Serializable] public class SohbetVeri { public string id; public Adim[] adimlar; }
[Serializable] public class Laf { public string id, k, grup, m, ses; }
[Serializable] public class DiyalogDosya { public SohbetVeri[] sohbetler; public Laf[] laflar; }

[Serializable] public class Yer { public string ad, m, yazi, renk; public float x, y, z, rx, ry, s, g, h, r; public Vector3 P => new Vector3(x, y, z); public Quaternion Q => Quaternion.Euler(rx, ry, 0); }
[Serializable] public class Kenar { public int a, b; }
[Serializable] public class Graf { public Yer[] dugum; public Kenar[] kenar; }
[Serializable] public class HaritaVeri { public Yer[] binalar, esya, tabelalar, park, noktalar, bolgeler, sinir; public Graf yol, kaldirim; }
[Serializable] public class MekanVeri { public string ad; public Yer[] noktalar; }
[Serializable] public class MekanDosya { public MekanVeri[] mekanlar; }
[Serializable] public class HalayVeri { public float bpm, sure; public float[] vuruslar; }

/// <summary>Resources altındaki JSON verilerinin tek okuma noktası.</summary>
public static class Veri
{
    static DiyalogDosya diyalog; static HaritaVeri harita; static MekanDosya mekan;
    static readonly Dictionary<string, SohbetVeri> sohbet = new();
    static readonly Dictionary<string, Yer> nokta = new();

    static T Oku<T>(string ad) => JsonUtility.FromJson<T>(Resources.Load<TextAsset>("Data/" + ad).text);

    public static DiyalogDosya Diyalog
    {
        get
        {
            if (diyalog == null) { diyalog = Oku<DiyalogDosya>("diyalog"); sohbet.Clear(); foreach (var s in diyalog.sohbetler) sohbet[s.id] = s; }
            return diyalog;
        }
    }
    public static HaritaVeri Harita
    {
        get
        {
            if (harita == null) { harita = Oku<HaritaVeri>("yerlesim"); nokta.Clear(); foreach (var n in harita.noktalar) nokta[n.ad] = n; }
            return harita;
        }
    }
    public static MekanVeri Mekan(string ad)
    {
        mekan ??= Oku<MekanDosya>("ic_noktalar");
        foreach (var m in mekan.mekanlar) if (m.ad == ad) return m;
        return null;
    }
    public static HalayVeri Halay() => Oku<HalayVeri>("halay");
    public static SohbetVeri Sohbet(string id) { _ = Diyalog; return sohbet.TryGetValue(id, out var s) ? s : null; }
    public static bool NoktaVar(string ad) { _ = Harita; return nokta.ContainsKey(ad); }
    public static Yer Nokta(string ad)
    {
        _ = Harita;
        if (nokta.TryGetValue(ad, out var n)) return n;
        Debug.LogError("Haritada nokta yok: " + ad);
        return harita.noktalar[0];
    }
    public static void Sifirla() { diyalog = null; harita = null; mekan = null; sohbet.Clear(); nokta.Clear(); }

    static readonly Dictionary<string, string> adlar = new()
    {
        ["orhan"] = "Orhan", ["emre"] = "Yeğen Emre", ["halime"] = "Halime Hala", ["nurten"] = "Nurten Abla", ["saban"] = "Şaban Enişte",
        ["rifat"] = "Kahveci Rıfat", ["nevzat"] = "Nevzat Amca", ["kadir"] = "Bakkal Kadir", ["tayfun"] = "Emlakçı Tayfun", ["bulent"] = "Taksici Bülent",
        ["mujgan"] = "Müjgan Teyze", ["sercan"] = "Berber Sercan", ["dilara"] = "Dilara (Köln)", ["cenk"] = "Kuzen Cenk", ["polis"] = "Trafik Polisi", ["gumruk"] = "Gümrük Memuru",
        ["melisa"] = "Melisa (kızın)", ["krueger"] = "Frau Krüger", ["ozan"] = "Ozan", ["elif"] = "Elif", ["rustem"] = "Hollandalı Rüstem", ["turist_e"] = "Turist", ["turist_k"] = "Turist"
    };
    public static string Ad(string id) => id != null && adlar.TryGetValue(id, out var a) ? a : id;
}
