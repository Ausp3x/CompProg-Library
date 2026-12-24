#include "../../07-Strings/010-suffixautomaton.hpp"
#include "../../07-Strings/010-suffixautomaton_lite.hpp"
#include "../../07-Strings/007-suffixarray.hpp"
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
template<typename Op> void expectEqual(lll actual, lll expected, const Op &op) {
    ++checks;
    if (actual == expected) { return; }
    cerr << "FAIL seed=" << test_seed << " smallest known reproducer=" << context << " operation=" << label(op)
         << " expected=" << lng(expected) << " actual=" << lng(actual) << '\n';
    std::exit(1);}
string show(string_view s) {
    string res;
    for (char c : s) { res += 32 <= c && c < 127 ? string(1, c) : "\\x" + std::to_string(uint8_t(c)); }
    return '"' + res + '"';}
lng countOccurrences(const string &s, const string &w) {
    lng res = 0;
    for (int i = 0; i + int(w.size()) <= int(s.size()); ++i) { res += s.compare(i, w.size(), w) == 0; }
    return res;}

// The operations only the full type has, on the substrings occ (starts of each), their sorted list keys and the counts per.
template<typename Sam>
void verifyWhole(const Sam &sam, const string &s, const string &alphabet, const vector<string> &probes, map<string, vector<int>> &occ,
                 const vector<string> &keys, const vector<lng> &per) {
    int n = int(s.size());
    for (int x : {-1000, -1, Sam::A, Sam::A + 97, 353}) { expectEqual(sam.step(0, x), -1, [&] { return "step out-of-range code " + std::to_string(x); }); }
    for (int x = 0; x < Sam::A; ++x) {
        string w(1, char(x + (Sam::A == 256 ? 0 : int(alphabet[0]))));
        expectEqual(sam.step(0, x), occ.count(w) ? sam.findNode(w) : -1, [&] { return "step code " + std::to_string(x); });}
    expectEqual(sam.minimalLength(0), 0, "root minimalLength");
    expectEqual(sam.endposSize(0), n + 1, "root endposSize");
    expectEqual(sam.lastOccurrence(""), n, "empty lastOccurrence");
    vector<int> all(n + 1);
    iota(all.begin(), all.end(), 0);
    check(sam.occurrences("") == all, "empty occurrences");
    vector<string> multi;
    for (auto &[w, starts] : occ) { multi.insert(multi.end(), starts.size(), w); }
    expectEqual(lng(multi.size()), lng(n) * (n + 1) / 2, "multiset size");
    for (int k = 0; k < int(multi.size()); ++k) {
        auto [start, len] = sam.kthSubstring(k);
        check(len > 0 && s.substr(start, len) == multi[k] && start == occ[multi[k]][0], [&] { return "kthSubstring k=" + std::to_string(k); });}
    check(sam.kthSubstring(-1) == pair<int, int>{-1, 0} && sam.kthSubstring(lng(multi.size())) == pair<int, int>{-1, 0}, "kthSubstring out of range");
    vector<string> walked;
    check(sam.lexicographicWalk([&](string_view w, int u) {
        check(u == sam.findNode(w), "lexicographicWalk state");
        walked.emplace_back(w);
        return true;}), "lexicographicWalk complete");
    check(walked == keys, "lexicographicWalk order");
    for (int stop = 0; stop < min<int>(3, int(keys.size())); ++stop) {
        int seen = 0;
        check(!sam.lexicographicWalk([&](string_view, int) { return seen++ < stop; }) && seen == stop + 1, "lexicographicWalk early stop");}
    for (const string &t : probes) {
        auto ms = sam.matchingStatistics(t);
        expectEqual(lng(ms.size()), lng(t.size()), "matchingStatistics size");
        int best = 0, at = 0;
        for (int j = 0; j < int(t.size()); ++j) {
            int len = 0;
            while (len <= j && occ.count(t.substr(j - len, len + 1))) { ++len; }
            expectEqual(ms[j], len, [&] { return "matchingStatistics " + show(t) + " j=" + std::to_string(j); });
            if (len > best) { best = len; at = j - len + 1; }}
        tuple<int, int, int> expected{0, 0, 0};
        if (best) { expected = {occ[t.substr(at, best)][0], at, best}; }
        check(sam.longestCommonSubstring(t) == expected, [&] { return "longestCommonSubstring " + show(t); });
        set<string> rotations;
        for (int i = 0; i < int(t.size()); ++i) { rotations.insert(t.substr(i) + t.substr(0, i)); }
        lng count = t.empty() ? n + 1 : 0;
        for (const string &r : rotations) { count += countOccurrences(s, r); }
        expectEqual(sam.cyclicShiftOccurrences(t), count, [&] { return "cyclicShiftOccurrences " + show(t); });}
    string absent;
    for (int len = 1; absent.empty(); ++len) {
        vector<string> words{""};
        for (int step = 0; step < len; ++step) {
            vector<string> longer;
            for (auto &w : words) {
                for (char c : alphabet) { longer.push_back(w + c); }}
            words.swap(longer);}
        for (auto &w : words) {
            if (!occ.count(w)) { absent = w; break; }}}
    check(sam.shortestAbsentString() == absent, [&] { return "shortestAbsentString expected=" + show(absent) + " actual=" + show(sam.shortestAbsentString()); });
    auto tree = sam.suffixLinkTree();
    expectEqual(lng(tree.size()), lng(sam.nodes.size()), "suffixLinkTree size");
    lng edges = 0;
    for (int u = 0; u < int(tree.size()); ++u) {
        check(std::is_sorted(tree[u].begin(), tree[u].end()), "suffixLinkTree children sorted");
        for (int v : tree[u]) { ++edges; check(sam.nodes[v].link == u && sam.nodes[u].len < sam.nodes[v].len, "suffixLinkTree edge"); }}
    expectEqual(edges, lng(sam.nodes.size()) - 1, "suffixLinkTree edge count");
    expectEqual(lng(per.size()), n + 1, "distinctSubstringsOnline size");
    for (int i = 0; i <= n; ++i) {
        set<string> prefix;
        for (int l = 0; l < i; ++l) {
            for (int r = l + 1; r <= i; ++r) { prefix.insert(s.substr(l, r - l)); }}
        expectEqual(per[i], lng(prefix.size()), [&] { return "distinctSubstringsOnline i=" + std::to_string(i); });}}
