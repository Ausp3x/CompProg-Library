#include "../../07-Strings/013-palindromictree.hpp"
#include "../../07-Strings/013-palindromictree_lite.hpp"
#include "../00-print.hpp"

ulng test_seed = 0;
lng checks = 0, cases = 0;
string context;
// A label is a text or a function that builds it, called only on a failure.
template<typename Op> string label(const Op &op) {
    if constexpr (std::is_invocable_v<Op>) { return op(); }
    else { return string(op); }}
template<typename Op> void check(bool ok, const Op &op) {
    ++checks;
    if (ok) { return; }
    cerr << "FAIL seed=" << test_seed << " smallest known reproducer=" << context << " operation=" << label(op) << " expected=true actual=false\n";
    std::exit(1);}
template<typename Op> void expectEqual(lng actual, lng expected, const Op &op) {
    ++checks;
    if (actual == expected) { return; }
    cerr << "FAIL seed=" << test_seed << " smallest known reproducer=" << context << " operation=" << label(op) << " expected=" << expected << " actual=" << actual << '\n';
    std::exit(1);}
struct Mod {
    static constexpr int P = 1000000007;
    int v = 0;
    Mod(lng x = 0) : v(int((x % P + P) % P)) {}
    friend Mod operator+(Mod a, Mod b) { return Mod(lng(a.v) + b.v); }
};
using Sym = vector<int>;
const lng BIG = std::numeric_limits<lng>::max();
bool pal(const Sym &s, int l, int r) {
    for (--r; l < r; ++l, --r) {
        if (s[l] != s[r]) { return false; }}
    return true;}
int longestPalSuffix(const Sym &s, int l, int r) {
    for (int b = l; b < r; ++b) {
        if (pal(s, b, r)) { return r - b; }}
    return 0;}
// Brute DP over a direct palindrome table: count (mod 2^64) or min (~0 = none) partitions, even pieces only when even.
vector<ulng> brutePartitions(const Sym &s, bool even, bool minimum) {
    int n = int(s.size());
    vector<ulng> dp(n + 1, minimum ? ~0ULL : 0);
    dp[0] = minimum ? 0 : 1;
    for (int i = 1; i <= n; ++i) {
        for (int j = 0; j < i; ++j) {
            if ((even && (i - j) % 2) || !pal(s, j, i) || (minimum && dp[j] == ~0ULL)) { continue; }
            dp[i] = minimum ? min(dp[i], dp[j] + 1) : dp[i] + dp[j];}}
    return dp;}
