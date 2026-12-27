using UnityEngine;

/// <summary>İç mekândaki pervane, disko topu ve saat sarkacını oynatır. Yalnız görünürken çalışır.</summary>
public class Doner : MonoBehaviour
{
    public Vector3 Eksen = Vector3.up; public float Hiz = 90, Salinim;
    Quaternion ilk; Renderer r;
    void Awake() { ilk = transform.localRotation; r = GetComponent<Renderer>(); }
    void Update()
    {
        if (r && !r.isVisible) return;
        float aci = Salinim > 0 ? Mathf.Sin(Time.time * Hiz) * Salinim : Time.time * Hiz % 360;
        transform.localRotation = ilk * Quaternion.AngleAxis(aci, Eksen);
    }
}
