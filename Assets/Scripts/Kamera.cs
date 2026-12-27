using System.Collections;
using UnityEngine;

/// <summary>Omuz üstü takip, araba, iç mekân, sohbet çekimi ve menü kamerası.</summary>
public class Kamera : MonoBehaviour
{
    enum Mod { Takip, Araba, Ic, Cekim, Menu } Mod mod = Mod.Menu, donus = Mod.Takip;
    float yaw, pit = 14, uzak = 4.6f, mesafe = 4.6f, elleT, sarsinti; Vector3 menuP, cekP, cekBak, odak; Camera cam; string icAd = ""; float fov = 55, fovHedef = 55;
    Light dolgu; void Awake() { cam = GetComponent<Camera>(); dolgu = new GameObject("Dolgu").AddComponent<Light>(); dolgu.transform.SetParent(transform, false); dolgu.transform.localPosition = new Vector3(-.5f, .5f, 0); dolgu.type = LightType.Point; dolgu.range = 5; dolgu.intensity = 1.5f; dolgu.color = new Color(1, .84f, .66f); dolgu.shadows = LightShadows.None; dolgu.enabled = false; }
    float menuA; public void MenuModu(Vector3 p, float a) { mod = Mod.Menu; menuP = p; menuA = a; Arka(false); }
    public void TakipModu() { mod = donus = Mod.Takip; uzak = 4.4f; fovHedef = 56; Arka(false); Arkaya(); }
    public void ArabaModu() { mod = donus = Mod.Araba; uzak = 7.2f; fovHedef = 60; Arka(false); Arkaya(); }
    public void IcModu(string ad) { mod = donus = Mod.Ic; icAd = ad; bool acik = ad == "sahne_sinir"; uzak = acik ? 4.6f : 3.4f; fovHedef = acik ? 56 : 62; Arka(!acik); IcKur(ad, acik); Arkaya(); }
    Renderer on, tavan; Bounds oda; bool odaVar;
    /// <summary>Oda sınırını alır: gezinirken kamera duvarın dışına çıkmaz; ön duvar ve tavan yalnız kamera dışarıdaysa gizlenir.</summary>
    void IcKur(string ad, bool acik)
    {
        on = tavan = null; odaVar = false; if (acik) return;
        foreach (var r in Oyun.I.MekanObj(ad).GetComponentsInChildren<Renderer>(true)) { if (r.name.StartsWith("DuvarOn")) on = r; else if (r.name.StartsWith("Tavan")) tavan = r; else if (r.name.StartsWith("Govde")) { oda = r.bounds; odaVar = true; } }
        if (odaVar) oda.Expand(-.28f);
    }
    void OdaGuncelle()
    {
        if (!odaVar || Oyun.I.IcMekan == "") return; var p = transform.position;
        if (mod == Mod.Ic) { p.x = Mathf.Clamp(p.x, oda.min.x + .22f, oda.max.x - .22f); p.z = Mathf.Clamp(p.z, oda.min.z + .22f, oda.max.z - .22f); p.y = Mathf.Min(p.y, oda.max.y - .1f); transform.position = p; }
        if (on) on.enabled = p.z < oda.max.z; if (tavan) tavan.enabled = p.y < oda.max.y;
    }
    void Arka(bool ic) { cam.clearFlags = ic ? CameraClearFlags.SolidColor : CameraClearFlags.Skybox; cam.backgroundColor = new Color(.09f, .07f, .08f); }
    public void Arkaya() { yaw = Oyun.I.Oyuncu.transform.eulerAngles.y; pit = 14; odak = Hedef(); mesafe = uzak; }
    public void CekimBitir() { if (mod == Mod.Cekim) { mod = donus; odak = Hedef(); fovHedef = donus == Mod.Ic ? 62 : 56; } }
    public void Sars(float s) => sarsinti = Mathf.Max(sarsinti, s);

