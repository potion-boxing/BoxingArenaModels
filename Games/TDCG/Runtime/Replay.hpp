#pragma once
#define NOMINMAX
#include <windows.h>
#include <d3d9.h>
#include <array>

namespace skyline {
using Device = IDirect3DDevice9;
template <class T> struct Ref {
    T *p = nullptr;
    Ref() = default;
    Ref(const Ref &) = delete;
    Ref &operator=(const Ref &) = delete;
    ~Ref() { reset(); }
    void reset() {
        if (p)
            p->Release();
        p = nullptr;
    }
};

// Both off-screen passes replace the same targets. SetRenderTarget also resets
// the viewport and scissor, so restore those only after the main target.
template <size_t N> class ReplayState {
    Device *device;
    Ref<IDirect3DSurface9> color, depth;
    D3DVIEWPORT9 view{};
    RECT rect{};
    std::array<D3DRENDERSTATETYPE, N> states;
    std::array<DWORD, N> previous{};
    bool detached = false;

  public:
    ReplayState(Device *d, const std::array<D3DRENDERSTATETYPE, N> &keys) : device(d), states(keys) {}
    bool bind(IDirect3DSurface9 *target, IDirect3DSurface9 *stencil,
              const std::array<DWORD, N> &values) {
        if (detached || FAILED(device->GetRenderTarget(0, &color.p)) ||
            FAILED(device->GetDepthStencilSurface(&depth.p)) || FAILED(device->GetViewport(&view)) ||
            FAILED(device->GetScissorRect(&rect)))
            return false;
        for (size_t i = 0; i < N; ++i)
            if (FAILED(device->GetRenderState(states[i], &previous[i])))
                return false;
        if (FAILED(device->SetDepthStencilSurface(nullptr)))
            return false;
        detached = true;
        if (FAILED(device->SetRenderTarget(0, target)) ||
            FAILED(device->SetDepthStencilSurface(stencil)))
            return false;
        for (size_t i = 0; i < N; ++i)
            if (FAILED(device->SetRenderState(states[i], values[i])))
                return false;
        return true;
    }
    ~ReplayState() {
        if (!detached)
            return;
        device->SetDepthStencilSurface(nullptr);
        device->SetRenderTarget(0, color.p);
        device->SetDepthStencilSurface(depth.p);
        device->SetViewport(&view);
        device->SetScissorRect(&rect);
        for (size_t i = 0; i < N; ++i)
            device->SetRenderState(states[i], previous[i]);
    }
};
// The opaque arena requires a depth test and writes. Scope changes to its
// visible draw only. Leave depth-only, mask and stencil passes untouched.
class ArenaDepth {
    Device *device = nullptr;
    DWORD depth = 0, write = 0;
    bool strict = false, restoreDepth = false;

  public:
    bool ensure(Device *d) {
        DWORD mask, stencil;
        if (FAILED(d->GetRenderState(D3DRS_ZENABLE, &depth)) ||
            FAILED(d->GetRenderState(D3DRS_ZWRITEENABLE, &write)) || (depth && write) ||
            FAILED(d->GetRenderState(D3DRS_COLORWRITEENABLE, &mask)) || (mask & 7) != 7 ||
            FAILED(d->GetRenderState(D3DRS_STENCILENABLE, &stencil)) || stencil)
            return false;
        Ref<IDirect3DSurface9> surface;
        if (FAILED(d->GetDepthStencilSurface(&surface.p)) || !surface.p)
            return false;
        restoreDepth = true;
        device = d;
        return (depth || SUCCEEDED(d->SetRenderState(D3DRS_ZENABLE, D3DZB_TRUE))) &&
               (write || SUCCEEDED(d->SetRenderState(D3DRS_ZWRITEENABLE, TRUE)));
    }
    // The floor and distant enclosure are drawn after the ring. When two
    // fragments quantize to the same depth, keep the foreground fragment.
    bool protectForeground(Device *d) {
        DWORD mask, stencil, func;
        if (FAILED(d->GetRenderState(D3DRS_ZFUNC, &func)) || func != D3DCMP_LESSEQUAL ||
            FAILED(d->GetRenderState(D3DRS_COLORWRITEENABLE, &mask)) || (mask & 7) != 7 ||
            FAILED(d->GetRenderState(D3DRS_STENCILENABLE, &stencil)) || stencil ||
            FAILED(d->SetRenderState(D3DRS_ZFUNC, D3DCMP_LESS)))
            return false;
        strict = true;
        device = d;
        return true;
    }
    ~ArenaDepth() {
        if (!device) return;
        if (strict) device->SetRenderState(D3DRS_ZFUNC, D3DCMP_LESSEQUAL);
        if (restoreDepth && !write) device->SetRenderState(D3DRS_ZWRITEENABLE, write);
        if (restoreDepth && !depth) device->SetRenderState(D3DRS_ZENABLE, depth);
    }
};
struct Draw {
    unsigned topology, n, first;
    int base;
    bool indexed;
    bool supported() const {
        return n >= 3 && (topology == D3DPT_TRIANGLELIST || topology == D3DPT_TRIANGLESTRIP);
    }
    // Stream 0 is unchanged between near and far passes.
    bool validate(Device *d, UINT &capacity) const {
        if (!supported())
            return false;
        Ref<IDirect3DVertexBuffer9> vb;
        UINT off = 0, stride = 0;
        D3DVERTEXBUFFER_DESC desc{};
        if (FAILED(d->GetStreamSource(0, &vb.p, &off, &stride)) || !vb.p || !stride ||
            FAILED(vb.p->GetDesc(&desc)) || off >= desc.Size)
            return false;
        capacity = (desc.Size - off) / stride;
        if (indexed)
            return base >= 0 && UINT(base) < capacity;
        return first <= capacity && n <= capacity - first;
    }
    bool submit(Device *d, UINT capacity) const {
        const auto type = D3DPRIMITIVETYPE(topology);
        const UINT count = type == D3DPT_TRIANGLELIST ? n / 3 : n - 2;
        if (indexed)
            return SUCCEEDED(d->DrawIndexedPrimitive(type, base, 0, capacity - base, first, count));
        return SUCCEEDED(d->DrawPrimitive(type, first, count));
    }
    bool replay(Device *d) const {
        UINT capacity;
        return validate(d, capacity) && submit(d, capacity);
    }
};
} // namespace skyline
