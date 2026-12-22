#pragma once
#include "../01-Core/01-template.hpp"

// T: O(1); M: O(1)
// R: a * x + b * y = g >= 0 for the arguments a, b of extendedGcd
struct ExtendedGcd {
    lll g, x, y;
    template<typename W = lll> friend ostream &operator<<(ostream &os, const ExtendedGcd &e) requires requires(W v) { os << v; } {
        return os << W(e.g) << ' ' << W(e.x) << ' ' << W(e.y);}
    template<typename O> friend void debugView(const ExtendedGcd &e, O &out) { out("g", e.g); out("x", e.x); out("y", e.y); }
};

// T: O(log(2 + max(abs(a), abs(b)))); M: O(1)
// R: gcd(abs(a), abs(b)), 0 for a = b = 0
inline ulng gcd64(lng a, lng b) {
    ulng x = a < 0 ? -ulng(a) : ulng(a), y = b < 0 ? -ulng(b) : ulng(b);
    return gcd(x, y);}
// T: as gcd64; M: O(1)
// R: lcm(abs(a), abs(b)), 0 when a = 0 or b = 0
inline lll lcmWide(lng a, lng b) {
    if (!a) { return 0; }
    lll x = a < 0 ? -lll(a) : a, y = b < 0 ? -lll(b) : b;
    return x / gcd64(a, b) * y;}
// T: as gcd64; M: O(1)
// R: g = gcd(abs(a), abs(b)), {0, 1, 0} for a = b = 0
inline ExtendedGcd extendedGcd(lng a, lng b) {
    lll u = a, v = b, x = 1, y = 0, xx = 0, yy = 1;
    while (v) {
        lll q = u / v;
        x = std::exchange(xx, x - q * xx); y = std::exchange(yy, y - q * yy);
        u = std::exchange(v, u % v);}
    if (u < 0) { u = -u; x = -x; y = -y; }
    return {u, x, y};}

// T: O(1); M: O(1)
// D: b != 0, floor(a / b) in lll
inline lll floorDiv(lll a, lll b) {
    assert(b && !(a == std::numeric_limits<lll>::min() && b == -1));
    lll q = a / b, r = a % b; return q - (r && ((r < 0) != (b < 0)));}
// T: O(1); M: O(1)
// D: b != 0, ceil(a / b) in lll
inline lll ceilDiv(lll a, lll b) {
    assert(b && !(a == std::numeric_limits<lll>::min() && b == -1));
    lll q = a / b, r = a % b; return q + (r && ((r < 0) == (b < 0)));}
// T: O(1); M: O(1)
// D: b != 0, ceil(a / b) and the result in lll; R: the largest integer < a / b
inline lll floorDivStrict(lll a, lll b) {
    assert(!(a == std::numeric_limits<lll>::min() && b == 1)); return ceilDiv(a, b) - 1;}
// T: O(1); M: O(1)
// D: b != 0, the result in lll; R: the smallest integer > a / b
inline lll ceilDivStrict(lll a, lll b) {
    assert(!(a == std::numeric_limits<lll>::max() && b == 1) && !(a == -std::numeric_limits<lll>::max() && b == -1));
    return floorDiv(a, b) + 1;}
// T: O(1); M: O(1)
// D: b != 0, floor(a / b) in lll; R: {q, a - b * q}, q = floor(a / b)
inline pair<lll, lll> divModFloor(lll a, lll b) {
    lll q = floorDiv(a, b); return {q, lll(ulll(a) - ulll(q) * ulll(b))};}

// T: O(1); M: O(1)
// D: m > 0; R: a mod m in [0, m)
inline lng modNorm(lll a, lng m) {
    assert(m > 0); lng r = lng(a % m); return r < 0 ? lng(ulng(r) + ulng(m)) : r;} // guard
// T: O(1); M: O(1)
// D: m > 0; R: a * b mod m in [0, m)
inline lng modMul(lng a, lng b, lng m) { return modNorm(lll(a) * b, m); }
// T: O(1); M: O(1)
// D: m > 0; R: a * b mod m
inline ulng modMul64(ulng a, ulng b, ulng m) { assert(m); return ulng(ulll(a) * b % m); }

// T: O(1); M: O(1)
// E: out = a + b; N: false when a + b leaves lng, out unchanged
inline bool checkedAdd(lng a, lng b, lng &out) {
    lng t; if (__builtin_add_overflow(a, b, &t)) { return false; }
    out = t; return true;}
// T: O(1); M: O(1)
// E: out = a * b; N: false when a * b leaves lng, out unchanged
inline bool checkedMul(lng a, lng b, lng &out) {
    lng t; if (__builtin_mul_overflow(a, b, &t)) { return false; }
    out = t; return true;}
