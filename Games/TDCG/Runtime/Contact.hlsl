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
    p.x += (1-alongX)*(side<2 ? push:-push);
    p.z += alongX*(side<2 ? -push:push);
    return p;
}
