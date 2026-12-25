#pragma once
#include "../01-Core/01-template.hpp"
#include "../02-Data Structures/002-fenwick.hpp"
#include "../02-Data Structures/019-treap.hpp"
#include "../06-Miscellaneous/002-customhash.hpp"
#include "003-stringhash.hpp"

namespace dynamic_hash_detail {
    template<int KIND> using H = StringHash<KIND>;
    template<int KIND> using Word = typename StringHash<KIND>::Word;
    template<int KIND> void checkBase([[maybe_unused]] const Word<KIND> &b) {
        if constexpr (KIND == 0) { assert(257 <= b[0] && b[0] < H<0>::MOD[0] && 257 <= b[1] && b[1] < H<0>::MOD[1]); }
        else if constexpr (KIND == 1) { assert(b >= 257 && (b & 1)); }
        else { assert(257 <= b && b < H<2>::P61); }}
    inline vector<uint> bytes(string_view s) {
        assert(s.size() < INT_MAX);
        vector<uint> res(s.size());
        for (int i = 0; i < int(s.size()); ++i) { res[i] = uint8_t(s[i]); }
        return res;}
    template<int KIND> Word<KIND> code(uint x) {
        if constexpr (KIND == 0) { assert(x < H<0>::MOD[0] - 1); }
        return H<KIND>::encode(ulng(x) + 1);}
    template<int KIND> Word<KIND> power(Word<KIND> x, ulng e) {
        Word<KIND> res = H<KIND>::encode(1);
        for (; e; e >>= 1, x = H<KIND>::multiply(x, x)) {
            if (e & 1) { res = H<KIND>::multiply(res, x); }}
        return res;}
    // D: x invertible, odd for KIND = 1; R: the inverse of x
    template<int KIND> Word<KIND> inverse(const Word<KIND> &x) {
        if constexpr (KIND == 0) {
            Word<0> res;
            for (int i = 0; i < 2; ++i) {
                ulng a = x[i], r = 1, m = H<0>::MOD[i];
                for (ulng e = m - 2; e; e >>= 1, a = a * a % m) {
                    if (e & 1) { r = r * a % m; }}
                res[i] = uint(r);}
            return res;}
        else if constexpr (KIND == 1) {
            ulng y = x;
            for (int i = 0; i < 5; ++i) { y *= 2 - x * y; }
            return y;}
        else { return power<2>(x, H<2>::P61 - 2); }}
    template<int KIND> ostream &print(ostream &os, const Word<KIND> &w) {
        if constexpr (KIND == 0) { return os << w[0] << ' ' << w[1]; }
        else { return os << w; }}
    template<int KIND> struct Value {
        Word<KIND> w{};

        Value(int = 0) {}
        Value(const Word<KIND> &x) : w(x) {}
        Value &operator+=(const Value &o) { w = H<KIND>::add(w, o.w); return *this; }
        Value &operator-=(const Value &o) { w = H<KIND>::subtract(w, o.w); return *this; }
        friend Value operator-(Value a, const Value &b) { return a -= b; }
    };
} // namespace dynamic_hash_detail

// S: NA; U: NA; Q: O(1); M: O(1)
// D: KIND as StringHash, assigning F for KIND != 1
template<int KIND = 0> struct HashMonoid {
    using H = StringHash<KIND>;
    using Word = typename H::Word;
    // h = the hash of the string; r = of its reverse; p = base^length
    struct S { Word h, r, p; };
    // k = code / (base - 1) of the symbol assigned to the range if assign, else the identity
    struct F { Word k; bool assign; };

    static S e() { return {Word{}, Word{}, H::encode(1)}; }
    // R: the element of the string of a, then that of b
    static S op(const S &a, const S &b) {
        return {H::add(H::multiply(a.h, b.p), b.h), H::add(H::multiply(b.r, a.p), a.r), H::multiply(a.p, b.p)};}
    static S reverse(const S &a) { return {a.r, a.h, a.p}; }
    static S mapping(const F &f, const S &x) {
        if (!f.assign) { return x; }
        Word v = H::multiply(f.k, H::subtract(x.p, H::encode(1)));
        return {v, v, x.p};}
    static F composition(const F &f, const F &g) { return f.assign ? f : g; }
    static F id() { return {Word{}, false}; }
};

