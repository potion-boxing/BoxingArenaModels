// Project in unscaled XP5 space so the face and its raised decals sample the same feed.
sampler2D relay : register(s1);
float4 displayPanel(Surface i) : COLOR {
    float3 p = i.xyz;
    float2 a = abs(p.xz);
    float2 s = sign(p.xz);
    float wallDistance = (a.x + a.y) * 0.70710678;
    float wallX = (p.x*s.y - p.z*s.x) * 0.70710678;
    float2 wall = float2(wallX / 121.92, (114.16-p.y) / 68.58);
    float innerX = a.x > a.y ? p.z*s.x : -p.x*s.y;
    float2 inner = float2(innerX / 72.0, (77.5375-p.y) / 40.5);
    bool isWall = abs(wallDistance-274.68) < 0.27;
    bool isInner = abs(max(a.x,a.y)-38.5) < 0.31;
    float2 uv = isWall ? wall : inner;
    if ((isWall || isInner) && max(abs(uv.x),abs(uv.y)) <= 0.501)
        return float4(tex2Dlod(relay,float4(clamp(uv+0.5,0.002,0.998),0,0)).rgb,1);
    return display(i);
}
