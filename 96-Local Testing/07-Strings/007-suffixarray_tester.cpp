#include "../../07-Strings/007-suffixarray.hpp"
#include "../../07-Strings/007-suffixarray_lite.hpp"
#include "../00-print.hpp"

ulng test_seed = 0;
lng checks = 0, cases = 0;
string context;
void check(bool ok, const string &op) {
    ++checks;
    if (ok) { return; }
    cerr << "FAIL seed=" << test_seed << " smallest known reproducer=" << context << " operation=" << op << " expected=true actual=false\n";
    std::exit(1);}
void expectEqual(lng actual, lng expected, const string &op) {
    ++checks;
    if (actual == expected) { return; }
    cerr << "FAIL seed=" << test_seed << " smallest known reproducer=" << context << " operation=" << op
         << " expected=" << expected << " actual=" << actual << '\n';
    std::exit(1);}
template<typename T> int directLcp(const vector<T> &a, int i, const vector<T> &b, int j) {
    int k = 0;
    while (i + k < int(a.size()) && j + k < int(b.size()) && a[i + k] == b[j + k]) { ++k; }
    return k;}
template<typename T> bool sliceLess(const vector<T> &s, int i, int j, int n) {
    return std::lexicographical_compare(s.begin() + i, s.begin() + i + n, s.begin() + j, s.begin() + j + n);}
// Occurrence starts of every distinct substring of length len, in lexicographic order.
template<typename T> map<vector<T>, vector<int>> substrings(const vector<T> &s, int len) {
    map<vector<T>, vector<int>> res;
    for (int i = 0; i + len <= int(s.size()); ++i) { res[vector<T>(s.begin() + i, s.begin() + i + len)].push_back(i); }
    return res;}
template<typename T> pair<int, int> repeatedOracle(const vector<T> &s, int k) {
    for (int len = int(s.size()); len > 0; --len) {
        for (auto &[word, starts] : substrings(s, len)) {
            if (int(starts.size()) >= k) { return {starts[0], len}; }}}
    return {0, 0};}
template<typename T> tuple<int, int, int> disjointOracle(const vector<T> &s) {
    for (int len = int(s.size()); len > 0; --len) {
        for (auto &[word, starts] : substrings(s, len)) {
            if (starts.back() - starts[0] >= len) { return {starts[0], starts.back(), len}; }}}
    return {0, 0, 0};}
template<typename T> tuple<int, int, int> commonOracle(const vector<T> &a, const vector<T> &b) {
    int x = 0, y = 0, best = 0;
    for (int i = 0; i < int(a.size()); ++i) {
        for (int j = 0; j < int(b.size()); ++j) {
            int len = directLcp(a, i, b, j);
            if (len > best || (len == best && sliceLess(a, i, x, len))) { best = len; x = i; y = j; }}}
    return {x, y, best};}
// The Lite form with the interface of SuffixArray that the checks below read.
template<typename S> struct LiteIndex : SuffixArrayLite<S> {
    using SuffixArrayLite<S>::SuffixArrayLite;
    int size() const { return int(this->sa.size()); }
    pair<int, int> patternRange(const S &p) const { return patternRangeLite(this->text, this->sa, p); }
};
template<typename S> tuple<int, int, int> common(const S &a, const S &b) {
    auto res = longestCommonSubstring(a, b);
    check(longestCommonSubstringLite(a, b) == res, "longestCommonSubstringLite");
    return res;}
template<typename Index, typename T> void patternCheck(const Index &index, const vector<T> &p) {
    int n = index.size(), m = int(p.size()), l = 0, r = 0;
    for (int pos : index.sa) {
        int k = directLcp(index.text, pos, p, 0);
        bool less = k < m && (k == n - pos || index.text[pos + k] < p[k]);
        l += less;
        r += less || k == m;}
    auto got = index.patternRange(p);
    check(got == pair<int, int>{l, r}, "pattern range m=" + std::to_string(m) + " expected=" + std::to_string(l) + ',' + std::to_string(r)
        + " actual=" + std::to_string(got.first) + ',' + std::to_string(got.second));}
