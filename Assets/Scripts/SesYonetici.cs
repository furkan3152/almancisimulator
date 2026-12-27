using System.Collections;
using System.Collections.Generic;
using UnityEngine;

/// <summary>Konuşma tek kanaldır: aynı anda yalnız bir kişi konuşur; o sırada müzik ve ortam kısılır, laf atmalar susar.</summary>
public class SesYonetici : MonoBehaviour
{
    public static SesYonetici I;
    AudioSource konusma, muzikA, muzikB, ortam; readonly List<AudioSource> havuz = new(); int sira;
    readonly Dictionary<string, AudioClip> bellek = new();
    readonly float[] ornek = new float[256];
    readonly Dictionary<string, List<int>> torba = new();
    Karakter konusan; float kisma = 1, sonLaf = -20; string muzikAd = "", ortamAd = ""; Coroutine gecis;
    public float MuzikSes = .7f, EfektSes = .9f, KonusmaSes = 1f;
    public bool Konusuyor => konusma.isPlaying;

    void Awake()
    {
        I = this;
        konusma = Yeni("Konusma"); muzikA = Yeni("MuzikA"); muzikB = Yeni("MuzikB"); ortam = Yeni("Ortam");
        muzikA.loop = muzikB.loop = ortam.loop = true; konusma.priority = 0; muzikA.priority = muzikB.priority = 10;
        for (int i = 0; i < 10; i++) havuz.Add(Yeni("Efekt" + i));
        MuzikSes = PlayerPrefs.GetFloat("muzik", .7f); EfektSes = PlayerPrefs.GetFloat("efekt", .9f); KonusmaSes = PlayerPrefs.GetFloat("konusma", 1f);
    }
    AudioSource Yeni(string ad) { var g = new GameObject(ad); g.transform.parent = transform; var a = g.AddComponent<AudioSource>(); a.playOnAwake = false; return a; }
    AudioClip Klip(string yol)
    {
        if (bellek.TryGetValue(yol, out var c) && c) return c;
        c = Resources.Load<AudioClip>(yol); if (c) bellek[yol] = c; return c;
    }

    public void AyarKaydet() { PlayerPrefs.SetFloat("muzik", MuzikSes); PlayerPrefs.SetFloat("efekt", EfektSes); PlayerPrefs.SetFloat("konusma", KonusmaSes); PlayerPrefs.Save(); }

    float sessizBitis;
    public void Efekt(string ad, float ses = 1, float perde = 1)
    {
        var c = Klip("Efekt/" + ad); if (!c) return;
        var a = havuz[sira = (sira + 1) % havuz.Count]; a.transform.localPosition = Vector3.zero; a.spatialBlend = 0; a.pitch = perde; a.volume = ses * EfektSes; a.clip = c; a.Play();
    }
    public void EfektYer(string ad, Vector3 p, float ses = 1, float perde = 1)
    {
        var c = Klip("Efekt/" + ad); if (!c || !Camera.main || (Camera.main.transform.position - p).sqrMagnitude > 1600) return;
        var a = havuz[sira = (sira + 1) % havuz.Count]; a.transform.position = p; a.spatialBlend = 1; a.minDistance = 3; a.maxDistance = 40; a.rolloffMode = AudioRolloffMode.Linear; a.pitch = perde; a.volume = ses * EfektSes; a.clip = c; a.Play();
    }

    /// <summary>Replik çalar, süresini döndürür. Ses dosyası yoksa metin uzunluğundan okuma süresi hesaplar.</summary>
    public float Soyle(string ses, Karakter kim, string metin, bool telefon = false)
    {
        Sus();
        konusan = kim;
        var c = string.IsNullOrEmpty(ses) ? null : Resources.Load<AudioClip>("Ses/" + ses);
        if (!c) { float su = Mathf.Clamp(.9f + metin.Length * .055f, 1.4f, 7f); sessizBitis = Time.time + su - .3f; return su; }
        konusma.clip = c; konusma.volume = KonusmaSes; konusma.pitch = 1; konusma.spatialBlend = 0;
        var f = konusma.GetComponent<AudioHighPassFilter>(); if (!f) { f = konusma.gameObject.AddComponent<AudioHighPassFilter>(); f.cutoffFrequency = 450; }
        f.enabled = telefon;
        konusma.Play(); return c.length;
    }
    public void Sus()
    {
        if (konusan) konusan.Agiz(0);
        var eski = konusma.clip; konusma.Stop(); konusma.clip = null; konusan = null;
        if (eski) Resources.UnloadAsset(eski);
    }

