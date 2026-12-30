#pragma once
#include "Capture.hpp"
#include <unordered_map>
#include <string_view>
#include <vector>
#include <mutex>

namespace skyline {
struct MeshKey {
    unsigned count, mask, rope, panel;
    float sample[5];
};
#include "MeshData.inc"

// Look up a named matrix in the shader's optional D3D9 constant table.
// Some game shaders keep LocalBone at c0 and the camera much later.
template<class Visit>
inline void matrices(const std::vector<DWORD> &code, Visit visit) {
    for (size_t i = 1; i + 8 < code.size(); ++i) {
        if (code[i] != 0x42415443 || (code[i - 1] & 0xffff) != D3DSIO_COMMENT)
            continue;
        size_t words = (code[i - 1] >> 16) & 0x7fff;
        if (words < 8 || words > code.size() - i)
            continue;
        const DWORD *t = &code[i + 1];
        const size_t size = (words - 1) * 4;
        if (t[4] % 4 || t[4] > size || t[3] > (size - t[4]) / 20)
            continue;
        for (unsigned j = 0; j < t[3]; ++j) {
            const auto *entry = t + t[4] / 4 + 5 * j;
            if (entry[0] >= size || (entry[1] & 65535) != 2)
                continue;
            const char *name = reinterpret_cast<const char *>(t) + entry[0];
            auto end = static_cast<const char *>(std::memchr(name, 0, size - entry[0]));
            if (!end)
                continue;
            std::string_view key(name, end - name);
            visit(key, int(entry[1] >> 16), int(entry[2] & 65535), t, size, entry[3]);
        }
    }
}

inline int cameraRegister(IDirect3DVertexShader9 *vs) {
    UINT bytes = 0;
    if (!vs || FAILED(vs->GetFunction(nullptr, &bytes)) || bytes < 32 || bytes > 1048576)
        return -1;
    std::vector<DWORD> code((bytes + 3) / 4);
    if (FAILED(vs->GetFunction(code.data(), &bytes)))
        return -1;
    int reg = -1;
    matrices(code, [&](auto key, int slot, int count, auto, auto, auto) {
        if (count == 4 && (key == "wvp" || key == "WVP" || key == "WorldViewProjection" ||
                           key == "ViewProjection" || key == "matWorldViewProj" || key == "WorldViewProj"))
            reg = slot;
    });
    return reg;
}

struct ActorShader {
    bool ink = false, toon = false;
    struct Binding { int slot = -1, count = 0; };
    Binding view, wv;
};

struct MeshProbe {
    std::mutex guard;
    std::unordered_map<uintptr_t, uint64_t> sizes;
    struct Prefix {
        BYTE data[128];
    };
    struct Upload {
        const void *ptr;
        size_t bytes;
    };
    std::unordered_map<uintptr_t, Upload> uploads;
    std::unordered_map<uintptr_t, Prefix> prefixes;
    std::unordered_map<IDirect3DVertexShader9 *, int> cameras;
    std::unordered_map<IDirect3DPixelShader9 *, ActorShader> actorShaders;
    Ref<IDirect3DVertexShader9> shaders[2];
    Ref<IDirect3DPixelShader9> paint, panel;
    unsigned candidates = 0, samples = 0, matched = 0, bound = 0, ropes = 0, mask = 0;
    unsigned redirected = 0, missing = 0;
    bool ropeDraw = false, panelDraw = false;
    int last = 0;
    void finish(int map) {
        last = map;
        redirected = missing = 0;
        mask = candidates = samples = matched = bound = ropes = 0;
        cameras.clear();
        actorShaders.clear();
    }
    void clear() {
        finish(0);
        {
            std::lock_guard<std::mutex> lock(guard);
            uploads.clear();
            prefixes.clear();
            sizes.clear();
        }
        for (auto &s : shaders)
            s.reset();
        paint.reset();
        panel.reset();
    }
    void forget(uintptr_t key) {
        uploads.erase(key);
        prefixes.erase(key);
    }
    void unmap(uintptr_t key) {
        auto it = uploads.find(key);
        if (it == uploads.end())
            return;
        if (prefixes.size() < 4096 && it->second.bytes >= sizeof(Prefix))
            std::memcpy(prefixes[key].data, it->second.ptr, sizeof(Prefix));
        uploads.erase(it);
    }
    // 0 is unrelated, 1 is a shared mesh awaiting another strip, 2..6 are map IDs.
    // Keep ambiguous scenery out of the character depth capture.
    unsigned identify(Device *d, Draw call) {
        if (call.topology != D3DPT_TRIANGLESTRIP || call.base < 0)
            return 0;
        auto it = std::lower_bound(std::begin(meshes), std::end(meshes), call.n,
                                   [](const MeshKey &a, unsigned n) { return a.count < n; });
        if (it == std::end(meshes) || it->count != call.n)
            return 0;
        ++candidates;
        Ref<IDirect3DVertexBuffer9> vb;
        UINT offset = 0, stride = 0;
        if (FAILED(d->GetStreamSource(0, &vb.p, &offset, &stride)) || !vb.p || stride < 20 ||
            stride > 128)
            return 0;
        D3DVERTEXBUFFER_DESC desc{};
        if (FAILED(vb.p->GetDesc(&desc)))
            return 0;
        const uint64_t start =
            offset + uint64_t(stride) * (call.indexed ? unsigned(call.base) : call.first);
        if (start + uint64_t(stride) * call.n > desc.Size)
            return 0;
        Prefix first{};
        bool cached = false;
        if (!start) {
            std::lock_guard<std::mutex> lock(guard);
            auto saved = prefixes.find(reinterpret_cast<uintptr_t>(vb.p));
            if (saved != prefixes.end()) {
                first = saved->second;
                cached = true;
            }
        }
        if (!cached) {
            if (desc.Usage & D3DUSAGE_WRITEONLY)
                return 0;
            void *data = nullptr;
            if (FAILED(vb.p->Lock(UINT(start), stride, &data, D3DLOCK_READONLY)))
                return 0;
            std::memcpy(first.data, data, stride);
            if (FAILED(vb.p->Unlock()))
                return 0;
        }
        Ref<IDirect3DVertexDeclaration9> decl;
        D3DVERTEXELEMENT9 items[MAXD3DDECLLENGTH + 1];
        UINT n = MAXD3DDECLLENGTH + 1;
        if (FAILED(d->GetVertexDeclaration(&decl.p)) || !decl.p ||
            FAILED(decl.p->GetDeclaration(items, &n)))
            return 0;
        float v[5];
        bool pos = false, uv = false;
        for (UINT j = 0; j < n; ++j) {
            auto &e = items[j];
            if (e.Stream || e.UsageIndex)
                continue;
            if (e.Usage == D3DDECLUSAGE_POSITION && e.Type == D3DDECLTYPE_FLOAT3 &&
                e.Offset + 12u <= stride) {
                std::memcpy(v, first.data + e.Offset, 12);
                pos = true;
            }
            if (e.Usage == D3DDECLUSAGE_TEXCOORD && e.Type == D3DDECLTYPE_FLOAT2 &&
                e.Offset + 8u <= stride) {
                std::memcpy(v + 3, first.data + e.Offset, 8);
                uv = true;
            }
        }
        if (!pos || !uv)
            return 0;
        ++samples;
        unsigned hits = 0;
        bool rope = false;
        panelDraw = false;
        for (; it != std::end(meshes) && it->count == call.n; ++it) {
            bool same = true;
            for (int j = 0; j < 5; ++j)
                same &= std::abs(v[j] - it->sample[j]) < .001f;
            if (same) {
                hits |= it->mask;
                rope |= it->rope != 0;
                panelDraw |= it->panel != 0;
            }
        }
        if (!hits)
            return 0;
        ropeDraw = rope;
        ++matched;
        ropes += rope;
        mask = (mask & hits) ? mask & hits : hits;
        if (mask & (mask - 1))
            return (mask & (1u << last)) ? last : 1;
        for (unsigned i = 2; i <= 6; ++i)
            if (mask == (1u << i))
                return i;
        return 1;
    }
    // The XP5 outline shader paints an expanded shell with PenColor. Replaying
    // both sides of it writes depth in front of the actual textured surface.
    ActorShader actorShader(Device *d) {
        Ref<IDirect3DPixelShader9> ps;
        if (FAILED(d->GetPixelShader(&ps.p)) || !ps.p)
            return {};
        auto [it, added] = actorShaders.try_emplace(ps.p);
        auto &info = it->second;
        if (!added)
            return info;
        UINT bytes = 0;
        if (FAILED(ps.p->GetFunction(nullptr, &bytes)) || !bytes || bytes > 1048576)
            return {};
        std::vector<DWORD> data((bytes + 3) / 4);
        if (FAILED(ps.p->GetFunction(data.data(), &bytes)))
            return {};
        std::string_view code(reinterpret_cast<const char *>(data.data()), bytes);
        info.toon = code.find("ShadeTex", 0, sizeof("ShadeTex")) != code.npos;
        info.ink = code.find("PenColor", 0, sizeof("PenColor")) != code.npos &&
                   code.find("ColorTex") == code.npos;
        matrices(data, [&](auto key, int slot, int count, const DWORD *t, size_t size, DWORD offset) {
            // Only the first three columns of XP5 float4x4 transforms carry normals.
            if (count < 1 || count > 4 || slot + count > 224 || offset % 4 || offset > size - 16)
                return;
            const DWORD *type = t + offset / 4;
            if (type[0] != 0x00030003 || type[1] != 0x00040004 || type[2] != 1)
                return; // MATRIX_COLUMNS, FLOAT, 4x4, non-array
            if (key == "view")
                info.view = {slot, std::min(count, 3)};
            if (key == "wv")
                info.wv = {slot, std::min(count, 3)};
        });
        return info;
    }
    int cameraSlot(IDirect3DVertexShader9 *vs) {
        auto [it, added] = cameras.emplace(vs, -1);
        if (added)
            it->second = cameraRegister(vs);
        return it->second;
    }
    bool matrix(Device *d, IDirect3DVertexShader9 *vs, float *rows) {
        if (vs) {
            int reg = cameraSlot(vs);
            if (reg < 0)
                reg = 0;
            if (reg > 252 || FAILED(d->GetVertexShaderConstantF(reg, rows, 4)))
                return false;
        } else {
            D3DMATRIX m{}, v{}, p{};
            if (FAILED(d->GetTransform(D3DTS_WORLD, &m)) ||
                FAILED(d->GetTransform(D3DTS_VIEW, &v)) ||
                FAILED(d->GetTransform(D3DTS_PROJECTION, &p)))
                return false;
            for (auto b : {v, p}) {
                D3DMATRIX a = m;
                m = {};
                for (int i = 0; i < 4; ++i)
                    for (int j = 0; j < 4; ++j)
                        for (int k = 0; k < 4; ++k)
                            m.m[i][j] += a.m[i][k] * b.m[k][j];
            }
            for (int i = 0; i < 16; ++i)
                rows[i] = m.m[i % 4][i / 4];
        }
        for (int i = 0; i < 16; ++i)
            if (!std::isfinite(rows[i]))
                return false;
        Inverse inverse;
        return inverse.set(rows);
    }
};

// Scope the replacement to one verified Skyline draw, including failed setup.
struct LivePass {
    Device *device = nullptr;
    IDirect3DVertexShader9 *original = nullptr;
    Ref<IDirect3DPixelShader9> pixel;
    Ref<IDirect3DBaseTexture9> originalTexture;
    bool redirected = false;
    DWORD addressU = 0, addressV = 0;
    bool haveAddress = false;
    float rows[16]{};

