Shader "Almanci/Su"
{
    Properties { _Koyu("Koyu", Color) = (.1,.33,.43,1) _Acik("Açık", Color) = (.27,.6,.68,1) }
    SubShader
    {
        Tags { "RenderType"="Opaque" "RenderPipeline"="UniversalPipeline" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"
            CBUFFER_START(UnityPerMaterial) half4 _Koyu, _Acik; CBUFFER_END
            struct A { float4 p : POSITION; }; struct V { float4 p : SV_POSITION; float3 w : TEXCOORD0; half f : TEXCOORD1; };
            V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.w.y += sin(o.w.x * .25 + _Time.y) * .05; o.p = TransformWorldToHClip(o.w); o.f = ComputeFogFactor(o.p.z); return o; }
            half4 frag(V i) : SV_Target
            {
                float2 p = i.w.xz; float t = _Time.y; float a = sin(p.x * .55 + t * .9 + sin(p.y * .31 + t * .4) * 1.7), b = sin(p.y * .8 - t * .7 + sin(p.x * .43 - t * .3) * 1.5), c = sin((p.x + p.y) * 1.7 + t * 1.6);
                float3 n = normalize(float3((a * .5 + c * .3) * .12, 1, (b * .5 + c * .3) * .12)); float3 v = normalize(GetWorldSpaceViewDir(i.w)); half fr = pow(1 - saturate(dot(n, v)), 4); Light l = GetMainLight();
                half3 r = lerp(_Koyu.rgb, _Acik.rgb, saturate(.45 + (a + b) * .16)) * (l.color * .55 + unity_AmbientSky.rgb * .7); r = lerp(r, unity_FogColor.rgb, fr * .6); r += l.color * pow(saturate(dot(n, normalize(l.direction + v))), 260) * 1.4; r += step(1.72, a + b + c * .28) * .10 * l.color; return half4(MixFog(r, i.f), 1);
            }
            ENDHLSL
        }
    }
}