    /// <summary>Gruptan sıradaki laf: torba bitmeden aynı laf tekrar gelmez.</summary>
    public Laf LafCek(string grup, string kisi = null)
    {
        var hepsi = Veri.Diyalog.laflar; string anahtar = grup + "/" + kisi;
        if (!torba.TryGetValue(anahtar, out var t)) torba[anahtar] = t = new List<int>();
        if (t.Count == 0)
        {
            for (int i = 0; i < hepsi.Length; i++) if (hepsi[i].grup == grup && (kisi == null || hepsi[i].k == kisi)) t.Add(i);
            for (int i = t.Count - 1; i > 0; i--) { int j = Random.Range(0, i + 1); (t[i], t[j]) = (t[j], t[i]); }
        }
        if (t.Count == 0) return null;
        var l = hepsi[t[^1]]; t.RemoveAt(t.Count - 1); return l;
    }
    /// <summary>Sokakta laf atma. Sohbet varken ya da son laftan 9 sn geçmeden çalışmaz.</summary>
    public bool LafAt(string grup, Karakter kim, string kisi = null, float ara = 9)
    {
        if (Konusuyor || Time.time - sonLaf < ara || Oyun.I.Durumu != OyunDurumu.Oynuyor) return false;
        Laf l = null; if (Oyun.I.D.Var("itiraf_bitti") && Oyun.I.D.gorev > 11) l = LafCek(grup + "_son", kisi); l ??= LafCek(grup, kisi); if (l == null) return false; // foya ortaya çıktıktan sonra mahallenin ağzı değişir
        sonLaf = Time.time; float s = Soyle(l.ses, kim, l.m); Arayuz.I.AltYazi(Veri.Ad(l.k), l.m, s + .4f); return true;
    }

    public void Muzik(string ad, float sure = 1.5f)
    {
        if (ad == muzikAd) return; muzikAd = ad; if (gecis != null) StopCoroutine(gecis); gecis = StartCoroutine(MuzikGec(ad, sure));
    }
    IEnumerator MuzikGec(string ad, float sure)
    {
        (muzikA, muzikB) = (muzikB, muzikA);
        muzikA.clip = string.IsNullOrEmpty(ad) ? null : Klip("Muzik/" + ad); muzikA.volume = 0; if (muzikA.clip) muzikA.Play();
        float b = muzikB.volume;
        for (float t = 0; t < sure; t += Time.unscaledDeltaTime) { muzikA.volume = MuzikHedef * t / sure; muzikB.volume = b * (1 - t / sure); yield return null; }
        muzikB.Stop(); gecis = null;
    }
    float MuzikHedef => MuzikSes * .55f * kisma;
    public float MuzikZamani => muzikA.time;
    public void Ortam(string ad) { if (ad == ortamAd) return; ortamAd = ad; ortam.clip = string.IsNullOrEmpty(ad) ? null : Klip("Efekt/" + ad); if (ortam.clip) ortam.Play(); else ortam.Stop(); }

    void Update()
    {
        kisma = Mathf.MoveTowards(kisma, Konusuyor ? .3f : 1f, Time.unscaledDeltaTime * 2.5f);
        if (gecis == null) muzikA.volume = MuzikHedef;
        ortam.volume = EfektSes * .5f * kisma;
        if (konusan && konusma.isPlaying)
        {
            konusma.GetOutputData(ornek, 0); float t = 0; foreach (var v in ornek) t += v * v;
            konusan.Agiz(Mathf.Clamp01(Mathf.Sqrt(t / ornek.Length) * 7f));
        }
        else if (konusan && !konusma.clip && Time.time < sessizBitis) konusan.Agiz(Mathf.Abs(Mathf.Sin(Time.time * 11)) * .6f); // ses dosyası yoksa ağız metin süresince oynar
        else if (konusan) { konusan.Agiz(0); if (!konusma.isPlaying && konusma.clip) konusan = null; }
    }
}
