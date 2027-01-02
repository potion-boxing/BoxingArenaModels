#pragma once
#include <array>
#include <cstdio>
#include "Capture.hpp"

namespace skyline {
struct Rig {
    std::array<Load, 96> handles{};
    std::array<Load, 32> held{};
    bool holding = false;
    bool hold(const Solver &solver, int map) {
        if (solver.scene != map || map < 2 || map > 5) return false;
        for (auto v : solver.motion)
            if (v.push > 0) {
                std::memcpy(held.data(), solver.motion, sizeof(solver.motion));
                return holding = true;
            }
        return false;
    }
    float scale = 1;
    int light = 0, spot = 0, entrance = 0, dim = 0;
    float radius = 16, power = .7f;

    static constexpr std::array<float, 4> darkness{0.f, .50f, .70f, .90f};
    void cycleDimmer() {
        dim = (dim + 1) % int(darkness.size());
    }

    void uniforms(float *out, Point target) const {
        static constexpr float colors[][3] = {{0, 0, 0},
                                              {.20f, .20f, .20f},
                                              {.25f, .05f, -.18f},
                                              {-.15f, .04f, .23f},
                                              {-.79f, -.78f, -.70f}};
        std::memcpy(out, handles.data(), sizeof(handles));
        out[384] = scale - 1;
        std::memcpy(out + 385, colors[light], 12);
        out[388] = spot == 2 ? target.x : spot == 3 ? 113.f : 0;
        out[389] = spot == 2 ? target.z : 0;
        out[390] = spot ? power : 0;
        out[391] = radius;
        out[392] = darkness[dim];
        out[393] = (entrance & 1) ? power : 0;
        out[394] = (entrance & 2) ? power : 0;
        out[395] = 0;
    }
    bool changed() const {
        if (holding || light || spot || dim || entrance || scale != 1)
            return true;
        for (auto v : handles)
            if (v.push || v.z)
                return true;
        return false;
    }
    // Format each handle separately to fit the host's per-value configuration limit.
    template <class Access> bool transfer(bool save, Access access) {
        Rig work = *this;
        char key[24], text[128];
        for (int i = -1; i < 96; i++) {
            std::snprintf(key, sizeof(key), "Control%d", i + 1);
            if (save) {
                if (i < 0)
                    std::snprintf(text, sizeof(text), "%d %.8g %d %d %.8g %.8g %d %d", holding ? 3 : 2, scale, light,
                                  spot, radius, power, entrance, dim);
                else {
                    auto v = handles[i];
                    if (holding && i < 32)
                        std::snprintf(text, sizeof(text), "%.9g %.9g %.9g %.9g %.9g", v.s, v.push, v.z,
                                      held[i].s, held[i].push);
                    else
                        std::snprintf(text, sizeof(text), "%.9g %.9g %.9g", v.s, v.push, v.z);
                }
            }
            if (!access(key, text, sizeof(text)))
                return false;
            if (!save) {
                if (i < 0) {
                    int version = 0;
                    if (std::sscanf(text, "%d %f %d %d %f %f %d %d", &version, &work.scale, &work.light,
                                    &work.spot, &work.radius, &work.power, &work.entrance,
                                    &work.dim) != 8 ||
                        (version < 1 || version > 3) || (version == 1 && work.dim > 1) ||
                        work.entrance < 0 || work.entrance > 3 || work.dim < 0 || work.dim >= int(darkness.size()) ||
                        !(work.scale >= .1f && work.scale <= 20 && work.light >= 0 && work.light < 5 &&
                          work.spot >= 0 && work.spot < 4 && work.radius >= 4 && work.radius <= 48 &&
                          work.power >= 0 && work.power <= 2))
                        return false;
                    work.holding = version == 3;
                    work.held = {};
                    // Version 1 used a boolean for 94% darkness.
                    if (version == 1 && work.dim)
                        work.dim = 3;
                } else {
                    auto &v = work.handles[i];
                    if (work.holding && i < 32) {
                        auto &a = work.held[i];
                        if (std::sscanf(text, "%*f %*f %*f %f %f", &a.s, &a.push) != 2 ||
                            !(std::abs(a.s) <= 28.71f && a.push >= 0 && a.push <= 6))
                            return false;
                    }
                    if (std::sscanf(text, "%f %f %f", &v.s, &v.push, &v.z) != 3 ||
                        !(std::abs(v.s) <= 28.8f && std::abs(v.push) <= 24 && std::abs(v.z) <= 24))
                        return false;
                }
            }
        }
        if (!save)
            *this = work;
        return true;
    }
};

struct Studio {
    Rig rigs[5], history;
    bool freeMode = false;
    int current = 0, active = -1, previous = 0, slot = 1;
    float startX = 0, startY = 0, px = 1, dir = 1;
    Load origin{};
    Rig &select(int code) {
        if (current != code) {
            current = code;
            active = -1;
        }
        return rigs[code - 2];
    }
    void checkpoint() {
        previous = current;
        history = rigs[current - 2];
    }
    void undo() {
        active = -1;
        if (current && current == previous)
            std::swap(rigs[current - 2], history);
    }
    static float weight(float s, float at) {
        return std::clamp(std::min((29.4f + s) / (29.4f + at), (29.4f - s) / (29.4f - at)), 0.f, 1.f);
    }
    // Pick on the rendered curve. Ignore depth outside the D3D clip volume.
    bool pick(const Frame &f, float x, float y) {
        int code = f.code;
        if (code < 2 || code > 5)
            return false;
        Rig &r = select(code);
        active = -1;
        auto &vp = f.viewport;
        auto project = [&](Point p) -> Point {
            auto row = [&](int i) {
                auto m = f.rows + 4 * i;
                return (m[0] * p.x + m[1] * p.y + m[2] * p.z) * r.scale + m[3];
            };
            float w = row(3);
            if (w <= .0001f)
                return {0, 0, -1};
            return {vp.X + vp.Width * (1 + row(0) / w) * .5f, vp.Y + vp.Height * (1 - row(1) / w) * .5f,
                    row(2) / w};
        };
        float best = 18.f * 18, depth = 1, location = 0;
        for (int i = 0; i < (code >= 4 ? 32 : 16); i++) {
            int side = i / 4 % 4;
            float sign = side == 0 || side == 3 ? 1.f : -1.f;
            for (int j = -144; j <= 144; j++) {
                float s = j * .2f;
                auto load = r.holding ? r.held[i] : f.solver.motion[i];
                float out = sign * 30.75f, height = (4 + 3 * (i % 4)) * (code % 2 ? 1.6f / 1.3f : 1.f);
                out += sign * weight(s, load.s) * load.push;
                for (int a = i; a < 96; a += 32) {
                    auto v = r.handles[a];
                    float w = weight(s, v.s);
                    out += sign * w * v.push;
                    height += w * v.z;
                }
                Point p{(i >= 16 ? 113.f : 0.f) + (side % 2 ? s : out), height, side % 2 ? out : s};
                Point u = project(p);
                float dx = u.x - x, dy = u.y - y, d = dx * dx + dy * dy;
                if (u.z < 0 || u.z > 1 || d > best || (d == best && u.z >= depth))
                    continue;
                best = d;
                depth = u.z;
                active = i;
                location = s;
                Point up = project({p.x, p.y + 1, p.z});
                Point normal = project({p.x + (side % 2 ? 0 : sign), p.y, p.z + (side % 2 ? sign : 0)});
                px = std::max(1.f, std::hypot(up.x - u.x, up.y - u.y));
                dir = normal.x - u.x < -.2f * px ? -1.f : 1.f;
            }
        }
        if (active < 0)
            return false;
        checkpoint();
        int chosen = active;
        float nearest = 1000;
        for (int i = active; i < 96; i += 32) {
            auto v = r.handles[i];
            float score = v.push || v.z ? std::abs(v.s - location) : 2.f;
            if (score < nearest) {
                nearest = score;
                chosen = i;
            }
        }
        active = chosen;
        origin = r.handles[active];
        if (!origin.push && !origin.z)
            origin.s = location;
        startX = x;
        startY = y;
        return true;
    }
    void drag(float x, float y) {
        if (active < 0)
            return;
        auto &v = rigs[current - 2].handles[active];
        float limit = freeMode ? 24.f : 6.f, rise = freeMode ? 24.f : 1.4f;
        v = {origin.s, std::clamp(origin.push + dir * (x - startX) / px, -limit, limit),
             std::clamp(origin.z + (startY - y) / px, -rise, rise), 0};
    }
};
} // namespace skyline