template<typename T> void verify(const vector<T> &s, bool byte_case = false) {
    ++cases;
    int n = int(s.size());
    SuffixArray<T> index(s), plain(s, false);
    vector<int> expected(n);
    iota(expected.begin(), expected.end(), 0);
    sort(expected.begin(), expected.end(), [&](int i, int j) {
        return std::lexicographical_compare(s.begin() + i, s.end(), s.begin() + j, s.end());});
    check(index.sa == expected && plain.sa == expected, "suffix order naive sorted suffixes");
    LiteIndex<vector<T>> lite(s);
    check(lite.text == s && lite.sa == expected && lite.rank == index.rank && lite.lcp == index.lcp, "SuffixArrayLite order, ranks and LCP");
    check(index.text == s && index.indexed && !plain.indexed && plain.rmq.v.empty(), "storage/configuration");
    auto doubled = SuffixArray<T>::doubling(s), doubled_plain = SuffixArray<T>::doubling(s, false);
    SuffixArray<T> rebuilt;
    rebuilt.text = s;
    rebuilt.build(false);
    check(doubled.sa == expected && doubled_plain.sa == expected, "doubling suffix order naive sorted suffixes");
    check(doubled.text == s && doubled.indexed && !doubled_plain.indexed && doubled_plain.rmq.v.empty(), "doubling storage/configuration");
    expectEqual(index.size(), n, "size");
    expectEqual(int(index.lcp.size()), max(0, n - 1), "LCP length");
    for (int i = 0; i < n; ++i) { expectEqual(index.rank[index.sa[i]], i, "inverse rank"); }
    for (int i = 0; i + 1 < n; ++i) { expectEqual(index.lcp[i], directLcp(s, index.sa[i], s, index.sa[i + 1]), "Kasai adjacent LCP"); }
    check(doubled.rank == index.rank && doubled.lcp == index.lcp && doubled_plain.rank == index.rank && doubled_plain.lcp == index.lcp, "doubling ranks/LCP");
    check(rebuilt.sa == expected && rebuilt.rank == index.rank && rebuilt.lcp == index.lcp && !rebuilt.indexed, "direct build");
    for (int i = 0; i <= n; ++i) {
        for (int j = 0; j <= n; ++j) {
            expectEqual(index.lce(i, j), directLcp(s, i, s, j), "LCE i=" + std::to_string(i) + " j=" + std::to_string(j));
            expectEqual(lite.lce(i, j), directLcp(s, i, s, j), "Lite LCE i=" + std::to_string(i) + " j=" + std::to_string(j));
            expectEqual(doubled.lce(i, j), directLcp(s, i, s, j), "doubling LCE");}}
    if (n <= 5) {
        for (int l = 0; l <= n; ++l) {
            for (int r = l; r <= n; ++r) {
                for (int a = 0; a <= n; ++a) {
                    for (int b = a; b <= n; ++b) {
                        int len = 0;
                        while (l + len < r && a + len < b && s[l + len] == s[a + len]) { ++len; }
                        expectEqual(index.substringLce(l, r, a, b), len, "substring LCE");}}}}}
    auto testPattern = [&](const vector<T> &p) { patternCheck(index, p); patternCheck(plain, p); patternCheck(lite, p); };
    testPattern({});
    testPattern(vector<T>(n + 2, T(0)));
    testPattern(vector<T>{T(0)});
    testPattern(vector<T>{std::numeric_limits<T>::min()});
    testPattern(vector<T>{std::numeric_limits<T>::max()});
    if (n <= 10) {
        for (int l = 0; l < n; ++l) {
            for (int r = l + 1; r <= n; ++r) { testPattern(vector<T>(s.begin() + l, s.begin() + r)); }}}
    else {
        for (int i = 0; i < min(25, n); ++i) {
            int l = i * 7 % n, r = min(n, l + i);
            testPattern(vector<T>(s.begin() + l, s.begin() + r));}}
    check(index.longestRepeated() == repeatedOracle(s, 2) && plain.longestRepeated() == repeatedOracle(s, 2), "longest repeated length/witness/tie");
    for (int k = 1; k <= n + 1 && n <= 24; ++k) {
        check(plain.longestRepeated(k) == repeatedOracle(s, k), "longest repeated k=" + std::to_string(k) + " length/witness/tie");}
    if (n <= 24) { check(plain.longestRepeatedDisjoint() == disjointOracle(s), "longest disjoint repeat length/witnesses/tie"); }
    plain.buildRmq();
    check(plain.indexed && plain.lcp == index.lcp && plain.rank == index.rank, "deferred RMQ");
    for (int i = 0; i <= n; ++i) { expectEqual(plain.lce(i, n / 2), index.lce(i, n / 2), "deferred LCE"); }
    plain.buildRmq();
    expectEqual(plain.lce(0, 0), n, "repeat RMQ build");
    if constexpr (std::is_same_v<T, int>) {
        if (!byte_case) { return; }
        string bytes;
        for (int c : s) { bytes += char(c); }
        SuffixArray byte_index{string_view(bytes)}, copy{bytes}, no_rmq(string_view(bytes), false);
        check(byte_index.sa == expected && copy.sa == expected && no_rmq.sa == expected, "unsigned byte initialization");
        check(byte_index.lcp == index.lcp && byte_index.rank == index.rank, "byte LCP/ranks");
        check(byte_index.patternRange(string_view(bytes)) == index.patternRange(s), "byte pattern embedded NUL");
        LiteIndex<string> lite_bytes(bytes);
        check(lite_bytes.sa == expected && lite_bytes.lcp == index.lcp && lite_bytes.rank == index.rank, "SuffixArrayLite bytes");
        for (int l = 0; l < n; ++l) {
            string p = bytes.substr(l, 3);
            check(lite_bytes.patternRange(p) == byte_index.patternRange(p), "patternRangeLite bytes");
            p.back() = char(p.back() ^ 0x80);
            check(lite_bytes.patternRange(p) == byte_index.patternRange(p), "patternRangeLite absent bytes");}
        check(byte_index.patternRange(string_view()) == pair<int, int>{0, n}, "empty byte pattern");}}