// Whether Sam is the full type: the Lite form lacks the operations checked under it, and distinctSubstrings needs its build().
template<typename Sam> constexpr bool whole = requires(Sam a) { a.built; };
// Every check below uses direct substring enumeration over s.
template<typename Sam> void verify(const string &s, const string &alphabet, const vector<string> &probes) {
    ++cases;
    context = show(s);
    int n = int(s.size());
    Sam online;
    for (int i = 0; i < n; ++i) {
        online.extend(s[i]);
        set<string> prefix;
        for (int l = 0; l <= i; ++l) {
            for (int r = l + 1; r <= i + 1; ++r) { prefix.insert(s.substr(l, r - l)); }}
        if constexpr (!whole<Sam>) { online.build(); }
        expectEqual(online.distinctSubstrings(), lng(prefix.size()), [&] { return "online distinct prefix=" + std::to_string(i + 1); });
        expectEqual(online.firstOccurrence(s.substr(0, i + 1)), 0, "online first occurrence");}
    if constexpr (whole<Sam>) { check(!online.built, "extend clears built"); }
    online.build();
    Sam sam(s);
    check(sam.nodes.size() == online.nodes.size(), "online versus build(string_view)");
    map<string, vector<int>> occ;
    for (int i = 0; i < n; ++i) {
        for (int len = 1; i + len <= n; ++len) { occ[s.substr(i, len)].push_back(i); }}
    expectEqual(sam.nodes[sam.last].len, n, "size");
    expectEqual(sam.distinctSubstrings(), lng(occ.size()), "distinctSubstrings");
    lll total = 0;
    for (auto &[w, starts] : occ) { total += lll(w.size()); }
    if constexpr (whole<Sam>) {
        check(sam.built && online.built && sam.size() == n, "built and size");
        expectEqual(sam.totalSubstringLength(), total, "totalSubstringLength");}
    map<int, vector<int>> lengths;
    map<vector<int>, int> classes;
    for (auto &[w, starts] : occ) {
        int u = sam.findNode(w), m = int(w.size());
        check(u > 0 && sam.isSubstring(w), [&] { return "findNode/isSubstring present " + show(w); });
        expectEqual(sam.occurrenceCount(w), lng(starts.size()), [&] { return "occurrenceCount " + show(w); });
        expectEqual(sam.firstOccurrence(w), starts[0], [&] { return "firstOccurrence " + show(w); });
        if constexpr (whole<Sam>) {
            expectEqual(sam.lastOccurrence(w), starts.back(), [&] { return "lastOccurrence " + show(w); });
            check(sam.occurrences(w) == starts, [&] { return "occurrences " + show(w); });
            expectEqual(sam.endposSize(u), lng(starts.size()), [&] { return "endposSize " + show(w); });}
        expectEqual(online.occurrenceCount(w), lng(starts.size()), "online occurrenceCount");
        lengths[u].push_back(m);
        vector<int> ends;
        for (int i : starts) { ends.push_back(i + m - 1); }
        auto [it, fresh] = classes.insert({ends, u});
        check(it->second == u, [&] { return "equal endpos share a state " + show(w); });}
    expectEqual(lng(sam.nodes.size()), lng(classes.size()) + 1, "one state per endpos class plus root");
    for (auto &[u, ls] : lengths) {
        expectEqual(*std::max_element(ls.begin(), ls.end()), sam.nodes[u].len, "Node len is the longest member");
        int link = sam.nodes[u].link, shortest = *std::min_element(ls.begin(), ls.end());
        if constexpr (whole<Sam>) { expectEqual(sam.minimalLength(u), shortest, "minimalLength"); }
        expectEqual(lng(ls.size()), sam.nodes[u].len - shortest + 1, "state lengths contiguous");
        check(link >= 0 && sam.nodes[link].len == shortest - 1, "Node link length");}
    expectEqual(sam.findNode(""), 0, "empty pattern state");
    expectEqual(sam.occurrenceCount(""), n + 1, "empty occurrenceCount");
    expectEqual(sam.firstOccurrence(""), 0, "empty firstOccurrence");
    for (const string &p : probes) {
        bool present = s.find(p) != string::npos;
        check(sam.isSubstring(p) == present, [&] { return "isSubstring probe " + show(p); });
        if (!present) {
            check(sam.findNode(p) == -1 && sam.occurrenceCount(p) == 0 && sam.firstOccurrence(p) == -1, [&] { return "absent pattern " + show(p); });
            if constexpr (whole<Sam>) { check(sam.lastOccurrence(p) == -1 && sam.occurrences(p).empty(), [&] { return "absent occurrences " + show(p); }); }}}
    vector<string> keys;
    for (auto &[w, starts] : occ) { keys.push_back(w); }
    for (int k = 0; k < int(keys.size()); ++k) {
        auto [start, len] = sam.kthSubstringDistinct(k);
        check(len > 0 && s.substr(start, len) == keys[k] && start == occ[keys[k]][0], [&] { return "kthSubstringDistinct k=" + std::to_string(k); });}
    check(sam.kthSubstringDistinct(-1) == pair<int, int>{-1, 0} && sam.kthSubstringDistinct(lng(keys.size())) == pair<int, int>{-1, 0}, "kthSubstringDistinct out of range");
    auto per = distinctSubstringsOnline(s);
    check(distinctSubstringsOnlineLite(s) == per, "distinctSubstringsOnlineLite");
    if constexpr (whole<Sam>) { verifyWhole(sam, s, alphabet, probes, occ, keys, per); }}

