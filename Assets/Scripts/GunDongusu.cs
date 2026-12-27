using UnityEngine;

/// <summary>Güneş, gökyüzü, sis, gece ışıkları. Saniyede dört kez güncellenir.</summary>
public class GunDongusu : MonoBehaviour
{
    public static GunDongusu I; public Light Gunes; public Material Gok; public Light[] SokakIsiklari = new Light[0]; float t; public bool Gece { get; private set; } int isikSira;
    [System.Serializable] struct An { public float s, siddet; public Color gunes, ust, ufuk, alt, sis; public An(float s, float i, string g, string u, string f, string a) { this.s = s; siddet = i; gunes = C(g); ust = C(u); ufuk = C(f); alt = C(a); sis = ufuk; } static Color C(string h) { ColorUtility.TryParseHtmlString(h, out var c); return c; } }
    static readonly An[] anlar = {
        new(0, .22f, "#8FA8E8", "#101A3A", "#2A3560", "#1C2036"), new(5.2f, .22f, "#8FA8E8", "#18244C", "#4A4C78", "#22263E"), new(6.6f, .75f, "#FFB27A", "#5E86C4", "#FFC79A", "#7A6A64"),
        new(9, 1.15f, "#FFEBCB", "#4C9BE8", "#CFE6F4", "#8C8577"), new(13, 1.25f, "#FFF6E4", "#3F8FE4", "#C6E3F5", "#948C7C"), new(17, 1.15f, "#FFDCA0", "#4B8FDC", "#F4DDBB", "#8C7C6A"),
        new(19.2f, .85f, "#FF9A58", "#5A6CB4", "#FFB07A", "#77605E"), new(20.6f, .32f, "#B896D8", "#2A3270", "#8A5F92", "#34304C"), new(22, .22f, "#8FA8E8", "#121C40", "#303A68", "#1E2238"), new(24, .22f, "#8FA8E8", "#101A3A", "#2A3560", "#1C2036") };
    void Awake() => I = this;
    void Start() => Uygula(true);
    void Update() { t -= Time.deltaTime; if (t > 0) return; t = .25f; Uygula(false); }
    static readonly int Ust = Shader.PropertyToID("_Ust"), Ufuk = Shader.PropertyToID("_Ufuk"), Alt = Shader.PropertyToID("_Alt"), GunesY = Shader.PropertyToID("_GunesYon"), Yildiz = Shader.PropertyToID("_Yildiz"), GeceG = Shader.PropertyToID("_Gece");
    public void Uygula(bool hemen)
    {
        if (!Oyun.I) return; float s = Mathf.Repeat(Oyun.I.D.saat, 24); int i = 0; while (i < anlar.Length - 2 && anlar[i + 1].s <= s) i++; var a = anlar[i]; var b = anlar[i + 1]; float k = Mathf.InverseLerp(a.s, b.s, s);
        bool ic = Oyun.I.IcMekan != "" && Oyun.I.IcMekan != "sahne_sinir"; Color ufuk = Color.Lerp(a.ufuk, b.ufuk, k), ust = Color.Lerp(a.ust, b.ust, k), alt = Color.Lerp(a.alt, b.alt, k);
        Gece = s < 6 || s > 19.8f; float yuk = Gece ? 48 : Mathf.Lerp(16, 58, Mathf.Sin(Mathf.InverseLerp(5.5f, 20.5f, s) * Mathf.PI)); float yon = Gece ? 140 : Mathf.Lerp(80, 285, Mathf.InverseLerp(5.5f, 20.5f, s));
        float isik = Mathf.Max(Mathf.InverseLerp(6.8f, 6, s), Mathf.InverseLerp(18.9f, 19.6f, s)); Shader.SetGlobalFloat(GeceG, isik);
        if (ic) { Gunes.color = new Color(1, .9f, .76f); Gunes.intensity = .85f; Gunes.transform.rotation = Quaternion.Euler(62, 25, 0); RenderSettings.ambientSkyColor = new Color(.62f, .53f, .46f); RenderSettings.ambientEquatorColor = new Color(.52f, .43f, .37f); RenderSettings.ambientGroundColor = new Color(.33f, .26f, .23f); RenderSettings.fog = false; return; }
        Gunes.color = Color.Lerp(a.gunes, b.gunes, k); Gunes.intensity = Mathf.Lerp(a.siddet, b.siddet, k); Gunes.transform.rotation = Quaternion.Euler(yuk, yon, 0);
        RenderSettings.ambientSkyColor = Color.Lerp(ust, Color.white, Gece ? .08f : .25f) * (Gece ? 1.9f : .95f); RenderSettings.ambientEquatorColor = ufuk * (Gece ? 1.35f : .8f); RenderSettings.ambientGroundColor = alt * (Gece ? 1.3f : .8f);
        RenderSettings.fog = true; RenderSettings.fogColor = Color.Lerp(ufuk, ust, .15f); RenderSettings.fogStartDistance = 90; RenderSettings.fogEndDistance = 620;
        if (Gok) { Gok.SetColor(Ust, ust); Gok.SetColor(Ufuk, ufuk); Gok.SetColor(Alt, alt); Gok.SetVector(GunesY, -Gunes.transform.forward); Gok.SetFloat(Yildiz, Gece ? 1 : 0); }
        // Yalnız oyuncuya en yakın 4 sokak lambası gerçek ışık verir
        if (SokakIsiklari.Length > 0) SokakIsiklariGuncelle(isik > .5f);
    }
    Vector3[] lambaYer; void SokakIsiklariGuncelle(bool ac)
    {
        if (lambaYer == null) { var l = new System.Collections.Generic.List<Vector3>(); foreach (var e in Veri.Harita.esya) if (e.m == "sokak_lambasi") l.Add(e.P + Vector3.up * 4.2f); lambaYer = l.ToArray(); }
        foreach (var i in SokakIsiklari) i.enabled = ac && lambaYer.Length > 0; if (!ac) return; var p = Oyun.I.Kam.transform.position + Oyun.I.Kam.transform.forward * 6;
        System.Array.Sort(lambaYer, (x, y) => (x - p).sqrMagnitude.CompareTo((y - p).sqrMagnitude)); for (int i = 0; i < SokakIsiklari.Length && i < lambaYer.Length; i++) SokakIsiklari[i].transform.position = lambaYer[i];
    }
}
