using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.Animations;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.EventSystems;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;
using UnityEngine.UI;

/// <summary>Projeyi sıfırdan kurar: ayarlar, malzemeler, hazır nesneler, sahne ve APK. Komut satırı: -executeMethod Kurucu.Kur / Kurucu.Apk</summary>
public static class Kurucu
{
    const string M = "Assets/Materials/", SAHNE = "Assets/Scenes/Oyun.unity";
    [MenuItem("Almancı/1 Her şeyi kur")] public static void Kur() { Ayarlar(); Malzemeler(); ModelleriAl(); Animasyon(); Karakterler(); Nesneler(); Sahne(); AssetDatabase.SaveAssets(); Debug.Log("KURULUM TAMAM"); }
    [MenuItem("Almancı/2 Sadece sahneyi kur")] public static void SahneKur() { Sahne(); AssetDatabase.SaveAssets(); Debug.Log("SAHNE TAMAM"); }

    // ================= Ayarlar =================
    static void Ayarlar()
    {
        foreach (var d in new[] { "Assets/Materials", "Assets/Scenes", "Assets/Settings", "Assets/Resources/Karakter", "Assets/Resources/Arac", "Assets/Resources/Esya" }) Directory.CreateDirectory(d); AssetDatabase.Refresh();
        PlayerSettings.companyName = "Fıstıklı"; PlayerSettings.productName = "Almancı Simulator"; PlayerSettings.bundleVersion = "1.0"; PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Android, "com.fistikli.almancisimulator"); PlayerSettings.SetApplicationIdentifier(NamedBuildTarget.Standalone, "com.fistikli.almancisimulator");
        PlayerSettings.defaultInterfaceOrientation = UIOrientation.AutoRotation; PlayerSettings.allowedAutorotateToLandscapeLeft = PlayerSettings.allowedAutorotateToLandscapeRight = true; PlayerSettings.allowedAutorotateToPortrait = PlayerSettings.allowedAutorotateToPortraitUpsideDown = false; PlayerSettings.colorSpace = ColorSpace.Linear; PlayerSettings.SplashScreen.backgroundColor = new Color(.075f, .11f, .21f);
        PlayerSettings.SetScriptingBackend(NamedBuildTarget.Android, ScriptingImplementation.IL2CPP); PlayerSettings.Android.targetArchitectures = AndroidArchitecture.ARM64; PlayerSettings.Android.minSdkVersion = (AndroidSdkVersions)26; PlayerSettings.Android.targetSdkVersion = AndroidSdkVersions.AndroidApiLevelAuto; PlayerSettings.SetManagedStrippingLevel(NamedBuildTarget.Android, ManagedStrippingLevel.Medium); PlayerSettings.Android.renderOutsideSafeArea = true; PlayerSettings.gpuSkinning = true;
        var ps = new SerializedObject(Unsupported.GetSerializedAssetInterfaceSingleton("PlayerSettings")); ps.FindProperty("activeInputHandler").intValue = 0; ps.ApplyModifiedPropertiesWithoutUndo();
        var ik = AssetDatabase.LoadAssetAtPath<Texture2D>("Assets/Textures/ikon.png"); if (ik) PlayerSettings.SetIcons(NamedBuildTarget.Unknown, new[] { ik }, IconKind.Any);
        Katman("Zemin", 8); Katman("Bina", 9); Katman("Karakter", 10); Katman("Araba", 11); Katman("Ic", 12); Katman("Kucuk", 13); Katman("Orta", 14);
        // Çizim hattı
        var rp = "Assets/Settings/Cizici.asset"; var rd = AssetDatabase.LoadAssetAtPath<UniversalRendererData>(rp); if (!rd) { rd = ScriptableObject.CreateInstance<UniversalRendererData>(); AssetDatabase.CreateAsset(rd, rp); rd.postProcessData = AssetDatabase.LoadAssetAtPath<PostProcessData>("Packages/com.unity.render-pipelines.universal/Runtime/Data/PostProcessData.asset"); EditorUtility.SetDirty(rd); }
        var ap = "Assets/Settings/Mobil.asset"; var u = AssetDatabase.LoadAssetAtPath<UniversalRenderPipelineAsset>(ap); if (!u) { u = UniversalRenderPipelineAsset.Create(rd); AssetDatabase.CreateAsset(u, ap); }
        u.supportsHDR = true; u.msaaSampleCount = 2; u.renderScale = .88f; u.shadowDistance = 38; u.shadowCascadeCount = 2; u.supportsCameraDepthTexture = false; u.supportsCameraOpaqueTexture = false; u.useSRPBatcher = true; u.maxAdditionalLightsCount = 4; u.colorGradingLutSize = 16; var so = new SerializedObject(u); void P(string n, int v) { var p = so.FindProperty(n); if (p == null) return; if (p.propertyType == SerializedPropertyType.Boolean) p.boolValue = v != 0; else p.intValue = v; } P("m_MainLightShadowmapResolution", 1024); P("m_AdditionalLightsRenderingMode", 1); P("m_SoftShadowsSupported", 1); P("m_SoftShadowQuality", 1); so.ApplyModifiedPropertiesWithoutUndo(); EditorUtility.SetDirty(u);
        GraphicsSettings.defaultRenderPipeline = u; for (int i = 0; i < QualitySettings.names.Length; i++) { QualitySettings.SetQualityLevel(i, false); QualitySettings.renderPipeline = u; QualitySettings.skinWeights = SkinWeights.TwoBones; QualitySettings.vSyncCount = 0; QualitySettings.lodBias = 1; }
        Physics.defaultSolverIterations = 4; Time.fixedDeltaTime = 1 / 50f;
    }
    static void Katman(string ad, int i) { var so = new SerializedObject(AssetDatabase.LoadAllAssetsAtPath("ProjectSettings/TagManager.asset")[0]); so.FindProperty("layers").GetArrayElementAtIndex(i).stringValue = ad; so.ApplyModifiedProperties(); }

    // ================= Malzeme =================
    static Material Mal(string ad, string shader) { var p = M + ad + ".mat"; var m = AssetDatabase.LoadAssetAtPath<Material>(p); if (!m) { m = new Material(Shader.Find(shader)); AssetDatabase.CreateAsset(m, p); } else m.shader = Shader.Find(shader); return m; }
    static void Malzemeler()
    {
        // Kural: malzeme adı = doku adı. Sonek davranışı belirler: _kes alfa, _cam parlak, _isik gece ışır, _boya araba boyası.
        foreach (var p in Directory.GetFiles("Assets/Textures", "*.png", SearchOption.AllDirectories).Select(x => x.Replace('\\', '/')))
        {
            string ad = Path.GetFileNameWithoutExtension(p); if (ad is "ikon" || ad.StartsWith("palet") || ad == "resim_atlas") continue; bool kisi = p.Contains("/Karakter/"), kes = ad.EndsWith("_kes"); Doku(p, FilterMode.Bilinear, 2048, true, !kisi && ad is not ("tabela_atlas" or "resim_atlas"), kes || kisi || ad == "arc_cam"); if (ad.EndsWith("_isima")) continue;
            if (kisi) { Yuzey("k_" + ad, p, 0, 0, false, true); Yuzey("k_" + ad + "_sac", p, 0, 0, true, true); continue; }
            bool isik = ad.EndsWith("_isik"), ic = ad.StartsWith("ic_"); var m = Yuzey(ad switch { "tabela_atlas" => "Tabela", _ => ad }, p, ad.EndsWith("_boya") ? .75f : ad.EndsWith("_cam") ? .9f : 0, isik ? ic ? 1.1f : 1.5f : ad == "tabela_atlas" ? .8f : 0, kes, kes); if (isik && ic) m.SetFloat("_HepIsi", 1);
            if (ad == "arc_cam") { m.SetFloat("_Kaynak", (float)BlendMode.SrcAlpha); m.SetFloat("_Hedef", (float)BlendMode.OneMinusSrcAlpha); m.SetFloat("_ZYaz", 0); m.renderQueue = 3000; m.SetShaderPassEnabled("ShadowCaster", false); m.SetShaderPassEnabled("DepthOnly", false); }
            var im = AssetDatabase.LoadAssetAtPath<Texture>(p[..^4] + "_isima.png"); if (im) { m.SetTexture("_IsimaMap", im); m.SetFloat("_IsimaVar", 1); m.EnableKeyword("_ISIMA_HARITA"); m.SetFloat("_Isima", 1.6f); }
            m.SetFloat("_SisPay", ad.StartsWith("seh_ufuk") || ad == "seh_kopru_isik" ? .6f : 1);
        }
        Mal("Su", "Almanci/Su"); Mal("Gok", "Almanci/Gok"); AssetDatabase.SaveAssets();
    }
    static Material Yuzey(string ad, string doku, float parlak, float isima, bool kes, bool cift)
    {
        var m = Mal(ad, "Almanci/Dokulu"); m.SetTexture("_BaseMap", AssetDatabase.LoadAssetAtPath<Texture>(doku)); m.SetFloat("_Parlak", parlak); m.SetFloat("_Isima", isima); m.SetFloat("_Kes", kes ? 1 : 0); m.SetFloat("_Cull", cift ? 0 : 2); if (kes) m.EnableKeyword("_ALPHATEST_ON"); else m.DisableKeyword("_ALPHATEST_ON"); m.renderQueue = kes ? 2450 : 2000; m.enableInstancing = true; EditorUtility.SetDirty(m); return m;
    }
    static void Doku(string p, FilterMode f, int boy, bool mip, bool tekrar, bool alfa)
    {
        var t = AssetImporter.GetAtPath(p) as TextureImporter; if (!t) return; t.filterMode = f; t.mipmapEnabled = mip; t.maxTextureSize = boy; t.sRGBTexture = true; t.wrapMode = tekrar ? TextureWrapMode.Repeat : TextureWrapMode.Clamp; t.textureCompression = TextureImporterCompression.CompressedHQ; t.anisoLevel = mip ? 4 : 1; t.alphaSource = alfa ? TextureImporterAlphaSource.FromInput : TextureImporterAlphaSource.None; t.mipMapsPreserveCoverage = alfa; t.alphaTestReferenceValue = .42f;
        t.SetPlatformTextureSettings(new TextureImporterPlatformSettings { name = "Android", overridden = true, maxTextureSize = boy, format = p.Contains("tabela") || p.Contains("resim") ? TextureImporterFormat.ASTC_5x5 : TextureImporterFormat.ASTC_6x6 }); t.SaveAndReimport();
    }
    static void ModelleriAl() { AssetDatabase.ImportAsset("Assets/Models", ImportAssetOptions.ImportRecursive | ImportAssetOptions.ForceUpdate); AssetDatabase.ImportAsset("Assets/Resources", ImportAssetOptions.ImportRecursive | ImportAssetOptions.ForceUpdate); }

    // ================= Animasyon =================
    const string DENET = "Assets/Models/Karakter/Hareket.controller";
    static void Animasyon()
    {
        AssetDatabase.DeleteAsset(DENET); var c = AnimatorController.CreateAnimatorControllerAtPath(DENET); var sm = c.layers[0].stateMachine; int n = 0;
        foreach (var a in AssetDatabase.LoadAllAssetsAtPath("Assets/Models/Karakter/animasyon.fbx").OfType<AnimationClip>().Where(x => !x.name.StartsWith("__"))) { var s = sm.AddState(a.name, new Vector3(260 * (n / 12), 50 * (n % 12))); s.motion = a; s.writeDefaultValues = false; if (a.name == "idle") sm.defaultState = s; n++; }
        AssetDatabase.SaveAssets(); Debug.Log($"Animasyon: {n} hareket"); if (n < 41) Debug.LogError("Eksik animasyon var");
    }
    static void Karakterler()
    {
        var c = AssetDatabase.LoadAssetAtPath<AnimatorController>(DENET); var an = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Models/Karakter/animasyon.fbx"); Transform Bul(Transform t, string ad) => t.GetComponentsInChildren<Transform>(true).FirstOrDefault(x => x.name == ad); var ak = Bul(an.transform, "Kalca").localPosition;
        foreach (var p in Directory.GetFiles("Assets/Models/Karakter", "*.fbx")) { string id = Path.GetFileNameWithoutExtension(p); if (id == "animasyon") continue; var g = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>(p)); PrefabUtility.UnpackPrefabInstance(g, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction); g.name = id; var a = g.GetComponent<Animator>() ?? g.AddComponent<Animator>(); if (!a) a = g.AddComponent<Animator>(); a.runtimeAnimatorController = c; a.applyRootMotion = false; a.cullingMode = AnimatorCullingMode.CullUpdateTransforms; foreach (var r in g.GetComponentsInChildren<SkinnedMeshRenderer>()) { r.sharedMaterials = r.sharedMaterials.Select(m => AssetDatabase.LoadAssetAtPath<Material>($"{M}k_{id}{(m && m.name.StartsWith("InsanSac") ? "_sac" : "")}.mat")).ToArray(); r.quality = SkinQuality.Bone2; r.updateWhenOffscreen = false; r.skinnedMotionVectors = false; var b = r.localBounds; b.Expand(b.size.magnitude * .35f); r.localBounds = b; } var k = g.AddComponent<Karakter>(); k.AnimKalca = ak; foreach (var t in g.GetComponentsInChildren<Transform>()) t.gameObject.layer = 10; PrefabUtility.SaveAsPrefabAsset(g, $"Assets/Resources/Karakter/{id}.prefab"); Object.DestroyImmediate(g); }
    }
    static readonly HashSet<string> carpanEsya = new() { "agac_cinar", "agac_servi", "elektrik_diregi", "sokak_lambasi", "trafik_isigi", "cop_konteyner", "bank", "durak", "meyve_tezgahi", "simit_arabasi", "tostci_bufe", "kahve_masa", "guneslik_masa", "okey_masasi", "buzdolabi_dondurma", "tugla_yigini", "el_arabasi", "saksi", "agac_cam", "agac_erguvan", "cesme", "cicekci", "masa_kahve", "masa_cay", "kapi_onu", "piknik_masa", "salincak", "kaydirak", "spor_aleti", "tarh" };
    static void Nesneler()
    {
        foreach (var kl in new[] { "Arac", "Esya" }) foreach (var p in Directory.GetFiles("Assets/Models/" + kl, "*.fbx"))
        {
            string id = Path.GetFileNameWithoutExtension(p); var g = Ornek(p, id);
            var b = Sinir(g); if (kl == "Arac" || carpanEsya.Contains(id)) { var bc = g.AddComponent<BoxCollider>(); if (kl == "Arac") { bc.center = new Vector3(b.center.x, Mathf.Min(b.center.y, .8f) + .12f, b.center.z); bc.size = new Vector3(b.size.x * .94f, Mathf.Min(b.size.y, 1.5f) - .3f, b.size.z * .97f); } else if (id.StartsWith("agac") || id is "elektrik_diregi" or "sokak_lambasi" or "trafik_isigi") { bc.center = new Vector3(0, 1.5f, 0); bc.size = new Vector3(id == "agac_cinar" ? .7f : .35f, 3, id == "agac_cinar" ? .7f : .35f); } else { bc.center = b.center; bc.size = b.size; } } int kat = kl == "Arac" ? 11 : 9; foreach (var t in g.GetComponentsInChildren<Transform>()) t.gameObject.layer = kat;
            PrefabUtility.SaveAsPrefabAsset(g, $"Assets/Resources/{kl}/{id}.prefab"); Object.DestroyImmediate(g);
        }
    }
    static GameObject Ornek(string p, string ad) { var a = AssetDatabase.LoadAssetAtPath<GameObject>(p); if (!a) { Debug.LogError("Model yok: " + p); return new GameObject(ad); } var kok = new GameObject(ad); var g = (GameObject)PrefabUtility.InstantiatePrefab(a); PrefabUtility.UnpackPrefabInstance(g, PrefabUnpackMode.Completely, InteractionMode.AutomatedAction); g.transform.SetParent(kok.transform, false); foreach (var an in kok.GetComponentsInChildren<Animator>()) Object.DestroyImmediate(an); return kok; }
    static Bounds Sinir(GameObject g) { var r = g.GetComponentsInChildren<Renderer>(); if (r.Length == 0) return new Bounds(); var b = r[0].bounds; foreach (var x in r) b.Encapsulate(x.bounds); return b; }

    // ================= Sahne =================
    static void KatmanVer(GameObject g, int k, StaticEditorFlags f) { foreach (var t in g.GetComponentsInChildren<Transform>(true)) { t.gameObject.layer = k; GameObjectUtility.SetStaticEditorFlags(t.gameObject, f); } }
    static void Sahne()
    {
        Veri.Sifirla(); var H = Veri.Harita; var sc = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single); const StaticEditorFlags SF = StaticEditorFlags.BatchingStatic | StaticEditorFlags.OccluderStatic | StaticEditorFlags.OccludeeStatic;
        T Yeni<T>(string ad, Transform ust = null) where T : Component { var g = new GameObject(ad); if (ust) g.transform.SetParent(ust); return g.GetComponent<T>() ? g.GetComponent<T>() : g.AddComponent<T>(); }
        var sehir = new GameObject("Sehir").transform; var binaK = new GameObject("Binalar").transform; binaK.SetParent(sehir); var esyaK = new GameObject("Esyalar").transform; esyaK.SetParent(sehir); var yerlesik = new HashSet<string>(H.binalar.Select(b => b.m));
        foreach (var p in Directory.GetFiles("Assets/Models/Sehir", "*.fbx")) { string id = Path.GetFileNameWithoutExtension(p); bool zem = id.StartsWith("zemin"), su = id == "su", uf = id.StartsWith("ufuk"); if (!zem && !su && !uf || yerlesik.Contains(id)) continue; var g = Ornek(p, id); g.transform.SetParent(sehir); KatmanVer(g, zem ? 8 : 0, uf || su ? StaticEditorFlags.BatchingStatic : SF); if (zem) foreach (var mf in g.GetComponentsInChildren<MeshFilter>()) mf.gameObject.AddComponent<MeshCollider>().sharedMesh = mf.sharedMesh; foreach (var r in g.GetComponentsInChildren<Renderer>()) { if (uf || su) { r.shadowCastingMode = ShadowCastingMode.Off; r.receiveShadows = false; } } }
        foreach (var b in H.binalar) { var g = Ornek($"Assets/Models/Sehir/{b.m}.fbx", b.m); g.transform.SetParent(binaK); g.transform.SetPositionAndRotation(b.P, b.Q); KatmanVer(g, 9, SF); foreach (var mf in g.GetComponentsInChildren<MeshFilter>()) mf.gameObject.AddComponent<MeshCollider>().sharedMesh = mf.sharedMesh; }
        Physics.SyncTransforms();
        // Park arabası yokuşta zemine yatar
        void Yatir(Transform t, Yer e)
        {
            Vector3 Z(Vector3 l) { var o = e.P + e.Q * l; return Physics.Raycast(o + Vector3.up * 2.5f, Vector3.down, out var h, 8, 1 << 8) ? h.point : o; }
            Vector3 on = Z(Vector3.forward * 1.4f), arka = Z(Vector3.back * 1.4f), sag = Z(Vector3.right * .75f), sol = Z(Vector3.left * .75f); var n = Vector3.Cross(on - arka, sag - sol).normalized;
            if (n.y > .7f) t.SetPositionAndRotation((on + arka) / 2, Quaternion.LookRotation(Vector3.ProjectOnPlane(e.Q * Vector3.forward, n), n));
        }
        // Eşya yere basar: ayak izinin dört köşesinden zemin ölçülür. Alçak eşya eğime yatar, uzun olan dik kalıp en alçak köşeye iner.
        var asili = new HashSet<string> { "klima", "canak_anten", "camasir_ipi", "camasir_ipi_2", "camasir_balkon", "saksi", "saksi_kil", "kahve_sandalye", "kayik", "marti", "balikci_olta" }; int duzelen = 0, havada = 0; float enBuyuk = 0;
        bool Yer1(Vector3 o, out RaycastHit h) => Physics.Raycast(o + Vector3.up * .9f, Vector3.down, out h, 4, 1 << 8);
        void Oturt(Transform t, Yer e)
        {
            if (asili.Contains(e.m)) return; t.SetPositionAndRotation(Vector3.zero, Quaternion.identity); var b = Sinir(t.gameObject); t.SetPositionAndRotation(e.P, e.Q);
            if (Physics.Raycast(e.P + Vector3.up * .5f, Vector3.down, out var tk, .48f, 1 << 9) && tk.collider is MeshCollider) return; // iskele, teras gibi yapı döşemesi
            bool uzun = b.size.y > 1.7f || e.m.StartsWith("agac"); float gx = uzun ? Mathf.Min(b.extents.x, .3f) : b.extents.x * .8f, gz = uzun ? Mathf.Min(b.extents.z, .3f) : b.extents.z * .8f; var k = new Vector3[4]; float al = 1e9f, or = 0; int n = 0;
            foreach (var (x, z) in new[] { (-1, -1), (1, 1), (-1, 1), (1, -1) }) { if (!Yer1(e.P + e.Q * new Vector3(b.center.x * (uzun ? 0 : 1) + x * gx, 0, b.center.z * (uzun ? 0 : 1) + z * gz), out var h)) { havada++; Debug.LogWarning($"HAVADA {e.m} {e.P}: altında zemin yok, konmadı"); t.gameObject.SetActive(false); return; } k[n++] = h.point; al = Mathf.Min(al, h.point.y); or += h.point.y / 4; }
            float fark = Mathf.Max(Mathf.Abs(e.y - al), Mathf.Abs(e.y - or)); if (fark > .04f) duzelen++; if (fark > .15f) { Yer1(e.P, out var orta); Debug.Log($"KAYDI {e.m} {e.P}: dosyada {e.y:0.00}, altındaki zemin {orta.point.y:0.00}, en alçak köşe {al:0.00}"); } enBuyuk = Mathf.Max(enBuyuk, fark); var nn = Vector3.Cross(k[1] - k[0], k[3] - k[2]).normalized; if (nn.y < 0) nn = -nn;
            if (uzun || nn.y < (e.m == "bariyer" ? .85f : .97f)) t.position = new Vector3(e.x, al, e.z); else { t.rotation = Quaternion.LookRotation(Vector3.ProjectOnPlane(e.Q * Vector3.forward, nn), nn); t.position = new Vector3(e.x, or, e.z); }
            // Denetim: ayak uçları (en alttaki köşe noktaları) yerden ne kadar yukarıda?
            float Bosluk() { float bos = 0; foreach (var mf in t.GetComponentsInChildren<MeshFilter>()) { var v = mf.sharedMesh.vertices; for (int i = 0; i < v.Length; i += 1 + v.Length / 400) { var w = mf.transform.TransformPoint(v[i]); if (t.InverseTransformPoint(w).y < b.min.y + .04f && Yer1(w, out var h)) bos = Mathf.Max(bos, w.y - h.point.y); } } return bos; }
            float bosluk = Bosluk(); if (bosluk > .09f) { t.SetPositionAndRotation(new Vector3(e.x, al, e.z), e.Q); bosluk = Bosluk(); if (bosluk > .09f && bosluk < .5f) { t.position += Vector3.down * bosluk; bosluk = 0; } }
            if (bosluk > .09f) { havada++; Debug.LogWarning($"HAVADA {e.m} {e.P}: {bosluk * 100:0} cm"); }
        }
        int eksik = 0; foreach (var e in H.esya.Concat(H.park)) { bool par = H.park.Contains(e); var pf = AssetDatabase.LoadAssetAtPath<GameObject>($"Assets/Resources/{(par ? "Arac" : "Esya")}/{e.m}.prefab"); if (!pf) { eksik++; Debug.LogWarning("Eşya yok: " + e.m); continue; } var g = (GameObject)PrefabUtility.InstantiatePrefab(pf, esyaK); g.transform.SetPositionAndRotation(e.P, e.Q); if (par) Yatir(g.transform, e); else Oturt(g.transform, e); if (e.s > 0) g.transform.localScale = Vector3.one * e.s; KatmanVer(g, Sinir(g).size.magnitude < 3.2f ? 13 : 9, StaticEditorFlags.OccludeeStatic); if (g.layer == 9) foreach (var r in g.GetComponentsInChildren<Renderer>()) if (r.gameObject != g) r.gameObject.layer = 14; foreach (var r in g.GetComponentsInChildren<Renderer>()) if (Sinir(g).size.y < 1.3f) r.shadowCastingMode = ShadowCastingMode.Off; }
        Debug.Log($"ZEMİN: {duzelen} eşya yere oturtuldu (en çok {enBuyuk * 100:0} cm), {havada} eşya havada"); Tabelalar(H, sehir);
        // Harita sınırı: görünmez duvarlar
        if (H.sinir != null && H.sinir.Length > 2) { var sk = new GameObject("Sinir").transform; sk.SetParent(sehir); for (int i = 0; i < H.sinir.Length; i++) { var a = H.sinir[i].P; var b = H.sinir[(i + 1) % H.sinir.Length].P; a.y = b.y = 0; var g = new GameObject("Duvar"); g.transform.SetParent(sk); g.layer = 2; g.transform.SetPositionAndRotation((a + b) / 2 + Vector3.up * 14, Quaternion.LookRotation(b - a)); var bc = g.AddComponent<BoxCollider>(); bc.size = new Vector3(.6f, 60, Vector3.Distance(a, b)); } }
        // İç mekânlar
        var mek = new GameObject("Mekanlar").transform; int mi = 0; foreach (var p in Directory.GetFiles("Assets/Models/IcMekan", "*.fbx").OrderBy(x => x)) { string id = Path.GetFileNameWithoutExtension(p); var g = Ornek(p, id); g.transform.SetParent(mek); g.transform.position = new Vector3(mi++ * 220, -300, 0); KatmanVer(g, 12, StaticEditorFlags.BatchingStatic); foreach (var t in g.GetComponentsInChildren<Transform>()) { if (t.name is not ("Pervane" or "DiskoTopu" or "Sarkac")) continue; GameObjectUtility.SetStaticEditorFlags(t.gameObject, 0); var dn = t.gameObject.AddComponent<Doner>(); if (t.name == "Pervane") dn.Hiz = 260; else if (t.name == "DiskoTopu") { dn.Hiz = 40; t.GetComponent<Renderer>().shadowCastingMode = ShadowCastingMode.Off; } else { dn.Eksen = Vector3.forward; dn.Hiz = Mathf.PI; dn.Salinim = 9; } } foreach (var mf in g.GetComponentsInChildren<MeshFilter>()) { if (mf.name.StartsWith("Tavan")) { mf.GetComponent<Renderer>().enabled = id == "sahne_sinir"; if (id != "sahne_sinir") continue; } if (mf.GetComponent<Doner>()) continue; if (mf.name.StartsWith("DuvarOn")) { var r = mf.GetComponent<Renderer>(); r.enabled = false; } mf.gameObject.AddComponent<MeshCollider>().sharedMesh = mf.sharedMesh; } if (id != "sahne_sinir") { for (int i = 0; i < 2; i++) { var l = Yeni<Light>("Isik", g.transform); l.type = LightType.Point; l.transform.localPosition = new Vector3(i == 0 ? -2.2f : 2.2f, 2.6f, 0) * (id == "ic_dugun" ? 1.7f : 1); l.range = id == "ic_dugun" ? 14 : 7; l.intensity = id == "ic_dugun" ? 9 : 5; l.color = new Color(1, .84f, .62f); l.shadows = LightShadows.None; } } }
        // Işık, kamera, efekt
        var gun = Yeni<Light>("Gunes"); gun.type = LightType.Directional; gun.shadows = LightShadows.Soft; gun.shadowStrength = .78f; gun.shadowBias = .04f; gun.shadowNormalBias = .35f; gun.color = new Color(1, .95f, .86f); gun.intensity = 1.2f; gun.transform.rotation = Quaternion.Euler(48, 210, 0);
        var kam = Yeni<Camera>("Ana Kamera"); kam.tag = "MainCamera"; kam.gameObject.AddComponent<AudioListener>(); kam.nearClipPlane = .12f; kam.farClipPlane = 900; kam.fieldOfView = 55; var kd = kam.gameObject.AddComponent<UniversalAdditionalCameraData>(); kd.renderPostProcessing = true; var kk = kam.gameObject.AddComponent<Kamera>(); kam.transform.position = new Vector3(0, 8, -10);
        var vol = Yeni<Volume>("Goruntu"); vol.isGlobal = true; var vp = "Assets/Settings/Goruntu.asset"; AssetDatabase.DeleteAsset(vp); var pr = ScriptableObject.CreateInstance<VolumeProfile>(); AssetDatabase.CreateAsset(pr, vp); T Ek<T>() where T : VolumeComponent { var x = pr.Add<T>(true); x.name = typeof(T).Name; AssetDatabase.AddObjectToAsset(x, pr); return x; } var to = Ek<Tonemapping>(); to.mode.value = TonemappingMode.Neutral; var bl = Ek<Bloom>(); bl.intensity.value = .32f; bl.threshold.value = 1.05f; bl.scatter.value = .62f; bl.highQualityFiltering.value = false; var vi = Ek<Vignette>(); vi.intensity.value = .2f; vi.smoothness.value = .45f; var ca = Ek<ColorAdjustments>(); ca.saturation.value = 10; ca.contrast.value = 7; ca.postExposure.value = .12f; vol.sharedProfile = pr; EditorUtility.SetDirty(pr);
        RenderSettings.skybox = AssetDatabase.LoadAssetAtPath<Material>(M + "Gok.mat"); RenderSettings.ambientMode = AmbientMode.Trilight; RenderSettings.sun = gun; RenderSettings.fog = true; RenderSettings.fogMode = FogMode.Linear; RenderSettings.defaultReflectionMode = DefaultReflectionMode.Custom;
        // Oyun nesneleri
        var kok = new GameObject("Oyun"); var oyun = kok.AddComponent<Oyun>(); kok.AddComponent<SesYonetici>(); kok.AddComponent<SohbetYonetici>(); kok.AddComponent<Hikaye>(); kok.AddComponent<Isler>(); kok.AddComponent<Etkilesim>(); kok.AddComponent<MiniOyun>(); var gd = kok.AddComponent<GunDongusu>(); var dk = kok.AddComponent<Dukkan>(); gd.Gunes = gun; gd.Gok = RenderSettings.skybox;
        var isl = new List<Light>(); for (int i = 0; i < 4; i++) { var l = Yeni<Light>("SokakIsigi", kok.transform); l.type = LightType.Point; l.range = 11; l.intensity = 14; l.color = new Color(1, .78f, .48f); l.shadows = LightShadows.None; l.enabled = false; isl.Add(l); } gd.SokakIsiklari = isl.ToArray();
        Yeni<Yayalar>("Yayalar"); Yeni<Trafik>("Trafik"); var oy = Yeni<CharacterController>("Orhan"); oy.gameObject.layer = 10; oy.radius = .32f; oy.height = 1.75f; oy.center = new Vector3(0, .9f, 0); oy.stepOffset = .38f; oy.slopeLimit = 52; oy.skinWidth = .04f; var oo = oy.gameObject.AddComponent<Oyuncu>(); var hp = Veri.Nokta("hala_park"); oy.transform.SetPositionAndRotation(hp.P + hp.Q * Vector3.left * 2, hp.Q);
        var arp = (GameObject)PrefabUtility.InstantiatePrefab(AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Resources/Arac/araba_orhan.prefab")); arp.name = "OrhaninArabasi"; arp.transform.SetPositionAndRotation(hp.P, hp.Q); arp.AddComponent<Rigidbody>(); var kay = new PhysicsMaterial { dynamicFriction = 0, staticFriction = 0, bounciness = 0, frictionCombine = PhysicsMaterialCombine.Minimum }; AssetDatabase.CreateAsset(kay, "Assets/Settings/Kaygan.asset"); arp.GetComponent<BoxCollider>().sharedMaterial = kay; var ara = arp.AddComponent<Araba>(); { var l = Yeni<Light>("Far", arp.transform); l.type = LightType.Spot; l.transform.localPosition = new Vector3(0, .68f, 2.15f); l.transform.localRotation = Quaternion.Euler(7, 0, 0); l.spotAngle = 78; l.range = 26; l.intensity = 140; l.color = new Color(1, .95f, .82f); l.enabled = false; }
        oyun.Oyuncu = oo; oyun.Kam = kk; oyun.Araba = ara; oyun.Mekanlar = mek; oyun.SehirKok = sehir; if (Veri.NoktaVar("bufe_yeri")) { var b = Veri.Nokta("bufe_yeri"); var bp = AssetDatabase.LoadAssetAtPath<GameObject>("Assets/Resources/Esya/tostci_bufe.prefab"); if (bp) { var g = (GameObject)PrefabUtility.InstantiatePrefab(bp, sehir); g.transform.SetPositionAndRotation(b.P - b.Q * Vector3.forward * 1.9f, b.Q); g.SetActive(false); dk.Bufe = g; } }
        // Arayüz
        var kan = new GameObject("Arayuz", typeof(Canvas), typeof(CanvasScaler), typeof(GraphicRaycaster)); kan.layer = 5; kan.GetComponent<Canvas>().renderMode = RenderMode.ScreenSpaceOverlay; var cs = kan.GetComponent<CanvasScaler>(); cs.uiScaleMode = CanvasScaler.ScaleMode.ScaleWithScreenSize; cs.referenceResolution = new Vector2(1920, 1080); cs.screenMatchMode = CanvasScaler.ScreenMatchMode.Expand; kan.AddComponent<Arayuz>(); new GameObject("Olaylar", typeof(EventSystem), typeof(StandaloneInputModule)); kok.AddComponent<Kalite>(); kok.AddComponent<Deneme>();
        EditorSceneManager.SaveScene(sc, SAHNE); EditorBuildSettings.scenes = new[] { new EditorBuildSettingsScene(SAHNE, true) }; if (eksik > 0) Debug.LogWarning(eksik + " eşya yerleştirilemedi");
        StaticOcclusionCulling.smallestOccluder = 6; StaticOcclusionCulling.smallestHole = .5f; StaticOcclusionCulling.backfaceThreshold = 100; if (!StaticOcclusionCulling.Compute()) Debug.LogWarning("Örtme hesabı yapılamadı"); EditorSceneManager.SaveScene(sc, SAHNE);
        Kaynak();
    }
    /// <summary>Bütün tabelaları tek ağda toplar: tek çizim çağrısı.</summary>
    static void Tabelalar(HaritaVeri H, Transform ust)
    {
        var f = "Assets/Resources/Data/tabela_uv.json"; if (!File.Exists(f)) { Debug.LogError("tabela_uv.json yok"); return; } var uv = JsonUtility.FromJson<HaritaVeri>(File.ReadAllText(f)).tabelalar; var v = new List<Vector3>(); var u = new List<Vector2>(); var n = new List<Vector3>(); var t = new List<int>();
        for (int i = 0; i < H.tabelalar.Length; i++) { var e = H.tabelalar[i]; var c = uv[i]; int b = v.Count; var o = e.P + e.Q * Vector3.forward * .04f; var sag = e.Q * Vector3.left * e.g / 2; var yu = Vector3.up * e.h / 2; v.AddRange(new[] { o - sag - yu, o + sag - yu, o + sag + yu, o - sag + yu }); u.AddRange(new[] { new Vector2(c.x, c.y), new Vector2(c.x + c.g, c.y), new Vector2(c.x + c.g, c.y + c.h), new Vector2(c.x, c.y + c.h) }); for (int k = 0; k < 4; k++) n.Add(e.Q * Vector3.forward); t.AddRange(new[] { b, b + 2, b + 1, b, b + 3, b + 2 }); }
        var m = new Mesh { name = "Tabelalar" }; m.SetVertices(v); m.SetUVs(0, u); m.SetNormals(n); m.SetTriangles(t, 0); AssetDatabase.CreateAsset(m, "Assets/Settings/Tabelalar.asset"); var g = new GameObject("Tabelalar", typeof(MeshFilter), typeof(MeshRenderer)); g.transform.SetParent(ust); g.GetComponent<MeshFilter>().sharedMesh = m; var r = g.GetComponent<MeshRenderer>(); r.sharedMaterial = AssetDatabase.LoadAssetAtPath<Material>(M + "Tabela.mat"); r.shadowCastingMode = ShadowCastingMode.Off;
    }
    /// <summary>Senaryoda adı geçen sesler ve animasyonlar gerçekten var mı?</summary>
    static void Kaynak()
    {
        int s = 0, y = 0; foreach (var a in Veri.Diyalog.sohbetler.SelectMany(x => x.adimlar)) { if (string.IsNullOrEmpty(a.ses)) continue; s++; if (!Resources.Load<AudioClip>("Ses/" + a.ses)) y++; } foreach (var l in Veri.Diyalog.laflar) { s++; if (!Resources.Load<AudioClip>("Ses/" + l.ses)) y++; } Debug.Log($"SES: {s} replik, {y} eksik");
        long top = 0; foreach (var mf in Object.FindObjectsByType<MeshFilter>(FindObjectsInactive.Exclude, FindObjectsSortMode.None)) if (mf.sharedMesh) top += mf.sharedMesh.triangles.LongLength / 3; Debug.Log($"SAHNE üçgen: {top:N0}");
    }

    // ================= Derleme =================
    [MenuItem("Almancı/3 APK çıkar")] public static void Apk() { Derle(BuildTarget.Android, "Derleme/AlmanciSimulator.apk", BuildOptions.CompressWithLz4HC); }
    public static void LinuxTest() { PlayerSettings.runInBackground = true; try { Derle(BuildTarget.StandaloneLinux64, "Derleme/linux/almanci.x86_64", BuildOptions.Development); } finally { PlayerSettings.runInBackground = false; AssetDatabase.SaveAssets(); } }
    static void Derle(BuildTarget t, string yol, BuildOptions o) { Directory.CreateDirectory(Path.GetDirectoryName(yol)); if (t == BuildTarget.Android) { EditorUserBuildSettings.androidBuildSubtarget = MobileTextureSubtarget.ASTC; EditorUserBuildSettings.buildAppBundle = false; } var r = BuildPipeline.BuildPlayer(new BuildPlayerOptions { scenes = new[] { SAHNE }, locationPathName = yol, target = t, options = o }); Debug.Log($"DERLEME {r.summary.result} {r.summary.totalSize / 1048576f:0.0} MB, {r.summary.totalErrors} hata"); if (Application.isBatchMode && r.summary.result != BuildResult.Succeeded) EditorApplication.Exit(2); }
}

