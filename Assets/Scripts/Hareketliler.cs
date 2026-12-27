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