    // SkyShade is the only 256x4 texture in each exported TSO. XP5 can
    // assign it to s0, whereas our replay shader expects the paint there.
    static bool isPaint(IDirect3DBaseTexture9 *tex) {
        if (!tex || tex->GetType() != D3DRTYPE_TEXTURE)
            return false;
        D3DSURFACE_DESC desc{};
        return SUCCEEDED(static_cast<IDirect3DTexture9 *>(tex)->GetLevelDesc(0, &desc)) &&
               !(desc.Width == 256 && desc.Height == 4);
    }
    bool bindPaint(MeshProbe &probe) {
        if (FAILED(device->GetTexture(0, &originalTexture.p)))
            return false;
        if (!isPaint(originalTexture.p)) {
            for (DWORD slot = 1; slot < 8; ++slot) {
                Ref<IDirect3DBaseTexture9> tex;
                if (SUCCEEDED(device->GetTexture(slot, &tex.p)) && isPaint(tex.p)) {
                    if (FAILED(device->SetTexture(0, tex.p)))
                        return false;
                    redirected = true;
                    ++probe.redirected;
                    break;
                }
            }
            if (!redirected) {
                ++probe.missing;
                return false;
            }
        }
        // The ramp normally clamps, but the color atlas uses repeating UVs.
        if (FAILED(device->GetSamplerState(0, D3DSAMP_ADDRESSU, &addressU)) ||
            FAILED(device->GetSamplerState(0, D3DSAMP_ADDRESSV, &addressV)))
            return false;
        haveAddress = true;
        return SUCCEEDED(device->SetSamplerState(0, D3DSAMP_ADDRESSU, D3DTADDRESS_WRAP)) &&
               SUCCEEDED(device->SetSamplerState(0, D3DSAMP_ADDRESSV, D3DTADDRESS_WRAP));
    }
    bool bind(MeshProbe &probe, Device *d, IDirect3DVertexShader9 *vs, int code) {
        float camera[16];
        if (!probe.matrix(d, vs, camera))
            return false;
        auto &shader = probe.shaders[code & 1];
        if (!shader.p && FAILED(d->CreateVertexShader(code & 1 ? vsTall : vsStandard, &shader.p)))
            return false;
        if (!probe.paint.p && FAILED(d->CreatePixelShader(psLive, &probe.paint.p)))
            return false;
        if (FAILED(d->GetPixelShader(&pixel.p)) || FAILED(d->GetVertexShaderConstantF(0, rows, 4)))
            return false;
        device = d;
        original = vs;
        if (!bindPaint(probe) || FAILED(d->SetVertexShader(shader.p)) || FAILED(d->SetPixelShader(probe.paint.p)) ||
            FAILED(d->SetVertexShaderConstantF(0, camera, 4)))
            return false;
        ++probe.bound;
        return true;
    }
    // Bind the previous complete frame only after capturing the side view.
    Ref<IDirect3DBaseTexture9> savedRelay;
    DWORD panelCull = D3DCULL_NONE;
    bool relayBound = false;
    bool showPanel(MeshProbe &probe, IDirect3DTexture9 *picture) {
        if (!picture || (!probe.panel.p &&
                         FAILED(device->CreatePixelShader(psPanel, &probe.panel.p))))
            return false;
        if (FAILED(device->GetRenderState(D3DRS_CULLMODE, &panelCull)) ||
            FAILED(device->GetTexture(1, &savedRelay.p)) ||
            FAILED(device->SetTexture(1, picture)))
            return false;
        relayBound = true;
        return SUCCEEDED(device->SetRenderState(D3DRS_CULLMODE, D3DCULL_NONE)) &&
               SUCCEEDED(device->SetPixelShader(probe.panel.p));
    }
    ~LivePass() {
        if (!device)
            return;
        if (relayBound) {
            device->SetRenderState(D3DRS_CULLMODE, panelCull);
            device->SetTexture(1, savedRelay.p);
        }
        if (haveAddress) {
            device->SetSamplerState(0, D3DSAMP_ADDRESSU, addressU);
            device->SetSamplerState(0, D3DSAMP_ADDRESSV, addressV);
        }
        if (redirected)
            device->SetTexture(0, originalTexture.p);
        device->SetVertexShaderConstantF(0, rows, 4);
        device->SetPixelShader(pixel.p);
        device->SetVertexShader(original);
    }
};
} // namespace skyline
