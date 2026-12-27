using UnityEngine;

/// <summary>Orhan'ın sedanı. Hafif oyun tarzı sürüş: hız ve yön doğrudan hesaplanır, çarpışmayı fizik motoru çözer.</summary>
[RequireComponent(typeof(Rigidbody))]
public class Araba : MonoBehaviour
{
    public bool Iceride; public float Hiz { get; private set; } public Vector3 KoltukYeri = new(-.38f, .19f, .05f);
    Rigidbody rb; Transform govde; readonly Transform[] teker = new Transform[4]; Transform direksiyon, yuk; AudioSource motor, frenSes;
    float don, egim, govdeYat, govdeKafa, oncekiHiz, donus; public float KornaT = -9; public float ToplamYol; Quaternion dir0; readonly Quaternion[] tek0 = new Quaternion[4]; Vector3 normal = Vector3.up; Light[] far; public Renderer Toz;
    void Awake()
    {
        rb = GetComponent<Rigidbody>(); rb.useGravity = false; rb.constraints = RigidbodyConstraints.FreezeRotation; rb.interpolation = RigidbodyInterpolation.Interpolate; rb.mass = 1400; rb.collisionDetectionMode = CollisionDetectionMode.ContinuousDynamic;
        string[] ad = { "TekerFL", "TekerFR", "TekerRL", "TekerRR" };
        foreach (var t in GetComponentsInChildren<Transform>(true)) { for (int i = 0; i < 4; i++) if (t.name == ad[i]) { teker[i] = t; tek0[i] = t.localRotation; } if (t.name == "Govde") govde = t; if (t.name == "Direksiyon") { direksiyon = t; dir0 = Quaternion.Inverse(t.localRotation); /* modelde simit sürücüye doğru yatık */ } if (t.name == "TavanYuk") yuk = t; }
        motor = Ses("motor_devir"); frenSes = Ses("fren"); frenSes.loop = false; far = GetComponentsInChildren<Light>(true);
    }
    AudioSource Ses(string ad) { var a = gameObject.AddComponent<AudioSource>(); a.clip = Resources.Load<AudioClip>("Efekt/" + ad); a.loop = true; a.playOnAwake = false; a.spatialBlend = .6f; a.minDistance = 4; a.maxDistance = 35; a.rolloffMode = AudioRolloffMode.Linear; return a; }
    public void YukGoster(bool v) { if (yuk) yuk.gameObject.SetActive(v); }
    public void Isinla(Vector3 p, Quaternion q)
    {
        q = Quaternion.Euler(0, q.eulerAngles.y, 0); Vector3 on = Oyun.Zemin(p + q * Vector3.forward * 1.4f), arka = Oyun.Zemin(p + q * Vector3.back * 1.4f), sag = Oyun.Zemin(p + q * Vector3.right * .75f), sol = Oyun.Zemin(p + q * Vector3.left * .75f);
        normal = Vector3.Cross(on - arka, sag - sol).normalized; if (normal.y < .7f) normal = Vector3.up;
        rb.position = transform.position = (on + arka) / 2 + Vector3.up * .02f; rb.rotation = transform.rotation = Quaternion.LookRotation(Vector3.ProjectOnPlane(q * Vector3.forward, normal), normal); Dur(); donus = q.eulerAngles.y; Physics.SyncTransforms();
    }
    public void Dur() { Hiz = 0; if (rb && !rb.isKinematic) rb.linearVelocity = Vector3.zero; don = 0; }
    public void Korna(bool dugun = false) { KornaT = Time.time; SesYonetici.I.EfektYer(dugun ? "korna_dugun" : "korna", transform.position, 1); Yayalar.I.KornaDuy(transform.position); }

