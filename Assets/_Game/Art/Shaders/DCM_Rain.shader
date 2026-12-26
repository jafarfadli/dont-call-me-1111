// Rain seen through the bedroom window, on flat sheets that stand along the wall outside (see Daylight).
// Falling: thin slanted comic strokes. On the pane: small drops that sit there and a few that run down it.
// Everything is drawn in metres in world space, so a sheet can have any size.
Shader "DontCallMe/Rain"
{
    Properties
    {
        [MainColor] _BaseColor ("Colour (A = opacity)", Color) = (0.86, 0.92, 1, 0.6)
        _Columns ("Columns Per Meter", Float) = 13
        _Length ("Stroke Length (m)", Float) = 0.24
        _Width ("Stroke Width (m)", Float) = 0.005
        _Speed ("Speed (m/s)", Float) = 5.5
        _Slant ("Slant (m sideways per m down)", Float) = 0.14
        _Amount ("Amount", Range(0, 1)) = 0.55
        [Toggle] _Pane ("On The Pane (drops instead of strokes)", Float) = 0
    }

    SubShader
    {
        // Behind the window glass, which is drawn at 3000.
        Tags { "RenderType" = "Transparent" "Queue" = "Transparent-20" "RenderPipeline" = "UniversalPipeline" "IgnoreProjector" = "True" }

        Pass
        {
            Name "Rain"
            Tags { "LightMode" = "UniversalForward" }
            Blend SrcAlpha OneMinusSrcAlpha
            ZWrite Off
            Cull Off

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex RainVertex
            #pragma fragment RainFragment
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
                half4 _BaseColor;
                float _Columns;
                float _Length;
                float _Width;
                float _Speed;
                float _Slant;
                float _Amount;
                float _Pane;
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

            Varyings RainVertex(Attributes input)
            {
                Varyings output;
                float3 world = TransformObjectToWorld(input.positionOS.xyz);
                output.positionCS = TransformWorldToHClip(world);
                // Along the window wall and up; a sheet further out gets other drops than the one before it.
                output.metres = float2(world.z + world.x * 7.31, world.y);
                return output;
            }

            float Hash(float n) { return frac(sin(n * 12.9898 + 4.1414) * 43758.547); }

            float Hash2(float2 n) { return frac(sin(dot(n, float2(12.9898, 78.233))) * 43758.547); }

            // One stroke now and then in every column.
            half Strokes(float2 p)
            {
                p.x += p.y * _Slant;
                float u = p.x * _Columns;
                float column = floor(u);
                float r = Hash(column);
                float across = abs(frac(u) - lerp(0.2, 0.8, Hash(column + 71.3))) / _Columns;
                float gap = _Length * 3.0;
                float fall = (p.y + _Time.y * _Speed * lerp(0.85, 1.15, r)) / gap + r * 31.0;
                float cell = floor(fall);
                float along = frac(fall) * gap;
                float size = _Length * lerp(0.55, 1.35, Hash2(float2(column, cell)));
                float here = step(Hash2(float2(cell, column + 17.0)), _Amount);
                float soft = max(fwidth(p.x), 1e-5);
                float stroke = saturate((_Width * 0.5 - across) / soft + 0.5);
                // Thick at the foot, thin at the top, as a pen draws them.
                stroke *= smoothstep(0.0, 0.012, along) * (1.0 - smoothstep(size * 0.35, size, along));
                return half(stroke * here);
            }

            // Drops that sit on the glass: x bright, y dark.
            float2 Sitting(float2 p, float size, float amount)
            {
                float2 cell = floor(p / size);
                float r = Hash2(cell + 3.7);
                float2 middle = (cell + float2(lerp(0.3, 0.7, Hash2(cell + 9.1)), lerp(0.3, 0.7, Hash2(cell + 5.3)))) * size;
                float radius = size * lerp(0.05, 0.17, r * r);
                float2 d = p - middle;
                // Pointed above, round below, as a drop hangs.
                d *= float2(1.0 + saturate(d.y / radius) * 0.9, 0.72);
                float soft = max(fwidth(p.x), 1e-5);
                float body = saturate((radius - length(d)) / soft + 0.5) * step(Hash2(cell + 23.0), amount);
                // The sky is seen upside down in a drop: a bright spot at its foot, dark above.
                float foot = saturate((radius * 0.5 - length(d + float2(0.0, radius * 0.4))) / soft + 0.5);
                return float2(body * foot, body * (1.0 - foot) * 0.8);
            }

            // Drops that run down it, in fits and starts, each with a thin wet line above.
            float2 Running(float2 p)
            {
                const float Wide = 0.11, High = 0.62, At = 0.18;
                float column = floor(p.x / Wide);
                float r = Hash(column + 0.5);
                float t = _Time.y * lerp(0.05, 0.13, r);
                t += 0.16 * sin(t * 6.0 + r * 20.0);
                float run = p.y / High + t + r * 17.0;
                float cell = floor(run);
                float at = frac(run);
                float x = (column + lerp(0.25, 0.75, Hash2(float2(column, cell)))) * Wide + 0.006 * sin(p.y * 31.0 + r * 40.0);
                float soft = max(fwidth(p.x), 1e-5);
                float2 d = float2(p.x - x, (at - At) * High * 0.7);
                float radius = lerp(0.006, 0.0095, r);
                float here = step(Hash2(float2(cell, column + 41.0)), 0.6);
                float drop = saturate((radius - length(d)) / soft + 0.5) * here;
                float foot = saturate((radius * 0.55 - length(d + float2(0.0, radius * 0.35))) / soft + 0.5);
                float wet = saturate((0.0022 - abs(d.x)) / soft + 0.5) * step(At, at) * (1.0 - smoothstep(At, 0.85, at)) * here;
                return float2(max(drop * foot, wet * 0.7), drop * (1.0 - foot));
            }

            half4 RainFragment(Varyings input) : SV_Target
            {
                if (_Pane < 0.5)
                    return half4(_BaseColor.rgb, _BaseColor.a * Strokes(input.metres));
                float2 drops = Sitting(input.metres, 0.05, 0.4);
                drops = max(drops, Sitting(input.metres + 0.37, 0.095, 0.35));
                drops = max(drops, Running(input.metres));
                half3 color = lerp(_BaseColor.rgb, _BaseColor.rgb * half3(0.3, 0.34, 0.45), saturate(drops.y));
                return half4(color, _BaseColor.a * saturate(drops.x + drops.y * 0.8));
            }
            ENDHLSL
        }
    }

    FallBack Off
}
