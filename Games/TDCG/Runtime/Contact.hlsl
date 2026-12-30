float4 SkylineStudioCODE : register(c192);
float4 SkylinePool : register(c193);
float4 SkylineHouse : register(c194);
float4 SkylineManual[96] : register(c96);
float2 manual(float4 load, float s) {
    float x = clamp(load.x,-28.8,28.8);
    float w = min((29.4+s)/(29.4+x),(29.4-s)/(29.4-x));
    return saturate(w)*load.yz;
}
float2 edit(int k, float s) {
    return manual(SkylineManual[k],s)+manual(SkylineManual[k+32],s)+manual(SkylineManual[k+64],s);
}
float3 lighting(float3 p, float4 show, float4 pool, float4 house) {
    float fade = 1-smoothstep(0.45,1.0,length(p.xz-pool.xy)/max(1.0,pool.w));
    float outside = smoothstep(38,54,max(max(abs(p.x),abs(p.z)),p.y));
    float lane = 1-smoothstep(9,24,abs(p.x+p.z));
    float along = (p.x-p.z)*0.5;
    lane *= smoothstep(35,50,abs(along))*(1-smoothstep(160,185,abs(along)));
    lane *= 1-smoothstep(15,30,abs(p.y));
    float3 entrance = along>0 ? house.y*float3(.14,.45,1) : house.z*float3(1,.15,.08);
    return max(0.0,(1.0+show.yzw)*(1.0-house.x*outside) + fade*pool.z + lane*entrance);
}
// Control vectors are (position on strand, outward deflection, reserved, reserved).
// All distances use XP5 units. An unbound add-on leaves the original shape.
float4 SkylineContactCODE[32] : register(c200);
float displacement(float4 load, float s) {
    float x = clamp(load.x,-28.8,28.8);
    float w = min((29.4+s)/(29.4+x),(29.4-s)/(29.4-x));
    return saturate(w)*clamp(load.y,0,6);
}
float3 contact(float3 p, inout float2 uv) {
    if (uv.x < 30) return p;
    float section = floor((uv.x-32)/32);
    uv.x -= 48+32*section;
    float east = step(3.5,section);
    float side = section-4*east;
    float alongX = frac(side*.5)*2;
    float s = lerp(p.z,p.x-113*east,alongX);
    float y = clamp((p.y-BOTTOM)/GAP,0,3);
    int lo = (int)min(2,floor(y));
    int k = (int)section*4+lo;
    float a = displacement(SkylineContactCODE[k],s);
    float b = displacement(SkylineContactCODE[k+1],s);
    float push = lerp(a,b,smoothstep(0.12,0.88,y-lo));
    float2 drag = lerp(edit(k,s),edit(k+1,s),smoothstep(0.12,0.88,y-lo));
    push += drag.x;
    p.y += drag.y;
    p.x += (1-alongX)*(side<2 ? push:-push);
    p.z += alongX*(side<2 ? -push:push);
    return p;
}