ulng rng_state;
ulng nextRandom() {
    rng_state += 0x9e3779b97f4a7c15ULL;
    ulng z = rng_state;
    z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
    z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
    return z ^ (z >> 31);}
string randomString(int n, const string &alphabet) {
    string res(n, ' ');
    for (char &c : res) { c = alphabet[nextRandom() % alphabet.size()]; }
    return res;}
vector<string> probesFor(const string &s, const string &alphabet) {
    vector<string> res{"", s, s + alphabet[0], string(1, alphabet.back()) + s, string(1, char(alphabet.back() + 1)), string(1, char(alphabet[0] - 1))};
    for (int k = 0; k < 6; ++k) { res.push_back(randomString(int(nextRandom() % (s.size() + 3)), alphabet)); }
    for (int k = 0; k < 4 && !s.empty(); ++k) {
        int l = int(nextRandom() % s.size()), len = 1 + int(nextRandom() % (s.size() - l));
        string w = s.substr(l, len);
        rotate(w.begin(), w.begin() + nextRandom() % w.size(), w.end());
        res.push_back(w);}
    return res;}
void small(const string &mode) {
    int limit = mode == "quick" ? 5 : mode == "full" ? 7 : 8;
    string abc = "abc", full = "abcdefghijklmnopqrstuvwxyz";
    vector<string> words{""};
    for (int len = 0; len <= limit; ++len) {
        for (auto &w : words) {
            verify<SuffixAutomatonDense<3, 'a'>>(w, abc, probesFor(w, abc));
            verify<SuffixAutomaton>(w, string(1, '\0') + abc, probesFor(w, abc));
            verify<SuffixAutomatonLite>(w, abc, probesFor(w, abc)); verify<SuffixAutomatonDenseLite<3, 'a'>>(w, abc, probesFor(w, abc));
            if (len <= 3) { verify<SuffixAutomatonDense<>>(w, full, probesFor(w, abc)); }}
        vector<string> longer;
        for (auto &w : words) {
            for (char c : abc) { longer.push_back(w + c); }}
        words.swap(longer);}
    cout << "PASS exhaustive ternary texts through length " << limit << " (dense S=3, map, dense S=26)\n";}