void braceLists() {
    context = "initializer lists starting with literal 0";
    SuffixArray<int> a({0, 1, 0}), b{0}, c({0, 1}, false);
    check(a.sa == vector<int>{2, 0, 1} && b.sa == vector<int>{0} && c.sa == vector<int>{0, 1} && !c.indexed, "brace-list construction");
    check(a.patternRange({0}) == pair<int, int>{0, 2} && a.patternRange({0, 1}) == pair<int, int>{1, 2}, "brace-list pattern");
    check(a.patternRange({}) == pair<int, int>{0, 3} && a.patternRange({1, 0, 0}) == pair<int, int>{3, 3}, "brace-list empty/absent pattern");
    SuffixArray<lng> d({0, -1});
    check(d.sa == vector<int>{1, 0} && d.patternRange({0}) == pair<int, int>{1, 2}, "brace-list lng");
    check(SuffixArray<int>::doubling({0, 1, 0}).sa == vector<int>{2, 0, 1} && SuffixArray<lng>::doubling({0, -1}, false).sa == vector<int>{1, 0}, "brace-list doubling");}
void exhaustive(const string &mode) {
    int bound = mode == "quick" ? 5 : mode == "full" ? 7 : 8;
    for (int n = 0, count = 1; n <= bound; ++n, count *= 3) {
        for (int code = 0; code < count; ++code) {
            vector<int> s(n);
            for (int i = 0, x = code; i < n; ++i, x /= 3) { s[i] = x % 3; }
            context = "ternary n=" + std::to_string(n) + " code=" + std::to_string(code);
            verify(s, true);}}
    cout << "PASS exhaustive suffix/rank/LCP/LCE/pattern/repeated ternary lengths=0.." << bound << '\n';
    int pair_bound = mode == "quick" ? 3 : mode == "full" ? 5 : 6;
    vector<vector<int>> texts{{}};
    vector<string> bytes{""};
    for (int n = 1; n <= pair_bound; ++n) {
        for (int code = 0; code < (1 << n); ++code) {
            vector<int> s(n);
            string b(n, '\0');
            for (int i = 0; i < n; ++i) { s[i] = (code >> i & 1) * 255; b[i] = char(s[i]); }
            texts.push_back(s);
            bytes.push_back(b);}}
    for (int i = 0; i < int(texts.size()); ++i) {
        for (int j = 0; j < int(texts.size()); ++j) {
            context = "binary pair first=" + std::to_string(i) + " second=" + std::to_string(j);
            auto expected = commonOracle(texts[i], texts[j]);
            check(common(texts[i], texts[j]) == expected, "integer LCS length/witness/tie");
            check(common(bytes[i], bytes[j]) == expected, "byte LCS length/witness/tie");}}
    cout << "PASS exhaustive two-input LCS binary lengths=0.." << pair_bound << '\n';}
