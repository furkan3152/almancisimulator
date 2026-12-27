// Oyundaki bütün dokulu yüzeyler: doku × köşe rengi, gölge, en fazla 4 ek ışık, gece ışıması. Mobil için tek geçiş.
Shader "Almanci/Dokulu"
{
    Properties
    {
        _BaseMap("Doku", 2D) = "white" {} _BaseColor("Renk", Color) = (1,1,1,1) _Parlak("Parlaklık", Range(0,1)) = 0 _Isima("Gece ışıması", Range(0,4)) = 0 _HepIsi("Gündüz de ışır", Range(0,1)) = 0 [NoScaleOffset] _IsimaMap("Işıma haritası", 2D) = "black" {} [Toggle(_ISIMA_HARITA)] _IsimaVar("Işıma haritası kullan", Float) = 0
        [Toggle(_ALPHATEST_ON)] _Kes("Alfa kes", Float) = 0 _Cutoff("Eşik", Range(0,1)) = .42 [Enum(UnityEngine.Rendering.CullMode)] _Cull("Yüz", Float) = 2
        [Enum(UnityEngine.Rendering.BlendMode)] _Kaynak("Karışım kaynak", Float) = 1 [Enum(UnityEngine.Rendering.BlendMode)] _Hedef("Karışım hedef", Float) = 0 _ZYaz("Derinlik yaz", Float) = 1 _SisPay("Sis payı (uzak manzara daha az sislenir)", Range(0,1)) = 1
    }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
        TEXTURE2D(_BaseMap); SAMPLER(sampler_BaseMap); TEXTURE2D(_IsimaMap); half _Gece;
        CBUFFER_START(UnityPerMaterial) float4 _BaseMap_ST; half4 _BaseColor; half _Parlak, _Isima, _HepIsi, _Kes, _Cutoff, _Cull, _IsimaVar, _Kaynak, _Hedef, _ZYaz, _SisPay; CBUFFER_END
        struct A { float4 p : POSITION; float3 n : NORMAL; float2 uv : TEXCOORD0; half4 c : COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        ENDHLSL
        Pass
        {
            Name "Ana" Tags { "LightMode"="UniversalForward" } Cull [_Cull] Blend [_Kaynak] [_Hedef] ZWrite [_ZYaz]
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma shader_feature_local_fragment _ALPHATEST_ON
            #pragma shader_feature_local_fragment _ISIMA_HARITA
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fog
            #pragma multi_compile_instancing
            struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; float3 w : TEXCOORD1; half3 n : TEXCOORD2; half4 c : TEXCOORD3; UNITY_VERTEX_INPUT_INSTANCE_ID };
            V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o); o.w = TransformObjectToWorld(i.p.xyz); o.p = TransformWorldToHClip(o.w); o.n = TransformObjectToWorldNormal(i.n); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); o.c = half4(i.c.rgb * i.c.rgb, ComputeFogFactor(o.p.z)); return o; }
            half4 frag(V i, half yuz : VFACE) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i); half4 t = SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv);
                #if defined(_ALPHATEST_ON)
                clip(t.a - _Cutoff);
                #endif
                half3 al = t.rgb * _BaseColor.rgb * i.c.rgb; half3 n = normalize(i.n) * (yuz > 0 ? 1 : -1), v = GetWorldSpaceNormalizeViewDir(i.w);
                Light g = GetMainLight(TransformWorldToShadowCoord(i.w), i.w, half4(1, 1, 1, 1)); half nl = dot(n, g.direction); half golge = g.shadowAttenuation * g.distanceAttenuation;
                half3 isik = g.color * (saturate(nl * .88 + .12) * golge) + SampleSH(n); half3 par = 0;
                if (_Parlak > .01) { half s = pow(saturate(dot(n, normalize(g.direction + v))), 24 + _Parlak * 180); half fr = pow(1 - saturate(dot(n, v)), 4); par = g.color * (s * golge * _Parlak * 1.6) + lerp(unity_AmbientEquator.rgb, unity_AmbientSky.rgb, saturate(reflect(-v, n).y * 2)) * (_Parlak * (.12 + .75 * fr)); }
                #if defined(_ADDITIONAL_LIGHTS)
                InputData inputData = (InputData)0; inputData.positionWS = i.w; inputData.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.p); uint say = GetAdditionalLightsCount();
                LIGHT_LOOP_BEGIN(say) Light l = GetAdditionalLight(lightIndex, i.w); isik += l.color * (l.distanceAttenuation * saturate(dot(n, l.direction) * .8 + .2)); LIGHT_LOOP_END
                #elif defined(_ADDITIONAL_LIGHTS_VERTEX)
                isik += VertexLighting(i.w, n);
                #endif
                #if defined(_ISIMA_HARITA)
                half3 ia = SAMPLE_TEXTURE2D(_IsimaMap, sampler_BaseMap, i.uv).rgb;
                #else
                half3 ia = t.rgb * i.c.rgb;
                #endif
                half3 r = al * isik + par + ia * (_Isima * max(_Gece, _HepIsi)); return half4(MixFog(r, lerp(1, i.c.a, _SisPay)), t.a * _BaseColor.a);
            }
            ENDHLSL
        }
        Pass
        {
            Name "Golge" Tags { "LightMode"="ShadowCaster" } ZWrite On ZTest LEqual ColorMask 0 Cull [_Cull]
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma shader_feature_local_fragment _ALPHATEST_ON
            #pragma multi_compile_instancing
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Shadows.hlsl"
            float3 _LightDirection; struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
            V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); o.p = ApplyShadowClamping(TransformWorldToHClip(ApplyShadowBias(TransformObjectToWorld(i.p.xyz), TransformObjectToWorldNormal(i.n), _LightDirection))); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); return o; }
            half4 frag(V i) : SV_Target
            {
                #if defined(_ALPHATEST_ON)
                clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).a - _Cutoff);
                #endif
                return 0;
            }
            ENDHLSL
        }
        Pass
        {
            Name "Derinlik" Tags { "LightMode"="DepthOnly" } ZWrite On ColorMask R Cull [_Cull]
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma shader_feature_local_fragment _ALPHATEST_ON
            #pragma multi_compile_instancing
            struct V { float4 p : SV_POSITION; float2 uv : TEXCOORD0; };
            V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); o.p = TransformObjectToHClip(i.p.xyz); o.uv = TRANSFORM_TEX(i.uv, _BaseMap); return o; }
            half4 frag(V i) : SV_Target
            {
                #if defined(_ALPHATEST_ON)
                clip(SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv).a - _Cutoff);
                #endif
                return 0;
            }
            ENDHLSL
        }
    }
}