// Whether Tree is the full type: the Lite form holds one string and lacks the operations checked under it.
template<typename Tree> constexpr bool whole = requires(Tree t) { t.newString(); };
// Tree checks against brute force on the symbols of string `which` occupying [l, r) of the joint storage.
template<typename Tree> void verifyTree(const Tree &t, const vector<Sym> &strings) {
    Sym all;
    for (const Sym &x : strings) { all.insert(all.end(), x.begin(), x.end()); }
    vector<int> begin;
    for (int at = 0; const Sym &x : strings) { begin.push_back(at); at += int(x.size()); }
    int total = int(all.size());
    vector<int> own(total);
    for (int k = 0, at = 0; k < int(strings.size()); ++k) {
        for (int i = 0; i < int(strings[k].size()); ++i) { own[at++] = begin[k]; }}
    map<Sym, pair<int, int>> first;
    for (int r = 1; r <= total; ++r) {
        for (int l = own[r - 1]; l < r; ++l) {
            if (pal(all, l, r)) { first.emplace(Sym(all.begin() + l, all.begin() + r), pair<int, int>{l, r}); }}}
    expectEqual(t.distinctPalindromes(), int(first.size()), "distinctPalindromes");
    expectEqual(t.size(), int(first.size()) + 2, "size");
    check(t.s == all && int(t.suffix.size()) == total, "stored symbols");
    map<Sym, int> id;
    auto strOf = [&](int v) { auto [l, r] = t.palindrome(v); return Sym(all.begin() + l, all.begin() + r); };
    for (int v = 2; v < t.size(); ++v) {
        Sym p = strOf(v);
        check(first.count(p) && first[p] == t.palindrome(v), [&] { return "palindrome first occurrence v=" + std::to_string(v); });
        check(!id.count(p), "distinct nodes");
        id[p] = v;
        expectEqual(t.nodes[v].len, int(p.size()), "len");}
    auto node = [&](const Sym &p) -> int { return p.empty() ? 1 : id.count(p) ? id[p] : -1; };
    expectEqual(t.nodes[0].len, -1, "root len -1");
    expectEqual(t.nodes[1].len, 0, "root len 0");
    for (int v = 2; v < t.size(); ++v) {
        Sym p = strOf(v);
        int len = int(p.size()), link = longestPalSuffix(p, 1, len);
        expectEqual(t.nodes[v].link, node(Sym(p.end() - link, p.end())), [&] { return "link v=" + std::to_string(v); });
        if constexpr (whole<Tree>) { expectEqual(t.nodes[v].parent, len == 1 ? 0 : node(Sym(p.begin() + 1, p.end() - 1)), "parent"); }
        expectEqual(t.nodes[v].diff, len - link, "diff");
        vector<int> chain{len};
        while (chain.back() > 0) { chain.push_back(longestPalSuffix(p, len - chain.back() + 1, len)); }
        chain.push_back(-1);
        int k = 1;
        while (chain[k] > 0 && chain[k] - chain[k + 1] == len - link) { ++k; }
        expectEqual(t.nodes[t.nodes[v].series].len, chain[k], "series length");
        check(t.nodes[v].series == (chain[k] > 0 ? node(Sym(p.end() - chain[k], p.end())) : chain[k] == 0 ? 1 : 0), "series node");}
    set<int> alphabet(all.begin(), all.end());
    alphabet.insert(-5);
    for (int v = 0; v < t.size(); ++v) {
        for (int c : alphabet) {
            Sym p = v >= 2 ? strOf(v) : Sym();
            p.insert(p.begin(), c);
            if (v != 0) { p.push_back(c); }
            int expected = id.count(p) ? id[p] : -1;
            expectEqual(t.step(v, c), expected, [&] { return "step v=" + std::to_string(v) + " c=" + std::to_string(c); });}}
    for (int r = 0; r <= total; ++r) {
        int v = r ? t.suffix[r - 1] : 1;
        if constexpr (whole<Tree>) { expectEqual(t.longestSuffixPalindrome(r), v, "longestSuffixPalindrome reads suffix"); }
        if (r == 0) { continue; }
        int len = longestPalSuffix(all, own[r - 1], r);
        expectEqual(v, node(Sym(all.begin() + (r - len), all.begin() + r)), [&] { return "longestSuffixPalindrome r=" + std::to_string(r); });
        if constexpr (!whole<Tree>) { continue; }
        else { for (int l = own[r - 1]; l <= r; ++l) { expectEqual(t.substringSuffixPalindrome(l, r), longestPalSuffix(all, l, r), [&] { return "substringSuffixPalindrome l=" + std::to_string(l) + " r=" + std::to_string(r); }); }}}
    vector<int> at(total);
    if constexpr (whole<Tree>) { at = t.occurrencesAt(); }
    else {
        for (int i = 0; i < total; ++i) {
            for (int v = t.suffix[i]; v > 1; v = t.nodes[v].link) { ++at[i]; }}}
    for (int i = 0; i < total; ++i) {
        int count = 0;
        for (int l = own[i]; l <= i; ++l) { count += pal(all, l, i + 1); }
        expectEqual(at[i], count, [&] { return "occurrencesAt i=" + std::to_string(i); });}
    vector<pair<int, int>> ranges{{0, total}};
    for (int k = 0; k < int(strings.size()); ++k) { ranges.push_back({begin[k], begin[k] + int(strings[k].size())}); }
    ranges.push_back({total / 3, total - total / 4});
    for (auto [l, r] : ranges) {
        vector<int> occ = t.occurrenceCounts();
        if constexpr (whole<Tree>) { occ = (l == 0 && r == total) ? occ : t.occurrenceCounts(l, r); }
        else if (l || r != total) { continue; }
        expectEqual(int(occ.size()), t.size(), "occurrenceCounts size");
        for (int v = 2; v < t.size(); ++v) {
            Sym p = strOf(v);
            int len = int(p.size()), count = 0;
            for (int e = max(l, len - 1); e < r; ++e) { count += e - len + 1 >= own[e] && Sym(all.begin() + (e - len + 1), all.begin() + (e + 1)) == p; }
            expectEqual(occ[v], count, [&] { return "occurrenceCounts [" + std::to_string(l) + "," + std::to_string(r) + ") v=" + std::to_string(v); });}}}