void randomCases(const string &mode) {
    std::mt19937_64 rng(test_seed);
    int count = mode == "quick" ? 150 : mode == "full" ? 1500 : 7000;
    for (int rep = 0; rep < count; ++rep) {
        int n = int(rng() % 51), m = int(rng() % 41), alphabet = rep % 3 ? 4 : 256;
        if (rep % 5 == 0) { n %= 25; alphabet = 2; }
        vector<int> a(n), b(m);
        for (int &c : a) { c = int(rng() % alphabet); }
        for (int &c : b) { c = int(rng() % alphabet); }
        context = "random case=" + std::to_string(rep) + " text=";
        for (int c : a) { context += std::to_string(c) + ','; }
        verify(a, true);
        auto expected = commonOracle(a, b);
        string a_bytes, b_bytes;
        for (int c : a) { a_bytes += char(c); }
        for (int c : b) { b_bytes += char(c); }
        check(common(a, b) == expected, "random LCS integer");
        check(common(a_bytes, b_bytes) == expected, "random LCS byte");
        vector<lng> signed_a, signed_b;
        vector<ulng> unsigned_a, unsigned_b;
        auto encode = [](int c) { return c % 2 ? std::numeric_limits<lng>::min() + c / 2 : std::numeric_limits<lng>::max() - c / 2; };
        for (int c : a) { signed_a.push_back(encode(c)); unsigned_a.push_back(ulng(encode(c))); }
        for (int c : b) { signed_b.push_back(encode(c)); unsigned_b.push_back(ulng(encode(c))); }
        if (rep < count / 4) { verify(signed_a); verify(unsigned_a); }
        check(common(signed_a, signed_b) == commonOracle(signed_a, signed_b), "signed extreme LCS");
        check(common(unsigned_a, unsigned_b) == commonOracle(unsigned_a, unsigned_b), "unsigned extreme LCS");
        SuffixArray index(a);
        vector<int> pattern(int(rng() % 25));
        for (int &c : pattern) { c = int(rng() % alphabet); }
        patternCheck(index, pattern);
        for (int q = 0; q < 20; ++q) {
            int l = int(rng() % (n + 1)), r = int(rng() % (n + 1)), x = int(rng() % (n + 1)), y = int(rng() % (n + 1));
            if (l > r) { swap(l, r); }
            if (x > y) { swap(x, y); }
            int len = 0;
            while (l + len < r && x + len < y && a[l + len] == a[x + len]) { ++len; }
            expectEqual(index.substringLce(l, r, x, y), len, "random substring LCE");}}
    vector<int> all(256);
    iota(all.begin(), all.end(), 0);
    context = "all 256 bytes ascending";
    verify(all, true);
    reverse(all.begin(), all.end());
    context = "all 256 bytes descending";
    verify(all, true);
    context = "bool alphabet";
    verify(vector<bool>{true, false, true, true, false});
    context = "signed char alphabet";
    verify(vector<signed char>{127, -128, 0, -128});
    // Code-range boundary: max - min < max(4n, 256) shifts (upper = max - min), otherwise compressAlphabet sorts (upper = distinct - 1).
    auto upper = [](const auto &s) { return suffixarray_detail::alphabetCodes(s).second; };
    lng low = std::numeric_limits<lng>::min();
    context = "dense/sparse boundary lng";
    vector<lng> dense_lng{low + 255, low, low + 1, low + 255, low}, sparse_lng{256, 0, 1, 256, 0};
    verify(dense_lng);
    verify(sparse_lng);
    vector<ulng> top{~ulng(0), ~ulng(0) - 255, ~ulng(0)};
    verify(top);
    check(upper(dense_lng) == 255 && upper(sparse_lng) == 2 && upper(top) == 255, "code path n=5 lng/ulng");
    lll wide = std::numeric_limits<lll>::min();
    context = "dense/sparse boundary lll";
    vector<lll> dense_lll{wide + 3, wide, wide + 3, wide + 1}, sparse_lll{std::numeric_limits<lll>::max(), wide, 0, wide, std::numeric_limits<lll>::max()};
    verify(dense_lll);
    verify(sparse_lll);
    check(upper(dense_lll) == 3 && upper(sparse_lll) == 2 && upper(vector<int>{}) == 0, "code path lll/empty");
    for (int width : {1199, 1200}) {
        vector<int> s(300), spike(300);
        for (int i = 0; i < 300; ++i) { s[i] = i * 7 % 300; }
        s[1] = width;
        spike[0] = width;
        context = "dense/sparse boundary n=300 max=" + std::to_string(width);
        verify(s);
        check(upper(s) == (width < 1200 ? width : 299) && upper(spike) == (width < 1200 ? width : 1), "code path n=300");}
    braceLists();
    cout << "PASS seeded byte/sparse integer/extreme alphabets cases=" << count << '\n';}
