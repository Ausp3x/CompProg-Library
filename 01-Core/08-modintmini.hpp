#pragma once
#include "01-template.hpp"

namespace modintmini_detail {
    template<typename T>
    concept Integer = std::is_integral_v<T> || std::is_same_v<T, lll> || std::is_same_v<T, ulll>;
    // D: m >= 1; R: a mod m, in [0, m)
    template<typename W, Integer T> constexpr W norm(T a, W m) {
        if constexpr (std::is_same_v<T, ulll>) { return W(a % m); }
        else if constexpr (std::is_same_v<T, lll>) { lll r = a % lll(m); return W(r < 0 ? r + m : r); }
        else if constexpr (std::is_signed_v<T>) { ulng u = a < 0 ? 0 - ulng(a) : ulng(a); W r = W(u % m); return a < 0 && r ? m - r : r; }
        else { return W(ulng(a) % m); }}
    // D: a < m; R: out = a^(-1) mod m; N: false when gcd(a, m) != 1, out unchanged
    template<typename W> constexpr bool inverse(W a, W m, W &out) {
        using S = std::conditional_t<sizeof(W) == 4, lng, lll>;
        W r = a, s = m; S x = 1, y = 0;
        while (s) { W q = r / s; r = std::exchange(s, r % s); x = std::exchange(y, x - S(q) * y); }
        if (r != 1) { return false; }
        out = W(x < 0 ? x + m : x); return true;}
    // D: m odd, m > 1, a < m; R: a^b mod m, by Montgomery products
    inline ulng powMont(ulng a, auto b, ulng m) {
        ulng ni = m, r = 1; for (int i = 0; i < 5; ++i) { ni *= 2 - m * ni; }
        auto mul = [&](ulng x, ulng y) {
            ulll z = ulll(x) * y; ulng h = ulng(z >> 64), l = ulng(ulll(ulng(z) * ni) * m >> 64); return h - l + (h < l ? m : 0);};
        for (a = mul(a, ulng((0 - ulll(m)) % m)); b; b >>= 1, a = mul(a, a)) { if (b & 1) { r = mul(r, a); } }
        return r;}
    // D: e >= 0 or gcd(a, mod()) = 1; R: a^e, a^0 = 1
    template<typename V, Integer T> constexpr V power(V a, T e) {
        std::conditional_t<(sizeof(T) > 8), ulll, ulng> b = e;
        if constexpr (std::is_signed_v<T> || std::is_same_v<T, lll>) {
            if (e < 0) { a = inv(a); b = -b; }}
        if (!std::is_constant_evaluated() && ulng(V::mod()) >> 32 && (V::mod() & 1) && b >> 3) { return V(powMont(a.n, b, V::mod())); }
        V r = 1;
        for (; b > 1; b >>= 1, a *= a) { if (b & 1) { r *= a; } }
        return b ? r * a : r;}
    // R: out = the residue modulo m of the next token, an optional sign and decimal digits; N: failbit, out unchanged
    template<typename W> void read(istream &is, W m, W &out) {
        string s; is >> s;
        size_t i = s[0] == '-' || s[0] == '+'; ulll r = 0;
        for (size_t j = i; j < s.size(); ++j) {
            if (s[j] < '0' || s[j] > '9') { i = s.size(); break; }
            r = 10 * r + (s[j] - '0'); if (r >> 120) { r %= m; }}
        if (i == s.size()) { is.setstate(std::ios::failbit); return; }
        r %= m; out = W(s[0] == '-' && r ? m - r : r);}
    // D: f() = (a, m); E: os gets a, then p / q = a mod m if p < 0 or q > 1, max(abs(p), q) <= b <= 1000, 2 * b^2 < m
    template<typename F> requires std::is_same_v<std::invoke_result_t<F>, pair<ulng, ulng>>
    ostream &operator<<(ostream &os, F f) {
        auto [p, m] = f();
        ulng b = 1000, r = m, t = 0, q = 1;
        bool neg = false;
        os << p;
        while (b && 2 * b * b >= m) { --b; }
        for (; p > b; neg = !neg) { ulng k = r / p; r = std::exchange(p, r - k * p); t = std::exchange(q, t + k * q); }
        if (q > b || (q == 1 && !neg) || gcd(p, q) != 1) { return os; }
        os << " (" << (neg ? "-" : "") << p;
        if (q > 1) { os << '/' << q; }
        return os << ')';}

