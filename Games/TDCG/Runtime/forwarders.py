"""Generate typed COM forwarding methods from Zig 0.14.1's MinGW D3D9 declarations."""
from pathlib import Path
import re
import sys


def generate(header, interface, count, overrides, dest):
    block = header.split(f"DECLARE_INTERFACE_({interface},IUnknown)", 1)[1].split("};", 1)[0]
    methods = re.findall(r"STDMETHOD(_?)\((.*?)\)\(THIS_?(.*?)\)\s*PURE;", block, re.S)
    if len(methods) != count:
        raise ValueError(f"Unexpected {interface} declaration count {len(methods)}")
    lines = []
    skip = set(overrides) | {"QueryInterface", "AddRef", "Release"}
    for explicit, signature, args in methods:
        result, name = map(str.strip, signature.split(",")) if explicit else ("HRESULT", signature)
        if name in skip:
            skip.remove(name)
            continue
        params = " ".join(args.split())
        names, declarations = [], []
        for param in params.split(",") if params else []:
            match = re.search(r"[\s*](\w+)$", param.strip())
            name_arg = match[1] if match else f"arg{len(names)}"
            names.append(name_arg)
            declarations.append(param.strip() + ("" if match else " " + name_arg))
        params = ", ".join(declarations)
        lines.append(f"{result} WINAPI {name}({params}) noexcept override "
                     f"{{ return real->{name}({', '.join(names)}); }}")
    if skip:
        raise ValueError(skip)
    (dest / f"{interface}.inc").write_text("\n".join(lines) + "\n", encoding="ascii")


if __name__ == "__main__":
    source = Path(sys.argv[1]).read_text(encoding="utf-8")
    output = Path(sys.argv[2])
    generate(source, "IDirect3D9", 17, {"CreateDevice"}, output)
    generate(source, "IDirect3DDevice9", 119, {
        "Present", "Reset", "DrawPrimitive", "DrawIndexedPrimitive",
        "CreateVertexBuffer", "GetDirect3D", "BeginScene"
    }, output)