    /// <summary>Ara sahnede arabayı düz ileri götürür.</summary>
    public void SahneSur(Vector3 yon, float hiz) { rb.isKinematic = true; var p = Oyun.Zemin(transform.position + yon * hiz * Time.deltaTime); transform.position = p; egim += hiz * Time.deltaTime / .32f * Mathf.Rad2Deg; sahneT = Time.time; }
    float sahneT = -9, carpT = -9, keyifT = 40; string carpan = "orhan_carp";
    /// <summary>Neye çarptığımızı tutar: Orhan duvara başka, arabaya başka, insana başka söylenir.</summary>
    void OnCollisionEnter(Collision c) { if (c.collider.gameObject.layer == 8) return; carpT = Time.time; int k = c.collider.gameObject.layer; carpan = k == 11 ? "orhan_carp_araba" : k == 10 ? "orhan_carp_insan" : "orhan_carp"; }
    /// <summary>Yayaya çarpınca araba durur, yaya kenara kaçar.</summary>
    void OnTriggerEnter(Collider c)
    {
        if (c.gameObject.layer != 10 || !Iceride || Mathf.Abs(Hiz) < 2 || Oyun.I.Durumu != OyunDurumu.Oynuyor) return; carpT = Time.time; Hiz *= .12f; frenSes.volume = .5f * SesYonetici.I.EfektSes; frenSes.Play(); SesYonetici.I.LafAt("orhan_carp_insan", Oyun.I.Oyuncu.K, null, 5);
        if (c.TryGetComponent<Karakter>(out var k) && !Yayalar.I.Kacir(k, transform) && !k.Oturuyor) k.Oynat("sasir");
    }
    static readonly Vector3[] kose = { new(-.75f, 0, 1.4f), new(.75f, 0, 1.4f), new(-.75f, 0, -1.4f), new(.75f, 0, -1.4f) }; readonly Vector3[] k = new Vector3[4];
    void FixedUpdate()
    {
        if (Time.time - sahneT < .3f) return; float dt = Time.fixedDeltaTime; bool sur = Iceride && Oyun.I.Durumu == OyunDurumu.Oynuyor; float gaz = 0, dir = 0;
        if (sur) { gaz = (Girdi.GazMi ? 1 : 0) - (Girdi.FrenMi ? 1 : 0); dir = Girdi.Hareket.x; }
        if (!Iceride && Mathf.Abs(Hiz) < .05f) { if (!rb.isKinematic) { rb.linearVelocity = Vector3.zero; rb.isKinematic = true; } motor.volume = Mathf.MoveTowards(motor.volume, 0, dt); if (motor.isPlaying && motor.volume <= 0) motor.Stop(); return; }
        rb.isKinematic = false; if (!motor.isPlaying) motor.Play();
        // Çarpma: istenen hızla gerçekleşen hız arasındaki fark
        float gercek = Vector3.Dot(rb.linearVelocity, transform.forward); if (Mathf.Abs(gercek) < Mathf.Abs(Hiz) - 2.5f) { if (Mathf.Abs(Hiz) > 6) { Oyun.I.Kam.Sars(.7f); SesYonetici.I.Efekt("kapi_araba", 1, .6f); Oyun.Titret(); SesYonetici.I.LafAt(Time.time - carpT < .4f ? carpan : "orhan_carp", Oyun.I.Oyuncu.K, null, 7); } Hiz = gercek * .5f; }
        if (gaz > 0) Hiz += (Hiz < 0 ? 14 : 6.2f * (1 - Hiz / 17f)) * dt; else if (gaz < 0) { if (Hiz > 6 && !frenSes.isPlaying) { frenSes.volume = .35f * SesYonetici.I.EfektSes; frenSes.Play(); } Hiz -= (Hiz > 0 ? 16 : 4.5f * (1 + Hiz / 5f)) * dt; } else Hiz = Mathf.MoveTowards(Hiz, 0, (sur ? 2.2f : 14) * dt);
        Hiz = Mathf.Clamp(Hiz, -5, 17);
        don = Mathf.MoveTowards(don, dir, dt * (Mathf.Abs(dir) > .05f ? 3.2f : 5)); float aci = don * Mathf.Lerp(34, 13, Mathf.Abs(Hiz) / 17f);
        donus += Hiz / 2.75f * Mathf.Tan(aci * Mathf.Deg2Rad) * Mathf.Rad2Deg * dt;
        // Zemine oturma: dört köşeden ışın
        Vector3 orta = rb.position; var yq = Quaternion.Euler(0, donus, 0); float y = 0; int n = 0;
        for (int i = 0; i < 4; i++) { var b = orta + yq * kose[i] + Vector3.up * 1.4f; if (Physics.Raycast(b, Vector3.down, out var h, 5, Oyun.MaskeZemin)) { k[i] = h.point; y += h.point.y; n++; } else k[i] = b + Vector3.down * 1.4f; }
        var nn = Vector3.Cross(k[0] - k[3], k[1] - k[2]).normalized; if (nn.y < 0) nn = -nn; if (nn.y < .7f) nn = Vector3.up; normal = Vector3.Slerp(normal, nn, dt * 9);
        var rot = Quaternion.LookRotation(Vector3.ProjectOnPlane(yq * Vector3.forward, normal), normal); rb.MoveRotation(rot);
        var v = rot * Vector3.forward * Hiz; v.y = n > 0 ? Mathf.Clamp(v.y + (y / n - orta.y) * 12, -9, 9) : -9; if (Mathf.Abs(Hiz) < .05f) v.x = v.z = 0; rb.linearVelocity = v; rb.angularVelocity = Vector3.zero;
        if (rb.position.y < -20 && Oyun.I.IcMekan == "") { var p = Veri.Nokta("hala_park"); Isinla(p.P, p.Q); }
        egim += Hiz * dt / .32f * Mathf.Rad2Deg; ToplamYol += Mathf.Abs(Hiz) * dt; float ivme = (Hiz - oncekiHiz) / dt; oncekiHiz = Hiz;
        govdeYat = Mathf.Lerp(govdeYat, don * Hiz * .22f, dt * 5); govdeKafa = Mathf.Lerp(govdeKafa, Mathf.Clamp(-ivme * .22f, -2, 2.5f), dt * 5);
        motor.volume = SesYonetici.I.EfektSes * (Iceride ? .32f : .1f); motor.pitch = Mathf.Lerp(motor.pitch, .7f + Mathf.Repeat(Mathf.Abs(Hiz), 6.5f) / 6.5f * .55f + Mathf.Abs(Hiz) * .018f + (gaz > 0 ? .1f : 0), dt * 6);
        // Yavaş ve camı açık geçiş hava kazandırır
        if (sur && Hiz > 4 && Time.time - carpT > 12 && (keyifT -= dt) < 0) { keyifT = Random.Range(45f, 80f); SesYonetici.I.LafAt("orhan_araba", Oyun.I.Oyuncu.K, null, 12); }
        if (sur && Mathf.Abs(Hiz) > 1) Oyun.I.D.turMetre += Mathf.RoundToInt(Mathf.Abs(Hiz) * dt * 10) / 10;
    }
    void Update()
    {
        for (int i = 0; i < 4; i++) if (teker[i]) teker[i].localRotation = (i < 2 ? Quaternion.Euler(0, don * 28, 0) : Quaternion.identity) * Quaternion.Euler(egim, 0, 0) * tek0[i];
        if (govde) govde.localRotation = Quaternion.Euler(govdeKafa, 0, govdeYat) * govde0; if (direksiyon) direksiyon.localRotation = dir0 * Quaternion.Euler(0, 0, -don * 110);
        bool gece = GunDongusu.I && GunDongusu.I.Gece; foreach (var l in far) if (l.enabled != (gece && Iceride)) l.enabled = gece && Iceride;
    }
    Quaternion govde0 = Quaternion.identity; void Start() { if (govde) govde0 = govde.localRotation; }
}
