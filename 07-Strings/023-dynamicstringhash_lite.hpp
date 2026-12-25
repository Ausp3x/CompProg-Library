#pragma once
#include "../01-Core/01-template.hpp"

// D: a, b < 2^61 - 1; R: a + b modulo 2^61 - 1
inline ulng add61Lite(ulng a, ulng b) { ulng x = a + b; return x >= (1ULL << 61) - 1 ? x - ((1ULL << 61) - 1) : x; }
// D: a, b < 2^61 - 1; R: a * b modulo 2^61 - 1
inline ulng mul61Lite(ulng a, ulng b) { ulll t = ulll(a) * b; return add61Lite(ulng(t) & ((1ULL << 61) - 1), ulng(t >> 61)); }
// D: a, b < 2^61 - 1; R: a - b modulo 2^61 - 1
inline ulng sub61Lite(ulng a, ulng b) { return a >= b ? a - b : a + ((1ULL << 61) - 1) - b; }
// D: 0 < a < 2^61 - 1; R: the inverse of a modulo 2^61 - 1
inline ulng inv61Lite(ulng a) {
    ulng res = 1;
    for (ulng e = (1ULL << 61) - 3; e; e >>= 1, a = mul61Lite(a, a)) {
        if (e & 1) { res = mul61Lite(res, a); }}
    return res;}

// S: NA; U: NA; Q: O(1); M: O(1)
// D: hashes modulo 2^61 - 1, a symbol x < 2^32 has the code x + 1
struct HashMonoidLite {
    // h = the hash of the string; r = of its reverse; p = base^length
    struct S { ulng h, r, p; };
    // k = code / (base - 1) of the symbol assigned to the range if assign, else the identity
    struct F { ulng k; bool assign; };

    static S e() { return {0, 0, 1}; }
    // R: the element of the string of a, then that of b
    static S op(const S &a, const S &b) {
        return {add61Lite(mul61Lite(a.h, b.p), b.h), add61Lite(mul61Lite(b.r, a.p), a.r), mul61Lite(a.p, b.p)};}
    static S reverse(const S &a) { return {a.r, a.h, a.p}; }
    static S mapping(const F &f, const S &x) {
        if (!f.assign) { return x; }
        ulng v = mul61Lite(f.k, sub61Lite(x.p, 1));
        return {v, v, x.p};}
    static F composition(const F &f, const F &g) { return f.assign ? f : g; }
    static F id() { return {0, false}; }
};

// S: O(n); U: O(log(n + 1)); Q: O(log(n + 1)^2); M: O(n)
// D: hashes modulo 2^61 - 1, symbols < 2^32, base in [257, 2^61 - 1)
struct PointUpdateHashLite {
    ulng base;
    vector<uint> symbols;
    // powers[i] = base^i; inverses[i] = base^(-i)
    vector<ulng> powers, inverses;
    // forward = a Fenwick tree of (symbols[i] + 1) * base^(n - 1 - i); backward = one of (symbols[i] + 1) * base^i
    vector<ulng> forward, backward;

    explicit PointUpdateHashLite(const vector<uint> &s, ulng b = 2054820241022868036) : base(b), symbols(s.size()) {
        int n = size();
        powers.assign(n + 1, 1); inverses.assign(n + 1, 1);
        ulng inv = inv61Lite(base);
        for (int i = 0; i < n; ++i) { powers[i + 1] = mul61Lite(powers[i], base); inverses[i + 1] = mul61Lite(inverses[i], inv); }
        forward.assign(n + 1, 0); backward.assign(n + 1, 0);
        for (int i = 1; i <= n; ++i) {
            ulng c = ulng(symbols[i - 1] = s[i - 1]) + 1;
            forward[i] = add61Lite(forward[i], mul61Lite(c, powers[n - i]));
            backward[i] = add61Lite(backward[i], mul61Lite(c, powers[i - 1]));
            if (int j = i + (i & -i); j <= n) {
                forward[j] = add61Lite(forward[j], forward[i]); backward[j] = add61Lite(backward[j], backward[i]);}}}

