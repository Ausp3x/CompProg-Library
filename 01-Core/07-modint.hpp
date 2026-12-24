#pragma once
#include "01-template.hpp"
#include "03-barrett.hpp"
#include "05-montgomery.hpp"

namespace modint_detail {
    // D: r < 2 * m; R: r mod m
    [[gnu::always_inline]] constexpr ulng least(ulng r, ulng m) {
#ifdef __x86_64__
        if (!std::is_constant_evaluated() && !__builtin_constant_p(r)) {
            ulng t = r; __asm__("sub %[m], %[t]; cmovb %[r], %[t]" : [t] "+&r"(t) : [m] "r"(m), [r] "r"(r) : "cc"); return t;}
#endif
        return min(r, r - m);}
    template<class E>
    [[gnu::always_inline]] constexpr bool hi64(E b) { if constexpr (sizeof(E) > 8) { return ulng(b >> 64) != 0; } else { return false; } }
    template<class E> [[gnu::always_inline]] constexpr bool atLeast(E b, ulng t) { return hi64(b) || ulng(b) >= t; }
    struct Area : std::streambuf {
        using std::streambuf::gptr; using std::streambuf::egptr; using std::streambuf::gbump;
        using std::streambuf::pptr; using std::streambuf::epptr; using std::streambuf::pbump;
    };
#ifdef __GLIBCXX__
    struct IosCache : std::ios { using std::ios::_M_ctype; };
    inline const std::ctype<char> *ctypeOf(std::ios &s) { return s.*&IosCache::_M_ctype; }
#else
    inline const std::ctype<char> *ctypeOf(std::ios &s) {
        return std::has_facet<std::ctype<char>>(s.getloc()) ? &std::use_facet<std::ctype<char>>(s.getloc()) : nullptr;}
#endif
    inline constexpr ulng P10[19] = {1, 10, 100, 1000, 10000, 100000, 1000000, 10000000, 100000000, 1000000000, 10000000000, 100000000000,
                                     1000000000000, 10000000000000, 100000000000000, 1000000000000000, 10000000000000000, 100000000000000000, 1000000000000000000};
    // BCD4[x] = the decimal digits of x as four bytes, the leading digit lowest
    inline constexpr std::array<uint, 10000> BCD4 = [] {
        std::array<uint, 10000> t{};
        for (uint i = 0; i < 10000; ++i) { t[i] = i / 1000 | i / 100 % 10 << 8 | i / 10 % 10 << 16 | i % 10 << 24; }
        return t;}();
    [[gnu::always_inline]] constexpr uint bcd4(uint x) { return BCD4[x]; }
    [[gnu::always_inline]] constexpr ulng bcd8(uint x) { return BCD4[x / 10000] | ulng(BCD4[x % 10000]) << 32; }
    // D: 20 bytes writable at w; R: the number of digits; E: the decimal digits of x at w, no byte past them
    template<typename W> [[gnu::always_inline]] inline uint digitsTo(char *w, W x) {
        constexpr ulng E8 = 100000000, ZEROS = 0x3030303030303030;
        if (x < 10) { *w = char('0' + x); return 1; }
        if (x < E8) {
            ulng y = bcd8(uint(x)); uint z = uint(std::countr_zero(y)) >> 3, k = 8 - z;
            y = (y | ZEROS) >> 8 * z;
            if (k >= 4) { std::memcpy(w, &y, 4); y >>= 8 * (k - 4); std::memcpy(w + (k - 4), &y, 4); }
            else { std::memcpy(w, &y, 2); w[k - 1] = char(y >> 8 * (k - 1)); }
            return k;}
        auto head4 = [&](uint h) {
            uint y = bcd4(h), z = uint(std::countr_zero(y)) >> 3; y = (y | uint(ZEROS)) >> 8 * z; std::memcpy(w, &y, 4); return 4 - z;};
        uint n;
        if constexpr (sizeof(W) == 4) { n = head4(uint(x / E8)); }
        else if (x < E8 * E8) {
            ulng y = bcd8(uint(x / E8)); uint z = uint(std::countr_zero(y)) >> 3; y = (y | ZEROS) >> 8 * z; std::memcpy(w, &y, 8); n = 8 - z;}
        else { n = head4(uint(x / (E8 * E8))); x %= E8 * E8; ulng y = bcd8(uint(x / E8)) | ZEROS; std::memcpy(w + n, &y, 8); n += 8; }
        ulng y = bcd8(uint(x % E8)) | ZEROS; std::memcpy(w + n, &y, 8); return n + 8;}
    template<typename W> [[gnu::noinline]] ostream &writeSlow(ostream &os, W v) {
        if (os.width() != 0 || (os.flags() & (std::ios::oct | std::ios::hex))) { return os << v; }
        char buf[20]; std::streamsize k = digitsTo(buf, v);
        if (!(os.flags() & std::ios::unitbuf) && os.good() && !os.tie()) { // guard
            try { if (os.rdbuf()->sputn(buf, k) != k) { os.setstate(std::ios::badbit); } }
            catch (...) {
                try { os.setstate(std::ios::badbit); } catch (...) {}
                if (os.exceptions() & std::ios::badbit) { throw; }}
            return os;}
        return os.write(buf, k);}
    template<typename T>
    concept Integer = std::is_integral_v<T> || std::is_same_v<T, lll> || std::is_same_v<T, ulll>;
    template<typename C>
    concept Fixed = requires { std::integral_constant<typename C::Word, C::MOD>{}; };
    template<typename C> constexpr typename C::Word FIXED_MOD = 0;
    template<Fixed C> constexpr typename C::Word FIXED_MOD<C> = C::MOD;

    // D: n odd; R: the Jacobi symbol of a over n, 0 when gcd(a, n) > 1
    constexpr int jacobi(ulng a, ulng n) {
        if (!a) { return n == 1; }
        int t = std::countr_zero(a); a >>= t; ulng r = ulng(t) & ((n ^ n >> 1) >> 1);
        while (a != n) {
            ulng lt = -ulng(a < n), d = a - n; t = __builtin_ctzll(d);
            r ^= (a & n) >> 1 & lt; n = lt ? a : n; a = ((d ^ lt) - lt) >> t; r ^= ulng(t) & ((n ^ n >> 1) >> 1);}
        return n == 1 ? (r & 1 ? -1 : 1) : 0;}
    // D: t < m + u, u < m + t; R: t - u mod m
    [[gnu::always_inline]] constexpr ulng subMod(ulng t, ulng u, ulng m, [[maybe_unused]] bool plain = false) {
#ifdef __x86_64__
        if (!plain && !std::is_constant_evaluated() && !(__builtin_constant_p(t) && __builtin_constant_p(u))) {
            ulng c;
            __asm__("sub %[u], %[t]; lea (%[t],%[m]), %[c]; cmovb %[c], %[t]" : [t] "+&r"(t), [c] "=&r"(c) : [u] "r"(u), [m] "r"(m) : "cc");
            return t;}
#endif
        return t - u + (t < u ? m : 0);}
    // D: m odd, x * y < 2^64 * m, ni = m^(-1) mod 2^64; R: x * y / 2^64 mod m
    [[gnu::always_inline]] constexpr ulng mmul(ulng x, ulng y, ulng ni, ulng m, bool plain = false) {
        ulll z = ulll(x) * y; return subMod(ulng(z >> 64), ulng(ulll(ulng(z) * ni) * m >> 64), m, plain);}
    // D: as mmul, m < 2^62, x < 2 * m, y < 2 * m; R: x * y / 2^64 mod m, or m more
    [[gnu::always_inline]] constexpr ulng mmulLazy(ulng x, ulng y, ulng ni, ulng m) {
        ulll z = ulll(x) * y; return ulng(z >> 64) + m - ulng(ulll(ulng(z) * ni) * m >> 64);}
    // D: m odd; R: m^(-1) mod 2^bits
    [[gnu::always_inline]] constexpr ulng inv64(ulng m, int bits = 64) {
        ulng x = 3 * m ^ 2, y = 1 - m * x;
        if (bits <= 5) { return x; }
        for (int have = 10; have < bits; have *= 2) { x *= 1 + y; y *= y; }
        return x * (1 + y);}
    template<class X> [[gnu::always_inline]] constexpr X powBits(X one, X x, auto b, auto mul) {
        if (hi64(b)) {
            X r = one;
            for (; hi64(b); b >>= 1, x = mul(x, x)) { if (ulng(b) & 1) { r = mul(r, x); } }
            for (ulng f = ulng(b); f > 1; f >>= 1, x = mul(x, x)) { if (f & 1) { r = mul(r, x); } }
            return mul(r, x);}
        ulng f = ulng(b);
        if (!f) { return one; }
        for (; !(f & 1); f >>= 1) { x = mul(x, x); }
        X r = x; f >>= 1;
        if (!f) { return r; }
        for (x = mul(x, x); f > 1; f >>= 1, x = mul(x, x)) { if (f & 1) { r = mul(r, x); } }
        return mul(r, x);}
    template<class X> [[gnu::always_inline]] constexpr X powSelect(X one, X x, auto f, auto mul) {
        auto pick = [&](ulng bit) __attribute__((always_inline)) {
            if constexpr (std::is_integral_v<X>) { return X(one ^ ((x ^ one) & (0 - bit))); }
            else { X v = one; v.n ^= (x.n ^ one.n) & (0 - decltype(v.n)(bit)); return v; }};
        X r = one;
        for (; f > 1; f >>= 1, x = mul(x, x)) { r = mul(r, pick(ulng(f) & 1)); }
        return f ? mul(r, x) : r;}
    template<class X> [[gnu::always_inline]] constexpr X powDigits(X one, X x, auto f, auto mul) {
        X t[4] = {one, one, one, one};
        for (; f > 3; f >>= 2, x = mul(x, x), x = mul(x, x)) { t[ulng(f) & 3] = mul(t[ulng(f) & 3], x); }
        t[ulng(f)] = mul(t[ulng(f)], x); X v = mul(t[2], t[3]);
        return mul(mul(mul(t[1], t[3]), v), v);}

    // FJ32[hash(n)] = a base whose strong test decides n < 2^32 with no prime factor <= 71 (Forisek, Jancina)
    inline constexpr uint16_t FJ32[256] = {
        15591, 2018, 166, 7429, 8064, 16045, 10503, 4399, 1949, 1295, 2776, 3620, 560, 3128, 5212, 2657, 2300, 2021, 4652, 1471, 9336, 4018,
        2398, 20462, 10277, 8028, 2213, 6219, 620, 3763, 4852, 5012, 3185, 1333, 6227, 5298, 1074, 2391, 5113, 7061, 803, 1269, 3875, 422, 751,
        580, 4729, 10239, 746, 2951, 556, 2206, 3778, 481, 1522, 3476, 481, 2487, 3266, 5633, 488, 3373, 6441, 3344, 17, 15105, 1490, 4154,
        2036, 1882, 1813, 467, 3307, 14042, 6371, 658, 1005, 903, 737, 1887, 7447, 1888, 2848, 1784, 7559, 3400, 951, 13969, 4304, 177, 41,
        19875, 3110, 13221, 8726, 571, 7043, 6943, 1199, 352, 6435, 165, 1169, 3315, 978, 233, 3003, 2562, 2994, 10587, 10030, 2377, 1902,
        5354, 4447, 1555, 263, 27027, 2283, 305, 669, 1912, 601, 6186, 429, 1930, 14873, 1784, 1661, 524, 3577, 236, 2360, 6146, 2850, 55637,
        1753, 4178, 8466, 222, 2579, 2743, 2031, 2226, 2276, 374, 2132, 813, 23788, 1610, 4422, 5159, 1725, 3597, 3366, 14336, 579, 165, 1375,
        10018, 12616, 9816, 1371, 536, 1867, 10864, 857, 2206, 5788, 434, 8085, 17618, 727, 3639, 1595, 4944, 2129, 2029, 8195, 8344, 6232,
        9183, 8126, 1870, 3296, 7455, 8947, 25017, 541, 19115, 368, 566, 5674, 411, 522, 1027, 8215, 2050, 6544, 10049, 614, 774, 2333, 3007,
        35201, 4706, 1152, 1785, 1028, 1540, 3743, 493, 4474, 2521, 26845, 8354, 864, 18915, 5465, 2447, 42, 4511, 1660, 166, 1249, 6259, 2553,
        304, 272, 7286, 73, 6554, 899, 2816, 5197, 13330, 7054, 2818, 3199, 811, 922, 350, 7514, 4452, 3449, 2663, 4708, 418, 1621, 1171, 3471,
        88, 11345, 412, 1559, 194};

    // D: m odd, Q prime, gcd(m, Q) = 1; R: the mask of k < 32 holding Q to an odd power when jacobi(Q, m) = -1, else 0
    template<uint Q> constexpr uint symbolMask(ulng m) {
        constexpr uint SQUARES = [] { uint b = 0; for (uint i = 1; i < Q; ++i) { b |= uint(1) << i * i % Q; } return b; }();
        constexpr uint ODD = [] {
            uint b = 0; for (uint k = Q; k < 32; k += Q) { for (uint t = k; t % Q == 0; t /= Q) { b ^= uint(1) << k; } } return b;}();
        if constexpr (Q == 2) { return (m ^ m >> 1) & 2 ? ODD : 0; }
        else { return bool(SQUARES >> m % Q & 1) == ((Q & m & 3) == 3) ? ODD : 0; }}
    // D: as strongTest, m >= 2^32, one = 2^64 mod m, ni = m^(-1) mod 2^64, m - 1 = d * 2^s; R: m is prime (Baillie-PSW)
    [[gnu::noinline]] inline bool strongLucas(ulng m, ulng one, ulng ni, ulng d, int s) { // guard
        ulng minus = m - one;
        auto mul = [&](ulng x, ulng y) { return mmul(x, y, ni, m, true); };
        auto add = [&](ulng x, ulng y) { ulng t = x + y; return t - ((t < x || t >= m) ? m : 0); };
        auto sub = [&](ulng x, ulng y) { return subMod(x, y, m, true); };
        ulng two = add(one, one), x = two;
        if (m >> 63) {
            ulng b = two, e = d;
            for (x = one; e > 1; e >>= 1, b = mul(b, b)) { if (e & 1) { x = mul(x, b); } }
            x = mul(x, b);}
        else {
            auto top = [&](auto f) __attribute__((always_inline)) {
                for (int j = std::bit_width(d) - 2; j >= 0; --j) { x = f(x, x + (x & (0 - (d >> j & 1)))); }};
            if (m >> 61) { top(mul); }
            else { top([&](ulng p, ulng q) __attribute__((always_inline)) { return mmulLazy(p, q, ni, m); }); x -= x >= m ? m : 0; }}
        if (x != one && x != minus) {
            int i = 1;
            for (; i < s; ++i) { x = mul(x, x); if (x == minus) { break; } }
            if (i == s) { return false; }}
        uint neg = symbolMask<2>(m) ^ symbolMask<3>(m) ^ symbolMask<5>(m) ^ symbolMask<7>(m) ^ symbolMask<11>(m) ^ symbolMask<13>(m)
                   ^ symbolMask<17>(m) ^ symbolMask<19>(m) ^ symbolMask<23>(m) ^ symbolMask<29>(m);
        uint hit = (neg ^ neg >> 4) & 0x7FFFFFE; ulng p = hit ? ulng(std::countr_zero(hit)) + 2 : 29;
        if (!hit) {
            ulng rt = ulng(std::sqrt(static_cast<long double>(m)));
            while (ulll(rt) * rt > m) { --rt; }
            while (ulll(rt + 1) * (rt + 1) <= m) { ++rt; }
            if (rt * rt == m) { return false; }
            for (;; ++p) { int j = jacobi(p * p - 4, m); if (j == -1) { break; } if (j == 0) { return false; } }}
        int s2 = std::countr_zero(m + 1); ulng d2 = (m + 1) >> s2, mp = two;
        for (ulng i = 2; i < p; ++i) { mp = add(mp, one); }
        ulng v = mp, w = sub(mul(mp, mp), two);
        for (int j = std::bit_width(d2) - 2; j >= 0; --j) {
            bool bit = d2 >> j & 1; ulng t = sub(mul(v, w), mp), u = bit ? w : v, sq = sub(mul(u, u), two);
            v = bit ? t : sq; w = bit ? sq : t;}
        if ((v == two || v == m - two) && add(w, w) == mul(mp, v)) { return true; }
        for (int i = 0; i < s2 - 1; ++i) { if (v == 0) { return true; } v = sub(mul(v, v), two); }
        return false;}
    // WHEEL = the bitset of r < 30030 with gcd(r, 30030) > 1
    inline constexpr std::array<ulng, 470> WHEEL = [] {
        std::array<ulng, 470> t{};
        for (uint p : {2, 3, 5, 7, 11, 13}) { for (uint i = 0; i < 30030; i += p) { t[i >> 6] |= ulng(1) << (i & 63); } }
        return t;}();
    template<uint... P>
    [[gnu::always_inline]] constexpr uint trial(ulng m) { uint r = 0; (void)((m % P == 0 && (r = P)) || ...); return r; }
    // D: m >= 5329 with no prime factor <= 71, r as isPrime's; R: m is prime
    [[gnu::noinline]] constexpr bool strongTest(ulng m, ulng r) { // guard
        int s = std::countr_zero(m - 1); ulng d = (m - 1) >> s;
        if (std::is_constant_evaluated()) {
            for (ulng a : {2, 325, 9375, 28178, 450775, 9780504, 1795265022}) {
                a %= m; if (!a) { continue; }
                ulng x = 1;
                for (ulng e = d; e; e >>= 1, a = ulng(ulll(a) * a % m)) {
                    if (e & 1) { x = ulng(ulll(x) * a % m); }}
                if (x == 1 || x == m - 1) { continue; }
                int i = 1;
                for (; i < s; ++i) { x = ulng(ulll(x) * x % m); if (x == m - 1) { break; } }
                if (i == s) { return false; }}
            return true;}
        ulng ni = 3 * m ^ 2, one = r;
        if (!one && m - 2048 < 0xFFFFF800) {
            one = 0 - ulng(lng(0x1p64 / double(lng(m)))) * m; one += lng(one) < 0 ? m : 0;}
        else if (!one) { one = (0 - m) % m; }
        for (int i = 0; i < 4; ++i) { ni *= 2 - m * ni; } // guard
        ulng minus = m - one;
        if (!(m >> 32)) {
            ulng h = m; h = ((h >> 16) ^ h) * 0x45d9f3b; h = ((h >> 16) ^ h) * 0x45d9f3b; h = ((h >> 16) ^ h) & 255;
            ulng a = FJ32[h]; if (a >= m) { a %= m; if (!a) { return false; } } // guard
            auto mul = [&](ulng x, ulng y) { return m - ulng(ulll(x * y * ni) * m >> 64); };
            ulng x = one, b = mmul(a * one, one, ni, m), e = d;
            for (; e > 1; e >>= 1, b = mul(b, b)) { x ^= (x ^ mul(x, b)) & -(e & 1); } // guard
            x = mul(x, b);
            if (x == one || x == minus) { return true; }
            for (int i = 1; i < s; ++i) { x = mul(x, x); if (x == minus) { return true; } }
            return false;}
        return strongLucas(m, one, ni, d, s);}
    // T: O(log(m)); M: O(1)
    // D: r = 2^64 mod m for an odd m, or 0 when the caller does not hold it; R: m is prime, exact for every m
    [[gnu::always_inline]] constexpr bool isPrime(ulng m, ulng r = 0) {
        if (m < 2) { return false; }
        if (uint w = uint(m % 30030); WHEEL[w >> 6] >> (w & 63) & 1) { return m < 14 && (0x28AC >> m & 1); }
        if (uint p = trial<17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71>(m)) { return m == p; }
        if (m < 5329) { return true; }
        return strongTest(m, r);}
    // D: n composite; R: a proper divisor of n by Pollard's rho on x^2 + c; E: left less the batches run; N: 0 without one
    constexpr ulng rho(ulng n, ulng c, int &left) {
        ulng x = 2, y = 2, d = 1;
        for (int batch = 64; d == 1 && left; --left) {
            ulng q = 1, u = x, v = y;
            for (int i = 0; i < batch; ++i) {
                x = ulng((ulll(x) * x + c) % n); y = ulng((ulll(y) * y + c) % n); y = ulng((ulll(y) * y + c) % n);
                q = ulng(ulll(q) * (x > y ? x - y : y - x) % n);}
            d = gcd(q, n);
            if (d == n && batch > 1) { x = u; y = v; d = batch = 1; }}
        return d == 1 || d == n ? 0 : d;}
    // R: {Carmichael's function of m, the largest exponent of a prime in m}; N: {0, 0} when rho leaves a factor unsplit
    constexpr std::array<ulng, 2> carmichael(ulng m, ulng c) {
        ulng g = 1, k = 0; int left = 3072;
        while (m > 1) {
            ulng p = 2, q = 1, e = 0;
            while (p < 256 && m % p) { ++p; }
            if (p == 256) { for (p = m; p && !isPrime(p);) { p = rho(p, c, left); } }
            if (!p) { return {}; }
            for (; m % p == 0; m /= p, ++e) { q *= p; }
            g = lcm(g, p > 2 ? q / p * (p - 1) : e < 3 ? q / 2 : q / 4); k = max(k, e);}
        return {g, k};}
    // R: carmichael(M, c) for the least c >= C that factors M, each c in a constant evaluation of its own
    template<ulng M, ulng C = 1> constexpr std::array<ulng, 2> lambda() {
        constexpr std::array<ulng, 2> r = carmichael(M, C);
        if constexpr (r[0]) { return r; } else { return lambda<M, C + 1>(); }}