void randomCases(const string &mode) {
    int rounds = mode == "quick" ? 60 : mode == "full" ? 600 : 3000;
    string bytes;
    for (int c = 0; c < 256; ++c) { bytes.push_back(char(c)); }
    for (int r = 0; r < rounds; ++r) {
        int n = int(nextRandom() % 26);
        string bin = randomString(n, "ab");
        verify<SuffixAutomatonDense<2, 'a'>>(bin, "ab", probesFor(bin, "ab"));
        string tri = randomString(n, "xyz");
        verify<SuffixAutomatonDense<3, 'x'>>(tri, "xyz", probesFor(tri, "xyz"));
        string wide = randomString(n % 14, string("\0\x01\x7f\x80\xff", 5));
        string order;
        for (int c = 0; c < 256; ++c) { order.push_back(char(c)); }
        verify<SuffixAutomaton>(wide, order, probesFor(wide, string("\0\x01\x7f\x80\xff", 5)));
        verify<SuffixAutomatonLite>(wide, order, probesFor(wide, string("\0\x01\x7f\x80\xff", 5)));
        verify<SuffixAutomatonDenseLite<3, 'x'>>(tri, "xyz", probesFor(tri, "xyz"));}
    SuffixAutomaton all(bytes + bytes.substr(0, 3));
    string expected;
    for (int x = 0; x < 256 && expected.empty(); ++x) {
        for (int y = 0; y < 256 && expected.empty(); ++y) {
            string w{char(x), char(y)};
            if ((bytes + bytes.substr(0, 3)).find(w) == string::npos) { expected = w; }}}
    context = "all 256 bytes";
    check(all.shortestAbsentString() == expected, "shortestAbsentString needs two bytes");
    set<string> every;
    string t = bytes + bytes.substr(0, 3);
    for (int i = 0; i < int(t.size()); ++i) {
        for (int len = 1; i + len <= int(t.size()); ++len) { every.insert(t.substr(i, len)); }}
    expectEqual(all.distinctSubstrings(), lng(every.size()), "all bytes distinct count");
    cout << "PASS random binary/ternary/byte texts rounds=" << rounds << '\n';}
