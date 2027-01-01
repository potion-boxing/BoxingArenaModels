// Optional XP5 host. Internal replay draws always use the original device.
#define SKYLINE_NATIVE
#include "Plugin.cpp"
#include <atomic>
#include <new>

namespace {
HMODULE systemD3D() {
    static auto module = []() -> HMODULE {
        wchar_t dir[MAX_PATH];
        UINT n = GetSystemDirectoryW(dir, MAX_PATH);
        if (!n || n >= MAX_PATH)
            return nullptr;
        return LoadLibraryW((std::wstring(dir) + L"\\d3d9.dll").c_str());
    }();
    return module;
}
template<class T> T resolve(const char *name) {
    auto module = systemD3D();
    return module ? reinterpret_cast<T>(GetProcAddress(module, name)) : nullptr;
}

template<class Derived, class Interface, const IID &id>
struct Wrapper : Interface {
    Interface *const real;
    std::atomic<ULONG> refs{1};
    explicit Wrapper(Interface *object) : real(object) {}
    ~Wrapper() { real->Release(); }
    HRESULT WINAPI QueryInterface(REFIID iid, void **out) noexcept override {
        if (!out)
            return E_POINTER;
        *out = nullptr;
        if (iid != IID_IUnknown && iid != id)
            return E_NOINTERFACE;
        *out = static_cast<Interface *>(this);
        AddRef();
        return S_OK;
    }
    ULONG WINAPI AddRef() noexcept override { return ++refs; }
    ULONG WINAPI Release() noexcept override {
        ULONG left = --refs;
        if (!left)
            delete static_cast<Derived *>(this);
        return left;
    }
};

// The two isolation builds retain the same DLL name and exports as Live.
#if defined(SKYLINE_SYSTEM_TEST)
constexpr const char *mode = "system";
#elif defined(SKYLINE_WRAPPER_TEST)
constexpr const char *mode = "wrapper";
#else
constexpr const char *mode = "live";
#endif

void startLog() {
    SYSTEMTIME t{};
    GetLocalTime(&t);
    char line[128];
    std::snprintf(line, sizeof(line), "XP5 %04u-%02u-%02u %02u:%02u:%02u pid=%lu mode=%s",
                  t.wYear, t.wMonth, t.wDay, t.wHour, t.wMinute, t.wSecond, GetCurrentProcessId(), mode);
    info(line);
}

struct GameDevice final : Wrapper<GameDevice, IDirect3DDevice9, IID_IDirect3DDevice9> {
    IDirect3D9 *parent;
    HWND focus, window;
    effect_runtime input;
    bool reportedHelper = false;

    bool firstScene = true, firstDraw = true, firstPresent = true;

