// A/B rows of 07-modint.hpp for 06-compare.py: every operation on every dispatch class, with predictable, random and worst-case data.
#include "07-modint.hpp"
#include "00-perf.hpp"

constexpr int N = 4096;
static Rows *rows;

template<typename T> [[gnu::noinline, gnu::noipa]] void kAdd(T *a, const T *b, int n) { for (int i = 0; i < n; ++i) { a[i] += b[i]; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kSub(T *a, const T *b, int n) { for (int i = 0; i < n; ++i) { a[i] -= b[i]; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kAxpy(T *t, const T *s, T c, int n) { for (int i = 0; i < n; ++i) { t[i] -= s[i] * c; } }
template<typename T> [[gnu::noinline, gnu::noipa]] T kSum(const T *a, int n) { T r = 0; for (int i = 0; i < n; ++i) { r += a[i]; } return r; }
template<typename T> [[gnu::noinline, gnu::noipa]] T kSubSum(const T *a, int n) { T r = 0; for (int i = 0; i < n; ++i) { r -= a[i]; } return r; }
template<typename T> [[gnu::noinline, gnu::noipa]] T kAlt(const T *a, int n) { T r = 0; for (int i = 0; i + 1 < n; i += 2) { r += a[i]; r -= a[i + 1]; } return r; }
template<typename T> [[gnu::noinline, gnu::noipa]] void kMul(T *o, const T *a, const T *b, int n) { for (int i = 0; i < n; ++i) { o[i] = a[i] * b[i]; } }
template<typename T> [[gnu::noinline, gnu::noipa]] T kChain(const T *a, int n) { T r = 1; for (int i = 0; i < n; ++i) { r *= a[i]; } return r; }
// A product and a converted source that stay the same through the loop: GCC computes them once when the header lets it see them.
template<typename T> [[gnu::noinline, gnu::noipa]] void kHoistMul(T *o, const T *a, T x, T y, int n) { for (int i = 0; i < n; ++i) { o[i] = a[i] + x * y; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kHoistCtor(T *o, const T *a, lng k, int n) { for (int i = 0; i < n; ++i) { o[i] = a[i] + k; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kHoistCtorInt(T *o, const T *a, int k, int n) { for (int i = 0; i < n; ++i) { o[i] = a[i] + k; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kHoistCtorUint(T *o, const T *a, uint k, int n) { for (int i = 0; i < n; ++i) { o[i] = a[i] + k; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kDet3(T *o, const T *a, int n) {
    for (int i = 0; i + 9 <= n; i += 9) {
        const T *m = a + i;
        o[i] = m[0] * (m[4] * m[8] - m[5] * m[7]) - m[1] * (m[3] * m[8] - m[5] * m[6]) + m[2] * (m[3] * m[7] - m[4] * m[6]);
        o[i + 1] = m[0] * m[1] * m[2] + m[3] * m[4] * m[5] + m[6] * m[7] * m[8];}}
template<typename T> [[gnu::noinline, gnu::noipa]] T kHorner(const T *a, int n, T x) {
    T r = 0;
    for (int i = 0; i + 12 <= n; i += 12) {
        const T *c = a + i;
        r += ((((((((((c[0] * x + c[1]) * x + c[2]) * x + c[3]) * x + c[4]) * x + c[5]) * x + c[6]) * x + c[7]) * x + c[8]) * x + c[9]) * x + c[10]) * x + c[11];}
    return r;}
template<typename T> [[gnu::noinline, gnu::noipa]] void kNeg(T *o, const T *a, int n) { for (int i = 0; i < n; ++i) { o[i] = -a[i]; } }
template<typename T> [[gnu::noinline, gnu::noipa]] T kNegChain(const T *a, int n) { T r = 1; for (int i = 0; i < n; ++i) { r = -r + a[i]; } return r; }
template<typename T> [[gnu::noinline, gnu::noipa]] T kIncChain(const T *a, int n) { T r = 1; for (int i = 0; i < n; ++i) { ++r; r += a[i]; } return r; }
template<typename T> [[gnu::noinline, gnu::noipa]] T kDecChain(const T *a, int n) { T r = 1; for (int i = 0; i < n; ++i) { --r; r += a[i]; } return r; }
template<typename T> [[gnu::noinline, gnu::noipa]] void kInc(T *a, int n) { for (int i = 0; i < n; ++i) { ++a[i]; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kDec(T *a, int n) { for (int i = 0; i < n; ++i) { --a[i]; } }
// In place, as a loop over a container writes them: the vectorizer accepts some source forms of an operator and not others.
template<typename T> [[gnu::noinline, gnu::noipa]] void kNegIn(T *a, int n) { for (int i = 0; i < n; ++i) { a[i] = -a[i]; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kScale(T *a, T k, int n) { for (int i = 0; i < n; ++i) { a[i] *= k; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kSquare(T *a, int n) { for (int i = 0; i < n; ++i) { a[i] *= a[i]; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kAddK(T *a, T k, int n) { for (int i = 0; i < n; ++i) { a[i] += k; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kSubK(T *a, T k, int n) { for (int i = 0; i < n; ++i) { a[i] -= k; } }
template<typename T, typename E> [[gnu::noinline, gnu::noipa]] void kPow(T *o, const T *a, const E *e, int n) { for (int i = 0; i < n; ++i) { o[i] = pow(a[i], e[i]); } }
template<typename T, typename E> [[gnu::noinline, gnu::noipa]] void kPowDep(T *o, const T *a, const E *e, int n) { T r = a[0]; for (int i = 0; i < n; ++i) { o[i] = r = pow(r + a[i], e[i]); } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kPowLiteral(T *o, const T *a, int n) { for (int i = 0; i < n; ++i) { o[i] = pow(a[i], 1000000005ULL); } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kInv(T *o, const T *a, int n) { for (int i = 0; i < n; ++i) { o[i] = inv(a[i]); } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kInvChain(T *o, const T *a, int n) { T x = a[0]; for (int i = 0; i < n; ++i) { x = inv(x) * a[i]; o[i] = x; } }
template<typename T> [[gnu::noinline, gnu::noipa]] bool kBatch(const vector<T> &a, vector<T> &o) { return batchInv(a, o); }
template<typename T> [[gnu::noinline, gnu::noipa]] ulng kTrySqrt(T *o, const T *a, int n) { ulng c = 0; for (int i = 0; i < n; ++i) { c += trySqrt(a[i], o[i]); } return c; }
template<typename T> [[gnu::noinline, gnu::noipa]] void kSqrtDep(T *o, const T *a, int n) { T r = a[0]; for (int i = 0; i < n; ++i) { o[i] = r = sqrt(r + a[i]); } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kSqrt(T *o, const T *a, int n) { for (int i = 0; i < n; ++i) { o[i] = sqrt(a[i]); } }
template<typename T, typename X> [[gnu::noinline, gnu::noipa]] void kCtor(T *o, const X *x, int n) { for (int i = 0; i < n; ++i) { o[i] = T(x[i]); } }
template<typename T> struct Open : T { static T put(typename T::Word w) { if constexpr (requires { T::from(w); }) { return T::from(w); } else { T r; r.n = w; return r; } } };
template<typename T> T put(typename T::Word w) { return Open<T>::put(w); } // a canonical word as a value of either form, through the header's protected helper
template<typename T> [[gnu::noinline, gnu::noipa]] void kRed(T *o, const typename T::Wide *x, int n) { for (int i = 0; i < n; ++i) { o[i] = put<T>(T::red(x[i])); } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kFill(T *o, int n) { for (int i = 0; i < n; ++i) { o[i] = T(); } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kFillLiteral(T *o, int n) { for (int i = 0; i < n; ++i) { o[i] = 0; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kAlloc(vector<T> &o, int n) { o = vector<T>(n); }
template<typename T> [[gnu::noinline, gnu::noipa]] void kFillOne(T *o, int n) { for (int i = 0; i < n; ++i) { o[i] = 1; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kAffineLiteral(T *o, const T *a, int n) { for (int i = 0; i < n; ++i) { o[i] = a[i] * 3 + 1; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kAffineMax(T *o, const T *a, int n) { for (int i = 0; i < n; ++i) { o[i] = a[i] * 3 + 4294967295u; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kAddLiteral(T *o, const T *a, int n) { for (int i = 0; i < n; ++i) { o[i] = a[i] + 5; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kSubLiteral(T *o, const T *a, int n) { for (int i = 0; i < n; ++i) { o[i] = a[i] - 5; } }
template<typename T> [[gnu::noinline, gnu::noipa]] T kAddLiteralChain(const T *a, int n) { T r = 1; for (int i = 0; i < n; ++i) { r += 5; r += a[i]; } return r; }
template<typename T> [[gnu::noinline, gnu::noipa]] T kSubLiteralChain(const T *a, int n) { T r = 1; for (int i = 0; i < n; ++i) { r -= 5; r += a[i]; } return r; }
template<typename T> [[gnu::noinline, gnu::noipa]] void kAddLiteralIn(T *a, int n) { for (int i = 0; i < n; ++i) { a[i] += 5; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kSubLiteralIn(T *a, int n) { for (int i = 0; i < n; ++i) { a[i] -= 5; } }
template<typename T, typename X> [[gnu::noinline, gnu::noipa]] T kCtorSum(const X *x, int n) { T r = 0; for (int i = 0; i < n; ++i) { r += T(x[i]); } return r; }
template<typename T> [[gnu::noinline, gnu::noipa]] void kCountOne(T *o, const T *a, int n) { int c = 0; for (int i = 0; i < n; ++i) { c += a[i] == 1; } o[0] = c; }
template<typename T> [[gnu::noinline, gnu::noipa]] void kRead(T *o, istream &is, int n) { for (int i = 0; i < n; ++i) { is >> o[i]; } }
template<typename T> [[gnu::noinline, gnu::noipa]] void kWrite(ostream &os, const T *a, int n) { for (int i = 0; i < n; ++i) { os << a[i] << ' '; } }
template<typename T> [[gnu::noinline, gnu::noipa]] ulng kVal(const T *a, int n) { ulng s = 0; for (int i = 0; i < n; ++i) { s += a[i].val(); } return s; }
template<typename T> [[gnu::noinline, gnu::noipa]] void kRaw(T *o, const typename T::Word *w, int n) { for (int i = 0; i < n; ++i) { o[i] = T::raw(w[i]); } }
template<typename T> [[gnu::noinline, gnu::noipa]] ulng kLess(const T *a, const T *b, int n) { ulng c = 0; for (int i = 0; i < n; ++i) { c += a[i] < b[i]; } return c; }
// A stream buffer over a string. Input: a get area of `chunk` bytes refilled from the text (LINE: one line at a time, as a terminal or an
// interactive judge delivers it; 0: no area, every character a virtual call). Output: a put area of `chunk` bytes flushed to `sink`.
struct Chunks : std::streambuf {
    static constexpr size_t LINE = size_t(-1);
    string text, sink; size_t at = 0, chunk; vector<char> area;
    explicit Chunks(size_t c) : chunk(c), area(c == LINE ? 0 : c) {}
    void reset(string t = {}) {
        text = std::move(t); at = 0; sink.clear(); setg(nullptr, nullptr, nullptr);
        if (!area.empty()) { setp(area.data(), area.data() + area.size()); }}
    int_type underflow() override {
        if (at == text.size()) { return traits_type::eof(); }
        if (!chunk) { return traits_type::to_int_type(text[at]); }
        size_t k = chunk == LINE ? std::min(text.find('\n', at), text.size() - 1) + 1 - at : std::min(chunk, text.size() - at);
        setg(text.data() + at, text.data() + at, text.data() + at + k); at += k;
        return traits_type::to_int_type(*gptr());}
    int_type uflow() override { return chunk ? std::streambuf::uflow() : at == text.size() ? traits_type::eof() : traits_type::to_int_type(text[at++]); }
    int_type overflow(int_type c) override {
        if (!area.empty()) { sink.append(pbase(), pptr()); setp(area.data(), area.data() + area.size()); }
        if (!traits_type::eq_int_type(c, traits_type::eof())) { sink += traits_type::to_char_type(c); }
        return traits_type::not_eof(c);}
    int sync() override { overflow(traits_type::eof()); return 0; }
    ulng written() { overflow(traits_type::eof()); return ulng(std::hash<string>{}(sink)); }
};
// 1024 cache lines, more than a 48 KB first-level cache holds: the call that follows finds its tables in the second level.
static vector<unsigned char> spill(1 << 16, 1); static ulng spilled;
[[gnu::always_inline]] inline void evict(int i, ulng &s) { for (int j = i & 63; j < 1 << 16; j += 64) { s += spill[j]; } }
// Written before a cold row's kernel, untimed: 4 MB empty the first two cache levels, 64 MB all three, of every table and operand.
static vector<unsigned char> flood(size_t(64) << 20, 1);
[[gnu::noinline, gnu::noipa]] void chill(size_t bytes) { for (size_t i = 0; i < bytes; i += 64) { ++flood[i]; } }
constexpr int FEW = 64; // calls of a cold row: few enough that each finds its table line unread since the flood
template<typename T> [[gnu::noinline, gnu::noipa]] void kEvict(T *o, const T *a, int n) { ulng s = 0; for (int i = 0; i < n; ++i) { evict(i, s); o[i] = a[i]; } spilled = s; }
// Each operand a value of [lo, lo + width) chosen by the inverse before it: the table's latency, not its throughput.
template<typename T> [[gnu::noinline, gnu::noipa]] void kInvDep(T *o, const T *a, int n, ulng lo, ulng width) {
    ulng v = lo;
    for (int i = 0; i < n; ++i) { T r = inv(T::raw(typename T::Word(v))); o[i] = r; v = lo + ((ulng(r.val()) + ulng(a[i].val())) & (width - 1)); }}
template<typename T> [[gnu::noinline, gnu::noipa]] ulng kTryInv(T *o, const T *a, int n) { ulng c = 0; for (int i = 0; i < n; ++i) { c += tryInv(a[i], o[i]); } return c; }
template<typename T> [[gnu::noinline, gnu::noipa]] void kInvEvict(T *o, const T *a, int n) { ulng s = 0; for (int i = 0; i < n; ++i) { evict(i, s); o[i] = inv(a[i]); } spilled = s; }
template<typename T> [[gnu::noinline, gnu::noipa]] void kWriteEvict(ostream &os, const T *a, int n) { ulng s = 0; for (int i = 0; i < n; ++i) { evict(i, s); os << a[i] << ' '; } spilled = s; }
template<typename T> [[gnu::noinline, gnu::noipa]] void kSqrtEvict(T *o, const T *a, int n) { ulng s = 0; for (int i = 0; i < n; ++i) { evict(i, s); o[i] = sqrt(a[i]); } spilled = s; }
[[gnu::noinline, gnu::noipa]] ulng kPrime(const ulng *p, int n) { ulng c = 0; for (int i = 0; i < n; ++i) { c += modint_detail::isPrime(p[i]); } return c; }
[[gnu::noinline, gnu::noipa]] ulng kPrimeEvict(const ulng *p, int n) { ulng s = 0, c = 0; for (int i = 0; i < n; ++i) { evict(i, s); c += modint_detail::isPrime(p[i]); } spilled = s; return c; }
[[gnu::noinline, gnu::noipa]] ulng kSumEvict(const ulng *p, int n) { ulng s = 0, c = 0; for (int i = 0; i < n; ++i) { evict(i, s); c += p[i]; } spilled = s; return c; }

template<typename T> ulng digest(const vector<T> &o) { ulng c = 0; for (const T &x : o) { c = c * 0x100000001b3ULL + x.val(); } return c; }

// Arithmetic, powers, inverses, construction and stream rows of one type; `prime` adds the rows that need a field.
template<typename T> void suite(const string &type, bool prime) {
    using W = typename T::Word;
    const W mod = T::mod();
    std::mt19937_64 &rng = rows->rng;
    vector<T> a(N), b(N), o(N); vector<ulng> e(N);
    auto word = [&] { return W(rng() % mod); };
    auto coprime = [&](W x) { return gcd(ulng(x), ulng(mod)) == 1; };
    auto unit = [&] { W x; do { x = word(); } while (!coprime(x)); return x; };
    auto below = [&](ulng k) { W x; do { x = W(1 + rng() % k % (mod - 1)); } while (!coprime(x)); return x; }; // a unit in [1, k]
    auto gen = [&] { for (int i = 0; i < N; ++i) { a[i] = T::raw(word()); b[i] = T::raw(word()); } };
    auto every = [&](W v) { return [&, v] { gen(); for (int i = 0; i < N; i += 7) { a[i] = T::raw(v); } }; };
    auto quarter = [&](W v) { return [&, v] { gen(); for (int i = 0; i < N; ++i) { if (rng() % 4 == 0) { a[i] = T::raw(v); } } }; };
    auto first = [&] { return ulng(o[0].val()); };
    auto all = [&] { return digest(o); };
    auto self = [&] { return digest(a); };
    // Each repetition starts from a zeroed output: a kernel that leaves entries unwritten (det3, a failed tryInv) digests no earlier row's values,
    // so a row's checksum is the same under every filter.
    auto row = [&](const string &name, auto g, auto f, auto c) { rows->run(type, name, N, [&] { o.assign(N, T()); g(); }, f, c); };
    row("add", gen, [&] { kAdd(a.data(), b.data(), N); }, self);
    row("sub", gen, [&] { kSub(a.data(), b.data(), N); }, self);
    row("axpy", gen, [&] { kAxpy(a.data(), b.data(), b[7], N); }, self);
    row("sum", gen, [&] { o[0] = kSum(a.data(), N); }, first);
    row("subsum", gen, [&] { o[0] = kSubSum(a.data(), N); }, first);
    row("altsum", gen, [&] { o[0] = kAlt(a.data(), N); }, first);
    row("mul", gen, [&] { kMul(o.data(), a.data(), b.data(), N); }, all);
    row("chain", gen, [&] { o[0] = kChain(a.data(), N); }, first);
    row("det3", gen, [&] { kDet3(o.data(), a.data(), N); }, all);
    row("horner12", gen, [&] { o[0] = kHorner(a.data(), N, a[5]); }, first);
    row("hoist-mul", gen, [&] { kHoistMul(o.data(), a.data(), a[3], b[5], N); }, all);
    row("hoist-ctor", gen, [&] { kHoistCtor(o.data(), a.data(), lng(ulng(b[9].val()) >> 1) + 12345, N); }, all);
    row("hoist-ctor-int", gen, [&] { kHoistCtorInt(o.data(), a.data(), int(uint(b[9].val()) >> 2) - 54321, N); }, all);
    row("hoist-ctor-uint", gen, [&] { kHoistCtorUint(o.data(), a.data(), uint(b[9].val()) | 3, N); }, all);
    row("neg", gen, [&] { kNeg(o.data(), a.data(), N); }, all);
    row("neg-zeros", quarter(0), [&] { kNeg(o.data(), a.data(), N); }, all);
    row("negchain", gen, [&] { o[0] = kNegChain(a.data(), N); }, first);
    row("incchain", gen, [&] { o[0] = kIncChain(a.data(), N); }, first);
    row("decchain", gen, [&] { o[0] = kDecChain(a.data(), N); }, first);
    row("neg-inplace", gen, [&] { kNegIn(a.data(), N); }, self);
    row("neg-inplace-zeros", quarter(0), [&] { kNegIn(a.data(), N); }, self);
    row("scale", gen, [&] { kScale(a.data(), b[7], N); }, self);
    row("square", gen, [&] { kSquare(a.data(), N); }, self);
    row("addk", gen, [&] { kAddK(a.data(), b[7], N); }, self);
    row("subk", gen, [&] { kSubK(a.data(), b[7], N); }, self);
    row("inc", every(mod - 1), [&] { kInc(a.data(), N); }, self);
    row("inc-rand", quarter(mod - 1), [&] { kInc(a.data(), N); }, self);
    row("dec", every(0), [&] { kDec(a.data(), N); }, self);
    row("dec-rand", quarter(0), [&] { kDec(a.data(), N); }, self);
    auto power = [&](const string &name, auto exponent) {
        row("pow-" + name, [&] { gen(); for (int i = 0; i < N; ++i) { e[i] = exponent(i); } }, [&] { kPow(o.data(), a.data(), e.data(), N); }, all);};
    for (ulng x : {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 16, 20, 31, 40, 63, 64, 100, 127, 128, 255, 256, 300, 511, 512, 1000, 1023, 1024, 2047, 2048, 3001, 4095, 65536, 100003, 10000019, 1000000005}) {
        power(std::to_string(x), [&](int) { return x; });}
    power("fermat", [&](int) { return ulng(mod - 2); });
    power("golden", [&](int) { return 0x9E3779B97F4A7C15ULL; });
    power("alt2", [&](int i) { return i & 1 ? 100003ULL : 1000000005ULL; });
    power("below5", [&](int) { return rng() % 5; });
    for (int bits : {4, 5, 6, 7, 8, 9, 10, 11, 12, 16, 20, 64}) { power("rand" + std::to_string(bits), [&](int) { return rng() >> (64 - bits); }); }
    for (int bits : {6, 12, 20, 64}) { // each base the previous power plus an operand: one dependent chain through the calls
        row("pow-dep-rand" + std::to_string(bits), [&] { gen(); for (int i = 0; i < N; ++i) { e[i] = rng() >> (64 - bits); } }, [&] { kPowDep(o.data(), a.data(), e.data(), N); }, all);}
    row("pow-literal", gen, [&] { kPowLiteral(o.data(), a.data(), N); }, all);
    { // pow as called with a signed exponent (never negative, always, half the time: units) and with a 128-bit one
        vector<int> ei(N); vector<ulll> ew(N); auto units = [&] { for (T &x : a) { x = T::raw(unit()); } };
        row("pow-int", [&] { gen(); for (int &x : ei) { x = int(rng() >> 34); } }, [&] { kPow(o.data(), a.data(), ei.data(), N); }, all);
        row("pow-int-neg", [&] { units(); for (int &x : ei) { x = -int(rng() >> 34) - 1; } }, [&] { kPow(o.data(), a.data(), ei.data(), N); }, all);
        row("pow-int-signs", [&] { units(); for (int &x : ei) { x = int(rng() >> 34); if (rng() & 1) { x = -x; } } }, [&] { kPow(o.data(), a.data(), ei.data(), N); }, all);
        row("pow-u128", [&] { gen(); for (ulll &x : ew) { x = ulll(rng()) << 40 | rng() >> 24; } }, [&] { kPow(o.data(), a.data(), ew.data(), N); }, all);
        row("pow-u128-same", [&] { gen(); for (ulll &x : ew) { x = ulll(0x9E3779B97F4A7C15ULL) << 40 | 0xC15; } }, [&] { kPow(o.data(), a.data(), ew.data(), N); }, all);
        row("pow-u128-high", [&] { gen(); for (ulll &x : ew) { x = ulll(rng() >> 24) << 64 | 0x9E3779B97F4A7C15ULL; } }, [&] { kPow(o.data(), a.data(), ew.data(), N); }, all);}
    row("inv", [&] { for (T &x : a) { x = T::raw(unit()); } }, [&] { kInv(o.data(), a.data(), N); }, all); // a ring needs units only
    rows->net(type, "inv-evict", N, [&] { for (T &x : a) { x = T::raw(unit()); } }, [&] { kInvEvict(o.data(), a.data(), N); }, [&] { kEvict(o.data(), a.data(), N); }, all);
    row("inv-chain", [&] { for (T &x : a) { x = T::raw(unit()); } }, [&] { kInvChain(o.data(), a.data(), N); }, all); // each inverse waits for the one before it
    row("inv-small", [&] { for (T &x : a) { x = T::raw(below(100000)); } }, [&] { kInv(o.data(), a.data(), N); }, all);
    row("inv-tiny", [&] { for (T &x : a) { x = T::raw(below(15)); } }, [&] { kInv(o.data(), a.data(), N); }, all);
    { // tryInv as called: units, zeros, the values as they come under a ring, and its non-units below 2048 (a field has zero alone)
        ulng got = 0; auto count = [&] { return digest(o) + got; };
        auto nonunit = [&] { W x; do { x = W(rng() % min<ulng>(mod, 2048)); } while (coprime(x) && mod != 1); return x; };
        row("tryinv", [&] { for (T &x : a) { x = T::raw(unit()); } }, [&] { got = kTryInv(o.data(), a.data(), N); }, count);
        row("tryinv-zero", [&] { for (T &x : a) { x = T(); } }, [&] { got = kTryInv(o.data(), a.data(), N); }, count);
        if (!prime && mod > 16384) {
            row("tryinv-any", gen, [&] { got = kTryInv(o.data(), a.data(), N); }, count);
            row("tryinv-nonunit", [&] { for (T &x : a) { x = T::raw(nonunit()); } }, [&] { got = kTryInv(o.data(), a.data(), N); }, count);}}
    if (mod > 16384 && mod % 2 == 1) { row("inv-neg-small", [&] { for (T &x : a) { x = T::raw(W(mod - below(2047))); } }, [&] { kInv(o.data(), a.data(), N); }, all); }
    row("inv-repeat", [&] { T pool[64]; for (T &x : pool) { x = T::raw(unit()); } for (T &x : a) { x = pool[rng() % 64]; } }, [&] { kInv(o.data(), a.data(), N); }, all); // 64 values, each many times
    if (mod > 16384) { // units of [16, 256), [256, 2048) and [2048, 16384), the ranges a table could answer; the last two also with the first-level cache evicted
        auto span = [&](ulng lo, ulng hi) { return [&, lo, hi] { for (T &x : a) { W v; do { v = W(lo + rng() % (hi - lo)); } while (!coprime(v)); x = T::raw(v); } }; };
        row("inv-b8", span(16, 256), [&] { kInv(o.data(), a.data(), N); }, all);
        row("inv-b11", span(256, 2048), [&] { kInv(o.data(), a.data(), N); }, all);
        rows->net(type, "inv-b11-evict", N, span(256, 2048), [&] { kInvEvict(o.data(), a.data(), N); }, [&] { kEvict(o.data(), a.data(), N); }, all);
        row("inv-b14", span(2048, 16384), [&] { kInv(o.data(), a.data(), N); }, all);
        rows->net(type, "inv-b14-evict", N, span(2048, 16384), [&] { kInvEvict(o.data(), a.data(), N); }, [&] { kEvict(o.data(), a.data(), N); }, all);
        if (mod > 65536) {
            row("inv-b16", span(16384, 65536), [&] { kInv(o.data(), a.data(), N); }, all);
            rows->net(type, "inv-b16-evict", N, span(16384, 65536), [&] { kInvEvict(o.data(), a.data(), N); }, [&] { kEvict(o.data(), a.data(), N); }, all);}
        // The same ranges as a dependent chain (a field: every value is a unit), and FEW calls after a flood of the caches.
        auto few = [&] { ulng c = 0; for (int i = 0; i < FEW; ++i) { c = c * 0x100000001b3ULL + o[i].val(); } return c; };
        if (mod > (ulng(1) << 21)) {
            row("inv-b18", span(65536, 262144), [&] { kInv(o.data(), a.data(), N); }, all);
            rows->net(type, "inv-b18-evict", N, span(65536, 262144), [&] { kInvEvict(o.data(), a.data(), N); }, [&] { kEvict(o.data(), a.data(), N); }, all);
            row("inv-b20", span(262144, 1048576), [&] { kInv(o.data(), a.data(), N); }, all);
            rows->net(type, "inv-b20-evict", N, span(262144, 1048576), [&] { kInvEvict(o.data(), a.data(), N); }, [&] { kEvict(o.data(), a.data(), N); }, all);}
        for (auto [tag, lo, hi, width] : {tuple{"b11", 256, 2048, 1024}, tuple{"b14", 2048, 16384, 8192}, tuple{"b18", 65536, 262144, 131072}, tuple{"b20", 262144, 1048576, 524288}}) {
            if (ulng(hi) * 2 > ulng(mod)) { continue; }
            string name = string("inv-") + tag;
            if (prime) { row(name + "-dep", gen, [&, lo, width] { kInvDep(o.data(), a.data(), N, lo, width); }, all); }
            for (auto [level, bytes] : {pair{"-l3", size_t(4) << 20}, pair{"-cold", size_t(64) << 20}}) {
                rows->run(type, name + level, FEW, [&, lo, hi, bytes] { span(lo, hi)(); chill(bytes); }, [&] { kInv(o.data(), a.data(), FEW); }, few);
                if (prime) { rows->run(type, name + "-dep" + level, FEW, [&, bytes] { gen(); chill(bytes); }, [&, lo, width] { kInvDep(o.data(), a.data(), FEW, lo, width); }, few); }}}
        for (auto [level, bytes] : {pair{"-l3", size_t(4) << 20}, pair{"-cold", size_t(64) << 20}}) {
            rows->run(type, string("inv") + level, FEW, [&, bytes] { for (T &x : a) { x = T::raw(unit()); } chill(bytes); }, [&] { kInv(o.data(), a.data(), FEW); }, few);
            rows->run(type, string("inv-chain") + level, FEW, [&, bytes] { for (T &x : a) { x = T::raw(unit()); } chill(bytes); }, [&] { kInvChain(o.data(), a.data(), FEW); }, few);}}
    if (prime) { row("sqrt", gen, [&] { kSqrt(o.data(), a.data(), N); }, all); }
    for (int k : {1, 2, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128, 192, 256, 384, 512, 1024, 2048, 4096}) {
        vector<vector<T>> u(N / k, vector<T>(k)); vector<T> r(k); // N / k vectors: one repeated vector teaches the predictor its inverse
        rows->run(type, "batch-" + std::to_string(k), double(k) * (N / k), [&] { for (auto &v : u) { for (T &x : v) { x = T::raw(unit()); } } },
                  [&] { for (const auto &v : u) { kBatch(v, r); } }, [&] { return digest(r); });}
    auto ctor = [&](const string &name, auto value) {
        vector<decltype(value())> x(N);
        row("ctor-" + name, [&] { for (auto &v : x) { v = value(); } }, [&] { kCtor(o.data(), x.data(), N); }, all);};
    auto wide = [&] { return ulll(rng()) << 64 | rng(); };
    ctor("int8", [&] { return int8_t(rng()); });
    ctor("int16", [&] { return int16_t(rng()); });
    ctor("int", [&] { return int(rng()); });
    ctor("int-pos", [&] { return int(rng() >> 33); });
    ctor("uint", [&] { return uint(rng()); });
    ctor("lng", [&] { return lng(rng()); });
    ctor("lng-pos", [&] { return lng(rng() >> 1); });
    ctor("lng-small", [&] { return lng(rng() >> 24); });
    ctor("lng-diff", [&] { return lng(rng() >> 24) - lng(rng() >> 24); });
    ctor("ulng", [&] { return ulng(rng()); });
    ctor("u128", wide);
    ctor("u128-sum", [&] { return wide() >> 58; });
    ctor("u128-small", [&] { return ulll(rng() >> 34); });
    ctor("u128-mix", [&] { return wide() >> (rng() & 1 ? 70 : 20); });
    ctor("i128", [&] { return lll(wide()); });
    auto ctorSum = [&](const string &name, auto value) { // construction inside a sum, which no loop vectorizes: the scalar code of each form
        vector<decltype(value())> x(N);
        row("sum-ctor-" + name, [&] { for (auto &v : x) { v = value(); } }, [&] { o[0] = kCtorSum<T>(x.data(), N); }, first);};
    ctorSum("int", [&] { return int(rng()); });
    ctorSum("lng", [&] { return lng(rng()); });
    ctorSum("lng-pos", [&] { return lng(rng() >> 1); });
    vector<typename T::Wide> dw(N); // the reduction hook on a product of residues and on any double-width dividend
    row("red-product", [&] { for (auto &v : dw) { v = typename T::Wide(word()) * word(); } }, [&] { kRed(o.data(), dw.data(), N); }, all);
    row("red-any", [&] { for (auto &v : dw) { v = static_cast<typename T::Wide>(wide()); } }, [&] { kRed(o.data(), dw.data(), N); }, all);
    row("fill", gen, [&] { kFill(o.data(), N); }, all);
    row("fill-literal", gen, [&] { kFillLiteral(o.data(), N); }, all);
    row("alloc", [&] { o.assign(N, T::raw(mod > 1)); }, [&] { kAlloc(o, N); }, all);
    row("fill-one", gen, [&] { kFillOne(o.data(), N); }, all); // literal operands: a dynamic modulus cannot fold them
    row("affine-literal", gen, [&] { kAffineLiteral(o.data(), a.data(), N); }, all);
    row("affine-max", gen, [&] { kAffineMax(o.data(), a.data(), N); }, all);
    row("add-literal", gen, [&] { kAddLiteral(o.data(), a.data(), N); }, all);
    row("sub-literal", gen, [&] { kSubLiteral(o.data(), a.data(), N); }, all);
    row("add-literal-chain", gen, [&] { o[0] = kAddLiteralChain(a.data(), N); }, first);
    row("sub-literal-chain", gen, [&] { o[0] = kSubLiteralChain(a.data(), N); }, first);
    row("add-literal-inplace", gen, [&] { kAddLiteralIn(a.data(), N); }, self);
    row("sub-literal-inplace", gen, [&] { kSubLiteralIn(a.data(), N); }, self);
    row("count-one", every(mod > 1), [&] { kCountOne(o.data(), a.data(), N); }, first);
    vector<W> words(N); ulng acc = 0;
    row("val", gen, [&] { acc = kVal(a.data(), N); }, [&] { return acc; });
    row("raw", [&] { for (W &x : words) { x = word(); } }, [&] { kRaw(o.data(), words.data(), N); }, all);
    row("less", gen, [&] { acc = kLess(a.data(), b.data(), N); }, [&] { return acc; });
    auto tokens = [&](string &text, int digits, int line) { // N tokens of `digits` digits, one in eight negative, `line` to a line
        text.clear();
        for (int i = 0; i < N; ++i) {
            if (rng() % 8 == 0) { text += '-'; }
            for (int d = 0; d < digits; ++d) { text += char('0' + (d ? rng() % 10 : 1 + rng() % 9)); }
            text += i % line == line - 1 ? '\n' : ' ';}};
    for (int digits : {6, 9, 18, 30, 60}) { // one group of eight digits, two, a full chunk, a second chunk, a fold inside the token
        string text; std::istringstream is;
        row("read-" + std::to_string(digits), [&] { tokens(text, digits, 16); is.clear(); is.str(text); }, [&] { kRead(o.data(), is, N); }, all);}
    // Tokens of nine digits by where the get area ends: chunks of 32, 256 and 4096 bytes, one line of 16 tokens or of one token (the area ends behind each line break), no
    // area at all; a stream tied to an output stream, as cin is by default; and lines of four and of one token of three digits, whose last token starts fewer than eight bytes before the area's end.
    auto chunked = [&](const string &name, size_t chunk, int line, bool tied, int digits = 9) {
        Chunks in(chunk), out(64); string text; std::istream is(&in); std::ostream tie(&out);
        if (tied) { is.tie(&tie); }
        row("read-" + std::to_string(digits) + "-" + name, [&] { tokens(text, digits, line); is.clear(); in.reset(text); out.reset(); }, [&] { kRead(o.data(), is, N); }, all);};
    chunked("chunk32", 32, 16, false); chunked("chunk256", 256, 16, false); chunked("chunk4096", 4096, 16, false);
    chunked("line16", Chunks::LINE, 16, false); chunked("line1", Chunks::LINE, 1, false); chunked("nobuf", 0, 16, false); chunked("tied", 4096, 16, true);
    chunked("line4", Chunks::LINE, 4, false, 3); chunked("line1", Chunks::LINE, 1, false, 3);
    std::ostringstream os; string kept;
    row("write", [&] { gen(); os.str(string()); os.clear(); }, [&] { kWrite(os, a.data(), N); }, [&] { kept = os.str(); return ulng(std::hash<string>{}(kept)); });
    auto shorts = [&] { for (auto &v : a) { ulng p = 10; for (ulng j = rng() % 8; j--;) { p *= 10; } v = T(rng() % p); } os.str(string()); os.clear(); }; // one to eight digits, the length random
    row("write-short", shorts, [&] { kWrite(os, a.data(), N); }, [&] { kept = os.str(); return ulng(std::hash<string>{}(kept)); });
    rows->net(type, "write-evict", N, [&] { gen(); os.str(string()); os.clear(); }, [&] { kWriteEvict(os, a.data(), N); }, [&] { kEvict(o.data(), a.data(), N); },
              [&] { kept = os.str(); return ulng(std::hash<string>{}(kept)); }); // the writer with its tables out of the first-level cache
    // The writer by its put area: 4096 bytes, 16 (never room for 20 digits), none; and a stream tied to another, which each output flushes.
    auto emit = [&](const string &name, size_t area, bool tied) {
        Chunks out(area), other(64); std::ostream cs(&out), tie(&other);
        if (tied) { cs.tie(&tie); }
        row("write-" + name, [&] { gen(); out.reset(); other.reset(); cs.clear(); }, [&] { kWrite(cs, a.data(), N); }, [&] { return out.written(); });};
    emit("area4096", 4096, false); emit("area16", 16, false); emit("nobuf", 0, false); emit("tied", 4096, true);}

// Square roots of one prime modulus: random input, residues only, non-residues only, and residues with the tables evicted before each call.
template<typename T> void roots(const string &type) {
    using W = typename T::Word;
    const W mod = T::mod();
    std::mt19937_64 &rng = rows->rng;
    vector<T> a(N), o(N);
    auto word = [&] { return W(rng() % mod); };
    auto residue = [&](T x) { return x.val() == 0 || pow(x, (mod - 1) / 2).val() == 1; };
    auto row = [&](const string &name, auto g) { rows->run(type, name, N, g, [&] { kSqrt(o.data(), a.data(), N); }, [&] { return digest(o); }); };
    row("sqrt-mix", [&] { for (T &x : a) { x = T::raw(word()); } });
    row("sqrt-qr", [&] { for (T &x : a) { T r = T::raw(word()); x = r * r; } });
    row("sqrt-non", [&] { for (T &x : a) { do { x = T::raw(word()); } while (residue(x)); } });
    { // trySqrt as called (a failure leaves its output), and each root waiting for the one before it
        ulng got = 0;
        rows->run(type, "trysqrt-mix", N, [&] { for (int i = 0; i < N; ++i) { a[i] = T::raw(word()); o[i] = T(); } }, [&] { got = kTrySqrt(o.data(), a.data(), N); }, [&] { return digest(o) + got; });
        rows->run(type, "sqrt-dep", N, [&] { for (T &x : a) { x = T::raw(word()); } }, [&] { kSqrtDep(o.data(), a.data(), N); }, [&] { return digest(o); });}
    rows->net(type, "sqrt-qr-evict", N, [&] { for (T &x : a) { T r = T::raw(word()); x = r * r; } }, [&] { kSqrtEvict(o.data(), a.data(), N); },
              [&] { kEvict(o.data(), a.data(), N); }, [&] { return digest(o); });}

// The first `count` primes above 2^bits with p - 1 divisible by 2^s exactly; spread: `count` of them across [2^bits, 2^(bits + 1))
// in random steps, so that their bits differ.
static vector<ulng> primes(int bits, int s, size_t count = 1, bool spread = false) {
    vector<ulng> r; ulng lo = ((ulng(1) << bits) >> s) | 1, step = spread ? std::max<ulng>(lo / count, 1) : 1, x = 88172645463325252ULL;
    for (ulng k = lo; r.size() < count; k += 2) {
        ulng p = (k << s) + 1;
        if (modint_detail::isPrime(p)) { r.push_back(p); x ^= x << 7; x ^= x >> 9; k += 2 * (x % step); }}
    return r;}

// The Montgomery-form types where the header has them, else the canonical ones: against a header without them the rows compare the two forms.
namespace modint_detail { template<ulng M, int ID> struct MontContext; }
template<typename T> concept Complete = requires { sizeof(T); };
template<ulng M> using MontOr = std::conditional_t<Complete<modint_detail::MontContext<M, 0>>, modint_detail::Value<modint_detail::MontContext<M, 0>>, ModInt64<M>>;
template<int ID> using DynMontOr = std::conditional_t<Complete<modint_detail::MontContext<0, ID>>, modint_detail::Value<modint_detail::MontContext<0, ID>>, DynModInt64<ID>>;
template<ulng M> void mont64(const string &type) { suite<MontOr<M>>(type, MontOr<M>::isPrime()); }
template<uint M> void fixed32(const string &type) { suite<ModInt<M>>(type, ModInt<M>::isPrime()); }
template<ulng M> void fixed64(const string &type) { suite<ModInt64<M>>(type, ModInt64<M>::isPrime()); }
static void runtime32(const string &type, uint m) { DynModInt<0>::setMod(m); suite<DynModInt<0>>(type, DynModInt<0>::isPrime()); }
static void runtime64(const string &type, ulng m) { DynModInt64<0>::setMod(m); suite<DynModInt64<0>>(type, DynModInt64<0>::isPrime()); }
// A modulus known prime without the test of setMod: prm = 0 skips it, and the flag is set directly.
template<typename T> void givenPrime(ulng p) { T::setMod(typename T::Word(p), 0); T::is_prime = true; }

int main(int argc, char **argv) {
    Rows table(argc, argv); rows = &table;
    std::mt19937_64 &rng = table.rng;
    constexpr ulng P62 = (ulng(1) << 62) - 57, P64 = ulng(0) - 59, GOLD = 18446744069414584321ULL, J62 = 4611686018427388039ULL;
    // Static 32-bit words: short and long GCC reciprocal sequences, a Mersenne prime, the top of the word, tiny, composite, a power of two, 2^16 + 1.
    fixed32<998244353>("S32"); fixed32<1000000007>("S32b"); fixed32<469762049>("S32c"); fixed32<1000000009>("S32d"); fixed32<167772161>("S32e");
    fixed32<2147483647>("S32f"); fixed32<4294967291U>("S32q"); fixed32<7>("S32tiny"); fixed32<1000000>("S32comp"); fixed32<999999999>("S32o"); fixed32<1U << 30>("S32pow2"); fixed32<65537>("S32u"); fixed32<10>("S32ten");
    // Static 64-bit words: moduli below 2^32, fold moduli (2^62 - 57, 2^64 - 59, Goldilocks), Mersenne61, general reciprocals, even moduli, 2^16 + 1.
    fixed64<7>("S64tiny"); fixed64<998244353>("S64s"); fixed64<1000000007>("S64b"); fixed64<469762049>("S64c"); fixed64<1000000009>("S64d");
    fixed64<167772161>("S64e"); fixed64<2147483647>("S64f"); fixed64<3221225473>("S64n"); fixed64<4294967291>("S64q"); fixed64<1000003>("S64t");
    fixed64<999999999>("S64o"); fixed64<754974721>("S64v"); fixed64<2013265921>("S64w"); fixed64<4000000000ULL>("S64ev32");
    fixed64<1000000000039ULL>("S64g"); fixed64<P62>("S64m"); fixed64<J62>("S64j"); fixed64<(ulng(1) << 63) - 25>("S64k"); fixed64<(ulng(1) << 63) + 29>("S64h"); fixed64<P64>("S64l");
    fixed64<Barrett64::MERSENNE61>("M61"); fixed64<GOLD>("S64gold"); fixed64<1000000000000000000ULL>("S64even"); fixed64<ulng(1) << 40>("S64pow2"); fixed64<65537>("S64u"); fixed64<10>("S64ten");
    // Runtime 32-bit words: the default, the top of the word, the worst correction rate, an even modulus, a power of two.
    runtime32("D32", 998244353); runtime32("D32b", 1000000007); runtime32("D32q", 4294967291U); runtime32("D32w", 4294902751U); runtime32("D32even", 156648748); runtime32("D32pow2", 1U << 30);
    // Runtime 64-bit words: below 2^32, general, both sides of 2^62 and 2^63, Mersenne61, Goldilocks, even moduli, powers of two.
    runtime64("D64s", 998244353); runtime64("D64b", 1000000007); runtime64("D64q", 4294967291); runtime64("D64g", 1000000000039ULL); runtime64("D64m", P62);
    runtime64("D64j", J62); runtime64("D64k", (ulng(1) << 63) - 25); runtime64("D64l", P64); runtime64("D64f", Barrett64::MERSENNE61); runtime64("D64gold", GOLD);
    runtime64("D64e", 1000000000000000000ULL); runtime64("D64x", 18446744073709551614ULL); runtime64("D64pow2", ulng(1) << 40); runtime64("D64pow2s", ulng(1) << 20);

    // Montgomery-form storage, odd moduli: below 2^32, general, both sides of 2^62 and 2^63, Mersenne61, Goldilocks; static, then runtime.
    mont64<998244353>("SM64s"); mont64<1000000000039ULL>("SM64g"); mont64<P62>("SM64m"); mont64<J62>("SM64j"); mont64<(ulng(1) << 63) - 25>("SM64k");
    mont64<(ulng(1) << 63) + 29>("SM64h"); mont64<P64>("SM64l"); mont64<Barrett64::MERSENNE61>("SM61"); mont64<GOLD>("SM64gold");
    for (auto [name, m] : {pair<const char *, ulng>{"DM64s", 998244353}, {"DM64g", 1000000000039ULL}, {"DM64m", P62}, {"DM64j", J62}, {"DM64k", (ulng(1) << 63) - 25},
                           {"DM64l", P64}, {"DM64f", Barrett64::MERSENNE61}, {"DM64gold", GOLD}}) {
        DynMontOr<0>::setMod(m); suite<DynMontOr<0>>(name, DynMontOr<0>::isPrime());}
    for (int s : {1, 2, 4, 8, 16, 32}) { DynMontOr<1>::setMod(primes(60, s)[0]); roots<DynMontOr<1>>("DM64-s" + std::to_string(s)); }

    // Square roots by the 2-adic order s of p - 1: static primes near 2^29 and 2^60, then runtime ones.
    roots<ModInt<536871029U>>("S32-s2"); roots<ModInt<536871001U>>("S32-s3"); roots<ModInt<536871089U>>("S32-s4"); roots<ModInt<536871233U>>("S32-s6");
    roots<ModInt<536887553U>>("S32-s8"); roots<ModInt<536896513U>>("S32-s10"); roots<ModInt<536924161U>>("S32-s12"); roots<ModInt<536952833U>>("S32-s14");
    roots<ModInt<537591809U>>("S32-s16"); roots<ModInt<581959681U>>("S32-s20"); roots<ModInt<595591169U>>("S32-s23"); roots<ModInt<1811939329U>>("S32-s26");
    roots<ModInt<998244353>>("S32-mint"); roots<ModInt<1000000007>>("S32-3mod4");
    roots<ModInt64<1152921504606847189ULL>>("S64-s2"); roots<ModInt64<1152921504606847601ULL>>("S64-s4"); roots<ModInt64<1152921504606876929ULL>>("S64-s8");
    roots<ModInt64<1152921504608747521ULL>>("S64-s16"); roots<ModInt64<1152921505194049537ULL>>("S64-s24"); roots<ModInt64<1152921680700506113ULL>>("S64-s32");
    roots<ModInt64<1152937997281263617ULL>>("S64-s40"); roots<ModInt64<998244353>>("S64-mint"); roots<ModInt64<GOLD>>("S64-gold"); roots<ModInt64<P64>>("S64-p64");
    for (int s : {1, 2, 3, 4, 6, 8, 10, 12, 14, 16, 17, 18, 19, 20, 21, 22, 23, 26}) { DynModInt<1>::setMod(uint(primes(29, s)[0])); roots<DynModInt<1>>("D32-s" + std::to_string(s)); }
    for (int s : {10, 12, 14, 16}) { DynModInt<1>::setMod(uint(primes(20, s)[0])); roots<DynModInt<1>>("D32b20-s" + std::to_string(s)); }
    DynModInt<1>::setMod(998244353); roots<DynModInt<1>>("D32-mint");
    for (int s : {1, 2, 4, 8, 16, 18, 20, 22, 24, 32, 40}) { DynModInt64<1>::setMod(primes(60, s)[0]); roots<DynModInt64<1>>("D64-s" + std::to_string(s)); }
    for (int s : {10, 12, 14, 16, 18, 20}) { DynModInt64<1>::setMod(primes(29, s)[0]); roots<DynModInt64<1>>("D64b30-s" + std::to_string(s)); }
    DynModInt64<1>::setMod(998244353); roots<DynModInt64<1>>("D64-mint");
    DynModInt64<1>::setMod(GOLD); roots<DynModInt64<1>>("D64-gold");
    // Bursts: b square roots after each change of the modulus, over 16 primes of one shape, whose exponents a branch predictor
    // learns, or (wide) over 4096, which it cannot.
    auto burstOn = [&]<typename T>(const string &type, const vector<ulng> &ps, int b, T, bool wide = false) {
        int n = int(ps.size()) * b; vector<ulng> xs = vector<ulng>(size_t(n)); ulng acc = 0;
        table.run(type, "burst-" + std::to_string(b) + (wide ? "-wide" : ""), double(n), [&] { for (int j = 0; j < n; ++j) { xs[j] = rng() % ps[j / b]; } }, [&] {
            ulng c = 0;
            for (int j = 0; j < n; ++j) {
                if (j % b == 0) { givenPrime<T>(ps[j / b]); }
                c = c * 31 + sqrt(T::raw(typename T::Word(xs[j]))).val();}
            acc = c;}, [&] { return acc; });};
    auto burst = [&]<typename T>(const string &type, int bits, int s, int b, T t, int pool = 16) { burstOn(type, primes(bits, s, size_t(pool), pool > 16), b, t, pool > 16); };
    for (int b : {1, 5, 9, 16, 17, 24, 33, 49, 64, 65, 97, 100, 129, 256, 1000, 4096}) { // orders whose first table has windows of 6, 7 and 8 bits
        burstOn("D32-s23", {377487361, 595591169, 880803841, 998244353}, b, DynModInt<2>()); burstOn("D32-s26", {469762049, 1811939329}, b, DynModInt<2>());
        burstOn("D32-s27", {2013265921, 2281701377}, b, DynModInt<2>()); burst("D64-s48", 60, 48, b, DynModInt64<2>()); burst("D64-s52", 60, 52, b, DynModInt64<2>(), 4);
        burstOn("D64-s57", {4179340454199820289ULL, 10232178353385766913ULL}, b, DynModInt64<2>()); burstOn("D32-s30", {3221225473u}, b, DynModInt<2>());}
    for (int b : {1, 5, 9, 16, 17, 24, 33, 49, 64, 65, 97, 100, 256, 1000, 4096}) {
        burst("D32-s20", 29, 20, b, DynModInt<2>()); burst("D32-s6", 29, 6, b, DynModInt<2>());
        burst("D32-s2", 29, 2, b, DynModInt<2>()); burst("D32-s1", 29, 1, b, DynModInt<2>());
        burst("D64-s32", 60, 32, b, DynModInt64<2>()); burst("D64-s12", 60, 12, b, DynModInt64<2>());
        burst("D64-s2", 60, 2, b, DynModInt64<2>()); burst("D64-s1", 60, 1, b, DynModInt64<2>());
        burst("D32-s12", 29, 12, b, DynModInt<2>()); burst("D32-s16", 29, 16, b, DynModInt<2>()); burst("D64-s16", 60, 16, b, DynModInt64<2>()); burst("D64-s40", 60, 40, b, DynModInt64<2>());}
    for (int b : {3, 4}) { burst("D32-s20", 29, 20, b, DynModInt<2>()); burst("D64-s40", 60, 40, b, DynModInt64<2>()); burst("D64-s48", 60, 48, b, DynModInt64<2>()); }
    for (int b : {129, 193, 257}) { for (int s : {6, 20}) { burst("D32-s" + std::to_string(s), 29, s, b, DynModInt<2>()); } for (int s : {12, 32}) { burst("D64-s" + std::to_string(s), 60, s, b, DynModInt64<2>()); } }
    for (int b : {1, 5, 9, 16, 17, 33, 64, 65, 100, 129, 200, 256, 400, 1000, 4096}) { burst("D32-s8", 29, 8, b, DynModInt<2>()); burst("D64-s23", 60, 23, b, DynModInt64<2>()); } // 256 keys a window from call 65
    for (int b : {129, 200, 400}) { // between the tables of 8 bits and of 9
        for (int s : {12, 16}) { burst("D32-s" + std::to_string(s), 29, s, b, DynModInt<2>()); }
        if (b != 129) { burstOn("D32-s23", {377487361, 595591169, 880803841, 998244353}, b, DynModInt<2>()); for (int s : {6, 20}) { burst("D32-s" + std::to_string(s), 29, s, b, DynModInt<2>()); } for (int s : {12, 32}) { burst("D64-s" + std::to_string(s), 60, s, b, DynModInt64<2>()); } }}
    for (int b : {513, 1025, 2049, 4097, 8192, 16384, 32768, 65537, 131072, 262144}) { // past each stage of the wider tables; four primes from 32768
        int pool = b < 32768 ? 16 : 4;
        for (int s : {12, 16, 20}) { burst("D32-s" + std::to_string(s), 29, s, b, DynModInt<2>(), pool); }
        for (int s : {12, 16, 32, 48}) { burst("D64-s" + std::to_string(s), 60, s, b, DynModInt64<2>(), pool); }}
    { // b large inverses after each change of the modulus, over four primes just above 2^bits: values two bits below the prime, from a linear congruence
        ulng acc = 0;
        auto bursts = [&]<typename T>(const string &type, const string &name, int bits, std::initializer_list<int> counts, T) {
            vector<ulng> ps = primes(bits, 1, 4, false);
            for (int b : counts) {
                table.run(type, name + "-" + std::to_string(b), 4.0 * b, [] {}, [&] {
                    ulng c = 0, x = 88172645463325252ULL;
                    for (ulng p : ps) {
                        givenPrime<T>(p);
                        for (int j = 0; j < b; ++j) { x = x * 6364136223846793005ULL + 1442695040888963407ULL; c = c * 31 + inv(T::raw(typename T::Word((x >> (66 - bits)) | (1u << (bits - 2))))).val(); }}
                    acc = c;}, [&] { return acc; });}};
        bursts("D32", "invburst", 30, {30000, 50000, 65536, 100000, 131072, 200000, 262144, 400000, 524288, 1048576, 4194304}, DynModInt<2>());
        bursts("D32", "invburst22", 22, {8192, 16384, 32768, 65536, 131072, 262144, 1048576, 4194304}, DynModInt<2>());
        bursts("D32", "invburst32", 31, {100000, 262144, 524288, 1048576, 2097152, 4194304}, DynModInt<2>());
        bursts("D32", "invburst20", 20, {8192, 32768, 131072, 524288, 4194304}, DynModInt<2>()); bursts("D32", "invburst21", 21, {8192, 32768, 131072, 524288, 4194304}, DynModInt<2>());
        for (int bits : {20, 21}) { bursts("D32", "invlong" + std::to_string(bits), bits, {262144, 1048576, 4194304, 16777216}, DynModInt<2>()); }
        for (int bits : {22, 23}) { bursts("D32", "invlong" + std::to_string(bits), bits, {262144, 1048576, 4194304}, DynModInt<2>()); }
        auto wide = [&]<typename T>(const string &type, T t) { // the 64-bit types: their builds cost more a word
            bursts(type, "invburst", 30, {30000, 65536, 100000, 200000, 400000, 1048576, 4194304}, t); bursts(type, "invburst32", 31, {262144, 1048576}, t);
            bursts(type, "invburst22", 22, {8192, 65536, 1048576}, t); bursts(type, "invlong20", 20, {1048576, 4194304}, t);
            bursts(type, "invburst20", 20, {32768, 131072, 262144, 524288}, t); bursts(type, "invburst21", 21, {131072, 524288}, t);};
        wide("D64", DynModInt64<2>()); wide("DM64", DynMontOr<2>());}
    for (int b : {1, 2, 4}) {
        for (int s : {1, 2, 6}) { burst("D32-s" + std::to_string(s), 29, s, b, DynModInt<2>(), 4096); }
        for (int s : {1, 2, 12, 32}) { burst("D64-s" + std::to_string(s), 60, s, b, DynModInt64<2>(), 4096); }}

    { // batchSqrt: random primes by bits, short inputs, primes p = q 2^s + 1 by s, one prime throughout (also with values 0 and 1), small and Fermat primes
        auto roots = [&](const auto &a, const auto &p) {
            if constexpr (requires { batchSqrt(a, p); }) { return batchSqrt(a, p); }
            else {
                vector<uint> r(a.size());
                for (size_t i = 0; i < a.size(); ++i) {
                    if (DynModInt<4>::mod() != p[i]) { DynModInt<4>::setMod(p[i], 1); }
                    DynModInt<4> x; r[i] = a[i] < 2 ? a[i] : trySqrt(DynModInt<4>::raw(a[i]), x) ? x.val() : ~uint(0);}
                return r;}};
        auto any = [&](int bits) { for (;;) { ulng c = (rng() >> (64 - bits)) | 1 | ulng(1) << (bits - 1); if (modint_detail::isPrime(c)) { return c; } } };
        // A row's primes come from a generator seeded by its name, so that they, and its checksum, are the same under every filter.
        auto fresh = [&](const string &name) { bool on = table.wanted("batch " + name); if (on) { rng.seed(std::hash<string>{}(name)); } return on; };
        auto batch = [&](const string &name, int n, auto gen, int zeros = 0) { // zeros: one value in so many is 0 or 1
            if (!fresh(name)) { return; }
            vector<uint> a(n), p(n), r; ulng acc = 0; int reps = std::max(1, 8192 / n);
            for (int i = 0; i < n; ++i) { p[i] = uint(gen(i)); }
            table.run("batch", name, double(n) * reps, [&] { for (int i = 0; i < n; ++i) { a[i] = zeros && i % zeros == 0 ? uint(i / zeros % 2) : uint(rng() % p[i]); } },
                      [&] { ulng c = 0; for (int k = 0; k < reps; ++k) { r = roots(a, p); c = c * 31 + r[k % n]; } acc = c; }, [&] { ulng c = acc; for (uint v : r) { c = c * 31 + v; } return c; });};
        batch("bsqrt-any30", 4096, [&](int) { return any(30); }); batch("bsqrt-any32", 4096, [&](int) { return any(32); }); batch("bsqrt-any20", 4096, [&](int) { return any(20); });
        for (int n : {1, 4, 5, 6, 7, 8, 9, 10, 12, 16, 17, 18, 19, 20, 22, 24, 32, 40, 48, 64, 100, 128, 256, 1024}) { batch("bsqrt-any30-n" + std::to_string(n), n, [&](int) { return any(30); }); }
        for (auto [s, pool] : {pair{1, 4096}, {2, 4096}, {3, 4096}, {4, 4096}, {5, 4096}, {6, 4096}, {7, 4096}, {8, 4096}, {9, 4096}, {10, 4096}, {11, 2048}, {12, 2048}, {13, 1024}, {14, 1024}, {16, 512}, {18, 128}, {20, 64}, {23, 16}}) {
            vector<ulng> ps = primes(29, s, size_t(pool)); batch("bsqrt-s" + std::to_string(s), 4096, [&](int i) { return ps[size_t(i) * 2654435761u % ps.size()]; });}
        batch("bsqrt-same-mint", 4096, [&](int) { return 998244353; }); batch("bsqrt-same-3mod4", 4096, [&](int) { return 1000000007; });
        batch("bsqrt-same-mint-zeros", 4096, [&](int) { return 998244353; }, 64); batch("bsqrt-same-3mod4-zeros", 4096, [&](int) { return 1000000007; }, 64);
        batch("bsqrt-same-mint-65536", 65536, [&](int) { return 998244353; }); batch("bsqrt-same-mint-1048576", 1048576, [&](int) { return 998244353; });
        for (int s : {1, 3, 8}) { vector<ulng> ps = primes(31, s, 4096); batch("bsqrt-wide-s" + std::to_string(s), 4096, [&](int i) { return ps[size_t(i) * 2654435761u % ps.size()]; }); }
        { vector<ulng> ps; for (int s = 3; s <= 23; ++s) { for (ulng q : primes(29, s, 8)) { ps.push_back(q); } }
          for (int n : {4096, 64, 16, 8}) { batch(n == 4096 ? string("bsqrt-smix") : "bsqrt-smix-n" + std::to_string(n), n, [&](int i) { return ps[size_t(i) * 2654435761u % ps.size()]; }); } }
        batch("bsqrt-small17", 4096, [&](int) { return any(2 + int(rng() % 16)); });
        for (int bits : {7, 8, 12, 16}) { batch("bsqrt-any" + std::to_string(bits), 4096, [&](int) { return any(bits); }); }
        batch("bsqrt-fermat", 4096, [&](int) { return 65537; });
        for (int n : {8, 16, 64}) { batch("bsqrt-any32-n" + std::to_string(n), n, [&](int) { return any(32); }); }
        // Averages over many random batches of one length (8192 queries in all): a single batch costs what its largest 2-part does, so thresholds are set on these.
        auto many = [&](const string &name, int n, auto gen) {
            if (!fresh(name)) { return; }
            int count = std::max(1, 8192 / n); vector<vector<uint>> as = vector<vector<uint>>(size_t(count), vector<uint>(size_t(n))), ps = as; vector<uint> r; ulng acc = 0;
            for (auto &q : ps) { for (int i = 0; i < n; ++i) { q[size_t(i)] = uint(gen(i)); } }
            table.run("batch", name, double(n) * count, [&] { for (int k = 0; k < count; ++k) { for (int i = 0; i < n; ++i) { as[size_t(k)][size_t(i)] = uint(rng() % ps[size_t(k)][size_t(i)]); } } },
                      [&] { ulng c = 0; for (int k = 0; k < count; ++k) { r = roots(as[size_t(k)], ps[size_t(k)]); c = c * 31 + r[size_t(k % n)]; } acc = c; }, [&] { ulng c = acc; for (uint v : r) { c = c * 31 + v; } return c; });};
        for (int n = 1; n <= 40; ++n) { many("bsqrt-avg30-n" + std::to_string(n), n, [&](int) { return any(30); }); }
        for (int n : {48, 56, 64, 80, 100, 128, 256, 1024}) { many("bsqrt-avg30-n" + std::to_string(n), n, [&](int) { return any(30); }); }
        for (int n : {4, 5, 6, 7, 8, 9, 10, 12, 14, 16, 18, 20, 22, 24, 28, 32, 40, 48, 64, 100, 256}) { many("bsqrt-avgmix-n" + std::to_string(n), n, [&](int) { return any(18 + int(rng() % 15)); }); }
        for (int n : {4, 6, 8, 12, 16, 24, 32, 64, 256}) { many("bsqrt-avgsm-n" + std::to_string(n), n, [&](int) { return any(7 + int(rng() % 10)); }); }
        for (int n : {4, 8, 12, 16, 24, 32, 64}) { ulng q = 0; many("bsqrt-avgone-n" + std::to_string(n), n, [&](int i) { if (!i) { q = any(30); } return q; }); } // one prime a batch
        for (int m : {0, 1, 3, 5}) { // m in 32 of the primes are 1 mod 8 (a random prime: 8 in 32)
            for (int n : {256, 1024}) {
                many("bsqrt-avgts" + std::to_string(m) + "-n" + std::to_string(n), n, [&](int) { bool ts = int(rng() % 32) < m; for (;;) { ulng q = any(30); if ((q % 8 == 1) == ts) { return q; } } });}}
        // Primes 1 (mod 8): each query its own; one prime a batch and another in the next, random ones of 30 bits and by s; one in a run between two queries of other primes.
        auto one8 = [&] { for (;;) { ulng q = any(30); if (q % 8 == 1) { return q; } } };
        for (int n : {8, 16, 64, 256, 1024}) { many("bsqrt-avgts32-n" + std::to_string(n), n, [&](int) { return one8(); }); }
        for (int n : {2, 4, 8, 12, 16, 24, 32, 64, 128, 256, 1024, 4096}) { ulng q = 0; many("bsqrt-avgone8-n" + std::to_string(n), n, [&](int i) { if (!i) { q = one8(); } return q; }); }
        for (int s : {6, 8, 12, 16, 20, 23}) {
            vector<ulng> ps = primes(29, s, 16); size_t at = 0; ulng q = 0; // each row starts at the first of the 16 primes
            for (int n : {4, 6, 8, 16, 32, 48, 64, 100, 128, 192, 256, 384, 512, 1024, 2048, 4096}) { at = 0; many("bsqrt-avgone-s" + std::to_string(s) + "-n" + std::to_string(n), n, [&](int i) { if (!i) { q = ps[at++ % ps.size()]; } return q; }); }
            for (int n : {6, 8, 12, 15}) { at = 0; many("bsqrt-avgin-s" + std::to_string(s) + "-n" + std::to_string(n), n, [&](int i) { if (!i) { q = ps[at++ % ps.size()]; } return i && i < n - 1 ? q : any(30); }); }}
        for (int k : {2, 4, 8, 16, 64}) { // k primes 1 (mod 8) a batch: mixed, in k runs, and each query one of them or any prime
            for (int n : {16, 32, 64, 128, 256, 1024, 4096}) {
                if (n < k) { continue; }
                vector<ulng> ps;
                auto draw = [&] { ps.clear(); while (int(ps.size()) < k) { ps.push_back(one8()); } };
                many("bsqrt-avgpool" + std::to_string(k) + "-n" + std::to_string(n), n, [&](int i) { if (!i) { draw(); } return ps[rng() % ps.size()]; });
                many("bsqrt-avgruns" + std::to_string(k) + "-n" + std::to_string(n), n, [&](int i) { if (!i) { draw(); } return ps[size_t(i) * size_t(k) / size_t(n)]; });
                many("bsqrt-avghalf" + std::to_string(k) + "-n" + std::to_string(n), n, [&](int i) { if (!i) { draw(); } return rng() % 2 ? ps[rng() % ps.size()] : any(30); });}}}

    // Primality by input class, and the per-query costs of a judge problem: one setMod, or one setMod and one square root.
    vector<ulng> p30, p61, p64, q(N); ulng count = 0;
    rng.seed(12345);
    while (int(p30.size()) < N) { ulng x = (rng() >> 34) | 1 | (ulng(1) << 29); if (modint_detail::isPrime(x)) { p30.push_back(x); } }
    while (int(p61.size()) < N) { ulng x = (rng() >> 3) | 1 | (ulng(1) << 60); if (modint_detail::isPrime(x)) { p61.push_back(x); } }
    while (int(p64.size()) < N) { ulng x = rng() | 1 | (ulng(1) << 63); if (modint_detail::isPrime(x)) { p64.push_back(x); } }
    auto prime = [&](const string &name, auto g, const vector<ulng> &v) { table.run("prime", name, N, g, [&] { count = kPrime(v.data(), N); }, [&] { return count; }); };
    prime("p30", [] {}, p30); prime("p61", [] {}, p61); prime("p64", [] {}, p64);
    vector<ulng> p16; // primes between 2^10 and 2^16, where the hashed base can exceed the modulus
    for (ulng x = 1025; int(p16.size()) < N; x = x + 2 > 65535 ? 1025 : x + 2) { if (modint_detail::isPrime(x)) { p16.push_back(x); } }
    std::shuffle(p16.begin(), p16.end(), rng); prime("p16", [] {}, p16);
    prime("998244353", [&] { for (ulng &x : q) { x = 998244353; } }, q);
    prime("odd30", [&] { for (ulng &x : q) { x = (rng() >> 34) | 1; } }, q);
    prime("odd64", [&] { for (ulng &x : q) { x = rng() | 1; } }, q);
    prime("semi64", [&] { for (ulng &x : q) { x = p30[rng() % N] * (p30[rng() % N] + 2 * (rng() % 64)) | 1; } }, q);
    prime("any30", [&] { for (ulng &x : q) { x = rng() >> 34; } }, q); prime("any64", [&] { for (ulng &x : q) { x = rng(); } }, q);
    // The same with the first-level cache evicted before each call: the cost of the test's tables when the caller's data fills the cache.
    auto cold = [&](const string &name, auto g, const vector<ulng> &v) {
        table.net("prime", name, N, g, [&] { count = kPrimeEvict(v.data(), N); }, [&] { count = kSumEvict(v.data(), N); }, [&] { return count; });};
    cold("p30-evict", [] {}, p30); cold("p61-evict", [] {}, p61); cold("any64-evict", [&] { for (ulng &x : q) { x = rng(); } }, q);
    auto query = [&](const string &name, auto f) { table.run("query", name, N, [] {}, [&] { ulng c = 0; for (int i = 0; i < N; ++i) { c += f(i); } count = c; }, [&] { return count; }); };
    query("setmod-p30", [&](int i) { DynModInt<3>::setMod(uint(p30[i])); return ulng(DynModInt<3>::is_prime); });
    query("setmod-p30-64", [&](int i) { DynModInt64<3>::setMod(p30[i]); return ulng(DynModInt64<3>::is_prime); });
    query("setmod-p30-given", [&](int i) { DynModInt<3>::setMod(uint(p30[i]), 0); return ulng(DynModInt<3>::mod()); });
    query("setmod-p30-given64", [&](int i) { DynModInt64<3>::setMod(p30[i], 0); return DynModInt64<3>::mod(); });
    query("setmod-p61", [&](int i) { DynModInt64<3>::setMod(p61[i]); return ulng(DynModInt64<3>::is_prime); });
    query("setmod-p61-given", [&](int i) { DynModInt64<3>::setMod(p61[i], 0); return DynModInt64<3>::mod(); });
    query("setmod-pow2-given", [&](int i) { DynModInt<3>::setMod(uint(1) << (i % 31 + 1), 0); return ulng(DynModInt<3>::mod()); });
    query("setmod-pow2-given64", [&](int i) { DynModInt64<3>::setMod(ulng(1) << (i % 63 + 1), 0); return DynModInt64<3>::mod(); });
    query("setmod-m61-given", [&](int i) { DynModInt64<3>::setMod(Barrett64::MERSENNE61, 0); return DynModInt64<3>::mod() + i; });
    // One inverse of a small value after each setMod: a dynamic type's table of small inverses at its worst, refilled for every modulus.
    query("setmod-inv-tiny", [&](int i) { DynModInt<3>::setMod(uint(p30[i]), 0); return ulng(inv(DynModInt<3>::raw(uint(2 + i % 13))).val()); });
    query("setmod-inv-tiny64", [&](int i) { DynModInt64<3>::setMod(p61[i], 0); return inv(DynModInt64<3>::raw(ulng(2 + i % 13))).val(); });
    query("setmod-inv-b11", [&](int i) { DynModInt<3>::setMod(uint(p30[i]), 0); return ulng(inv(DynModInt<3>::raw(uint(257 + i % 1789))).val()); });
    query("setmod-inv-b1164", [&](int i) { DynModInt64<3>::setMod(p61[i], 0); return inv(DynModInt64<3>::raw(ulng(257 + i % 1789))).val(); });
    query("setmod-inv-b6", [&](int i) { DynModInt<3>::setMod(uint(p30[i]), 0); return ulng(inv(DynModInt<3>::raw(uint(16 + i % 47))).val()); });
    query("setmod-inv-b664", [&](int i) { DynModInt64<3>::setMod(p61[i], 0); return inv(DynModInt64<3>::raw(ulng(16 + i % 47))).val(); });
    query("setmod-inv-b7", [&](int i) { DynModInt<3>::setMod(uint(p30[i]), 0); return ulng(inv(DynModInt<3>::raw(uint(64 + i % 61))).val()); });
    query("setmod-inv-b764", [&](int i) { DynModInt64<3>::setMod(p61[i], 0); return inv(DynModInt64<3>::raw(ulng(64 + i % 61))).val(); });
    query("setmod-inv-b8", [&](int i) { DynModInt<3>::setMod(uint(p30[i]), 0); return ulng(inv(DynModInt<3>::raw(uint(128 + i % 127))).val()); });
    query("setmod-inv-b864", [&](int i) { DynModInt64<3>::setMod(p61[i], 0); return inv(DynModInt64<3>::raw(ulng(128 + i % 127))).val(); });
    query("setmod-inv-b9", [&](int i) { DynModInt<3>::setMod(uint(p30[i]), 0); return ulng(inv(DynModInt<3>::raw(uint(256 + i % 251))).val()); });
    query("setmod-inv-b964", [&](int i) { DynModInt64<3>::setMod(p61[i], 0); return inv(DynModInt64<3>::raw(ulng(256 + i % 251))).val(); });
    query("setmod-inv-b10", [&](int i) { DynModInt<3>::setMod(uint(p30[i]), 0); return ulng(inv(DynModInt<3>::raw(uint(512 + i % 509))).val()); });
    query("setmod-inv-b1064", [&](int i) { DynModInt64<3>::setMod(p61[i], 0); return inv(DynModInt64<3>::raw(ulng(512 + i % 509))).val(); });
    query("setmod-inv-large", [&](int i) { DynModInt<3>::setMod(uint(p30[i]), 0); return ulng(inv(DynModInt<3>::raw(uint(p30[i] / 3 + i))).val()); });
    query("setmod-inv-large64", [&](int i) { DynModInt64<3>::setMod(p61[i], 0); return inv(DynModInt64<3>::raw(p61[i] / 3 + i)).val(); });
    query("setmod-mul64", [&](int i) { DynModInt64<3>::setMod(p61[i], 0); return (DynModInt64<3>::raw(p61[i] / 3 + i) * DynModInt64<3>::raw(p61[i] / 5 + i)).val(); });
    query("setmod-pow64", [&](int i) { DynModInt64<3>::setMod(p61[i], 0); return pow(DynModInt64<3>::raw(p61[i] / 3 + i), p61[i] - 2).val(); });
    query("setmod-pow64-small", [&](int i) { DynModInt64<3>::setMod(p61[i], 0); return pow(DynModInt64<3>::raw(p61[i] / 3 + i), 3 + i % 2).val(); });
    query("setmod-sqrt64", [&](int i) { DynModInt64<3>::setMod(p61[i], 1); DynModInt64<3> r; return ulng(trySqrt(DynModInt64<3>::raw(p61[i] / 3 + i), r)) + r.val(); });
    query("setmod-mulM", [&](int i) { DynMontOr<3>::setMod(p61[i], 0); return ulng((DynMontOr<3>::raw(p61[i] / 3 + i) * DynMontOr<3>::raw(p61[i] / 5 + i)).val()); });
    query("setmod-inv-b14", [&](int i) { DynModInt<3>::setMod(uint(p30[i]), 0); return ulng(inv(DynModInt<3>::raw(uint(2048 + i * 7 % 14336))).val()); });
    query("setmod-inv-b1464", [&](int i) { DynModInt64<3>::setMod(p61[i], 0); return inv(DynModInt64<3>::raw(ulng(2048 + i * 7 % 14336))).val(); });
    // The same on the Montgomery-form type, whose setMod also builds the form's constants.
    query("setmod-inv-tinyM", [&](int i) { DynMontOr<3>::setMod(p61[i], 0); return ulng(inv(DynMontOr<3>::raw(ulng(2 + i % 13))).val()); });
    query("setmod-inv-b6M", [&](int i) { DynMontOr<3>::setMod(p61[i], 0); return ulng(inv(DynMontOr<3>::raw(ulng(16 + i % 47))).val()); });
    query("setmod-inv-b9M", [&](int i) { DynMontOr<3>::setMod(p61[i], 0); return ulng(inv(DynMontOr<3>::raw(ulng(256 + i % 251))).val()); });
    query("setmod-inv-b10M", [&](int i) { DynMontOr<3>::setMod(p61[i], 0); return ulng(inv(DynMontOr<3>::raw(ulng(512 + i % 509))).val()); });
    query("setmod-inv-b11M", [&](int i) { DynMontOr<3>::setMod(p61[i], 0); return ulng(inv(DynMontOr<3>::raw(ulng(257 + i % 1789))).val()); });
    query("setmod-inv-b14M", [&](int i) { DynMontOr<3>::setMod(p61[i], 0); return ulng(inv(DynMontOr<3>::raw(ulng(2048 + i * 7 % 14336))).val()); });
    vector<uint> y(N);
    table.run("query", "sqrtmod-p30", N, [&] { for (int i = 0; i < N; ++i) { y[i] = uint(rng() % p30[i]); } }, [&] {
        ulng c = 0;
        for (int i = 0; i < N; ++i) { DynModInt<3>::setMod(uint(p30[i])); c = c * 31 + sqrt(DynModInt<3>::raw(y[i])).val(); }
        count = c;}, [&] { return count; });
    table.run("query", "sqrtmod-p30-given", N, [&] { for (int i = 0; i < N; ++i) { y[i] = uint(rng() % p30[i]); } }, [&] {
        ulng c = 0;
        for (int i = 0; i < N; ++i) { givenPrime<DynModInt<3>>(p30[i]); c = c * 31 + sqrt(DynModInt<3>::raw(y[i])).val(); }
        count = c;}, [&] { return count; });
    return 0;}