    /// <summary>Konuşanı, dinleyenin omuz hizasından gösterir. Araya duvar girerse öteki omza geçer.</summary>
    public void Cek(Vector3 konusan, Vector3 dinleyen, bool kes, float yakin = 1.55f)
    {
        var d = konusan - dinleyen; d.y = 0; float ara = d.magnitude; if (ara < .2f) { d = Vector3.forward; ara = 9; } d.Normalize(); yakin = Mathf.Clamp(ara - .4f, .95f, yakin); // dinleyenin kafasının önünde kalır
        var herkes = FindObjectsByType<Karakter>(FindObjectsSortMode.None); var sag = Vector3.Cross(Vector3.up, d);
        Vector3 en = konusan; float iyi = -9;
        foreach (var yan in new[] { .62f, -.62f, 1.1f, -1.1f })
        {
            var p = konusan - d * yakin + sag * yan + Vector3.up * .08f; var y = p - konusan; float u = y.magnitude;
            float s = Physics.SphereCast(konusan, .12f, y / u, out var h, u, MaskeCekim) ? h.distance : u; bool acik = s >= u - .01f;
            foreach (var k in herkes) { var b = k.Kafa.position - konusan; if (b.sqrMagnitude < .02f || b.sqrMagnitude > 9) continue; float t = Mathf.Clamp(Vector3.Dot(b, y / u), 0, u + .15f); if (t > .1f && (b - y / u * t).magnitude < .3f) { s -= 1; acik = false; break; } } // araya giren biri var mı
            if (s > iyi + .1f) { iyi = s; en = konusan + y / u * Mathf.Max(.7f, (h.collider ? h.distance : u) - .05f); }
            if (acik) break;
        }
        CekSabit(en, konusan + sag * .08f + Vector3.down * .06f, kes, 42);
    }
    public void CekSabit(Vector3 p, Vector3 bak, bool kes, float f = 46)
    {
        mod = Mod.Cekim; cekP = p; cekBak = bak; fovHedef = f; if (kes) { transform.position = p; odak = bak; fov = f; transform.LookAt(bak); }
    }
    /// <summary>Çekimde duvarın yanında araba ve büyük eşya da engeldir.</summary>
    public static int MaskeCekim => Oyun.MaskeEngel | LayerMask.GetMask("Araba", "Orta");
    Vector3 Hedef()
    {
        var o = Oyun.I; if (mod == Mod.Araba || donus == Mod.Araba && o.Araba.Iceride) return o.Araba.transform.position + Vector3.up * 1.5f;
        return o.Oyuncu.transform.position + Vector3.up * 1.52f;
    }
    void LateUpdate()
    {
        float dt = Time.unscaledDeltaTime; if (Time.timeScale == 0) return; fov = Mathf.Lerp(fov, fovHedef, 1 - Mathf.Exp(-5 * dt));
        switch (mod)
        {
            case Mod.Menu: { float a = menuA + Mathf.Sin(Time.time * .16f) * 24; var y = Quaternion.Euler(0, a, 0) * new Vector3(0, .9f, -6.2f); var p = menuP + y; if (Physics.SphereCast(menuP, .2f, y.normalized, out var h, y.magnitude, Oyun.MaskeEngel)) p = menuP + y.normalized * Mathf.Max(2.6f, h.distance); transform.position = p; transform.LookAt(menuP + Vector3.up * .3f + transform.right * -1.2f); fovHedef = 50; break; }
            case Mod.Cekim: { float k = 1 - Mathf.Exp(-4 * dt); odak = Vector3.Lerp(odak, cekBak, k); transform.position = Vector3.Lerp(transform.position, cekP, k) + transform.right * Mathf.Sin(Time.time * .6f) * .0015f; transform.LookAt(odak); break; }
            default:
                {
                    var b = Girdi.Bakis; Girdi.Bakis = Vector2.zero;
#if UNITY_EDITOR || UNITY_STANDALONE
                    if (Input.GetMouseButton(1)) b += new Vector2(Input.GetAxis("Mouse X"), Input.GetAxis("Mouse Y")) * 14;
#endif
                    if (b.sqrMagnitude > .2f) elleT = Time.time; yaw += b.x * .16f; pit = Mathf.Clamp(pit - b.y * .11f, -8, 58);
                    if (mod == Mod.Araba)
                    {
                        var ar = Oyun.I.Araba; if (Time.time - elleT > 1.2f && Mathf.Abs(ar.Hiz) > 1) { yaw = Mathf.LerpAngle(yaw, ar.transform.eulerAngles.y + (ar.Hiz < -1.5f ? 180 : 0), 1 - Mathf.Exp(-2.6f * dt)); pit = Mathf.Lerp(pit, 13, dt * 1.5f); }
                        fovHedef = 58 + Mathf.Abs(ar.Hiz) * .7f;
                    }
                    else if (Time.time - elleT > 2f && Girdi.Hareket.y > .2f) yaw = Mathf.LerpAngle(yaw, Oyun.I.Oyuncu.transform.eulerAngles.y, 1 - Mathf.Exp(-.9f * dt));
                    var hedef = Hedef(); odak = mod == Mod.Araba ? hedef : Vector3.Lerp(odak, hedef, 1 - Mathf.Exp(-14 * dt)); if ((odak - hedef).sqrMagnitude > 25) odak = hedef;
                    var q = Quaternion.Euler(pit, yaw, 0); var geri = q * Vector3.back; float u = uzak; Physics.queriesHitBackfaces = mod != Mod.Ic; // tente gibi tek yüzlü ağlara alttan da çarpsın
                    if (Physics.SphereCast(odak, .22f, geri, out var h, uzak, Oyun.MaskeEngel)) u = Mathf.Max(.9f, h.distance);
                    if (mod == Mod.Takip && Physics.CheckSphere(odak + geri * u, .2f, MaskeCekim) && Physics.SphereCast(odak, .18f, geri, out h, u, MaskeCekim)) u = Mathf.Max(.9f, h.distance); // tezgâhın, arabanın içine girmesin
                    mesafe = u < mesafe ? Mathf.Lerp(mesafe, u, 1 - Mathf.Exp(-22 * dt)) : Mathf.Lerp(mesafe, u, 1 - Mathf.Exp(-3.5f * dt));
                    var pp = odak + geri * mesafe; float omuz = mod == Mod.Araba ? 0 : .38f * Mathf.Clamp01((mesafe - 1) / 2); if (omuz > .01f && Physics.SphereCast(pp, .16f, q * Vector3.right, out h, omuz, MaskeCekim)) omuz = h.distance; Physics.queriesHitBackfaces = false; transform.SetPositionAndRotation(pp + q * Vector3.right * omuz, q); break;
                }
        }
        if (sarsinti > 0) { sarsinti -= dt * 1.6f; transform.position += Random.insideUnitSphere * sarsinti * .12f; }
        OdaGuncelle(); cam.fieldOfView = fov; dolgu.enabled = mod == Mod.Cekim && GunDongusu.I.Gece && Oyun.I.IcMekan == ""; // gece konuşurken yüz seçilsin
    }
}
