#include "../../01-Core/03-barrett.hpp"

int checks = 0;
ulng seed;
string mode;

string hex128(ulll x) {
    std::ostringstream out; out << "0x" << std::hex << ulng(x >> 64)
        << std::setw(16) << std::setfill('0') << ulng(x); return out.str();}
void check(ulll got, ulll expected, string_view op, ulll m = 0, ulll a = 0, ulll b = 0) {
    ++checks; if (got == expected) { return; }
    cerr << "FAIL seed=" << seed << " mode=" << mode << " operation=" << op
         << " mod=" << hex128(m) << " a=" << hex128(a) << " b=" << hex128(b)
         << " expected=" << hex128(expected) << " actual=" << hex128(got)
         << "\nsmallest known reproducer: first failing input in deterministic ordered corpus\n";
    std::exit(1);}
void passed(string_view name) { cout << "PASS " << name << " checks=" << checks << '\n'; }

ulng refPow(ulng a, ulng e, ulng m) {
    ulng r = 1 % m;
    for (int i = 63; i >= 0; --i) {
        r = ulng(ulll(r) * r % m);
        if ((e >> i) & 1) { r = ulng(ulll(r) * a % m); }}
    return r;}
// Bitwise restoring division: floor(x / m) independent of the reciprocal formulas.
template<typename Wide, typename Word> Wide refQuotient(Wide x, Word m) {
    Wide q = 0, r = 0;
    for (int i = 2 * std::numeric_limits<Word>::digits - 1; i >= 0; --i) {
        r = (r << 1) | ((x >> i) & 1);
        if (r >= m) { r -= m; q |= Wide(1) << i; }}
    return q;}

