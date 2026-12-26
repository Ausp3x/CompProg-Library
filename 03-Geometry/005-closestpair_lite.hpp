#pragma once
#include "../01-Core/01-template.hpp"


// --- POINT TYPES ---

// T: O(1); M: O(1)
// D: T int, lng, lll or floating, sums and products of two coordinates fit T
template<typename T> struct PLite {
    T x, y;
    PLite operator+(PLite p) const { return {x + p.x, y + p.y}; }
    PLite operator-(PLite p) const { return {x - p.x, y - p.y}; }
    PLite operator*(T k) const { return {x * k, y * k}; }
    PLite operator/(T k) const { return {x / k, y / k}; }
    bool operator==(const PLite &) const = default;
    bool operator<(PLite p) const { return x != p.x ? x < p.x : y < p.y; }
    T dot(PLite p) const { return x * p.x + y * p.y; }
    T cross(PLite p) const { return x * p.y - y * p.x; }
    template<typename O> friend void debugView(const PLite &p, O &out) { out("x", p.x); out("y", p.y); }
};

// T: O(1); M: O(1)
// D: T int, lng, lll or floating, sums and products of two coordinates fit T
template<typename T> struct P3Lite {
    T x, y, z;
    P3Lite operator+(P3Lite p) const { return {x + p.x, y + p.y, z + p.z}; }
    P3Lite operator-(P3Lite p) const { return {x - p.x, y - p.y, z - p.z}; }
    P3Lite operator*(T k) const { return {x * k, y * k, z * k}; }
    P3Lite operator/(T k) const { return {x / k, y / k, z / k}; }
    bool operator==(const P3Lite &) const = default;
    bool operator<(P3Lite p) const { return x != p.x ? x < p.x : y != p.y ? y < p.y : z < p.z; }
    T dot(P3Lite p) const { return x * p.x + y * p.y + z * p.z; }
    P3Lite cross(P3Lite p) const { return {y * p.z - z * p.y, z * p.x - x * p.z, x * p.y - y * p.x}; }
    template<typename O> friend void debugView(const P3Lite &p, O &out) { out("x", p.x); out("y", p.y); out("z", p.z); }
};


// --- CLOSEST PAIRS ---

// E: b = min(b, {the squared distance of p[i] and p[j], {min(i, j), max(i, j)}})
template<typename P, typename T> void closestUpdateLite(const vector<P> &p, pair<T, pair<int, int>> &b, int i, int j) {
    P d = p[i] - p[j];
    b = min(b, pair{d.dot(d), pair{min(i, j), max(i, j)}});}

// D: n >= 2; R: the ids in (point, id) order; E: b = the best of the pair 0, 1 and the pairs of equal neighbours
template<typename P, typename T> vector<int> closestSortLite(const vector<P> &p, pair<T, pair<int, int>> &b) {
    int n = int(p.size());
    vector<int> id(n); iota(id.begin(), id.end(), 0);
    sort(id.begin(), id.end(), [&](int i, int j) { return p[i] == p[j] ? i < j : p[i] < p[j]; });
    b = {(p[1] - p[0]).dot(p[1] - p[0]), {0, 1}};
    for (int i = 1; i < n; ++i) {
        if (p[id[i - 1]] == p[id[i]]) { closestUpdateLite(p, b, id[i - 1], id[i]); }}
    return id;}

// T: O(n * log(n)); M: O(n)
// D: squared distances fit T; R: {squared distance, {i, j}}, i < j, smallest ids on ties; N: {0, {-1, -1}} for n < 2
template<typename T> pair<T, pair<int, int>> closestPairLite(const vector<PLite<T>> &p) {
    int n = int(p.size());
    if (n < 2) { return {0, {-1, -1}}; }
    pair<T, pair<int, int>> b;
    vector<int> id = closestSortLite(p, b), tmp(n);
    if (b.first == 0) { return b; }
    auto by_y = [&](int i, int j) { return p[i].y < p[j].y; };
    auto rec = [&](auto &&rec, int l, int r) -> void {
        if (r - l <= 3) {
            for (int i = l; i < r; ++i) {
                for (int j = i + 1; j < r; ++j) { closestUpdateLite(p, b, id[i], id[j]); }}
            sort(id.begin() + l, id.begin() + r, by_y);
            return;}
        int m = (l + r) / 2; T x = p[id[m]].x;
        rec(rec, l, m); rec(rec, m, r);
        std::inplace_merge(id.begin() + l, id.begin() + m, id.begin() + r, by_y);
        int k = 0;
        for (int i = l; i < r; ++i) {
            int a = id[i]; T dx = p[a].x - x;
            if (dx * dx > b.first) { continue; }
            for (int j = k - 1; j >= 0 && (p[a].y - p[tmp[j]].y) * (p[a].y - p[tmp[j]].y) <= b.first; --j) {
                closestUpdateLite(p, b, a, tmp[j]);}
            tmp[k++] = a;}};
    rec(rec, 0, n);
    return b;}

