#pragma once
#include "MeshProbe.hpp"

namespace skyline {
// Only replay calls actually submitted by XP5. The feed never samples the main colour buffer.
struct Broadcast {
    DWORD W = 640, H = 360;
    int fps = 0;
    float elapsed = 0;
    bool capture = true;
    void quality() {
        clear();
        W = W == 640 ? 960 : W == 960 ? 1280 : 640;
        H = W * 9 / 16;
    }
    void schedule(float dt) {
        if (!fps || !live) {
            capture = true;
            elapsed = 0;
            return;
        }
        elapsed += dt;
        capture = elapsed >= 1.f / fps;
        if (capture)
            elapsed = std::fmod(elapsed, 1.f / fps);
    }
    Ref<IDirect3DTexture9> picture[2];
    Ref<IDirect3DSurface9> depth;
    // Camera effects may render the full scene twice. Keep both colour and
    // depth independent so a geometry pass cannot overwrite the TV image.
    Ref<IDirect3DTexture9> alternate;
    Ref<IDirect3DSurface9> alternateDepth;
    struct Source {
        uintptr_t id = 0;
        unsigned format = 0, arena = 0, bodies = 0, samples = 0, textured = 0;
        bool started = false;
        int rank() const {
            if (!arena) return -1;
            const bool rgb = format == D3DFMT_A8R8G8B8 || format == D3DFMT_X8R8G8B8 ||
                             format == D3DFMT_A8B8G8R8 || format == D3DFMT_X8B8G8R8;
            return (bodies ? 32 : 0) + (textured ? 16 : 0) + (rgb ? 4 : 0) +
                   int(std::min(samples, 3u));
        }
    } sources[2];
    std::unordered_map<uintptr_t, unsigned> sampling;
    unsigned ignored = 0;
    bool preferAlternate() const {
        const int a = sources[0].rank(), b = sources[1].rank();
        return b > a || (b == a && sources[1].textured > sources[0].textured);
    }
    void resetSources() {
        sources[0] = sources[1] = {};
        sampling.clear();
        ignored = 0;
    }
    // Count texture instructions, independent of shader names and stale
    // textures left bound to unused samplers by a previous material.
    unsigned samplesFor(Device *d) {
        Ref<IDirect3DPixelShader9> shader;
        if (FAILED(d->GetPixelShader(&shader.p)) || !shader.p) return 0;
        auto key = reinterpret_cast<uintptr_t>(shader.p);
        auto it = sampling.find(key);
        if (it != sampling.end()) return it->second;
        UINT size = 0;
        if (FAILED(shader.p->GetFunction(nullptr, &size)) || size < 8 || size > 1048576) return 0;
        std::vector<DWORD> words((size + 3) / 4);
        if (FAILED(shader.p->GetFunction(words.data(), &size)) || D3DSHADER_VERSION_MAJOR(words[0]) < 2)
            return 0;
        unsigned n = 0;
        for (size_t i = 1; i < words.size();) {
            DWORD token = words[i++], op = token & D3DSI_OPCODE_MASK;
            if (op == D3DSIO_END) break;
            if (op == D3DSIO_TEX || op == D3DSIO_TEXLDL || op == D3DSIO_TEXLDD) ++n;
            i += op == D3DSIO_COMMENT ? ((token >> 16) & 0x7fff) : ((token >> 24) & 15);
        }
        return sampling[key] = n;
    }
    int back = 0, live = 0, map = 0, actors = 0;
    unsigned actorNamed = 0, actorFailed = 0, actorMiss = 0, flipped = 0, stencilDraws = 0;
    bool hasStencil = false;
    bool shown = false, hasArena = false;
    unsigned panelAttempts = 0, sceneDraws = 0, skippedDepth = 0;
    float main[16]{};
    // Side camera at the positive X edge looking down towards the canvas.
    // D3D9 HLSL column registers; 84 units horizontally at 16:9.
    float yaw = 0, pitch = .3844f, zoom = 1, scale = 1;
    bool custom = false, orbit = false;
    float panX = 0, panY = 0, frozen[16]{};
    void center() { panX = panY = 0; }
    void freeze(const float *rows) {
        center();
        custom = true;
        orbit = false;
        std::memcpy(frozen, rows, sizeof(frozen));
    }
    template<class Down> void pan(Down down, float dt) {
        const int x = int(down('D')) - int(down('A'));
        const int y = int(down('W')) - int(down('S'));
        if (!x && !y)
            return;
        // Half a picture height per second, independent of zoom and map scale.
        const float step = dt * (x && y ? .70710678f : 1.f) / (custom ? 1.f : zoom);
        const float limit = custom ? 1.f : 2.f;
        panX = std::clamp(panX + x * step * .5625f, -limit, limit);
        panY = std::clamp(panY + y * step, -limit, limit);
    }
    float side[16] = {0,
                      0,
                      1.f / 42,
                      0,
                      -.375f / 23.625f,
                      .927f / 23.625f,
                      0,
                      -8 * .927f / 23.625f,
                      -.927f / 320,
                      -.375f / 320,
                      0,
                      53.f / 320,
                      0,
                      0,
                      0,
                      1};
    void camera(float factor) {
        scale = factor;
        if (custom) {
            std::memcpy(side, frozen, sizeof(side));
            for (int j = 0; j < 4; ++j) {
                side[j] -= panX * frozen[12 + j];
                side[4 + j] -= panY * frozen[12 + j];
            }
            return;
        }
        float a = std::sin(yaw), b = std::cos(yaw), u = std::sin(pitch), v = std::cos(pitch);
        float w = zoom / 42 / scale, h = zoom / 23.625f / scale, d = 1.f / 320 / scale;
        float matrix[] = {-a * w,     0,      b * w,      -panX * zoom,
                          -u * b * h, v * h,  -u * a * h, -8 * v * h * scale - panY * zoom,
                          -v * b * d, -u * d, -v * a * d, 53.f / 320,
                          0,          0,      0,          1};
        std::memcpy(side, matrix, sizeof(side));
    }
    void clear() {
        for (auto &t : picture)
            t.reset();
        capture = true;
        elapsed = 0;
        depth.reset();
        alternate.reset();
        alternateDepth.reset();
        resetSources();
        back = live = map = actors = 0;
        shown = hasArena = false;
        actorNamed = actorFailed = actorMiss = flipped = stencilDraws = 0;
        panelAttempts = sceneDraws = skippedDepth = 0;
    }
    bool alloc(Device *d) {
        for (auto &t : picture)
            if (!t.p && FAILED(d->CreateTexture(W, H, 1, D3DUSAGE_RENDERTARGET, D3DFMT_A8R8G8B8,
                                                D3DPOOL_DEFAULT, &t.p, nullptr)))
                return false;
        if (depth.p)
            return true;
        // The arena spans 320 units. Prefer finer depth for close garment layers.
        for (auto format : {D3DFMT_D24S8, D3DFMT_D16})
            if (SUCCEEDED(d->CreateDepthStencilSurface(W, H, format, D3DMULTISAMPLE_NONE,
                                                       0, FALSE, &depth.p, nullptr))) {
                hasStencil = format == D3DFMT_D24S8;
                return true;
            }
        return false;
    }
    // Without shader metadata accept only a unique matching camera matrix.
    int matching(Device *d) {
        float constants[256 * 4];
        if (FAILED(d->GetVertexShaderConstantF(0, constants, 256)))
            return -1;
        int at = -1;
        for (int i = 0; i <= 252; i++) {
            if (std::memcmp(constants + 4 * i, main, sizeof(main)))
                continue;
            if (at >= 0)
                return -1;
            at = i;
        }
        return at;
    }
    // Sign of the screen axes relative to the direction of increasing depth.
    // Perspective uses clip W, orthographic uses clip Z. Pan adds multiples of
    // W to X/Y and therefore cannot change the sign.
    static float orientation(const float *m) {
        const float *z = m + ((m[12] || m[13] || m[14]) ? 12 : 8);
        return (m[1] * m[6] - m[2] * m[5]) * z[0] +
               (m[2] * m[4] - m[0] * m[6]) * z[1] +
               (m[0] * m[5] - m[1] * m[4]) * z[2];
    }
    bool replay(Device *d, Draw call, int reg, const float *motion) {
        Ref<IDirect3DSurface9> original;
        if (FAILED(d->GetRenderTarget(0, &original.p)) || !original.p || !alloc(d)) return false;
        const auto id = reinterpret_cast<uintptr_t>(original.p);
        const bool second = sources[0].id && sources[0].id != id;
        Source &source = sources[second];
        if (source.id && source.id != id) {
            ++ignored;
            return false;
        }
        if (!source.id) {
            D3DSURFACE_DESC desc{};
            if (FAILED(original.p->GetDesc(&desc))) return false;
            source.id = id;
            source.format = desc.Format;
        }
        if (second) {
            if (!alternate.p && FAILED(d->CreateTexture(W, H, 1, D3DUSAGE_RENDERTARGET,
                    D3DFMT_A8R8G8B8, D3DPOOL_DEFAULT, &alternate.p, nullptr))) return false;
            if (!alternateDepth.p && FAILED(d->CreateDepthStencilSurface(W, H,
                    hasStencil ? D3DFMT_D24S8 : D3DFMT_D16, D3DMULTISAMPLE_NONE,
                    0, FALSE, &alternateDepth.p, nullptr))) return false;
        }
        auto *z = second ? alternateDepth.p : depth.p;
        auto *image = second ? alternate.p : picture[back].p;
        Ref<IDirect3DSurface9> target;
        float old[128], savedCamera[16];
        if (FAILED(d->GetVertexShaderConstantF(reg, savedCamera, 4)) ||
            FAILED(image->GetSurfaceLevel(0, &target.p)))
            return false;
        auto submit = [&]() {
            D3DVIEWPORT9 small{0, 0, W, H, 0, 1};
            DWORD clear = D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER;
            if (hasStencil)
                clear |= D3DCLEAR_STENCIL;
            if (FAILED(d->SetViewport(&small)) ||
                (!source.started && FAILED(d->Clear(0, nullptr, clear, 0xff080f18, 1, 0))))
                return false;
            bool ok = SUCCEEDED(d->SetVertexShaderConstantF(reg, side, 4)) &&
                      (!motion || SUCCEEDED(d->SetVertexShaderConstantF(200, motion, 32))) &&
                      call.replay(d);
            if (motion)
                d->SetVertexShaderConstantF(200, old, 32);
            d->SetVertexShaderConstantF(reg, savedCamera, 4);
            source.started |= ok;
            if (ok && motion) ++source.arena;
            if (ok && !motion) {
                ++source.bodies;
                DWORD mask = 0;
                if (SUCCEEDED(d->GetRenderState(D3DRS_COLORWRITEENABLE, &mask)) && (mask & 7)) {
                    unsigned n = samplesFor(d);
                    source.samples = std::max(source.samples, n);
                    source.textured += n != 0;
                }
            }
            return ok;
        };
        if (motion) {
            // Only the arena needs two-sided decals and independent depth defaults.
            ReplayState state(d, std::array{D3DRS_CULLMODE, D3DRS_SCISSORTESTENABLE, D3DRS_STENCILENABLE,
                                            D3DRS_COLORWRITEENABLE, D3DRS_ZENABLE, D3DRS_ZWRITEENABLE,
                                            D3DRS_ZFUNC, D3DRS_DEPTHBIAS, D3DRS_SLOPESCALEDEPTHBIAS});
            return SUCCEEDED(d->GetVertexShaderConstantF(200, old, 32)) &&
                   state.bind(target.p, z,
                              {D3DCULL_NONE, FALSE, FALSE, 15, D3DZB_TRUE, TRUE, D3DCMP_LESSEQUAL, 0, 0}) &&
                   submit();
        }
        // Preserve each actor pass in submission order, including depth-only,
        // stencil, outline and transparent passes. Scissor coordinates belong
        // to the original render target, not this camera.
        DWORD cull, stencil;
        if (FAILED(d->GetRenderState(D3DRS_CULLMODE, &cull)) ||
            FAILED(d->GetRenderState(D3DRS_STENCILENABLE, &stencil)) || (stencil && !hasStencil))
            return false;
        bool reverse = orientation(savedCamera) * orientation(side) < 0;
        if (reverse && cull != D3DCULL_NONE) {
            cull = cull == D3DCULL_CW ? D3DCULL_CCW : D3DCULL_CW;
            ++flipped;
        }
        ReplayState state(d, std::array{D3DRS_CULLMODE, D3DRS_SCISSORTESTENABLE});
        bool ok = state.bind(target.p, z, {cull, FALSE}) && submit();
        stencilDraws += ok && stencil;
        return ok;
    }
    // Same panel centres as the Unity room, in decimetres relative to the mat.
    bool panels(Device *d) {
        Ref<IDirect3DStateBlock9> state;
        if (FAILED(d->CreateStateBlock(D3DSBT_ALL, &state.p)))
            return false;
        D3DMATRIX identity{}, projection{};
        for (int r = 0; r < 4; r++) {
            identity.m[r][r] = 1;
            for (int c = 0; c < 4; c++)
                projection.m[r][c] = main[4 * c + r];
        }
        // The first visible mesh can inherit a clipped viewport or a restricted color mask.
        d->SetRenderState(D3DRS_COLORWRITEENABLE, 15);
        d->SetRenderState(D3DRS_SCISSORTESTENABLE, FALSE);
        d->SetRenderState(D3DRS_CLIPPLANEENABLE, 0);
        d->SetRenderState(D3DRS_DEPTHBIAS, 0);
        d->SetRenderState(D3DRS_SLOPESCALEDEPTHBIAS, 0);
        d->SetRenderState(D3DRS_FILLMODE, D3DFILL_SOLID);
        d->SetVertexShader(nullptr);
        d->SetPixelShader(nullptr);
        d->SetFVF(D3DFVF_XYZ | D3DFVF_TEX1);
        d->SetTransform(D3DTS_WORLD, &identity);
        d->SetTransform(D3DTS_VIEW, &identity);
        d->SetTransform(D3DTS_PROJECTION, &projection);
        if (FAILED(d->SetTexture(0, picture[1 - back].p))) {
            state.p->Apply();
            return false;
        }
        d->SetTextureStageState(0, D3DTSS_COLOROP, D3DTOP_SELECTARG1);
        d->SetTextureStageState(0, D3DTSS_COLORARG1, D3DTA_TEXTURE);
        d->SetTextureStageState(0, D3DTSS_ALPHAOP, D3DTOP_SELECTARG1);
        d->SetTextureStageState(0, D3DTSS_ALPHAARG1, D3DTA_TEXTURE);
        d->SetTextureStageState(0, D3DTSS_TEXCOORDINDEX, 0);
        d->SetTextureStageState(0, D3DTSS_TEXTURETRANSFORMFLAGS, D3DTTFF_DISABLE);
        d->SetTextureStageState(1, D3DTSS_COLOROP, D3DTOP_DISABLE);
        d->SetSamplerState(0, D3DSAMP_MINFILTER, D3DTEXF_LINEAR);
        d->SetSamplerState(0, D3DSAMP_MAGFILTER, D3DTEXF_LINEAR);
        for (auto key : {D3DRS_LIGHTING, D3DRS_FOGENABLE, D3DRS_ALPHATESTENABLE, D3DRS_ALPHABLENDENABLE,
                         D3DRS_STENCILENABLE, D3DRS_VERTEXBLEND, D3DRS_INDEXEDVERTEXBLENDENABLE})
            d->SetRenderState(key, 0);
        d->SetRenderState(D3DRS_CULLMODE, D3DCULL_NONE);
        d->SetRenderState(D3DRS_ZENABLE, D3DZB_TRUE);
        d->SetRenderState(D3DRS_ZWRITEENABLE, TRUE);
        d->SetRenderState(D3DRS_ZFUNC, D3DCMP_LESSEQUAL);
        struct V {
            float x, y, z, u, v;
        };
        bool ok = true;
        for (int i = 0; i < 8; i++) {
            bool wall = i >= 4;
            float a = (i + (wall ? .5f : 0.f)) * 1.57079633f;
            float x = std::sin(a), z = std::cos(a);
            float width = wall ? 126 : 73.2f, r = wall ? 272.9f : 39.1f, y = wall ? 114.2f : 77.5f;
            V vertices[4];
            for (int j = 0; j < 4; j++) {
                float u = j / 2, v = j % 2, h = (u - .5f) * width * (wall ? 1 : -1);
                vertices[j] = {scale * (r * x + h * z), scale * (y + (.5f - v) * width * 9 / 16),
                               scale * (r * z - h * x), u, v};
            }
            if (FAILED(d->DrawPrimitiveUP(D3DPT_TRIANGLESTRIP, 2, vertices, sizeof(V))))
                ok = false;
        }
        return SUCCEEDED(state.p->Apply()) && ok;
    }
    void arena(Device *d, Draw call, int code, const Solver &solver, bool overlay, const Load *held = nullptr) {
        if (map != code) {
            clear();
            map = code;
        }
        // A depth prepass is not the camera view. Wait for the color pass.
        DWORD mask = 0;
        if (FAILED(d->GetRenderState(D3DRS_COLORWRITEENABLE, &mask)) || !(mask & 7)) {
            ++skippedDepth;
            return;
        }
        if (FAILED(d->GetVertexShaderConstantF(0, main, 4)))
            return;
        if (overlay && !shown && live == map && panelAttempts < 3) {
            ++panelAttempts;
            shown = panels(d);
        }
        if (!capture) {
            hasArena = true;
            return;
        }
        float motion[128]{};
        if (held)
            std::memcpy(motion, held, sizeof(motion));
        else if (solver.scene == map)
            std::memcpy(motion, solver.motion, sizeof(motion));
        if (replay(d, call, 0, motion)) {
            ++sceneDraws;
            hasArena = true;
        }
    }
    void actor(Device *d, Draw call, MeshProbe &probe, IDirect3DVertexShader9 *vs) {
        if (!capture || !map)
            return;
        // Unused registers can still contain a copy of the arena WVP.
        int reg = probe.cameraSlot(vs);
        if (reg >= 0 && reg <= 252)
            ++actorNamed;
        else
            reg = matching(d);
        if (reg < 0) {
            ++actorMiss;
            return;
        }
        if (replay(d, call, reg, nullptr))
            ++actors;
        else
            ++actorFailed;
    }
    void finish() {
        if (!hasArena) {
            clear();
            return;
        }
        if (capture) {
            if (preferAlternate()) std::swap(picture[back].p, alternate.p);
            live = map;
            back = 1 - back;
        }
        resetSources();
        shown = hasArena = false;
        actorNamed = actorFailed = actorMiss = flipped = stencilDraws = 0;
        panelAttempts = sceneDraws = skippedDepth = 0;
        actors = 0;
    }
};
} // namespace skyline