// S: O(n); U: O(log(n + 1)); Q: O(log(n + 1)^2); M: O(n)
// D: n < INT_MAX, symbols and base as StringHash<KIND>, digests equal to its own for one base
template<int KIND = 0> struct PointUpdateHash {
    using H = StringHash<KIND>;
    using Word = typename H::Word;
    using Digest = typename H::Digest;
    using Value = dynamic_hash_detail::Value<KIND>;
    Word base;
    vector<uint> symbols;
    // powers[i] = base^i; inverses[i] = base^(-i)
    vector<Word> powers, inverses;
    // forward[i] = code(symbols[i]) * base^(n - 1 - i); backward[i] = code(symbols[i]) * base^i
    Fenwick<Value> forward, backward;

    explicit PointUpdateHash(vector<uint> s, Word b = H::defaultBase()) : base(b), symbols(std::move(s)) {
        assert(symbols.size() < INT_MAX);
        dynamic_hash_detail::checkBase<KIND>(base);
        int n = size();
        powers.assign(n + 1, H::encode(1)); inverses.assign(n + 1, H::encode(1));
        Word inv = dynamic_hash_detail::inverse<KIND>(base);
        for (int k = 0; k < n; ++k) {
            powers[k + 1] = H::multiply(powers[k], base);
            inverses[k + 1] = H::multiply(inverses[k], inv);}
        vector<Value> f(n), g(n);
        for (int i = 0; i < n; ++i) {
            Word c = dynamic_hash_detail::code<KIND>(symbols[i]);
            f[i] = H::multiply(c, powers[n - 1 - i]); g[i] = H::multiply(c, powers[i]);}
        forward = Fenwick<Value>(std::move(f)); backward = Fenwick<Value>(std::move(g));}
    explicit PointUpdateHash(string_view s, Word b = H::defaultBase()) : PointUpdateHash(dynamic_hash_detail::bytes(s), b) {}

    int size() const { return int(symbols.size()); }
    // D: i in [0, n); E: symbols[i] = x
    void set(int i, uint x) {
        int n = size();
        assert(0 <= i && i < n);
        if (i < 0 || i >= n) { return; } // guard
        Word d = H::subtract(dynamic_hash_detail::code<KIND>(x), dynamic_hash_detail::code<KIND>(symbols[i]));
        forward.add(i, H::multiply(d, powers[n - 1 - i])); backward.add(i, H::multiply(d, powers[i]));
        symbols[i] = x;}

    // T: O(log(n + 1)); M: O(1)
    // D: 0 <= l <= r <= n; R: the digest of s[l, r)
    Digest get(int l, int r) const {
        checkRange(l, r);
        return {H::multiply(forward.sum(l, r).w, inverses[size() - r]), r - l, base};}
    // T: O(log(n + 1)); M: O(1)
    // D: 0 <= l <= r <= n; R: the digest of s[l, r) read backwards
    Digest reverseGet(int l, int r) const {
        checkRange(l, r);
        return {H::multiply(backward.sum(l, r).w, inverses[l]), r - l, base};}
    // D: 0 <= l <= r <= n, 0 <= a <= b <= n; R: the common prefix length of s[l, r) and s[a, b), wrong on a collision
    int lcp(int l, int r, int a, int b) const { return common(l, r, a, b, false); }
    // D: as lcp; R: their common suffix length, wrong on a collision
    int lcs(int l, int r, int a, int b) const { return common(l, r, a, b, true); }
    // D: as lcp; R: -1, 0 or 1 for s[l, r) <, = or > s[a, b), wrong on a collision
    int compare(int l, int r, int a, int b) const {
        int k = lcp(l, r, a, b);
        if (k == r - l || k == b - a) { return (r - l > b - a) - (r - l < b - a); }
        return symbols[l + k] < symbols[a + k] ? -1 : 1;}

    friend ostream &operator<<(ostream &os, const PointUpdateHash &a) {
        return dynamic_hash_detail::print<KIND>(os, a.get(0, a.size()).value);}
    template<typename Out> friend void debugView(const PointUpdateHash &a, Out &out) {
        out("digest", a.get(0, a.size()).value); out("base", a.base); out("symbols", a.symbols);}

protected:
    void checkRange([[maybe_unused]] int l, [[maybe_unused]] int r) const { assert(0 <= l && l <= r && r <= size()); }
    int common(int l, int r, int a, int b, bool suffix) const {
        checkRange(l, r); checkRange(a, b);
        int lo = 0, hi = min(r - l, b - a);
        while (lo < hi) {
            int mid = std::midpoint(lo, hi) + 1;
            bool eq = suffix ? get(r - mid, r) == get(b - mid, b) : get(l, l + mid) == get(a, a + mid);
            if (eq) { lo = mid; }
            else { hi = mid - 1; }}
        return lo;}
};