// R: the best pair over all pairs; N: {0, {-1, -1}} for n < 2
template<typename T, typename P> pair<T, pair<int, int>> closestNaiveLite(const vector<P> &p) {
    int n = int(p.size());
    if (n < 2) { return {0, {-1, -1}}; }
    pair<T, pair<int, int>> b{(p[1] - p[0]).dot(p[1] - p[0]), {0, 1}};
    for (int j = 2; j < n; ++j) {
        for (int i = 0; i < j; ++i) { closestUpdateLite(p, b, i, j); }}
    return b;}

// T: O(n^2); M: O(1)
// D: as closestPairLite; R: as closestPairLite
template<typename T> pair<T, pair<int, int>> closestPairNaiveLite(const vector<PLite<T>> &p) { return closestNaiveLite<T>(p); }

// T: O(n * log(n)); M: O(n)
// D: integral T, as closestPairLite, coordinates +- sqrt(squared distance) + 1 fit T; R: as closestPairLite
template<typename T> pair<T, pair<int, int>> closestPairSimpleLite(const vector<PLite<T>> &p) {
    int n = int(p.size());
    if (n < 2) { return {0, {-1, -1}}; }
    pair<T, pair<int, int>> b;
    vector<int> id = closestSortLite(p, b);
    if (b.first == 0) { return b; }
    sort(id.begin(), id.end(), [&](int i, int j) { return p[i].y < p[j].y; });
    map<PLite<T>, int> s;
    for (int k = 0, j = 0; k < n; ++k) {
        PLite<T> q = p[id[k]]; T w = T(std::sqrt(static_cast<long double>(b.first))) + 1;
        for (; p[id[j]].y <= q.y - w; ++j) { s.erase(p[id[j]]); }
        for (auto it = s.lower_bound({q.x - w, q.y}); it != s.end() && it->first.x <= q.x + w; ++it) {
            closestUpdateLite(p, b, it->second, id[k]);}
        s[q] = id[k];}
    return b;}

inline const ulng rndLite = ulng(std::chrono::steady_clock::now().time_since_epoch().count());

// T: O(n) expected; M: O(n)
// D: integral T, as closestPairLite; R: as closestPairLite for every seed, which affects only the time
template<typename T> pair<T, pair<int, int>> closestPairRandomizedLite(const vector<PLite<T>> &p, ulng seed = rndLite) {
    int n = int(p.size());
    if (n < 2) { return {0, {-1, -1}}; }
    std::mt19937_64 rng(seed);
    pair<T, pair<int, int>> b{(p[1] - p[0]).dot(p[1] - p[0]), {0, 1}};
    for (int k = 0; k < n; ++k) {
        int i = int(rng() % ulng(n)), j = int(rng() % ulng(n - 1));
        closestUpdateLite(p, b, i, j + (j >= i));}
    bool single = b.first == 0;
    T s = single ? 1 : T(std::sqrt(static_cast<long double>(b.first))), x0 = p[0].x, y0 = p[0].y;
    for (auto q : p) { x0 = min(x0, q.x); y0 = min(y0, q.y); }
    int m = int(std::bit_ceil(2 * ulng(n)));
    ulng salt = rng();
    vector<PLite<T>> key(m);
    vector<int> head(m, -1), next(n);
    auto mix = [](ulng x) {
        x = (x ^ x >> 30) * 0xbf58476d1ce4e5b9ULL; x = (x ^ x >> 27) * 0x94d049bb133111ebULL;
        return x ^ x >> 31;};
    auto find = [&](PLite<T> c) {
        int h = int(mix(mix(ulng(c.x) + salt) + ulng(c.y)) & ulng(m - 1));
        while (head[h] >= 0 && key[h] != c) { h = (h + 1) & (m - 1); }
        return h;};
    for (int i = n - 1; i >= 0; --i) {
        PLite<T> c{(p[i].x - x0) / s, (p[i].y - y0) / s};
        int h = find(c); key[h] = c; next[i] = std::exchange(head[h], i);}
    for (int h = 0; h < m; ++h) {
        if (head[h] < 0) { continue; }
        if (single) {
            if (next[head[h]] >= 0) { closestUpdateLite(p, b, head[h], next[head[h]]); }
            continue;}
        for (int i = head[h]; i >= 0; i = next[i]) {
            for (int j = next[i]; j >= 0; j = next[j]) { closestUpdateLite(p, b, i, j); }}
        for (auto [dx, dy] : {pair{1, -1}, {1, 0}, {1, 1}, {0, 1}}) {
            int e = find(key[h] + PLite<T>{dx, dy});
            for (int i = head[h]; i >= 0; i = next[i]) {
                for (int j = head[e]; j >= 0; j = next[j]) { closestUpdateLite(p, b, i, j); }}}}
    return b;}

