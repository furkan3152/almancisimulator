using UnityEngine;

/// <summary>Boğaz'da bir rota boyunca giden gemi. Rotanın sonuna gelince ya başa sarar ya geri döner; dalgada hafif sallanır.</summary>
public class Gemi : MonoBehaviour
{
    Vector3[] rota; float[] uz; float hiz, salla, yol, faz, mola; bool don, geri, dudukVar; float dudukT;
    static readonly (string yol, bool don, float hiz, float salla, float faz, float[] r)[] filo = {
        ("Esya/yuk_gemisi", false, 5.5f, .05f, .30f, new[] { 270, -440, 352, -120, 322, 60, 300, 190, 190, 300, 85, 362, 25, 470, 45, 640f }),
        ("Esya/yuk_gemisi", false, 4.5f, .05f, .82f, new[] { 30, 640, 60, 480, 120, 372, 232, 292, 335, 185, 366, 50, 392, -120, 285, -440f }),
        ("Arac/vapur", true, 6.5f, .08f, .15f, new[] { 146, 74, 176, 100, 236, 118, 300, 150, 366, 214f }),
        ("Arac/vapur", true, 6f, .08f, .6f, new[] { 296, -230, 290, -70, 266, 60, 185, 220, 105, 300f }),
        ("Esya/balikci_teknesi", true, 1.6f, .12f, .4f, new[] { 150, 92, 192, 72, 226, 66, 186, 128, 140, 160f }), ("Esya/balikci_teknesi", true, 1.3f, .12f, .1f, new[] { 120, 150, 84, 200, 60, 262f }), ("Esya/balikci_teknesi", true, 1.5f, .12f, .7f, new[] { 232, 26, 262, -28, 274, -96f }) };
    /// <summary>Gemileri şehir kökünün altına koyar; iç mekânda şehirle birlikte gizlenirler.</summary>
    public static void Filo(Transform kok)
    {
        foreach (var f in filo)
        {
            var pf = Resources.Load<GameObject>(f.yol); if (!pf) { Debug.LogWarning("Gemi yok: " + f.yol); continue; } var g = Instantiate(pf, kok); g.name = "Gemi_" + pf.name; foreach (var c in g.GetComponentsInChildren<Collider>()) Destroy(c); foreach (var r in g.GetComponentsInChildren<Renderer>()) r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
            var s = g.AddComponent<Gemi>(); s.Kur(f.r, f.don, f.hiz, f.salla, f.faz);
        }
    }
    void Kur(float[] r, bool d, float h, float sl, float fz)
    {
        rota = Yumusat(r); uz = new float[rota.Length]; for (int i = 1; i < rota.Length; i++) uz[i] = uz[i - 1] + Vector3.Distance(rota[i - 1], rota[i]); don = d; hiz = h; salla = sl; faz = fz; yol = fz * uz[^1]; dudukVar = name.EndsWith("vapur"); dudukT = 20 + fz * 40; transform.SetPositionAndRotation(Nokta(yol), Yon(yol));
    }
    static Vector3[] Yumusat(float[] r)
    {
        int n = r.Length / 2; Vector3 P(int i) { i = Mathf.Clamp(i, 0, n - 1); return new Vector3(r[i * 2], 0, r[i * 2 + 1]); } var o = new System.Collections.Generic.List<Vector3>();
        for (int i = 0; i < n - 1; i++) for (int j = 0; j < 8; j++) { float t = j / 8f; Vector3 a = P(i - 1), b = P(i), c = P(i + 1), e = P(i + 2); o.Add(.5f * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t * t * t)); } o.Add(P(n - 1)); return o.ToArray();
    }
    Vector3 Nokta(float s) { s = Mathf.Clamp(s, 0, uz[^1]); int i = 1; while (i < uz.Length - 1 && uz[i] < s) i++; return Vector3.Lerp(rota[i - 1], rota[i], (s - uz[i - 1]) / Mathf.Max(.01f, uz[i] - uz[i - 1])); }
    Quaternion Yon(float s) { var d = Nokta(s + 6) - Nokta(s - 6); return Quaternion.LookRotation(geri ? -d : d); }
    void Update()
    {
        float dt = Time.deltaTime, son = uz[^1]; if (mola > 0) mola -= dt; else { float u = don ? Mathf.Clamp(Mathf.Min(yol, son - yol) / 22, .12f, 1) : 1; yol += (geri ? -1 : 1) * hiz * u * dt; if (yol >= son || yol <= 0) { if (don) { geri = yol >= son; yol = Mathf.Clamp(yol, .01f, son - .01f); mola = 14; } else yol = 0; } }
        float z = Time.time * .7f + faz * 9; var p = Nokta(yol); p.y = Mathf.Sin(z) * salla; transform.position = p; var q = Yon(yol) * Quaternion.Euler(Mathf.Cos(z * .9f) * salla * 5, 0, Mathf.Sin(z * .8f) * salla * 10); transform.rotation = mola > 0 && don ? Quaternion.RotateTowards(transform.rotation, q, 16 * dt) : Quaternion.Slerp(transform.rotation, q, 2 * dt);
        if (dudukVar && (dudukT -= dt) < 0) { dudukT = 70 + faz * 50; SesYonetici.I.EfektYer("vapur", p, .5f, .95f + faz * .1f); }
    }
}
