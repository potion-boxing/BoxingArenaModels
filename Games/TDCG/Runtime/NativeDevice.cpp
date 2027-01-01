// Direct3D 9 C ABI. Keep the runtime's original COM identities, reference
// counts and resource back-pointers. Never modify shared driver tables.
#define CINTERFACE
#include "NativeDevice.hpp"
#include <cstring>
#include <cstdint>

namespace xp5 {
namespace {
using Api = IDirect3D9;
using Device = IDirect3DDevice9;

// XP5 has one main render device. Leave secondary devices untouched.
// Each private dispatch table lives for the entire process, including resets.
template <class T, class Table> struct Dispatch {
    T *object = nullptr;
    Table original{}, active{};
    // The system D3D9 implementation also dispatches private methods through
    // this table (including during SetStreamSource). Preserve its opaque tail
    // without interpreting any entries or crossing a memory region boundary.
    void *extension[256]{};

    bool prepare(T *current) {
        if (object || !current)
            return false;
        MEMORY_BASIC_INFORMATION region{};
        auto *runtime = current->lpVtbl;
        if (!VirtualQuery(runtime, &region, sizeof(region)) || region.State != MEM_COMMIT ||
            (region.Protect & (PAGE_NOACCESS | PAGE_GUARD)))
            return false;
        auto available = uintptr_t(region.BaseAddress) + region.RegionSize - uintptr_t(runtime);
        if (available < sizeof(Table))
            return false;
        object = current;
        original = active = *runtime;
        auto tail = available - sizeof(Table);
        std::memcpy(extension, reinterpret_cast<const char *>(runtime) + sizeof(Table),
                    tail < sizeof(extension) ? tail : sizeof(extension));
        return true;
    }
    void publish() { object->lpVtbl = &active; }
};

Dispatch<Api, IDirect3D9Vtbl> factory;
Dispatch<Device, IDirect3DDevice9Vtbl> device;
HWND focus;

ULONG WINAPI releaseApi(Api *self) {
    ULONG refs = factory.original.Release(self);
    if (!refs)
        factory.object = nullptr;
    return refs;
}

ULONG WINAPI releaseDevice(Device *self) {
    ULONG refs = device.original.Release(self);
    if (!refs) {
        device.object = nullptr;
        lost();
    }
    return refs;
}

HRESULT WINAPI resetDevice(Device *self, D3DPRESENT_PARAMETERS *pp) {
    lost();
    HRESULT hr = device.original.Reset(self, pp);
    if (SUCCEEDED(hr))
        created(pp->hDeviceWindow ? pp->hDeviceWindow : focus);
    return hr;
}

HRESULT WINAPI begin(Device *self) {
    scene();
    return device.original.BeginScene(self);
}

HRESULT WINAPI display(Device *self, const RECT *src, const RECT *dst, HWND target,
                       const RGNDATA *dirty) {
    present(self, target);
    HRESULT hr = device.original.Present(self, src, dst, target, dirty);
    presented(hr);
    return hr;
}

HRESULT WINAPI buffer(Device *self, UINT length, DWORD usage, DWORD fvf, D3DPOOL pool,
                      IDirect3DVertexBuffer9 **out, HANDLE *shared) {
    // MeshProbe needs a readable first vertex when XP5 substitutes a shader.
    auto create = device.original.CreateVertexBuffer;
    if ((usage & D3DUSAGE_WRITEONLY) && !shared) {
        HRESULT hr = create(self, length, usage & ~D3DUSAGE_WRITEONLY, fvf, pool, out, shared);
        if (SUCCEEDED(hr))
            return hr;
    }
    return create(self, length, usage, fvf, pool, out, shared);
}

HRESULT WINAPI primitive(Device *self, D3DPRIMITIVETYPE type, UINT first, UINT count) {
    if (draw(self, type, count, first, 0, false))
        return D3D_OK;
    return device.original.DrawPrimitive(self, type, first, count);
}

HRESULT WINAPI indexed(Device *self, D3DPRIMITIVETYPE type, INT base, UINT min, UINT vertices,
                       UINT first, UINT count) {
    if (draw(self, type, count, first, base, true))
        return D3D_OK;
    return device.original.DrawIndexedPrimitive(self, type, base, min, vertices, first, count);
}

HRESULT WINAPI createDevice(Api *self, UINT adapter, D3DDEVTYPE type, HWND hwnd, DWORD flags,
                            D3DPRESENT_PARAMETERS *pp, Device **out) {
    HRESULT hr = factory.original.CreateDevice(self, adapter, type, hwnd, flags, pp, out);
    if (SUCCEEDED(hr) && device.prepare(*out)) {
        focus = hwnd;
        device.active.Release = releaseDevice;
        device.active.Reset = resetDevice;
        device.active.BeginScene = begin;
        device.active.Present = display;
        device.active.CreateVertexBuffer = buffer;
        device.active.DrawPrimitive = primitive;
        device.active.DrawIndexedPrimitive = indexed;
        device.publish();
        created(pp->hDeviceWindow ? pp->hDeviceWindow : hwnd);
    }
    return hr;
}
} // namespace

void attach(Api *api) {
    if (factory.prepare(api)) {
        factory.active.Release = releaseApi;
        factory.active.CreateDevice = createDevice;
        factory.publish();
    }
}
} // namespace xp5