// T: O(n * log(n)); M: O(n)
// D: floating T, squared distances finite, 0 or normal; R: the ids of closestPairLite(p); N: {-1, -1} for n < 2
template<typename T> pair<int, int> closestPairApproxLite(const vector<PLite<T>> &p) { return closestPairLite(p).second; }


// --- CLOSEST PAIRS IN SPACE ---

// T: O(n * log(n)); M: O(n)
// D: integral T, as closestPairLite over three axes; R: as closestPairLite
template<typename T> pair<T, pair<int, int>> closestPair3Lite(const vector<P3Lite<T>> &p) {
    int n = int(p.size());
    if (n < 2) { return {0, {-1, -1}}; }
    pair<T, pair<int, int>> b;
    vector<int> ys = closestSortLite(p, b), zs = ys, row(n), pos(n), slab(n);
    if (b.first == 0) { return b; }
    vector<T> key(n);
    auto by_y = [&](int i, int j) { return p[i].y < p[j].y; };
    auto by_z = [&](int i, int j) { return p[i].z < p[j].z; };
    auto rec = [&](auto &&rec, int l, int r) -> void {
        if (r - l <= 3) {
            for (int i = l; i < r; ++i) {
                for (int j = i + 1; j < r; ++j) { closestUpdateLite(p, b, ys[i], ys[j]); }}
            sort(ys.begin() + l, ys.begin() + r, by_y); sort(zs.begin() + l, zs.begin() + r, by_z);
            return;}
        int m = (l + r) / 2; T x = p[ys[m]].x;
        rec(rec, l, m); rec(rec, m, r);
        std::inplace_merge(ys.begin() + l, ys.begin() + m, ys.begin() + r, by_y);
        std::inplace_merge(zs.begin() + l, zs.begin() + m, zs.begin() + r, by_z);
        T d = b.first, s = T(std::sqrt(static_cast<long double>(d)));
        auto in = [&](int a) { return (p[a].x - x) * (p[a].x - x) <= d; };
        int rows = 0;
        for (int i = l; i < r; ++i) {
            int a = ys[i];
            if (!in(a)) { continue; }
            if (!rows || key[rows - 1] != p[a].y / s) { key[rows] = p[a].y / s; pos[rows++] = 0; }
            row[a] = rows - 1; ++pos[rows - 1];}
        for (int t = 0, sum = 0; t < rows; ++t) { sum += std::exchange(pos[t], sum); }
        for (int i = l; i < r; ++i) {
            if (in(zs[i])) { slab[pos[row[zs[i]]]++] = zs[i]; }}
        for (int t = 0; t < rows; ++t) {
            int lo = t ? pos[t - 1] : 0, j0 = t && key[t - 1] + 1 == key[t] ? (t > 1 ? pos[t - 2] : 0) : lo;
            for (int i = lo; i < pos[t]; ++i) {
                int a = slab[i];
                for (int j = i - 1; j >= lo && (p[a].z - p[slab[j]].z) * (p[a].z - p[slab[j]].z) <= b.first; --j) {
                    closestUpdateLite(p, b, a, slab[j]);}
                while (j0 < lo && p[slab[j0]].z < p[a].z - s) { ++j0; }
                for (int j = j0; j < lo && p[slab[j]].z <= p[a].z + s; ++j) { closestUpdateLite(p, b, a, slab[j]); }}}};
    rec(rec, 0, n);
    return b;}