// Partition DPs on the current (last) string.
template<typename Tree> void verifyPartitions(const Tree &t, const Sym &s) {
    int n = int(s.size());
    vector<ulng> mins = brutePartitions(s, false, true), counts = brutePartitions(s, false, false), evens = brutePartitions(s, true, false), even_mins = brutePartitions(s, true, true);
    vector<int> len = t.palindromicLength();
    vector<ulng> even = t.template evenPalindromePartition<ulng>();
    vector<ulng> all = t.palindromicFactorization(ulng(0), ulng(1), [](ulng a, ulng b) { return a + b; }, [](ulng a) { return a; });
    vector<lng> emin = t.palindromicFactorization(BIG, lng(0), [](lng a, lng b) { return min(a, b); }, [](lng a) { return a == BIG ? a : a + 1; }, true);
    expectEqual(int(len.size()), n + 1, "palindromicLength size");
    for (int i = 0; i <= n; ++i) {
        expectEqual(len[i], lng(mins[i]), [&] { return "palindromicLength i=" + std::to_string(i); });
        expectEqual(lng(even[i]), lng(evens[i]), [&] { return "evenPalindromePartition mod 2^64 i=" + std::to_string(i); });
        expectEqual(lng(all[i]), lng(counts[i]), [&] { return "palindromicFactorization count mod 2^64 i=" + std::to_string(i); });
        expectEqual(emin[i], even_mins[i] == ~0ULL ? BIG : lng(even_mins[i]), [&] { return "palindromicFactorization even min i=" + std::to_string(i); });}
    vector<int> best(n + 1, 0);
    for (int i = 1; i <= n; ++i) {
        for (int j = 0; j < i; ++j) {
            if (pal(s, j, i) && mins[j] + 1 == mins[i]) { best[i] = j; break; }}}
    vector<int> cuts{n};
    for (int x = n; x;) { cuts.push_back(x = best[x]); }
    reverse(cuts.begin(), cuts.end());
    if constexpr (whole<Tree>) { check(t.minPalindromePartition() == cuts, "minPalindromePartition witness (longest last piece)"); }}
void verify(const Sym &s, bool dense, const Sym &second = {}) {
    ++cases;
    PalindromicTree t(s);
    verifyTree(t, {s});
    verifyPartitions(t, s);
    PalindromicTreeLite lite(s);
    verifyTree(lite, {s});
    verifyPartitions(lite, s);
    if (dense) {
        BasicPalindromicTreeLite<3, 0> small(s);
        verifyTree(small, {s});
        verifyPartitions(small, s);
        BasicPalindromicTree<3, 0> d(s);
        check(d.size() == t.size() && d.suffix == t.suffix, "dense suffix nodes");
        for (int v = 0; v < t.size(); ++v) {
            const auto &a = t.nodes[v];
            const auto &b = d.nodes[v];
            check(a.len == b.len && a.link == b.link && a.diff == b.diff && a.series == b.series && a.parent == b.parent && a.pos == b.pos, "dense node fields");}
        check(d.minPalindromePartition() == t.minPalindromePartition() && d.palindromicLength() == t.palindromicLength(), "dense partitions");}
    PalindromicTree joint;
    for (int c : s) { joint.append(c); }
    joint.newString();
    for (int c : second) { joint.append(c); }
    verifyTree(joint, {s, second});
    verifyPartitions(joint, second);
    PalindromicTree rebuilt(second);
    rebuilt.build(s);
    check(rebuilt.suffix == t.suffix && rebuilt.size() == t.size(), "build resets");}
void exhaustive(const string &mode) {
    int bound = mode == "quick" ? 6 : mode == "full" ? 8 : 9, count = 1;
    for (int n = 0; n <= bound; ++n, count *= 3) {
        for (int code = 0; code < count; ++code) {
            Sym s(n);
            for (int x = code, i = 0; i < n; ++i, x /= 3) { s[i] = x % 3; }
            Sym second(s.rbegin(), s.rend());
            second.resize(n / 2);
            context = "ternary n=" + std::to_string(n) + " code=" + std::to_string(code);
            verify(s, true, second);}}
    cout << "PASS exhaustive ternary brute palindromes, joint trees, partitions lengths=0.." << bound << '\n';}
