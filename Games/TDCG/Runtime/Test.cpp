#define SKYLINE_TEST
#include "Plugin.cpp"
#include <d3dx9.h>
#include <cassert>
#include <cstdlib>
#include <string>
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
int main(int argc, char **argv) {
    const bool d24 = argc == 2 && std::string_view(argv[1]) == "--d24s8";
    CHECK(argc == 1 || d24);
    using namespace skyline;
    {
        struct Keys {
            int key = 0;
            bool is_key_down(int k) { return k == VK_CONTROL || k == VK_SHIFT || k == key; }
            bool is_key_pressed(int k) { return k == key; }
            bool is_mouse_button_pressed(int) { return false; }
            bool is_mouse_button_down(int) { return false; }
            void get_mouse_cursor_position(uint32_t *, uint32_t *) {}
        } input;
        std::unordered_map<std::string, std::string> config;
        auto access = [&](bool save, const char *section, const char *key, char *text, size_t length) {
            auto id = std::string(section) + "/" + key;
            if (save) { config[id] = text; return true; }
            if (!config.count(id) || config[id].size() >= length) return false;
            std::snprintf(text, length, "%s", config[id].c_str());
            return true;
        };
        std::string status;
        for (int code : {2,3,4,5}) {
            auto &pose = studio.select(code);
            auto press = [&](int key) {
                input.key = key;
                studioControls(&input, code, .016f, access, [&](const char *s) { status = s; });
            };
            press('H');
            CHECK(!pose.holding);
            press('1');
            pose.handles[95].push = 1.25f;
            press(VK_F5);
            frame.solver.begin(code);
            frame.solver.sample({34.f, (code & 1) ? 4.f*1.6f/1.3f : 4.f, 7.f});
            if (code >= 4) frame.solver.sample({147.f, (code & 1) ? 4.f*1.6f/1.3f : 4.f, -5.f});
            frame.solver.advance(.033f);
            const auto expected = frame.solver;
            CHECK(expected.motion[0].push > 2 && (code < 4 || expected.motion[16].push > 2));
            press('2');
            press(VK_F5);
            CHECK(!pose.holding);
            press('H');
            CHECK(pose.holding);
            for (int i=0; i<60; ++i) { frame.solver.begin(code); frame.solver.advance(.016f); }
            CHECK(frame.solver.motion[0].push == 0 && pose.held[0].push == expected.motion[0].push);
            press('3');
            press(VK_F5);
            press('H');
            CHECK(!pose.holding);
            for (int slot : {'2','3'}) {
                press('0');
                press(slot);
                press('O');
                CHECK(pose.holding && !std::memcmp(pose.held.data(), expected.motion, sizeof(expected.motion)) &&
                      pose.handles[95].push == 1.25f);
                press(VK_BACK);
                CHECK(!pose.holding && pose.handles[95].push == 0);
                press('Z');
                CHECK(pose.holding && pose.held[0].push == expected.motion[0].push);
            }
            config["Skyline Studio " + std::to_string(code) + " slot 3/Control1"] = "0 0 0 0 99";
            press('O');
            CHECK(status == "Skyline: missing or invalid pose" && pose.holding);
            press('1');
            press('O');
            CHECK(!pose.holding && pose.handles[95].push == 1.25f);
        }
        studio = {};
        frame.solver = {};
        puts("Hold, live and held snapshots, both rings, legacy and corrupt slots, clear/undo PASS");
    }
#ifdef SKYLINE_NATIVE
    {
        effect_runtime input;
        Rig rig;
        rig.dim = 3;
        rig.handles[95].push = 1.25f;
        for (bool save : {true, false}) {
            CHECK(rig.transfer(save, [&](const char *key, char *text, size_t size) {
                return input.transfer(save, "Native regression", key, text, size);
            }));
            if (save)
                rig = {};
        }
        CHECK(rig.dim == 3 && rig.handles[95].push == 1.25f);
        for (int code : {2,3,4,5}) {
            auto &pose = studio.select(code);
            pose = {};
            auto press = [&](int key) {
                input.down.fill(false);
                input.down[VK_SHIFT] = input.down[VK_CONTROL] = input.down[key] = true;
                controls(&input, code, .016f);
            };
            press('3');
            pose.handles[95].push = 1.25f;
            frame.solver.begin(code);
            frame.solver.sample({34.f, (code & 1) ? 4.f*1.6f/1.3f : 4.f, 7.f});
            frame.solver.advance(.033f);
            auto expected = frame.solver.motion[0];
            CHECK(expected.push > 2);
            press(VK_F5);
            CHECK(!pose.holding);
            press('H');
            CHECK(pose.holding);
            for (int i=0; i<60; ++i) { frame.solver.begin(code); frame.solver.advance(.016f); }
            CHECK(frame.solver.motion[0].push == 0 && pose.held[0].push == expected.push);
            press('H');
            CHECK(!pose.holding);
            press('0');
            press('O');
            CHECK(pose.holding && pose.held[0].s == expected.s && pose.held[0].push == expected.push &&
                  pose.handles[95].push == 1.25f);
            press(VK_BACK);
            CHECK(!pose.holding && pose.handles[95].push == 0);
            press('Z');
            CHECK(pose.holding && pose.held[0].push == expected.push);
        }
        studio = {};
        frame.solver = {};
        puts("Native hold/release, F5 snapshot, slot 3 reload, clear and undo PASS");
    }
#endif
    for (int code : {2, 3, 4, 5})
        for (int r = 0; r < (code >= 4 ? 2 : 1); r++)
            for (int s = 0; s < 4; s++)
                for (int t = 0; t < 4; t++) {
                    Solver test;
                    test.begin(code);
                    float h = (4 + 3 * t) * (code % 2 ? 1.6f / 1.3f : 1.f);
                    float d = s == 0 || s == 3 ? 34.f : -34.f;
                    test.sample({113 * r + (s % 2 ? 0.f : d), h, s % 2 ? d : 0.f});
                    CHECK(test.advance(.033f) == 1);
                    CHECK(test.motion[r * 16 + s * 4 + t].push > 2.f);
                    for (int i = 0; i < 60; i++) {
                        test.begin(code);
                        test.advance(.016f);
                    }
                    CHECK(test.motion[r * 16 + s * 4 + t].push == 0);
                }
    puts("96 independent contacts and release OK");
    // Orthographic mouse pick on every ring, scene and side.
    for (int code : {2, 3, 4, 5})
        for (int ring = 0; ring < (code >= 4 ? 2 : 1); ring++)
            for (int side = 0; side < 4; side++)
                for (int tier = 0; tier < 4; tier++) {
                    Studio tools;
                    Frame f;
                    f.code = code;
                    f.viewport = {0, 0, 800, 600, 0, 1};
                    float x = ring * 113.f, y = (4 + 3 * tier) * (code % 2 ? 1.6f / 1.3f : 1.f);
                    f.rows[side % 2 ? 0 : 2] = .025f;
                    f.rows[3] = side % 2 ? -x * .025f : 0;
                    f.rows[5] = .05f;
                    f.rows[7] = -y * .05f;
                    f.rows[15] = 1;
                    f.rows[side % 2 ? 10 : 8] = side == 0 || side == 3 ? -.01f : .01f;
                    f.rows[11] = .5f - f.rows[8] * x;
                    CHECK(tools.pick(f, 400, 300));
                    CHECK(tools.active == ring * 16 + side * 4 + tier);
                    tools.drag(520, 180);
                    auto &rig = tools.select(code);
                    CHECK(rig.handles[tools.active].z == 1.4f);
                    tools.freeMode = true;
                    tools.drag(520, 180);
                    CHECK(rig.handles[tools.active].z == 8);
                    rig.scale = 1.2f;
                    rig.spot = 2;
                    rig.light = 4;
                    std::unordered_map<std::string, std::string> cfg;
                    CHECK(rig.transfer(true, [&](const char *k, char *v, size_t) {
                        cfg[k] = v;
                        return true;
                    }));
                    tools.undo();
                    CHECK(!rig.changed());
                    auto read = [&](const char *k, char *v, size_t n) {
                        std::snprintf(v, n, "%s", cfg[k].c_str());
                        return true;
                    };
                    CHECK(rig.transfer(false, read) && rig.scale == 1.2f && rig.light == 4 &&
                          rig.spot == 2);
                    cfg["Control96"] = "nan 4 5";
                    CHECK(!rig.transfer(false, read) && rig.scale == 1.2f);
                }
    puts("96 picks, drag, free, undo, round trip and malformed pose rejection OK");
    Rig stages;
    std::unordered_map<std::string, std::string> settings;
    auto loadStage = [&](const char *k, char *v, size_t n) {
        std::snprintf(v, n, "%s", settings[k].c_str());
        return true;
    };
    for (int i = 0; i <= 8; ++i) {
        CHECK(stages.dim == i % 4 && stages.changed() == (i % 4 != 0));
        CHECK(stages.transfer(true, [&](const char *k, char *v, size_t) {
            settings[k] = v;
            return true;
        }));
        Rig loaded;
        CHECK(loaded.transfer(false, loadStage) && loaded.dim == stages.dim);
        stages.cycleDimmer();
    }
    settings["Control0"] = "1 1 0 0 16 0.7 0 1";
    CHECK(stages.transfer(false, loadStage) && stages.dim == 3);
    settings["Control0"] = "2 1 0 0 16 0.7 0 4";
    CHECK(!stages.transfer(false, loadStage) && stages.dim == 3);
    settings["Control0"] = "1 1 0 0 16 0.7 0 0";
    CHECK(stages.transfer(false, loadStage) && stages.dim == 0);
    puts("Dimmer cycle, preset round trips and legacy migration OK");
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
    pp.AutoDepthStencilFormat = d24 ? D3DFMT_D24S8 : D3DFMT_D16;
    Device *d = nullptr;
    CHECK(SUCCEEDED(
        api->CreateDevice(0, D3DDEVTYPE_HAL, window, D3DCREATE_HARDWARE_VERTEXPROCESSING, &pp, &d)));
    auto dll = LoadLibraryExA("d3dx9_43.dll", nullptr, LOAD_LIBRARY_SEARCH_SYSTEM32);
    CHECK(dll);
    auto create = reinterpret_cast<decltype(&D3DXCreateEffectFromFileA)>(
        GetProcAddress(dll, "D3DXCreateEffectFromFileA"));
    auto compile =
        reinterpret_cast<decltype(&D3DXCompileShader)>(GetProcAddress(dll, "D3DXCompileShader"));
    CHECK(create && compile);
    // The D16 fallback is not exposed by every driver. Include a padded row and failed unlock.
    struct PaddedDepth {
        WORD pixels[2][4] = {{0, 32767, 65535, 7}, {65535, 0, 16384, 7}};
        int pitch = 8, unlocks = 0;
        HRESULT result = S_OK;
        HRESULT LockRect(D3DLOCKED_RECT *out, const RECT *, DWORD) {
            *out = {pitch, pixels};
            return S_OK;
        }
        HRESULT UnlockRect() {
            ++unlocks;
            return result;
        }
    } padded;
    DepthSamples<3, 1> fallback;
    CHECK(fallback.read(&padded, false));
    CHECK(fallback.end() - fallback.begin() == 2);
    CHECK(fallback.begin()[0].x == 1 && fallback.begin()[1].x == 2);
    CHECK(std::abs(fallback.begin()[1].z - .25f) < .00002f);
    padded.result = E_FAIL;
    CHECK(!fallback.read(&padded, false) && fallback.begin() == fallback.end());
    padded.result = S_OK;
    padded.pitch = 4;
    CHECK(!fallback.read(&padded, false) && padded.unlocks == 3);
    puts("D16 padded rows and failed readback OK");
    // Begin with a successful actor, then fail on the next actor's far pass.
    struct Fault {
        int failure, half = 0, submitted = 0;
        HRESULT SetViewport(const D3DVIEWPORT9 *v) {
            half = v->Y != 0;
            return half && failure == 1 ? E_FAIL : S_OK;
        }
        HRESULT Clear(DWORD, const D3DRECT *, DWORD, D3DCOLOR, float, DWORD) { return S_OK; }
        HRESULT SetRenderState(D3DRENDERSTATETYPE, DWORD) { return failure == 2 ? E_FAIL : S_OK; }
        bool submit(Fault *device, UINT) const {
            ++device->submitted;
            return !(half && failure == 3);
        }
    };
    for (int failure : {1, 2, 3}) {
        Frame test;
        CHECK(test.allocate(d));
        test.code = 2;
        test.rows[0] = test.rows[5] = test.rows[10] = test.rows[15] = 1;
        Fault mock{0};
        test.replayPair(&mock, mock, 4);
        CHECK(test.draws == 1 && mock.submitted == 2);
        mock.failure = failure;
        test.replayPair(&mock, mock, 4);
        CHECK(mock.submitted == (failure == 3 ? 4 : 3));
        mock.failure = 0;
        test.replayPair(&mock, mock, 4);
        CHECK(test.draws == 1 && !test.finish(.05f) && !test.tracked && test.contacts == 0);
        test.replayPair(&mock, mock, 4);
        CHECK(test.draws == 1 && test.capture == Frame::Capture::Complete);
    }
    puts("Far viewport, ZFUNC and submission failure recovery OK");
    // Force both lockable formats even on devices that prefer floating-point depth.
    for (auto format : {D3DFMT_D16_LOCKABLE, D3DFMT_D32F_LOCKABLE}) {
        Ref<IDirect3DSurface9> surface;
        if (FAILED(d->CreateDepthStencilSurface(3, 4, format, D3DMULTISAMPLE_NONE, 0, FALSE, &surface.p,
                                                nullptr))) {
            printf("SKIP unsupported depth format %d\n", int(format));
            continue;
        }
        DepthSamples<3, 2> samples;
        const bool precise = format == D3DFMT_D32F_LOCKABLE;
        for (int pass = 0; pass < 2; ++pass) {
            D3DLOCKED_RECT data{};
            CHECK(SUCCEEDED(surface.p->LockRect(&data, nullptr, 0)));
            for (int y = 0; y < 4; ++y) {
                auto *row = static_cast<BYTE *>(data.pBits) + y * data.Pitch;
                for (int x = 0; x < 3; ++x) {
                    const int z = (!pass && x == 1 && y % 2) ? 1 : (y < 2 ? 2 : 0);
                    if (precise)
                        reinterpret_cast<float *>(row)[x] = z * .5f;
                    else
                        reinterpret_cast<WORD *>(row)[x] = WORD(z * 65535 / 2);
                }
            }
            CHECK(SUCCEEDED(surface.p->UnlockRect()));
            CHECK(samples.read(surface.p, precise));
            int count = 0;
            for (const auto &pixel : samples) {
                CHECK(pixel.x == 1 && pixel.y == 1 && std::abs(pixel.z - .5f) < .00002f);
                ++count;
            }
            CHECK(count == (pass ? 0 : 2));
        }
        printf("Depth format %d OK\n", int(format));
    }
    const char *body =
        "float4 LocalBone[4]:register(c0);float4 main(float3 p:POSITION):POSITION{return "
        "float4(dot(float4(p,1),LocalBone[0]),dot(float4(p,1),LocalBone[1]),dot(float4(p,1),LocalBone["
        "2]),dot(float4(p,1),LocalBone[3]));}";
    ID3DXBuffer *shader = nullptr;
    CHECK(SUCCEEDED(
        compile(body, strlen(body), nullptr, nullptr, "main", "vs_3_0", 0, &shader, nullptr, nullptr)));
    IDirect3DVertexShader9 *skinVS = nullptr;
    CHECK(SUCCEEDED(d->CreateVertexShader((DWORD *)shader->GetBufferPointer(), &skinVS)));
    CHECK(classify(skinVS) == 1);
    CHECK(SUCCEEDED(d->SetFVF(D3DFVF_XYZ | D3DFVF_NORMAL | D3DFVF_TEX5 |
                              D3DFVF_TEXCOORDSIZE4(3) | D3DFVF_TEXCOORDSIZE4(4))));
    CHECK(skin(d));
    CHECK(SUCCEEDED(d->SetFVF(D3DFVF_XYZ | D3DFVF_NORMAL | D3DFVF_TEX1)));
    CHECK(!skin(d));
    shader->Release();
    IDirect3DVertexBuffer9 *vb = nullptr;
    CHECK(SUCCEEDED(d->CreateVertexBuffer(8 * sizeof(Vertex), 0, 0, D3DPOOL_MANAGED, &vb, nullptr)));
    d->SetStreamSource(0, vb, 0, sizeof(Vertex));
    d->SetFVF(D3DFVF_XYZ | D3DFVF_NORMAL | D3DFVF_TEX1);
    Ref<IDirect3DIndexBuffer9> strip;
    const WORD order[] = {0, 1, 2, 3};
    CHECK(SUCCEEDED(
        d->CreateIndexBuffer(sizeof(order), 0, D3DFMT_INDEX16, D3DPOOL_MANAGED, &strip.p, nullptr)));
    void *indices = nullptr;
    CHECK(SUCCEEDED(strip.p->Lock(0, 0, &indices, 0)));
    std::memcpy(indices, order, sizeof(order));
    CHECK(SUCCEEDED(strip.p->Unlock()));
    IDirect3DTexture9 *white = nullptr;
    CHECK(SUCCEEDED(d->CreateTexture(1, 1, 1, 0, D3DFMT_A8R8G8B8, D3DPOOL_MANAGED, &white, nullptr)));
    D3DLOCKED_RECT l;
    white->LockRect(0, &l, nullptr, 0);
    *(DWORD *)l.pBits = 0xffffffff;
    white->UnlockRect(0);
    IDirect3DSurface9 *rt = nullptr, *read = nullptr;
    d->GetRenderTarget(0, &rt);
    CHECK(SUCCEEDED(
        d->CreateOffscreenPlainSurface(320, 240, D3DFMT_X8R8G8B8, D3DPOOL_SYSTEMMEM, &read, nullptr)));
    for (int code : {2, 3, 4, 5}) {
        reset();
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
        float matrix[] = {.06f, 0, .04f, -.06f * cx - 1.23f, 0, .08f, 0, -.8f, 0, 0, .01f, 0, 0,
                          0,    0, 1};
        float shift[6]{}, height[6]{}, brightness[6]{};
        for (int pass = 0; pass < 6; pass++) {
            auto &r = studio.select(code);
            if (pass >= 2) {
                r.handles[code >= 4 ? 31 : 15] = {0, 0, -2, 0};
                if (pass >= 3)
                    r.light = 4;
                if (pass == 4)
                    r.spot = 2;
                if (pass == 5)
                    r = {};
            }
            CHECK(SUCCEEDED(d->BeginScene()));
            d->Clear(0, nullptr, D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER, 0, 1, 0);
            UINT passes = 0;
            effect->SetTexture("ColorTex_texture", white);
            effect->SetTexture("ShadeTex_texture", white);
            CHECK(SUCCEEDED(effect->Begin(&passes, 0)));
            CHECK(SUCCEEDED(effect->BeginPass(0)));
            d->SetVertexShaderConstantF(0, matrix, 4);
            float zero[128]{}, restored[128];
            d->SetVertexShaderConstantF(200, zero, 32);
            float prior[396], after[396];
            d->GetVertexShaderConstantF(96, prior, 99);
            CHECK(process(d, {5, 4, 0, 0, false}));
            d->GetVertexShaderConstantF(96, after, 99);
            CHECK(!std::memcmp(prior, after, sizeof(prior)));
            CHECK(frame.code == code);
            d->GetVertexShaderConstantF(200, restored, 32);
            CHECK(!memcmp(zero, restored, sizeof(zero)));
            effect->EndPass();
            effect->End();
            d->SetVertexShader(skinVS);
            d->SetPixelShader(nullptr);
            d->SetVertexShaderConstantF(0, matrix, 4);
            D3DVIEWPORT9 beforeView{}, afterView{};
            DWORD beforeDepth = 0, afterDepth = 0;
            CHECK(SUCCEEDED(d->GetViewport(&beforeView)));
            CHECK(SUCCEEDED(d->GetRenderState(D3DRS_ZFUNC, &beforeDepth)));
            if (pass % 2) {
                CHECK(SUCCEEDED(d->SetIndices(strip.p)));
                CHECK(!process(d, {5, 4, 0, 4, true}));
                CHECK(SUCCEEDED(d->SetIndices(nullptr)));
            } else {
                CHECK(!process(d, {5, 4, 4, 0, false}));
            }
            CHECK(SUCCEEDED(d->GetViewport(&afterView)));
            CHECK(SUCCEEDED(d->GetRenderState(D3DRS_ZFUNC, &afterDepth)));
            CHECK(beforeDepth == afterDepth && !memcmp(&beforeView, &afterView, sizeof(beforeView)));
            CHECK(frame.draws == 1);
            d->EndScene();
            CHECK(frame.finish(.05f));
            CHECK(frame.contacts == 4);
            CHECK(SUCCEEDED(d->GetRenderTargetData(rt, read)));
            CHECK(SUCCEEDED(read->LockRect(&l, nullptr, D3DLOCK_READONLY)));
            int pixels = 0;
            for (int a = 0; a < 240; a++)
                for (int b = 0; b < 320; b++) {
                    DWORD c = ((DWORD *)((BYTE *)l.pBits + a * l.Pitch))[b];
                    if (c & 0xffffff) {
                        shift[pass] += b;
                        height[pass] += a;
                        brightness[pass] += c & 255;
                        pixels++;
                    }
                }
            read->UnlockRect();
            CHECK(pixels > 20);
            shift[pass] /= pixels;
            height[pass] /= pixels;
            brightness[pass] /= pixels;
        }
        printf("%s: 4 contacts, %.1f px shift\n", file, shift[1] - shift[0]);
        CHECK(shift[1] - shift[0] > 8);
        printf("Manual %.1f px, lights %.1f %.1f %.1f %.1f, tracking %.1f %.1f\n",
               height[2] - height[1], brightness[2], brightness[3], brightness[4], brightness[5],
               frame.target.x, frame.target.z);
        CHECK(height[2] - height[1] > 15);
        CHECK(brightness[3] < brightness[2] * .4f);
        CHECK(brightness[4] > brightness[3] + 40);
        CHECK(height[5] == height[1] && brightness[5] == brightness[1]);
        // Simulate XP5 using its own bone shader for a Live strip. The first vertex
        // matches the exporter. Degenerate connectors isolate the measured quad.
        reset();
        broadcast = code < 4;
        const auto key =
            std::find_if(std::begin(meshes), std::end(meshes), [code](const MeshKey &m) {
                return m.rope && m.mask == (1u << code) && m.count == 6622;
            });
        CHECK(key != std::end(meshes));
        Ref<IDirect3DVertexBuffer9> stock;
        CHECK(SUCCEEDED(d->CreateVertexBuffer(key->count * sizeof(Vertex), 0, 0, D3DPOOL_MANAGED,
                                              &stock.p, nullptr)));
        CHECK(SUCCEEDED(stock.p->Lock(0, 0, (void **)&v, 0)));
        auto sample = key->sample;
        v[0] = v[1] = {sample[0], sample[1], sample[2], 0, 1, 0, sample[3] + 1, sample[4]};
        for (int i = 0; i < 4; ++i)
            v[3 + i] = {cx + (i < 2 ? -2 : 2), y + (i % 2 ? .4f : -.4f), 30.75f, 0, 1, 0, uv, 0};
        v[2] = v[3];
        std::fill(v + 7, v + key->count, v[6]);
        CHECK(SUCCEEDED(stock.p->Unlock()));
        d->SetStreamSource(0, stock.p, 0, sizeof(Vertex));
        Draw stripDraw{5, key->count, 0, 0, false};
        CHECK(probe.identify(d, stripDraw) == 0);
        CHECK(SUCCEEDED(stock.p->Lock(0, 0, (void **)&v, 0)));
        v[0].u = v[1].u = sample[3];
        CHECK(SUCCEEDED(stock.p->Unlock()));
        // XP5 may bind its grayscale SkyShade ramp before the base color.
        Ref<IDirect3DTexture9> ramp, color;
        auto fill = [&](IDirect3DTexture9 **texture, int w, int h, DWORD rgba) {
            if (FAILED(d->CreateTexture(w, h, 1, 0, D3DFMT_A8R8G8B8, D3DPOOL_MANAGED, texture, nullptr)))
                return false;
            D3DLOCKED_RECT dst{};
            if (FAILED((*texture)->LockRect(0, &dst, nullptr, 0)))
                return false;
            for (int row = 0; row < h; ++row)
                std::fill_n((DWORD *)((BYTE *)dst.pBits + row * dst.Pitch), w, rgba);
            return SUCCEEDED((*texture)->UnlockRect(0));
        };
        CHECK(fill(&ramp.p, 256, 4, 0xffeeeeee));
        CHECK(fill(&color.p, 8, 8, 0xffda2814));
        float center[2]{};
        for (int pass = 0; pass < 2; ++pass) {
            CHECK(SUCCEEDED(d->BeginScene()));
            d->SetStreamSource(0, stock.p, 0, sizeof(Vertex));
            auto *slot0 = pass ? color.p : ramp.p;
            auto *slot1 = pass ? ramp.p : color.p;
            d->SetSamplerState(0, D3DSAMP_ADDRESSU, D3DTADDRESS_CLAMP);
            d->SetTexture(0, slot0);
            d->SetTexture(1, slot1);
            d->SetRenderState(D3DRS_CULLMODE, D3DCULL_NONE);
            d->SetVertexShader(skinVS);
            d->SetPixelShader(nullptr);
            d->SetVertexShaderConstantF(0, matrix, 4);
            d->Clear(0, nullptr, D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER, 0, 1, 0);
            CHECK(process(d, stripDraw) && frame.code == code && probe.bound == 1);
            DWORD address = 0;
            CHECK(SUCCEEDED(d->GetSamplerState(0, D3DSAMP_ADDRESSU, &address)) &&
                  address == D3DTADDRESS_CLAMP);
            CHECK(probe.redirected == (pass ? 0u : 1u) && !probe.missing);
            Ref<IDirect3DBaseTexture9> tex0, tex1;
            CHECK(SUCCEEDED(d->GetTexture(0, &tex0.p)) && tex0.p == slot0);
            CHECK(SUCCEEDED(d->GetTexture(1, &tex1.p)) && tex1.p == slot1);
            d->SetTexture(0, white);
            d->SetTexture(1, nullptr);
            Ref<IDirect3DVertexShader9> restoredVS;
            Ref<IDirect3DPixelShader9> restoredPS;
            CHECK(SUCCEEDED(d->GetVertexShader(&restoredVS.p)) && restoredVS.p == skinVS);
            CHECK(SUCCEEDED(d->GetPixelShader(&restoredPS.p)) && !restoredPS.p);
            float restored[16];
            d->GetVertexShaderConstantF(0, restored, 4);
            CHECK(!std::memcmp(matrix, restored, sizeof(matrix)));
            d->SetStreamSource(0, vb, 0, sizeof(Vertex));
            CHECK(!process(d, {5, 4, 4, 0, false}));
            if (broadcast) {
                CHECK(feed.hasArena && feed.actors == 1 && !feed.shown && !feed.panelAttempts);
                feed.finish();
            }
            d->EndScene();
            CHECK(frame.finish(.05f) && frame.contacts == 4);
            probe.finish(code);
            CHECK(SUCCEEDED(d->GetRenderTargetData(rt, read)));
            CHECK(SUCCEEDED(read->LockRect(&l, nullptr, D3DLOCK_READONLY)));
            int pixels = 0;
            for (int row = 0; row < 240; ++row)
                for (int col = 0; col < 320; ++col)
                    if (((DWORD *)((BYTE *)l.pBits + row * l.Pitch))[col] & 0xffffff) {
                        DWORD rgb = ((DWORD *)((BYTE *)l.pBits + row * l.Pitch))[col];
                        CHECK(((rgb >> 16) & 255) > 3 * (rgb & 255));
                        center[pass] += col;
                        ++pixels;
                    }
            read->UnlockRect();
            CHECK(pixels > 20);
            center[pass] /= pixels;
        }
        printf("Mesh fallback %d: %.1f px, feed=%d\n", code, center[1] - center[0], feed.live);
        CHECK(center[1] - center[0] > 8);
        broadcast = false;
        effect->Release();
    }
    reset();
    ID3DXEffect *wall = nullptr;
    CHECK(SUCCEEDED(create(d, ".work/tdcg/ContactStandard/SkylineLiveWeighIn.cgfx", nullptr, nullptr, 0,
                           nullptr, &wall, nullptr)));
    CHECK(SUCCEEDED(d->BeginScene()));
    UINT wallpasses = 0;
    wall->Begin(&wallpasses, 0);
    wall->BeginPass(0);
    studio.select(6).scale = 1.25f;
    CHECK(process(d, {5, 4, 0, 0, false}) && frame.code == 6 && frame.scale == 1.25f);
    wall->EndPass();
    wall->End();
    wall->Release();
    d->EndScene();
    reset();
    // Main camera sees a high screen. A low actor moves only along depth,
    // invisible to that camera but moving horizontally on the side feed.
    broadcast = true;
    enabled = false;
    ID3DXEffect *arena = nullptr;
    CHECK(SUCCEEDED(create(d, ".work/tdcg/ContactStandard/SkylineLiveArena.cgfx", nullptr, nullptr, 0,
                           nullptr, &arena, nullptr)));
    arena->SetTexture("ColorTex_texture", white);
    arena->SetTexture("ShadeTex_texture", white);
    const char *color = "float4 main():COLOR{return float4(1,0,0,1);}";
    ID3DXBuffer *bytes = nullptr;
    CHECK(SUCCEEDED(compile(color, strlen(color), nullptr, nullptr, "main", "ps_3_0", 0, &bytes,
                            nullptr, nullptr)));
    IDirect3DPixelShader9 *red = nullptr;
    CHECK(SUCCEEDED(d->CreatePixelShader((DWORD *)bytes->GetBufferPointer(), &red)));
    bytes->Release();
    float screen[] = {.02f, 0, 0, 0, 0, 1.f / 28, 0, -77.5f / 28, 0, 0, .001f, .5f, 0, 0, 0, 1};
    // Check coloured lanes and the reversible house dimmer at a point on the blue walkway.
    broadcast = false;
    enabled = true;
    float lanes[] = {.04f, 0, 0, -4, 0, .04f, 0, 0, 0, 0, .001f, .5f, 0, 0, 0, 1};
    DWORD swatches[7]{};
    auto &house = studio.select(2);
    house = {};
    for (int i = 0; i < 7; i++) {
        if (i && i <= 4)
            house.cycleDimmer();
        house.entrance = i == 5 ? 1 : 0;
        house.scale = i == 6 ? 1.5f : 1;
        Vertex *vertices = nullptr;
        CHECK(SUCCEEDED(vb->Lock(0, 0, (void **)&vertices, 0)));
        for (int j = 0; j < 4; j++)
            vertices[j] = {100.f + (j / 2 ? 2 : -2), j % 2 ? 3.f : -3.f, -100, 0, 1, 0, 0, 0};
        vb->Unlock();
        CHECK(SUCCEEDED(d->BeginScene()));
        d->Clear(0, nullptr, D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER, 0, 1, 0);
        UINT passes = 0;
        arena->Begin(&passes, 0);
        arena->BeginPass(0);
        d->SetVertexShaderConstantF(0, lanes, 4);
        CHECK(process(d, {5, 4, 0, 0, false}));
        arena->EndPass();
        arena->End();
        d->EndScene();
        CHECK(SUCCEEDED(d->GetRenderTargetData(rt, read)));
        CHECK(SUCCEEDED(read->LockRect(&l, nullptr, D3DLOCK_READONLY)));
        swatches[i] = ((DWORD *)((BYTE *)l.pBits + 120 * l.Pitch))[160] & 0xffffff;
        read->UnlockRect();
    }
    constexpr int brightness[] = {255, 128, 77, 26, 255};
    for (int i = 0; i < 5; ++i) {
        printf("House %d: %06lx\n", i, swatches[i]);
        for (int shift : {0, 8, 16})
            CHECK(std::abs(int((swatches[i] >> shift) & 255) - brightness[i]) <= 1);
    }
    CHECK((swatches[5] & 255) > 150 && !swatches[6]);
    house = {};
    reset();
    broadcast = true;
    enabled = false;
    float centers[3]{};
    for (int i = 0; i < 3; i++) {
        enabled = i == 2;
        Vertex *v = nullptr;
        CHECK(SUCCEEDED(vb->Lock(0, 0, (void **)&v, 0)));
        for (int j = 0; j < 4; j++) {
            v[j] = {-30, j % 2 ? 18.f : 0.f, j / 2 ? 24.f : -24.f, 1, 0, 0, 0, 0};
            v[j + 4] = {0, j % 2 ? 14.f : 2.f, (i ? 15.f : -15.f) + (j / 2 ? 4.f : -4.f), 1, 0, 0, 0,
                        0};
        }
        vb->Unlock();
        CHECK(SUCCEEDED(d->BeginScene()));
        d->Clear(0, nullptr, D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER, 0, 1, 0);
        UINT passes = 0;
        CHECK(SUCCEEDED(arena->Begin(&passes, 0)));
        CHECK(SUCCEEDED(arena->BeginPass(0)));
        d->SetVertexShaderConstantF(0, screen, 4);
        // Depth-only passes can leave color writes disabled and a small scissor rectangle.
        RECT cut{0, 0, 8, 8};
        d->SetScissorRect(&cut);
        d->SetRenderState(D3DRS_SCISSORTESTENABLE, TRUE);
        d->SetRenderState(D3DRS_COLORWRITEENABLE, 0);
        CHECK(process(d, {5, 4, 0, 0, false}) == enabled);
        CHECK(!feed.shown && !feed.hasArena && feed.skippedDepth == 1);
        DWORD colors = 15, scissor = 0;
        d->GetRenderState(D3DRS_COLORWRITEENABLE, &colors);
        d->GetRenderState(D3DRS_SCISSORTESTENABLE, &scissor);
        CHECK(!colors && scissor);
        d->SetRenderState(D3DRS_ZWRITEENABLE, FALSE);
        {
            skyline::ArenaDepth depth;
            CHECK(!depth.ensure(d));
            CHECK(!depth.protectForeground(d));
            d->SetRenderState(D3DRS_COLORWRITEENABLE, 15);
            d->SetRenderState(D3DRS_STENCILENABLE, TRUE);
            CHECK(!depth.ensure(d));
            CHECK(!depth.protectForeground(d));
            d->SetRenderState(D3DRS_STENCILENABLE, FALSE);
        }
        d->SetRenderState(D3DRS_ZWRITEENABLE, TRUE);
        d->SetRenderState(D3DRS_COLORWRITEENABLE, 15);
        CHECK(process(d, {5, 4, 0, 0, false}) == enabled);
        d->GetRenderState(D3DRS_SCISSORTESTENABLE, &scissor);
        CHECK(scissor && feed.sceneDraws == 1 && feed.panelAttempts == unsigned(i > 0));
        d->SetRenderState(D3DRS_SCISSORTESTENABLE, FALSE);
        CHECK(feed.hasArena && feed.shown == (i > 0));
        if (!enabled)
            CHECK(SUCCEEDED(d->DrawPrimitive(D3DPT_TRIANGLESTRIP, 0, 2)));
        arena->EndPass();
        arena->End();
        d->SetVertexShader(skinVS);
        d->SetPixelShader(red);
        d->SetRenderState(D3DRS_CULLMODE, D3DCULL_NONE);
        float mismatch[16]{};
        d->SetVertexShaderConstantF(0, mismatch, 4);
        CHECK(!process(d, {5, 4, 4, 0, false}) && feed.actors == 0);
        d->SetVertexShaderConstantF(0, screen, 4);
        d->SetVertexShaderConstantF(20, screen, 4);
        CHECK(!process(d, {5, 4, 4, 0, false}) && feed.actors == 0);
        d->SetVertexShaderConstantF(20, mismatch, 4);
        CHECK(!process(d, {5, 4, 4, 0, false}));
        CHECK(feed.actors == 1);
        float restored[16];
        d->GetVertexShaderConstantF(0, restored, 4);
        CHECK(!std::memcmp(restored, screen, sizeof(screen)));
        CHECK(SUCCEEDED(d->DrawPrimitive(D3DPT_TRIANGLESTRIP, 4, 2)));
        d->EndScene();
        feed.finish();
        CHECK(SUCCEEDED(d->GetRenderTargetData(rt, read)));
        CHECK(SUCCEEDED(read->LockRect(&l, nullptr, D3DLOCK_READONLY)));
        int pixels = 0;
        for (int a = 0; a < 240; a++)
            for (int b = 0; b < 320; b++) {
                DWORD c = ((DWORD *)((BYTE *)l.pBits + a * l.Pitch))[b];
                if ((c & 0xffffff) == 0xff0000) {
                    centers[i] += b;
                    pixels++;
                }
            }
        read->UnlockRect();
        printf("feed %d red %d center %.2f\n", i, pixels, pixels ? centers[i] / pixels : 0);
        if (!i)
            CHECK(!pixels);
        else {
            CHECK(pixels > 100);
            centers[i] /= pixels;
        }
    }
    CHECK(centers[2] - centers[1] > 60);
    // Leave a stale arena matrix in c0. The actual actor camera is at c24.
    const char *skinned =
        "float4x4 LocalBoneMats[2]:register(c8); float4x4 wvp:register(c24);"
        "float4 main(float3 p:POSITION,out float2 uv:TEXCOORD0):POSITION {"
        "float4 v=float4(p,1);uv=float2(.5,saturate(p.y/16));"
        "return mul(lerp(mul(v,LocalBoneMats[0]),mul(v,LocalBoneMats[1]),saturate(p.y/16)),wvp);}";
    // A custom material without the stock ShadeTex name. Changing either game
    // matrix during the draw shifts the colour band, even if restored afterwards.
    const char *diffuse =
        "sampler2D CustomRamp:register(s0);"
        "float4x4 view:register(c4); float4x4 wv:register(c8);"
        "sampler2D ColorTex:register(s1);float4 main(float2 uv:TEXCOORD0):COLOR {"
        "float4 n=float4(-1,0,0,0);"
        "float l=mul(n,wv).z+mul(float4(0,0,1,0),view).x;"
        "return tex2D(ColorTex,uv)*tex2D(CustomRamp,uv)*(abs(l)<.01?1:.25);}";
    Ref<IDirect3DVertexShader9> actorVS;
    Ref<IDirect3DPixelShader9> actorPS;
    CHECK(SUCCEEDED(compile(skinned, strlen(skinned), nullptr, nullptr, "main", "vs_3_0", 0,
                            &shader, nullptr, nullptr)));
    CHECK(SUCCEEDED(d->CreateVertexShader((DWORD *)shader->GetBufferPointer(), &actorVS.p)));
    shader->Release();
    CHECK(SUCCEEDED(compile(diffuse, strlen(diffuse), nullptr, nullptr, "main", "ps_2_0", 0,
                            &bytes, nullptr, nullptr)));
    CHECK(SUCCEEDED(d->CreatePixelShader((DWORD *)bytes->GetBufferPointer(), &actorPS.p)));
    bytes->Release();
    // A toon ramp chooses a dark band if replay changes the game's front lighting.
    const char *toon =
        "float4x4 wv:register(c8); sampler2D ShadeTex:register(s0);"
        "sampler2D ColorTex:register(s1);float4 main(float2 uv:TEXCOORD0):COLOR {"
        "float l=mul(float4(0,0,1,0),wv).z;"
        "return tex2D(ColorTex,uv)*tex2D(ShadeTex,uv)*(l>.9?1:.25);}";
    Ref<IDirect3DPixelShader9> toonPS;
    CHECK(SUCCEEDED(compile(toon, strlen(toon), nullptr, nullptr, "main", "ps_2_0", 0,
                            &bytes, nullptr, nullptr)));
    CHECK(SUCCEEDED(d->CreatePixelShader((DWORD *)bytes->GetBufferPointer(), &toonPS.p)));
    bytes->Release();
    // XP5 draws an expanded shell with a solid pen color ahead of the textured surface.
    const char *outline =
        "float4x4 LocalBoneMats[2]:register(c8);float4x4 wvp:register(c24);"
        "float Thickness:register(c28);float4 main(float3 p:POSITION):POSITION {"
        "float4 v=float4(p,1);"
        "float4 q=lerp(mul(v,LocalBoneMats[0]),mul(v,LocalBoneMats[1]),saturate(p.y/16));"
        "q.x+=Thickness;return mul(q,wvp);}";
    const char *pen = "float4 PenColor:register(c0);float4 main():COLOR{return PenColor;}";
    Ref<IDirect3DVertexShader9> outlineVS;
    Ref<IDirect3DPixelShader9> outlinePS;
    CHECK(SUCCEEDED(compile(outline, strlen(outline), nullptr, nullptr, "main", "vs_3_0", 0,
                            &shader, nullptr, nullptr)));
    CHECK(SUCCEEDED(d->CreateVertexShader((DWORD *)shader->GetBufferPointer(), &outlineVS.p)));
    shader->Release();
    CHECK(SUCCEEDED(compile(pen, strlen(pen), nullptr, nullptr, "main", "ps_3_0", 0,
                            &bytes, nullptr, nullptr)));
    CHECK(SUCCEEDED(d->CreatePixelShader((DWORD *)bytes->GetBufferPointer(), &outlinePS.p)));
    bytes->Release();
    Ref<IDirect3DTexture9> costume;
    CHECK(SUCCEEDED(d->CreateTexture(1, 2, 1, 0, D3DFMT_A8R8G8B8, D3DPOOL_MANAGED, &costume.p, nullptr)));
    CHECK(SUCCEEDED(costume.p->LockRect(0, &l, nullptr, 0)));
    *(DWORD *)l.pBits = 0xffffcc33;
    *(DWORD *)((BYTE *)l.pBits + l.Pitch) = 0xffffc8ad;
    costume.p->UnlockRect(0);
    float bones[] = {1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1,
                     1,0,0,0, 0,1,0,0, 0,0,1,2, 0,0,0,1};
    // Use the exported TSO strips, including the original raised logo and stripe layers.
    for (int code : {2, 3})
        for (const char *night : {"", "Night"}) {
            reset();
            char path[100];
            const char *fixtures = std::getenv("SKYLINE_FIXTURES");
            std::snprintf(path, sizeof(path), "%s/panels%d%s.bin", fixtures ? fixtures : ".work", code, night);
            auto file = std::fopen(path, "rb");
            CHECK(file);
            struct PanelPart {
                UINT count;
                Ref<IDirect3DVertexBuffer9> vertices;
                Ref<IDirect3DTexture9> texture;
            };
            std::array<PanelPart, 192> parts{};
            UINT count = 0;
            CHECK(fread(&count, 4, 1, file) == 1 && count && count <= parts.size());
            for (UINT i = 0; i < count; ++i) {
                auto &part = parts[i];
                UINT w, h;
                CHECK(fread(&part.count, 4, 1, file) == 1 && part.count >= 3 && part.count < 65536);
                CHECK(fread(&w, 4, 1, file) == 1 && fread(&h, 4, 1, file) == 1 && w <= 2048 &&
                      h <= 2048);
                CHECK(SUCCEEDED(d->CreateTexture(w, h, 1, 0, D3DFMT_A8R8G8B8, D3DPOOL_MANAGED,
                                                 &part.texture.p, nullptr)));
                CHECK(SUCCEEDED(part.texture.p->LockRect(0, &l, nullptr, 0)));
                for (UINT row = 0; row < h; ++row)
                    CHECK(fread((BYTE *)l.pBits + l.Pitch * row, 4, w, file) == w);
                part.texture.p->UnlockRect(0);
                CHECK(SUCCEEDED(d->CreateVertexBuffer(part.count * sizeof(Vertex), 0, 0,
                                                      D3DPOOL_MANAGED, &part.vertices.p, nullptr)));
                void *data = nullptr;
                CHECK(SUCCEEDED(part.vertices.p->Lock(0, 0, &data, 0)));
                CHECK(fread(data, sizeof(Vertex), part.count, file) == part.count);
                part.vertices.p->Unlock();
            }
            fclose(file);
            studio.select(code) = {};
            feed.map = feed.live = code;
            feed.capture = false;
            CHECK(feed.alloc(d));
            if (!*night) {
                // Side camera with the complete exported arena and a one-sided actor proxy.
                Ref<IDirect3DSurface9> copy;
                CHECK(SUCCEEDED(d->CreateOffscreenPlainSurface(feed.W, feed.H, D3DFMT_A8R8G8B8,
                                                              D3DPOOL_SYSTEMMEM, &copy.p, nullptr)));
                int referenceGold = 0, referenceSkin = 0;
                Ref<IDirect3DSurface9> aux;
                D3DSURFACE_DESC primary{};
                CHECK(SUCCEEDED(rt->GetDesc(&primary)));
                CHECK(SUCCEEDED(d->CreateRenderTarget(primary.Width, primary.Height, primary.Format,
                    primary.MultiSampleType, primary.MultiSampleQuality, FALSE, &aux.p, nullptr)));
                for (int pass = 0; pass < 24; ++pass) {
                    const bool ramp = pass >= 8;
                    auto *material = ramp ? toonPS.p : actorPS.p;
                    const DWORD cull = (pass & 1) ? D3DCULL_CW : D3DCULL_CCW;
                    studio.select(code).dim = ((pass / 2) % 4);
                    feed.capture = true;
                    feed.camera(1);
                    probe.finish(code);
                    CHECK(SUCCEEDED(d->BeginScene()));
                    // Same geometry and output format, but a white geometry pass on
                    // a second target. Exercise both orders without relying on RT format.
                    auto whitePass = [&]() -> int {
                        CHECK(SUCCEEDED(d->SetRenderTarget(0, aux.p)));
                        d->SetVertexShader(skinVS);
                        d->SetVertexShaderConstantF(0, screen, 4);
                        d->SetPixelShader(nullptr);
                        d->SetStreamSource(0, parts[0].vertices.p, 0, sizeof(Vertex));
                        d->SetTexture(0, parts[0].texture.p);
                        CHECK(process(d, {5, parts[0].count, 0, 0, false}));
                        d->SetStreamSource(0, vb, 0, sizeof(Vertex));
                        d->SetVertexShader(actorVS.p);
                        d->SetVertexShaderConstantF(8, bones, 8);
                        d->SetVertexShaderConstantF(24, screen, 4);
                        d->SetPixelShader(outlinePS.p);
                        const float whiteColor[] = {1,1,1,1};
                        d->SetPixelShaderConstantF(0, whiteColor, 1);
                        d->SetRenderState(D3DRS_CULLMODE, D3DCULL_NONE);
                        CHECK(!process(d, {5, 4, 4, 0, false}));
                        CHECK(SUCCEEDED(d->SetRenderTarget(0, rt)));
                        d->SetRenderState(D3DRS_CULLMODE, cull);
                        return 0;
                    };
                    const bool before = pass == 2 || pass == 10;
                    const bool after = pass == 0 || pass == 8;
                    if (before) CHECK(whitePass() == 0);
                    d->SetRenderState(D3DRS_CULLMODE, cull);
                    d->SetVertexShader(skinVS);
                    d->SetVertexShaderConstantF(0, screen, 4);
                    d->SetPixelShader(nullptr);
                    for (UINT k = 0; k < count; ++k) {
                        auto &part = parts[k];
                        d->SetStreamSource(0, part.vertices.p, 0, sizeof(Vertex));
                        d->SetTexture(0, part.texture.p);
                        if (!process(d, {5, part.count, 0, 0, false}))
                            CHECK(SUCCEEDED(d->DrawPrimitive(D3DPT_TRIANGLESTRIP, 0, part.count - 2)));
                    }
                    d->SetStreamSource(0, vb, 0, sizeof(Vertex));
                    d->SetVertexShader(outlineVS.p);
                    d->SetPixelShader(outlinePS.p);
                    const float thickness[4] = {.15f}, black[4] = {0, 0, 0, 1};
                    d->SetVertexShaderConstantF(28, thickness, 1);
                    d->SetPixelShaderConstantF(0, black, 1);
                    d->SetRenderState(D3DRS_CULLMODE, cull == D3DCULL_CW ? D3DCULL_CCW : D3DCULL_CW);
                    d->SetTexture(0, white);
                    d->SetTexture(1, costume.p);
                    d->SetVertexShaderConstantF(8, bones, 8);
                    float actorCamera[16];
                    std::memcpy(actorCamera, screen, sizeof(screen));
                    // Mirror the main projection and winding together on alternate draws.
                    if (pass & 1)
                        actorCamera[0] *= -1;
                    d->SetVertexShaderConstantF(24, actorCamera, 4);
                    // The old register scan either rejected the draw or selected stale c0.
                    CHECK(feed.matching(d) != 24);
                    CHECK(!process(d, {5, 4, 4, 0, false}));
                    d->SetRenderState(D3DRS_CULLMODE, cull);
                    d->SetVertexShader(actorVS.p);
                    d->SetPixelShader(material);
                    const bool masked = pass >= 16;
                    const DWORD write = masked ? FALSE : TRUE;
                    CHECK(SUCCEEDED(d->SetPixelShaderConstantF(4, bones, 8)));
                    if (masked) {
                        // A stencil mask must start at zero again on every captured frame.
                        CHECK(feed.hasStencil);
                        d->SetRenderState(D3DRS_STENCILENABLE, TRUE);
                        d->SetRenderState(D3DRS_STENCILFUNC, D3DCMP_EQUAL);
                        d->SetRenderState(D3DRS_STENCILREF, 0);
                        d->SetRenderState(D3DRS_STENCILPASS, D3DSTENCILOP_INCRSAT);
                        d->SetRenderState(D3DRS_COLORWRITEENABLE, 0);
                        CHECK(!process(d, {5, 4, 4, 0, false}));
                        d->SetRenderState(D3DRS_COLORWRITEENABLE, 15);
                        d->SetRenderState(D3DRS_STENCILPASS, D3DSTENCILOP_KEEP);
                        d->SetRenderState(D3DRS_STENCILREF, 1);
                    }
                    CHECK(SUCCEEDED(d->SetRenderState(D3DRS_ZWRITEENABLE, write)));
                    CHECK(!process(d, {5, 4, 4, 0, false}));
                    CHECK(feed.actorNamed == 2u + masked + before && feed.actors == feed.actorNamed);
                    CHECK(!feed.actorFailed && !feed.actorMiss);
                    CHECK(feed.flipped == ((pass & 1) ? feed.actors : 0));
                    CHECK(feed.stencilDraws == (masked ? 2u : 0u));
                    d->SetRenderState(D3DRS_STENCILENABLE, FALSE);
                    DWORD restoredWrite = 0;
                    CHECK(SUCCEEDED(d->GetRenderState(D3DRS_ZWRITEENABLE, &restoredWrite)));
                    CHECK(restoredWrite == write);
                    if (ramp) {
                        // Submit an inner surface after the outer costume. It should not
                        // replace the depth written by the surface or its mask pass.
                        float inner[32];
                        std::memcpy(inner, bones, sizeof(inner));
                        inner[3] = inner[19] = -.02f;
                        CHECK(SUCCEEDED(d->SetVertexShaderConstantF(8, inner, 8)));
                        CHECK(SUCCEEDED(d->SetTexture(1, white)));
                        CHECK(SUCCEEDED(d->SetRenderState(D3DRS_CULLMODE, D3DCULL_NONE)));
                        CHECK(!process(d, {5, 4, 4, 0, false}));
                        CHECK(feed.actors == 3u + masked + before);
                        d->SetRenderState(D3DRS_CULLMODE, cull);
                        d->SetVertexShaderConstantF(8, bones, 8);
                    }
                    d->SetRenderState(D3DRS_ZWRITEENABLE, TRUE);
                    float restoredView[32];
                    CHECK(SUCCEEDED(d->GetPixelShaderConstantF(4, restoredView, 8)));
                    CHECK(!std::memcmp(restoredView, bones, sizeof(bones)));
                    float restoredCamera[16];
                    d->GetVertexShaderConstantF(24, restoredCamera, 4);
                    CHECK(!std::memcmp(restoredCamera, actorCamera, sizeof(actorCamera)));
                    Ref<IDirect3DBaseTexture9> prev;
                    Ref<IDirect3DPixelShader9> prevPS;
                    CHECK(SUCCEEDED(d->GetTexture(0, &prev.p)) && prev.p == white);
                    CHECK(SUCCEEDED(d->GetPixelShader(&prevPS.p)) && prevPS.p == material);
                    if (after) CHECK(whitePass() == 0);
                    d->SetTexture(1, nullptr);
                    CHECK(SUCCEEDED(d->EndScene()));
                    DWORD restoredCull = 0;
                    CHECK(SUCCEEDED(d->GetRenderState(D3DRS_CULLMODE, &restoredCull)));
                    CHECK(restoredCull == cull);
                    CHECK(feed.sceneDraws == count + before + after);
                    feed.finish();
                    Ref<IDirect3DSurface9> src;
                    CHECK(SUCCEEDED(feed.picture[1 - feed.back].p->GetSurfaceLevel(0, &src.p)));
                    CHECK(SUCCEEDED(d->GetRenderTargetData(src.p, copy.p)));
                    CHECK(SUCCEEDED(copy.p->LockRect(&l, nullptr, D3DLOCK_READONLY)));
                    int gold = 0, skin = 0, logoPixels = 0;
                    for (UINT row = 0; row < feed.H; ++row) {
                        auto line = (DWORD *)((BYTE *)l.pBits + row * l.Pitch);
                        for (UINT x = 0; x < feed.W; ++x) {
                            DWORD rgb = line[x] & 0xffffff;
                            gold += rgb == 0xffcc33;
                            skin += rgb == 0xffc8ad;
                            // Fixture texture is uploaded as BGRA. Count ink, not the dark apron.
                            logoPixels += x > 230 && x < 410 && row > 202 && row < 271 &&
                                          rgb == 0x4d331c;
                        }
                    }
                    copy.p->UnlockRect();
                    printf("Arena %d dim %d cull %lu: logo %d gold %d skin %d\n", code, ((pass / 2) % 4),
                           cull, logoPixels, gold, skin);
                    CHECK(logoPixels > 300 && gold > 500 && skin > 500);
                    if (!pass) {
                        referenceGold = gold;
                        referenceSkin = skin;
                    }
                    CHECK(gold == referenceGold && skin == referenceSkin);
                }
                studio.select(code) = {};
                feed.capture = false;
                d->SetRenderState(D3DRS_CULLMODE, D3DCULL_NONE);
                // Main camera looking down at the ring. Render the original strips
                // in export order, including the venue floor below the canvas.
                const float overhead[] = {1.f/48,0,0,0, 0,0,1.f/36,0, 0,-.02f,0,.5f, 0,0,0,1};
                int referenceInk = 0;
                const int passes =
#ifdef SKYLINE_NATIVE
                    22;
#else
                    20;
#endif
                int footPixels = 0;
                for (int pass = 0; pass < passes; ++pass) {
                    broadcast = pass < 20 && !(pass & 2);
                    studio.select(code).dim = pass < 20 && (pass & 4) ? 3 : 0;
                    DWORD write = pass >= 20 || !(pass & 1);
                    DWORD depth = (pass & 8) ? D3DZB_FALSE : D3DZB_TRUE;
                    probe.finish(code);
                    CHECK(SUCCEEDED(d->BeginScene()));
                    d->Clear(0, nullptr, D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER, 0, 1, 0);
                    d->SetVertexShader(skinVS);
                    // Stress a perspective view with a very short near plane on both depth formats.
                    const float nearZ = .0015f, q = 2000.f / (2000.f - nearZ);
                    const float perspective[] = {1.5f,0,0,0, 0,1.6f,-1.2f,0,
                        0,-.6f*q,-.8f*q,(100-nearZ)*q, 0,-.6f,-.8f,100};
                    detection = {};
                    d->SetVertexShaderConstantF(0, pass >= 16 ? perspective : overhead, 4);
                    d->SetPixelShader(nullptr);
                    d->SetRenderState(D3DRS_CULLMODE, D3DCULL_NONE);
                    // Draw a fixed 2-unit shoe proxy before the mat. Pass 20 is
                    // the unobstructed reference, pass 21 must retain both.
                    if (pass >= 20) {
                        Ref<IDirect3DStateBlock9> state;
                        CHECK(SUCCEEDED(d->CreateStateBlock(D3DSBT_ALL, &state.p)));
                        Vertex shoe[] = {{13,0,0}, {18,0,0}, {13,2,0}, {18,2,0}};
                        const float identity[] = {1,0,0,0, 0,1,0,0, 0,0,1,0, 0,0,0,1};
                        const float zero[4]{}, pink[] = {1,0,1,1};
                        d->SetVertexShader(outlineVS.p);
                        d->SetVertexShaderConstantF(8, identity, 4);
                        d->SetVertexShaderConstantF(12, identity, 4);
                        d->SetVertexShaderConstantF(24, perspective, 4);
                        d->SetVertexShaderConstantF(28, zero, 1);
                        d->SetPixelShader(outlinePS.p);
                        d->SetPixelShaderConstantF(0, pink, 1);
                        d->SetRenderState(D3DRS_ZENABLE, TRUE);
                        d->SetRenderState(D3DRS_ZWRITEENABLE, TRUE);
                        CHECK(SUCCEEDED(d->DrawPrimitiveUP(D3DPT_TRIANGLESTRIP, 2, shoe, sizeof(Vertex))));
                        CHECK(SUCCEEDED(state.p->Apply()));
                    }
                    d->SetRenderState(D3DRS_ZENABLE, depth);
                    d->SetRenderState(D3DRS_ZWRITEENABLE, write);
                    for (UINT k = 0; pass != 20 && k < count; ++k) {
                        auto &part = parts[k];
                        d->SetStreamSource(0, part.vertices.p, 0, sizeof(Vertex));
                        d->SetTexture(0, part.texture.p);
                        if (!process(d, {5, part.count, 0, 0, false}))
                            CHECK(SUCCEEDED(d->DrawPrimitive(D3DPT_TRIANGLESTRIP, 0, part.count - 2)));
                    }
                    DWORD restored = 0;
                    CHECK(SUCCEEDED(d->GetRenderState(D3DRS_ZWRITEENABLE, &restored)) && restored == write);
                    CHECK(SUCCEEDED(d->EndScene()));
                    CHECK(SUCCEEDED(d->GetRenderTargetData(rt, read)));
                    CHECK(SUCCEEDED(read->LockRect(&l, nullptr, D3DLOCK_READONLY)));
                    int ink = 0, mat = 0, shoes = 0;
                    for (int y = 50; y < 190; ++y)
                        for (int x = 90; x < 230; ++x)
                        {
                            DWORD color = ((DWORD *)((BYTE *)l.pBits + y * l.Pitch))[x] & 0xffffff;
                            ink += color == 0x4d331c;
                            mat += color == 0xc5b7a2;
                            shoes += color == 0xff00ff;
                        }
                    read->UnlockRect();
                    printf("Main arena %d pass %d ink %d bound %u mat %d\n", code, pass, ink, probe.bound, mat);
                    if (pass == 20) { CHECK(shoes > 0); footPixels = shoes; continue; }
                    if (pass == 21) CHECK(shoes == footPixels);
                    if (!pass) referenceInk = ink;
                    if (pass < 16) CHECK(ink > 500 && ink == referenceInk);
                    else {
                        // Without support separation D24S8 lost a third of the mat even
                        // with both depth testing and writing enabled (9442 pixels).
                        CHECK(mat > (d24 ? 13500 : 11000) && ink > 200);
                    }
                    CHECK(detection.canvas == 1 && detection.floors == 2 && detection.strict == 2);
                    CHECK(probe.matched == count && probe.ropes == 20);
                    CHECK(detection.format == pp.AutoDepthStencilFormat && detection.gap >= 0);
                    CHECK(SUCCEEDED(d->GetRenderState(D3DRS_ZFUNC, &restored)) && restored == D3DCMP_LESSEQUAL);
                    CHECK(probe.depthRepairs == ((depth && write) ? 0u : count));
                    CHECK(SUCCEEDED(d->GetRenderState(D3DRS_ZENABLE, &restored)) && restored == depth);
                    if (broadcast) feed.finish();
                }
                broadcast = true;
                d->SetRenderState(D3DRS_ZWRITEENABLE, TRUE);
                studio.select(code) = {};
            }
            for (int face = 0; face < 8; ++face) {
                bool wall = face >= 4;
                float a = (face + (wall ? .5f : 0.f)) * 1.57079633f;
                float x = std::sin(a), z = std::cos(a), sign = wall ? 1.f : -1.f;
                float w = wall ? 61.f : 36.f, h = w * 9 / 16, y = wall ? 114.16f : 77.54f,
                      r = wall ? 274.68f : 38.5f;
                float camera[] = {sign * z / w,
                                  0,
                                  -sign * x / w,
                                  0,
                                  0,
                                  1 / h,
                                  0,
                                  -y / h,
                                  sign * x / 6,
                                  0,
                                  sign * z / 6,
                                  .5f - sign * r / 6,
                                  0,
                                  0,
                                  0,
                                  1};
                for (DWORD rgb : {0xff11cc44u, 0xffcc2244u}) {
                    studio.select(code).dim = rgb == 0xff11cc44u ? 0 : 1;
                    Ref<IDirect3DSurface9> surface;
                    CHECK(SUCCEEDED(feed.picture[1 - feed.back].p->GetSurfaceLevel(0, &surface.p)));
                    CHECK(SUCCEEDED(d->ColorFill(surface.p, nullptr, rgb)));
                    RECT leftHalf{0, 0, LONG(feed.W / 2), LONG(feed.H)};
                    DWORD leftColor = rgb ^ 0x00ffffff;
                    CHECK(SUCCEEDED(d->ColorFill(surface.p, &leftHalf, leftColor)));
                    CHECK(SUCCEEDED(d->BeginScene()));
                    d->Clear(0, nullptr, D3DCLEAR_TARGET | D3DCLEAR_ZBUFFER, 0, 1, 0);
                    d->SetVertexShader(skinVS);
                    d->SetPixelShader(nullptr);
                    d->SetVertexShaderConstantF(0, camera, 4);
                    const DWORD panelCull = rgb == 0xff11cc44u ? D3DCULL_CW : D3DCULL_CCW;
                    d->SetRenderState(D3DRS_CULLMODE, panelCull);
                    d->SetRenderState(D3DRS_ZWRITEENABLE, TRUE);
                    d->SetRenderState(D3DRS_ZENABLE, D3DZB_TRUE);
                    probe.finish(code);
                    for (UINT i = 0; i < count; ++i) {
                        auto &part = parts[i];
                        d->SetStreamSource(0, part.vertices.p, 0, sizeof(Vertex));
                        d->SetTexture(0, part.texture.p);
                        const bool replaced = process(d, {5, part.count, 0, 0, false});
                        // All recognized batches, including the supports, must use the
                        // same transform at 0% and 50%. Never silently omit stock draws.
                        CHECK(replaced);
                    }
                    d->EndScene();
                    DWORD restored = 0;
                    CHECK(SUCCEEDED(d->GetRenderState(D3DRS_CULLMODE, &restored)));
                    CHECK(restored == panelCull);
                    CHECK(feed.shown && feed.panelAttempts == 6);
                    feed.finish();
                    CHECK(SUCCEEDED(d->GetRenderTargetData(rt, read)));
                    CHECK(SUCCEEDED(read->LockRect(&l, nullptr, D3DLOCK_READONLY)));
                    int matches = 0;
                    for (int row = 10; row < 230; ++row)
                        for (int col = 10; col < 310; ++col)
                            matches += (((DWORD *)((BYTE *)l.pBits + row * l.Pitch))[col] &
                                        0xffffff) == ((col < 160 ? leftColor : rgb) & 0xffffff);
                    read->UnlockRect();
                    if (matches < 65000)
                        printf("face %d matches %d\n", face, matches);
                    CHECK(matches >= 65000);
                }
            }
            printf("Arena %d%s: all eight panels updated over original decals\n", code, night);
        }
    d->SetStreamSource(0, vb, 0, sizeof(Vertex));
    d->SetTexture(0, white);
    feed.fps = 12;
    feed.schedule(1.f / 60);
    CHECK(!feed.capture);
    int lastSide = feed.back;
    feed.hasArena = true;
    feed.finish();
    CHECK(feed.back == lastSide && feed.live);
    feed.schedule(.08f);
    CHECK(feed.capture);
    feed.finish();
    CHECK(!feed.live && !feed.picture[0].p);
    for (int width : {960, 1280, 640}) {
        feed.quality();
        CHECK(feed.alloc(d));
        D3DSURFACE_DESC info{};
        CHECK(SUCCEEDED(feed.picture[0].p->GetLevelDesc(0, &info)) && info.Width == width &&
              info.Height == width * 9 / 16);
    }
    feed.clear();
    feed.yaw = 1.57079633f;
    feed.zoom = 1.5f;
    feed.camera(2);
    CHECK(std::abs(feed.side[0] + 1.5f / 84) < 1e-6 && std::abs(feed.side[2]) < 1e-6);
    auto pan = [&](int key) { feed.pan([key](int k) { return k == key; }, .5f); };
    for (int key : {int('G'), int('R'), int('B'), VK_F5})
        pan(key);
    assert(feed.panX == 0 && feed.panY == 0);
    float y0 = feed.side[7];
    pan('D');
    pan('W');
    feed.camera(2);
    CHECK(std::abs(feed.side[3] + .28125f) < 1e-5 && std::abs(feed.side[7] - y0 + .5f) < 1e-5);
    pan('A');
    pan('S');
    feed.camera(2);
    CHECK(std::abs(feed.side[3]) < 1e-5 && std::abs(feed.side[7] - y0) < 1e-5);
    feed.freeze(feed.side);
    pan('S');
    feed.camera(1);
    feed.camera(1);
    CHECK(std::abs(feed.side[7] - y0 - .5f) < 1e-5);
    feed.center();
    feed.camera(1);
    CHECK(std::abs(feed.side[7] - y0) < 1e-5);
    puts("WASD, scaled pan, frozen view and reset OK");
    CHECK(std::abs(feed.side[0] + 1.5f / 84) < 1e-6);
    puts("SIDE CAMERA PASS");
    arena->Release();
    red->Release();
    reset();
    rt->Release();
    read->Release();
    white->Release();
    strip.reset();
    vb->Release();
    skinVS->Release();
    d->Release();
    api->Release();
    DestroyWindow(window);
    puts("D3D9 PASS");
}