    // D: c.mod odd, a < c.mod; R: a^e mod c.mod, a and the result times 2^64 when FORM
    template<bool SELECT, bool FORM = false> [[gnu::noinline, gnu::noipa]] ulng powMont(const Montgomery64 &c, ulng a, auto e) { // guard
        ulng ni = 0 - c.inv, m = c.mod;
        auto run = [&](auto mul) __attribute__((always_inline)) {
            ulng x = FORM ? a : mul(a, c.rsq), one = mul(1, c.rsq), r;
            if constexpr (SELECT) { r = powSelect(one, x, e, mul); } else { r = powBits(one, x, e, mul); }
            return FORM ? r - (r >= m ? m : 0) : mmul(r, 1, ni, m);};
        if (m >> 62) { return run([&](ulng x, ulng y) __attribute__((always_inline)) { return mmul(x, y, ni, m); }); }
        return run([&](ulng x, ulng y) __attribute__((always_inline)) { return mmulLazy(x, y, ni, m); });}

    // R: the multiple of m in [2^63, 2^63 + m), m itself for m >= 2^63
    constexpr ulng biasOf(ulng m) { return m >> 63 ? m : (((ulng(1) << 63) - 1) / m + 1) * m; }
    // D: m < 2^63; R: the round-up reciprocal of m for 64-bit dividends fits a word (Granlund, Montgomery)
    constexpr bool shortReciprocal(ulng m) {
        int l = std::bit_width(m - 1);
        ulll lo = (ulll(1) << (64 + l)) / m, hi = ((ulll(1) << (64 + l)) + (ulll(1) << l)) / m;
        for (; l > 0 && lo / 2 < hi / 2; --l) { lo /= 2; hi /= 2; }
        return hi >> 64 == 0;}
    // R: m > 1 and 2^w = 1 (mod m) for some w in [32, 64]
    constexpr bool unitShift(ulng m) {
        ulng p = (ulng(1) << 32) % m;
        for (int w = 32; w < 64 && p != 1; ++w) { p = ulng(2 * ulll(p) % m); }
        return p == 1;}
    template<int N>
    [[gnu::always_inline]] inline void unrolled(auto f) {
        [&]<size_t... c>(std::index_sequence<c...>) __attribute__((always_inline)) { (f(int(c)), ...); }(std::make_index_sequence<N>{});}
    template<typename C> concept PowerOfTwo = Fixed<C> && std::has_single_bit(C::MOD);
    template<typename C> concept Form = requires { typename C::Base; };
    template<typename C> concept ExactStep = Fixed<C> && (C::EXACT || C::MOD == Barrett64::MERSENNE61);
    template<typename C>
    concept Direct = !Form<C>
                     && (std::is_same_v<typename C::Word, uint> || PowerOfTwo<C>
                         || (Fixed<C>
                             && (C::MOD == Barrett64::MERSENNE61 || (ulng(C::MOD) >> 32 == 0 && shortReciprocal(C::MOD)) || C::EXACT)));
    // POW_* = the least exponent at which pow leaves the binary loop; POW_TRACK* = the least exponent tracked for change
    constexpr ulng POW_SMALL = 4, POW_MONT = 5, POW_MONT63 = 9, POW_FIXED = 96, POW_FIXED_CHANGED = 16, POW_TRACK = 4, POW_TRACK61 = 8;
    // BATCH_*[j] = the least size at which batchInv runs 2^(j + 1) scalar chains, by product
    constexpr int BATCH_STATIC[3] = {9, 22, 80}, BATCH_EXACT[3] = {11, 14, 64}, BATCH_DYNAMIC[3] = {13, 13, 96},
                  BATCH_MONT[3] = {6, 16, 256};
#ifdef __AVX2__
    constexpr bool AVX2 = true;
#else
    constexpr bool AVX2 = false;
#endif
    // fareySlots[k] = x | y << 16 for the fraction x / y of order 1024 whose arc between mediants holds k / 2^20, k < 2^20
    inline uint *fareySlots = nullptr;
    [[gnu::noinline]] inline void fareyWalk() {
        constexpr uint N = 1024; uint *f = new uint[1 << 20](), sc[N + 1], sd[N + 1]; int top = 0; sc[0] = sd[0] = 1; f[0] = 1 << 16;
        for (uint a = 0, b = 1; top >= 0; --top) {
            uint c = sc[top], d = sd[top];
            for (; b + d <= N; ++top) { c += a; d += b; sc[top + 1] = c; sd[top + 1] = d; }
            f[(((a + c) << 20) + b + d - 1) / (b + d)] = c | d << 16;
            a = c; b = d;}
        for (uint k = 0, cur = 0; k < 1 << 20; ++k) { uint v = f[k]; cur = v ? v : cur; f[k] = cur; }
        fareySlots = f;}
    constexpr int INV_TABLE = 65536, INV_PRIME = 262144, INV_CACHE = 262144, INV_TINY = 256, INV_WIDE = 1024, INV_WIDE_FIRST = 4096,
                  INV_SKEW = 8;
    inline constexpr std::array<ulng, INV_WIDE> INV_RECIP = [] {
        std::array<ulng, INV_WIDE> r{}; for (int a = 1; a < INV_WIDE; ++a) { r[a] = ~ulng(0) / ulng(a); } return r;}();
    // INV_WIDE_STEP.v[a * (a - 1) / 2 + e] = t | c << 16 with a^(-1) = t * q + c for m = q * a + e, 0 when gcd(a, e) > 1
    template<bool> inline constexpr auto INV_WIDE_STEP = [] { // guard
        struct { uint v[INV_WIDE * (INV_WIDE - 1) / 2]; } s{}; s.v[0] = 1 << 16;
        for (size_t a = 2, row = 1; a < size_t(INV_WIDE); row += a++) {
            for (size_t e = 1, low = 0; 2 * e <= a; low += e++) {
                if (size_t u = s.v[low + a % e]) {
                    size_t c = e - (u & 65535), t = (a * c - 1) / e;
                    s.v[row + e] = uint(t | c << 16); s.v[row + a - e] = uint((a - t) | (a - e - t + c) << 16);}}}
        return s;}();
    // INV_STEP[a][e] = t | c << 8 as INV_WIDE_STEP for a < INV_TINY, 65535 when gcd(a, e) > 1
    template<bool DYNAMIC> inline constexpr std::array<std::array<uint16_t, INV_TINY>, INV_TINY> INV_STEP = [] {
        std::array<std::array<uint16_t, INV_TINY>, INV_TINY> s{};
        for (size_t a = 1, i = 0; a < size_t(INV_TINY); ++a) {
            for (size_t e = 0; e < a; ++e, ++i) { uint w = INV_WIDE_STEP<DYNAMIC>.v[i]; s[a][e] = uint16_t(w ? (w & 255) | w >> 8 : 65535); }}
        return s;}();
    inline ulng invWideCalls = 0;
    constexpr int BATCH_LANES = 48, BATCH_LANES16 = 80, BATCH_LANES32 = 512, ROOT_ONES = 16;
    constexpr int SQRT_WIDTH = 16;
    // SQRT_FIRST[64-bit word][w - 4] = c when a dynamic modulus builds its first table, of w-bit windows, at call 2^c + 1
    constexpr uint8_t SQRT_FIRST[2][5] = {{3, 2, 3, 4, 5}, {3, 2, 2, 3, 6}};

    struct Reciprocal {
        // d = m << sh; v = floor((2^128 - 1) / d) - 2^64 (Moller, Granlund)
        int sh; ulng d, v;
        constexpr Reciprocal(ulng m) : sh(std::countl_zero(m)), d(m << sh), v(ulng(~ulll(0) / d)) {}
        // D: mu = floor((2^128 - 1) / m)
        constexpr Reciprocal(ulng m, ulll mu) : sh(std::countl_zero(m)), d(m << sh), v(ulng(mu >> sh)) {}
        // D: xh < d, th * 2^64 + tl = v * xh; R: (xh * 2^64 + xl) mod d
        [[gnu::always_inline]] constexpr ulng rem2(ulng xh, ulng xl, ulng tl, ulng th) const {
            ulng ql = tl + xl, qh = th + xh + (ql < xl), r = xl - (qh + 1) * d;
#ifdef __x86_64__
            if (!std::is_constant_evaluated() && !__builtin_constant_p(r)) {
                ulng t = r + d; __asm__("cmp %[r], %[q]; cmovb %[t], %[r]" : [r] "+&r"(r) : [q] "r"(ql), [t] "r"(t) : "cc");
                return least(r, d);}
#endif
            r += d & -ulng(r > ql);
            return min(r, r - d);}
        [[gnu::always_inline]] constexpr ulng rem2(ulng xh, ulng xl, [[maybe_unused]] bool regs = false) const {
            if (__builtin_constant_p(xh | xl) && !(xh | xl)) { return 0; } // guard
#ifdef __x86_64__
            if (regs && !std::is_constant_evaluated()) {
                ulng tl, th; __asm__("mulq %3" : "=a"(tl), "=d"(th) : "%a"(v), "rm"(xh) : "cc"); return rem2(xh, xl, tl, th);}
#endif
            ulll t = ulll(v) * xh; return rem2(xh, xl, ulng(t), ulng(t >> 64));}
        // D: a < m; R: a * b mod m
        [[gnu::always_inline]] constexpr ulng mul(ulng a, ulng b, [[maybe_unused]] bool regs = false) const {
#ifdef __x86_64__
            if (regs && !std::is_constant_evaluated()) {
                ulng xl, xh, tl, th;
                __asm__("mulq %3" : "=a"(xl), "=d"(xh) : "%a"(a << sh), "rm"(b) : "cc");
                __asm__("mulq %3" : "=a"(tl), "=d"(th) : "%a"(v), "rm"(xh) : "cc");
                return rem2(xh, xl, tl, th) >> sh;}
#endif
            ulll x = ulll(a << sh) * b; return rem2(ulng(x >> 64), ulng(x)) >> sh;}
        // D: r < m; R: (r * 2^64 + lo) mod m
        [[gnu::always_inline]] constexpr ulng rem(ulng r, ulng lo, bool regs = false) const {
            return rem2(r << sh | (lo >> 1) >> (63 - sh), lo << sh, regs) >> sh;}
    };

    // S: O(log(M)); Q: O(1); M: O(1)
    template<typename T, T M, int ID, bool STATIC = (M != 0)>
    struct Context {
        static_assert(M > 0);
        using Word = T;
        using Wide = std::conditional_t<std::is_same_v<T, uint>, ulng, ulll>;
        static constexpr T MOD = M;
        static constexpr bool is_prime = modint_detail::isPrime(M);
        static constexpr Montgomery64 montgomery{M | 1};
        static constexpr const Montgomery64 &form() { return montgomery; }
        static constexpr Reciprocal reciprocal{M};
        static constexpr ulng BIAS = biasOf(M);
        static constexpr ulng B32 = ulng(M) >> 31 ? 0 : ((ulng(1) << 31) - 1) / M * M + M;
        static constexpr ulng PM32 = ulng(M) < 2 ? 0 : ulng(((ulll(1) << 64) + M - 1) / M);
        static constexpr int FK = std::bit_width(ulng(M));
        static constexpr ulng FC = (ulng(2) << (FK - 1)) - ulng(M);
        static constexpr bool FOLD = ulng(M) >> 32 != 0 && FC <= 0xFFFFFFFF && (FK == 64 || ulll(FC + 1) * (FC + 1) <= M);
        // EXACT = the round-up reciprocal PM = ceil(2^(64 + PS) / M) gives floor(x / M) for every x < M^2
        static constexpr bool EXACT = ulng(M) >> 31 == 0 && !std::has_single_bit(M) && !shortReciprocal(M);
        static constexpr int PS = max(std::bit_width(ulng(M)), 2) - 2;
        static constexpr ulng PM = ulng(((ulll(1) << (64 + PS)) + M - 1) / M);
        static constexpr bool LONG = ulng(M) >> 32 != 0 && !std::has_single_bit(M) && M != Barrett64::MERSENNE61 && M != 0xFFFFFFFF00000001
                                     && !FOLD;

        static constexpr bool isPrime() { return is_prime; }
        // LAMBDA = {Carmichael's function, largest exponent of a prime} of a composite M that is no power of two, else {0, 0}
        static constexpr std::array<ulng, 2> LAMBDA = is_prime || std::has_single_bit(M) ? std::array<ulng, 2>{} : lambda<ulng(M)>();
        // ORD = the least exponent pow reduces, at least 64
        static constexpr ulng ORD = max<ulng>(is_prime ? ulng(M) - 1 : std::has_single_bit(M) ? M / 4 : LAMBDA[0] + LAMBDA[1], 64);
        // D: y < 2 * M; R: y mod M
        static constexpr T canon(Wide y) {
            if constexpr (M > std::numeric_limits<T>::max() / 2) { return T(min(y, Wide(y - M))); }
            else if constexpr (sizeof(T) == 8) { return T(least(ulng(y), M)); }
            else { return min(T(y), T(T(y) - M)); }}
        // R: x mod M, for any x
        [[gnu::always_inline, gnu::flatten]] static constexpr T red(Wide x) {
            if constexpr (M == Barrett64::MERSENNE61) { return canon(Barrett64::fold61(Barrett64::fold61(x))); }
            else if constexpr (std::has_single_bit(M) || (sizeof(T) == 8 && unitShift(M))) { return T(x % M); }
            else if constexpr (sizeof(T) == 4) { return T(rem64(x)); }
            else if constexpr (M >> 32 == 0) { return fold(ulng(x >> 64), ulng(x)); }
            else { return reciprocal.rem(rem64(ulng(x >> 64)), ulng(x), true); }}
        // D: a < M, b < M; R: a * b mod M
        [[gnu::always_inline, gnu::flatten]] static constexpr T mul(T a, T b) { return below(prod(a, b), a, b); }

    protected:
        template<typename U, U N, int I, bool S> friend struct Context;
        template<typename C> friend struct Value;
        static constexpr ulng order() { return ORD; }
        // D: b >= ORD, M no power of two but 2; R: K + (b - K) mod R for the unit group's exponent R and K = LAMBDA[1]
        [[gnu::always_inline]] static constexpr ulng shrinkInline(auto b) {
            constexpr ulng R = is_prime ? ulng(M) - 1 : LAMBDA[0], K = LAMBDA[1]; constexpr Reciprocal D{R};
            b -= K;
            if (!hi64(b) || !(R & (R - 1))) { return K + ulng(b) % R; }
            ulng h = ulng(ulll(b) >> 64), l = ulng(b);
            if constexpr (R >> 32 == 0) { return K + ((h % R << 32 | l >> 32) % R << 32 | uint(l)) % R; }
            else { return K + D.rem(D.rem(0, h), l); }}
        [[gnu::noinline]] static constexpr ulng shrink(auto b) { return shrinkInline(b); }
        // D: FC == 1; R: x folded once at 2^FK: congruent to x, below 2^FK + 2^(64 - FK)
        [[gnu::always_inline]] static constexpr ulng fold1(ulng x) { return (x & M) + (x >> FK); }
        // R: x mod M, for any x
        static constexpr ulng rem64(ulng x) {
            constexpr int Z = std::countl_zero(ulng(M));
            constexpr bool WIDE = Z > 0 && M % 2 && M > 1 && !shortReciprocal(M);
            if constexpr (FC == 1 && FK > 21 && FK < 33) { x = fold1(x); }
            if constexpr (FC == 1 && FK > 21 && FK < 63) { return least(fold1(x), M); }
            else if constexpr (Z < 2 || (Z == 2 && WIDE)) {
                if constexpr (Z > 1) { x = least(x, ulng(M) << 2); }
                if constexpr (Z > 0) { x = least(x, ulng(M) << 1); }
                return least(x, M);}
            else if constexpr (WIDE) { return least(x - ulng(ulll(x) * (~ulng(0) / M) >> 64) * M, M); }
            else { return x % M; }}
        // D: x <= (M - 1)^2, M < 2^32; R: x mod M
        [[gnu::always_inline]] static constexpr ulng remProd(ulng x) {
            if constexpr (FC == 1) { return least(fold1(x), M); }
            else if constexpr (std::has_single_bit(ulng(M) - 1) && M > 3) { return subMod(x & (M - 2), x >> (FK - 1), M); }
            else if constexpr (EXACT) { return x - (ulng(ulll(x) * PM >> 64) >> PS) * M; }
            else { return rem64(x); }}
        template<typename R> [[gnu::always_inline]] static constexpr R below(R r, R a, R b) {
            if ((__builtin_constant_p(a) | __builtin_constant_p(b)) && r >= M) { __builtin_unreachable(); } // guard
            return r;}
        [[gnu::always_inline, gnu::flatten]] static constexpr T prod(T a, T b) {
            if constexpr (M == Barrett64::MERSENNE61) { return canon(Barrett64::fold61(Wide(a) * b)); }
            else if constexpr (std::has_single_bit(M)) { return T(a * b & (M - 1)); }
            else if constexpr (ulng(M) >> 32 == 0) { return T(remProd(ulng(a) * b)); }
            else if constexpr (M == 0xFFFFFFFF00000001) {
                ulll x = Wide(a) * b; ulng lo = ulng(x), hi = ulng(x >> 64), hh = hi >> 32, hl = uint(hi);
                ulng t = lo - hh; t -= lo < hh ? 0xFFFFFFFF : 0;
                ulng u = (hl << 32) - hl, r = t + u; r += r < u ? 0xFFFFFFFF : 0;
                return least(r, M);}
            else if constexpr (FOLD) {
                constexpr ulng MASK = ~ulng(0) >> (64 - FK);
                ulll x = Wide(a) * b, y = ulll(ulng(x >> FK)) * FC + (ulng(x) & MASK);
                ulng z = ulng(y >> FK) * FC, r = (ulng(y) & MASK) + z;
                if constexpr (FK == 64) { r += r < z ? FC : 0; }
                return least(r, M);}
            else { return reciprocal.mul(a, b); }}
        [[gnu::always_inline]] static constexpr ulng mulWide(ulng a, ulng b) requires std::is_same_v<T, uint> {
            ulng x = remProd(a * b);
            if (x >= M) { __builtin_unreachable(); } // guard
            return x;}
        // D: M < 2^32; R: (hi * 2^64 + lo) mod M
        [[gnu::always_inline]] static constexpr T fold(ulng hi, ulng lo) {
            constexpr ulng C64 = ulng((ulll(1) << 64) % M); return T(rem64(rem64(hi) * C64 + rem64(lo)));}
    };