void randomCases(const string &mode) {
    std::mt19937_64 rng(test_seed);
    int count = mode == "quick" ? 100 : mode == "full" ? 800 : 5000;
    for (int rep = 0; rep < count; ++rep) {
        int n = int(rng() % 40), sigma = rep % 4 == 0 ? 3 : int(rng() % 3) + 1;
        Sym s(n), second(int(rng() % 20));
        for (int &c : s) { c = int(rng() % sigma); }
        for (int &c : second) { c = int(rng() % sigma); }
        if (rep % 5 == 0) {
            for (int i = 0; i < n / 2; ++i) { s[n - 1 - i] = s[i]; }}
        if (rep % 7 == 0) {
            for (int &c : s) { c = c ? INT_MAX - c : INT_MIN; }
            for (int &c : second) { c = c ? INT_MAX - c : INT_MIN; }}
        context = "random case=" + std::to_string(rep) + " n=" + std::to_string(n);
        verify(s, rep % 7 != 0, second);}
    PalindromicTree bytes(string_view("\xff\x80\x00\x80\xff\x01", 6));
    context = "byte string with NUL and high bytes";
    verifyTree(bytes, {Sym{255, 128, 0, 128, 255, 1}});
    verifyTree(PalindromicTreeLite(string("\xff\x80\x00\x80\xff\x01", 6)), {Sym{255, 128, 0, 128, 255, 1}});
    PalindromicTreeDense<> letters("abacabadabacaba");
    check(PalindromicTreeDenseLite<>("abacabadabacaba").distinctPalindromes() == 15, "Lite dense letters");
    check(letters.distinctPalindromes() == 15 && letters.minPalindromePartition() == vector<int>{0, 15}, "dense letters");
    cout << "PASS random/extreme-symbol/byte/dense trees cases=" << count << '\n';}
void medium(const string &mode) {
    int n = mode == "quick" ? 400 : mode == "full" ? 2000 : 4000;
    std::mt19937_64 rng(test_seed + 3);
    for (int pass = 0; pass < 2; ++pass) {
        Sym s(n);
        for (int i = 0; i < n; ++i) { s[i] = pass ? __builtin_popcount(uint(i)) % 2 : int(rng() % 2); }
        context = string("medium ") + (pass ? "Thue-Morse" : "random binary") + " n=" + std::to_string(n);
        PalindromicTree t(s);
        verifyPartitions(t, s);
        vector<int> at = t.occurrencesAt();
        lng total = 0, expected = 0;
        for (int x : at) { total += x; }
        for (int l = 0; l < n; ++l) {
            for (int r = l + 1; r <= n; ++r) { expected += pal(s, l, r); }}
        expectEqual(total, expected, "total palindromic substrings");}
    cout << "PASS medium O(n^2) partition and count oracles n=" << n << '\n';}
void large(const string &mode) {
    int n = mode == "quick" ? 50000 : mode == "full" ? 500000 : 1000000;
    string s(n, 'a');
    context = "large unary n=" + std::to_string(n);
    PalindromicTreeDense<> unary(s);
    expectEqual(unary.distinctPalindromes(), n, "unary distinct");
    vector<int> at = unary.occurrencesAt(), occ = unary.occurrenceCounts();
    for (int i = 0; i < n; ++i) { expectEqual(at[i], i + 1, "unary occurrencesAt"); }
    for (int v = 2; v < unary.size(); ++v) { expectEqual(occ[v], n - unary.nodes[v].len + 1, "unary occurrences"); }
    check(unary.minPalindromePartition() == vector<int>{0, n}, "unary partition");
    vector<Mod> even = unary.evenPalindromePartition<Mod>();
    for (int i = 0, power = 1; i <= n; ++i) {
        expectEqual(even[i].v, i % 2 ? 0 : i ? power : 1, [&] { return "unary even partitions 2^(i/2-1) mod p i=" + std::to_string(i); });
        if (i % 2 == 0 && i) { power = int(lng(power) * 2 % Mod::P); }}
    string f = "a", g = "ab";
    while (int(g.size()) < n) { string h = g + f; f = g; g = h; }
    g.resize(n);
    context = "large Fibonacci word n=" + std::to_string(n);
    PalindromicTree fw(g);
    vector<int> len = fw.palindromicLength();
    PalindromicTreeLite lite(g);
    check(lite.palindromicLength() == len && lite.occurrenceCounts() == fw.occurrenceCounts() && lite.suffix == fw.suffix, "fibonacci Lite");
    check(lite.evenPalindromePartition<ulng>() == fw.evenPalindromePartition<ulng>(), "fibonacci Lite even partitions");
    check(len[0] == 0 && fw.minPalindromePartition().size() == size_t(len[n]) + 1, "fibonacci partition witness size");
    check(fw.distinctPalindromes() <= n, "distinct palindromes at most n");
    for (int v = 2; v < fw.size(); ++v) {
        const auto &u = fw.nodes[v];
        check(fw.nodes[u.parent].len == u.len - 2 && fw.step(u.parent, uint8_t(g[u.pos])) == v, "fibonacci parent edge");
        check(g[u.pos - u.len + 1] == g[u.pos] && fw.nodes[u.link].len < u.len && u.diff == u.len - fw.nodes[u.link].len, "fibonacci node invariants");}
    for (int i = 0; i < n; ++i) {
        const auto &u = fw.nodes[fw.suffix[i]];
        check(u.len <= i + 1 && g[i - u.len + 1] == g[i], "fibonacci suffix ends");}
    cout << "PASS large unary/Fibonacci n=" << n << '\n';}
