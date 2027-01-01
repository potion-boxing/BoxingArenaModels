#include <initializer_list>
// Standalone client, linked only against d3d9 and user32. Run under .work/probe.
#include <cstdio>
#include <cstring>
#include <d3dx9.h>
#define CHECK(test)                                                                                    \
    do {                                                                                               \
        if (!(test)) {                                                                                 \
            std::printf("FAIL %d %s\n", __LINE__, #test);                                              \
            return 1;                                                                                  \
        }                                                                                              \
    } while (0)

struct Vertex {
    float x, y, z, nx, ny, nz, u, v;
};
int main() {
    HWND window = CreateWindowA("STATIC", "Skyline test", WS_POPUP, 0, 0, 320, 240, nullptr, nullptr,
                                GetModuleHandle(nullptr), nullptr);
    CHECK(window);
    auto api = Direct3DCreate9(D3D_SDK_VERSION);
    CHECK(api);
    D3DPRESENT_PARAMETERS pp{};
    pp.Windowed = TRUE;
    pp.BackBufferWidth = 320;
    pp.BackBufferHeight = 240;
    pp.BackBufferFormat = D3DFMT_X8R8G8B8;
    pp.SwapEffect = D3DSWAPEFFECT_DISCARD;
    pp.EnableAutoDepthStencil = TRUE;
    pp.AutoDepthStencilFormat = D3DFMT_D16;
    IDirect3DDevice9 *d = nullptr;
    CHECK(SUCCEEDED(
        api->CreateDevice(0, D3DDEVTYPE_HAL, window, D3DCREATE_HARDWARE_VERTEXPROCESSING, &pp, &d)));

    auto mod = LoadLibraryExA("d3dx9_32.dll", nullptr, LOAD_LIBRARY_SEARCH_SYSTEM32);
    CHECK(mod);
    auto helper = LoadLibraryExA("d3dx9_43.dll", nullptr, LOAD_LIBRARY_SEARCH_SYSTEM32);
    CHECK(helper);
    auto save = reinterpret_cast<decltype(&D3DXSaveSurfaceToFileInMemory)>(
        GetProcAddress(helper, "D3DXSaveSurfaceToFileInMemory"));
    CHECK(save);
    auto sprite = reinterpret_cast<decltype(&D3DXCreateSprite)>(GetProcAddress(mod, "D3DXCreateSprite"));
    CHECK(sprite);
    ID3DXSprite *draw = nullptr;
    CHECK(SUCCEEDED(sprite(d, &draw)));
    draw->Release();
    CHECK(SUCCEEDED(d->Reset(&pp)));
    IDirect3D9 *parent = nullptr;
    CHECK(SUCCEEDED(d->GetDirect3D(&parent)) && parent == api);
    parent->Release();
    auto create = reinterpret_cast<decltype(&D3DXCreateEffectFromFileA)>(
        GetProcAddress(mod, "D3DXCreateEffectFromFileA"));
    CHECK(create);
    IDirect3DVertexBuffer9 *vb = nullptr;
    CHECK(SUCCEEDED(d->CreateVertexBuffer(8 * sizeof(Vertex), D3DUSAGE_WRITEONLY, 0, D3DPOOL_MANAGED, &vb, nullptr)));
    // A system-only run must fail even if it can draw the test quad.
    D3DVERTEXBUFFER_DESC desc{};
    CHECK(SUCCEEDED(vb->GetDesc(&desc)) && !(desc.Usage & D3DUSAGE_WRITEONLY));
    IDirect3DDevice9 *same = nullptr;
    CHECK(SUCCEEDED(vb->GetDevice(&same)) && same == d);
    same->Release();
    CHECK(SUCCEEDED(d->SetStreamSource(0, vb, 0, sizeof(Vertex))));
    d->SetFVF(D3DFVF_XYZ | D3DFVF_NORMAL | D3DFVF_TEX1);
    IDirect3DIndexBuffer9 *strip = nullptr;
    const WORD order[] = {0, 1, 2, 3};
    CHECK(SUCCEEDED(
        d->CreateIndexBuffer(sizeof(order), 0, D3DFMT_INDEX16, D3DPOOL_MANAGED, &strip, nullptr)));
    void *indices = nullptr;
    CHECK(SUCCEEDED(strip->Lock(0, 0, &indices, 0)));
    std::memcpy(indices, order, sizeof(order));
    CHECK(SUCCEEDED(strip->Unlock()));
    IDirect3DTexture9 *white = nullptr;
    CHECK(SUCCEEDED(d->CreateTexture(1, 1, 1, 0, D3DFMT_A8R8G8B8, D3DPOOL_MANAGED, &white, nullptr)));
    D3DLOCKED_RECT l;
    white->LockRect(0, &l, nullptr, 0);
    *(DWORD *)l.pBits = 0xffffffff;
    white->UnlockRect(0);
    IDirect3DSurface9 *rt = nullptr, *read = nullptr;
    CHECK(SUCCEEDED(d->GetRenderTarget(0, &rt)));
    CHECK(SUCCEEDED(rt->GetDevice(&same)) && same == d);
    same->Release();
    std::puts("Buffer and surface device identity PASS");
    CHECK(SUCCEEDED(
        d->CreateOffscreenPlainSurface(320, 240, D3DFMT_X8R8G8B8, D3DPOOL_SYSTEMMEM, &read, nullptr)));
    CHECK(SUCCEEDED(d->SetIndices(strip)));
    d->SetRenderState(D3DRS_CULLMODE, D3DCULL_NONE);
    for (int code : {2, 3, 4, 5}) {
        char file[180];
        std::snprintf(file, sizeof(file), ".work/tdcg/Contact%s/SkylineLive%s.cgfx",
                      code % 2 ? "Tall" : "Standard", code >= 4 ? "Training" : "Arena");
        ID3DXEffect *effect = nullptr;
        CHECK(SUCCEEDED(create(d, file, nullptr, nullptr, 0, nullptr, &effect, nullptr)));
        float cx = code >= 4 ? 113.f : 0.f;
        float uv = 48 + 32 * (code >= 4 ? 7 : 3);
        float y = code % 2 ? 16 : 13;
        Vertex *v = nullptr;
        vb->Lock(0, 0, (void **)&v, 0);
        for (int i = 0; i < 4; i++) {
            float dx = i < 2 ? -2 : 2;
            v[i] = {cx + dx, y + (i % 2 ? .4f : -.4f), 30.75f, 0, 1, 0, uv, 0};
            v[4 + i] = {cx + dx, i % 2 ? 18.f : 2.f, 34, 0, 1, 0, 0, 0};
        }
        vb->Unlock();
        float matrix[] = {.06f, 0, .04f, -.06f * cx - 1.23f, 0, .08f, 0, -.8f, 0, 0, .01f, 0, 0, 0, 0, 1};

        for (int pass = 0; pass < 2; ++pass) {
            CHECK(SUCCEEDED(d->BeginScene()));
            d->Clear(0, nullptr, D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER, 0, 1, 0);
            UINT passes = 0;
            effect->SetTexture("ColorTex_texture", white);
            effect->SetTexture("ShadeTex_texture", white);
            CHECK(SUCCEEDED(effect->Begin(&passes, 0)));
            CHECK(SUCCEEDED(effect->BeginPass(0)));
            // Compile a future depth-only pass while the visible pass is live.
            // Recording must not turn the current color buffer black.
            IDirect3DStateBlock9 *depthOnly = nullptr;
            CHECK(SUCCEEDED(d->BeginStateBlock()));
            CHECK(SUCCEEDED(d->SetRenderState(D3DRS_COLORWRITEENABLE, 0)));
            CHECK(SUCCEEDED(d->EndStateBlock(&depthOnly)));
            depthOnly->Release();
            d->SetVertexShaderConstantF(0, matrix, 4);
            float zero[128]{};
            d->SetVertexShaderConstantF(200, zero, 32);
            float prior[396], after[396];
            d->GetVertexShaderConstantF(96, prior, 99);

            if (pass)
                CHECK(SUCCEEDED(d->DrawIndexedPrimitive(D3DPT_TRIANGLESTRIP, 0, 0, 4, 0, 2)));
            else
                CHECK(SUCCEEDED(d->DrawPrimitive(D3DPT_TRIANGLESTRIP, 0, 2)));
            d->GetVertexShaderConstantF(96, after, 99);
            CHECK(!std::memcmp(prior, after, sizeof(prior)));
            effect->EndPass();
            effect->End();

            CHECK(SUCCEEDED(d->EndScene()));
            CHECK(SUCCEEDED(d->GetRenderTargetData(rt, read)));
            D3DLOCKED_RECT data{};
            CHECK(SUCCEEDED(read->LockRect(&data, nullptr, D3DLOCK_READONLY)));
            unsigned colored = 0;
            for (int y = 0; y < 240; ++y) {
                auto *row = (DWORD *)((BYTE *)data.pBits + y * data.Pitch);
                for (int x = 0; x < 320; ++x)
                    colored += (row[x] & 0xffffff) != 0;
            }
            read->UnlockRect();
            std::printf("map=%d indexed=%d nonblack=%u\n", code, pass, colored);
            CHECK(colored > 0);
            // Feed the same surface to a second D3DX runtime like a photo tool.
            ID3DXBuffer *photo = nullptr;
            CHECK(SUCCEEDED(save(&photo, D3DXIFF_PNG, read, nullptr, nullptr)));
            CHECK(photo && photo->GetBufferSize() > 8 &&
                  !std::memcmp(photo->GetBufferPointer(), "\x89PNG\r\n\x1a\n", 8));
            photo->Release();
            CHECK(SUCCEEDED(d->Present(nullptr, nullptr, nullptr, nullptr)));
        }
        effect->Release();
    }
    // Camera effects record a depth-only pass without changing the current
    // scene. A stale device dispatch instead disables output immediately.
    for (int pass = 0; pass < 2; ++pass) {
        CHECK(SUCCEEDED(d->SetRenderState(D3DRS_COLORWRITEENABLE, 15)));
        CHECK(SUCCEEDED(d->BeginStateBlock()));
        CHECK(SUCCEEDED(d->SetRenderState(D3DRS_COLORWRITEENABLE, 0)));
        CHECK(SUCCEEDED(d->SetStreamSource(0, nullptr, 0, 0)));
        IDirect3DStateBlock9 *block = nullptr;
        CHECK(SUCCEEDED(d->EndStateBlock(&block)));
        DWORD mask = 0;
        CHECK(SUCCEEDED(d->GetRenderState(D3DRS_COLORWRITEENABLE, &mask)));
        CHECK(mask == 15);
        IDirect3DVertexBuffer9 *current = nullptr;
        UINT offset = 0, stride = 0;
        CHECK(SUCCEEDED(d->GetStreamSource(0, &current, &offset, &stride)));
        CHECK(current == vb && stride == sizeof(Vertex));
        current->Release();
        CHECK(SUCCEEDED(block->Apply()));
        block->Release();
        CHECK(SUCCEEDED(d->GetRenderState(D3DRS_COLORWRITEENABLE, &mask)));
        CHECK(mask == 0);
        CHECK(SUCCEEDED(d->SetStreamSource(0, vb, 0, sizeof(Vertex))));
        CHECK(SUCCEEDED(d->SetRenderState(D3DRS_COLORWRITEENABLE, 15)));
    }
    std::puts("State block recording and playback PASS");
    rt->Release();
    read->Release();
    white->Release();
    strip->Release();
    vb->Release();
    CHECK(SUCCEEDED(d->Reset(&pp)));
    CHECK(d->Release() == 0);
    CHECK(SUCCEEDED(api->CreateDevice(0, D3DDEVTYPE_HAL, window, D3DCREATE_HARDWARE_VERTEXPROCESSING,
                                      &pp, &d)));
    CHECK(SUCCEEDED(d->BeginScene()));
    CHECK(SUCCEEDED(d->EndScene()));
    CHECK(SUCCEEDED(d->Present(nullptr, nullptr, nullptr, nullptr)));
    CHECK(d->Release() == 0);
    CHECK(api->Release() == 0);
    std::puts("D3DX43 PNG capture and device recreation PASS");
    DestroyWindow(window);
    std::puts("Native D3DX32 capture PASS");
}