    template<typename W, W MOD>
    struct Static {
        using Word = W;
        Word n;

        static constexpr Word mod() { return MOD; }

        constexpr Static() : n(0) {}
        template<Integer T> constexpr Static(T a) : n(norm(a, MOD)) {}
        // D: a < mod(); R: the value a
        static constexpr Static raw(Word a) { assert(a < mod()); Static r; r.n = a; return r; }
        constexpr Word val() const { return n; }

        constexpr Static &operator+=(Static a) { n = n >= MOD - a.n ? n - (MOD - a.n) : n + a.n; return *this; }
        constexpr Static &operator-=(Static a) { n = n - a.n + (MOD & (Word(0) - (n < a.n))); return *this; }
        constexpr Static &operator*=(Static a) { n = Word(std::conditional_t<sizeof(W) == 4, ulng, ulll>(n) * a.n % MOD); return *this; }
        // T: as tryInv; M: O(1)
        // D: gcd(a, mod()) = 1; R: *this * a^(-1)
        constexpr Static &operator/=(Static a) { return *this *= inv(a); }

        constexpr Static operator+() const { return *this; }
        constexpr Static operator-() const { return raw(n ? MOD - n : 0); }
        friend constexpr Static operator+(Static a, Static b) { return a += b; }
        friend constexpr Static operator-(Static a, Static b) { return a -= b; }
        friend constexpr Static operator*(Static a, Static b) { return a *= b; }
        // T: as tryInv; M: O(1)
        // D: gcd(b, mod()) = 1; R: a * b^(-1)
        friend constexpr Static operator/(Static a, Static b) { return a /= b; }
        friend constexpr bool operator==(Static a, Static b) { return a.n == b.n; }
        friend ostream &operator<<(ostream &os, Static a) { return os << a.n; }
        // E: a = the next token's residue; N: failbit and a unchanged for a token that is not a signed decimal integer
        friend istream &operator>>(istream &is, Static &a) { read(is, MOD, a.n); return is; }
        // E: out gets val(), then the small fraction equal to it, if any
        template<typename Out> friend void debugView(Static a, Out &out) { out([a] { return pair<ulng, ulng>(a.n, MOD); }); }

        // T: O(log(mod())); M: O(1)
        // R: out = a^(-1); N: false when gcd(a, mod()) != 1, out unchanged
        friend constexpr bool tryInv(Static a, Static &out) { return inverse(a.n, MOD, out.n); }
        // T: as tryInv; M: O(1)
        // D: gcd(a, mod()) = 1; R: a^(-1)
        friend constexpr Static inv(Static a) { Static r; bool ok = tryInv(a, r); assert(ok); (void)ok; return r; }
        // T: O(1 + log(abs(e) + 1) + log(mod())), O(1 + log(e + 1)) for e >= 0; M: O(1)
        template<Integer T> friend constexpr Static pow(Static a, T e) { return power(a, e); }
    };

    template<typename W, int ID>
    struct Dynamic {
        using Word = W;
        static inline constinit Word modulus = 998244353;
        // reciprocal = ceil(2^64 / mod()) mod 2^64, read by 32-bit words
        static inline constinit ulng reciprocal = ~ulng(0) / 998244353 + 1;
        Word n;

        // D: m >= 1; E: mod() = m, earlier values stale
        static void setMod(Word m) { assert(m); modulus = m; reciprocal = ~ulng(0) / m + 1; }
        static Word mod() { return modulus; }