void large(const string &mode) {
    int n = mode == "quick" ? 5000 : mode == "full" ? 200000 : 700000;
    string s(n, char(255));
    context = "large unary n=" + std::to_string(n);
    SuffixArray index(s);
    for (int i = 0; i < n; ++i) { expectEqual(index.sa[i], n - i - 1, "unary order"); }
    for (int i = 0; i + 1 < n; ++i) { expectEqual(index.lcp[i], i + 1, "unary LCP"); }
    check(index.longestRepeated() == pair<int, int>{0, n - 1}, "unary repeated");
    for (int k : {1, 3, n / 2, n, n + 1}) { check(index.longestRepeated(k) == pair<int, int>{0, k > n ? 0 : n - k + 1}, "unary repeated k=" + std::to_string(k)); }
    check(index.longestRepeatedDisjoint() == tuple<int, int, int>{0, n - n / 2, n / 2}, "unary disjoint repeat");
    check(index.patternRange(string(n / 2, char(255))) == pair<int, int>{n / 2 - 1, n}, "long unary pattern");
    check(index.patternRange(string(n + 1, char(255))) == pair<int, int>{n, n}, "long absent pattern");
    LiteIndex<string> unary_lite(s);
    check(unary_lite.sa == index.sa && unary_lite.lcp == index.lcp && unary_lite.lce(0, 1) == n - 1, "unary Lite");
    check(longestCommonSubstringLite(s, s) == tuple<int, int, int>{0, 0, n}, "unary LCS Lite");
    auto unary = SuffixArray<int>::doubling(vector<int>(n, 255), false);
    check(unary.sa == index.sa && unary.lcp == index.lcp && unary.rank == index.rank, "unary doubling");
    for (int i = 0; i < n; ++i) { s[i] = char(i % 3); }
    SuffixArray periodic(s);
    context = "large period three n=" + std::to_string(n);
    for (int i = 1; i < n; ++i) {
        int x = periodic.sa[i - 1], y = periodic.sa[i];
        check(x % 3 < y % 3 || (x % 3 == y % 3 && x > y), "periodic suffix order");
        expectEqual(periodic.lcp[i - 1], x % 3 == y % 3 ? n - max(x, y) : 0, "periodic LCP");}
    expectEqual(periodic.lce(0, 3), n - 3, "periodic LCE");
    LiteIndex<string> periodic_lite(s);
    check(periodic_lite.sa == periodic.sa && periodic_lite.lcp == periodic.lcp && periodic_lite.lce(0, 3) == n - 3, "periodic Lite");
    vector<lng> sparse(n);
    for (int i = 0; i < n; ++i) { sparse[i] = lng(i % 3) * 1000000007 - 1000000007; }
    check(SuffixArray<lng>(sparse, false).sa == periodic.sa, "large sparse periodic");
    auto periodic_doubled = SuffixArray<int>::doubling(periodic.text);
    check(periodic_doubled.sa == periodic.sa && periodic_doubled.lcp == periodic.lcp && periodic_doubled.lce(0, 3) == n - 3, "periodic doubling");
    check(periodic.longestRepeated() == pair<int, int>{0, n - 3}, "periodic repeated");
    check(periodic.longestRepeated(4) == pair<int, int>{0, n - 9}, "periodic repeated k=4");
    int best = 0;
    for (int len = 1; len <= n; ++len) {
        if (3 * ((n - len) / 3) >= len) { best = len; }}
    check(periodic.longestRepeatedDisjoint() == tuple<int, int, int>{0, 3 * ((n - best) / 3), best}, "periodic disjoint repeat");
    SuffixArray copy = periodic, moved = std::move(copy);
    check(moved.sa == periodic.sa && moved.lce(0, 3) == n - 3, "copy/move destination");
    copy = SuffixArray<>();
    check(copy.sa.empty() && copy.lce(0, 0) == 0, "reset moved-from");
    copy = index;
    check(copy.lcp == index.lcp && copy.lce(0, 1) == n - 1, "assignment");
    check(SuffixArray("banana").sa == vector<int>{5, 3, 1, 0, 4, 2}, "C-string deduction");
    check(longestCommonSubstring(string_view(s).substr(0, n / 2), string_view(s).substr(3)) == tuple<int, int, int>{0, 0, n / 2}, "large common substring");
    cout << "PASS large unary/periodic/lifecycle/LCS n=" << n << '\n';}