// Printing (05-testing.md, Coverage).
void printing() {
    auto same = [](const string &what, const string &actual, const string &expected) {
        if (actual != expected) { cerr << "FAIL printing " << what << " expected=\n" << expected << "\nactual=\n" << actual << '\n'; std::exit(1); }};
    auto run = [&]<typename Tree>(Tree t, const string &name) {
        same(name + " empty graph", viewOf<GraphRecorder>(t), "0 len: -1\n1 len: 0\n1 -> 0\n");
        same(name + " empty <<", printOf(t), "-1 0 0 0 0 -1\n0 0 0 0 0 -1");
        same(name + " empty hook", viewOf(t), "nodes: {-1 0 0 0 0 -1, 0 0 0 0 0 -1}\ns: {}\nsuffix: {}\nlast: 1\nstart: 0\n");
        t.build(vector<int>{5, 6, 5}); t.newString(); t.append(6);
        // Nodes 2, 3, 4: 5, 6, 565.
        string lines[]{"-1 0 0 0 0 -1 5 2 6 3", "0 0 0 0 0 -1", "1 1 1 1 0 0", "1 1 1 1 0 1 5 4", "3 2 2 2 3 2"}, rows, list;
        for (int v = 0; v < 5; ++v) { rows += (v ? "\n" : "") + lines[v]; list += (v ? ", " : "") + lines[v]; }
        same(name + " <<", printOf(t), rows);
        same(name + " hook", viewOf(t), "nodes: {" + list + "}\ns: {5, 6, 5, 6}\nsuffix: {2, 3, 4, 3}\nlast: 3\nstart: 3\n");
        same(name + " Node <<", printOf(t.nodes[3]), lines[3]);
        same(name + " Node hook", viewOf(t.nodes[3]), "len: 1\nlink: 1\ndiff: 1\nseries: 1\nparent: 0\npos: 1\nnext: {(5, 4)}\n");
        // Each node's suffix link, then its children.
        same(name + " graph", viewOf<GraphRecorder>(t), "0 len: -1\n1 len: 0\n2 len: 1\n3 len: 1\n4 len: 3\n0 -> 2 5\n0 -> 3 6\n1 -> 0\n"
             "2 -> 1\n3 -> 1\n3 -> 4 5\n4 -> 2\n");};
    string roots = "nodes: {{len: -1, link: 0, diff: 0, series: 0, pos: -1, next: ";
    same("Lite empty hook", viewOf(PalindromicTreeLite()), roots + "{}}, {len: 0, link: 0, diff: 0, series: 0, pos: -1, next: {}}}\ns: {}\nsuffix: {}\n");
    auto lite = [&](const auto &t, const string &name) {
        same(name + " hook", viewOf(t), roots + "{(6, 2)}}, {len: 0, link: 0, diff: 0, series: 0, pos: -1, next: {}}, "
             "{len: 1, link: 1, diff: 1, series: 1, pos: 0, next: {}}}\ns: {6}\nsuffix: {2}\n");
        same(name + " graph", viewOf<GraphRecorder>(t), "0 len: -1\n1 len: 0\n2 len: 1\n0 -> 2 6\n1 -> 0\n2 -> 1\n");};
    lite(PalindromicTreeLite(vector<int>{6}), "Lite"); lite(PalindromicTreeDenseLite<2, 5>(vector<int>{6}), "dense Lite");
    run(PalindromicTree(), "PalindromicTree"); run(PalindromicTreeDense<2, 5>(), "PalindromicTreeDense");}