    void checkHelper() {
        if (!reportedHelper) {
            if (auto helper = GetModuleHandleW(L"d3dx9_32.dll")) {
                wchar_t path[MAX_PATH];
                DWORD n = GetModuleFileNameW(helper, path, MAX_PATH);
                bool local = n && n < MAX_PATH && !_wcsicmp(path, sibling(L"d3dx9_32.dll").c_str());
                info(local ? "D3DX9_32 loaded from game directory" : "D3DX9_32 loaded elsewhere");
                reportedHelper = true;
            }
        }
    }
    GameDevice(IDirect3DDevice9 *device, IDirect3D9 *api, HWND hwnd, HWND target)
        : Wrapper(device), parent(api), focus(hwnd), window(target ? target : hwnd) {
        parent->AddRef();
        info("Native DX9 device ready");
        checkHelper();
    }
    ~GameDevice() {
        info("Device released");
        if (owner == real)
            reset();
        parent->Release();
    }
    HRESULT WINAPI GetDirect3D(IDirect3D9 **out) noexcept override {
        if (!out)
            return D3DERR_INVALIDCALL;
        parent->AddRef();
        *out = parent;
        return S_OK;
    }
    HRESULT WINAPI Reset(D3DPRESENT_PARAMETERS *pp) noexcept override {
        if (owner == real)
            reset();
        HRESULT hr = real->Reset(pp);
        if (SUCCEEDED(hr)) {
            window = pp->hDeviceWindow ? pp->hDeviceWindow : focus;
            input = {};
        }
        return hr;
    }
    HRESULT WINAPI BeginScene() noexcept override {
        if (firstScene) {
            firstScene = false;
            checkHelper();
            info("First BeginScene");
        }
        return real->BeginScene();
    }
    HRESULT WINAPI Present(const RECT *src, const RECT *dst, HWND target,
                           const RGNDATA *dirty) noexcept override {
        checkHelper();
        if (firstPresent)
            info("First Present entered");
#ifndef SKYLINE_WRAPPER_TEST
        if (owner == real) {
            input.poll(target ? target : window, real);
            end(&input);
        }
#endif
        HRESULT hr = real->Present(src, dst, target, dirty);
        if (firstPresent) {
            firstPresent = false;
            info(SUCCEEDED(hr) ? "First Present OK" : "First Present failed");
        }
        return hr;
    }
    HRESULT WINAPI CreateVertexBuffer(UINT length, DWORD usage, DWORD fvf, D3DPOOL pool,
                                      IDirect3DVertexBuffer9 **out, HANDLE *shared) noexcept override {
#ifndef SKYLINE_WRAPPER_TEST
        // MeshProbe reads the first vertex. Preserve raw COM buffers for D3DX.
        if ((usage & D3DUSAGE_WRITEONLY) && !shared) {
            HRESULT hr = real->CreateVertexBuffer(length, usage & ~D3DUSAGE_WRITEONLY,
                                                   fvf, pool, out, shared);
            if (SUCCEEDED(hr))
                return hr;
        }
#endif
        return real->CreateVertexBuffer(length, usage, fvf, pool, out, shared);
    }
    bool replace(D3DPRIMITIVETYPE type, UINT count, UINT first, int base, bool indexed) {
        if (firstDraw) {
            firstDraw = false;
            checkHelper();
            info("First draw entered");
        }
#ifdef SKYLINE_WRAPPER_TEST
        return false;
#else
        if (!owner)
            owner = real;
        if (owner != real || !count || count > UINT_MAX / 3)
            return false;
        return process(real, {unsigned(type), type == D3DPT_TRIANGLELIST ? count * 3 : count + 2,
                              first, base, indexed});
#endif
    }
    HRESULT WINAPI DrawPrimitive(D3DPRIMITIVETYPE type, UINT start, UINT count) noexcept override {
        if (replace(type, count, start, 0, false))
            return D3D_OK;
        return real->DrawPrimitive(type, start, count);
    }
    HRESULT WINAPI DrawIndexedPrimitive(D3DPRIMITIVETYPE type, INT base, UINT min, UINT vertices,
                                        UINT first, UINT count) noexcept override {
        if (replace(type, count, first, base, true))
            return D3D_OK;
        return real->DrawIndexedPrimitive(type, base, min, vertices, first, count);
    }
#include "IDirect3DDevice9.inc"
};

struct GameApi final : Wrapper<GameApi, IDirect3D9, IID_IDirect3D9> {
    using Wrapper::Wrapper;
    HRESULT WINAPI CreateDevice(UINT adapter, D3DDEVTYPE type, HWND hwnd, DWORD flags,
                                D3DPRESENT_PARAMETERS *pp, IDirect3DDevice9 **out) noexcept override {
        HRESULT hr = real->CreateDevice(adapter, type, hwnd, flags, pp, out);
        if (SUCCEEDED(hr)) {
            auto *device = new (std::nothrow) GameDevice(*out, this, hwnd, pp->hDeviceWindow);
            if (device)
                *out = device;
        }
        return hr;
    }
#include "IDirect3D9.inc"
};
}

#define EXPORT extern "C"
EXPORT IDirect3D9 *WINAPI Direct3DCreate9(UINT version) {
    static auto create = resolve<decltype(&Direct3DCreate9)>("Direct3DCreate9");
    auto *api = create ? create(version) : nullptr;
    wchar_t path[32768];
    DWORD n = GetModuleFileNameW(nullptr, path, 32768);
    if (!api || !n || n >= 32768 || _wcsicmp(path, sibling(L"ObsDX9.exe").c_str()))
        return api;
    startLog();
#ifdef SKYLINE_SYSTEM_TEST
    return api;
#else
    auto *wrapped = new (std::nothrow) GameApi(api);
    return wrapped ? wrapped : api;
#endif
}

// D3DX helpers can also import the performance marker API.
#define FORWARD(ret, name, signature, args) \
    EXPORT ret WINAPI name signature { \
        static auto fn = resolve<decltype(&name)>(#name); \
        return fn args; \
    }
FORWARD(int, D3DPERF_BeginEvent, (D3DCOLOR c, const WCHAR *s), (c, s))
FORWARD(int, D3DPERF_EndEvent, (), ())
FORWARD(DWORD, D3DPERF_GetStatus, (), ())
FORWARD(BOOL, D3DPERF_QueryRepeatFrame, (), ())
FORWARD(void, D3DPERF_SetMarker, (D3DCOLOR c, const WCHAR *s), (c, s))
FORWARD(void, D3DPERF_SetOptions, (DWORD flags), (flags))
FORWARD(void, D3DPERF_SetRegion, (D3DCOLOR c, const WCHAR *s), (c, s))
EXPORT HRESULT WINAPI Direct3DCreate9Ex(UINT version, IDirect3D9Ex **out) {
    static auto create = resolve<decltype(&Direct3DCreate9Ex)>("Direct3DCreate9Ex");
    return create ? create(version, out) : D3DERR_NOTAVAILABLE;
}
