using System.Collections.Generic;
using UnityEngine;

/// <summary>Oyuncunun çevresinde yaşayan yayalar: az sayıda, havuzlu, kaldırım grafında yürür.</summary>
public class Yayalar : MonoBehaviour
{
    public static Yayalar I; public int Sayi = 12; YolAgi ag; readonly System.Random r = new(7); readonly List<Yaya> hepsi = new();
    static readonly string[] tipler = { "amca2", "teyze2", "genc_k", "dayi2", "cocuk_e", "genc_e", "simitci", "cocuk_k", "teyze2", "genc_k", "dayi2", "amca2" };
    class Yaya { public Karakter K; public int once, hedef; public Vector3 yer; public float hiz, bekle, faz; public bool uzak; }
    void Awake() => I = this;
    void Start() { ag = new YolAgi(Veri.Harita.kaldirim); }
    public void Temizle() { foreach (var y in hepsi) if (y.K) y.K.gameObject.SetActive(false); }
    void Update()
    {
        if (Oyun.I.IcMekan != "" || ag == null || ag.D.Length < 2) return; float dt = Time.deltaTime; var op = Oyun.I.Oyuncu.transform.position; float saat = Mathf.Repeat(Oyun.I.D.saat, 24); int hedefSayi = saat is < 6 or > 23.5f ? 3 : saat > 21 ? 7 : Sayi;
        if (hepsi.Count < Sayi) { var k = Karakter.Yarat(tipler[hepsi.Count % tipler.Length], Vector3.down * 50, Quaternion.identity, transform); var y = new Yaya { K = k, uzak = true, faz = Random.value }; hepsi.Add(y); k.gameObject.SetActive(false); }
        for (int i = 0; i < hepsi.Count; i++)
        {
            var y = hepsi[i]; float m = (y.yer - op).sqrMagnitude;
            if (y.uzak || m > 70 * 70 || !y.K.gameObject.activeSelf) { if (i >= hedefSayi) { y.K.gameObject.SetActive(false); continue; } YeniYer(y, op); continue; }
            if (y.bekle > 0) { y.bekle -= dt; if (y.bekle <= 0) { y.K.Oynat("yuru"); y.K.Bak(null); } continue; }
            var h = ag.D[y.hedef]; var d = h - y.yer; d.y = 0; float u = d.magnitude;
            if (u < .4f) { int s = ag.Sonraki(y.once, y.hedef, r); y.once = y.hedef; y.hedef = s; if (r.NextDouble() < .07) { y.bekle = 3 + (float)r.NextDouble() * 5; y.K.Oynat(r.NextDouble() < .5 ? "telefon" : "idle"); } continue; }
            // Oyuncuya ya da arabaya çok yakınsa dur, bak, laf at
            float od = (op - y.yer).sqrMagnitude; if (od < 1.2f && Vector3.Dot(op - y.yer, d) > 0) { y.bekle = 1.6f; y.K.Oynat("idle"); y.K.Bak(Oyun.I.Oyuncu.K.Kafa); continue; }
            y.yer += d / u * y.hiz * dt; if (Time.frameCount % 6 == i % 6) y.yer.y = Oyun.Zemin(y.yer).y;
            var t = y.K.transform; var g = y.yer; g.y = Mathf.Lerp(t.position.y, y.yer.y, dt * 10); t.SetPositionAndRotation(g, Quaternion.RotateTowards(t.rotation, Quaternion.LookRotation(d), 300 * dt));
        }
    }
    void YeniYer(Yaya y, Vector3 op)
    {
        for (int d = 0; d < 6; d++)
        {
            int i = r.Next(ag.D.Length); if (ag.K[i].Count == 0) continue; float m = (ag.D[i] - op).magnitude; if (m is > 62 or < 18) continue; var v = Oyun.I.Kam.GetComponent<Camera>().WorldToViewportPoint(ag.D[i] + Vector3.up); if (v.z > 0 && v.x is > 0 and < 1 && m < 35) continue;
            y.yer = Oyun.Zemin(ag.D[i]); y.once = i; y.hedef = ag.K[i][r.Next(ag.K[i].Count)]; y.hiz = y.K.Kim.StartsWith("cocuk") ? 1.7f : 1.05f + (float)r.NextDouble() * .5f; y.uzak = false; y.bekle = 0; y.K.gameObject.SetActive(true); y.K.transform.position = y.yer; y.K.Oynat("yuru", 0, y.hiz / 1.3f); return;
        }
    }
    public int Yakinda(Vector3 p, float r2) { int n = 0; foreach (var y in hepsi) if (y.K.gameObject.activeSelf && (y.yer - p).sqrMagnitude < r2 * r2) n++; return n; }
    public void KornaDuy(Vector3 p) { foreach (var y in hepsi) if (y.K.gameObject.activeSelf && (y.yer - p).sqrMagnitude < 300) { y.bekle = 2.5f; y.K.Oynat(Random.value < .5f ? "sasir" : "el_salla"); y.K.Bak(Oyun.I.Oyuncu.K.Kafa); } }
    public void AlkisTut(Vector3 p) { foreach (var y in hepsi) if (y.K.gameObject.activeSelf && (y.yer - p).sqrMagnitude < 150) { y.bekle = 3; y.K.Oynat("alkis"); y.K.Bak(Oyun.I.Oyuncu.K.Kafa); } }
}
