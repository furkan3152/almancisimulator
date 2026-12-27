Shader "Almanci/Gok"
{
    Properties { _Ust("Üst", Color) = (.3,.55,.9,1) _Ufuk("Ufuk", Color) = (.8,.9,1,1) _Alt("Alt", Color) = (.5,.5,.45,1) _GunesYon("Güneş yönü", Vector) = (0,1,0,0) _Yildiz("Yıldız", Float) = 0 }
    SubShader
    {
        Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" "RenderPipeline"="UniversalPipeline" } Cull Off ZWrite Off
        Pass
        {
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            CBUFFER_START(UnityPerMaterial) half4 _Ust, _Ufuk, _Alt; float4 _GunesYon; half _Yildiz; CBUFFER_END
            struct A { float4 p : POSITION; UNITY_VERTEX_INPUT_INSTANCE_ID }; struct V { float4 p : SV_POSITION; float3 d : TEXCOORD0; UNITY_VERTEX_OUTPUT_STEREO };
            V vert(A i) { V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_INITIALIZE_VERTEX_OUTPUT_STEREO(o); o.p = TransformObjectToHClip(i.p.xyz); o.d = i.p.xyz; return o; }
            float hash(float2 p) { p = frac(p * float2(123.34, 345.45)); p += dot(p, p + 34.345); return frac(p.x * p.y); }
            float gur(float2 p) { float2 i = floor(p), f = frac(p); f = f * f * (3 - 2 * f); return lerp(lerp(hash(i), hash(i + float2(1,0)), f.x), lerp(hash(i + float2(0,1)), hash(i + 1), f.x), f.y); }
            half4 frag(V i) : SV_Target
            {
                float3 d = normalize(i.d); half3 c = d.y > 0 ? lerp(_Ufuk.rgb, _Ust.rgb, pow(saturate(d.y), .55)) : lerp(_Ufuk.rgb, _Alt.rgb, saturate(-d.y * 6));
                float g = saturate(dot(d, normalize(_GunesYon.xyz))); c += _Ufuk.rgb * (pow(g, 8) * .22 + pow(g, 90) * .3) + smoothstep(.9988, .9993, g) * (1 - _Yildiz * .35);
                if (d.y > .03) // iki oktav yumuşak bulut
                { float2 u = d.xz / (d.y + .22) * 1.6 + _Time.x * .06; float b = gur(u) * .62 + gur(u * 2.3) * .38; c = lerp(c, lerp(_Ufuk.rgb, half3(1,1,1), .55 - _Yildiz * .5), smoothstep(.55, .85, b) * saturate(d.y * 6) * (.62 - _Yildiz * .38)); if (_Yildiz > .01) { float2 s = d.xz / (d.y + .5) * 90; c += _Yildiz * step(.9965, hash(floor(s))) * saturate(d.y * 3) * smoothstep(.45, .05, length(frac(s) - .5)); } }
                return half4(c, 1);
            }
            ENDHLSL
        }
    }
}
