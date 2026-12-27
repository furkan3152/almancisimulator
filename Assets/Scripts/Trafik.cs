using System.Collections.Generic;
using UnityEngine;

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
