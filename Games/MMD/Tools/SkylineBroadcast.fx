// Skyline Boxing / potion-boxing. One feed for eight inward and outward panels.
float4x4 WVP : WORLDVIEWPROJECTION;
texture SkylineFeed : OFFSCREENRENDERTARGET <
    string Description = "Skyline Boxing camera";
    int Width = 1024;
    int Height = 576;
    int MipLevels = 1;
    float4 ClearColor = {0.012,0.022,0.04,1};
    float ClearDepth = 1.0;
    bool AntiAlias = false;
    string DefaultEffect = "self=hide;SkylineBroadcast*.x=hide;SkylineScreens*.x=hide;*=SkylineFeed.fx;";
>;
sampler2D Feed = sampler_state {
    Texture=<SkylineFeed>; MinFilter=LINEAR; MagFilter=LINEAR; MipFilter=NONE;
    AddressU=CLAMP; AddressV=CLAMP;
};
struct Panel { float4 clipPos : POSITION; float2 uv : TEXCOORD0; };
Panel VS(float4 p : POSITION, float2 uv : TEXCOORD0) {
    Panel o;
    o.clipPos=mul(p,WVP);
    o.uv=uv;
    return o;
}
float4 PS(Panel i) : COLOR0 { return float4(tex2D(Feed,i.uv).rgb,1); }
technique Panels < string MMDPass="object"; > {
    pass P {
        VertexShader = compile vs_3_0 VS();
        PixelShader = compile ps_3_0 PS();
    }
}
technique PanelsSS < string MMDPass="object_ss"; > {
    pass P {
        VertexShader = compile vs_3_0 VS();
        PixelShader = compile ps_3_0 PS();
    }
}