    template<typename T, int ID> struct Wide64 {};
    template<int ID>
    struct Wide64<ulng, ID> {
        static inline constinit Montgomery64 montgomery{998244353}; static inline constinit Reciprocal reciprocal{998244353};
    };
    // S: O(log(m)), O(1) for prm >= 0; M: O(1) per ID and width
    template<typename T, T M, int ID>
    struct Context<T, M, ID, false> : Wide64<T, ID> {
        using Word = T;
        using Wide = std::conditional_t<std::is_same_v<T, uint>, ulng, ulll>;
        using Reducer = std::conditional_t<std::is_same_v<T, uint>, Barrett32, Barrett64>;
        template<class U> struct Held { U v; }; // guard
        // minv = minvOf^(-1) mod 2^64, for a 32-bit word's inverse
        static inline constinit Held<ulng> minv{0}, minvOf{0};
        static inline constinit Held<T> mod{998244353}, t64{T((ulll(1) << 64) % 998244353)}, t31{T((ulng(1) << 31) % 998244353)};
        // mthr = the least exponent at which pow leaves the binary loop
        static inline constinit Held<ulng> bias{biasOf(998244353)}, mthr{POW_SMALL};
        // small = on a 64-bit word 2 for a power of two, 1 for MERSENNE61, 0 for another MOD >= 2^32, else lazy's reciprocal
        static inline constinit Held<ulng> small{~ulng(0) / 998244353}, quot{~ulng(0) / 998244353};
        static inline constinit bool is_prime = true;
        static inline constinit Reducer reducer{998244353};
        // sel = red64 corrects by a select: (2^64 mod MOD) * MOD >= 2^62
        static inline constinit bool sel = false;
        // mont = pow by Montgomery products: MOD odd, MOD >= 2^32, not MERSENNE61
        static inline constinit bool mont = false;
        // selc = redCtor corrects by a select: 2^64 mod MOD >= MOD / 8
        static inline constinit bool selc = true;

        // ord, rmu = ORD's value or 2^64 - 1 for no known order, floor((2^64 - 1) / (MOD - 1)) or 0 until shrink meets MOD
        static inline constinit Held<ulng> ord{998244352}, rmu{~ulng(0) / 998244352};
        // reduce = the reciprocal of the MOD - 1 >= 2^32 whose two-word exponent shrink met last
        static inline constinit Reciprocal reduce{998244352};
        static Reducer &reduction() { return reducer; }
        static bool isPrime() { return modint_detail::isPrime(mod.v, t64.v); }
        // D: mod() odd; R: the Montgomery constants of mod(); E: fills them at the first call under a modulus
        [[gnu::always_inline]] static const Montgomery64 &form() requires std::is_same_v<T, ulng> {
            if (Context::montgomery.mod != mod.v) { fill(); } return Context::montgomery;}
        // D: m >= 1, prm in [-1, 1]; E: mod() = m, earlier values stale, is_prime tested for prm = -1, else set to prm
        static void setMod(T m, int prm = -1) {
            assert(m && -1 <= prm && prm <= 1);
            if constexpr (std::is_same_v<T, uint>) {
                reducer = Reducer(m);}
            else {
                reducer.mod = m; reducer.mask = (m & (m - 1)) == 0; reducer.mu = 0;
                if (!reducer.mask && m != Barrett64::MERSENNE61) {
                    ulng hi = ~ulng(0) / m, lo = 0;
#ifdef __x86_64__
                    ulng r2; __asm__("divq %[m]" : "=a"(lo), "=d"(r2) : "a"(~ulng(0)), "d"(~ulng(0) % m), [m] "r"(m) : "cc");
#else
                    lo = ulng(~ulll(0) / m);
#endif
                    reducer.mu = ulll(hi) << 64 | lo;}}
            mod.v = m;
            if constexpr (std::is_same_v<T, ulng>) {
                mont = (m & 1) && m != Barrett64::MERSENNE61 && m >> 32 != 0;
                mthr.v = m >> 32 == 0 || reducer.mask ? POW_SMALL : m == Barrett64::MERSENNE61 ? POW_TRACK61 : m & 1 ? POW_MONT : ~ulng(0);}
            ulng q;
            if constexpr (std::is_same_v<T, ulng>) {
                ulll mu = reducer.mask ? ~ulll(0) >> std::countr_zero(m) : m == Barrett64::MERSENNE61 ? ~ulll(0) / Barrett64::MERSENNE61 : reducer.mu;
                Context::reciprocal = Reciprocal(m, mu); quot.v = q = ulng(mu >> 64);
                small.v = reducer.mask ? 2 : m == Barrett64::MERSENNE61 ? 1 : m >> 32 ? 0 : q;}
            else { q = reducer.mask ? ~ulng(0) >> std::countr_zero(m) : reducer.mu; small.v = q + (reducer.mask && m > 1); }
            ulng w = 0 - q * m;
            bias.v = (q / 2 + 1) * m; sel = !reducer.mask && ulng(m) >> 32 == 0 && ulng(ulll(w) * m >> 62) != 0;
            t64.v = T(w == m ? 0 : w);
            if constexpr (std::is_same_v<T, uint>) { selc = ulng(t64.v) >= ulng(m) / 8; t31.v = rem32(uint(1) << 31); }
            is_prime = prm == -1 ? isPrime() : bool(prm);
            ord.v = reducer.mask ? max<ulng>(m / 4, 64) : is_prime ? max<ulng>(ulng(m) - 1, 64) : ~ulng(0); rmu.v = 0;}
        // R: x mod MOD, for any x
        [[gnu::always_inline, gnu::flatten]] static T red(Wide x) {
            if constexpr (std::is_same_v<T, uint>) {
                return redCtor(x);}
            else {
                if (small.v - 1 < 2) { return reducer.reduce(x); }
                ulng hi = ulng(x >> 64);
                if (hi >= mod.v) { hi = least(lazy64(hi), mod.v); }
                return Context::reciprocal.rem(hi, ulng(x));}}
        // D: a < MOD, b < MOD; R: a * b mod MOD
        [[gnu::always_inline, gnu::flatten]] static T mul(T a, T b) {
            if constexpr (std::is_same_v<T, uint>) { return uint(red64(Wide(a) * b)); }
            else if (ulng mu = small.v; mu > 2) [[likely]] { // guard
                ulng x = a * b, r = x - ulng(ulll(x) * mu >> 64) * mod.v; return least(r, mod.v);}
            else if (!mu) { return Context::reciprocal.mul(a, b, true); }
            else if (mu == 1) { return Context<T, Barrett64::MERSENNE61, 0>::prod(a, b); }
            else { ulng r = a * b & (mod.v - 1); __asm__("" : "+r"(r)); return r; }} // guard

    protected:
        static ulng order() { return ord.v; }
        // D: ord != 2^64 - 1; R: an exponent below ord, congruent to b mod the exponent of the unit group; E: fills rmu, reduce
        [[gnu::noinline]] static ulng shrink(auto b) {
            ulng m = mod.v, d = m - 1, f = ulng(b);
            if (!(m & d)) { return f & (ord.v - 1); } // guard
            if (!rmu.v) { rmu.v = ~ulng(0) / d; }
            auto step = [&](ulng x) __attribute__((always_inline)) { return least(x - ulng(ulll(x) * rmu.v >> 64) * d, d); };
            if (!hi64(b)) { return step(f); }
            ulng h = ulng(ulll(b) >> 64);
            if (d >> 32) { if (reduce.d >> reduce.sh != d) { reduce = Reciprocal(d); } return reduce.rem(reduce.rem(0, h), f); }
            return step(step(step(h) << 32 | f >> 32) << 32 | uint(f));}
        [[gnu::always_inline]] static void fill() requires std::is_same_v<T, ulng> {
            ulng m = mod.v, r = 0 - ulng(m == Barrett64::MERSENNE61 ? ~ulll(0) / Barrett64::MERSENNE61 : ulll(reducer.mu)) * m;
            Context::montgomery.mod = m; Context::montgomery.inv = 0 - inv64(m); Context::montgomery.rsq = r;}
        static uint rem32(uint v) { return uint(ulll((small.v + 1) * v) * mod.v >> 64); }
        // D: MOD < 2^32, small > 2 on a 64-bit word; R: x mod MOD, or MOD more
        [[gnu::always_inline]] static ulng lazy(ulng x) { return x - ulng(ulll(x) * small.v >> 64) * mod.v; }
        [[gnu::always_inline]] static ulng jump(ulng r) {
            if (__builtin_expect_with_probability(r >= mod.v, 0, 0.999)) { r -= mod.v; } return r;}
        [[gnu::always_inline]] static ulng fit(ulng r) { if (r >> 32) { __builtin_unreachable(); } return r; } // guard
        [[gnu::always_inline]] static ulng red64(ulng x) {
            ulng r = lazy(x); if (sel) [[unlikely]] { return fit(least(r, mod.v)); } return fit(jump(r));}
        [[gnu::always_inline]] static ulng lazy64(ulng u) { return u - ulng(ulll(u) * quot.v >> 64) * mod.v; }
        [[gnu::always_inline]] static ulng rem64(ulng u) { ulng r = lazy64(u); return min(r, r - mod.v); } // guard
        [[gnu::always_inline]] static ulng mulWide(ulng a, ulng b) { return red64(a * b); }
        [[gnu::always_inline, gnu::flatten]] static uint redSel(ulng x) { ulng r = lazy(x); return uint(fit(least(r, mod.v))); }
        [[gnu::always_inline, gnu::flatten]] static uint redJmp(ulng x) { return uint(fit(jump(lazy(x)))); }
        [[gnu::always_inline, gnu::flatten]] static uint redCtor(ulng x) { ulng r = lazy(x); return uint(selc ? min(r, r - mod.v) : jump(r)); }
    };

    // S: as Context; Q: O(1); M: as Context
    // D: M odd, or M = 0 for the dynamic modulus of Context<ulng, 0, ID>
    template<ulng M, int ID>
    struct MontContext : Context<ulng, M, ID> {
        using Base = Context<ulng, M, ID>;
        // D: m odd; E: as Context::setMod, then fills the Montgomery constants
        static void setMod(ulng m, int prm = -1) requires (M == 0) { assert(m & 1); Base::setMod(m, prm); Base::fill(); }
        static constexpr const Montgomery64 &form() { return Base::montgomery; }
        // D: a * b < m * 2^64; R: a * b / 2^64 mod m
        [[gnu::always_inline]] static constexpr ulng mul(ulng a, ulng b) {
            if constexpr (M != 0) { return mmul(a, b, 0 - Base::montgomery.inv, M); }
            else { return mmul(a, b, 0 - Base::montgomery.inv, Base::mod.v); }}
        // R: 2^192 mod m
        static constexpr ulng cube() { return mul(Base::montgomery.rsq, Base::montgomery.rsq); }
        // R: 2^64 mod m
        static constexpr ulng one() { if constexpr (M != 0) { return ulng((ulll(1) << 64) % M); } else { return Base::t64.v; } }
    };

    // value[i] = the representation of i^(-1) for i < N under the static modulus of V, 0 when there is none
    template<typename V, int N> struct InvTable { static constexpr auto value = V::template inverses<N>(); };
    template<typename V> struct SqrtData { static constexpr auto slots = V::sqrtSlots(), value = V::sqrtStatic(); };
    template<class F> void sqrtSame(const uint *a, uint p, uint *r, int n, F at); // guard
    // E: f(os), the text a debugView hook passes to out
    template<std::invocable<ostream &> F> ostream &operator<<(ostream &os, F f) { f(os); return os; }

    template<typename C>
    struct Value : C {
        using Word = typename C::Word;
        using Wide = typename C::Wide;
        // last, rootLast = the low word of pow's previous tracked exponent, the previous exponent of a dynamic root power
        static inline constinit ulng last = 0, rootLast = 0;
        // SMALL = the bound below which tryInv answers from a table
        static constexpr int SMALL = [] {
            if constexpr (Fixed<C>) { return int(min<ulng>(C::is_prime ? INV_PRIME : INV_TABLE, C::MOD)); } else { return INV_CACHE; }}();
        // nonunit[a] = the dynamic modulus a was last found a non-unit under
        static inline constinit std::array<Word, INV_CACHE> nonunit{};
        // cache[a] = the dynamic modulus a was last inverted under, then that inverse
        static inline constinit std::array<std::array<Word, 2>, INV_CACHE> cache{};
        // n = val(), in Montgomery form val() * 2^64 mod mod(), below mod()
        Word n;

        static constexpr Word mod() { if constexpr (Fixed<C>) { return C::MOD; } else { return C::mod.v; } }
        static constexpr bool FAREY = !Fixed<C> || (C::is_prime && ulng(FIXED_MOD<C>) >> 20 != 0 && ulng(FIXED_MOD<C>) >> 32 == 0);
        // VEC = += and -= by a compile-time operand take the C++ select
        static constexpr bool VEC = Fixed<C> && (sizeof(Word) == 4 || AVX2);
        // SIGN = VEC and n - a fits the signed word
        static constexpr bool SIGN = VEC && !(ulng(FIXED_MOD<C>) >> (8 * sizeof(Word) - 1));

        constexpr Value() : n(0) {}
        // R: a mod mod(), for a negative a too
        template<modint_detail::Integer T> constexpr Value(T a) : n(norm(a)) {}
        // D: a < mod(); R: the value a, unreduced
        static constexpr Value raw(Word a) { assert(a < mod()); return from(a); }

        constexpr Word val() const { return plain(n); }
        // D: val() <= numeric_limits<T>::max(); R: val()
        template<modint_detail::Integer T> explicit constexpr operator T() const {
            Word v = val(); assert(ulll(v) <= ulll(std::numeric_limits<T>::max())); return T(v);}
        explicit constexpr operator bool() const { return n != 0; }

        constexpr Value &operator++() { // guard
            if constexpr (PowerOfTwo<C>) { n = wrap(n + 1); }
            else if constexpr (Form<C> || SIGN) { add(at(unit()), SIGN || AVX2); }
            else if constexpr (Fixed<C> && sizeof(Word) == 4 && !AVX2) { n = n >= mod() - 1 ? n - (mod() - 1) : n + 1; }
            else if constexpr (sizeof(Word) == 8) { n = n == mod() - 1 ? 0 : n + 1; }
            else { Word v = n + 1; n = v == mod() ? 0 : v; }
            return *this;}
        constexpr Value &operator--() { // guard
            if constexpr (PowerOfTwo<C>) { n = wrap(n - 1); }
            else if constexpr (Form<C> && AVX2 && !SIGN) { Word u = unit(), d = n - u; n = n < u ? d + mod() : d; }
            else if constexpr (Form<C>) { *this -= at(unit()); }
            else if constexpr (sizeof(Word) == 8) { n = (n ? n : mod()) - 1; }
            else if constexpr (Fixed<C>) { Word d = n - 1; n = d + (mod() & (0 - Word(n == 0))); }
            else { Word d = n - 1; n = d < mod() ? d : mod() - 1; }
            return *this;}
        constexpr Value operator++(int) { Value a = *this; ++*this; return a; }
        constexpr Value operator--(int) { Value a = *this; --*this; return a; }
        constexpr Value &operator+=(Value a) { return add(a, VEC && __builtin_constant_p(a.n)); }
        constexpr Value &operator-=(Value a) {
            if constexpr (PowerOfTwo<C>) { n = wrap(n - a.n); return *this; }
            if (SIGN && __builtin_constant_p(a.n)) { std::make_signed_t<Word> d = n - a.n; n = d < 0 ? n + (mod() - a.n) : Word(d); return *this; }
            if (VEC && __builtin_constant_p(a.n)) { Word d = n - a.n; n = n < a.n ? d + mod() : d; return *this; }
#ifdef __x86_64__
            if (!std::is_constant_evaluated()) {
                Word t = mod() - a.n, x = n, r;
                __asm__("lea (%q[x],%q[t]), %q[r]; sub %[a], %[x]; cmovb %[r], %[x]" : [x] "+&r"(x), [r] "=&r"(r) : [a] "re"(a.n), [t] "r"(t) : "cc");
                n = x; return *this;}
#endif
            Word d = n - a.n; n = d + (mod() & -Word(n < a.n)); return *this;} // guard
        [[gnu::always_inline]] constexpr Value &operator*=(Value a) { n = C::mul(n, a.n); return *this; }
        // T: as tryInv; M: as tryInv
        // D: gcd(a, mod()) = 1; R: *this * a^(-1)
        constexpr Value &operator/=(Value a) { return *this *= inv(a); }

        constexpr Value operator+() const { return *this; }
        constexpr Value operator-() const { // guard
            Value r; Word v = mod() - n;
            if constexpr (PowerOfTwo<C>) { r.n = wrap(v); }
            else if constexpr (AVX2 && sizeof(Word) == 8) { r.n = min(v, Word(0 - n)); }
            else if constexpr (Fixed<C> && sizeof(Word) == 4) { r.n = v - (mod() & (0 - Word(n == 0))); }
            else { r.n = n ? v : 0; }
            return r;}
        friend constexpr Value operator+(Value a, Value b) { return a += b; }
        friend constexpr Value operator-(Value a, Value b) { return a -= b; }
        [[gnu::always_inline]] friend constexpr Value operator*(Value a, Value b) { return a *= b; }
        // T: as tryInv; M: as tryInv
        // D: gcd(b, mod()) = 1; R: a * b^(-1)
        friend constexpr Value operator/(Value a, Value b) { return a /= b; }
        friend constexpr bool operator==(Value a, Value b) { return a.n == b.n; }
        friend constexpr auto operator<=>(Value a, Value b) { return a.val() <=> b.val(); }