// Independent oracle: suffix array distinct count n(n+1)/2 - sum(lcp) and k-th distinct substring by rank scanning.
void large(const string &mode) {
    int n = mode == "quick" ? 3000 : mode == "full" ? 200000 : 700000;
    vector<string> texts{string(n, 'a'), randomString(n, "ab"), randomString(n, "abcdefghijklmnopqrstuvwxyz")};
    string fib = "a", prev = "b";
    while (int(fib.size()) < n) { string next = fib + prev; prev = fib; fib = next; }
    texts.push_back(fib.substr(0, n));
    for (const string &s : texts) {
        ++cases;
        context = "large n=" + std::to_string(n) + " prefix=" + show(s.substr(0, 8));
        SuffixAutomaton sam(s);
        SuffixAutomatonDense<> dense(s);
        SuffixAutomatonLite lite(s);
        SuffixArray sa(s, false);
        lng distinct = lng(n) * (n + 1) / 2;
        lll total = lll(n) * (n + 1) * (n + 2) / 6;
        for (int i = 0; i + 1 < n; ++i) {
            distinct -= sa.lcp[i];
            total -= lll(sa.lcp[i]) * (sa.lcp[i] + 1) / 2;}
        expectEqual(sam.distinctSubstrings(), distinct, "large distinct versus suffix array");
        expectEqual(dense.distinctSubstrings(), distinct, "large dense distinct");
        expectEqual(sam.totalSubstringLength(), total, "large total length versus suffix array");
        for (int probe = 0; probe < 20; ++probe) {
            lng k = lng(nextRandom() % ulng(distinct));
            lng left = k;
            int start = -1, len = 0;
            for (int i = 0; i < n; ++i) {
                int before = i ? sa.lcp[i - 1] : 0, fresh = n - sa.sa[i] - before;
                if (left < fresh) { start = sa.sa[i]; len = before + int(left) + 1; break; }
                left -= fresh;}
            auto [got_start, got_len] = sam.kthSubstringDistinct(k);
            check(got_len == len && s.compare(got_start, len, s, start, len) == 0, [&] { return "large kthSubstringDistinct k=" + std::to_string(k); });
            check(dense.kthSubstringDistinct(k) == pair<int, int>{got_start, got_len}, "large dense kth");
            check(lite.kthSubstringDistinct(k) == pair<int, int>{got_start, got_len}, "large Lite kth");
            int l = int(nextRandom() % n), m = 1 + int(nextRandom() % min(12, n - l));
            string p = s.substr(l, m);
            auto [lo, hi] = sa.patternRange(p);
            expectEqual(sam.occurrenceCount(p), hi - lo, "large occurrenceCount");
            check(lite.occurrenceCount(p) == hi - lo && lite.firstOccurrence(p) == sam.firstOccurrence(p), "large Lite occurrences");
            int first = n, last = -1;
            for (int i = lo; i < hi; ++i) { first = min(first, sa.sa[i]); last = max(last, sa.sa[i]); }
            expectEqual(sam.firstOccurrence(p), first, "large firstOccurrence");
            expectEqual(sam.lastOccurrence(p), last, "large lastOccurrence");
            if (hi - lo <= 1000) {
                vector<int> starts(sa.sa.begin() + lo, sa.sa.begin() + hi);
                sort(starts.begin(), starts.end());
                check(sam.occurrences(p) == starts, "large occurrences");}}
        expectEqual(sam.occurrenceCount(""), n + 1, "large empty count");
        if (s == string(n, 'a')) {
            expectEqual(sam.cyclicShiftOccurrences("aaa"), n - 2, "unary cyclic shifts");
            check(sam.shortestAbsentString() == string(1, '\0') && dense.shortestAbsentString() == "b", "unary absent");
            check(sam.kthSubstring(lng(n) * (n + 1) / 2 - 1) == pair<int, int>{0, n}, "unary last kthSubstring");}}
    cout << "PASS large unary/random/Fibonacci n=" << n << " against suffix array\n";}
