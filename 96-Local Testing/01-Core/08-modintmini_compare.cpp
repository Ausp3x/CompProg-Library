// A/B rows of 08-modintmini.hpp for 06-compare.py: the main rows of a modint mini (05-testing.md, Benchmarks), random operands.
#include "08-modintmini.hpp"
#include "00-perf.hpp"

constexpr int N = 4096;
static Rows *rows;

template<typename T> [[gnu::noinline, gnu::noipa]] void kAdd(T *a, const T *b, int n) { for (int i = 0; i < n; ++i) { a[i] += b[i]; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kSub(T *a, const T *b, int n) { for (int i = 0; i < n; ++i) { a[i] -= b[i]; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kMul(T *o, const T *a, const T *b, int n) { for (int i = 0; i < n; ++i) { o[i] = a[i] * b[i]; } }
template<typename T> [[gnu::noinline, gnu::noipa]] T kChain(const T *a, int n) { T r = 1; for (int i = 0; i < n; ++i) { r *= a[i]; } return r; }
template<typename T> [[gnu::noinline, gnu::noipa]] void kDiv(T *o, const T *a, const T *b, int n) { for (int i = 0; i < n; ++i) { o[i] = a[i] / b[i]; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kInv(T *o, const T *a, int n) { for (int i = 0; i < n; ++i) { o[i] = inv(a[i]); } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kPow(T *o, const T *a, const ulng *e, int n) { for (int i = 0; i < n; ++i) { o[i] = pow(a[i], e[i]); } }
template<typename T, typename X> [[gnu::noinline, gnu::noipa]] void kCtor(T *o, const X *x, int n) { for (int i = 0; i < n; ++i) { o[i] = T(x[i]); } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kIn(T *o, const string &s, int n) { std::istringstream in(s); for (int i = 0; i < n; ++i) { in >> o[i]; } }
template<typename T> [[gnu::noinline, gnu::noipa]] ulng kOut(const T *a, int n) { std::ostringstream out; for (int i = 0; i < n; ++i) { out << a[i] << ' '; } return out.str().size(); }

template<typename T> ulng digest(const vector<T> &v) {
    ulng h = 0;
    for (const T &x : v) { h = h * 1000003 + ulng(x.val()); }
    return h;}

template<typename T> void suite(const string &type) {
    using W = typename T::Word;
    const W mod = T::mod();
    std::mt19937_64 &rng = rows->rng;
    vector<T> a(N), b(N), o(N); vector<ulng> e(N); vector<lng> l(N); vector<int> k(N); string text;
    auto word = [&] { return W(rng() % mod); };
    auto unit = [&] { W x; do { x = word(); } while (gcd(ulng(x), ulng(mod)) != 1); return x; };
    auto gen = [&] { for (int i = 0; i < N; ++i) { a[i] = T::raw(word()); b[i] = T::raw(word()); } };
    auto units = [&] { for (int i = 0; i < N; ++i) { a[i] = T::raw(word()); b[i] = T::raw(unit()); } };
    auto all = [&] { return digest(o); };
    auto row = [&](const string &name, auto g, auto f, auto c) { rows->run(type, name, N, [&] { o.assign(N, T()); g(); }, f, c); };
    row("add", gen, [&] { kAdd(a.data(), b.data(), N); }, [&] { return digest(a); });
    row("sub", gen, [&] { kSub(a.data(), b.data(), N); }, [&] { return digest(a); });
    row("mul", gen, [&] { kMul(o.data(), a.data(), b.data(), N); }, all);
    T chained;
    row("chain", units, [&] { chained = kChain(b.data(), N); }, [&] { return ulng(chained.val()); });
    row("div", units, [&] { kDiv(o.data(), a.data(), b.data(), N); }, all);
    row("inv", units, [&] { kInv(o.data(), b.data(), N); }, all);
    // Exponents in each octave [2^(k - 1), 2^k) for k = 1 to 9, around the Montgomery threshold, and of 30 and 64 bits.
    for (int bits : {1, 2, 3, 4, 5, 6, 7, 8, 9, 30, 64}) {
        ulng top = bits < 10 ? 1ULL << (bits - 1) : 0;
        row("pow" + std::to_string(bits), [&, bits, top] { gen(); for (ulng &x : e) { x = bits == 64 ? rng() : rng() >> (64 - bits) | top; } },
            [&] { kPow(o.data(), a.data(), e.data(), N); }, all);}
    row("ctor-lng", [&] { for (lng &x : l) { x = lng(rng()); } }, [&] { kCtor(o.data(), l.data(), N); }, all);
    row("ctor-lng-pos", [&] { for (lng &x : l) { x = lng(rng() >> 1); } }, [&] { kCtor(o.data(), l.data(), N); }, all);
    row("ctor-int", [&] { for (int &x : k) { x = int(rng()); } }, [&] { kCtor(o.data(), k.data(), N); }, all);
    row("in", [&] { text.clear(); for (int i = 0; i < N; ++i) { text += std::to_string(rng() >> (rng() & 63)) + ' '; } },
        [&] { kIn(o.data(), text, N); }, all);
    ulng written = 0;
    row("out", gen, [&] { written = kOut(a.data(), N); }, [&] { return written; });}

template<uint MOD> void fixed32(const string &type) { suite<ModIntMini<MOD>>(type); }
template<ulng MOD> void fixed64(const string &type) { suite<ModInt64Mini<MOD>>(type); }
void runtime32(const string &type, uint m) { DynModIntMini<0>::setMod(m); suite<DynModIntMini<0>>(type); }
void runtime64(const string &type, ulng m) { DynModInt64Mini<0>::setMod(m); suite<DynModInt64Mini<0>>(type); }

int main(int argc, char **argv) {
    Rows table(argc, argv); rows = &table;
    constexpr ulng P64 = ulng(0) - 59, H63 = (ulng(1) << 63) + 29, E18 = 1000000000000000000ULL;
    // Static and runtime moduli: the common prime, the top of the 32-bit word, 64-bit words below 2^32, odd ones above, an even one.
    fixed32<998244353>("S32"); fixed32<4294967291U>("S32q"); fixed64<998244353>("S64s"); fixed64<P64>("S64l"); fixed64<H63>("S64h");
    fixed64<E18>("S64e");
    runtime32("D32", 998244353); runtime32("D32q", 4294967291U); runtime64("D64s", 998244353); runtime64("D64l", P64); runtime64("D64h", H63);
    runtime64("D64e", E18);}