        // fareyInv[i] = i^(-1) for i < fareyDone under the prime fareyOf in [2^20, 2^32), for every i < mod() under fareyAll
        static inline uint *fareyInv = nullptr; static inline Word fareyOf = 0, fareyAll = 0, fareyAsked = 0;
        static inline uint fareyDone = 0, fareyCalls = 0, fareyAt = 0, fareyRoom = 0; static inline ulng fareyRecip = 0;
        // T: O(mod() / 2^9 + 2^20) for a table build, O(log(mod())) amortized; M: O(1), O(mod() / 2^9 + 2^20) for the tables
        // R: out = a^(-1); N: false when gcd(a, mod()) != 1, out unchanged
        [[gnu::always_inline]] friend constexpr bool tryInv(Value a, Value &out) {
            if constexpr (Fixed<C>) {
                if constexpr (C::is_prime && C::MOD < INV_PRIME && !Form<C>) {
                    if (!a.n) { return false; } out.n = InvTable<Value, SMALL>::value[a.n]; return true;}}
            Word s = a.val(); bool lift = PowerOfTwo<C>; int bits = 8 * int(sizeof(Word));
            if constexpr (PowerOfTwo<C>) { bits = std::countr_zero(C::MOD); }
            if constexpr (!Fixed<C> || FIXED_MOD<C> % 2 == 1) {
                if (mod() & 1) { if (s >= Word(SMALL)) { return invLarge(s, out); } }
                else if constexpr (!Fixed<C> && !Form<C>) { lift = C::reducer.mask; }}
            if (lift && (s & 1)) { out = at(wrap(Word(inv64(s, bits)))); return true; }
            if constexpr (PowerOfTwo<C> && FIXED_MOD<C> > 1) { return false; }
            else {
                if constexpr (Fixed<C>) {
                    if (mod() > 1 && s < Word(SMALL)) {
                        if constexpr (C::is_prime) { if (!s) { return false; } out.n = InvTable<Value, SMALL>::value[s]; return true; }
                        else { Word t = InvTable<Value, SMALL>::value[s]; if (t) { out.n = t; } return t != 0; }}}
                else if (s < Word(SMALL)) { if (cache[s][0] == mod()) { out.n = cache[s][1]; return true; } }
                return invRest(s, out);}}
        // T: as tryInv; M: as tryInv
        // D: gcd(a, mod()) = 1; R: a^(-1)
        [[gnu::always_inline]] friend constexpr Value inv(Value a) {
            Value r; bool ok = tryInv(a, r); assert(ok); (void)ok; return r;}

        // T: O(1 + log(abs(e) + 1) + log(mod())), O(1 + log(e + 1)) for e >= 0; M: O(1)
        // D: e >= 0 or gcd(a, mod()) = 1; R: a^e, a^0 = 1
        template<modint_detail::Integer T> [[gnu::always_inline]] friend constexpr Value pow(Value a, T e) {
            std::conditional_t<(sizeof(T) > 8 || Fixed<C>), ulll, ulng> b = e; // guard
            if constexpr (std::is_signed_v<T> || std::is_same_v<T, lll>) {
                if (e < 0) { a = inv(a); b = -b; }}
            if constexpr (!Fixed<C> && !Form<C> && std::is_same_v<Word, ulng>) { if (!b) { return at(unit()); } }
            if (!std::is_constant_evaluated() && atLeast(b, leaveAt())) {
                if (atLeast(b, C::order())) [[unlikely]] { return powOver(a, b); }
                return leave(a, b, &last);}
            return binary(a, b);}

        // SQRT_SLACK = log2 of the slots per key in a table of windows up to 8 bits
        static constexpr int SQRT_SLACK = Fixed<C> ? 5 : 9;
        template<int K, int N> struct SqrtTable {
            using Slot = std::conditional_t<(N > 256), uint16_t, uint8_t>;
            // half[j][v] = R^(v * 2^(o + b * j - 1)); diag[d - 1][v] = R^(v * 2^(s - b * (d + 1))), R of order 2^s, o = s - b * k
            std::array<std::array<Word, N>, K> half; std::array<std::array<Word, N>, K - 1> diag; ulng mult;
            // slot = the i of g = h^(-i) at (g * mult) >> (digits - b - SQRT_SLACK), through disp for b > 8, h = R^(2^(s - b))
            std::array<Slot, (N > 4096 ? 2 * N : N > 256 ? 8192 : N << 5)> slot; std::array<uint16_t, (N > 256 ? N : 1)> disp; int b, k; bool ok;
        };
        template<int N> struct SqrtScratch { Word key[N]; ulng h[N + 1]; int head[N], next[N + 1]; bool used[2 * N]; };
        template<int N> static inline SqrtScratch<N> sqrtScratch;
        struct SqrtCache {
            Word mod = 0; int calls = 0; bool rooted = false, wide = false;
            std::array<Word, 64> roots{}; SqrtTable<std::numeric_limits<Word>::digits / 8, 1 << SQRT_WIDTH> table{};
        };
        static inline constinit SqrtCache sqrtCache{};
        // sqrtRun = a score of late non-residues, at most 64, from 32 on trySqrt asks the symbol first
        static inline constinit int sqrtRun = 0;
        // T: O(2^min(s, 16) + log(p)^2) expected, O(log(p)) for p static, 3 mod 4, 5 mod 8 or dynamic with its tables; M: O(1)
        // D: p = mod() = q * 2^s + 1 prime; R: out = min(x, p - x) with x^2 = a; N: false for a non-residue, out unchanged
        friend constexpr bool trySqrt(Value a, Value &out) {
            assert(C::is_prime);
            if (plain(a.n) < 2) { out = a; return true; }
            Value x; bool counted = false, known = false, big = false; int up = 0;
            auto no = [&] { if (counted) { sqrtRun = min(sqrtRun + up, 64); } return false; };
            if (mod() % 4 == 3) {
                x = root34(a); if (x * x != a) { return false; }}
            else {
                int s = std::countr_zero(Word(mod() - 1)); x = 0;
                if constexpr (std::is_same_v<Word, ulng>) {
                    counted = !std::is_constant_evaluated() && mod() >> 32 != 0; big = s >= 40; up = big ? 1 + s / 2 : 4;}
                known = counted && sqrtRun >= 32;
                if (known && jacobi(a.n, mod()) != 1) { return no(); }
                if constexpr (Fixed<C>) {
                    if constexpr (C::is_prime && C::MOD % 4 == 1) {
                        static_assert(SqrtData<Value>::value.ok); x = sqrtWindows<(SqrtData<Value>::value.disp.size() > 1)>(SqrtData<Value>::value, s, a);}}
                else if (s == 2) {
                    Value b, c, i;
                    if constexpr (std::is_same_v<Word, uint>) {
                        auto twice = [](Value v) { Word h = mod() - v.n; return from(v.n >= h ? v.n - h : v.n + v.n); };
                        b = rootPower(twice(a), mod() / 8); c = a * b;
                        i = from(C::redSel(Wide(twice(c).n) * b.n));} // guard
                    else { b = rootPower(a + a, mod() / 8); c = a * b; i = (c + c) * b; }
                    if (Word(plain(i.n) - 2) < Word(mod() - 3)) { x = c * (i - 1); }}
                else {
                    SqrtCache &sc = sqrtState(s);
                    if (sc.calls >= 4 && !(sc.calls & (sc.calls - 1))) { sqrtStep(sc, s, std::countr_zero(uint(sc.calls))); }
                    sc.calls += sc.calls <= 131072;
                    if (sc.calls > 4 && sc.table.ok) { x = sc.table.b > 8 ? sqrtWindows<true>(sc.table, s, a) : sqrtWindows<false>(sc.table, s, a); }
                    else {
                        bool wide = sc.wide; Value b = 1, d = b - a;
                        if (wide) {
                            if (!known && jacobi(a.n, mod()) != 1) { return no(); }
                            for (; plain(b.n) < 64 && d.n && jacobi(d.n, mod()) != -1; ++b) { d += b + b + 1; }
                            wide = plain(b.n) < 64;}
                        if (wide) {
                            x = b;
                            if (d.n) {
                                Value y = 1; Word e = mod() / 2 + 1;
                                for (int j = std::bit_width(e) - 2; j >= 0; --j) {
                                    Value xy = x * y; x = x * x + y * y * d; y = xy + xy;
                                    if (e >> j & 1) { Value v = x * b + y * d; y = x + y * b; x = v; }}}}
                        else {
                            Value w = rootPower(a, ((mod() - 1) >> s) / 2), t, u; x = a * w; t = u = x * w; int i = 0;
                            for (; u != 1 && i < s; ++i) { u *= u; }
                            if (i == s) { return no(); }
                            if (i && !sc.rooted) { sc.roots = sqrtRoots(s); sc.rooted = true; }
                            while (i) {
                                x *= at(sc.roots[s - i - 1]); t *= at(sc.roots[s - i]); int m = i;
                                for (i = 0, u = t; u != 1 && i < m - 1; ++i) { u *= u; }}}}}
                if (!x.n) { return no(); }}
            if (counted) { sqrtRun = big ? max(sqrtRun - 8, 0) : 0; }
            Word v = plain(x.n); out = from(min(v, Word(mod() - v))); return true;}
        // T: as trySqrt; M: O(1)
        // D: p = mod() = q * 2^s + 1 prime; R: min(x, p - x) with x^2 = a; N: -1 for a non-residue
        friend constexpr Value sqrt(Value a) {
            if (mod() % 4 == 3) { // guard
                assert(C::is_prime); Value x = root34(a); Word k = Word(0) - Word(x * x == a), v = plain(x.n);
                return from(Word((min(v, Word(mod() - v)) & k) | (Word(mod() - 1) & ~k)));}
            Value r; return trySqrt(a, r) ? r : from(mod() - 1);}

        // T: O(k + log(mod())); M: O(k)
        // D: k = a.size() <= INT_MAX; R: out[i] = a[i]^(-1); N: false when some a[i] is no unit, out unchanged
        friend bool batchInv(const vector<Value> &a, vector<Value> &out) {
            assert(a.size() <= INT_MAX); int k = int(a.size());
            bool mont = false;
            if constexpr (Form<C>) { mont = true; }
            else if constexpr (std::is_same_v<Word, ulng> && !Direct<C>) {
                mont = (mod() & 1) && ulng(mod()) >> 32 && mod() != Barrett64::MERSENNE61;}
            const int *s = mont ? BATCH_MONT : !Fixed<C> ? BATCH_DYNAMIC : ExactStep<C> ? BATCH_EXACT : BATCH_STATIC;
            if (k < s[0]) {
                vector<Value> r(k); Value t = at(unit());
                for (int i = 0; i < k; ++i) { r[i] = t; t *= a[i]; }
                if (!invOne(t)) { return false; }
                for (int i = k; i-- > 0;) { Value v = a[i]; r[i] *= t; t *= v; }
                out = std::move(r); return true;}
#ifdef __AVX2__
            if constexpr (std::is_same_v<Word, uint>) {
                if (k >= BATCH_LANES && (mod() & 1) && mod() > 1) {
                    return k < BATCH_LANES16 ? batchChains<8, 1, false>(a, out)
                           : k < BATCH_LANES32 ? batchChains<8, 2, false>(a, out) : batchChains<8, 4, false>(a, out);}}
#endif
            if constexpr (std::is_same_v<Word, ulng> && !Direct<C>) {
                if (mont) {
                    return k < s[1] ? batchChains<2, 0, !Form<C>>(a, out)
                           : k < s[2] ? batchChains<4, 0, !Form<C>>(a, out) : batchChains<8, 0, !Form<C>>(a, out);}}
            if constexpr (Fixed<C>) { if (k < s[1]) { return batchChains<2, 0, false>(a, out); } }
            return k < s[2] ? batchChains<4, 0, false>(a, out) : batchChains<8, 0, false>(a, out);}
        // T: O(L); M: O(1)
        // E: a = one signed decimal token of L characters, after white space; N: failbit, a unchanged
        friend istream &operator>>(istream &is, Value &a) {
            const std::ctype<char> *ct = ctypeOf(is);
            if (ct && is.good() && !is.tie() && (is.flags() & std::ios::skipws) && is.width() == 0) { // guard
                std::streambuf *sb = is.rdbuf();
                const char *g = (sb->*&Area::gptr)(), *e = (sb->*&Area::egptr)(), *q = g;
                while (q < e && ct->is(std::ctype_base::space, *q)) { ++q; }
                if (auto [t, v] = scan<false>(q, e, ct); t && ulng(t - g) <= INT_MAX) { a = v; (sb->*&Area::gbump)(int(t - g)); return is; }}
            return readSlow(is, a, ct);}
        // T: O(L); M: O(1)
        // E: the L decimal digits of val(), as os << val() writes them
        [[gnu::always_inline]] friend ostream &operator<<(ostream &os, Value a) {
            if (os.width() == 0 && !(os.flags() & (std::ios::oct | std::ios::hex | std::ios::unitbuf)) && os.good() && !os.tie()) { // guard
                std::streambuf *sb = os.rdbuf(); char *w = (sb->*&Area::pptr)();
                if ((sb->*&Area::epptr)() - w >= 20) { (sb->*&Area::pbump)(int(digitsTo(w, a.val()))); return os; }}
            return writeSlow(os, a.val());}
        // E: out gets val(), then p / q when val() = p / q with p < 0 or q > 1, max(abs(p), q) <= b <= 1000, 2 * b^2 < mod()
        template<class Out> friend void debugView(Value a, Out &out) {
            out([a](ostream &os) {
                ulng m = mod(), b = 1000, r = m, p = a.val(), t = 0, q = 1;
                bool neg = false;
                while (b && 2 * b * b >= m) { --b; }
                for (; p > b; neg = !neg) { ulng k = r / p; r = std::exchange(p, r - k * p); t = std::exchange(q, t + k * q); }
                os << a;
                if (q > b || (q == 1 && !neg) || gcd(p, q) != 1) { return; }
                os << " (" << (neg ? "-" : "") << p;
                if (q > 1) { os << '/' << q; }
                os << ')';});}

    protected:
        template<typename V, int N> friend struct InvTable;
        template<typename V> friend struct SqrtData;
        template<class F> friend void sqrtSame(const uint *a, uint p, uint *r, int n, F at);
        static constexpr Word wrap(Word x) { return Word(x & Word(mod() - 1)); }
        // R: the representation of one
        static constexpr Word unit() { if constexpr (Form<C>) { return C::one(); } else { return mod() != 1; } }
        // R: the canonical residue of the representation w
        static constexpr Word plain(Word w) { // guard
            if constexpr (Form<C>) { return mmul(w, 1, 0 - C::montgomery.inv, mod(), true); } else { return w; }}
        // D: a < mod(); R: the value of the canonical residue a
        static constexpr Value from(Word a) { if constexpr (Form<C>) { return at(C::mul(a, C::montgomery.rsq)); } else { return at(a); } }
        template<modint_detail::Integer T> static constexpr Word norm(T a) {
            using U = std::conditional_t<sizeof(T) <= 4, uint, ulng>;
            if constexpr (PowerOfTwo<C>) { return wrap(Word(a)); }
            if constexpr (Form<C>) {
                if constexpr (sizeof(T) == 16) {
                    ulng hi = ulng(ulll(a) >> 64), c = C::cube(); Value r = at(C::mul(ulng(a), C::montgomery.rsq)) + at(C::mul(hi, c));
                    if constexpr (std::is_same_v<T, lll>) { r -= at(c & (0 - (hi >> 63))); }
                    return r.n;}
                else if constexpr (!std::is_signed_v<T>) { return C::mul(ulng(a), C::montgomery.rsq); }
                else if constexpr (Fixed<C>) { return C::mul(ulng(lng(a)) + (C::BIAS & ulng(lng(a) >> 63)), C::montgomery.rsq); }
                else { return C::mul(ulng(lng(a)) + (C::bias.v & ulng(lng(a) >> 63)), C::montgomery.rsq); }}
            if constexpr (!Fixed<C> && sizeof(T) <= 4 && std::is_same_v<Word, ulng>) {
                if (!__builtin_constant_p(a) && mod() >> 32) [[likely]] { return ulng(lng(a)) + (mod() & ulng(lng(a) >> 63)); }}
            if constexpr (!Fixed<C> && (sizeof(T) <= 4 || std::is_same_v<Word, ulng>)) {
                if (!__builtin_constant_p(a) && C::reducer.mask) [[unlikely]] { return wrap(Word(a)); }}
            if constexpr (sizeof(T) == 16 && (!Fixed<C> || FIXED_MOD<C> == Barrett64::MERSENNE61 || !unitShift(FIXED_MOD<C>))) {
                ulng hi = ulng(ulll(a) >> 64), lo = ulng(a), g = 0;
                if constexpr (std::is_same_v<T, lll>) { g = ulng(lng(hi) >> 63); }
                hi ^= g; lo ^= g; Word r, k = Word(g);
                if constexpr (!Fixed<C> && std::is_same_v<Word, ulng>) {
                    if (hi >= mod()) { hi = C::rem64(hi); }
                    r = C::reciprocal.rem(hi, lo);}
                else if constexpr (!Fixed<C>) {
                    if (C::selc) [[likely]] { r = C::redSel(ulng(C::redSel(hi)) * C::t64.v + C::lazy(lo)); }
                    else { r = C::redJmp(ulng(C::redJmp(hi)) * C::t64.v + C::lazy(lo)); }}
                else if constexpr (std::is_same_v<Word, uint>) { r = C::fold(hi, lo); }
                else { r = C::red(ulll(hi) << 64 | lo); }
                return Word((r ^ k) + (k & mod()));}
            else if constexpr (std::is_same_v<T, lll>) { lll r = a % lll(mod()); return Word(r < 0 ? r + mod() : r); }
            else if constexpr (std::is_same_v<T, ulll>) { return Word(a % mod()); }
            else if constexpr (!std::is_signed_v<T> && Fixed<C> && ulll(FIXED_MOD<C>) >> (8 * sizeof(T) - 1) == 1) {
                return Word(least(a, mod()));}
            else if constexpr (sizeof(T) <= 4 && Fixed<C> && ulng(FIXED_MOD<C>) >> 31 == 0
                               && ulll(FIXED_MOD<C>) >> (8 * sizeof(T) - std::is_signed_v<T>) == 0) {
                ulng x = std::is_signed_v<T> ? ulng(lng(a)) + C::B32 : ulng(a);
                return Word(x - ulng(ulll(x) * C::PM32 >> 64) * mod());}
            else if constexpr (sizeof(T) <= 4 && !Fixed<C> && std::is_same_v<Word, uint>) {
                if constexpr (!std::is_signed_v<T>) { return C::rem32(uint(a)); }
                else if (__builtin_constant_p(a >= 0) && a >= 0) { return C::rem32(uint(a)); }
                else { return Word(subMod(C::rem32(uint(a) ^ (uint(1) << 31)), C::t31.v, mod())); }}
            else if constexpr (!std::is_signed_v<T>) {
                if constexpr (std::is_same_v<Word, uint> && !Fixed<C>) { return C::redCtor(U(a)); }
                else if constexpr (!Fixed<C> && sizeof(T) <= 4) {
                    if (__builtin_constant_p(a) || mod() >> 32) { return C::rem64(U(a)); }
                    return ulng(ulll((C::quot.v + 1) * U(a)) * mod() >> 64);}
                else if constexpr (sizeof(T) == 8) { return Word(C::rem64(U(a))); }
                else { return Word(a); }}
            else if constexpr (Fixed<C> && ulll(FIXED_MOD<C>) >> (8 * sizeof(T) - 1)) {
                return Word(Word(a) + (mod() & Word(a < 0 ? -1 : 0)));}
            else if constexpr (!Fixed<C>) {
                ulng u = ulng(lng(a)) + (C::bias.v & ulng(lng(a) >> 63)); // guard
                if constexpr (std::is_same_v<Word, uint>) { return C::redCtor(u); }
                else { return C::rem64(u); }}
            else { return Word(C::rem64(ulng(a) + (C::BIAS & ulng(lng(a) >> 63)))); }} // guard

