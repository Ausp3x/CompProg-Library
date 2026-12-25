#pragma once
#include "../01-Core/01-template.hpp"
#include "002-customhash.hpp"

// T: O(log(A * B + 2) * oracle); M: O(1)
// D: q > 0, p / q <= the optimum, oracle(p, q) = {N, D} of top q * N - p * D, abs(N) <= A, 0 < D <= B; R: an optimum
template<typename F>
pair<lng, lng> dinkelbach(F oracle, lng p, lng q) {
    assert(q > 0);
    for (int calls = 1;; ++calls) {
        auto [n, d] = oracle(p, q);
        lll v = lll(q) * n - lll(p) * d;
        assert(d > 0 && v >= 0 && (!v || calls < 256));
        if (d <= 0 || v <= 0 || calls >= 256) { return {n, d}; } // guard
        p = n; q = d;}}

// T: NA; M: O(k)
// D: k = items.size(); N: den = num = 0 without items
struct FractionalSelection {
    // num = the sum of a over items; den = the sum of b
    lng num, den;
    // items = the chosen indices, increasing
    vector<int> items;

    friend ostream &operator<<(ostream &os, const FractionalSelection &s) {
        os << s.num << ' ' << s.den;
        for (int i : s.items) { os << ' ' << i; }
        return os;}
    template<typename Out> friend void debugView(const FractionalSelection &s, Out &out) {
        out("num", s.num); out("den", s.den); out("items", s.items);}
};

// T: O(n * log(n + 1)) expected; M: O(n)
// D: sums of abs(a[i]) and of b[i] < 2^62, b[i] > 0, k in [1, n]; R: k items of largest num / den, for any seed
inline FractionalSelection zeroOneFractionalSelect(const vector<lng> &a, const vector<lng> &b, int k, ulng seed = CustomHash::rnd) {
    int n = int(min(a.size(), b.size())); // guard
    lll sa = 0, sv = 0, sw = 0;
    for (int i = 0; i < n; ++i) { sa += abs(lll(a[i])); sv += a[i]; sw += b[i]; }
    bool ok = a.size() == b.size() && 1 <= k && k <= n && sa < lll(1) << 62 && sw < lll(1) << 62
              && std::ranges::all_of(b, [](lng x) { return x > 0; });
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
        int i = live[CustomHash::splitMix64(seed++) % live.size()];
        auto cross = [&](int j) { lng d = b[j] - b[i]; return d > 0 ? pair(a[j] - a[i], d) : pair(a[i] - a[j], -d); };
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

// T: O(n * need * log(A * B + 2)); M: O(n * need)
// D: A = sum of abs(a[i]), B = of b[i], A, B < 2^62, b > 0, 0 < need < INT_MAX; R: best ratio, den >= need; N: den = 0
inline FractionalSelection ratioKnapsack(const vector<lng> &a, const vector<lng> &b, int need) {
    int n = int(min(a.size(), b.size())); // guard
    lll p = 0, q = 0, sa = 0;
    for (int i = 0; i < n; ++i) { p += a[i]; q += b[i]; sa += abs(lll(a[i])); }
    bool ok = a.size() == b.size() && 1 <= need && need < INT_MAX && sa < lll(1) << 62 && q < lll(1) << 62
              && std::ranges::all_of(b, [](lng x) { return x >= 1; });
    assert(ok);
    if (!ok || q < need) { return {0, 0, {}}; } // guard
    constexpr lll NONE = -(lll(1) << 126);
    vector<lll> dp(need + 1);
    vector<vector<int>> from(n, vector<int>(need + 1));
    vector<int> best;
    auto oracle = [&](lng s, lng t) {
        fill(dp.begin(), dp.end(), NONE); dp[0] = 0;
        for (int i = 0; i < n; ++i) {
            lll key = lll(t) * a[i] - lll(s) * b[i];
            fill(from[i].begin(), from[i].end(), -1);
            for (int c = need; c >= 0; --c) {
                int to = int(min(lng(need), c + b[i]));
                if (dp[c] != NONE && dp[c] + key > dp[to]) { dp[to] = dp[c] + key; from[i][to] = c; }}}
        best.clear(); lng x = 0, y = 0;
        for (int i = n - 1, c = need; i >= 0; --i) {
            if (from[i][c] >= 0) { best.push_back(i); x += a[i]; y += b[i]; c = from[i][c]; }}
        return pair(x, y);};
    auto [num, den] = dinkelbach(oracle, lng(p), lng(q));
    reverse(best.begin(), best.end());
    return {num, den, best};}