int invalid(const string &probe) {
    SuffixAutomaton a;
    a.extend('a');
    if (probe == "dense-domain") { SuffixAutomatonDense<3, 'a'> d; d.extend('d'); }
    if (probe == "unbuilt-count") { a.occurrenceCount("a"); }
    if (probe == "lite-dense-domain") { SuffixAutomatonDenseLite<3, 'a'>().extend('d'); }
    if (probe == "lite-unbuilt-count") { SuffixAutomatonLite b; b.extend('a'); b.occurrenceCount("a"); }
    if (probe == "lite-unbuilt-kth") { SuffixAutomatonLite b; b.extend('a'); b.kthSubstringDistinct(0); }
    if (probe == "unbuilt-last") { a.lastOccurrence("a"); }
    if (probe == "unbuilt-occurrences") { a.occurrences("a"); }
    if (probe == "unbuilt-endpos") { a.endposSize(1); }
    if (probe == "unbuilt-kth") { a.kthSubstringDistinct(0); }
    if (probe == "unbuilt-kth-multi") { a.kthSubstring(0); }
    if (probe == "unbuilt-cyclic") { a.cyclicShiftOccurrences("a"); }
    if (probe == "unbuilt-absent") { a.shortestAbsentString(); }
    if (probe == "stale-after-extend") { SuffixAutomaton b("ab"); b.extend('c'); b.occurrenceCount("c"); }
    return 0;}
// Printing (05-testing.md, Coverage).
void printing() {
    auto same = [](const string &what, const string &actual, const string &expected) {
        if (actual != expected) { cerr << "FAIL printing " << what << " expected=\n" << expected << "\nactual=\n" << actual << '\n'; std::exit(1); }};
    auto run = [&]<typename Automaton>(Automaton a, const string &name) {
        same(name + " empty graph", viewOf<GraphRecorder>(a), "0 len: 0\n"); same(name + " empty <<", printOf(a), "0 -1 -1"); same(name + " empty hook", viewOf(a), "nodes: {0 -1 -1}\nlast: 0\nbuilt: 0\n");
        a.extend('a'); a.extend('b'); a.extend('b');
        // States: root, a, ab, abb, and the clone b.
        string lines[]{"0 -1 -1 a 1 b 4", "1 0 0 b 2", "2 4 1 b 3", "3 4 2", "1 0 1 b 3"}, rows, list;
        for (int v = 0; v < 5; ++v) { rows += (v ? "\n" : "") + lines[v]; list += (v ? ", " : "") + lines[v]; }
        same(name + " <<", printOf(a), rows); same(name + " unbuilt hook", viewOf(a), "nodes: {" + list + "}\nlast: 3\nbuilt: 0\n");
        a.build();
        same(name + " hook", viewOf(a), "nodes: {" + list + "}\nlast: 3\nbuilt: 1\ncnt: {4, 1, 1, 1, 2}\nlast_end: {2, 0, 1, 2, 2}\n");
        same(name + " Node <<", printOf(a.nodes[1]), lines[1]);
        same(name + " Node hook", viewOf(a.nodes[1]), "len: 1\nlink: 0\nend: 0\nnext: {(b, 2)}\n");
        // Each state's suffix link, then its transitions.
        same(name + " graph", viewOf<GraphRecorder>(a), "0 len: 0\n1 len: 1\n2 len: 2\n3 len: 3\n4 len: 1\n0 -> 1 a\n0 -> 4 b\n1 -> 0\n1 -> 2 b\n"
             "2 -> 4\n2 -> 3 b\n3 -> 4\n4 -> 0\n4 -> 3 b\n");};
    SuffixAutomaton high("\xff");
    same("high byte hook", viewOf(high.nodes[0]), "len: 0\nlink: -1\nend: -1\nnext: {(\xff, 1)}\n");
    same("high byte graph", viewOf<GraphRecorder>(high), "0 len: 0\n1 len: 1\n0 -> 1 \xff\n1 -> 0\n");
    same("Lite empty hook", viewOf(SuffixAutomatonLite()), "nodes: {{len: 0, link: -1, end: -1, next: {}}}\nlast: 0\ncnt: {1}\n");
    auto lite = [&](const auto &a, const string &name) {
        same(name + " hook", viewOf(a), "nodes: {{len: 0, link: -1, end: -1, next: {(a, 1), (b, 2)}}, {len: 1, link: 0, end: 0, next: {(b, 2)}}, "
             "{len: 2, link: 0, end: 1, next: {}}}\nlast: 2\ncnt: {3, 1, 1}\n");
        same(name + " graph", viewOf<GraphRecorder>(a), "0 len: 0\n1 len: 1\n2 len: 2\n0 -> 1 a\n0 -> 2 b\n1 -> 0\n1 -> 2 b\n2 -> 0\n");};
    lite(SuffixAutomatonLite("ab"), "Lite"); lite(SuffixAutomatonDenseLite<2>("ab"), "dense Lite");
    run(SuffixAutomaton(), "SuffixAutomaton"); run(SuffixAutomatonDense<3>(), "SuffixAutomatonDense");}