        // R: the value of the representation a
        static constexpr Value at(Word a) { Value r; r.n = a; return r; }

        [[gnu::always_inline]] constexpr Value &add(Value a, [[maybe_unused]] bool plain) {
            if constexpr (PowerOfTwo<C>) { n = wrap(n + a.n); return *this; }
#ifdef __x86_64__
            if (!std::is_constant_evaluated() && !plain) {
                Word r = n + a.n, x = n;
                if constexpr (Fixed<C>) {
                    Word s = a.n - mod(); __asm__("add %[s], %[x]; cmovnc %[r], %[x]" : [x] "+&r"(x) : [s] "re"(s), [r] "r"(r) : "cc");}
                else { Word t = mod() - a.n; __asm__("sub %[t], %[x]; cmovb %[r], %[x]" : [x] "+&r"(x) : [t] "r"(t), [r] "r"(r) : "cc"); }
                n = x; return *this;}
#endif
            if (SIGN && plain) { std::make_signed_t<Word> d = n - (mod() - a.n); n = d < 0 ? n + a.n : Word(d); }
            else { n = n >= mod() - a.n ? n - (mod() - a.n) : n + a.n; }
            return *this;}

        template<int N> static constexpr std::array<Word, N> inverses() {
            std::array<Word, N> res{}; Word *t = res.data(); const Word m = mod(); const int n = int(min<ulng>(N, m));
            if (n > 1) { t[1] = 1; }
            if constexpr (C::is_prime) { for (int i = 2; i < n; ++i) { t[i] = Word(m - Wide(m / Word(i)) * t[m % Word(i)] % m); } }
            else {
                std::array<int, N> factor{}; int *low = factor.data();
                for (int i = 2; i < n; ++i) {
                    if (!low[i]) {
                        for (int j = i; j < n; j += i) { if (!low[j]) { low[j] = i; } }
                        Word r = m, s = Word(i), x = 0, y = 1; bool pos = false;
                        while (s) { Word q = r / s, v = r % s; r = s; s = v; v = Word(x + q * y); x = y; y = v; pos = !pos; }
                        if (r == 1) { t[i] = pos ? x : m - x; }}
                    else if (t[low[i]] && t[i / low[i]]) { t[i] = Word(Wide(t[low[i]]) * t[i / low[i]] % m); }}}
            if constexpr (Form<C>) { for (int i = 1; i < n; ++i) { if (t[i]) { t[i] = Word((ulll(t[i]) << 64) % m); } } }
            return res;}
        // D: a >= 2, mod() odd, or mod() even and a odd when EVEN; R: out = a^(-1); N: false for a non-unit, out unchanged
        template<bool EVEN> [[gnu::noinline]] static constexpr bool invBinary(Word a, Value &out) {
            if (!a || !mod()) { __builtin_unreachable(); }
            ulng w = EVEN ? a : mod(), b = EVEN ? mod() : a;
            if constexpr (EVEN) { // guard
                if (std::countl_zero(a) - std::countl_zero(mod()) >= INV_SKEW) { b = mod() % a; if (!b) { return false; } }}
            int k = std::countr_zero(b), n = 0; ulng u = b >> k, v = w, p = 1, q = 0;
            if (!u || !v) { __builtin_unreachable(); }
            if (std::countl_zero(u) - std::countl_zero(v) >= INV_SKEW) { // guard
                ulng r;
                if (v >> 32) { q = v / u; r = v % u; } else { q = uint(v) / uint(u); r = uint(v) % uint(u); }
                if (!r) { if (u != 1) { return false; } v = 1; }
                else { int z = std::countr_zero(r); v = r >> z; p <<= z; k += z; }}
#ifdef __x86_64__
            if (!std::is_constant_evaluated() && u != v) {
                ulng d, t;
                __asm__("1: mov %[v], %[d]; sub %[u], %[d]; rep bsf %[d], %%rcx; mov %[u], %[t]; sub %[v], %[u]; cmovb %[d], %[u]; "
                    "cmovb %[t], %[v]; mov %[p], %[t]; cmovae %[q], %[t]; adc $0, %[n]; lea (%[p],%[q]), %[p]; shr %%cl, %[u]; "
                    "mov %[t], %[q]; shl %%cl, %[q]; add %%ecx, %[k]; cmp %[v], %[u]; jne 1b"
                    : [u] "+r" (u), [v] "+r" (v), [p] "+r" (p), [q] "+r" (q), [n] "+r" (n), [k] "+r" (k), [d] "=&r" (d), [t] "=&r" (t) : : "rcx", "cc");
                if (u != v) { __builtin_unreachable(); }}
#endif
            while (u != v) {
                ulng d = u - v, t = u < v ? p : q; int z = std::countr_zero(d);
                n += u < v; d = u < v ? 0 - d : d;
                v = min(u, v); u = d >> z; p += q; q = t << z; k += z;}
            if (u != 1) { return false; }
            ulng x = n & 1 ? q : p, m = w, ni;
            if constexpr (EVEN) {
                ni = inv64(m);
                if (sizeof(Word) == 8 && k > 64) { x = mmul(x, 1, ni, m); k -= 64; }
                if (k) { x = mmul(x, ulng(1) << (-k & 63), ni, m); }
                out = at(Word(mod() - (mod() * x - 1) * ni)); return true;}
            else if constexpr (!Fixed<C> && sizeof(Word) == 4) {
                if (C::minvOf.v != m) [[unlikely]] { C::minv.v = inv64(m); C::minvOf.v = m; }
                ni = C::minv.v;}
            else { ni = 0 - C::form().inv; }
            if constexpr (Form<C>) { if (k > 64) { k -= 64; } else { x = mmul(x, C::montgomery.rsq, ni, m); } }
            else if (sizeof(Word) == 8 && k > 64) { x = mmul(x, 1, ni, m); k -= 64; }
            out = at(Word(mmul(x, ulng(1) << (-k & 63), ni, m))); return true;}
        // D: mod() odd, s >= SMALL; R: out = s^(-1); N: false when gcd(s, mod()) > 1, out unchanged
        [[gnu::noinline]] static constexpr bool invLarge(Word s, Value &out) {
            if (Word k = mod() - s; k < Word(SMALL)) {
                if constexpr (Fixed<C>) { Word t = InvTable<Value, SMALL>::value[k]; if (t) { out.n = mod() - t; } return t != 0; }
                else {
                    if (cache[k][0] == mod()) { out.n = mod() - cache[k][1]; return true; } // guard
                    if (!invRest(k, out)) { return false; } out.n = mod() - out.n; return true;}}
            if constexpr (FAREY) {
                if (!std::is_constant_evaluated()) {
                    if (fareyOf == mod()) {
                        uint e = fareySlots[ulng(ulll(ulng(s) << 20) * fareyRecip >> 64)], y = e >> 16;
                        lng t = lng(ulng(s) * y) - lng(ulng(e & 65535) * mod());
                        if (ulng i = t < 0 ? -t : t; i < fareyDone) { Value v = from(Word(fareyInv[i])) * from(Word(y)); out = t < 0 ? -v : v; return true; }}
                    else if (fareyAll == mod()) { out = from(Word(fareyInv[s])); return true; }
                    if (fareyAsked != mod()) { fareyAsked = mod(); fareyCalls = 0; fareyAt = fareyNext(); }
                    if (++fareyCalls == fareyAt) { fareyBuild(); }}}
            return invBinary<false>(s, out);}
        // R: the bound on abs(v * y - x * m) for x | y << 16 = fareySlots[v * 2^20 / m]; N: 0 when m gets no tables
        static uint fareyWords(ulng m) {
            if (!C::is_prime || m >> 20 == 0 || m >> 32 != 0) { return 0; }
            return uint(m / 1025 + m / 1024 + (m >> 22) + 4);}
        // R: the misses under mod() before fareyBuild adds its next part; N: 0 when mod() has no table, or all of them
        static uint fareyNext() {
            const ulng m = mod(); const uint w = fareyWords(m), done = fareyOf == m ? fareyDone : 0;
            if (!w || fareyAll == m || done >= w) { return 0; }
            return done >= w - w / 4 && m >> 22 == 0 ? uint(m >> 10)
                   : (w >> (std::is_same_v<Word, uint> ? 9 : Form<C> ? 4 : 6)) + (fareySlots ? 0 : 32768);}
        [[gnu::noinline]] static void fareyBuild() {
            const ulng m = mod(); const uint w = fareyWords(m), room = m >> 22 ? w : uint(m); fareyCalls = fareyAt = 0;
            if (!w) { return; }
            if (!fareySlots) { fareyWalk(); }
            if (fareyOf != m) {
                fareyOf = fareyAll = 0; fareyDone = 2; fareyRecip = ~ulng(0) / m;
                if (fareyRoom < room) { delete[] fareyInv; fareyInv = new uint[room]; fareyRoom = room; }
                fareyInv[0] = 0; fareyInv[1] = 1;}
            const uint lo = fareyDone, hi = lo >= w - w / 4 && room > w ? room : min(w, max(lo + (w + 3) / 4, 1026u)); uint *v = fareyInv; // guard
            if ((AVX2 && std::is_same_v<Word, uint>) || hi >= (Form<C> ? 3145728u : 7340032u)) {
                vector<Value> a(4096), o;
                for (uint i = lo; i < hi; i += 4096) {
                    uint n = min<uint>(4096, hi - i); a.resize(n);
                    for (uint j = 0; j < n; ++j) { a[j] = from(Word(i + j)); }
                    if (!batchInv(a, o)) { return; }
                    for (uint j = 0; j < n; ++j) { v[i + j] = uint(plain(o[j].n)); }}}
            else {
                for (ulng i = lo, q = m / i, r = m % i; i < hi; ++i) {
                    uint x = v[r]; if (!x) { return; }
                    v[i] = uint(m - plain((from(Word(q)) * from(Word(x))).n));
                    if (i * i > m) { if (r >= q) { r -= q; } else { r += i + 1 - q; --q; } } else { q = m / (i + 1); r = m % (i + 1); }}}
            fareyDone = hi; fareyOf = hi < m ? Word(m) : 0; fareyAll = hi < m ? 0 : Word(m); fareyAt = fareyNext();}
        // D: a < SMALL under a dynamic modulus, mod() even, or a = 0; R: out = a^(-1); N: false for a non-unit, out unchanged
        [[gnu::noinline]] static constexpr bool invRest(Word a, Value &out) {
            Word m = mod();
            if constexpr (!Fixed<C>) {
                if (a - 1 < Word(INV_CACHE - 1)) {
                    if constexpr (!Form<C>) { if (!((a | m) & 1)) { return false; } }
                    auto quot = [&](ulng &e) __attribute__((always_inline)) {
                        ulng q = ulng(ulll(m) * INV_RECIP[a] >> 64); e = m - q * a; bool up = e >= a; e -= up ? a : 0; return q + up;};
                    if (a < Word(INV_TINY)) {
                        ulng e, q = quot(e); uint step = INV_STEP<!Fixed<C>>[a][e];
                        if (step == 65535) { return false; }
                        out = from(Word((step & 255) * q + (step >> 8)));}
                    else if (nonunit[a] == m) { return false; }
                    else if (a < Word(INV_WIDE) && ++invWideCalls > ulng(INV_WIDE_FIRST)) {
                        ulng e, q = quot(e); uint step = INV_WIDE_STEP<!Fixed<C>>.v[a * (a - 1) / 2 + e];
                        if (!step) { nonunit[a] = m; return false; }
                        out = from(Word((step & 65535) * q + (step >> 16)));}
                    else if constexpr (Form<C>) { if (!invBinary<false>(a, out)) { nonunit[a] = m; return false; } }
                    else if (!(m & 1 ? invBinary<false>(a, out) : (a & 1) && invBinary<true>(a, out))) { nonunit[a] = m; return false; }
                    cache[a] = {m, out.n}; return true;}}
            if constexpr (!Form<C> && (!Fixed<C> || FIXED_MOD<C> % 2 == 0)) {
                if (!(m & 1)) { return (a & 1) && invBinary<true>(a, out); }}
            if (m != 1) { return false; }
            out = Value(); return true;}
        // E: t = t^(-1), never through the parts of the Farey tables; N: false for a non-unit, t unchanged
        [[gnu::always_inline]] static bool invOne(Value &t) {
            if constexpr (FAREY) {
                if (Word s = t.val(); (mod() & 1) && s >= Word(SMALL) && mod() - s >= Word(SMALL) && fareyAll != mod()) {
                    return invBinary<false>(s, t);}}
            return tryInv(t, t);}

        // R: a^f, with no branch on the bits of f
        [[gnu::noinline, gnu::flatten]] static Value powBlind(Value a, auto f) {
            auto run = [&](bool digits, auto one, auto x, auto mul) __attribute__((always_inline)) {
                return digits ? powDigits(one, x, f, mul) : powSelect(one, x, f, mul);};
            if constexpr (std::is_same_v<Word, uint> ? !requires { requires C::EXACT && C::FC != 1; } : !Fixed<C> && !Form<C>) {
                auto wide = [&](bool digits) __attribute__((always_inline)) {
                    return at(Word(run(digits, ulng(mod() != 1), ulng(a.n),
                                       [](ulng x, ulng y) __attribute__((always_inline)) { return C::mulWide(x, y); })));};
                if constexpr (std::is_same_v<Word, uint>) { return wide(PowerOfTwo<C>); }
                else if (C::small.v > 2) { return wide(false); }}
            bool digits = PowerOfTwo<C>;
            if constexpr (!Fixed<C> && std::is_same_v<Word, ulng>) { digits = C::small.v == 2; }
            return run(digits, at(unit()), a, [](Value x, Value y) __attribute__((always_inline)) { return x * y; });}
        [[gnu::always_inline]] static Value blind(Value a, auto b) { return hi64(b) ? powBlind(a, b) : powBlind(a, ulng(b)); }
        [[gnu::always_inline]] static constexpr Value binary(Value a, auto b) {
            if constexpr (std::is_same_v<Word, uint>) { // guard
                return at(Word(powBits(ulng(mod() != 1), ulng(a.n), b,
                                       [](ulng x, ulng y) __attribute__((always_inline)) { return C::mulWide(x, y); })));}
            else if constexpr (Form<C>) {}
            else if constexpr (!Fixed<C>) {
                if (!std::is_constant_evaluated() && mod() == Barrett64::MERSENNE61) {
                    using M = Context<ulng, Barrett64::MERSENNE61, 0>;
                    return at(powBits(ulng(1), a.n, b, [](ulng x, ulng y) __attribute__((always_inline)) { return M::prod(x, y); }));}
                if (!std::is_constant_evaluated() && C::small.v == 0) {
                    return at(powBits(ulng(1), a.n, b, [](ulng x, ulng y) __attribute__((always_inline)) { return C::reciprocal.mul(x, y, true); }));}
                if (ulng k = mod() - 1; !std::is_constant_evaluated() && C::small.v == 2) {
                    return at(powBits(ulng(mod() != 1), a.n, b, [k](ulng x, ulng y) __attribute__((always_inline)) { return x * y & k; }));}}
            else if constexpr (requires { requires C::LONG; }) { // guard
                if (!std::is_constant_evaluated()) {
                    return at(powBits(ulng(1), a.n, b, [](ulng x, ulng y) __attribute__((always_inline)) { return C::reciprocal.mul(x, y, true); }));}}
            return powBits(at(unit()), a, b, [](Value x, Value y) __attribute__((always_inline)) { return x * y; });}
        // D: a dynamic 64-bit word, small > 2; R: a^b
        [[gnu::noinline]] static Value powSmall(Value a, auto b) {
            ulng one = mod() != 1;
            return at(powBits(one, ulng(a.n), b, [](ulng x, ulng y) __attribute__((always_inline)) { return C::mulWide(x, y); }));}
        // R: the least exponent at which pow leaves the binary loop
        [[gnu::always_inline]] static constexpr ulng leaveAt() {
            if constexpr (Direct<C>) { return POW_TRACK; }
            else if constexpr (Form<C>) { return POW_MONT; }
            else if constexpr (!Fixed<C>) { return C::mthr.v; }
            else if constexpr (ulng(C::MOD) >> 32 == 0) { return POW_TRACK; }
            else if constexpr ((C::MOD & 1) && C::MOD != Barrett64::MERSENNE61) { return ulng(C::MOD) >> 63 ? POW_MONT63 : POW_MONT; }
            else { return C::ORD; }}
        // D: b >= leaveAt(), at run time; R: a^b; E: *seen = b mod 2^64 if b >= POW_TRACK, except where leaveAt() is C::ORD
        [[gnu::always_inline]] static Value leave(Value a, auto b, ulng *seen) {
            auto changed = [&]() __attribute__((always_inline)) { // guard
                return seen && atLeast(b, POW_TRACK) && ulng(b) != std::exchange(*seen, ulng(b));};
            if constexpr (Direct<C>) { if (changed()) { return blind(a, b); } }
            else {
                auto mont = [&](bool select) __attribute__((always_inline)) {
                    auto run = [&](auto e) __attribute__((always_inline)) {
                        return at(select ? powMont<true, Form<C>>(C::form(), a.n, e) : powMont<false, Form<C>>(C::form(), a.n, e));};
                    return hi64(b) ? run(b) : run(ulng(b));};
                if constexpr (Form<C>) { return mont(changed()); }
                else if constexpr (!Fixed<C>) {
                    bool select = changed();
                    if (C::small.v > 2) { if (!select) { return powSmall(a, b); } }
                    else if (C::mont) { return mont(select); }
                    if (select && C::small.v) { return blind(a, b); }}
                else if constexpr (ulng(C::MOD) >> 32 == 0) {
                    bool select = changed();
                    if constexpr (C::MOD & 1) { if (atLeast(b, select ? POW_FIXED_CHANGED : POW_FIXED)) { return mont(select); } }
                    if (select) { return blind(a, b); }}
                else if constexpr ((C::MOD & 1) && C::MOD != Barrett64::MERSENNE61) { return mont(changed()); }}
            return binary(a, b);}
        // R: a^b outside pow's own dispatch (root powers)
        [[gnu::always_inline]] static constexpr Value power(Value a, auto b, ulng *seen = nullptr) {
            if constexpr (!Direct<C>) { if (!std::is_constant_evaluated() && atLeast(b, leaveAt())) { return leave(a, b, seen); } }
            return binary(a, b);}
        // D: b >= C::order(); R: a^b, by the exponent C::shrink reduces, or its mask under a static power of two
        [[gnu::noinline]] static Value powOver(Value a, auto b) {
            if constexpr (!Fixed<C>) { if (!~C::ord.v) { return leave(a, b, &last); } }
            if constexpr (!requires { requires C::LAMBDA[0] != 0; }) { if (!(mod() & 1 ? a.n != 0 : (a.n & 1) != 0)) { return Value(); } }
            if constexpr (requires { requires C::ORD == 64 && (C::is_prime || C::LAMBDA[0] != 0); }) {
                ulng t = C::shrinkInline(b);
                if (t != std::exchange(last, t)) { return blind(a, t); }
                return binary(a, t);}
            else if constexpr (PowerOfTwo<C>) { return pow(a, ulng(b) & (C::ORD - 1)); }
            else { return pow(a, C::shrink(b)); }}

