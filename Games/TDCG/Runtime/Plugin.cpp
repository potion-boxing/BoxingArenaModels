#include "Broadcast.hpp"
#include "Studio.hpp"
#include "MeshProbe.hpp"
#ifndef SKYLINE_NATIVE
#include <reshade.hpp>
#endif
#include <cstdio>
#include <string_view>
#include <vector>
#include <unordered_map>

#ifdef SKYLINE_NATIVE
#include "NativeInput.hpp"
#else
using namespace reshade;
using namespace reshade::api;
static void info(const char *msg) { reshade::log::message(reshade::log::level::info, msg); }
#endif
namespace {
skyline::Frame frame;
skyline::MeshProbe probe;
skyline::Studio studio;
skyline::Broadcast feed;
bool broadcast = false;
skyline::Device *owner = nullptr;
bool busy = false, enabled = true;
unsigned primitive = 0;
DWORD last = 0;
unsigned feedCheck = 0;
int skinCount = 0;
struct Detection {
    unsigned canvas = 0, floors = 0, strict = 0, format = 0;
    float gap = -1;
    void observe(skyline::Device *d, const float *m, float scale) {
        ++canvas;
        skyline::Ref<IDirect3DSurface9> z;
        D3DSURFACE_DESC desc{};
        D3DVIEWPORT9 viewport{};
        if (FAILED(d->GetDepthStencilSurface(&z.p)) || !z.p || FAILED(z.p->GetDesc(&desc)) ||
            FAILED(d->GetViewport(&viewport)))
            return;
        format = desc.Format;
        double y = -10.1 * scale;
        double w = m[15], below = w + y * m[13];
        if (w > 0 && below > 0)
            gap = float(std::abs((m[11] + y * m[9]) / below - m[11] / w) *
                        (viewport.MaxZ - viewport.MinZ));
    }
    unsigned triangles = 0, shaders = 0, live = 0, bodies = 0;
};
Detection detection;
int previousMap = -1;
std::unordered_map<IDirect3DVertexShader9 *, int> kinds;

int classify(IDirect3DVertexShader9 *vs) {
    if (!vs)
        return 0;
    auto it = kinds.find(vs);
    if (it != kinds.end())
        return it->second;
    UINT bytes = 0;
    if (FAILED(vs->GetFunction(nullptr, &bytes)) || !bytes || bytes > 1048576)
        return 0;
    std::vector<char> data(bytes);
    if (FAILED(vs->GetFunction(data.data(), &bytes)))
        return 0;
    std::string_view code(data.data(), bytes);
    int kind = 0;
    for (auto name :
         {"SkylineContactAS", "SkylineContactAH", "SkylineContactTS", "SkylineContactTH"})
        if (code.find(name) != code.npos)
            kind = (name[14] == 'A' ? 2 : 4) + (name[15] == 'H');
    // The studio controls are referenced even when the contact array is optimized out.
    if (!kind)
        for (auto name :
             {"SkylineStudioAS", "SkylineStudioAH", "SkylineStudioTS", "SkylineStudioTH"})
            if (code.find(name) != code.npos)
                kind = (name[13] == 'A' ? 2 : 4) + (name[14] == 'H');
    if (code.find("SkylineStudioWS") != code.npos || code.find("SkylineStudioWH") != code.npos)
        kind = 6;
    if (!kind && (code.find("LocalBone") != code.npos || code.find("BoneMatrices") != code.npos))
        kind = 1;
    if (kinds.size() > 512)
        kinds.clear();
    kinds[vs] = kind;
    return kind;
}

bool skin(skyline::Device *d) {
    skyline::Ref<IDirect3DVertexDeclaration9> decl;
    if (FAILED(d->GetVertexDeclaration(&decl.p)) || !decl.p)
        return false;
    D3DVERTEXELEMENT9 el[MAXD3DDECLLENGTH + 1];
    UINT n = MAXD3DDECLLENGTH + 1;
    if (FAILED(decl.p->GetDeclaration(el, &n)))
        return false;
    // XP5 also stores skin weights and indices in texture coordinates. This
    // remains available when the shader's LocalBone name is stripped or changed.
    bool weights = false, indices = false, normal = false;
    for (UINT i = 0; i < n; ++i) {
        const auto &v = el[i];
        if (v.Usage == D3DDECLUSAGE_BLENDINDICES || v.Usage == D3DDECLUSAGE_BLENDWEIGHT)
            return true;
        normal |= v.Usage == D3DDECLUSAGE_NORMAL;
        if (v.Usage != D3DDECLUSAGE_TEXCOORD)
            continue;
        weights |= v.UsageIndex == 3 && v.Type == D3DDECLTYPE_FLOAT4;
        indices |= v.UsageIndex == 4 && (v.Type == D3DDECLTYPE_UBYTE4 || v.Type == D3DDECLTYPE_FLOAT4);
    }
    return normal && weights && indices;
}
void reset() {
    studio.active = -1;
    feed.clear();
    frame.release();
    detection = {};
    previousMap = -1;
    probe.clear();
    owner = nullptr;
    primitive = 0;
    kinds.clear();
    skinCount = 0;
    last = 0;
    feedCheck = 0;
}
bool process(skyline::Device *d, skyline::Draw call) {
    if (busy || !call.supported())
        return false;
    ++detection.triangles;
    skyline::Ref<IDirect3DVertexShader9> vs;
    if (FAILED(d->GetVertexShader(&vs.p)))
        return false;
    detection.shaders += vs.p != nullptr;
    int type = classify(vs.p);
    detection.live += type >= 2;
    detection.bodies += type == 1;
    skyline::LivePass replacement;
    if (type < 2) {
        const unsigned code = probe.identify(d, call);
        if (code) {
            if (code == 1)
                return false;
            const auto &rig = studio.select(code);
            // Use one geometry and depth policy for the entire arena even with the feed off.
            const bool replayMesh = code <= 3 || rig.scale != 1 || rig.light || rig.spot || rig.dim || rig.entrance ||
                         (probe.ropeDraw && (enabled || rig.changed()));
            if (!replayMesh) {
                // The game draws this mesh unchanged. Retain its camera for contact.
                if (probe.matrix(d, vs.p, frame.rows) && SUCCEEDED(d->GetViewport(&frame.viewport))) {
                    frame.scale = rig.scale;
                    frame.code = code;
                }
                return false;
            }
            if (!replacement.bind(probe, d, vs.p, code))
                return false;
            type = code;
        } else if (!vs.p)
            return false;
    }
    if (type < 2 && !frame.solver.scene && !frame.code && !feed.map)
        return false;
    if (type < 2 && type != 1 && !skin(d))
        return false;
    busy = true;
    bool skip = false;
    if (type >= 2) {
        auto &r = studio.select(type);
        frame.scale = r.scale;
        float old[396], values[396];
        r.uniforms(values, frame.solver.scene == type ? frame.target : skyline::Point{});
        // c194.w is reserved by the replacement shader. Four D24 steps
        // separate the support from the mat even at a tiny near plane.
        bool coarse = false;
        if (replacement.device && type <= 3 && probe.surface == 1) {
            values[395] = 4.f / 16777216.f;
#ifdef SKYLINE_NATIVE
            skyline::Ref<IDirect3DSurface9> z;
            D3DSURFACE_DESC desc{};
            coarse = SUCCEEDED(d->GetDepthStencilSurface(&z.p)) && z.p && SUCCEEDED(z.p->GetDesc(&desc)) &&
                     (desc.Format == D3DFMT_D16 || desc.Format == D3DFMT_D16_LOCKABLE);
            // The support is in the same strip. Move it back one D16 step
            // so it cannot win an equal-depth test against the canvas.
            if (coarse) values[395] = 1.f / 65535.f;
#endif
        }
        if (SUCCEEDED(d->GetVertexShaderConstantF(96, old, 99)) &&
            SUCCEEDED(d->SetVertexShaderConstantF(96, values, 99))) {
            if (!enabled)
                std::memset(frame.solver.motion, 0, sizeof(frame.solver.motion));
            bool projected = false;
            auto held = r.holding ? r.held.data() : nullptr;
            if (broadcast && type <= 3) {
                feed.camera(r.scale);
                feed.arena(d, call, type, frame.solver, !replacement.device, held);
                if (replacement.device && probe.panelDraw && feed.live == type) {
                    ++feed.panelAttempts;
                    projected = replacement.showPanel(probe, feed.picture[1 - feed.back].p);
                }
            }
            if (replacement.device || enabled || r.changed()) {
                skyline::ArenaDepth depth;
                if (type <= 3 && depth.ensure(d))
                    ++probe.depthRepairs;
                if (type <= 3 && replacement.device && probe.surface == 2 && depth.protectForeground(d))
                    ++detection.strict;
                // On D16 a previously drawn shoe and the canvas can quantize to the same Z.
                if (coarse) depth.protectForeground(d);
                skip = frame.background(d, call, type, held);
                feed.shown |= projected && skip;
                if (skip && replacement.device && type <= 3) {
                    if (probe.surface == 1) detection.observe(d, frame.rows, r.scale);
                    if (probe.surface == 2) ++detection.floors;
                }
            } else if (SUCCEEDED(d->GetVertexShaderConstantF(0, frame.rows, 4))) {
                frame.code = type;
                d->GetViewport(&frame.viewport);
            }
            d->SetVertexShaderConstantF(96, old, 99);
        }
    } else {
        if (broadcast)
            feed.actor(d, call, probe, vs.p);
        if (enabled || (studio.current && studio.rigs[studio.current - 2].spot == 2)) {
            skinCount++;
            frame.body(d, call);
        }
    }
    busy = false;
    return skip;
}
#ifndef SKYLINE_NATIVE
void states(command_list *cmd, uint32_t count, const dynamic_state *keys, const uint32_t *values) {
    if (busy || cmd->get_device()->get_api() != device_api::d3d9)
        return;
    auto *d = reinterpret_cast<skyline::Device *>(cmd->get_device()->get_native());
    if (d != owner) {
        if (owner)
            reset();
        owner = d;
    }
    for (uint32_t i = 0; i < count; i++)
        if (keys[i] == dynamic_state::primitive_topology)
            primitive = values[i];
}
bool current(command_list *cmd) {
    return owner && !busy && cmd->get_device()->get_native() == reinterpret_cast<uintptr_t>(owner);
}
bool draw(command_list *cmd, uint32_t n, uint32_t, uint32_t start, uint32_t) {
    return current(cmd) && process(owner, {primitive, n, start, 0, false});
}
bool indexed(command_list *cmd, uint32_t n, uint32_t, uint32_t start, int32_t base, uint32_t) {
    return current(cmd) && process(owner, {primitive, n, start, base, true});
}
#endif
template <class Input, class Access, class Report>
void studioControls(Input *rt, int map, float dt, Access access, Report report) {
    if (!map) {
        studio.active = -1;
        return;
    }
    if (feed.orbit)
        feed.yaw += .3f * dt;
    if (!rt->is_key_down(VK_CONTROL) || !rt->is_key_down(VK_SHIFT)) {
        studio.active = -1;
        return;
    }
    auto hit = [rt](int key) { return rt->is_key_pressed(key); };
    auto &r = studio.select(map);
    if (hit('F'))
        studio.freeMode = !studio.freeMode;
    if (hit('Z'))
        studio.undo();
    if (hit(VK_BACK)) {
        studio.checkpoint();
        studio.active = -1;
        r.handles = {};
        r.holding = false;
    }
    if (hit('0')) {
        studio.checkpoint();
        studio.active = -1;
        r = {};
    }
    if (map < 4 && hit('B'))
        r.cycleDimmer();
    if (map < 4 && hit('E'))
        r.entrance = (r.entrance + 1) % 4;
    if (hit('L'))
        r.light = (r.light + 1) % 5;
    if (hit('T'))
        r.spot = (r.spot + 1) % ((map == 4 || map == 5) ? 4 : 3);
    if (hit('J'))
        r.radius = std::max(4.f, r.radius - 2);
    if (hit('K'))
        r.radius = std::min(48.f, r.radius + 2);
    if (hit('U'))
        r.power = std::max(0.f, r.power - .1f);
    if (hit('I'))
        r.power = std::min(2.f, r.power + .1f);
    if (hit('8'))
        r.scale = r.scale > 5 ? 1.f : 10.f;
    if (hit('9'))
        r.scale = 1;
    if (hit(VK_OEM_PLUS))
        r.scale = std::min(20.f, r.scale + (r.scale >= 2 ? .5f : .05f));
    if (hit(VK_OEM_MINUS))
        r.scale = std::max(.1f, r.scale - (r.scale > 2 ? .5f : .05f));
    if (hit('1') || hit('2') || hit('3'))
        studio.slot = hit('1') ? 1 : hit('2') ? 2 : 3;
    if (hit('H') && map < 6) {
        studio.active = -1;
        auto pose = r;
        if (pose.holding || (enabled && pose.hold(frame.solver, map))) {
            studio.checkpoint();
            pose.holding = !r.holding;
            r = pose;
            report(r.holding ? "Skyline: contact held" : "Skyline: contact released");
        } else report("Skyline: no contact to hold");
    }
    if (hit(VK_F5) || hit('O')) {
        studio.active = -1;
        bool save = hit(VK_F5);
        char section[64];
        std::snprintf(section, sizeof(section), "Skyline Studio %d slot %d", map, studio.slot);
        if (!save)
            studio.checkpoint();
        auto snapshot = r;
        if (save && enabled && !snapshot.holding) snapshot.hold(frame.solver, map);
        bool ok = (save ? snapshot : r).transfer(save, [&](const char *key, char *text, size_t length) {
            return access(save, section, key, text, length);
        });
        report(ok ? (save ? "Skyline: saved" : "Skyline: loaded")
                : "Skyline: missing or invalid pose");
    }
    uint32_t x = 0, y = 0;
    rt->get_mouse_cursor_position(&x, &y);
    if (rt->is_mouse_button_pressed(0) || hit(VK_SPACE))
        studio.pick(frame, float(x), float(y));
    if (rt->is_mouse_button_down(0) || rt->is_key_down(VK_SPACE))
        studio.drag(float(x), float(y));
    else
        studio.active = -1;
    if (map > 3)
        return;
    feed.pan([rt](int key) { return rt->is_key_down(key); }, dt);
    if (hit('Q'))
        feed.quality();
    if (hit('P'))
        feed.fps = feed.fps == 0 ? 12 : feed.fps == 12 ? 24 : feed.fps == 24 ? 30 : 0;
    if (hit(VK_HOME) || hit('G') || hit('C')) {
        feed.custom = feed.orbit = false;
        feed.center();
        feed.pitch = .3844f;
        feed.yaw = hit('C') ? .7854f : 0;
        feed.zoom = hit('G') ? .72f : 1.f;
    }
    if (hit('R')) {
        feed.custom = false;
        feed.orbit = !feed.orbit;
    }
    if (hit('V')) {
        feed.freeze(frame.rows);
    }
    auto axis = [rt](int pos, int neg) {
        return int(rt->is_key_down(pos)) - int(rt->is_key_down(neg));
    };
    int yaw = axis(VK_RIGHT, VK_LEFT), pitch = axis(VK_UP, VK_DOWN), zoom = axis(VK_PRIOR, VK_NEXT);
    if (yaw || pitch || zoom) {
        feed.custom = feed.orbit = false;
        feed.yaw += yaw * dt;
        feed.pitch = std::clamp(feed.pitch + pitch * dt, -.2f, 1.54f);
        feed.zoom = std::clamp(feed.zoom + zoom * dt, .4f, 4.f);
    }
}
void controls(effect_runtime *rt, int map, float dt) {
    studioControls(rt, map, dt, [rt](bool save, const char *section, const char *key, char *text, size_t length) {
#ifdef SKYLINE_NATIVE
        return rt->transfer(save, section, key, text, length);
#else
        if (save) {
            reshade::set_config_value(rt, section, key, static_cast<const char *>(text));
            return true;
        }
        return reshade::get_config_value(rt, section, key, text, &length);
#endif
    }, info);
}
void end(effect_runtime *rt) {
#ifdef SKYLINE_NATIVE
    if (!owner)
#else
    if (!owner || rt->get_device()->get_native() != reinterpret_cast<uintptr_t>(owner))
#endif
        return;
    DWORD now = GetTickCount();
    bool report = rt->is_key_down(VK_CONTROL) && rt->is_key_pressed(VK_F10);
    if (report)
        enabled = !enabled;
    bool toggle = rt->is_key_down(VK_CONTROL) && rt->is_key_pressed(VK_F11);
    if (toggle) {
        broadcast = !broadcast;
        // The toggle frame still carries the previous state. Log again once a
        // capture and a display frame have had a chance to run.
        feedCheck = broadcast ? 3 : 0;
    }
    const bool checkFeed = feedCheck && --feedCheck == 0;
    int count = frame.draws, map = frame.code;
    float dt = last ? std::min(.1f, (now - last) * .001f) : .016f;
    controls(rt, map, dt);
    bool read = frame.finish(dt);
    if (!last || report || toggle || checkFeed || (map && map != previousMap) || now / 5000 != last / 5000) {
        char msg[1024];
        const auto &a = feed.sources[0], &b = feed.sources[1];
        const auto *rig = map >= 2 && map <= 6 ? &studio.rigs[map - 2] : nullptr;
        std::snprintf(msg, sizeof(msg),
                      "Skyline Contact | enabled=%d map=%d skin=%d draws=%d depth=%d contacts=%d "
                      "feed=%d actors=%d triangles=%u vs=%u live=%u bones=%u "
                      "candidate=%u sampled=%u mesh=%u ropes=%u bound=%u paintSwap=%u paintMissing=%u arenaDepthFix=%u "
                      "camera=%d sceneDraws=%u depthOnly=%u panelTries=%u displayed=%d "
                      "actorWvp=%u actorFailed=%u actorMiss=%u material=game flipped=%u stencil=%u "
                      "canvas=%u floor=%u strict=%u zfmt=%u zGap=%.8g light=%d dim=%d spot=%d "
                      "rt0=%u/%u/%u/%u/%u rt1=%u/%u/%u/%u/%u selected=%d extra=%u",
                      int(enabled), map, skinCount, count, int(read), frame.contacts,
                      int(broadcast), feed.actors, detection.triangles, detection.shaders,
                      detection.live, detection.bodies, probe.candidates, probe.samples,
                      probe.matched, probe.ropes, probe.bound, probe.redirected, probe.missing, probe.depthRepairs,
                      feed.live, feed.sceneDraws, feed.skippedDepth, feed.panelAttempts, int(feed.shown),
                      feed.actorNamed, feed.actorFailed, feed.actorMiss, feed.flipped, feed.stencilDraws,
                      detection.canvas, detection.floors, detection.strict, detection.format, detection.gap,
                      rig ? rig->light : -1, rig ? rig->dim : -1, rig ? rig->spot : -1,
                      a.format, a.arena, a.bodies, a.textured, a.samples,
                      b.format, b.arena, b.bodies, b.textured, b.samples,
                      feed.sceneDraws ? int(feed.preferAlternate()) : -1, feed.ignored);
        info(msg);
    }
    if (!enabled && (!map || studio.rigs[map - 2].spot != 2))
        frame.release();
    if (broadcast) {
        feed.finish();
        feed.schedule(dt);
    } else
        feed.clear();
    // The D3D9 driver may reuse a released shader address across frames.
    // Keep the cache within each frame, including when no map was recognized.
    kinds.clear();
    probe.finish(map);
    previousMap = map;
    detection = {};
    last = now;
    skinCount = 0;
}
#ifndef SKYLINE_NATIVE
void lost(swapchain *chain, bool) {
    if (chain->get_device()->get_native() == reinterpret_cast<uintptr_t>(owner))
        reset();
}
void gone(device *dev) {
    if (dev->get_native() == reinterpret_cast<uintptr_t>(owner))
        reset();
}
// D3D9 write-only buffers cannot be read back with D3DLOCK_READONLY.
// Snapshot just the first vertex while the game still owns an upload.
void created(device *dev, const resource_desc &desc, const subresource_data *, resource_usage,
             resource res) {
    if (dev->get_api() != device_api::d3d9 || desc.type != resource_type::buffer ||
        (desc.usage & resource_usage::vertex_buffer) == resource_usage::undefined ||
        desc.buffer.size < 128 || desc.buffer.size > 65536u * 128)
        return;
    std::lock_guard<std::mutex> lock(probe.guard);
    if (probe.sizes.size() < 16384)
        probe.sizes[res.handle] = desc.buffer.size;
}
void mapped(device *dev, resource res, uint64_t offset, uint64_t bytes, map_access access,
            void **data) {
    if (dev->get_api() != device_api::d3d9 || access == map_access::read_only || offset)
        return;
    std::lock_guard<std::mutex> lock(probe.guard);
    auto size = probe.sizes.find(res.handle);
    if (size == probe.sizes.end())
        return;
    probe.forget(res.handle);
    if (!data || !*data || probe.uploads.size() >= 512)
        return;
    if (!bytes || bytes > size->second)
        bytes = size->second;
    if (bytes >= sizeof(skyline::MeshProbe::Prefix))
        probe.uploads[res.handle] = {*data, size_t(bytes)};
}
void unmapped(device *dev, resource res) {
    if (dev->get_api() != device_api::d3d9)
        return;
    std::lock_guard<std::mutex> lock(probe.guard);
    probe.unmap(res.handle);
}
void released(device *dev, resource res) {
    if (dev->get_api() != device_api::d3d9)
        return;
    std::lock_guard<std::mutex> lock(probe.guard);
    probe.forget(res.handle);
    probe.sizes.erase(res.handle);
}
void pipeline_gone(device *dev, pipeline object) {
    if (dev->get_native() == reinterpret_cast<uintptr_t>(owner)) {
        auto *vs = reinterpret_cast<IDirect3DVertexShader9 *>(object.handle);
        kinds.erase(vs);
        probe.cameras.erase(vs);
    }
}
#endif
} // namespace
#if !defined(SKYLINE_TEST) && !defined(SKYLINE_NATIVE)
#define BIND(action)                                                                               \
    action<addon_event::bind_pipeline_states>(states);                                             \
    action<addon_event::init_resource>(created);                                                   \
    action<addon_event::map_buffer_region>(mapped);                                                \
    action<addon_event::unmap_buffer_region>(unmapped);                                            \
    action<addon_event::destroy_resource>(released);                                               \
    action<addon_event::draw>(draw);                                                               \
    action<addon_event::draw_indexed>(indexed);                                                    \
    action<addon_event::reshade_present>(end);                                                     \
    action<addon_event::destroy_pipeline>(pipeline_gone);                                          \
    action<addon_event::destroy_swapchain>(lost);                                                  \
    action<addon_event::destroy_device>(gone)
extern "C" __declspec(dllexport) bool AddonInit(HMODULE mod, HMODULE host) {
    if (!reshade::register_addon(mod, host))
        return false;
    BIND(register_event);
    return true;
}
extern "C" __declspec(dllexport) void AddonUninit(HMODULE mod, HMODULE host) {
    BIND(unregister_event);
    reset();
    reshade::unregister_addon(mod, host);
}
#endif