        Dynamic() : n(0) {}
        template<Integer T> Dynamic(T a) : n(norm(a, modulus)) {}
        // D: a < mod(); R: the value a
        static Dynamic raw(Word a) { assert(a < mod()); Dynamic r; r.n = a; return r; }
        Word val() const { return n; }

        Dynamic &operator+=(Dynamic a) { n = n >= modulus - a.n ? n - (modulus - a.n) : n + a.n; return *this; }
        Dynamic &operator-=(Dynamic a) { n = n - a.n + (modulus & (Word(0) - (n < a.n))); return *this; }
        Dynamic &operator*=(Dynamic a) { n = mul(n, a.n); return *this; }
        // T: as tryInv; M: O(1)
        // D: gcd(a, mod()) = 1; R: *this * a^(-1)
        Dynamic &operator/=(Dynamic a) { return *this *= inv(a); }

        Dynamic operator+() const { return *this; }
        Dynamic operator-() const { return raw(n ? modulus - n : 0); }
        friend Dynamic operator+(Dynamic a, Dynamic b) { return a += b; }
        friend Dynamic operator-(Dynamic a, Dynamic b) { return a -= b; }
        friend Dynamic operator*(Dynamic a, Dynamic b) { return a *= b; }
        // T: as tryInv; M: O(1)
        // D: gcd(b, mod()) = 1; R: a * b^(-1)
        friend Dynamic operator/(Dynamic a, Dynamic b) { return a /= b; }
        friend bool operator==(Dynamic a, Dynamic b) { return a.n == b.n; }
        friend ostream &operator<<(ostream &os, Dynamic a) { return os << a.n; }
        // E: a = the next token's residue; N: failbit and a unchanged for a token that is not a signed decimal integer
        friend istream &operator>>(istream &is, Dynamic &a) { read(is, modulus, a.n); return is; }
        // E: out gets val(), then the small fraction equal to it, if any
        template<typename Out> friend void debugView(Dynamic a, Out &out) { out([a] { return pair<ulng, ulng>(a.n, modulus); }); }

        // T: O(log(mod())); M: O(1)
        // R: out = a^(-1); N: false when gcd(a, mod()) != 1, out unchanged
        friend bool tryInv(Dynamic a, Dynamic &out) { return inverse(a.n, modulus, out.n); }
        // T: as tryInv; M: O(1)
        // D: gcd(a, mod()) = 1; R: a^(-1)
        friend Dynamic inv(Dynamic a) { Dynamic r; bool ok = tryInv(a, r); assert(ok); (void)ok; return r; }
        // T: O(1 + log(abs(e) + 1) + log(mod())), O(1 + log(e + 1)) for e >= 0; M: O(1)
        template<Integer T> friend Dynamic pow(Dynamic a, T e) { return power(a, e); }

    protected:
        // D: a, b < mod(); R: a * b mod mod()
        static Word mul(Word a, Word b) {
            if constexpr (sizeof(Word) == 8) { return Word(ulll(a) * b % modulus); }
            ulng x = ulng(a) * b, y = ulng(ulll(x) * reciprocal >> 64) * modulus;
            return Word(x - y + (x < y ? modulus : 0));}
    };
} // namespace modintmini_detail

// S: O(1); Q: O(1); M: O(1)
template<uint MOD> requires (MOD > 0)
using ModIntMini = modintmini_detail::Static<uint, MOD>;
template<ulng MOD> requires (MOD > 0)
using ModInt64Mini = modintmini_detail::Static<ulng, MOD>;
// D: one modulus per ID and width, 998244353 before setMod, single-threaded
template<int ID = 0> using DynModIntMini = modintmini_detail::Dynamic<uint, ID>;
template<int ID = 0> using DynModInt64Mini = modintmini_detail::Dynamic<ulng, ID>;

using mintmini = ModIntMini<998244353>;