        // D: mod() = q * 2^s + 1 prime, s >= 2; R: tab[k] = z^(q * 2^k) for a non-residue z, of order 2^(s - k)
        static constexpr std::array<Word, 64> sqrtRoots(int s) {
            std::array<Word, 64> tab{};
            for (Word z = 3; plain(tab[s - 1]) < 2; z += 2) {
                if (z < 512 && jacobi(mod() % z, z) != -1) { continue; }
                ulng none = 0; Value c = rootPower(raw(z), (mod() - 1) >> s, &none);
                for (int k = 0; k < s; ++k, c *= c) { tab[k] = c.n; }}
            return tab;}
        static constexpr int sqrtWidth(int s) { int k = (s + SQRT_WIDTH - 1) / SQRT_WIDTH; return (s + k - 1) / k; }
        template<bool WIDE, int K, int N> [[gnu::always_inline]] static constexpr int sqrtSlot(const SqrtTable<K, N> &t, int b, Word g) {
            if constexpr (WIDE) { ulng h = ulng(g) * t.mult; return t.slot[h * t.disp[h >> (64 - b)] >> (63 - b)]; }
            else { return t.slot[Word(g * Word(t.mult)) >> (std::numeric_limits<Word>::digits - b - SQRT_SLACK)]; }}
        // E: out[v] = g^(v / step) for the multiples v < n of step
        static constexpr void sqrtPowers(Word *out, Value g, int n, int step = 1) {
            if (std::is_constant_evaluated()) {
                Word p = plain(g.n), x = unit(), m = mod(); for (int v = 0; v < n; v += step) { out[v] = x; x = Word(Wide(x) * p % m); }}
            else {
                out[0] = unit(); // guard
                for (int len = step; len < n; len *= 2, g *= g) {
                    for (int v = 0; v < len; v += step) { out[len + v] = (at(out[v]) * g).n; }}}}
        // E: part & 1 fills r.half and r.diag, part & 2 the slots and r.ok, for mod() = q * 2^s + 1
        template<int K, int N> static constexpr void sqrtBuild(SqrtTable<K, N> &r, int s, int width = SQRT_WIDTH, int part = 3) {
            auto tab = sqrtRoots(s); int k = (s + width - 1) / width, b = (s + k - 1) / k, o = s - b * k, n = 1 << b;
            auto fill = [&](std::array<Word, N> &row, int e) { sqrtPowers(row.data(), at(tab[max(e, 0)]), n, 1 << max(-e, 0)); };
            if (part & 1) {
                for (int d = 1; d < k; ++d) { fill(r.diag[d - 1], s - b * (d + 1)); }
                for (int j = 0; j < k; ++j) { fill(r.half[j], o + b * j - 1); }}
            if (!(part & 2)) { return; }
            constexpr int D = std::numeric_limits<Word>::digits; using Slot = typename SqrtTable<K, N>::Slot;
            bool fixed = std::is_constant_evaluated(); int i = 0; ulng m = 0; r.b = b; r.k = k; r.ok = false;
            auto *w = fixed ? new SqrtScratch<N>{} : &sqrtScratch<N>; auto &key = w->key; Value hi = at(tab[s - b]);
            for (int e = s - b + 1; e < s; ++e) { hi *= at(tab[e]); }
            sqrtPowers(key, hi, n);
            if (b <= 8) {
                for (int trial = 1; i < n && trial <= (fixed ? 1 << 16 : 1 << 10); ++trial) {
                    m = m * 6364136223846793005 + 1442695040888963407; r.mult = m >> (64 - D) | 1;
                    for (i = 0; i < n; ++i) {
                        Word j = Word(key[i] * Word(r.mult)) >> (D - b - SQRT_SLACK); int was = r.slot[j];
                        if (was < i && Word(key[was] * Word(r.mult)) >> (D - b - SQRT_SLACK) == j) { break; }
                        r.slot[j] = Slot(i);}}
                r.ok = i == n;}
            else {
                auto *slot = r.slot.data(); auto *disp = r.disp.data();
                for (int trial = 1; !r.ok && trial <= 64; ++trial) {
                    m = m * 6364136223846793005 + 1442695040888963407; const ulng mult = r.mult = m | 1; const int top = 64 - b; int j = 0;
                    if (trial > 1 || !fixed) { for (i = 0; i < n; ++i) { w->head[i] = 0; w->used[2 * i] = w->used[2 * i + 1] = false; } }
                    for (i = n; i > 0; --i) { ulng x = key[i - 1] * mult; w->h[i] = x; w->next[i] = w->head[x >> top]; w->head[x >> top] = i; }
                    for (; j < n; ++j) {
                        uint d = 1;
                        for (i = w->head[j]; i && d < 65536;) {
                            ulng to = w->h[i] * d >> (top - 1);
                            if (!w->used[to]) { w->used[to] = true; slot[to] = Slot(i - 1); i = w->next[i]; }
                            else { for (int g = w->head[j]; g != i; g = w->next[g]) { w->used[w->h[g] * d >> (top - 1)] = false; } d += 2; i = w->head[j]; }}
                        if (i) { break; }
                        disp[j] = uint16_t(d);}
                    r.ok = j == n;}}
            if (fixed) { delete w; }}
        static constexpr auto sqrtStatic() {
            auto r = SqrtData<Value>::slots; sqrtBuild(r, std::countr_zero(Word(C::MOD - 1)), SQRT_WIDTH, 1); return r;}
        static constexpr auto sqrtSlots() {
            constexpr int S = std::countr_zero(Word(C::MOD - 1)), B = sqrtWidth(S), KS = (S + B - 1) / B;
            SqrtTable<KS, 1 << B> r{}; sqrtBuild(r, S, SQRT_WIDTH, 2); return r;}
        // D: a != 0, t built for mod() = q * 2^s + 1; R: a root of a; N: 0 for a non-residue
        template<bool WIDE, int K, int N> [[gnu::always_inline]] static constexpr Value sqrtWindows(const SqrtTable<K, N> &t, int s, Value a) {
            constexpr bool FIX = Fixed<C>; // guard
            const int b = FIX ? std::countr_zero(uint(N)) : t.b, k = FIX ? K : t.k, o = s - b * k; int i[8]{};
            Value w = rootOdd(a, s), x = a * w, p[8]; p[k - 1] = x * w;
            for (int j = k - 1; j-- > 0;) { p[j] = p[j + 1]; for (int e = 0; e < b; ++e) { p[j] *= p[j]; } }
            for (int j = 0; j < k; ++j) {
                Value u = p[j];
                for (int d = 1; d <= j; ++d) { u *= at(t.diag[d - 1][i[j - d]]); }
                i[j] = sqrtSlot<WIDE>(t, b, u.n);
                if (!j && (i[0] >> -o & 1)) { return 0; }
                x *= at(t.half[j][i[j]]);}
            return x;}
        [[gnu::always_inline]] static constexpr SqrtCache &sqrtState(int s) {
            SqrtCache &sc = sqrtCache;
            if (sc.mod != mod()) {
                const bool one = mod() == 1; // guard
                sc.mod = mod(); sc.calls = 0; sc.rooted = false; sc.table.ok = false; sc.table.k = one ? 0 : 64;
                sc.wide = !one && s * s > (std::is_same_v<Word, uint> ? 15 : 9) * std::bit_width(mod());}
            return sc;}
        // R: whether call 2^c + 1 has a step in the schedule; E: takes that step
        [[gnu::always_inline]] static constexpr bool sqrtStep(SqrtCache &sc, int s, int c) {
            const int w = max(4, (s + int(sizeof(Word)) - 1) / int(sizeof(Word))),
                      j = c == SQRT_FIRST[sizeof(Word) == 8][w - 4] ? w : c == 6 ? 8 : c >= 10 ? c - 1 : 0;
            if (j && s && (s + j - 1) / j < sc.table.k) { sqrtBuild(sc.table, s, j); }
            return j;}
        // R: the calls after a run of n roots, for the caller to set; E: takes the run's last step; N: -1 when none is near
        static int sqrtAhead(int n) {
            const int s = std::countr_zero(Word(mod() - 1)); SqrtCache &sc = sqrtState(s); const uint t = min(uint(sc.calls) + uint(n), 131073u);
            for (int c = int(std::bit_width(t / 3)) + 1; c >= 2; --c) {
                if (sqrtStep(sc, s, c)) { sc.calls = 131073; return int(t); }}
            return -1;}
        [[gnu::noinline]] static constexpr Value rootPowerOut(Value a, ulng b) { return power(a, b); } // guard
        // R: a^b; E: tracks b in *seen, else in rootLast, under a dynamic modulus
        [[gnu::always_inline]] static constexpr Value rootPower(Value a, ulng b, ulng *seen = nullptr) {
            if constexpr (Fixed<C>) { if constexpr (Direct<C>) { return rootPowerOut(a, b); } else { return power(a, b); } }
            else if constexpr (Direct<C>) { return b != std::exchange(seen ? *seen : rootLast, b) ? powBlind(a, b) : rootPowerOut(a, b); }
            else { return power(a, b, seen ? seen : &rootLast); }}
        // R: x^(2^K - 1) under mul
        template<int K> [[gnu::always_inline]] static constexpr auto powOnes(auto x, auto mul) {
            if constexpr (K == 1) { return x; }
            else if constexpr (K % 2) { auto f = powOnes<K - 1>(x, mul); return mul(mul(f, f), x); }
            else { auto f = powOnes<K / 2>(x, mul), g = f; for (int i = 0; i < K / 2; ++i) { g = mul(g, g); } return mul(g, f); }}
        template<ulng E> static constexpr Value rootFixed(Value a) {
            constexpr int W = std::bit_width(E), K = E ? std::countl_one(E << (64 - W)) : 0, T = W - K;
            constexpr ulng L = T ? E & ((ulng(1) << T) - 1) : 0;
            if constexpr (K >= ROOT_ONES) {
                auto go = [](auto x, auto mul) __attribute__((always_inline)) {
                    auto r = powOnes<K>(x, mul), y = x, z = x; bool any = false;
                    for (int i = 0; i < T; ++i) {
                        r = mul(r, r);
                        if (L >> i & 1) { z = any ? mul(z, y) : y; any = true; }
                        if (L >> i >> 1) { y = mul(y, y); }}
                    return any ? mul(r, z) : r;};
                if constexpr (Form<C> || (!Direct<C> && (C::MOD & 1) && C::MOD != Barrett64::MERSENNE61)) {
                    if (!std::is_constant_evaluated()) {
                        const Montgomery64 &c = C::form(); ulng ni = 0 - c.inv, m = c.mod;
                        auto run = [&](auto mul) __attribute__((always_inline)) {
                            if constexpr (Form<C>) { ulng r = go(a.n, mul); return at(r - (r >= m ? m : 0)); }
                            else { return from(mmul(go(mul(a.n, c.rsq), mul), 1, ni, m)); }};
                        if constexpr (ulng(C::MOD) >> 62) { return run([&](ulng x, ulng y) __attribute__((always_inline)) { return mmul(x, y, ni, m); }); }
                        else { return run([&](ulng x, ulng y) __attribute__((always_inline)) { return mmulLazy(x, y, ni, m); }); }}}
                return go(a, [](Value x, Value y) __attribute__((always_inline)) { return x * y; });}
            return rootPower(a, E);}
        [[gnu::always_inline]] static constexpr Value root34(Value a) {
            if constexpr (Fixed<C>) { return rootFixed<ulng(C::MOD) / 4 + 1>(a); } else { return rootPower(a, mod() / 4 + 1); }}
        [[gnu::always_inline]] static constexpr Value rootOdd(Value a, int s) {
            if constexpr (Fixed<C>) { return rootFixed<((ulng(C::MOD) - 1) >> std::countr_zero(ulng(C::MOD) - 1)) / 2>(a); }
            else { return rootPower(a, ((mod() - 1) >> s) / 2); }}

        // D: LS scalar chains or 8 * NV AVX2 lanes, MONT on Montgomery products; R: out[i] = a[i]^(-1); N: false, out unchanged
        template<int LS, int NV, bool MONT> [[gnu::noinline]] static bool batchChains(const vector<Value> &a, vector<Value> &out) {
            constexpr int L = NV ? 8 * NV : LS;
            int k = int(a.size()), i = 0, top = k - k % L;
            vector<Value> r(k); Value t; Word p[L + 1], pre[L + 2], one = unit();
            for (int c = 0; c <= L; ++c) { p[c] = one; }
            [[maybe_unused]] ulng ni = 0, m = mod();
            if constexpr (MONT) { ni = 0 - C::form().inv; }
            [[maybe_unused]] auto mul = [&](Word x, Word y) __attribute__((always_inline)) {
                if constexpr (MONT) { return Word(mmul(x, y, ni, m)); } else { return C::mul(x, y); }};
#ifdef __AVX2__
            [[maybe_unused]] std::conditional_t<(NV > 0), Montgomery32, uint> mg(NV ? uint(mod()) : 1u); [[maybe_unused]] __m256i v[4];
            [[maybe_unused]] auto mul8 = [](const auto &g, __m256i x, __m256i y) __attribute__((always_inline, flatten)) { // guard
                return g.mul8(x, y, false);};
            if constexpr (NV > 0) {
                unrolled<NV>([&](int c) __attribute__((always_inline)) { v[c] = _mm256_set1_epi32(1); });
                for (; i < top; i += L) {
                    unrolled<NV>([&](int c) __attribute__((always_inline)) {
                        __m256i x = mg.load(&a[i + 8 * c].n); mg.store(&r[i + 8 * c].n, v[c]); v[c] = mul8(mg, v[c], x);});}
                unrolled<NV>([&](int c) __attribute__((always_inline)) { mg.store(p + 8 * c, v[c]); });}
#endif
            if constexpr (!NV) {
                for (; i < top; i += L) {
                    for (int c = 0; c < L; ++c) { r[i + c].n = p[c]; p[c] = mul(p[c], a[i + c].n); }}}
            for (i = top; i < k; ++i) { r[i].n = p[L]; p[L] = C::mul(p[L], a[i].n); }
            pre[0] = one;
            for (int c = 0; c <= L; ++c) { pre[c + 1] = C::mul(pre[c], p[c]); }
            t.n = pre[L + 1];
            if (!invOne(t)) { return false; }
            for (int c = L + 1; c-- > 0;) { Word w = p[c]; p[c] = C::mul(t.n, pre[c]); t.n = C::mul(t.n, w); }
            for (i = k; i-- > top;) { Word w = a[i].n; r[i].n = C::mul(r[i].n, p[L]); p[L] = C::mul(p[L], w); }
#ifdef __AVX2__
            if constexpr (NV > 0) {
                unrolled<NV>([&](int c) __attribute__((always_inline)) { v[c] = mg.load(p + 8 * c); });
                for (i = top; i > 0; i -= L) {
                    unrolled<NV>([&](int c) __attribute__((always_inline)) {
                        Word *o = &r[i - L + 8 * c].n; __m256i x = mg.load(&a[i - L + 8 * c].n);
                        mg.store(o, mul8(mg, mg.load(o), v[c])); v[c] = mul8(mg, v[c], x);});}}
#endif
            if constexpr (!NV) {
                for (i = top; i > 0; i -= L) {
                    for (int c = 0; c < L; ++c) { Word w = a[i - L + c].n; r[i - L + c].n = mul(r[i - L + c].n, p[c]); p[c] = mul(p[c], w); }}}
            out = std::move(r); return true;}
        // D: n <= 18, chunk < 10^n; R: r * 10^n + chunk
        [[gnu::always_inline]] static Value append(Value r, uint n, ulng chunk) {
            if constexpr (Fixed<C> || Form<C> || std::is_same_v<Word, uint>) {
                if (!r.n) { return Fixed<C> && !Form<C> && FIXED_MOD<C> >= P10[18] ? at(Word(chunk)) : Value(chunk); }} // guard
            if constexpr (Form<C>) {
                ulng x = C::mul(r.n, P10[n]) + chunk;
                if constexpr (!Fixed<C> || FIXED_MOD<C> > ~ulng(0) - P10[18]) { x += x < chunk ? 0 - mod() : 0; }
                return at(C::mul(x, C::montgomery.rsq));}
            else if constexpr (std::is_same_v<Word, ulng> && (!Fixed<C> || requires { requires C::LONG; })) {
                ulll x = ulll(r.n) * P10[n] + chunk; return at(C::reciprocal.rem(ulng(x >> 64), ulng(x)));}
            else { return r * Value(P10[n]) + Value(chunk); }}
        [[gnu::noinline]] static Value appendOut(Value r, uint n, ulng chunk) { return append(r, n, chunk); } // guard
        // D: e - s < 8, e - 8 readable; R: the token's end and value; N: a null end unless white space ends it there
        [[gnu::noinline]] static std::pair<const char *, Value> tail(const char *s, const char *e, const std::ctype<char> *ct, bool neg,
                                                                     Value r, ulng chunk, uint n) {
            uint left = uint(e - s);
            if (!left) { return {}; }
            ulng c; std::memcpy(&c, e - 8, 8); c = (c >> 8 * (8 - left)) ^ 0x3030303030303030;
            uint k = uint(std::countr_zero((c | (c + 0x7676767676767676)) & 0x8080808080808080)) >> 3;
            if (k == left) { return {}; }
            if (k) {
                c <<= 64 - 8 * k;
                c = (c * 10 + (c >> 8)) & 0x00ff00ff00ff00ff; c = (c * 100 + (c >> 16)) & 0x0000ffff0000ffff; c = (c * 10000 + (c >> 32)) & 0xffffffff;
                if (n + k > 18) { r = appendOut(r, n, chunk); chunk = 0; n = 0; }
                chunk = P10[k] * chunk + c; n += k; s += k;}
            if (!n || !ct->is(std::ctype_base::space, *s)) { return {}; }
            r = appendOut(r, n, chunk);
            return {s, neg ? -r : r};}
        // D: with MORE, r, chunk and n hold the digits before s; R: the end and value of the token; N: a null end
        template<bool MORE, bool TAIL>
        [[gnu::always_inline]] static std::pair<const char *, Value> digits(const char *s, const char *lim, const std::ctype<char> *ct,
                                                                            bool neg, Value r, ulng chunk, uint n) {
            for (uint k = MORE ? n : 8; k == 8;) {
                if (s > lim) { if constexpr (TAIL) { return tail(s, lim + 8, ct, neg, r, chunk, n); } else { return {}; } }
                ulng c; std::memcpy(&c, s, 8); c ^= 0x3030303030303030;
                ulng bad = (c | (c + 0x7676767676767676)) & 0x8080808080808080;
                k = bad ? uint(std::countr_zero(bad)) >> 3 : 8;
                if (k == 0) { break; }
                c <<= 64 - 8 * k;
                c = (c * 10 + (c >> 8)) & 0x00ff00ff00ff00ff; c = (c * 100 + (c >> 16)) & 0x0000ffff0000ffff; c = (c * 10000 + (c >> 32)) & 0xffffffff;
                if (n + k > 18) {
                    if constexpr (!MORE) { auto [t, v] = scanLong(s + k, lim, ct, append(r, n, chunk), c, k); return {t, neg ? -v : v}; }
                    else { r = appendOut(r, n, chunk); chunk = 0; n = 0; }}
                chunk = P10[k] * chunk + c; n += k; s += k;}
            if (!n || !ct->is(std::ctype_base::space, *s)) { return {}; }
            r = append(r, n, chunk);
            return {s, neg ? -r : r};}
        [[gnu::noinline]] static std::pair<const char *, Value> scanLong(const char *s, const char *lim, const std::ctype<char> *ct, Value r,
                                                                         ulng chunk, uint n) {
            return digits<true, false>(s, lim, ct, false, r, chunk, n);}
        // R: the end and value of the token at q; N: a null end unless it ends eight bytes clear of e
        template<bool TAIL>
        [[gnu::always_inline]] static std::pair<const char *, Value> scan(const char *q, const char *e, const std::ctype<char> *ct) {
            if (e - q < 8) { return {}; }
            bool neg = false;
            if (*q == '-' || *q == '+') [[unlikely]] { neg = *q == '-'; __asm__("" : "+r"(q)); ++q; } // guard
            return digits<false, TAIL>(q, e - 8, ct, neg, Value(), 0, 0);}
        [[gnu::noinline]] static istream &readSlow(istream &is, Value &a, const std::ctype<char> *ct) {
            std::ios::iostate err = std::ios::goodbit; int c = EOF; bool peeked = false;
            if (!is.good()) { is.setstate(std::ios::failbit); return is; }
            try {
                if (is.tie()) { is.tie()->flush(); }
                if (is.flags() & std::ios::skipws) {
                    if (!ct) { throw std::bad_cast(); }
                    for (c = is.rdbuf()->sgetc(); c != EOF && ct->is(std::ctype_base::space, char(c));) { c = is.rdbuf()->snextc(); }
                    if (c == EOF) { err |= std::ios::eofbit; }
                    peeked = true;}}
            catch (...) {
                try { is.setstate(std::ios::badbit); } catch (...) {}
                if (is.exceptions() & std::ios::badbit) { throw; }}
            if (!is.good() || err) { is.setstate(err | std::ios::failbit); return is; }
            bool any = false, bad = false, neg = false; Value r; ulng chunk = 0; uint n = 0;
            try {
                if (!ct) { ct = &std::use_facet<std::ctype<char>>(is.getloc()); }
                std::streambuf *sb = is.rdbuf();
                std::streamsize left = is.width() > 0 ? is.width() : std::numeric_limits<std::streamsize>::max();
                if (is.width() == 0) {
                    const char *g = (sb->*&Area::gptr)();
                    if (auto [t, v] = scan<true>(g, (sb->*&Area::egptr)(), ct); t && ulng(t - g) <= INT_MAX) {
                        a = v; (sb->*&Area::gbump)(int(t - g)); return is;}}
                if (!peeked) { c = sb->sgetc(); }
                auto more = [&]() { return left > 0 && c != EOF && (uint(c - '0') < 10 || !ct->is(std::ctype_base::space, char(c))); };
                if (c == '+' || c == '-') { neg = c == '-'; any = true; --left; c = sb->snextc(); }
                for (; more(); c = sb->snextc(), --left) {
                    any = true;
                    if (c < '0' || c > '9') { bad = true; continue; }
                    if (n == 18) { r = appendOut(r, n, chunk); chunk = 0; n = 0; }
                    chunk = 10 * chunk + ulng(c - '0'); ++n;}
                if (left > 0 && c == EOF) { err |= std::ios::eofbit; }
                is.width(0);}
            catch (...) {
                try { is.setstate(std::ios::badbit); } catch (...) {}
                if (is.exceptions() & std::ios::badbit) { throw; }}
            if (!any) { err |= std::ios::failbit; }
            if (err) { is.setstate(err); }
            if (is.fail()) { return is; }
            if (bad || !n) { is.setstate(std::ios::failbit); return is; }
            r = append(r, n, chunk);
            a = neg ? -r : r; return is;}
    };

