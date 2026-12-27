using System.Collections.Generic;
using UnityEngine;

/// <summary>Oyuncunun çevresinde yaşayan yayalar: az sayıda, havuzlu, kaldırım grafında yürür.</summary>
public class Yayalar : MonoBehaviour
{
    public static Yayalar I; public int Sayi = 12; YolAgi ag; readonly System.Random r = new(7); readonly List<Yaya> hepsi = new();
    static readonly string[] tipler = { "amca2", "teyze2", "genc_k", "dayi2", "cocuk_e", "genc_e", "simitci", "cocuk_k", "teyze2", "genc_k", "dayi2", "amca2" };
    class Yaya { public Karakter K; public int once, hedef; public Vector3 yer, yanYon; public float hiz, bekle, faz, yan, yanH, yanT; public bool uzak; }
    void Awake() => I = this;
    void Start() { maske = LayerMask.GetMask("Bina", "Kucuk", "Orta", "Araba"); ag = new YolAgi(Veri.Harita.kaldirim); }
    public void Temizle() { foreach (var y in hepsi) if (y.K) y.K.gameObject.SetActive(false); }
    void Update()
    {
        if (Oyun.I.IcMekan != "" || ag == null || ag.D.Length < 2) return; float dt = Time.deltaTime; var op = Oyun.I.Oyuncu.transform.position; float saat = Mathf.Repeat(Oyun.I.D.saat, 24); var ara = Oyun.I.Araba; int hedefSayi = saat is < 6 or > 23.5f ? 3 : saat > 21 ? 7 : Sayi;
        if (hepsi.Count < Sayi) { var k = Karakter.Yarat(tipler[hepsi.Count % tipler.Length], Vector3.down * 50, Quaternion.identity, transform); k.CarpanEkle(); var y = new Yaya { K = k, uzak = true, faz = Random.value }; hepsi.Add(y); k.gameObject.SetActive(false); }
        for (int i = 0; i < hepsi.Count; i++)
        {
            var y = hepsi[i]; float m = (y.yer - op).sqrMagnitude;
            if (y.uzak || m > 70 * 70 || !y.K.gameObject.activeSelf) { if (i >= hedefSayi) { y.K.gameObject.SetActive(false); continue; } YeniYer(y, op); continue; }
            if (ara.Iceride && Mathf.Abs(ara.Hiz) > 3) { var ad = y.K.transform.position - ara.transform.position; float il = Vector3.Dot(ad, ara.transform.forward) * Mathf.Sign(ara.Hiz), ya = Vector3.Dot(ad, ara.transform.right); if (il > 0 && il < 5.5f && Mathf.Abs(ya) < 1.5f && y.bekle < 1) Kacir(y, ara.transform); }
            if (y.yanT > 0 && (y.yanT -= dt) <= 0) y.yanH = 0; float yn = Mathf.MoveTowards(y.yan, y.yanH, dt * (y.bekle > 0 ? 3.2f : 1.3f)); if (y.bekle > 0 && yn != y.yan) { y.yan = yn; var kp = Oyun.Zemin(Yer(y)); y.K.transform.position = kp; }
            y.yan = yn; if (y.bekle > 0) { y.bekle -= dt; if (y.bekle <= 0) { y.K.Oynat("yuru"); y.K.Bak(null); } continue; }
            var h = ag.D[y.hedef]; var d = h - y.yer; d.y = 0; float u = d.magnitude;
            if (u < .4f) { int s = ag.Sonraki(y.once, y.hedef, r); y.once = y.hedef; y.hedef = s; if (r.NextDouble() < .07) { y.bekle = 3 + (float)r.NextDouble() * 5; y.K.Oynat(r.NextDouble() < .5 ? "telefon" : "idle"); } continue; }
            // Oyuncuya ya da arabaya çok yakınsa dur, bak, laf at
            float od = (op - y.yer).sqrMagnitude; if (od < 1.2f && Vector3.Dot(op - y.yer, d) > 0) { y.bekle = 1.6f; y.K.Oynat("idle"); y.K.Bak(Oyun.I.Oyuncu.K.Kafa); continue; }
            y.yer += d / u * y.hiz * dt; y.yanYon = Vector3.Slerp(y.yanYon, Vector3.Cross(Vector3.up, d / u), 6 * dt); var yr = Yer(y); if (Time.frameCount % 6 == i % 6)
            {
                y.yer.y = Oyun.Zemin(yr).y; yr.y = y.yer.y; var ile = d / u; // önünde direk, bank, park arabası varsa boş yanından dolaş
                if (Physics.SphereCast(yr + Vector3.up * .55f, .25f, ile, out _, 1.3f, maske)) { var sg = Vector3.Cross(Vector3.up, ile); bool Bos(float s) => !Physics.CheckCapsule(y.yer + sg * s + ile * .7f + Vector3.up * .5f, y.yer + sg * s + ile * .7f + Vector3.up * 1.5f, .25f, maske); foreach (var s in new[] { .7f, -.7f, 1.2f, -1.2f }) if (Bos(s)) { y.yanH = s; y.yanT = 1.6f; break; } }
            }
            var t = y.K.transform; var g = yr; g.y = Mathf.Lerp(t.position.y, y.yer.y, dt * 10); t.SetPositionAndRotation(g, Quaternion.RotateTowards(t.rotation, Quaternion.LookRotation(d), 300 * dt));
        }
    }
    static int maske; static Vector3 Yer(Yaya y) => y.yer + y.yanYon * y.yan;
    /// <summary>Arabanın önündeki yaya irkilir, yana kaçar.</summary>
    void Kacir(Yaya y, Transform a) { float s = Vector3.Dot(y.K.transform.position - a.position, a.right) >= 0 ? 1 : -1; y.yanYon = a.right; y.yan = Vector3.Dot(y.K.transform.position - y.yer, a.right); y.yanH = y.yan + s * 1.7f; y.yanT = 3.2f; y.bekle = 2.4f; y.K.Oynat("sasir", .1f); y.K.Bak(Oyun.I.Oyuncu.K.Kafa); }
    public bool Kacir(Karakter k, Transform a) { foreach (var y in hepsi) if (y.K == k) { Kacir(y, a); return true; } return false; }
    void YeniYer(Yaya y, Vector3 op)
    {
        for (int d = 0; d < 6; d++)
        {
            int i = r.Next(ag.D.Length); if (ag.K[i].Count == 0) continue; float m = (ag.D[i] - op).magnitude; if (m is > 62 or < 18) continue; var v = Oyun.I.Kam.GetComponent<Camera>().WorldToViewportPoint(ag.D[i] + Vector3.up); if (v.z > 0 && v.x is > 0 and < 1 && m < 35) continue;
            y.yer = Oyun.Zemin(ag.D[i]); y.once = i; y.hedef = ag.K[i][r.Next(ag.K[i].Count)]; y.hiz = y.K.Kim.StartsWith("cocuk") ? 1.7f : 1.05f + (float)r.NextDouble() * .5f; y.uzak = false; y.bekle = y.yan = y.yanH = y.yanT = 0; y.K.gameObject.SetActive(true); y.K.transform.position = y.yer; y.K.Oynat("yuru", 0, y.hiz / 1.3f); return;
        }
    }
    public int Yakinda(Vector3 p, float r2) { int n = 0; foreach (var y in hepsi) if (y.K.gameObject.activeSelf && (y.yer - p).sqrMagnitude < r2 * r2) n++; return n; }
    public void KornaDuy(Vector3 p) { foreach (var y in hepsi) if (y.K.gameObject.activeSelf && (y.yer - p).sqrMagnitude < 300) { y.bekle = 2.5f; y.K.Oynat(Random.value < .5f ? "sasir" : "el_salla"); y.K.Bak(Oyun.I.Oyuncu.K.Kafa); } }
    public void AlkisTut(Vector3 p) { foreach (var y in hepsi) if (y.K.gameObject.activeSelf && (y.yer - p).sqrMagnitude < 150) { y.bekle = 3; y.K.Oynat("alkis"); y.K.Bak(Oyun.I.Oyuncu.K.Kafa); } }
}
