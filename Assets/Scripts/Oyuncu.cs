using UnityEngine;

/// <summary>Üçüncü şahıs Orhan: yürüme, koşma, arabaya binme, kıyafet.</summary>
public class Oyuncu : MonoBehaviour
{
    public Karakter K; CharacterController cc; float dusey, hiz, adimT; public bool Kosuyor { get; private set; }
    public bool Tasiyor; public string Kiyafet = "orhan"; float durT, bekleT; Vector3 guvenli; float guvenliT;
    void Awake() { cc = GetComponent<CharacterController>(); }
    public void KiyafetDegistir(string id)
    {
        if (K && Kiyafet == id) return; Kiyafet = id; if (K) Destroy(K.gameObject);
        K = Karakter.Yarat(id, transform.position, transform.rotation, transform); K.Oynat("idle", 0);
    }
    public void Isinla(Vector3 p, Quaternion q)
    {
        oturuyor = false; cc.enabled = false; transform.SetPositionAndRotation(p + Vector3.up * .05f, Quaternion.Euler(0, q.eulerAngles.y, 0)); cc.enabled = true; dusey = 0; hiz = 0; guvenli = p; Physics.SyncTransforms();
        if (K) { K.transform.localPosition = Vector3.zero; K.transform.localRotation = Quaternion.identity; }
    }
    /// <summary>Kapıdan içeri birkaç adım: kamera sırtına yapışmasın. Önü doluysa olduğu yerde kalır.</summary>
    public void IceriAdim(float m) { cc.Move(transform.forward * m); guvenli = transform.position; }
    public void Bin()
    {
        var a = Oyun.I.Araba; a.Iceride = true; Kosuyor = false; hiz = 0; cc.enabled = false; transform.SetParent(a.transform); transform.localPosition = a.KoltukYeri; transform.localRotation = Quaternion.identity; K.Oynat("direksiyon", 0);
        SesYonetici.I.Efekt("kapi_araba"); Oyun.I.Kam.ArabaModu();
    }
    public void ArabadanIn()
    {
        var a = Oyun.I.Araba; a.Dur(); a.Iceride = false; transform.SetParent(null);
        // Sol kapı, sağ kapı, arka, ön: duvarın ya da başka arabanın içine düşmeyen ilk yer
        var at = a.transform; Vector3 p = at.position - at.right * 1.9f, bas = at.position + Vector3.up; int mk = LayerMask.GetMask("Bina", "Kucuk", "Orta", "Araba");
        foreach (var d in new[] { -at.right * 1.9f, at.right * 1.9f, -at.forward * 3.2f, at.forward * 3.2f, (-at.right - at.forward) * 2.6f, (at.right - at.forward) * 2.6f })
        {
            var h = Oyun.Zemin(at.position + d); bool dolu = Physics.CheckCapsule(h + Vector3.up * .6f, h + Vector3.up * 1.5f, .3f, mk) || Physics.Linecast(bas, h + Vector3.up, LayerMask.GetMask("Bina", "Kucuk", "Orta")) || Mathf.Abs(h.y - at.position.y) > 1.2f;
            if (!dolu) { p = h; break; }
        }
        Isinla(Oyun.Zemin(p), a.transform.rotation); K.Oynat("idle", 0); SesYonetici.I.Efekt("kapi_araba"); Oyun.I.Kam.TakipModu();
    }
    void Update()
    {
        var o = Oyun.I; if (!K || o.Araba.Iceride || oturuyor || !cc.enabled) return;
        bool serbest = o.Durumu == OyunDurumu.Oynuyor; Vector2 g = serbest ? Girdi.Hareket : Vector2.zero; float dt = Time.deltaTime;
        Kosuyor = serbest && Girdi.KosuyorMu && g.magnitude > .3f && !Tasiyor && o.D.enerji > 4;
        float hedef = g.magnitude * (Kosuyor ? 5.4f : Tasiyor ? 2.1f : 2.3f) * (o.D.tok < 8 ? .8f : 1); hiz = Mathf.MoveTowards(hiz, hedef, dt * 14);
        Vector3 ileri = Vector3.ProjectOnPlane(o.Kam.transform.forward, Vector3.up).normalized, yon = ileri * g.y + Vector3.Cross(Vector3.up, ileri) * g.x;
        if (yon.sqrMagnitude > .01f) transform.rotation = Quaternion.RotateTowards(transform.rotation, Quaternion.LookRotation(yon), 620 * dt);
        dusey = cc.isGrounded ? -2 : dusey - 18 * dt;
        cc.Move((transform.forward * hiz + Vector3.up * dusey) * dt);
        // Haritadan düşme güvenliği
        if (cc.isGrounded) { guvenliT += dt; if (guvenliT > 1) { guvenliT = 0; guvenli = transform.position; } } else if (transform.position.y < guvenli.y - 12) Isinla(guvenli, transform.rotation);
        if (!serbest) { if (hiz < .15f && (K.Simdiki is "yuru" or "kos")) K.Oynat("idle", .2f); return; }
        if (hiz > .15f)
        {
            K.Oynat(Tasiyor ? "tasi" : Kosuyor ? "kos" : "yuru", .18f, Kosuyor ? Mathf.Clamp(hiz / 5.4f, .7f, 1.1f) : Mathf.Clamp(hiz / (Tasiyor ? 2.4f : 1.4f), .6f, 1.65f)); durT = 0;
            adimT += dt * hiz; if (adimT > (Kosuyor ? 1.9f : 1.25f)) { adimT = 0; SesYonetici.I.Efekt("adim_" + Random.Range(1, 5), .28f, Random.Range(.92f, 1.08f)); }
        }
        else if (Time.time > bekleT)
        {
            durT += dt; K.Oynat(Tasiyor ? "tasi" : "idle", .25f, Tasiyor ? .01f : 1);
            if (durT > 14 && !Tasiyor) { durT = 0; Poz("hava_at", 3); SesYonetici.I.LafAt("orhan_ic", K, null, 30); }
        }
    }
    bool oturuyor;
    /// <summary>Sandalyede otururken yürüme ve yerçekimi kapanır.</summary>
    public void Otur(bool v) { if (v && !oturuyor) transform.position += Vector3.down * .05f; oturuyor = v; Kosuyor = false; hiz = 0; cc.enabled = !v; if (!v) K.Oynat("idle", 0); }
    /// <summary>Kısa süreli jest: bitene kadar bekleme animasyonu ezmez.</summary>
    public void Poz(string anim, float sure) { K.Oynat(anim); bekleT = Time.time + sure; }
}
