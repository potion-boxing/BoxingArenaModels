#pragma once
#include <cmath>
#include <algorithm>
#include <cstring>

namespace skyline {
struct Point {
    float x, y, z;
};
struct Load {
    float s, push, z, w;
};
struct Solver {
    Load target[32]{}, motion[32]{};
    int scene = 0;
    void begin(int code) {
        if (scene != code)
            *this = Solver{};
        scene = code;
        std::memset(target, 0, sizeof(target));
    }
    void sample(Point p) {
        if (!scene || !std::isfinite(p.x + p.y + p.z) || p.y < 1.6f || p.y > 18.2f)
            return;
        const float scale = (scene & 1) ? 1.6f / 1.3f : 1.f;
        for (int ring = 0; ring < (scene >= 4 ? 2 : 1); ring++) {
            float x = p.x - 113 * ring;
            for (int side = 0; side < 4; side++) {
                float s = side % 2 ? x : p.z;
                float d = (side % 2 ? p.z : x) * ((side == 0 || side == 3) ? 1.f : -1.f) - 30.75f;
                if (std::abs(s) > 28.7f || d < -.6f || d > 5.8f)
                    continue;
                for (int tier = 0; tier < 4; tier++) {
                    float h = std::abs(p.y - (4 + 3 * tier) * scale);
                    if (h > .85f)
                        continue;
                    float force = std::min(6.f, (d + .6f) * (1 - h * h / 0.7225f));
                    Load &a = target[ring * 16 + side * 4 + tier];
                    if (force > a.push)
                        a = {s, force, 0, 0};
                }
            }
        }
    }
    int advance(float seconds) {
        int count = 0;
        for (int i = 0; i < 32; i++) {
            auto &a = motion[i];
            const auto &b = target[i];
            float t = 1 - std::exp(-std::clamp(seconds, .001f, .1f) * (b.push > a.push ? 38.f : 14.f));
            if (b.push > .001f) {
                a.s += (b.s - a.s) * (a.push < .01f ? 1.f : t);
                count++;
            }
            a.push += (b.push - a.push) * t;
            if (a.push < .001f)
                a = {};
        }
        return count;
    }
};

// Shader constants c0..c3 are the columns of row-vector WVP.
// Invert its transpose to recover points in the map's original XP5 units.
struct Inverse {
    double m[4][8]{};
    bool set(const float *rows) {
        for (int i = 0; i < 4; i++)
            for (int j = 0; j < 8; j++)
                m[i][j] = j < 4 ? rows[i * 4 + j] : double(j == 4 + i);
        for (int i = 0; i < 4; i++) {
            int best = i;
            for (int j = i + 1; j < 4; j++)
                if (std::abs(m[j][i]) > std::abs(m[best][i]))
                    best = j;
            if (std::abs(m[best][i]) < 1e-11)
                return false;
            std::swap(m[i], m[best]);
            double k = m[i][i];
            for (auto &v : m[i])
                v /= k;
            for (int j = 0; j < 4; j++)
                if (j != i) {
                    double f = m[j][i];
                    for (int t = 0; t < 8; t++)
                        m[j][t] -= f * m[i][t];
                }
        }
        return true;
    }
    Point point(float x, float y, float z) const {
        double p[4];
        for (int i = 0; i < 4; i++)
            p[i] = m[i][4] * x + m[i][5] * y + m[i][6] * z + m[i][7];
        if (std::abs(p[3]) < 1e-10)
            return {};
        return {float(p[0] / p[3]), float(p[1] / p[3]), float(p[2] / p[3])};
    }
};
} // namespace skyline