#ifdef NDEBUG
// Symbols outside a dense alphabet get no transition, and the later valid calls keep their answers.
void violated() {
    auto run = [&]<typename Tree>(Tree t, const string &name) {
        for (int c : {'a', 'A', 'a', '~', 'a', 'a'}) { t.append(c); }
        auto counts = t.occurrenceCounts();
        check(t.step(0, 'A') == -1 && t.step(0, '~') == -1 && counts[t.step(0, 'a')] == 4 && counts[t.step(1, 'a')] == 1, [&] { return name + " NDEBUG foreign symbols"; });};
    run(PalindromicTreeDense<2>(), "dense"); run(PalindromicTreeDenseLite<2>(), "Lite dense");
    cout << "PASS NDEBUG foreign symbols\n";}
#endif

int main(int argc, char **argv) {
    string mode = "full", invalid;
    for (int i = 1; i + 1 < argc; i += 2) {
        string arg = argv[i];
        if (arg == "--mode") { mode = argv[i + 1]; }
        else if (arg == "--seed") { test_seed = std::stoull(argv[i + 1]); }
        else if (arg == "--invalid") { invalid = argv[i + 1]; }}
#ifdef _GLIBCXX_DEBUG
    if (mode == "stress") { mode = "full"; }
#endif
    if (!invalid.empty()) {
        PalindromicTree t("aba");
        PalindromicTreeDense<> d;
        if (invalid == "palindrome-root") { t.palindrome(1); }
        if (invalid == "palindrome-high") { t.palindrome(t.size()); }
        if (invalid == "suffix-negative") { t.longestSuffixPalindrome(-1); }
        if (invalid == "suffix-high") { t.longestSuffixPalindrome(4); }
        if (invalid == "substring-reversed") { t.substringSuffixPalindrome(2, 1); }
        if (invalid == "substring-high") { t.substringSuffixPalindrome(0, 4); }
        if (invalid == "counts-high") { t.occurrenceCounts(0, 4); }
        if (invalid == "counts-reversed") { t.occurrenceCounts(2, 1); }
        if (invalid == "lite-palindrome-root") { PalindromicTreeLite("aba").palindrome(1); }
        if (invalid == "lite-dense-below") { PalindromicTreeDenseLite<>().append('a' - 1); }
        if (invalid == "lite-dense-above") { PalindromicTreeDenseLite<>().append('z' + 1); }
        if (invalid == "dense-below") { d.append('a' - 1); }
        if (invalid == "dense-above") { d.append('z' + 1); }
        return 0;}
#ifdef NDEBUG
    violated();
#endif
    PalindromicTree own("abacaba"), copy("abacaba");
    own.build(own.s);
    check(own.s == copy.s && own.suffix == copy.suffix && own.occurrenceCounts() == copy.occurrenceCounts(), [] { return string("build from its own s"); });
    auto far = [&]<typename Tree>(Tree t, const string &name) {
        for (int c : {INT_MIN, -2, 2, INT_MAX}) { check(t.step(0, c) == -1 && t.step(1, c) == -1, [&] { return name + " step by a symbol outside the alphabet"; }); }
        check(t.distinctPalindromes() == 4 && t.step(0, -1) > 1 && t.step(t.step(0, 0), -1) > 1, [&] { return name + " with a negative BASE"; });};
    far(BasicPalindromicTree<3, -1>(vector<int>{-1, 0, -1, 1}), "dense"); far(BasicPalindromicTreeLite<3, -1>(vector<int>{-1, 0, -1, 1}), "Lite dense");
    exhaustive(mode);
    randomCases(mode);
    medium(mode);
    large(mode);
    printing();
    cout << "PASS palindromictree seed=" << test_seed << " cases=" << cases << " checks=" << checks << '\n';}