    // D: p prime, a < p; R: min(x, p - x) with x^2 = a mod p; N: UINT_MAX
    [[gnu::noinline]] inline uint sqrtOne(uint a, uint p) {
        using T = Value<Context<uint, 0, INT_MIN>>;
        if (T::mod() != p) {
            if (!p) { return UINT_MAX; } // guard
            T::setMod(p, 1);}
        T r; return trySqrt(T::raw(a), r) ? r.val() : UINT_MAX;}
    // D: p = 1 mod 8 prime, without AVX2; E: r[at(k)] = the root of a[at(k)] modulo p for k < n, as sqrtOne
    template<class F> [[gnu::noinline]] inline void sqrtSame(const uint *a, uint p, uint *r, int n, F at) {
        using T = Value<Context<uint, 0, INT_MIN>>;
        if (T::mod() != p) { T::setMod(p, 1); }
        const int after = T::sqrtAhead(n);
        for (int k = 0; k < n; ++k) { const int i = at(k); assert(a[i] < p); r[i] = a[i] < 2 ? a[i] : sqrtOne(a[i], p); }
        if (after >= 0) { T::sqrtCache.calls = after; }}
    // SQRT_GROUP = the least average of queries per repeated prime at which sqrtGroups puts each prime together
    constexpr int SQRT_GROUP = 4;
    // D: without AVX2; E: r[i] = the root of a[i] modulo p[i] for i in idx[0, m), as sqrtOne, and idx reordered
    inline void sqrtGroups(const uint *a, const uint *p, uint *r, uint *idx, int m) {
        if (m >= 4 * SQRT_GROUP) {
            const int b = std::bit_width(uint(m)) + 1; uint few[1024]; vector<uint> many(m > 128 ? (size_t(1) << b) + 4 * size_t(m) : 0);
            uint *slot = m > 128 ? many.data() : few, *key = slot + (1 << b), *at = key + m, *id = at + m, *to = id + m, last = 0;
            int d = 0, runs = 0, g = 0, once = 0, far = 0;
            if (m <= 128) { std::fill(slot, key, 0u); }
            for (int k = 0; k < m && far < 4 * m; ++k) {
                const uint q = p[idx[k]];
                if (q != last) {
                    uint h = q * 2654435761u >> (32 - b);
                    while (slot[h] && key[slot[h] - 1] != q && ++far < 4 * m) { h = (h + 1) & ((1u << b) - 1); }
                    if (!slot[h]) { key[d] = q; slot[h] = uint(++d); }
                    g = int(slot[h]) - 1; ++runs; last = q;}
                id[k] = uint(g);}
            if (d < runs && far < 4 * m) {
                std::fill(at, at + d, 0u);
                for (int k = 0; k < m; ++k) { ++at[id[k]]; }
                for (int j = 0, sum = 0; j < d; ++j) { once += at[j] == 1; sum += int(std::exchange(at[j], uint(sum))); }
                if (SQRT_GROUP * (d - once) <= m - once) {
                    for (int k = 0; k < m; ++k) { to[at[id[k]]++] = idx[k]; }
                    std::copy(to, to + m, idx);}}}
        for (int k = 0; k < m;) {
            const int i = int(idx[k]); const uint q = p[i]; int len = 1;
            if (q % 8 == 1) { while (k + len < m && p[idx[k + len]] == q) { ++len; } }
            if (len > 3) { sqrtSame(a, q, r, len, [&](int j) { return int(idx[k + j]); }); k += len; }
            else { r[i] = a[i] < 2 ? a[i] : sqrtOne(a[i], q); ++k; }}}
    inline constexpr std::array<uint, 16> SQRT_Z{3, 5, 7, 13, 11, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59};
    // SQRT_QR[k] bit r = r is a square modulo SQRT_Z[k]
    inline constexpr std::array<ulng, 16> SQRT_QR = [] {
        std::array<ulng, 16> t{};
        for (int k = 0; k < 16; ++k) { for (uint r = 0; r < SQRT_Z[k]; ++r) { t[k] |= ulng(1) << (r * r % SQRT_Z[k]); } }
        return t;}();
    // SQRT_FOLD[v] = the first of 3, 5, 7, 13 that is a non-residue of the primes p = 1 mod 4 with p = v mod 4095, else 0
    inline constexpr std::array<uint8_t, 8446> SQRT_FOLD = [] {
        std::array<uint8_t, 8446> t{};
        for (uint v = 0; v < 8446; ++v) {
            for (int k = 3; k >= 0; --k) { if (!(SQRT_QR[k] >> (v % SQRT_Z[k]) & 1)) { t[v] = uint8_t(SQRT_Z[k]); } }}
        return t;}();
    // D: p = 1 mod 4 prime, p > 59; R: a small non-residue of p; N: 0 when SQRT_Z has none
    [[gnu::always_inline]] inline uint sqrtNonResidue(uint p) {
        if (uint z = SQRT_FOLD[(p & 4095) + (p >> 12 & 4095) + (p >> 24)]) { return z; }
        for (int k = 0; k < 16; ++k) { if (!(SQRT_QR[k] >> (p % SQRT_Z[k]) & 1)) { return SQRT_Z[k]; } }
        return 0;}
    constexpr int SQRT_WIN = 3;
    // split[w][n] = the low bits an n-bit logarithm finds first; win[n], kept[n] = the best w, its table to build or kept
    struct SqrtPlan { uint8_t split[SQRT_WIN + 1][32], win[32], kept[32]; };
    inline constexpr SqrtPlan SQRT_PLAN = [] {
        SqrtPlan r{}; int cost[SQRT_WIN + 1][32]{};
        for (int w = 1; w <= SQRT_WIN; ++w) {
            for (int n = 1; n < 32; ++n) {
                cost[w][n] = n <= w ? 1 << (n - 1) : INT_MAX; r.split[w][n] = uint8_t(n);
                for (int k = 1; k < n; ++k) {
                    if (int c = cost[w][k] + cost[w][n - k] + 3 * n; c < cost[w][n]) { cost[w][n] = c; r.split[w][n] = uint8_t(k); }}}}
        for (int n = 1; n < 32; ++n) {
            for (int w = 1, built = INT_MAX, kept = INT_MAX; w <= min(n, SQRT_WIN); ++w) {
                if (int c = cost[w][n] + 3 * ((1 << (w - 1)) - w); c < built) { built = c; r.win[n] = uint8_t(w); }
                if (cost[w][n] < kept) { kept = cost[w][n]; r.kept[n] = uint8_t(w); }}}
        return r;}();
#ifdef __AVX2__
    using SqrtVec = uint __attribute__((vector_size(32)));
    // SQRT_FEW = the least batch of sqrtStreams; SQRT_COST[hard][j] = tens of cycles of a query alone (j = 0), of j vectors
    constexpr int SQRT_FEW = 4, SQRT_COST[2][5] = {{35, 108, 122, 138, 164}, {57, 229, 279, 329, 410}};
    // R: y where the top bit of m is set, else x
    [[gnu::always_inline]] inline SqrtVec lanePick(SqrtVec x, SqrtVec y, SqrtVec m) {
        return SqrtVec(_mm256_blendv_ps(__m256(x), __m256(y), __m256(m)));}
    [[gnu::always_inline]] inline SqrtVec laneMin(SqrtVec x, SqrtVec y) { return SqrtVec(_mm256_min_epu32(__m256i(x), __m256i(y))); }
    [[gnu::always_inline]] inline SqrtVec laneEq(SqrtVec x, auto y) { return SqrtVec(x == y); }
    // D: x = 0 or a power of two below 2^31; R: log2(x), any value for x = 0
    [[gnu::always_inline]] inline SqrtVec laneLog(SqrtVec x) { return (SqrtVec(_mm256_cvtepi32_ps(__m256i(x))) >> 23) - 127; }
    // R: the odd lanes moved to the even ones
    [[gnu::always_inline]] inline SqrtVec laneOdd(SqrtVec x) { return SqrtVec(_mm256_srli_epi64(__m256i(x), 32)); }
    [[gnu::always_inline]] inline uint laneFirst(SqrtVec x) { return x[0]; }
    [[gnu::always_inline]] inline uint laneAny(SqrtVec x) {
        __m128i h = _mm_or_si128(_mm256_castsi256_si128(__m256i(x)), _mm256_extracti128_si256(__m256i(x), 1));
        h = _mm_or_si128(h, _mm_shuffle_epi32(h, 0x4E));
        return uint(_mm_cvtsi128_si32(_mm_or_si128(h, _mm_shuffle_epi32(h, 0x55))));}
    // D: p < 2^31, WIDE p < 2^32, LAZY p < 2^30 and x, y < 2 * p; R: x * y * 2^(-32) mod p, LAZY in (0, 2 * p)
    template<bool WIDE, bool LAZY>
    [[gnu::always_inline]] inline SqrtVec laneMul(SqrtVec x, SqrtVec y, SqrtVec p, SqrtVec ni, SqrtVec po, SqrtVec no) {
        using I = __m256i;
        I a = I(x), b = I(y), ev = _mm256_mul_epu32(a, b), od = _mm256_mul_epu32(_mm256_srli_epi64(a, 32), _mm256_srli_epi64(b, 32));
        I qe = _mm256_mul_epu32(_mm256_mul_epu32(ev, I(ni)), I(p)), qo = _mm256_mul_epu32(_mm256_mul_epu32(od, I(no)), I(po));
        if constexpr (WIDE) {
            SqrtVec h = SqrtVec(_mm256_blend_epi32(_mm256_srli_epi64(ev, 32), od, 0xAA)),
                    k = SqrtVec(_mm256_blend_epi32(_mm256_srli_epi64(qe, 32), qo, 0xAA));
            return h - k + (p & ~laneEq(laneMin(h, k), k));}
        SqrtVec r = SqrtVec(_mm256_blend_epi32(_mm256_srli_epi64(_mm256_sub_epi64(ev, qe), 32), _mm256_sub_epi64(od, qo), 0xAA));
        return LAZY ? r + p : laneMin(r, r + p);}
#else
    using SqrtVec = uint;
    constexpr int SQRT_FEW = 128, SQRT_COST[2][5] = {{35, 9999, 87, 100, 122}, {58, 9999, 9999, 9999, 9999}};
    [[gnu::always_inline]] inline uint lanePick(uint x, uint y, uint m) { return x ^ ((x ^ y) & (0 - (m >> 31))); }
    [[gnu::always_inline]] inline uint laneMin(uint x, uint y) { return min(x, y); }
    [[gnu::always_inline]] inline uint laneEq(uint x, uint y) { return 0 - uint(x == y); }
    [[gnu::always_inline]] inline uint laneLog(uint x) { return uint(std::countr_zero(x)); }
    [[gnu::always_inline]] inline uint laneOdd(uint x) { return x; }
    [[gnu::always_inline]] inline uint laneFirst(uint x) { return x; }
    [[gnu::always_inline]] inline uint laneAny(uint x) { return x; }
    template<bool WIDE, bool LAZY> [[gnu::always_inline]] inline uint laneMul(uint x, uint y, uint p, uint ni, uint, uint) {
        ulng t = ulng(x) * y; uint h = uint(t >> 32), k = uint(ulng(uint(t) * ni) * p >> 32);
        return LAZY ? h - k + p : h - k + (h < k ? p : 0);}
#endif
    constexpr int SQRT_LANES = sizeof(SqrtVec) / 4;
    [[gnu::always_inline]] inline SqrtVec laneLoad(const uint *p) { SqrtVec v; std::memcpy(&v, p, sizeof(v)); return v; }
    [[gnu::always_inline]] inline void laneStore(uint *p, SqrtVec v) { std::memcpy(p, &v, sizeof(v)); }
    // sqrtChainSq, sqrtChainTab = one lane's sq and tab of SqrtLanes::roots for the prime sqrtChainP
    inline uint sqrtChainP = 0, sqrtChainSq[31], sqrtChainTab[1 << (SQRT_WIN - 1)];
    template<int NV, bool WIDE> struct SqrtLanes {
        using V = SqrtVec;
        // p = the primes, one per lane; ni = p^(-1) mod 2^32; po, no = laneOdd(p), laneOdd(ni)
        V p[NV], ni[NV], po[NV], no[NV];
        V sq[31][NV], tab[1 << (SQRT_WIN - 1)][NV]; int ord, wid;
        // lazy = every prime is below 2^30
        bool lazy = false;
        [[gnu::always_inline]] static void each(auto f) { unrolled<NV>(f); }
        [[gnu::always_inline]] void init(const uint *ps) {
            each([&](int c) __attribute__((always_inline)) {
                V m = laneLoad(ps + SQRT_LANES * c), x = m;
                for (int i = 0; i < 4; ++i) { x *= 2 - m * x; }
                p[c] = m; ni[c] = x; po[c] = laneOdd(m); no[c] = laneOdd(x);});}
        template<bool LAZY = false>
        [[gnu::always_inline]] V mul(int c, V a, V b) const { return laneMul<WIDE, LAZY>(a, b, p[c], ni[c], po[c], no[c]); }
        [[gnu::always_inline]] V sub(int c, V x, V y) const {
            if constexpr (WIDE) { return x - y + (p[c] & ~laneEq(laneMin(x, y), y)); }
            else { return laneMin(x - y, x - y + p[c]); }}
        [[gnu::always_inline]] V twice(int c, V x) const { return sub(c, x, p[c] - x); }
        // D: 1 <= e < 2^bits, bits <= 30; E: r[c] = base[c]^e[c] in every lane
        template<bool LAZY> void powers(V *r, const V *base, const V *e, int bits) const {
            constexpr int B = 2, D = 1 << B;
            V t[D][NV], k[NV], st[NV]; int nd = (bits + B - 1) / B;
            each([&](int c) __attribute__((always_inline)) { t[0][c] = t[1][c] = r[c] = base[c]; st[c] = V{}; k[c] = e[c] << (32 - B * nd); });
            for (int j = 2; j < D; ++j) { each([&](int c) __attribute__((always_inline)) { t[j][c] = mul<LAZY>(c, t[j - 1][c], base[c]); }); }
            for (int i = 0; i < nd; ++i) {
                if (i) { for (int h = 0; h < B; ++h) { each([&](int c) __attribute__((always_inline)) { r[c] = mul<LAZY>(c, r[c], r[c]); }); } }
                each([&](int c) __attribute__((always_inline)) {
                    V s[D], nz{}; for (int j = 0; j < D; ++j) { s[j] = t[j][c]; }
                    for (int h = 0, w = D / 2; h < B; ++h, w /= 2) {
                        V m = k[c] << (B - 1 - h); nz |= m;
                        for (int j = 0; j < w; ++j) { s[j] = lanePick(s[2 * j], s[2 * j + 1], m); }}
                    r[c] = lanePick(r[c], i ? lanePick(s[0], mul<LAZY>(c, r[c], s[0]), st[c]) : s[0], nz); st[c] |= nz; k[c] <<= B;});}
            if constexpr (LAZY) { each([&](int c) __attribute__((always_inline)) { r[c] = laneMin(r[c], r[c] - p[c]); }); }}
        void pow(V *r, const V *base, const V *e, int bits) const {
            if constexpr (!WIDE) { if (lazy) { return powers<true>(r, base, e, bits); } }
            powers<false>(r, base, e, bits);}
        // D: a the form of v * 2^(-32); R: the smaller root of v from the candidate x; N: UINT_MAX when x * x != a
        [[gnu::always_inline]] V finish(int c, V x, V a) const {
            V v = mul(c, x, V{} + 65536); return laneMin(v, p[c] - v) | ~laneEq(mul(c, x, x), a);}
        // D: c0 of order 2^s, s <= top; E: sq[j] = c0^(2^(j - top + s)) or 0 for j < top - s, tab[j] = sq[top - w]^j
        void roots(const V *c0, const V *s, int top, int w) {
            ord = top; wid = w; V d[NV];
            each([&](int c) __attribute__((always_inline)) { d[c] = uint(ord) - s[c]; sq[0][c] = c0[c] & laneEq(d[c], 0u); });
            for (int j = 1; j < ord; ++j) {
                each([&](int c) __attribute__((always_inline)) {
                    sq[j][c] = lanePick(mul(c, sq[j - 1][c], sq[j - 1][c]), c0[c], laneEq(d[c], uint(j)));});}
            each([&](int c) __attribute__((always_inline)) { tab[0][c] = p[c] - sq[ord - 1][c]; });
            for (int j = 1; j < 1 << (wid - 1); ++j) {
                int low = j & -j;
                each([&](int c) __attribute__((always_inline)) {
                    tab[j][c] = j == low ? sq[ord - wid + std::countr_zero(uint(j))][c] : mul(c, tab[j - low][c], tab[low][c]);});}}
        // D: v a power of sq[lo]; E: m[c] = the n = ord - lo bits with v * sq[lo]^m[c] = 1
        void log(V *m, const V *v, int lo) const {
            int n = ord - lo, n1 = SQRT_PLAN.split[wid][n], n2 = n - n1; V t[NV], hi[NV];
            if (!n2) {
                each([&](int c) __attribute__((always_inline)) {
                    V acc{};
                    for (int j = 0, h = 1 << (wid - 1), st = 1 << (wid - n); j < h; j += st) {
                        acc |= (laneEq(v[c], tab[j][c]) & uint(((2 * h - j) & (2 * h - 1)) >> (wid - n)))
                               | (laneEq(v[c], p[c] - tab[j][c]) & uint((h - j) >> (wid - n)));}
                    m[c] = acc;});
                return;}
            each([&](int c) __attribute__((always_inline)) { t[c] = v[c]; });
            for (int i = 0; i < n2; ++i) { each([&](int c) __attribute__((always_inline)) { t[c] = mul(c, t[c], t[c]); }); }
            log(m, t, lo + n2);
            each([&](int c) __attribute__((always_inline)) { t[c] = v[c]; });
            for (int i = 0; i < n1; ++i) {
                each([&](int c) __attribute__((always_inline)) { t[c] = lanePick(t[c], mul(c, t[c], sq[lo + i][c]), m[c] << (31 - i)); });}
            log(hi, t, lo + n1);
            each([&](int c) __attribute__((always_inline)) { m[c] |= hi[c] << n1; });}
    };
    // D: as < ps, ps prime, ps >= 64, no Fermat prime; E: out[idx[l]] = the root of as[l] modulo ps[l], l < NV * SQRT_LANES
    template<int NV, bool WIDE> [[gnu::noinline]] void sqrtLanes(const uint *ps, const uint *as, uint *out, const uint *idx) {
        using V = SqrtVec; constexpr int LW = SQRT_LANES, L = LW * NV;
        alignas(32) uint zs[L], rs[L]; uint redo = 0;
        SqrtLanes<NV, WIDE> g; g.init(ps);
        V av[NV], bv[NV], ev[NV], qv[NV], sv[NV], k1[NV], k2[NV], b[NV], x[NV], op{}, oe{}, ol{}, ne{}, oq = ne + 1;
        g.each([&](int c) __attribute__((always_inline)) {
            V m = g.p[c], d = m - 1, low = d & -d, s = laneLog(low), q = d >> s, h1 = laneEq(low, 2u), h2 = laneEq(low, 4u);
            av[c] = bv[c] = laneLoad(as + LW * c); sv[c] = s; k1[c] = h1; k2[c] = h2;
            ev[c] = lanePick(lanePick(q >> 1, m >> 3, h2), (m >> 2) + 1, h1); qv[c] = lanePick(q, V{} + 1, h1 | h2);
            op |= m; oe |= ev[c]; oq |= qv[c]; ol |= low; ne |= m ^ ps[0];});
        const uint lows = laneAny(ol); const int top = std::bit_width(lows) - 1;
        if constexpr (!WIDE) { g.lazy = laneAny(op) >> 30 == 0; }
        if (lows & 4) { g.each([&](int c) __attribute__((always_inline)) { bv[c] = lanePick(av[c], g.twice(c, av[c]), k2[c]); }); }
        g.pow(b, bv, ev, std::bit_width(laneAny(oe)));
        if (lows == 2) { g.each([&](int c) __attribute__((always_inline)) { x[c] = b[c]; }); }
        else {
            V t[NV];
            g.each([&](int c) __attribute__((always_inline)) { x[c] = g.mul(c, av[c], b[c]); t[c] = g.mul(c, x[c], b[c]); });
            if (lows & 4) {
                g.each([&](int c) __attribute__((always_inline)) { x[c] = lanePick(x[c], g.sub(c, g.mul(c, x[c], g.twice(c, t[c])), x[c]), k2[c]); });}
            if (lows & 2) { g.each([&](int c) __attribute__((always_inline)) { x[c] = lanePick(x[c], b[c], k1[c]); }); }
            if (lows >> 3) {
                V m[NV]; const bool same = !laneAny(ne); const int w = same ? SQRT_PLAN.kept[top - 1] : SQRT_PLAN.win[top - 1];
                if (same && ps[0] == sqrtChainP) {
                    g.ord = top; g.wid = w;
                    for (int j = 0; j < top; ++j) { g.each([&](int c) __attribute__((always_inline)) { g.sq[j][c] = V{} + sqrtChainSq[j]; }); }
                    for (int j = 0; j < 1 << (w - 1); ++j) { g.each([&](int c) __attribute__((always_inline)) { g.tab[j][c] = V{} + sqrtChainTab[j]; }); }}
                else {
                    V zv[NV], cv[NV];
                    for (int l = 0; l < L; ++l) { uint z = ps[l] % 8 == 1 ? sqrtNonResidue(ps[l]) : 3; zs[l] = z ? z : 3; redo |= uint(!z) << l; }
                    g.each([&](int c) __attribute__((always_inline)) { zv[c] = laneLoad(zs + LW * c); });
                    g.pow(cv, zv, qv, std::bit_width(laneAny(oq))); g.roots(cv, sv, top, w);
                    if (same && !redo) {
                        sqrtChainP = ps[0];
                        for (int j = 0; j < top; ++j) { sqrtChainSq[j] = laneFirst(g.sq[j][0]); }
                        for (int j = 0; j < 1 << (w - 1); ++j) { sqrtChainTab[j] = laneFirst(g.tab[j][0]); }}}
                g.log(m, t, 1);
                g.each([&](int c) __attribute__((always_inline)) { m[c] &= ~(k1[c] | k2[c]); });
                for (int i = 0; i + 1 < top; ++i) {
                    g.each([&](int c) __attribute__((always_inline)) { x[c] = lanePick(x[c], g.mul(c, x[c], g.sq[i][c]), m[c] << (31 - i)); });}}}
        g.each([&](int c) __attribute__((always_inline)) { laneStore(rs + LW * c, g.finish(c, x[c], av[c])); });
        for (int l = 0; l < L; ++l) { out[idx[l]] = rs[l]; }
        for (; redo; redo &= redo - 1) { int l = std::countr_zero(redo); out[idx[l]] = sqrtOne(as[l], ps[l]); }}
    constexpr int SQRT_FULL = 4 * SQRT_LANES;
    inline constexpr std::array<uint, SQRT_FULL> SQRT_IOTA = [] {
        std::array<uint, SQRT_FULL> t{}; std::iota(t.begin(), t.end(), 0u); return t;}();
    // tail[hard][n] = the cheapest call's vectors for n queries; ride[t][h] = the easy queries of the last t joining h hard
    struct SqrtCalls { uint8_t tail[2][SQRT_FULL + 1], ride[SQRT_FULL][SQRT_FULL]; };
    inline constexpr SqrtCalls SQRT_CALLS = [] {
        constexpr int F = SQRT_FULL; SqrtCalls r{}; int cost[2][2 * F]{};
        for (int hard = 0; hard < 2; ++hard) {
            const int *c = SQRT_COST[hard]; r.tail[hard][F] = c[4] < F * c[0] ? 4 : 0;
            for (int n = 0; n < 2 * F; ++n) {
                const int rest = n % F; int best = rest * c[0], nv = 0;
                for (int j = 1; j < 5; ++j) { if (int v = c[j] + max(rest - SQRT_LANES * j, 0) * c[0]; v < best) { best = v; nv = j; } }
                cost[hard][n] = n / F * min(c[4], F * c[0]) + best; if (n < F) { r.tail[hard][n] = uint8_t(nv); }}}
        for (int t = 0; t < F; ++t) {
            for (int h = 0; h < F; ++h) {
                for (int d = 1, best = cost[0][t] + cost[1][h]; d <= t; ++d) {
                    if (int v = cost[0][t - d] + cost[1][h + d]; v < best) { best = v; r.ride[t][h] = uint8_t(d); }}}}
        return r;}();
    // R: the first query left, to answer alone; E: answers order[k, end), of one kind, in calls as SQRT_CALLS plans
    inline int sqrtCalls(const uint *a, const uint *p, uint *r, const uint *order, int k, int end, bool hard) {
        constexpr int LW = SQRT_LANES, F = SQRT_FULL;
        for (int left, nv; (left = end - k) > 0; k += min(left, LW * nv)) {
            nv = SQRT_CALLS.tail[hard][min(left, F)];
            if (!nv) { break; }
            alignas(32) uint pb[F], ab[F], ib[F]; uint any = 0; const uint *idx = order + k, *ps = pb, *as = ab;
            const int take = min(left, LW * nv);
            if (order == SQRT_IOTA.data() && take == LW * nv) { ps = p + k; as = a + k; any = p[k]; } // guard
            else {
                for (int l = 0; l < take; ++l) { uint i = idx[l]; pb[l] = p[i]; ab[l] = a[i]; any |= p[i]; }
                if (take < LW * nv) {
                    for (int l = 0; l < LW * nv; ++l) { int f = min(l, take - 1); ib[l] = idx[f]; pb[l] = pb[f]; ab[l] = ab[f]; } idx = ib;}}
            auto go = [&]<bool WIDE>(std::bool_constant<WIDE>) {
                if (nv == 4) { sqrtLanes<4, WIDE>(ps, as, r, idx); }
                else if (nv == 3) { sqrtLanes<3, WIDE>(ps, as, r, idx); }
                else if (nv == 2) { sqrtLanes<2, WIDE>(ps, as, r, idx); }
                else { sqrtLanes<1, WIDE>(ps, as, r, idx); }};
            if (any >> 31) { go(std::true_type{}); } else { go(std::false_type{}); }}
        return k;}
    // E: r = the roots, equal work sorted side by side; N: false, r unspecified, when no call pays
    [[gnu::noinline]] inline bool sqrtStreams(const uint *a, const uint *p, uint *r, int n) {
        constexpr int LW = SQRT_LANES, F = SQRT_FULL, C = 4;
        auto plan = [](int e, int end) {
            int cut = e - SQRT_CALLS.ride[e % F][(end - e) % F];
            return !SQRT_CALLS.tail[0][min(cut, SQRT_FULL)] && !SQRT_CALLS.tail[1][min(end - cut, SQRT_FULL)] ? -1 : cut;};
        if (n < 8 || !SQRT_CALLS.tail[1][F]) { // guard
            int h = 0; for (int i = 0; i < n; ++i) { h += p[i] % 8 == 1; }
            if (plan(n - h, n) < 0 || (!SQRT_CALLS.tail[1][F] && !h)) { return false; }}
        using V = SqrtVec; const int part = n / C; int at[C][64]{}, sum = 0; V all{}, any{}, same = ~V{}; [[maybe_unused]] V bad{};
        auto keys = [&](const uint *ps, const uint *as, uint *to) __attribute__((always_inline)) {
            V m = laneLoad(ps), v = laneLoad(as), d = m - 1, low = d & -d, key = (laneLog(low >> 1) + (m >> 31 << 5)) & 63;
            bad |= ~(laneEq(laneMin(v, d), v) & (laneEq(m & 1, 1u) | laneEq(m, 2u))); all |= key;
            key |= (laneEq(m >> 6, 0u) | laneEq(low, d)) >> 26; any |= key; same &= key; laneStore(to, key | laneEq(v >> 1, 0u) >> 26);};
        for (int i = 0; i + LW <= n; i += LW) { keys(p + i, a + i, r + i); }
        if (n < LW) {
            uint ps[LW], as[LW], to[LW]; std::fill(ps, ps + LW, 67); std::fill(as, as + LW, 2); std::copy(p, p + n, ps); std::copy(a, a + n, as);
            keys(ps, as, to); std::copy(to, to + n, r);}
        else if (n % LW) { keys(p + n - LW, a + n - LW, r + n - LW); }
        assert(!laneAny(bad));
        if (const uint k0 = laneAny(any); SQRT_CALLS.tail[1][F] && ~laneAny(~same) == k0) {
            const bool hard = (k0 & 31) > 1;
            if (k0 == 63 || !SQRT_CALLS.tail[hard][min(n, F)]) { return false; }
            for (int k = 0; k < n; k += F) {
                const int m = min(n - k, F);
                for (int i = k + sqrtCalls(a + k, p + k, r + k, SQRT_IOTA.data(), 0, m, hard); i < k + m; ++i) { r[i] = sqrtOne(a[i], p[i]); }}
            return true;}
        const int top = int(laneAny(all)) + 1;
        for (int i = 0; i < part; ++i) { unrolled<C>([&](int c) __attribute__((always_inline)) { ++at[c][r[i + c * part]]; }); }
        for (int i = C * part; i < n; ++i) { ++at[C - 1][r[i]]; }
        auto place = [&](int lo, int hi) {
            for (int j = lo; j < hi; ++j) {
                unrolled<C>([&](int c) __attribute__((always_inline)) { int v = at[c][j]; at[c][j] = sum; sum += v; });}};
        place(0, min(2, top)); place(32, min(34, top)); const int e = sum; place(2, min(32, top)); place(34, min(63, top));
        const int end = sum, cut = plan(e, end); place(63, 64);
        if (cut < 0) { return false; }
        uint few[64]; vector<uint> many(n > 64 ? n : 0); uint *order = n > 64 ? many.data() : few;
        for (int i = 0; i < part; ++i) {
            unrolled<C>([&](int c) __attribute__((always_inline)) { order[at[c][r[i + c * part]]++] = uint(i + c * part); });}
        for (int i = C * part; i < n; ++i) { order[at[C - 1][r[i]]++] = uint(i); }
        auto alone = [&](int k, int to) {
            if (!AVX2) { sqrtGroups(a, p, r, order + k, to - k); return; }
            for (; k < to; ++k) { int i = int(order[k]); r[i] = a[i] < 2 ? a[i] : sqrtOne(a[i], p[i]); }};
        alone(sqrtCalls(a, p, r, order, 0, cut, false), cut); alone(sqrtCalls(a, p, r, order, cut, end, true), n);
        return true;}
    inline void sqrtFew(const uint *a, const uint *p, uint *r, int n) {
        if (AVX2 || n < 3) {
            for (int i = 0; i < n; ++i) { assert(a[i] < p[i] && (p[i] < 3 || p[i] % 2)); r[i] = a[i] < 2 ? a[i] : sqrtOne(a[i], p[i]); } return;}
        uint pb[2][4], ab[2][4], ib[2][4], few[128]; int held[2]{}, left = 0; vector<uint> many(n > 128 ? n : 0);
        uint *rest = n > 128 ? many.data() : few;
        auto call = [&]<int NV>(int w, std::integral_constant<int, NV>) {
            held[w] = 0; if (w) { sqrtLanes<NV, true>(pb[w], ab[w], r, ib[w]); } else { sqrtLanes<NV, false>(pb[w], ab[w], r, ib[w]); }};
        for (int i = 0; i < n; ++i) {
            const uint m = p[i], v = a[i]; assert(v < m && (m < 3 || m % 2));
            if (m % 8 == 1 && v > 1 && n >= 4 * SQRT_GROUP) { rest[left++] = uint(i); continue; }
            if (m % 8 == 1 && i + 3 < n && p[i + 1] == m && p[i + 2] == m && p[i + 3] == m) {
                int len = 4;
                while (i + len < n && p[i + len] == m) { ++len; }
                sqrtSame(a + i, m, r + i, len, [](int k) { return k; }); i += len - 1; continue;}
            if (v < 2 || m < 64 || m % 8 == 1) { r[i] = v < 2 ? v : sqrtOne(v, m); continue; }
            const int w = int(m >> 31); int &k = held[w]; pb[w][k] = m; ab[w][k] = v; ib[w][k] = uint(i);
            if (++k == 4) { call(w, std::integral_constant<int, 4>{}); }}
        for (int w = 0; w < 2; ++w) {
            if (held[w] == 3) { call(w, std::integral_constant<int, 3>{}); }
            for (int l = 0; l < held[w]; ++l) { r[ib[w][l]] = sqrtOne(ab[w][l], pb[w][l]); }}
        if (left) { sqrtGroups(a, p, r, rest, left); }}