#ifdef NDEBUG
// Violated preconditions of the guards: bounded, and the later valid calls keep their answers.
void violated() {
    auto stale = [&]<typename Sam>(Sam a, const string &name) {
        a.extend('a');
        for (lng k = 0; k < 9; ++k) { check(a.kthSubstringDistinct(k) == pair<int, int>{-1, 0}, [&] { return name + " NDEBUG kthSubstringDistinct before build"; }); }
        if constexpr (requires { a.kthSubstring(1); }) { check(a.kthSubstring(1) == pair<int, int>{-1, 0}, [&] { return name + " NDEBUG kthSubstring before build"; }); }
        if constexpr (requires { a.occurrences("a"); a.built; }) { check(a.occurrences("a").empty() && a.occurrences("").empty(), [&] { return name + " NDEBUG occurrences before build"; }); }
        a.build();
        check(a.kthSubstringDistinct(0) == pair<int, int>{4, 1}, [&] { return name + " kthSubstringDistinct after build"; });};
    stale(SuffixAutomaton("bbbb"), "map"); stale(SuffixAutomatonDense<26>("bbbb"), "dense26"); stale(SuffixAutomatonLite("bbbb"), "Lite map");
    auto foreign = [&]<typename Sam>(Sam a, const string &name) {
        for (char c : {'A', '~', 'd'}) { a.extend(c); }
        check(a.occurrenceCount("a") == 2 && a.occurrenceCount("ab") == 1 && a.occurrenceCount("") == 4 && a.distinctSubstrings() == 5, [&] { return name + " NDEBUG foreign symbols"; });};
    foreign(SuffixAutomatonDense<3>("aba"), "dense"); foreign(SuffixAutomatonDenseLite<3>("aba"), "Lite dense");
    cout << "PASS NDEBUG stale queries and foreign symbols\n";}
#endif

int main(int argc, char **argv) {
    string mode = "full";
    for (int i = 1; i + 1 < argc; i += 2) {
        string arg = argv[i];
        if (arg == "--mode") { mode = argv[i + 1]; }
        else if (arg == "--seed") { test_seed = std::stoull(argv[i + 1]); }
        else if (arg == "--invalid") { return invalid(argv[i + 1]); }}
    rng_state = test_seed;
#ifdef NDEBUG
    violated();
#endif
    small(mode);
    randomCases(mode);
    large(mode);
    printing();
    cout << "PASS suffixautomaton seed=" << test_seed << " cases=" << cases << " checks=" << checks << '\n';}
