// The robot's film (UI/RobotFilm.cs): the panels' picture, whose colour is already multiplied by its alpha, over the room's.
Shader "Hidden/DontCallMe/RobotOver"
{
    Properties { _MainTex ("Panels", 2D) = "black" {} }
    SubShader
    {
        Cull Off ZWrite Off ZTest Always
        Blend One OneMinusSrcAlpha
        Pass
        {
            CGPROGRAM
            #pragma vertex vert_img
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            float4 frag(v2f_img i) : SV_Target { return tex2D(_MainTex, i.uv); }
            ENDCG
        }
    }
}