// T: O(n^2); M: O(1)
// D: as closestPair3Lite; R: as closestPair3Lite
template<typename T> pair<T, pair<int, int>> closestPair3NaiveLite(const vector<P3Lite<T>> &p) { return closestNaiveLite<T>(p); }


// --- SMALLEST TRIANGLES ---

// R: {the computed perimeter of the sorted triple i, j, k in long double, the triple}
template<typename T> pair<long double, array<int, 3>> trianglePerimeterLite(const vector<PLite<T>> &p, int i, int j, int k) {
    array<int, 3> t{i, j, k}; sort(t.begin(), t.end());
    auto d = [&](int u, int v) {
        return std::hypot(static_cast<long double>(p[u].x) - p[v].x, static_cast<long double>(p[u].y) - p[v].y);};
    return {d(t[0], t[1]) + d(t[1], t[2]) + d(t[0], t[2]), t};}

// T: O(n * log(n)); M: O(n)
// D: T integral of 64 bits at most or floating, finite; R: increasing ids, least computed perimeter; N: {-1, -1, -1}
template<typename T> array<int, 3> minimumPerimeterTriangleApproxLite(const vector<PLite<T>> &p) {
    int n = int(p.size());
    if (n < 3) { return {-1, -1, -1}; }
    vector<int> id(n), tmp(n); iota(id.begin(), id.end(), 0);
    sort(id.begin(), id.end(), [&](int i, int j) { return p[i] == p[j] ? i < j : p[i] < p[j]; });
    auto b = trianglePerimeterLite(p, 0, 1, 2);
    auto update = [&](int i, int j, int k) { b = min(b, trianglePerimeterLite(p, i, j, k)); };
    for (int i = 2; i < n; ++i) {
        if (p[id[i - 2]] == p[id[i]]) { update(id[i - 2], id[i - 1], id[i]); }}
    if (b.first == 0) { return b.second; }
    auto by_y = [&](int i, int j) { return p[i].y < p[j].y; };
    auto dy = [&](int i, int j) { return static_cast<long double>(p[j].y) - p[i].y; };
    auto half = [&] { return b.first / 2 * (1 + 0x1p-40L); };
    auto rec = [&](auto &&rec, int l, int r) -> void {
        if (r - l < 6) {
            for (int i = l; i < r; ++i) {
                for (int j = i + 1; j < r; ++j) {
                    for (int k = j + 1; k < r; ++k) { update(id[i], id[j], id[k]); }}}
            sort(id.begin() + l, id.begin() + r, by_y);
            return;}
        int m = (l + r) / 2; long double x = p[id[m]].x;
        rec(rec, l, m); rec(rec, m, r);
        std::inplace_merge(id.begin() + l, id.begin() + m, id.begin() + r, by_y);
        int e = 0;
        for (int i = l; i < r; ++i) {
            if (abs(p[id[i]].x - x) <= half()) { tmp[e++] = id[i]; }}
        for (int i = 0; i < e; ++i) {
            for (int j = i + 1; j < e && dy(tmp[i], tmp[j]) <= half(); ++j) {
                for (int k = j + 1; k < e && dy(tmp[i], tmp[k]) <= half(); ++k) { update(tmp[i], tmp[j], tmp[k]); }}}};
    rec(rec, 0, n);
    return b.second;}

// T: O(n^3); M: O(1)
// D: as minimumPerimeterTriangleApproxLite; R: as minimumPerimeterTriangleApproxLite
template<typename T> array<int, 3> minimumPerimeterTriangleApproxNaiveLite(const vector<PLite<T>> &p) {
    int n = int(p.size());
    if (n < 3) { return {-1, -1, -1}; }
    auto b = trianglePerimeterLite(p, 0, 1, 2);
    for (int k = 2; k < n; ++k) {
        for (int j = 1; j < k; ++j) {
            for (int i = 0; i < j; ++i) { b = min(b, trianglePerimeterLite(p, i, j, k)); }}}
    return b.second;}
