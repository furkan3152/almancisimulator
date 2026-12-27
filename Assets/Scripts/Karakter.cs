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

    public static Karakter Yarat(string id, Vector3 p, Quaternion q, Transform ust = null, string model = null)
    {
        var pf = Resources.Load<GameObject>("Karakter/" + (model ?? id)); if (!pf && model != null) { Debug.LogError("Karakter yok: " + model); pf = Resources.Load<GameObject>("Karakter/" + id); }
        if (!pf) { Debug.LogError("Karakter yok: " + id); pf = Resources.Load<GameObject>("Karakter/amca2"); }
        var g = Instantiate(pf, p, q, ust); g.name = id; var k = g.GetComponent<Karakter>(); if (!k) k = g.AddComponent<Karakter>(); k.Kim = id; return k;
    }
    // Hareketler göbekliye göre çizildi; ince kişinin kolu boşta ve yürürken gövdeye yaklaşır.
    readonly Transform[] kol = new Transform[2]; float kolAg;
    static float KolKis(string k) => k is "emre" or "emre_takim" or "kadir_takim" or "elif" or "cenk" or "sercan" or "melisa" or "ozan" or "genc_e" or "genc_k" or "tayfun" or "dilara" or "gumruk" or "krueger" or "kadir" or "cocuk_e" or "cocuk_k" or "turist_k" ? 9 : k is "orhan" or "rustem" or "orhan_is" or "orhan_takim" or "saban" or "bulent" or "turist_e" or "nevzat" or "dayi2" or "polis" or "simitci" or "nurten" or "rifat" ? 5 : 2;
    void Awake()
    {
        anim = GetComponentInChildren<Animator>(); goruntu = GetComponentInChildren<Renderer>();
        foreach (var t in GetComponentsInChildren<Transform>()) switch (t.name)
        {
            case "Kafa": kafa = t; break; case "Cene": cene = t; cene0 = t.localRotation; break;
            case "KapakSol": kapSol = t; kap0 = t.localRotation; break; case "KapakSag": kapSag = t; kap1 = t.localRotation; break;
            case "KasSol": kasSol = t; kas0 = t.localRotation; break; case "KasSag": kasSag = t; kas1 = t.localRotation; break;
            case "ElR": ElSag = t; break; case "Kalca": kalca = t; kalca0 = t.localPosition; hamKalca = AnimKalca; break;
            case "UstKolL": kol[0] = t; break; case "UstKolR": kol[1] = t; break;
        }
        kirpma = Random.Range(1f, 4f);
    }
    /// <summary>Araba çarpınca fark edilsin diye gövdeye tetik ekler; oyuncunun yolunu kapatmaz.</summary>
    public void CarpanEkle() { gameObject.layer = LayerMask.NameToLayer("Karakter"); var c = gameObject.AddComponent<CapsuleCollider>(); c.isTrigger = true; c.center = new Vector3(0, .9f, 0); c.height = 1.8f; c.radius = .32f; }
    public void Oynat(string ad, float gecis = .25f, float hiz = 1)
    {
        if (anim) anim.speed = hiz;
        if (ad == Simdiki || !anim) return;
        int h = Animator.StringToHash(ad); if (!anim.HasState(0, h) && Yedek(ad) is string y) { if (y == Simdiki) return; ad = y; h = Animator.StringToHash(ad); } if (!anim.HasState(0, h)) { Debug.LogWarning($"Animasyon yok: {ad}"); return; }
        Simdiki = ad; anim.CrossFadeInFixedTime(h, gecis, 0, ad is "idle" or "yuru" or "otur" or "dinle" or "otur_dinle" ? Random.value : 0);
    }
    public bool Oturuyor => Simdiki.StartsWith("otur");
    static string Yedek(string a) => a.StartsWith("otur") ? "otur" : a switch { "dinle" or "kol_bagla" or "cay_tasi" => "idle", "anlat_buyuk" or "sevin" => "konus_heyecan", "para_ver" => "el_uzat", _ => "konus1" };
    void OnDisable() => Simdiki = "";   // Animator kapanınca başa döner; aynı hareket yeniden başlatılabilsin
    public void Agiz(float v) => agizHedef = v;
    public void Bak(Transform t) => bak = t;

    // Tek seferlik hareket bitince son karede donmasın: bekleme hareketine yumuşak geçer.
    void Update()
    {
        if (!anim || Simdiki == "" || anim.IsInTransition(0)) return; var d = anim.GetCurrentAnimatorStateInfo(0); if (d.loop || d.normalizedTime < .97f || d.shortNameHash != Animator.StringToHash(Simdiki)) return;
        Oynat(Oturuyor || Simdiki == "zar_at" ? agizHedef > 0 ? "otur_konus" : "otur" : agizHedef > 0 ? "konus1" : "dinle", .35f);
    }
    void LateUpdate()
    {
        if (Time.deltaTime <= 0 || !goruntu || !goruntu.isVisible) return;
        float dt = Time.deltaTime;
        if (kalca && AnimKalca != Vector3.zero) { if (kalca.localPosition != sonYazilan) hamKalca = kalca.localPosition; float o = kalca0.magnitude / AnimKalca.magnitude; var oranli = kalca0 + (hamKalca - AnimKalca) * o; kalca.localPosition = sonYazilan = Oturuyor || Simdiki is "zar_at" or "direksiyon" ? Vector3.Lerp(oranli, hamKalca, .8f) : oranli; } // koltuk yüksekliği boya göre değişmez
        agiz = Mathf.Lerp(agiz, agizHedef, 1 - Mathf.Exp(-22 * dt));
        if (cene) cene.localRotation = cene0 * Quaternion.Euler(-agiz * 13, 0, 0);
        kasT = Mathf.Lerp(kasT, agizHedef > .3f ? 1 : 0, dt * 4);
        if (kasSol) kasSol.localRotation = kas0 * Quaternion.Euler(kasT * 8, 0, 0); if (kasSag) kasSag.localRotation = kas1 * Quaternion.Euler(kasT * 8, 0, 0);
        kirpma -= dt; float k = kirpma < .14f ? Mathf.Sin(Mathf.Clamp01(kirpma / .14f) * Mathf.PI) : 0; if (kirpma < 0) kirpma = Random.Range(1.8f, 5f);
        if (kapSol) kapSol.localRotation = kap0 * Quaternion.Euler(k * KapakAci, 0, 0); if (kapSag) kapSag.localRotation = kap1 * Quaternion.Euler(k * KapakAci, 0, 0);
        kolAg = Mathf.MoveTowards(kolAg, Simdiki is "idle" or "yuru" or "dinle" ? 1 : 0, dt * 4);
        if (kolAg > 0) foreach (var u in kol) if (u) u.rotation = Quaternion.AngleAxis(KolKis(Kim) * kolAg * (Vector3.Dot(transform.right, u.position - transform.position) > 0 ? -1 : 1), transform.forward) * u.rotation;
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
