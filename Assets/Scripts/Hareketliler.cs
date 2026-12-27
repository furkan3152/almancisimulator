using System.Collections.Generic;
using UnityEngine;

/// <summary>Bağlı graf: düğüm komşulukları ve kısa yol.</summary>
public class YolAgi
{
    public readonly Vector3[] D; public readonly List<int>[] K;
    public YolAgi(Graf g) { D = new Vector3[g.dugum.Length]; K = new List<int>[D.Length]; for (int i = 0; i < D.Length; i++) { D[i] = g.dugum[i].P; K[i] = new List<int>(4); } foreach (var e in g.kenar) { K[e.a].Add(e.b); K[e.b].Add(e.a); } }
    public int Yakin(Vector3 p) { int en = 0; float m = float.MaxValue; for (int i = 0; i < D.Length; i++) { if (K[i].Count == 0) continue; float d = (D[i] - p).sqrMagnitude; if (d < m) { m = d; en = i; } } return en; }
    public int Sonraki(int once, int simdi, System.Random r) { var k = K[simdi]; if (k.Count == 0) return simdi; if (k.Count == 1) return k[0]; int s; int n = 0; do s = k[r.Next(k.Count)]; while (s == once && ++n < 8); return s; }
}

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

/// <summary>Sağ şeritten giden, önündekini görünce duran sade trafik.</summary>
public class Trafik : MonoBehaviour
{
    public static Trafik I; public int Sayi = 7; YolAgi ag; readonly System.Random r = new(11); readonly List<Tasit> hepsi = new(); bool durdu; float kornaT;
    static readonly string[] tipler = { "taksi", "hatchback_a", "eski_sedan", "sedan_b", "minibus", "kamyonet", "motor_kurye", "taksi" };
    class Tasit { public Transform T; public Transform[] teker; public Quaternion[] t0; public int once, hedef; public float hiz, don, enfazla, bekle; }
    const float Serit = 1.55f;
    void Awake() => I = this;
    void Start()
    {
        ag = new YolAgi(Veri.Harita.yol); if (ag.D.Length < 3) return;
        Sayi = Kalite.Trafik;
        for (int i = 0; i < Sayi; i++)
        {
            var pf = Resources.Load<GameObject>("Arac/" + tipler[i % tipler.Length]); if (!pf) continue; var g = Instantiate(pf, transform); g.name = pf.name; var l = new List<Transform>(); foreach (var t in g.GetComponentsInChildren<Transform>()) if (t.name.StartsWith("Teker")) l.Add(t);
            var v = new Tasit { T = g.transform, teker = l.ToArray(), t0 = l.ConvertAll(x => x.localRotation).ToArray(), enfazla = 5 + (float)r.NextDouble() * 2.5f }; int n = r.Next(ag.D.Length); while (ag.K[n].Count == 0) n = r.Next(ag.D.Length); v.once = n; v.hedef = ag.K[n][r.Next(ag.K[n].Count)]; g.transform.position = Hedef(v, true); hepsi.Add(v);
        }
    }
    public void Durdur(bool d) { durdu = d; gameObject.SetActive(!d); }
    Vector3 Hedef(Tasit v, bool bas) { var a = ag.D[v.once]; var b = ag.D[v.hedef]; var d = b - a; d.y = 0; d.Normalize(); return (bas ? a : b) + Vector3.Cross(Vector3.up, d) * Serit; }
    void Update()
    {
        if (durdu || ag == null) return; float dt = Time.deltaTime; var o = Oyun.I; var op = o.Oyuncu.transform.position; var ap = o.Araba.transform.position;
        for (int i = 0; i < hepsi.Count; i++)
        {
            var v = hepsi[i]; var p = v.T.position; var h = Hedef(v, false); var d = h - p; d.y = 0; float u = d.magnitude; if (u < 1.6f) { int s = ag.Sonraki(v.once, v.hedef, r); v.once = v.hedef; v.hedef = s; continue; }
            var yon = d / u; float ist = Mathf.Min(v.enfazla, 2.2f + u * .55f); bool oyuncuOnde = Onde(p, v.T.forward, op, 5.5f, 1.3f), arabaOnde = Onde(p, v.T.forward, ap, 7.5f, 1.9f);
            bool engel = oyuncuOnde || arabaOnde; for (int j = 0; j < hepsi.Count && !engel; j++) if (j != i && Onde(p, v.T.forward, hepsi[j].T.position, 7, 1.7f)) engel = true;
            if (engel) { ist = 0; v.bekle += dt; if (v.bekle > 2.5f && Time.time - kornaT > 6 && (p - op).sqrMagnitude < 400) { kornaT = Time.time; SesYonetici.I.EfektYer("korna", p, .6f, .9f + (float)r.NextDouble() * .3f); } if (v.bekle > 9 && !oyuncuOnde && !arabaOnde) ist = 2.5f; } else v.bekle = 0;
            v.hiz = Mathf.MoveTowards(v.hiz, ist, dt * (ist < v.hiz ? 11 : 2.6f)); p += yon * v.hiz * dt; if ((Time.frameCount + i) % 3 == 0) { var z = Oyun.Zemin(p); p.y = Mathf.Lerp(p.y, z.y, .5f); }
            var ile = Vector3.Slerp(v.T.forward, new Vector3(yon.x, d.magnitude > .1f ? (h.y - p.y) / Mathf.Max(4, u) : 0, yon.z), dt * 3.2f * Mathf.Clamp01(v.hiz / 2)); v.T.SetPositionAndRotation(p, Quaternion.LookRotation(ile.sqrMagnitude > .01f ? ile : v.T.forward));
            v.don += v.hiz * dt / .32f * Mathf.Rad2Deg; if ((p - op).sqrMagnitude < 1600) for (int t = 0; t < v.teker.Length; t++) v.teker[t].localRotation = Quaternion.Euler(v.don, 0, 0) * v.t0[t];
        }
    }
    static bool Onde(Vector3 p, Vector3 f, Vector3 q, float u, float g) { var d = q - p; if (Mathf.Abs(d.y) > 4) return false; float i = Vector3.Dot(d, f); return i > .5f && i < u && (d - f * i).sqrMagnitude < g * g; }
}