// T: O(1); M: O(1)
// R: a + b clamped to the range of lng
inline lng saturatingAdd(lng a, lng b) {
    lng t; if (!__builtin_add_overflow(a, b, &t)) { return t; }
    return b < 0 ? std::numeric_limits<lng>::min() : std::numeric_limits<lng>::max();}
// T: O(1); M: O(1)
// R: a * b clamped to the range of lng
inline lng saturatingMul(lng a, lng b) {
    lng t; if (!__builtin_mul_overflow(a, b, &t)) { return t; }
    return (a < 0) != (b < 0) ? std::numeric_limits<lng>::min() : std::numeric_limits<lng>::max();}

// T: O(log(w)); M: O(1)
// D: a odd; R: x with a * x = 1 mod 2^64
inline ulng invMod2p64(ulng a) {
    assert(a & 1); ulng x = (3 * a) ^ 2;
    for (int i = 0; i < 4; ++i) { x *= 2 - a * x; }
    return x;}

// T: O(log(2 + e)); M: O(1)
// E: out = a^e, 0^0 = 1; N: false when a^e leaves lng, out unchanged
inline bool intPow(lng a, ulng e, lng &out) {
    lng r = 1;
    while (e) {
        if ((e & 1) && __builtin_mul_overflow(r, a, &r)) { return false; }
        e >>= 1;
        if (e && __builtin_mul_overflow(a, a, &a)) { return false; }}
    out = r; return true;}
// T: O(log(2 + abs(b)) + log(1 + mod)), O(log(2 + b)) for b >= 0; M: O(1)
// D: mod > 0; R: a^b mod mod in [0, mod), 0^0 = 1 mod mod; N: -1 when b < 0 and gcd(a, mod) > 1
inline lng modPow(lng a, lng b, lng mod) {
    a = modNorm(a, mod); ulng e = b < 0 ? -ulng(b) : ulng(b);
    if (b < 0) {
        auto r = extendedGcd(a, mod);
        if (r.g != 1) { return -1; }
        a = modNorm(r.x, mod);}
    lng r = 1 % mod;
    while (e) {
        if (e & 1) { r = lng(lll(r) * a % mod); }
        e >>= 1; if (e) { a = lng(lll(a) * a % mod); }} // guard
    return r;}
// T: O(log(2 + e)); M: O(1)
// D: m > 0; R: a^e mod m, 0^0 = 1 mod m
inline ulng modPow64(ulng a, ulng e, ulng m) {
    assert(m); ulng r = 1 % m;
    while (e) {
        if (e & 1) { r = modMul64(r, a, m); }
        e >>= 1; if (e) { a = modMul64(a, a, m); }} // guard
    return r;}

// S: O(k * base); U: NA; Q: O(k); M: O(k * base)
// D: m > 0, N >= 0, K >= 2, e in [0, N]; R: get(e) = a^e mod m, 0^0 = 1 mod m
struct FixedBasePower {
    // base = the least integer >= 2 with base^k > n
    lng mod, n, base; int k;
    // pw = the k digit tables; pw[j * base + d] = a^(d * base^j) mod m
    vector<lng> pw;
    FixedBasePower(lng a, lng m, lng N, int K = 2) : mod(m), n(N), k(max(K, 2)) { // guard
        assert(m > 0 && N >= 0 && K >= 2); a = modNorm(a, m);
        auto covers = [&](lng b) { lll p = 1; for (int j = 0; j < k && p <= n; ++j) { p *= b; } return p > n; };
        lng below = 1;
        for (lng s = lng(1) << 32; s; s >>= 1) { if (!covers(below + s)) { below += s; } }
        base = below + 1;
        pw.resize(size_t(k * base));
        for (int j = 0; j < k; ++j) {
            lng *t = pw.data() + j * base; t[0] = 1 % m;
            for (lng d = 1; d < base; ++d) { t[d] = lng(lll(t[d - 1]) * a % m); }
            a = lng(lll(t[base - 1]) * a % m);}}
    lng get(lng e) const {
        assert(0 <= e && e <= n);
        ulng u = ulng(e), b = ulng(base); lll res = pw[u % b]; // guard
        for (int j = 1; j < k; ++j) { u /= b; res = res * pw[j * b + u % b] % mod; }
        return lng(res);}

    // T: O(k * base); M: O(1)
    friend ostream &operator<<(ostream &os, const FixedBasePower &f) {
        for (size_t i = 0; i < f.pw.size(); ++i) { os << (i ? " " : "") << f.pw[i]; }
        return os;}
    template<typename O> friend void debugView(const FixedBasePower &f, O &out) {
        out("mod", f.mod); out("n", f.n); out("base", f.base); out("k", f.k); out("pw", f.pw);}
};
