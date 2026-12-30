"""Generate standalone MME effects. No runtime include or helper DLL needed."""

from pathlib import Path
from typing import NamedTuple, Tuple

HERE = Path(__file__).resolve().parent
STAGE_MODEL = "Skyline_Arena.pmx"
TRAINING_SPACING = 113  # MMD units between ring centres
POOL_INNER_FRACTION = 0.40
FEED_HEADER = b"#define SKYLINE_FEED\n"


class Preset(NamedTuple):
    rgb: Tuple[float, float, float]
    radius: float  # MMD units
    ambient: float


PRESETS = {
    "Default": Preset((0.38, 0.38, 0.38), 56, 0.95),
    "Match": Preset((0.88, 0.92, 1), 42, 0.72),
    "Entrance": Preset((0.62, 0.51, 0.43), 26, 0.64),
    "Training": Preset((0.58, 0.62, 0.67), 84, 1.07),
    "Cinematic": Preset((0.85, 0.62, 0.53), 32, 0.47),
}


def anchor(source, marker):
    if source.count(marker) != 1:
        raise ValueError(f"Expected exactly one shader anchor {marker!r}")
    return source.index(marker)


def omit_block(source, first, following):
    start = anchor(source, first)
    end = anchor(source, following)
    if start >= end:
        raise ValueError(f"Unexpected order of {first!r} and {following!r}")
    return source[:start] + source[end:]


def insert_before(source, marker, snippet):
    index = anchor(source, marker)
    return source[:index] + snippet + source[index:]


def stage_shader(title):
    if title not in ("Arena", "Training", "WeighIn"):
        raise ValueError(f"Unsupported stage {title!r}")
    source = (HERE / "SkylineLights.fx").read_text("ascii")
    if STAGE_MODEL not in source:
        raise ValueError("Missing PMX stage binding")
    if title == "Arena":
        return source
    source = omit_block(source, "float3 BlueLamp", "struct Output")
    source = omit_block(source, "    float3 blue =", "    return float4(base.rgb")
    if title == "Training":
        source = "#define TRAINING\n" + source
    return source.replace(STAGE_MODEL, f"Skyline_{title}.pmx")


def illumination(preset):
    rgb, radius, ambient = preset
    return f"""
    float2 stage=(i.pos.xz-RingCenter.xz)/SKYLINE_STAGE_SCALE;
#ifdef TRAINING
    if(stage.x>{TRAINING_SPACING / 2}) stage.x -= {TRAINING_SPACING};
#endif
    float pool=1-smoothstep({radius * POOL_INNER_FRACTION:.2f},{radius:.1f},length(stage));
    illumination = illumination*{ambient} + Diffuse.rgb*float3{rgb}*pool*(0.5+0.5*saturate(n.y));
    """


def with_contact(source, contact):
    source = insert_before(source, "struct Output", contact + "\n")
    return insert_before(
        source,
        "    o.pos = mul(p,World).xyz;",
        """
    float3 delta = deflect(mul(p,World).xyz);
    p.xyz += mul(delta,transpose((float3x3)World));
""",
    )


def files(title):
    base = stage_shader(title)
    contact = None
    if title != "WeighIn":
        contact = (HERE / "Contact.hlsl").read_text("utf8")
        if "float3 deflect(" not in contact:
            raise ValueError("Missing contact function")
    result = {}

    def add(name, source):
        encoded = source.encode("cp932")
        result[name + ".fx"] = encoded
        if title == "Arena":
            result[name + "_Feed.fx"] = FEED_HEADER + encoded

    for mode, preset in PRESETS.items():
        source = insert_before(base, "return float4(base.rgb", illumination(preset))
        add("Photo_" + mode, source)
        if contact is not None:
            add("RopeContact_" + mode, with_contact(source, contact))
    return result
