using System.Collections.Generic;
using UnityEngine;

/// <summary>Düğün konvoyu: arabalar Orhan'ın geçtiği izi takip eder, arada kornaya basar.</summary>
public class Konvoy : MonoBehaviour
{
    readonly List<Vector3> iz = new(); readonly List<Transform> arac = new(); const float Ara = 7.2f, Adim = .5f; float korna; Transform bas;
    public static Konvoy Kur(params string[] tip)
    {
        var k = new GameObject("Konvoy").AddComponent<Konvoy>(); k.bas = Oyun.I.Araba.transform; foreach (var t in tip) { var p = Resources.Load<GameObject>("Arac/" + t); if (!p) continue; var g = Instantiate(p, k.transform); foreach (var c in g.GetComponentsInChildren<Collider>()) Destroy(c); k.arac.Add(g.transform); }
        for (float u = (tip.Length + 1) * Ara; u > 0; u -= Adim) k.iz.Add(Oyun.Zemin(k.bas.position - k.bas.forward * u)); k.Diz(1); return k;
    }
    public void Bitir() => Destroy(gameObject);
    void Diz(float yum)
    {
        for (int i = 0; i < arac.Count; i++) { int n = iz.Count - 1 - Mathf.RoundToInt((i + 1) * Ara / Adim); if (n < 2) continue; var p = iz[n]; var y = iz[n] - iz[Mathf.Max(0, n - 4)]; arac[i].position = Vector3.Lerp(arac[i].position, p, yum); if (y.sqrMagnitude > .01f) arac[i].rotation = Quaternion.Slerp(arac[i].rotation, Quaternion.LookRotation(y), yum); }
    }
    void Update()
    {
        if (Vector3.Distance(bas.position, iz[^1]) > Adim) { iz.Add(bas.position); if (iz.Count > 400) iz.RemoveRange(0, 150); } Diz(1 - Mathf.Exp(-7 * Time.deltaTime));
        if ((korna -= Time.deltaTime) < 0 && arac.Count > 0) { korna = Random.Range(2.5f, 5); SesYonetici.I.EfektYer("korna", arac[Random.Range(0, arac.Count)].position, .5f, Random.Range(.85f, 1.2f)); }
    }
}
