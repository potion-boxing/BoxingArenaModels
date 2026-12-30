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
    int back = 0, live = 0, map = 0, actors = 0;
    unsigned actorNamed = 0, actorFailed = 0, actorMiss = 0, inkSkipped = 0, shaded = 0, toonDraws = 0;
    bool started = false, shown = false, hasArena = false;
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
        back = live = map = actors = 0;
        started = shown = hasArena = false;
        actorNamed = actorFailed = actorMiss = inkSkipped = shaded = toonDraws = 0;
        panelAttempts = sceneDraws = skippedDepth = 0;
    }
    bool alloc(Device *d) {
        for (auto &t : picture)
            if (!t.p && FAILED(d->CreateTexture(W, H, 1, D3DUSAGE_RENDERTARGET, D3DFMT_A8R8G8B8,
                                                D3DPOOL_DEFAULT, &t.p, nullptr)))
                return false;
        return depth.p || SUCCEEDED(d->CreateDepthStencilSurface(W, H, D3DFMT_D16, D3DMULTISAMPLE_NONE,
                                                                 0, FALSE, &depth.p, nullptr));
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
    bool replay(Device *d, Draw call, int reg, const float *motion, bool toon = false) {
        Ref<IDirect3DSurface9> target;
        D3DVIEWPORT9 small{0, 0, W, H, 0, 1};
        // Retain the stock toon pass winding and transparent layer depth policy.
        // Rendering the reverse side of bangs can paint their dark underside over the face.
        DWORD cull = D3DCULL_NONE, write = TRUE;
        if (toon && (FAILED(d->GetRenderState(D3DRS_CULLMODE, &cull)) ||
                     FAILED(d->GetRenderState(D3DRS_ZWRITEENABLE, &write))))
            return false;
        ReplayState state(d, std::array{D3DRS_CULLMODE, D3DRS_SCISSORTESTENABLE, D3DRS_STENCILENABLE,
                                        D3DRS_COLORWRITEENABLE, D3DRS_ZENABLE, D3DRS_ZWRITEENABLE,
                                        D3DRS_ZFUNC, D3DRS_DEPTHBIAS, D3DRS_SLOPESCALEDEPTHBIAS});
        float old[128], savedCamera[16];
        if (FAILED(d->GetVertexShaderConstantF(reg, savedCamera, 4)))
            return false;
        if (!alloc(d) || FAILED(picture[back].p->GetSurfaceLevel(0, &target.p)) ||
            (motion && FAILED(d->GetVertexShaderConstantF(200, old, 32))) ||
            !state.bind(target.p, depth.p,
                        {cull, FALSE, FALSE, 15, D3DZB_TRUE, write, D3DCMP_LESSEQUAL, 0, 0}))
            return false;
        bool ok =
            SUCCEEDED(d->SetViewport(&small)) &&
            (started ||
             SUCCEEDED(d->Clear(0, nullptr, D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER, 0xff080f18, 1, 0))) &&
            SUCCEEDED(d->SetVertexShaderConstantF(reg, side, 4)) &&
            (!motion || SUCCEEDED(d->SetVertexShaderConstantF(200, motion, 32))) && call.replay(d);
        if (motion)
            d->SetVertexShaderConstantF(200, old, 32);
        d->SetVertexShaderConstantF(reg, savedCamera, 4);
        started |= ok;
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
    void arena(Device *d, Draw call, int code, const Solver &solver, bool overlay) {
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
        if (solver.scene == map)
            std::memcpy(motion, solver.motion, sizeof(motion));
        if (replay(d, call, 0, motion)) {
            ++sceneDraws;
            hasArena = true;
        }
    }
    bool normalView(float *out) const {
        const float *m = custom ? frozen : side;
        for (int i : {0, 4, 8}) {
            const float *v = m + i;
            float length = std::sqrt(v[0]*v[0] + v[1]*v[1] + v[2]*v[2]);
            if (!(length > 1e-8f) || !std::isfinite(length))
                return false;
            for (int j = 0; j < 3; ++j)
                out[i+j] = v[j] / length;
            out[i+3] = 0;
        }
        return true;
    }
    void actor(Device *d, Draw call, MeshProbe &probe, IDirect3DVertexShader9 *vs) {
        if (!capture || !map)
            return;
        const auto shader = probe.actorShader(d);
        if (shader.ink) {
            ++inkSkipped;
            return;
        }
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
        // XP5 front-lit materials use wv to select a discrete ShadeTex band.
        // Preserve the game's lighting basis for those materials even when orbiting.
        float saved[2][12], rotation[12];
        ActorShader::Binding slots[2];
        int changed = 0;
        if (!shader.toon && (shader.view.count || shader.wv.count) && normalView(rotation)) {
            for (auto binding : {shader.view, shader.wv}) {
                const auto [slot, count] = binding;
                if (count && SUCCEEDED(d->GetPixelShaderConstantF(slot, saved[changed], count)) &&
                    SUCCEEDED(d->SetPixelShaderConstantF(slot, rotation, count)))
                    slots[changed++] = binding;
            }
        }
        const bool ok = replay(d, call, reg, nullptr, shader.toon);
        toonDraws += ok && shader.toon;
        shaded += ok && changed;
        while (changed) {
            const auto [slot, count] = slots[--changed];
            d->SetPixelShaderConstantF(slot, saved[changed], count);
        }
        if (ok)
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
            live = map;
            back = 1 - back;
        }
        started = shown = hasArena = false;
        actorNamed = actorFailed = actorMiss = inkSkipped = shaded = toonDraws = 0;
        panelAttempts = sceneDraws = skippedDepth = 0;
        actors = 0;
    }
};
} // namespace skyline
