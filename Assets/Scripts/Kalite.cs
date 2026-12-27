using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// <summary>Görüntü kademesi. "Oto" telefona bakarak başlar; kare süresi uzarsa önce çözünürlüğü, sonra kademeyi düşürür.</summary>
public class Kalite : MonoBehaviour
{
    static readonly float[] olcek = { .66f, .84f, 1 }, uzak = { 210, 380, 700 }; static int k = 1; static float ek = 1; static bool oto; float top, isinma = 6; int n, kotu, iyi;
    public static int Trafik => PlayerPrefs.GetInt("kalite", 9) is var s && (s == 9 ? Tahmin() : s) is var q && q == 0 ? 4 : q == 1 ? 6 : 8;
    static int Tahmin() { int r = SystemInfo.systemMemorySize, g = SystemInfo.graphicsMemorySize; return r < 3600 || SystemInfo.processorCount < 6 ? 0 : r > 7400 && g > 1800 ? 2 : 1; }
    public static void Uygula(int sec) { oto = sec == 9; ek = 1; k = oto ? Tahmin() : sec; Kur(); }
    static void Kur()
    {
        if (GraphicsSettings.currentRenderPipeline is UniversalRenderPipelineAsset u) { u.renderScale = olcek[k] * ek; u.shadowDistance = k == 0 ? 16 : k == 1 ? 34 : 55; u.shadowCascadeCount = k == 2 ? 2 : 1; u.msaaSampleCount = k == 0 ? 1 : k == 1 ? 2 : 4; u.maxAdditionalLightsCount = k == 0 ? 1 : k == 1 ? 3 : 4; }
        QualitySettings.globalTextureMipmapLimit = k == 0 ? 1 : 0; QualitySettings.lodBias = k == 0 ? .7f : k == 1 ? 1 : 1.5f;
        var c = Camera.main; if (c) { c.farClipPlane = Mathf.Max(uzak[k], 600); var m = new float[32]; m[9] = uzak[k]; m[10] = k == 0 ? 45 : 70; m[11] = k == 0 ? 90 : 150; m[13] = k == 0 ? 38 : k == 1 ? 60 : 90; c.layerCullDistances = m; c.layerCullSpherical = true; if (c.TryGetComponent<UniversalAdditionalCameraData>(out var d)) d.renderPostProcessing = k > 0; }
        if (Yayalar.I) Yayalar.I.Sayi = k == 0 ? 6 : k == 1 ? 10 : 14; 
    }
    void Update()
    {
        if (!oto) return; float dt = Time.unscaledDeltaTime; if (dt > .25f) return; if (isinma > 0) { isinma -= dt; return; }
        top += dt; if (++n < 120) return; float ort = top / n, hedef = 1f / Mathf.Max(30, Mathf.Min(60, Application.targetFrameRate)); top = 0; n = 0;
        if (ort > hedef * 1.22f) { iyi = 0; if (++kotu >= 2) { kotu = 0; if (ek > .8f) ek -= .1f; else if (k > 0) { k--; ek = 1; } else if (Application.targetFrameRate > 30) Application.targetFrameRate = 30; Kur(); isinma = 2; } }
        else { kotu = 0; if (ort < hedef * 1.04f && ek < 1 && ++iyi > 12) { iyi = 0; ek += .1f; Kur(); } }
    }
}