template<typename Reducer, typename Word, typename Wide>
void features(std::mt19937_64 &rng) {
    constexpr int W = std::numeric_limits<Word>::digits;
    constexpr Word MAX = std::numeric_limits<Word>::max();
    constexpr Wide TOP = ~Wide(0);
    Reducer unit;
    check(unit.mod, 1, "default-modulus"); check(unit.reduce(TOP), 0, "default-reduce", 1, TOP);
    check(unit.pow(0, 0), 0, "default-pow", 1); check(unit.divMod(TOP).first, TOP, "default-quotient", 1, TOP);
    vector<Word> mods = {1, 2, 3, 4, 5, 7, 10, 127, 255, 257, 65521, 65535,
                         65537, Word(998244353), Word(1000000007), MAX, Word(MAX - 1), Word(MAX - 2)};
    for (int i = 1; i < W; ++i) {
        Word p = Word(1) << i; mods.push_back(p);
        mods.push_back(p - 1); mods.push_back(p + 1);}
    for (int i = 0; i < (mode == "quick" ? 20 : 200); ++i) {
        Word m = Word(rng()); if (m) { mods.push_back(m); }}
    sort(mods.begin(), mods.end()); mods.erase(unique(mods.begin(), mods.end()), mods.end());
    for (Word m : mods) {
        Reducer red(m), copy = red, moved = std::move(copy);
        bool mask = (m & (m - 1)) == 0, special = mask || (W == 64 && Wide(m) == (Wide(1) << 61) - 1);
        check(red.mod, m, "field-mod", m); check(red.mask, mask, "field-mask", m);
        check(red.mu, special ? Wide(0) : refQuotient(TOP, m), "field-mu", m);
        vector<Wide> values = {0, 1, Wide(m - 1), Wide(m), Wide(m) + 1, 2 * Wide(m) - 1,
                              Wide(MAX), Wide(MAX) + 1, Wide(MAX) * MAX, TOP, TOP - 1,
                              Wide(m) * MAX, Wide(m) * MAX - 1};
        for (int i = 0; i < (mode == "quick" ? 6 : 40); ++i) {
            values.push_back((Wide(Word(rng())) << W) | Word(rng()));}
        for (Wide x : values) {
            check(red.reduce(x), x % m, "wide-reduce", m, x);
            check(moved.reduce(x), x % m, "copy-move", m, x);
            auto [q, r] = red.divMod(x);
            check(q, x / m, "divmod-quotient", m, x); check(r, x % m, "divmod-remainder", m, x);}
        vector<Word> words = {0, 1, Word(m - 1), m, Word(m + 1), Word(MAX / 2), MAX};
        for (Word a : words) { for (Word b : words) {
            check(red.mul(a, b), Wide(a) * b % m, "mul-boundary", m, a, b);
            typename Reducer::Multiplier fixed(red, b), copied = fixed, moved_fixed = std::move(copied);
            check(fixed.mod, m, "fixed-field-mod", m, a, b); check(fixed.mask, mask, "fixed-field-mask", m, a, b);
            check(fixed.value, b % m, "fixed-field-value", m, a, b);
            check(fixed.mu, mask ? Wide(0) : refQuotient(Wide(b % m) << W, m), "fixed-field-mu", m, a, b);
            check(fixed.mul(a), Wide(a) * b % m, "fixed-mul-boundary", m, a, b);
            check(moved_fixed.mul(a), Wide(a) * b % m, "fixed-copy-move", m, a, b);}}
        for (ulng e : {ulng(0), ulng(1), ulng(2), ulng(63), ulng(64), ulng(65), ~ulng(0)}) {
            for (Word a : {Word(0), Word(1), Word(m - 1), MAX}) {
                check(red.pow(a, e), refPow(a, e, m), "pow", m, a, e);}}
        typename Reducer::Multiplier detached(Reducer(m), MAX);
        check(detached.mul(MAX), Wide(MAX) * MAX % m, "fixed-detached-lifetime", m, MAX, MAX);}
    passed(W == 32 ? "32-bit modulus/dividend boundaries, fields, divmod, pow, copy/move, fixed" :
                      "64-bit modulus/dividend boundaries, fields, divmod, pow, copy/move, fixed");
    int count = mode == "quick" ? 2000 : mode == "full" ? 60000 : 600000;
    for (int i = 0; i < count; ++i) {
        Word m = Word(rng()); if (!m) { m = 1; }
        Reducer red(m);
        Word a = Word(rng()), b = Word(rng()); Wide x = (Wide(a) << W) | b;
        check(red.reduce(x), x % m, "random-wide-reduce", m, x);
        check(red.divMod(x).first, x / m, "random-quotient", m, x);
        check(red.mul(a, b), Wide(a) * b % m, "random-mul", m, a, b);
        check(typename Reducer::Multiplier(red, b).mul(a), Wide(a) * b % m, "random-fixed", m, a, b);
        if (i % 101 == 0) {
            ulng e = rng(); check(red.pow(a, e), refPow(a, e, m), "random-pow", m, a, e);}}
    passed(W == 32 ? "32-bit seeded random" : "64-bit seeded random");
    int max_mod = mode == "quick" ? 32 : mode == "full" ? 128 : 256;
    int max_x = mode == "quick" ? 512 : mode == "full" ? 16384 : 65536;
    for (int m = 1; m <= max_mod; ++m) {
        Reducer red{Word(m)};
        for (int x = 0; x < max_x; ++x) {
            check(red.reduce(Wide(x)), x % m, "exhaustive-small", m, x);
            check(red.divMod(Wide(x)).first, x / m, "exhaustive-small-quotient", m, x);}
        for (int b = 0; b < max_mod; ++b) {
            typename Reducer::Multiplier fixed(red, Word(b));
            for (int a = 0; a < max_mod; ++a) {
                check(fixed.mul(Word(a)), a * b % m, "exhaustive-small-fixed", m, a, b);}}}
    passed(W == 32 ? "32-bit exhaustive small dividends, quotients and fixed factors" :
                      "64-bit exhaustive small dividends, quotients and fixed factors");}