/// <summary>Model, ses ve arayüz görsellerinin içe aktarma ayarları.</summary>
public class Ithalat : AssetPostprocessor
{
    static readonly HashSet<string> dongu = new() { "idle", "yuru", "kos", "otur", "otur_cay", "konus1", "konus2", "konus_heyecan", "telefon", "el_salla", "halay", "tasi", "yaslan", "direksiyon", "alkis", "gul", "hava_at", "dinle", "anlat_buyuk", "kol_bagla", "cay_tasi", "otur_konus", "otur_konus2", "otur_gul", "otur_dinle", "parmak_salla", "sevin", "otur_kahve" };
    void OnPreprocessModel()
    {
        if (!assetPath.StartsWith("Assets/Models")) return; var m = (ModelImporter)assetImporter; bool kar = assetPath.Contains("/Karakter/"), an = assetPath.EndsWith("animasyon.fbx"); m.importCameras = m.importLights = m.importVisibility = m.importBlendShapes = false; m.meshCompression = ModelImporterMeshCompression.Low; m.isReadable = false; m.importNormals = ModelImporterNormals.Import; m.importTangents = ModelImporterTangents.None; m.materialImportMode = ModelImporterMaterialImportMode.ImportViaMaterialDescription; m.materialLocation = ModelImporterMaterialLocation.InPrefab;
        if (Directory.Exists("Assets/Materials")) foreach (var p in Directory.GetFiles("Assets/Materials", "*.mat")) { string ad = Path.GetFileNameWithoutExtension(p); var mt = AssetDatabase.LoadAssetAtPath<Material>("Assets/Materials/" + ad + ".mat"); if (mt) m.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), ad), mt); }
        m.animationType = kar ? ModelImporterAnimationType.Generic : ModelImporterAnimationType.None; if (kar) { m.avatarSetup = ModelImporterAvatarSetup.NoAvatar; m.optimizeGameObjects = false; } m.importAnimation = an; if (an) { m.animationCompression = ModelImporterAnimationCompression.Optimal; m.resampleCurves = true; }
    }
    void OnPreprocessAnimation()
    {
        if (!assetPath.EndsWith("animasyon.fbx")) return; var m = (ModelImporter)assetImporter; var c = m.defaultClipAnimations; foreach (var k in c) { int i = k.name.LastIndexOf('|'); if (i >= 0) k.name = k.name[(i + 1)..]; k.loopTime = dongu.Contains(k.name); k.loopPose = false; } m.clipAnimations = c;
    }
    // Yalnız dönüşler ve kalça konumu kalsın: aynı hareket çocukta da yaşlıda da çalışır.
    void OnPostprocessAnimation(GameObject k, AnimationClip c) { foreach (var b in AnimationUtility.GetCurveBindings(c)) { bool kon = b.propertyName.StartsWith("m_LocalPosition"), ol = b.propertyName.StartsWith("m_LocalScale"); if (ol || kon && !b.path.EndsWith("Kalca")) AnimationUtility.SetEditorCurve(c, b, null); } }
    void OnPreprocessAudio()
    {
        var a = (AudioImporter)assetImporter; bool muz = assetPath.Contains("/Muzik/"), ses = assetPath.Contains("/Ses/"), ort = assetPath.Contains("ortam_"); a.forceToMono = !muz; a.loadInBackground = false; var s = a.defaultSampleSettings; s.compressionFormat = AudioCompressionFormat.Vorbis; s.quality = ses ? .62f : muz ? .5f : .55f; s.loadType = muz || ort ? AudioClipLoadType.Streaming : ses ? AudioClipLoadType.CompressedInMemory : AudioClipLoadType.DecompressOnLoad; s.preloadAudioData = !(muz || ses || ort); a.defaultSampleSettings = s;
    }
    void OnPreprocessTexture()
    {
        if (!assetPath.Contains("/Resources/Arayuz/")) return; var t = (TextureImporter)assetImporter; string ad = Path.GetFileNameWithoutExtension(assetPath); if (ad == "harita") { t.maxTextureSize = 1024; t.wrapMode = TextureWrapMode.Clamp; t.mipmapEnabled = false; return; } t.textureType = TextureImporterType.Sprite; t.spriteImportMode = SpriteImportMode.Single; t.mipmapEnabled = false; t.alphaIsTransparency = true; t.maxTextureSize = 512; var ts = new TextureImporterSettings(); t.ReadTextureSettings(ts); ts.spriteMeshType = SpriteMeshType.FullRect; t.SetTextureSettings(ts); if (ad == "kutu") t.spriteBorder = Vector4.one * 40; if (ad == "kutu_kucuk") t.spriteBorder = Vector4.one * 14;
    }
}
