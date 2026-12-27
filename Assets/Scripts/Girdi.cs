using UnityEngine;
using UnityEngine.EventSystems;

/// <summary>Dokunmatik ve (düzenleyicide) klavye girişinin ortak hâli.</summary>
public static class Girdi
{
    public static Vector2 Cubuk, Bakis; public static bool Gaz, Fren, Kos; static bool dokunEtk;
    public static float BakisHizi = 1;
    public static void Sifirla() { Cubuk = Bakis = Vector2.zero; Gaz = Fren = Kos = dokunEtk = false; }
    public static Vector2 Hareket
    {
        get { var k = new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical")); return Vector2.ClampMagnitude(Cubuk + k, 1); }
    }
    public static bool KosuyorMu => Kos || Input.GetKey(KeyCode.LeftShift) || Cubuk.magnitude > .96f && Kos;
    public static bool GazMi => Gaz || Input.GetKey(KeyCode.W); public static bool FrenMi => Fren || Input.GetKey(KeyCode.S);
    public static void EtkilesimBas() => dokunEtk = true;
    public static bool EtkilesimAl() { bool r = dokunEtk || Input.GetKeyDown(KeyCode.E); dokunEtk = false; return r; }
}

/// <summary>Sol alt analog çubuk: dokunulan yere gelir.</summary>
public class Joystick : MonoBehaviour, IPointerDownHandler, IDragHandler, IPointerUpHandler
{
    public RectTransform Taban, Topuz; Vector2 bas, ilk; const float R = 110; bool hazir; int parmak = int.MinValue;
    void Hazirla() { if (hazir) return; ilk = Taban.anchoredPosition; hazir = true; }
    Vector2 Yerel(PointerEventData e) { RectTransformUtility.ScreenPointToLocalPointInRectangle((RectTransform)transform, e.position, e.pressEventCamera, out var p); return p - ((RectTransform)transform).rect.min; }
    public void OnPointerDown(PointerEventData e) { if (parmak != int.MinValue) return; parmak = e.pointerId; Hazirla(); bas = Yerel(e); Taban.anchoredPosition = bas; OnDrag(e); }
    public void OnDrag(PointerEventData e) { if (e.pointerId != parmak) return; var d = Vector2.ClampMagnitude(Yerel(e) - bas, R); Topuz.anchoredPosition = d; Girdi.Cubuk = d.magnitude < 12 ? Vector2.zero : d / R; }
    public void OnPointerUp(PointerEventData e) { if (e.pointerId == parmak) Birak(); }
    void OnDisable() { if (hazir) Birak(); }
    void Birak() { parmak = int.MinValue; Girdi.Cubuk = Vector2.zero; Topuz.anchoredPosition = Vector2.zero; Taban.anchoredPosition = ilk; }
}

/// <summary>Ekranın sağ yarısı: kamerayı çevirme.</summary>
public class BakisAlani : MonoBehaviour, IDragHandler, IPointerDownHandler
{
    public void OnPointerDown(PointerEventData e) { }
    public void OnDrag(PointerEventData e) => Girdi.Bakis += e.delta * (1080f / Mathf.Max(1, Screen.height)) * Girdi.BakisHizi;
}

/// <summary>Basılı tutulan düğmeler (gaz, fren, koş, zar).</summary>
public class BasiliTut : MonoBehaviour, IPointerDownHandler, IPointerUpHandler
{
    public System.Action<bool> Degisti; bool basili; int parmak;
    public void OnPointerDown(PointerEventData e) { if (basili) return; parmak = e.pointerId; basili = true; transform.localScale = Vector3.one * .92f; Degisti?.Invoke(true); }
    public void OnPointerUp(PointerEventData e) { if (e.pointerId == parmak) Birak(); }
    void OnDisable() => Birak();
    void Birak() { if (!basili) return; basili = false; transform.localScale = Vector3.one; Degisti?.Invoke(false); }
}