template<typename Reducer, typename Word, typename Wide>
void batches(std::mt19937_64 &rng) {
    constexpr int W = std::numeric_limits<Word>::digits;
    constexpr Word MAX = std::numeric_limits<Word>::max();
    vector<Word> mods = {1, 2, 3, 5, 17, 65537, Word(998244353), Word(1000000007), Word(2147483647),
                         Word(Word(1) << (W - 1)), Word((Word(1) << (W - 1)) + 1), Word((Word(3) << (W - 2)) + 1),
                         MAX - 4, MAX - 1, MAX};
    if constexpr (W == 64) { mods.push_back(Barrett64::MERSENNE61); }
    vector<int> sizes; for (int i = 0; i <= 65; ++i) { sizes.push_back(i); }
    for (int n : {127, 128, 129, 255, 256, 257, 4095, 4096, 4097}) { sizes.push_back(n); }
    for (Word m : mods) {
        Reducer red(m); red.mul(nullptr, nullptr, nullptr, 0);
        // Factors MAX, m-1 and a random word: MAX alone is 0 or 1 modulo most listed moduli.
        vector<Word> factors = {MAX, Word(m - 1), Word(rng())};
        for (Word f : factors) { typename Reducer::Multiplier(red, f).mul(nullptr, nullptr, 0); }
        for (int n : sizes) { for (int offset = 0; offset < (mode == "quick" ? 2 : 8); ++offset) {
            vector<Word> a(n + 20, MAX), b(n + 20, MAX), out(n + 20, MAX), expected(n);
            for (int i = 0; i < n; ++i) {
                a[offset + i] = Word(rng()); b[offset + i] = Word(rng());
                expected[i] = Word(Wide(a[offset + i]) * b[offset + i] % m);}
            red.mul(a.data() + offset, b.data() + offset, out.data() + offset, n);
            for (int i = 0; i < n; ++i) {
                check(out[offset + i], expected[i], "batch", m, a[offset + i], b[offset + i]);}
            for (int i = 0; i < offset; ++i) { check(out[i], MAX, "batch-leading-guard", m, n, offset); }
            for (int i = offset + n; i < int(out.size()); ++i) { check(out[i], MAX, "batch-trailing-guard", m, n, offset); }
            auto left = a, right = b, both = a;
            red.mul(left.data() + offset, b.data() + offset, left.data() + offset, n);
            red.mul(a.data() + offset, right.data() + offset, right.data() + offset, n);
            red.mul(both.data() + offset, both.data() + offset, both.data() + offset, n);
            for (int i = 0; i < n; ++i) {
                Word x = a[offset + i];
                check(left[offset + i], expected[i], "batch-alias-left", m, x, b[offset + i]);
                check(right[offset + i], expected[i], "batch-alias-right", m, x, b[offset + i]);
                check(both[offset + i], Wide(x) * x % m, "batch-alias-all", m, x, x);}
            for (Word f : factors) {
                typename Reducer::Multiplier fixed(red, f), detached(Reducer(m), f);
                vector<Word> fixed_out(n + 20, MAX), fixed_inplace = a;
                fixed.mul(a.data() + offset, fixed_out.data() + offset, n);
                detached.mul(fixed_inplace.data() + offset, fixed_inplace.data() + offset, n);
                for (int i = 0; i < n; ++i) {
                    Word x = a[offset + i];
                    check(fixed_out[offset + i], Wide(x) * f % m, "fixed-batch", m, x, f);
                    check(fixed_inplace[offset + i], Wide(x) * f % m, "fixed-batch-alias", m, x, f);}
                for (int i = 0; i < offset; ++i) { check(fixed_out[i], MAX, "fixed-batch-leading-guard", m, n, offset); }
                for (int i = offset + n; i < int(fixed_out.size()); ++i) { check(fixed_out[i], MAX, "fixed-batch-trailing-guard", m, n, offset); }}}}}
    passed(W == 32 ? "32-bit batches: size/unaligned/alias/guards/fixed factors MAX, m-1, random" :
                      "64-bit batches: size/unaligned/alias/guards/fixed factors MAX, m-1, random");}

