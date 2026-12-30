"""Generate standalone MME effects. No runtime include or helper DLL needed."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
# key light RGB, radius in MMD units, ambient multiplier
PRESETS = {
    "Default": ((.38,.38,.38),56,.95),
    "Match": ((.88,.92,1),42,.72),
    "Entrance": ((.62,.51,.43),26,.64),
    "Training": ((.58,.62,.67),84,1.07),
    "Cinematic": ((.85,.62,.53),32,.47),
}


def files(title):
    base = (HERE/"SkylineLights.fx").read_text("ascii")
    base = base.replace("Skyline_Arena.pmx","Skyline_"+title+".pmx")
    if title != "Arena":
        base = base[:base.index("float3 BlueLamp")] + base[base.index("struct Output"):]
        base = base[:base.index("    float3 blue =")] + base[base.index("    return float4(base.rgb"):]
    if title == "Training":
        base = "#define TRAINING\n"+base
    result = {}
    def add(name,source):
        result[name+".fx"] = source.encode("cp932")
        if title=="Arena":
            result[name+"_Feed.fx"] = b"#define SKYLINE_FEED\n"+result[name+".fx"]
    for mode,(rgb,radius,ambient) in PRESETS.items():
        photo = f"""
    float2 stage=(i.pos.xz-RingCenter.xz)/SKYLINE_STAGE_SCALE;
#ifdef TRAINING
    if(stage.x>56.5) stage.x -= 113;
#endif
    float pool=1-smoothstep({radius*0.40:.2f},{radius:.1f},length(stage));
    illumination = illumination*{ambient} + Diffuse.rgb*float3{rgb}*pool*(0.5+0.5*saturate(n.y));
    """
        src = base.replace("return float4(base.rgb",photo+"return float4(base.rgb")
        add("Photo_"+mode,src)
        if title=="WeighIn":
            continue
        contact = (HERE/"Contact.hlsl").read_text("utf8")
        src = src.replace("struct Output",contact+"\nstruct Output")
        src = src.replace("    o.pos = mul(p,World).xyz;", """
    float3 delta = deflect(mul(p,World).xyz);
    p.xyz += mul(delta,transpose((float3x3)World));
    o.pos = mul(p,World).xyz;""")
        add("RopeContact_"+mode,src)
    return result
