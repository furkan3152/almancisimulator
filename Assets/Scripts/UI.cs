using System;
using UnityEngine;
using UnityEngine.UI;

/// <summary>Kodla arayüz kurmak için küçük yardımcılar. Referans çözünürlük 1920×1080.</summary>
public static class UI
{
    static Font font, fontKalin; public static Font Font => font ? font : font = Resources.Load<Font>("Arayuz/Yazi"); public static Font Kalin => fontKalin ? fontKalin : fontKalin = Resources.Load<Font>("Arayuz/YaziKalin");
    public static Sprite Resim(string ad) { var s = Resources.Load<Sprite>("Arayuz/" + ad); if (!s) Debug.LogError("Arayüz resmi yok: " + ad); return s; }
    public static RectTransform Kutu(string ad, Transform ust, Vector2 ank, Vector2 piv, Vector2 yer, Vector2 boy)
    {
        var g = new GameObject(ad, typeof(RectTransform)); var r = (RectTransform)g.transform; r.SetParent(ust, false); r.anchorMin = r.anchorMax = ank; r.pivot = piv; r.anchoredPosition = yer; r.sizeDelta = boy; g.layer = 5; return r;
    }
    public static RectTransform Dolu(string ad, Transform ust, float sol = 0, float alt = 0, float sag = 0, float usT = 0)
    { var r = Kutu(ad, ust, Vector2.zero, new Vector2(.5f, .5f), Vector2.zero, Vector2.zero); r.anchorMin = Vector2.zero; r.anchorMax = Vector2.one; r.offsetMin = new Vector2(sol, alt); r.offsetMax = new Vector2(-sag, -usT); return r; }
    public static Image Boya(RectTransform r, Color c, string sprite = "kutu", bool dokun = false)
    { var i = r.gameObject.AddComponent<Image>(); if (sprite != null) { i.sprite = Resim(sprite); i.type = sprite is "kutu" or "kutu_kucuk" or "golge" ? Image.Type.Sliced : Image.Type.Simple; } i.color = c; i.raycastTarget = dokun; return i; }
    public static Text Yaz(Transform ust, string m, int boy, Color c, TextAnchor hiza = TextAnchor.MiddleCenter, bool kalin = false, bool golge = false)
    {
        var r = Dolu("Yazi", ust); var t = r.gameObject.AddComponent<Text>(); t.font = kalin ? Kalin : Font; t.text = m; t.fontSize = boy; t.color = c; t.alignment = hiza; t.raycastTarget = false; t.horizontalOverflow = HorizontalWrapMode.Wrap; t.verticalOverflow = VerticalWrapMode.Overflow; t.lineSpacing = .92f; t.supportRichText = true;
        if (golge) { var g = r.gameObject.AddComponent<Shadow>(); g.effectColor = new Color(0, 0, .05f, .75f); g.effectDistance = new Vector2(2, -3); } return t;
    }
    public static Text YazKutu(Transform ust, string m, int boy, Color c, Vector2 ank, Vector2 piv, Vector2 yer, Vector2 b, TextAnchor hiza = TextAnchor.MiddleCenter, bool kalin = false, bool golge = false)
    { var t = Yaz(ust, m, boy, c, hiza, kalin, golge); var r = t.rectTransform; r.anchorMin = r.anchorMax = ank; r.pivot = piv; r.anchoredPosition = yer; r.sizeDelta = b; return t; }
    public static Image Ikon(Transform ust, string ad, Color c, Vector2 ank, Vector2 yer, float boy) { var r = Kutu("Ikon", ust, ank, new Vector2(.5f, .5f), yer, new Vector2(boy, boy)); var i = Boya(r, c, ad); i.preserveAspect = true; return i; }
    public static Button Dugme(RectTransform r, Color c, Action tik, string sprite = "kutu", string ses = "tik")
    {
        var i = Boya(r, c, sprite, true); var b = r.gameObject.AddComponent<Button>(); b.targetGraphic = i; var k = b.colors; k.pressedColor = new Color(.78f, .78f, .82f); k.disabledColor = new Color(.6f, .6f, .6f, .6f); k.fadeDuration = .05f; b.colors = k; b.navigation = new Navigation { mode = Navigation.Mode.None };
        r.gameObject.AddComponent<BasincTepki>(); b.onClick.AddListener(() => { SesYonetici.I.Efekt(ses, .6f); tik?.Invoke(); }); return b;
    }
    public static Button YaziDugme(Transform ust, string m, Color c, Color yazi, Vector2 ank, Vector2 piv, Vector2 yer, Vector2 boy, Action tik, int punto = 40)
    { var r = Kutu("Dugme " + m, ust, ank, piv, yer, boy); var b = Dugme(r, c, tik); Yaz(r, m, punto, yazi, TextAnchor.MiddleCenter, true).rectTransform.offsetMin = new Vector2(16, 4); return b; }
    public static Slider Kaydirgac(Transform ust, Vector2 yer, Vector2 boy, float deger, Action<float> degisti)
    {
        var r = Kutu("Kaydirgac", ust, new Vector2(1, .5f), new Vector2(1, .5f), yer, boy); var z = Kutu("Zemin", r, Vector2.zero, new Vector2(.5f, .5f), Vector2.zero, Vector2.zero); z.anchorMin = new Vector2(0, .35f); z.anchorMax = new Vector2(1, .65f); Boya(z, new Color(0, 0, 0, .35f), "kutu_kucuk", true);
        var da = Dolu("DoluAlan", r); da.anchorMin = new Vector2(0, .35f); da.anchorMax = new Vector2(1, .65f); var d = Dolu("Dolu", da); Boya(d, Renk.Altin, "kutu_kucuk"); var ta = Dolu("TopuzAlan", r, 22, 0, 22); var t = Kutu("Topuz", ta, new Vector2(0, .5f), new Vector2(.5f, .5f), Vector2.zero, new Vector2(48, 0)); var ti = Boya(t, Renk.Krem, "daire", true); ti.preserveAspect = true;
        var s = r.gameObject.AddComponent<Slider>(); s.fillRect = d; s.handleRect = t; s.targetGraphic = ti; s.minValue = 0; s.maxValue = 1; s.value = deger; s.onValueChanged.AddListener(v => degisti(v)); return s;
    }
    public static void Temizle(Transform t) { for (int i = t.childCount - 1; i >= 0; i--) { var c = t.GetChild(i); c.SetParent(null); UnityEngine.Object.Destroy(c.gameObject); } }
}
/// <summary>Düğmeye basınca küçülme.</summary>
public class BasincTepki : MonoBehaviour, UnityEngine.EventSystems.IPointerDownHandler, UnityEngine.EventSystems.IPointerUpHandler
{
    float h = 1; public void OnPointerDown(UnityEngine.EventSystems.PointerEventData e) => h = .94f; public void OnPointerUp(UnityEngine.EventSystems.PointerEventData e) => h = 1; void OnDisable() { h = 1; transform.localScale = Vector3.one; }
    void Update() { float s = Mathf.Lerp(transform.localScale.x, h, Time.unscaledDeltaTime * 22); transform.localScale = new Vector3(s, s, 1); }
}