void highProducts(std::mt19937_64 &rng) {
    vector<ulll> boundary = {0, 1, (ulll(1) << 64) - 1, ulll(1) << 64,
                             (ulll(1) << 64) + 1, ~ulll(0), ~ulll(0) - 1,
                             ulll(1) << 127, (ulll(1) << 127) - 1};
    auto test = [] (ulll a, ulll b) {
        ulll hi = 0, lo = 0;
        for (int i = 127; i >= 0; --i) {
            hi = (hi << 1) | (lo >> 127); lo <<= 1;
            if ((b >> i) & 1) { ulll old = lo; lo += a; hi += lo < old; }}
        check(Barrett64::highProduct(a, b), hi, "high128-product", 0, a, b);};
    for (ulll a : boundary) { for (ulll b : boundary) { test(a, b); }}
    for (int i = 0; i < (mode == "quick" ? 200 : mode == "full" ? 10000 : 100000); ++i) {
        test((ulll(rng()) << 64) | rng(), (ulll(rng()) << 64) | rng());}
    passed("exact high128 carries vs bitwise 256-bit product");}

// fold61 against native 128-bit %: congruence for every input, the single-fold bound below 2^122 - 2^61 and the general bound.
void folds(std::mt19937_64 &rng) {
    constexpr ulng M = Barrett64::MERSENNE61;
    constexpr ulll SINGLE = (ulll(1) << 122) - (ulll(1) << 61), WIDE = (ulll(1) << 67) + (ulll(1) << 61);
    static_assert(Barrett64::fold61(0) == 0 && Barrett64::fold61(M) == M && Barrett64::fold61(ulll(1) << 61) == 1);
    static_assert(Barrett64::fold61(SINGLE - 1) == 2 * ulll(M) - 1 && Barrett64::fold61(~ulll(0)) == WIDE - 2);
    vector<ulll> values = {0, 1, M - 1, M, M + 1, ulll(1) << 61, (ulll(1) << 61) + 1, ulll(M - 1) * (M - 1), ulll(M) * M,
                           ulll(M) << 61, (ulll(M) << 61) | M, SINGLE - 1, SINGLE, ulll(1) << 122, ulll(1) << 127, ~ulll(0) - 1, ~ulll(0)};
    for (int i = 0; i < (mode == "quick" ? 200 : mode == "full" ? 10000 : 100000); ++i) {
        values.push_back((ulll(rng()) << 64) | rng()); values.push_back(ulll(rng() % M) * (rng() % M));}
    for (ulll x : values) {
        ulll y = Barrett64::fold61(x);
        check(y % M, x % M, "fold61-congruence", M, x);
        check(y < WIDE, true, "fold61-wide-bound", M, x);
        if (x < SINGLE) { check(y < 2 * ulll(M), true, "fold61-single-bound", M, x); }}
    passed("Mersenne-61 fold: congruence and bounds vs native 128-bit %");}

