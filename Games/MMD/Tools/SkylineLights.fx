#define SKYLINE_STAGE_SCALE 1.0
// Skyline Boxing / potion-boxing. Optional MME object shader for PMX.
float4x4 World : WORLD;
#ifdef SKYLINE_FEED
float3 Eye : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="FeedCamera"; >;
float3 Aim : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="FeedAim"; >;

// Left-handed camera, 16:9, vertical FOV 42 degrees. Neither the scene
// camera nor the scene aspect ratio participates in this projection.
float4 feedClip(float3 worldPos) {
    float3 z = Aim-Eye;
    z = dot(z,z)>0.000001 ? normalize(z) : float3(0,0,1);
    float3 up = abs(z.y)>0.9999 ? float3(0,0,1) : float3(0,1,0);
    float3 x = normalize(cross(up,z));
    float3 y = cross(z,x);
    float3 v = worldPos-Eye;
    float depth = dot(v,z);
    const float nearPlane=0.1*SKYLINE_STAGE_SCALE, farPlane=3000.0*SKYLINE_STAGE_SCALE;
    return float4(dot(v,x)*2.605089*9.0/16.0, dot(v,y)*2.605089,
                  (depth-nearPlane)*farPlane/(farPlane-nearPlane), depth);
}
#else
float4x4 WVP : WORLDVIEWPROJECTION;
#endif
float4 Diffuse : DIFFUSE < string Object="Geometry"; >;
float3 Ambient : AMBIENT < string Object="Geometry"; >;
float3 Sun : DIFFUSE < string Object="Light"; >;
float3 SunDir : DIRECTION < string Object="Light"; >;
texture Albedo : MATERIALTEXTURE;
sampler2D Tex = sampler_state {
    Texture=<Albedo>; MinFilter=LINEAR; MagFilter=LINEAR; MipFilter=LINEAR;
    AddressU=WRAP; AddressV=WRAP;
};

float3 RingCenter : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="Root"; >;
float3 BlueLamp : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="BlueLamp"; >;
float3 BlueAim : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="BlueAim"; >;
float BlueDim : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="BlueDim"; >;
float BlueBoost : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="BlueBoost"; >;
float BlueWide : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="BlueWide"; >;
float BlueCutR : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="BlueCutR"; >;
float BlueCutG : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="BlueCutG"; >;
float BlueCutB : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="BlueCutB"; >;
float3 RedLamp : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="RedLamp"; >;
float3 RedAim : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="RedAim"; >;
float RedDim : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="RedDim"; >;
float RedBoost : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="RedBoost"; >;
float RedWide : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="RedWide"; >;
float RedCutR : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="RedCutR"; >;
float RedCutG : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="RedCutG"; >;
float RedCutB : CONTROLOBJECT < string name="Skyline_Arena.pmx"; string item="RedCutB"; >;

struct Output {
    float4 clipPos : POSITION;
    float3 pos : TEXCOORD0;
    float3 normal : TEXCOORD1;
    float2 uv : TEXCOORD2;
};

Output VS(float4 p : POSITION, float3 n : NORMAL, float2 uv : TEXCOORD0) {
    Output o;
    o.pos = mul(p,World).xyz;
#ifdef SKYLINE_FEED
    o.clipPos = feedClip(o.pos);
#else
    o.clipPos = mul(p,WVP);
#endif
    o.normal = mul(n,(float3x3)World);
    o.uv = uv;
    return o;
}

// Cone radius is measured on the target plane in MMD units.
float cone(float3 p, float3 n, float3 lamp, float3 aim, float radius, float reach) {
    float3 axis = aim-lamp;
    float lengthAxis = max(length(axis),0.001);
    axis /= lengthAxis;
    float3 v = p-lamp;
    float depth = dot(v,axis);
    float edge = max(depth*radius/lengthAxis,0.001);
    float radial = length(v-axis*depth);
    float mask = 1.0-smoothstep(0.48*edge,edge,radial);
    float dist = max(length(v),0.001);
    float diffuse = saturate(dot(n,-v/dist));
    return step(0.001,depth)*mask*(1.0-smoothstep(0.78*reach,reach,dist))*(0.14+0.86*diffuse);
}

float entrance(float3 p, float3 n, float3 lamp, float3 aim, float dim, float boost, float wide) {
    float radius = (15.5*SKYLINE_STAGE_SCALE)*(1.0+wide);
    float key = cone(p,n,lamp,aim,radius,(300.0*SKYLINE_STAGE_SCALE));
    float2 delta = RingCenter.xz-aim.xz;
    float2 forward = delta/max(length(delta),0.001);
    float3 front = aim+float3(forward.x*(26.0*SKYLINE_STAGE_SCALE),(8.5*SKYLINE_STAGE_SCALE),forward.y*(26.0*SKYLINE_STAGE_SCALE));
    float fill = cone(p,n,front,aim,radius,(70.0*SKYLINE_STAGE_SCALE));
    return step(0.001,length(lamp-aim))*(key+0.81818*fill)*1.65*saturate(1.0-dim)*(1.0+boost);
}

float4 PS(Output i, uniform bool textured) : COLOR0 {
    float4 base = float4(1,1,1,1);
    if (textured) base = tex2D(Tex,i.uv);
    float alpha = base.a*Diffuse.a;
    clip(alpha-0.004);
    float3 n = i.normal/max(length(i.normal),0.001);
    float3 illumination = Ambient+Diffuse.rgb*Sun*(0.30+0.70*saturate(dot(n,-SunDir)));
    float3 blue = float3(0.75,0.86,1)*saturate(1-float3(BlueCutR,BlueCutG,BlueCutB));
    float3 red = float3(1,0.8,0.73)*saturate(1-float3(RedCutR,RedCutG,RedCutB));
    illumination += Diffuse.rgb*(
        blue*entrance(i.pos,n,BlueLamp,BlueAim,BlueDim,BlueBoost,BlueWide)
       +red*entrance(i.pos,n,RedLamp,RedAim,RedDim,RedBoost,RedWide));
    return float4(base.rgb*illumination,alpha);
}

technique MainTexture < string MMDPass="object"; bool UseTexture=true; > {
    pass P {
        VertexShader = compile vs_3_0 VS();
        PixelShader = compile ps_3_0 PS(true);
    }
}
technique MainPlain < string MMDPass="object"; bool UseTexture=false; > {
    pass P {
        VertexShader = compile vs_3_0 VS();
        PixelShader = compile ps_3_0 PS(false);
    }
}
technique ShadowTexture < string MMDPass="object_ss"; bool UseTexture=true; > {
    pass P {
        VertexShader = compile vs_3_0 VS();
        PixelShader = compile ps_3_0 PS(true);
    }
}
technique ShadowPlain < string MMDPass="object_ss"; bool UseTexture=false; > {
    pass P {
        VertexShader = compile vs_3_0 VS();
        PixelShader = compile ps_3_0 PS(false);
    }
}