// S: O(1); U: O(log(n + 1)) expected; Q: O(log(n + 1)^2) expected; M: O(m)
// D: m = the nodes ever made, symbols and base as StringHash<KIND>, treap values from leaf, treap maps from assignment
template<int KIND = 0> struct SequenceHash : ImplicitTreap<HashMonoid<KIND>> {
    using Tree = ImplicitTreap<HashMonoid<KIND>>;
    using S = typename HashMonoid<KIND>::S;
    using F = typename HashMonoid<KIND>::F;
    using H = StringHash<KIND>;
    using Word = typename H::Word;
    using Digest = typename H::Digest;
    // ratio = 1 / (base - 1), 0 for KIND = 1
    Word base, ratio{};

    explicit SequenceHash(Word b = H::defaultBase(), ulng seed = CustomHash::rnd) : Tree(seed), base(b) {
        dynamic_hash_detail::checkBase<KIND>(base);
        if constexpr (KIND != 1) { ratio = dynamic_hash_detail::inverse<KIND>(H::subtract(base, H::encode(1))); }}
    // T: O(1); M: O(1)
    // R: the treap value of the string of the one symbol x
    S leaf(uint x) const {
        Word c = dynamic_hash_detail::code<KIND>(x);
        return {c, c, base};}
    // T: O(n); M: O(n)
    // R: res[i] = leaf(s[i])
    vector<S> leaves(const vector<uint> &s) const {
        vector<S> res;
        for (uint x : s) { res.push_back(leaf(x)); }
        return res;}
    // T: O(n); M: O(n)
    vector<S> leaves(string_view s) const { return leaves(dynamic_hash_detail::bytes(s)); }
    // T: O(1); M: O(1)
    // D: KIND != 1; R: the treap map that sets each symbol to x
    F assignment(uint x) const {
        static_assert(KIND != 1, "B - 1 is not invertible modulo 2^64");
        return {H::multiply(dynamic_hash_detail::code<KIND>(x), ratio), true};}

    // T: O(log(n + 1)) expected; M: O(1)
    // D: 0 <= l <= r <= size(v); R: the digest of [l, r) of tree v
    Digest get(int &v, int l, int r) { return {this->prod(v, l, r).h, r - l, base}; }
    // T: O(log(n + 1)) expected; M: O(1)
    // D: as get; R: the digest of [l, r) of tree v read backwards
    Digest reverseGet(int &v, int l, int r) { return {this->prod(v, l, r).r, r - l, base}; }
    // D: [l, r) and [a, b) in tree v; R: their common prefix length, wrong on a collision
    int lcp(int &v, int l, int r, int a, int b) { return common(v, l, r, a, b, false); }
    // D: as lcp; R: their common suffix length, wrong on a collision
    int lcs(int &v, int l, int r, int a, int b) { return common(v, l, r, a, b, true); }
    // D: as lcp; R: -1, 0 or 1 for the first <, = or > the second, wrong on a collision
    int compare(int &v, int l, int r, int a, int b) {
        int k = lcp(v, l, r, a, b);
        if (k == r - l || k == b - a) { return (r - l > b - a) - (r - l < b - a); }
        auto first = [](const Word &w) { if constexpr (KIND == 0) { return w[0]; } else { return w; } };
        return first(this->at(v, l + k).h) < first(this->at(v, a + k).h) ? -1 : 1;}

protected:
    int common(int &v, int l, int r, int a, int b, bool suffix) {
        assert(0 <= l && l <= r && r <= this->size(v) && 0 <= a && a <= b && b <= this->size(v));
        int lo = 0, hi = min(r - l, b - a);
        while (lo < hi) {
            int mid = std::midpoint(lo, hi) + 1;
            bool eq = suffix ? get(v, r - mid, r) == get(v, b - mid, b) : get(v, l, l + mid) == get(v, a, a + mid);
            if (eq) { lo = mid; }
            else { hi = mid - 1; }}
        return lo;}
};

// S: O(1); U: O(1) amortized; Q: O(1); M: O(n)
// D: n = the largest size reached < INT_MAX, symbols and base as StringHash<KIND>
template<int KIND = 0> struct DequeHash {
    using H = StringHash<KIND>;
    using Word = typename H::Word;
    using Digest = typename H::Digest;
    // inv = 1 / base
    Word base, inv;
    // prefix[i] = a word with prefix[i] - prefix[j] * base^(i - j) the hash of the symbols [j, i) from the front
    deque<Word> prefix{Word{}};
    // powers[i] = base^i
    vector<Word> powers{H::encode(1)};

    explicit DequeHash(Word b = H::defaultBase()) : base(b), inv(dynamic_hash_detail::inverse<KIND>(b)) {
        dynamic_hash_detail::checkBase<KIND>(b);}

    int size() const { return int(prefix.size()) - 1; }

    void pushBack(uint x) {
        prefix.push_back(H::add(H::multiply(prefix.back(), base), dynamic_hash_detail::code<KIND>(x)));
        grow();}
    void pushFront(uint x) {
        prefix.push_front(H::multiply(H::subtract(prefix.front(), dynamic_hash_detail::code<KIND>(x)), inv));
        grow();}
    // D: size() > 0
    void popBack() { assert(size() > 0); if (size() > 0) { prefix.pop_back(); } } // guard
    // D: size() > 0
    void popFront() { assert(size() > 0); if (size() > 0) { prefix.pop_front(); } } // guard

    // D: 0 <= l <= r <= size(); R: the digest of the symbols [l, r) from the front
    Digest get(int l, int r) const {
        assert(0 <= l && l <= r && r <= size());
        return {H::subtract(prefix[r], H::multiply(prefix[l], powers[r - l])), r - l, base};}

    friend ostream &operator<<(ostream &os, const DequeHash &a) {
        return dynamic_hash_detail::print<KIND>(os, a.get(0, a.size()).value);}
    template<typename Out> friend void debugView(const DequeHash &a, Out &out) {
        out("digest", a.get(0, a.size()).value); out("base", a.base); out("size", a.size());}

protected:
    void grow() {
        assert(prefix.size() <= size_t(INT_MAX));
        if (powers.size() < prefix.size()) { powers.push_back(H::multiply(powers.back(), base)); }}
};