// constexpr construction (the dynamic modular types hold a constinit reducer): fields against the direct quotient, then use at run time.
void constants() {
    constexpr uint P = 998244353, Q = 4294967291U; constexpr ulng R = ulng(0) - 59;
    static_assert(Barrett32(P).mod == P && Barrett32(P).mu == ~ulng(0) / P && !Barrett32(P).mask && Barrett32(Q).mu == ~ulng(0) / Q);
    static_assert(Barrett32(1).mask && Barrett32(1).mu == 0 && Barrett32(1U << 31).mask && Barrett32(1U << 31).mu == 0 && Barrett32().mod == 1);
    static_assert(Barrett64(R).mod == R && Barrett64(R).mu == ~ulll(0) / R && !Barrett64(R).mask && Barrett64(P).mu == ~ulll(0) / P);
    static_assert(Barrett64(Barrett64::MERSENNE61).mu == 0 && !Barrett64(Barrett64::MERSENNE61).mask && Barrett64(ulng(1) << 63).mask && Barrett64().mod == 1);
    static constinit Barrett32 fixed32{Q}; static constinit Barrett64 fixed64{R};
    check(fixed32.mul(Q - 1, Q - 2), ulng(Q - 1) * (Q - 2) % Q, "constinit-mul32", Q);
    check(fixed32.reduce(~ulng(0)), ~ulng(0) % Q, "constinit-reduce32", Q);
    check(fixed64.mul(R - 1, R - 2), ulll(R - 1) * (R - 2) % R, "constinit-mul64", R);
    check(fixed64.reduce(~ulll(0)), ~ulll(0) % R, "constinit-reduce64", R);
    passed("constexpr and constinit construction");}

int main(int argc, char **argv) {
    seed = 20260927; mode = "quick";
    if (argc > 1 && string(argv[1]) == "--death") {
        string kind = argv[2];
        uint a = 1; ulng b = 1;
        if (kind == "mod32") { Barrett32 bad(0); }
        else if (kind == "mod64") { Barrett64 bad(0); }
        else if (kind == "n32") { Barrett32(3).mul(&a, &a, &a, -1); }
        else if (kind == "n64") { Barrett64(3).mul(&b, &b, &b, -1); }
        else if (kind == "null32-a") { Barrett32(3).mul(nullptr, &a, &a, 1); }
        else if (kind == "null32-b") { Barrett32(3).mul(&a, nullptr, &a, 1); }
        else if (kind == "null32-out") { Barrett32(3).mul(&a, &a, nullptr, 1); }
        else if (kind == "null64-a") { Barrett64(3).mul(nullptr, &b, &b, 1); }
        else if (kind == "null64-b") { Barrett64(3).mul(&b, nullptr, &b, 1); }
        else if (kind == "null64-out") { Barrett64(3).mul(&b, &b, nullptr, 1); }
        else if (kind == "fixed32-n") { Barrett32::Multiplier(Barrett32(3), 2).mul(&a, &a, -1); }
        else if (kind == "fixed64-n") { Barrett64::Multiplier(Barrett64(3), 2).mul(&b, &b, -1); }
        else if (kind == "fixed32-null-a") { Barrett32::Multiplier(Barrett32(3), 2).mul(nullptr, &a, 1); }
        else if (kind == "fixed32-null-out") { Barrett32::Multiplier(Barrett32(3), 2).mul(&a, nullptr, 1); }
        else if (kind == "fixed64-null-a") { Barrett64::Multiplier(Barrett64(3), 2).mul(nullptr, &b, 1); }
        else if (kind == "fixed64-null-out") { Barrett64::Multiplier(Barrett64(3), 2).mul(&b, nullptr, 1); }
        else { cerr << "unknown death case\n"; return 2; }
        return 3;}
    for (int i = 1; i + 1 < argc; i += 2) {
        if (string(argv[i]) == "--mode") { mode = argv[i + 1]; }
        else if (string(argv[i]) == "--seed") { seed = std::stoull(argv[i + 1]); }
        else { return 2; }}
    cout << "Barrett seed=" << seed << " mode=" << mode << '\n';
    std::mt19937_64 rng(seed); highProducts(rng); folds(rng); constants();
    features<Barrett32, uint, ulng>(rng); features<Barrett64, ulng, ulll>(rng);
    batches<Barrett32, uint, ulng>(rng); batches<Barrett64, ulng, ulll>(rng);
    check(Barrett(17).mul(123, 456), 123 * 456 % 17, "Barrett-alias");
    check(Barrett64::MERSENNE61, 2305843009213693951ULL, "Mersenne61-constant");
    passed("all Barrett features");}
