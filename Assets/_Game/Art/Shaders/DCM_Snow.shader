// Snow at night, seen through a window, on flat sheets that stand along the wall outside (StoryPipeline.AddSnow).
// Round flakes that sink slowly and swing from side to side. Everything is drawn in metres in world space, so a
// sheet can have any size.
Shader "DontCallMe/Snow"
{
    Properties
    {
        [MainColor] _BaseColor ("Colour (A = opacity)", Color) = (0.9, 0.94, 1, 0.9)
        _Cell ("Room For A Flake (m)", Float) = 0.12
        _Radius ("Flake Radius (m)", Float) = 0.008
        _Speed ("Speed (m/s)", Float) = 0.2
        _Amount ("Amount", Range(0, 1)) = 0.6
    }

    SubShader
    {
        // Behind the window glass, which is drawn at 3000.
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-20" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Snow"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex SnowVertex
            #pragma fragment SnowFragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _BaseColor;
                float _Cell;
                float _Radius;
                float _Speed;
                float _Amount;
            CBUFFER_END

            struct Attributes
            {
                float4 positionOS : POSITION;
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 metres : TEXCOORD0;
            };

            Varyings SnowVertex(Attributes input)
            {
                Varyings output;
                float3 world = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(world);
                // Along the sheet and up; a sheet further out gets other flakes than the one before it.
                float3 along = normalize(TransformObjectToWorldDir(float3(1, 0, 0)));
                float3 out_ = normalize(TransformObjectToWorldDir(float3(0, 0, 1)));
                output.metres = float2(dot(world, along) + dot(world, out_) * 5.17, world.y);
                return output;
            }

            float Hash(float n) { return frac(sin(n * 12.9898 + 4.1414) * 43758.547); }

            float Hash2(float2 n) { return frac(sin(dot(n, float2(12.9898, 78.233))) * 43758.547); }

            // At most one flake in each cell of a column that sinks at its own pace.
            half Flakes(float2 p, float other)
            {
                float column = floor(p.x / _Cell);
                float r = Hash(column + other);
                float fall = (p.y + _Time.y * _Speed * lerp(0.72, 1.25, r)) / _Cell + r * 31.0;
                float2 cell = float2(column + other, floor(fall));
                float here = step(Hash2(cell + 17.0), _Amount);
                float radius = _Radius * lerp(0.5, 1.2, Hash2(cell + 5.3));
                float swing = sin(_Time.y * lerp(0.5, 1.2, Hash2(cell + 1.7)) + Hash2(cell + 9.1) * 6.2832);
                float2 middle = float2(lerp(0.32, 0.68, Hash2(cell + 2.9)) + swing * 0.16, lerp(0.2, 0.8, Hash2(cell + 7.7)));
                float2 d = (float2(frac(p.x / _Cell), frac(fall)) - middle) * _Cell;
                float soft = max(fwidth(p.x), 1e-5);
                return half(saturate((radius - length(d)) / soft + 0.5) * here);
            }

            half4 SnowFragment(Varyings input) : SV_Target
            {
                // Two lots of flakes, the second leaning on the wind, so no columns show.
                float2 p = input.metres;
                half snow = max(Flakes(p, 0.0), Flakes(float2(p.x + p.y * 0.21, p.y * 0.98) + 3.3, 61.0));
                return half4(_BaseColor.rgb, _BaseColor.a * snow);
            }
            ENDHLSL
        }
    }

    FallBack Off
}