    int size() const { return int(symbols.size()); }
    // D: i in [0, n); E: symbols[i] = x
    void set(int i, uint x) {
        int n = size();
        assert(0 <= i && i < n);
        if (i < 0 || i >= n) { return; } // guard
        ulng d = sub61Lite(ulng(x) + 1, ulng(symbols[i]) + 1), f = mul61Lite(d, powers[n - 1 - i]), g = mul61Lite(d, powers[i]);
        symbols[i] = x;
        for (++i; i <= n; i += i & -i) { forward[i] = add61Lite(forward[i], f); backward[i] = add61Lite(backward[i], g); }}
    // T: O(log(n + 1)); M: O(1)
    // D: 0 <= l <= r <= n; R: the hash of s[l, r)
    ulng get(int l, int r) const { ulng x = sum(forward, l, r); return mul61Lite(x, inverses[size() - r]); }
    // T: O(log(n + 1)); M: O(1)
    // D: 0 <= l <= r <= n; R: the hash of s[l, r) read backwards
    ulng reverseGet(int l, int r) const { ulng x = sum(backward, l, r); return mul61Lite(x, inverses[l]); }
    // D: 0 <= l <= r <= n, 0 <= a <= b <= n; R: the common prefix length of s[l, r) and s[a, b), wrong on a collision
    int lcp(int l, int r, int a, int b) const {
        assert(0 <= l && l <= r && r <= size() && 0 <= a && a <= b && b <= size());
        int lo = 0, hi = min(r - l, b - a);
        while (lo < hi) {
            int mid = std::midpoint(lo, hi) + 1;
            if (get(l, l + mid) == get(a, a + mid)) { lo = mid; }
            else { hi = mid - 1; }}
        return lo;}
    // D: as lcp; R: -1, 0 or 1 for s[l, r) <, = or > s[a, b), wrong on a collision
    int compare(int l, int r, int a, int b) const {
        int k = lcp(l, r, a, b);
        if (k == r - l || k == b - a) { return (r - l > b - a) - (r - l < b - a); }
        return symbols[l + k] < symbols[a + k] ? -1 : 1;}

    template<typename Out> friend void debugView(const PointUpdateHashLite &a, Out &out) {
        out("digest", a.get(0, a.size())); out("base", a.base); out("symbols", a.symbols);}

protected:
    ulng sum(const vector<ulng> &t, int l, int r) const {
        assert(0 <= l && l <= r && r <= size());
        ulng x = 0, y = 0;
        for (; r; r -= r & -r) { x = add61Lite(x, t[r]); }
        for (; l; l -= l & -l) { y = add61Lite(y, t[l]); }
        return sub61Lite(x, y);}
};

inline const ulng rndLite = ulng(std::chrono::steady_clock::now().time_since_epoch().count());
// S: O(1); U: O(log(n + 1)) expected; Q: O(log(n + 1)) expected, O(log(n + 1)^2) expected for lcp; M: O(m)
// D: m = the nodes ever made, hashes modulo 2^61 - 1, base in [257, 2^61 - 1), a tree is its root, 0 if empty
struct SequenceHashLite {
    using S = HashMonoidLite::S;
    struct Node { S val, sum; ulng pri; int sz, l, r; bool rev; };
    ulng base;
    // t[0] = the empty tree, its pri the state of the priorities
    vector<Node> t;

    explicit SequenceHashLite(ulng b = 2054820241022868036, ulng seed = rndLite)
        : base(b), t(1, Node{HashMonoidLite::e(), HashMonoidLite::e(), seed, 0, 0, 0, false}) {}
    // R: the value of the string of the one symbol x
    S leaf(uint x) const { return {ulng(x) + 1, ulng(x) + 1, base}; }
    int size(int v) const { return t[v].sz; }
    // R: {the first k symbols of tree v, the others}
    pair<int, int> split(int v, int k) {
        if (!v) { return {0, 0}; }
        push(v);
        if (t[t[v].l].sz < k) { auto [a, b] = split(t[v].r, k - t[t[v].l].sz - 1); t[v].r = a; pull(v); return {v, b}; }
        auto [a, b] = split(t[v].l, k); t[v].l = b; pull(v); return {a, v};}
    int merge(int a, int b) {
        if (!a || !b) { return a ? a : b; }
        if (t[a].pri > t[b].pri) { push(a); t[a].r = merge(t[a].r, b); pull(a); return a; }
        push(b); t[b].l = merge(a, t[b].l); pull(b); return b;}
    void insert(int &v, int i, const S &x) {
        auto [a, b] = split(v, i);
        t[0].pri = t[0].pri * 6364136223846793005 + 1442695040888963407; t.push_back({x, x, t[0].pri, 1, 0, 0, false});
        v = merge(merge(a, int(t.size()) - 1), b);}
    void erase(int &v, int i) { auto [a, b] = split(v, i); v = merge(a, split(b, 1).second); }
    void set(int &v, int i, const S &x) { range(v, i, i + 1, [&](int u) { if (u) { t[u].val = t[u].sum = x; } }); } // guard
    void reverse(int &v, int l, int r) { range(v, l, r, [&](int u) { flip(u); }); }