    // T: O(n * log(max(p))^2) expected amortized; M: O(n)
    // D: a[i] < p[i], p[i] prime; R: r[i] = min(x, p[i] - x) with x^2 = a[i] mod p[i]; N: r[i] = UINT_MAX
    inline vector<uint> batchSqrt(const vector<uint> &a, const vector<uint> &p) {
        assert(a.size() == p.size() && a.size() <= INT_MAX);
        int n = int(a.size()); vector<uint> r(n);
        if (!AVX2 && n > 3 && p[0] % 8 == 1 && std::adjacent_find(p.begin(), p.end(), std::not_equal_to<>()) == p.end()) {
            sqrtSame(a.data(), p[0], r.data(), n, [](int k) { return k; });}
        else if (n < SQRT_FEW || !sqrtStreams(a.data(), p.data(), r.data(), n)) { sqrtFew(a.data(), p.data(), r.data(), n); }
        return r;}
} // namespace modint_detail

using modint_detail::batchSqrt;

// S: O(1); Q: O(1); M: O(1)
template<uint MOD> requires (MOD > 0)
using ModInt = modint_detail::Value<modint_detail::Context<uint, MOD, 0>>;
template<ulng MOD> requires (MOD > 0)
using ModInt64 = modint_detail::Value<modint_detail::Context<ulng, MOD, 0>>;

// D: one modulus per ID and width (DynModInt<INT_MIN> is batchSqrt's), 998244353 before setMod, single-threaded
template<int ID = 0> using DynModInt = modint_detail::Value<modint_detail::Context<uint, 0, ID>>;
template<int ID = 0> using DynModInt64 = modint_detail::Value<modint_detail::Context<ulng, 0, ID>>;

template<ulng MOD> requires (MOD % 2 == 1)
using MontModInt64 = modint_detail::Value<modint_detail::MontContext<MOD, 0>>;
// D: the modulus of DynModInt64<ID>, set through its own setMod
template<int ID = 0> using DynMontModInt64 = modint_detail::Value<modint_detail::MontContext<0, ID>>;

using ModInt61 = ModInt64<Barrett64::MERSENNE61>;

using mint = ModInt<998244353>;

template<typename T> concept ModularInt = requires(T a) {
    typename T::Word; { T::mod() } -> std::same_as<typename T::Word>; { a.val() } -> std::same_as<typename T::Word>; a.n;};
template<typename T> concept StaticModularInt = ModularInt<T> && requires { std::integral_constant<typename T::Word, T::mod()>{}; };
