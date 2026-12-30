#pragma once
#include "Replay.hpp"
#include "Contact.hpp"
#include "DepthSamples.hpp"

namespace skyline {
struct Frame {
    static constexpr int W = 240, H = 160;
    Ref<IDirect3DSurface9> color, depth;
    bool precise = false, cleared = false;
    int draws = 0, code = 0, contacts = 0;
    float rows[16]{};
    Solver solver;
    DepthSamples<W, H> samples;
    D3DVIEWPORT9 viewport{};
    Point target{};
    bool tracked = false;
    float scale = 1;
    void release() {
        color.reset();
        depth.reset();
        samples = {};
        cleared = false;
        draws = code = contacts = 0;
        solver = {};
        target = {};
        tracked = false;
    }
    bool allocate(Device *d) {
        if (color.p && depth.p)
            return true;
        if (!color.p && FAILED(d->CreateRenderTarget(W, H * 2, D3DFMT_A8R8G8B8, D3DMULTISAMPLE_NONE, 0,
                                                     FALSE, &color.p, nullptr)))
            return false;
        precise = SUCCEEDED(d->CreateDepthStencilSurface(
            W, H * 2, D3DFMT_D32F_LOCKABLE, D3DMULTISAMPLE_NONE, 0, FALSE, &depth.p, nullptr));
        return precise ||
               SUCCEEDED(d->CreateDepthStencilSurface(
                   W, H * 2, D3DFMT_D16_LOCKABLE, D3DMULTISAMPLE_NONE, 0, FALSE, &depth.p, nullptr));
    }
    // Draw only skinned surfaces, retaining the game's pose and vertex shader.
    // Two depths keep the far side of a torso when the camera faces the ring.
    void body(Device *d, Draw call) {
        UINT capacity;
        if (!call.validate(d, capacity) || !allocate(d))
            return;
        ReplayState state(d, std::array{D3DRS_ZENABLE, D3DRS_ZWRITEENABLE, D3DRS_ZFUNC, D3DRS_CULLMODE,
                                        D3DRS_COLORWRITEENABLE, D3DRS_STENCILENABLE,
                                        D3DRS_SCISSORTESTENABLE, D3DRS_DEPTHBIAS,
                                        D3DRS_SLOPESCALEDEPTHBIAS});
        if (!state.bind(color.p, depth.p,
                        {D3DZB_TRUE, TRUE, D3DCMP_LESSEQUAL, D3DCULL_NONE, 0, FALSE, FALSE, 0, 0}))
            return;
        bool ok = true;
        for (int half = 0; half < 2; ++half) {
            D3DVIEWPORT9 view{0, DWORD(half * H), W, H, 0, 1};
            if (FAILED(d->SetViewport(&view)) ||
                (!cleared && FAILED(d->Clear(0, nullptr, D3DCLEAR_ZBUFFER, 0, half ? 0.f : 1.f, 0))))
                return;
            if (half && FAILED(d->SetRenderState(D3DRS_ZFUNC, D3DCMP_GREATEREQUAL)))
                return;
            if (!call.submit(d, capacity))
                ok = false;
        }
        if (ok) {
            cleared = true;
            ++draws;
        }
    }
    bool background(Device *d, Draw call, int map) {
        if (FAILED(d->GetVertexShaderConstantF(0, rows, 4)))
            return false;
        if (FAILED(d->GetViewport(&viewport)))
            return false;
        if (solver.scene != map) {
            target = {};
            tracked = false;
        }
        code = map;
        if (solver.scene != code)
            solver.begin(code);
        float old[128];
        if (FAILED(d->GetVertexShaderConstantF(200, old, 32)))
            return false;
        float offsets[128];
        static_assert(sizeof(offsets) == sizeof(solver.motion));
        std::memcpy(offsets, solver.motion, sizeof(offsets));
        if (FAILED(d->SetVertexShaderConstantF(200, offsets, 32)))
            return false;
        bool ok = call.replay(d);
        d->SetVertexShaderConstantF(200, old, 32);
        return ok;
    }
    void updateTracking(float dt, Point sum, int count) {
        if (count) {
            float k = tracked ? 1 - std::exp(-10 * std::clamp(dt, .001f, .1f)) : 1.f;
            target.x += (sum.x / count - target.x) * k;
            target.z += (sum.z / count - target.z) * k;
        } else
            target = {};
        tracked = count > 0;
    }
    bool finish(float dt) {
        solver.begin(code);
        Inverse inverse;
        const bool read = code && cleared && inverse.set(rows) && samples.read(depth.p, precise);
        Point sum{};
        int count = 0;
        if (read) {
            for (const auto &pixel : samples) {
                Point p = inverse.point(2.f * pixel.x / W - 1, 1 - 2.f * pixel.y / H, pixel.z);
                p = {p.x / scale, p.y / scale, p.z / scale};
                if (code != 6)
                    solver.sample(p);
                if (std::abs(p.x) < 200 && std::abs(p.z) < 100 && p.y > 0 && p.y < 28) {
                    sum.x += p.x;
                    sum.z += p.z;
                    ++count;
                }
            }
        }
        updateTracking(dt, sum, count);
        contacts = solver.advance(dt);
        draws = code = 0;
        cleared = false;
        return read;
    }
};
} // namespace skyline