    // D: 0 <= l <= r <= size(v); R: the hash of [l, r) of tree v
    ulng get(int &v, int l, int r) { ulng h = 0; range(v, l, r, [&](int u) { h = t[u].sum.h; }); return h; }
    // D: as get; R: the hash of [l, r) of tree v read backwards
    ulng reverseGet(int &v, int l, int r) { ulng h = 0; range(v, l, r, [&](int u) { h = t[u].sum.r; }); return h; }
    // D: [l, r) and [a, b) in tree v; R: their common prefix length, wrong on a collision
    int lcp(int &v, int l, int r, int a, int b) {
        int lo = 0, hi = min(r - l, b - a);
        while (lo < hi) {
            int mid = std::midpoint(lo, hi) + 1;
            if (get(v, l, l + mid) == get(v, a, a + mid)) { lo = mid; }
            else { hi = mid - 1; }}
        return lo;}

protected:
    void pull(int v) {
        int a = t[v].l, b = t[v].r;
        t[v].sz = t[a].sz + 1 + t[b].sz; t[v].sum = HashMonoidLite::op(HashMonoidLite::op(t[a].sum, t[v].val), t[b].sum);}
    void flip(int v) { swap(t[v].l, t[v].r); t[v].rev = !t[v].rev; t[v].sum = HashMonoidLite::reverse(t[v].sum); }
    void push(int v) { if (t[v].rev) { flip(t[v].l); flip(t[v].r); t[v].rev = false; } }
    // E: f(the tree of [l, r) of v), then v = the whole again
    template<typename G> void range(int &v, int l, int r, G f) {
        assert(0 <= l && l <= r && r <= size(v));
        auto [a, b] = split(v, l);
        auto [mid, c] = split(b, r - l);
        f(mid);
        v = merge(merge(a, mid), c);}
};

// S: O(1); U: O(1) amortized; Q: O(1); M: O(n)
// D: n = the largest size reached, hashes modulo 2^61 - 1, symbols < 2^32, base in [257, 2^61 - 1)
struct DequeHashLite {
    // inv = 1 / base
    ulng base, inv;
    // prefix[i] = a word with prefix[i] - prefix[j] * base^(i - j) the hash of the symbols [j, i) from the front
    deque<ulng> prefix{0};
    // powers[i] = base^i
    vector<ulng> powers{1};

    explicit DequeHashLite(ulng b = 2054820241022868036) : base(b), inv(inv61Lite(b)) {}
    int size() const { return int(prefix.size()) - 1; }
    void pushBack(uint x) { prefix.push_back(add61Lite(mul61Lite(prefix.back(), base), ulng(x) + 1)); grow(); }
    void pushFront(uint x) { prefix.push_front(mul61Lite(sub61Lite(prefix.front(), ulng(x) + 1), inv)); grow(); }
    // D: size() > 0
    void popBack() { assert(size() > 0); if (size() > 0) { prefix.pop_back(); } } // guard
    // D: size() > 0
    void popFront() { assert(size() > 0); if (size() > 0) { prefix.pop_front(); } } // guard
    // D: 0 <= l <= r <= size(); R: the hash of the symbols [l, r) from the front
    ulng get(int l, int r) const {
        assert(0 <= l && l <= r && r <= size());
        return sub61Lite(prefix[r], mul61Lite(prefix[l], powers[r - l]));}

    template<typename Out> friend void debugView(const DequeHashLite &a, Out &out) {
        out("digest", a.get(0, a.size())); out("base", a.base); out("size", a.size());}

protected:
    void grow() {
        if (powers.size() < prefix.size()) { powers.push_back(mul61Lite(powers.back(), base)); }}
};
