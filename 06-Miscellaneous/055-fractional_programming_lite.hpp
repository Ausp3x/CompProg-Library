#pragma once
#include "../01-Core/01-template.hpp"

// T: NA; M: O(k)
// D: k = items.size(); N: den = num = 0 without items
struct FractionalSelectionLite {
    // num = the sum of a over items; den = the sum of b
    lng num, den;
    // items = the chosen indices, increasing
    vector<int> items;

    template<typename Out> friend void debugView(const FractionalSelectionLite &s, Out &out) {
        out("num", s.num); out("den", s.den); out("items", s.items);}
};

inline const ulng rndLite = ulng(std::chrono::steady_clock::now().time_since_epoch().count());
// T: O(n * log(n + 1)) expected; M: O(n)
// D: sums of abs(a[i]) and of b[i] < 2^62, b[i] > 0, k in [1, n]; R: k items of largest num / den, for any seed
template<typename T>
FractionalSelectionLite zeroOneFractionalSelectLite(const vector<T> &a, const vector<T> &b, int k, ulng seed = rndLite) {
    std::mt19937_64 rng(seed);
    int n = int(min(a.size(), b.size())); // guard
    lll sa = 0, sv = 0, sw = 0;
    for (int i = 0; i < n; ++i) { sa += abs(lll(a[i])); sv += a[i]; sw += b[i]; }
    bool ok = a.size() == b.size() && 1 <= k && k <= n && sa < lll(1) << 62 && sw < lll(1) << 62
              && std::ranges::all_of(b, [](T x) { return x > 0; });
    assert(ok);
    int need = ok ? k : 0; // guard
    auto below = [](pair<lng, lng> x, pair<lng, lng> y) { return lll(x.first) * y.second < lll(y.first) * x.second; };
    pair<lng, lng> lo{lng(sv), lng(sw)}, hi{1, 0};
    lng num = 0, den = 0;
    vector<int> live(n), taken, cls(n), z, ord;
    vector<lll> key(n);
    iota(live.begin(), live.end(), 0);
    auto test = [&](pair<lng, lng> t) {
        for (int j : live) { key[j] = lll(t.second) * a[j] - lll(t.first) * b[j]; }
        ord = live;
        std::nth_element(ord.begin(), ord.begin() + need, ord.end(), [&](int x, int y) { return key[x] > key[y]; });
        lll f = lll(t.second) * num - lll(t.first) * den;
        lng x = num, y = den;
        for (int j = 0; j < need; ++j) { f += key[ord[j]]; x += a[ord[j]]; y += b[ord[j]]; }
        if (f > 0) { lo = {x, y}; }
        else if (f < 0) { hi = t; }
        else {
            taken.insert(taken.end(), ord.begin(), ord.begin() + need);
            num = x; den = y; need = 0;}};
    for (int step = 0; step < 8 && 0 < need && need < n; ++step) { test(lo); } // guard
    while (0 < need && need < int(live.size())) {
        int i = live[rng() % live.size()];
        auto cross = [&](int j) {
            lng c = lng(a[j]) - lng(a[i]), d = lng(b[j]) - lng(b[i]);
            return d > 0 ? pair(c, d) : pair(-c, -d);};
        auto side = [&](int j) {
            int up = b[j] < b[i] ? 1 : -1;
            return b[j] == b[i] ? (a[j] > a[i] ? 1 : a[j] < a[i] ? -1 : 2) : !below(lo, cross(j)) ? up : !below(cross(j), hi) ? -up : 0;};
        z.clear();
        for (int j : live) {
            cls[j] = side(j);
            if (!cls[j]) { z.push_back(j); }}
        while (need && 32 * z.size() > live.size()) {
            auto mid = z.begin() + int(z.size()) / 2;
            std::nth_element(z.begin(), mid, z.end(), [&](int x, int y) { return below(cross(x), cross(y)); });
            test(cross(*mid));
            z.erase(std::remove_if(z.begin(), z.end(), [&](int j) { return (cls[j] = side(j)) != 0; }), z.end());}
        if (!need) { break; }
        int up = 0, down = 0, same = 0, drop = int(live.size()) - need, len = 0;
        for (int j : live) { up += cls[j] == 1; down += cls[j] == -1; same += cls[j] == 2; }
        bool out = up + same >= need, in = !out && down + same >= drop;
        int spare = out ? min(same, up + same - need) : in ? min(same, down + same - drop) : 0;
        for (int j : live) {
            bool twin = cls[j] == 2 && spare > 0;
            spare -= twin;
            if (out && (cls[j] == -1 || twin)) { continue; }
            if (in && (cls[j] == 1 || twin)) { taken.push_back(j); num += a[j]; den += b[j]; --need; }
            else { live[len++] = j; }}
        live.resize(len);}
    if (need) {
        for (int j : live) { taken.push_back(j); num += a[j]; den += b[j]; }}
    sort(taken.begin(), taken.end());
    return {num, den, taken};}
