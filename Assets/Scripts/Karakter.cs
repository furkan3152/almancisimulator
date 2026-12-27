using UnityEngine;

/// <summary>Animasyon, göz kırpma, ağız oynatma ve kafa çevirme. Tüm insanlar aynı iskeleti paylaşır.</summary>
public class Karakter : MonoBehaviour
{
    public string Kim; public string Simdiki { get; private set; } = "";
    Animator anim; Transform kafa, cene, kapSol, kapSag, kasSol, kasSag; Quaternion cene0, kap0, kap1, kas0, kas1;
    float agiz, agizHedef, kirpma, kasT; Transform bak; float bakAg; Renderer goruntu;
    /// <summary>Hareketlerin çizildiği iskeletin kalça konumu; boy farkını kapatmak için.</summary>
    public Vector3 AnimKalca; Transform kalca; Vector3 kalca0, sonYazilan, hamKalca;
    public Transform Kafa => kafa ? kafa : transform;
    public Transform ElSag { get; private set; }

    public static Karakter Yarat(string id, Vector3 p, Quaternion q, Transform ust = null)
    {
        var pf = Resources.Load<GameObject>("Karakter/" + id);
        if (!pf) { Debug.LogError("Karakter yok: " + id); pf = Resources.Load<GameObject>("Karakter/amca2"); }
        var g = Instantiate(pf, p, q, ust); g.name = id; var k = g.GetComponent<Karakter>(); if (!k) k = g.AddComponent<Karakter>(); k.Kim = id; return k;
    }
    void Awake()
    {
        anim = GetComponentInChildren<Animator>(); goruntu = GetComponentInChildren<Renderer>();
        foreach (var t in GetComponentsInChildren<Transform>()) switch (t.name)
        {
            case "Kafa": kafa = t; break; case "Cene": cene = t; cene0 = t.localRotation; break;
            case "KapakSol": kapSol = t; kap0 = t.localRotation; break; case "KapakSag": kapSag = t; kap1 = t.localRotation; break;
            case "KasSol": kasSol = t; kas0 = t.localRotation; break; case "KasSag": kasSag = t; kas1 = t.localRotation; break;
            case "ElR": ElSag = t; break; case "Kalca": kalca = t; kalca0 = t.localPosition; hamKalca = AnimKalca; break;
        }
        kirpma = Random.Range(1f, 4f);
    }
    public void Oynat(string ad, float gecis = .25f, float hiz = 1)
    {
        if (anim) anim.speed = hiz;
        if (ad == Simdiki || !anim) return;
        int h = Animator.StringToHash(ad); if (!anim.HasState(0, h)) { Debug.LogWarning($"Animasyon yok: {ad}"); return; }
        Simdiki = ad; anim.CrossFadeInFixedTime(h, gecis, 0, ad is "idle" or "yuru" or "otur" ? Random.value : 0);
    }
    void OnDisable() => Simdiki = "";   // Animator kapanınca başa döner; aynı hareket yeniden başlatılabilsin
    public void Agiz(float v) => agizHedef = v;
    public void Bak(Transform t) => bak = t;

    void LateUpdate()
    {
        if (Time.deltaTime <= 0 || !goruntu || !goruntu.isVisible) return;
        float dt = Time.deltaTime;
        if (kalca && AnimKalca != Vector3.zero) { if (kalca.localPosition != sonYazilan) hamKalca = kalca.localPosition; float o = kalca0.magnitude / AnimKalca.magnitude; var oranli = kalca0 + (hamKalca - AnimKalca) * o; kalca.localPosition = sonYazilan = Simdiki is "otur" or "otur_cay" or "zar_at" or "direksiyon" ? Vector3.Lerp(oranli, hamKalca, .8f) : oranli; } // koltuk yüksekliği boya göre değişmez
        agiz = Mathf.Lerp(agiz, agizHedef, 1 - Mathf.Exp(-22 * dt));
        if (cene) cene.localRotation = cene0 * Quaternion.Euler(-agiz * 20, 0, 0);
        kasT = Mathf.Lerp(kasT, agizHedef > .3f ? 1 : 0, dt * 4);
        if (kasSol) kasSol.localRotation = kas0 * Quaternion.Euler(kasT * 8, 0, 0); if (kasSag) kasSag.localRotation = kas1 * Quaternion.Euler(kasT * 8, 0, 0);
        kirpma -= dt; float k = kirpma < .14f ? Mathf.Sin(Mathf.Clamp01(kirpma / .14f) * Mathf.PI) : 0; if (kirpma < 0) kirpma = Random.Range(1.8f, 5f);
        if (kapSol) kapSol.localRotation = kap0 * Quaternion.Euler(k * KapakAci, 0, 0); if (kapSag) kapSag.localRotation = kap1 * Quaternion.Euler(k * KapakAci, 0, 0);
        bakAg = Mathf.MoveTowards(bakAg, bak ? 1 : 0, dt * 2.5f);
        if (kafa && bak && bakAg > 0)
        {
            var yon = transform.InverseTransformDirection(bak.position - kafa.position);
            float yaw = Mathf.Clamp(Mathf.Atan2(yon.x, yon.z) * Mathf.Rad2Deg, -60, 60), pit = Mathf.Clamp(-Mathf.Atan2(yon.y, new Vector2(yon.x, yon.z).magnitude) * Mathf.Rad2Deg, -25, 25);
            kafa.rotation = Quaternion.Slerp(Quaternion.identity, Quaternion.AngleAxis(yaw, transform.up) * Quaternion.AngleAxis(pit, transform.right), bakAg) * kafa.rotation;
        }
    }
    public static float KapakAci = -38;
}