int invalid(const string &probe) {
    SuffixArray a("aba");
    if (probe == "negative-lce") { a.lce(-1, 0); }
    if (probe == "large-lce") { a.lce(4, 0); }
    if (probe == "negative-second") { a.lce(0, -1); }
    if (probe == "large-second") { a.lce(0, 4); }
    if (probe == "lite-lce") { SuffixArrayLite<string>("aba").lce(4, 0); }
    if (probe == "missing-rmq") { SuffixArray("a", false).lce(0, 0); }
    if (probe == "negative-substring") { a.substringLce(-1, 1, 0, 0); }
    if (probe == "reversed-substring") { a.substringLce(2, 1, 0, 0); }
    if (probe == "large-substring") { a.substringLce(0, 4, 0, 0); }
    if (probe == "reversed-second") { a.substringLce(0, 0, 2, 1); }
    if (probe == "repeat-count") { a.longestRepeated(0); }
    return 0;}
// Printing (05-testing.md, Coverage).
void printing() {
    auto same = [](const string &what, const string &actual, const string &expected) {
        if (actual != expected) { cerr << "FAIL printing " << what << " expected=\n" << expected << "\nactual=\n" << actual << '\n'; std::exit(1); }};
    same("empty <<", printOf(SuffixArray<>()), ""); same("empty hook", viewOf(SuffixArray<>()), "text: {}\nsa: {}\nrank: {}\nlcp: {}\n");
    SuffixArray a("banana"); SuffixArray<lng> b(vector<lng>{-7, 5}, false);
    same("<<", printOf(a), "5 3 1 0 4 2");
    same("hook", viewOf(a), "text: {98, 97, 110, 97, 110, 97}\nsa: {5, 3, 1, 0, 4, 2}\nrank: {3, 2, 5, 1, 4, 0}\nlcp: {1, 3, 0, 0, 2}\n");
    same("Lite hook", viewOf(SuffixArrayLite<vector<int>>(a.text)), viewOf(a));
    same("no rmq <<", printOf(b), "0 1"); same("no rmq hook", viewOf(b), "text: {-7, 5}\nsa: {0, 1}\nrank: {0, 1}\nlcp: {0}\n");}

int main(int argc, char **argv) {
    string mode = "full";
    for (int i = 1; i + 1 < argc; i += 2) {
        string arg = argv[i];
        if (arg == "--mode") { mode = argv[i + 1]; }
        else if (arg == "--seed") { test_seed = std::stoull(argv[i + 1]); }
        else if (arg == "--invalid") { return invalid(argv[i + 1]); }}
    exhaustive(mode);
    randomCases(mode);
    large(mode);
    printing();
    cout << "PASS suffixarray seed=" << test_seed << " cases=" << cases << " checks=" << checks << '\n';}
