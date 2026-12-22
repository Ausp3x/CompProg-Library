#include "02-debug_test_support.hpp"
#include "../../01-Core/21-bitset.hpp"
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wshadow"
#include "../../02-Data Structures/000-monoids.hpp"
#include "../../02-Data Structures/003-segmenttree.hpp"
#include "../../02-Data Structures/018-persistentsegmenttree.hpp"
#include "../../02-Data Structures/021-lichao.hpp"
#pragma GCC diagnostic pop

void testViews() {
    check(Debug::all(2147483647), "2147483647", "all at the 32-bit maximum");
    check(Debug::all(std::numeric_limits<int>::min()), "-2147483648", "all at the 32-bit minimum");
    check(Debug::all(std::numeric_limits<lng>::min()), "-9223372036854775808", "all at the 64-bit minimum");
    check(Debug::all(vector<int>{INF32, -INF32}), "{1061109567, -1061109567}", "all of a range is exact");
    check(Debug::all(std::numeric_limits<double>::infinity()), "INF", "an infinite float has no other text");
    check(pair(Debug::all(INF32), INF32), "(1061109567, INF)", "all ends with its value");

    check(Debug::bin(5), "101", "bin");
    check(Debug::bin(0), "0", "bin zero");
    check(Debug::bin(5, 8), "00000101", "bin with a width");
    check(Debug::bin(5, 2), "101", "bin wider than its width");
    check(Debug::bin(int8_t(-2)), "11111110", "bin of a negative byte");
    check(Debug::bin(INF32), "111111001111110011111100111111", "bin shows the bits of INF");
    check(Debug::hex(255), "0xff", "hex");
    check(Debug::hex(0), "0x0", "hex zero");
    check(Debug::hex(Three), "0x3", "hex of an unscoped enum");
    check(Debug::hex(Tiny::Low), "0xfd", "hex of an enum in the width of its type");
    check(Debug::hex(Below), "0xfd", "hex of an unscoped enum in the width of its type");
    check(tuple(Tiny::Low, Below, Bool::Yes, Debug::hex(Bool::Yes)), "(-3, -3, 1, 0x1)", "enums of narrow types");
    check(Debug::bin(5, std::numeric_limits<int>::min()), "101", "a width below the digit count adds none");
    check(Debug::hex(10, 4), "0x000a", "hex width counts digits");
    check(Debug::hex(-1), "0xffffffff", "hex of -1");
    check(Debug::hex(std::numeric_limits<lng>::min()), "0x8000000000000000", "hex of the 64-bit minimum");
    check(Debug::hex(~ulll(0)), "0x" + string(32, 'f'), "hex of 128 bits");
    check(Debug::hex(lll(-1)), "0x" + string(32, 'f'), "hex of signed 128 bits");
    check(Debug::hex(map<int, pair<uint8_t, string>>{{10, {uint8_t(255), "x"}}}), "{0xa: (0xff, \"x\")}", "hex of keys and nested values");
    check(Debug::hex(vector<vector<int>>{{1, 255}, {16, 2}}), "{{ 0x1, 0xff},\n {0x10,  0x2}}", "hex numbers padded in rows");
    check(Debug::bin(vector<int>{1, 2, 3}, 2), "{01, 10, 11}", "bin of a range");
    check(Debug::hex(tuple(true, 'a', 1.5, Color::Red)), "(true, 'a', 1.5, 0x2)", "hex leaves other kinds alone");
    check(pair(Debug::hex(16), 16), "(0x10, 16)", "hex ends with its value");
    check(Debug::hex(pair(Debug::bin(3), 17)), "(11, 0x11)", "the inner base wins");

    check(Debug::indexed(vector<int>{5, 6}), "{0: 5, 1: 6}", "indexed vector");
    check(Debug::indexed(vector<int>{}), "{}", "indexed empty vector");
    check(Debug::indexed(string("ab")), "{0: 'a', 1: 'b'}", "indexed string by character");
    check(Debug::indexed("ab"), "{0: 'a', 1: 'b'}", "indexed literal by character");
    check(Debug::indexed(Debug::all(string("ab"))), "{0: 'a', 1: 'b'}", "indexed looks through all");
    check(Debug::indexed(Debug::all(string(1001, 'x'))), listed(0, 1001, "{", "}", [](int i) { return std::to_string(i) + ": 'x'"; }),
          "indexed all characters in full");
    check(Debug::indexed(Debug::hex(Debug::all(string("a")))), "{0: 'a'}", "indexed looks through two wrappers");
    const char *null = nullptr;
    check(Debug::indexed(null), "nullptr", "indexed null pointer");
    check(Debug::indexed(nullptr), "nullptr", "indexed nullptr");
    const char *letters = "ab";
    check(Debug::indexed(letters), "{0: 'a', 1: 'b'}", "indexed character pointer");
    check(Debug::indexed(map<int, int>{{7, 8}}), "{7: 8}", "indexed map keeps its keys");
    check(Debug::indexed(7), "7", "indexed scalar");
    check(Debug::indexed(vector<vector<int>>{{1, 20}, {3}}), "{ 0: { 1, 20},\n  1: { 3}}", "indexed rows");
    check(Debug::indexed(iotaVector(1001)), "{0: 0, 1: 1, 2: 2, ... 995 more ..., 998: 998, 999: 999, 1000: 1000}", "indexed over the limit");
    check(Debug::indexed(string(1001, 'x')), "{0: 'x', 1: 'x', 2: 'x', ... 995 more ..., 998: 'x', 999: 'x', 1000: 'x'}", "indexed characters over the limit");
    check(Debug::indexed(Fields<vector<int>>{{{"", {4, 5}}}}), "[0: 4, 1: 5]", "indexed library sequence");
    check(Debug::indexed(Debug::hex(vector<int>{10})), "{0: 0xa}", "indexed hex");
    check(Debug::indexed(Debug::all(vector<int>{INF32})), "{0: 1061109567}", "indexed all");

    vector<int> v{1};
    auto full = Debug::all(v);
    auto keyed = Debug::indexed(v);
    auto bits = Debug::hex(v);
    v.push_back(16);
    expectEq(Debug::to_string(full) + Debug::to_string(keyed) + Debug::to_string(bits), "{1, 16}{0: 1, 1: 16}{0x1, 0x10}", "helpers hold references");}

void testSlice() {
    check(Debug::slice(set<int>{1, 2, 3}, 0, 2), "{1, 2}", "a temporary set");
    check(Debug::slice(map<int, vector<int>>{{1, {4, 5}}, {2, {}}}, 0, 1), "{(1, {4, 5})}", "a temporary map gives pairs");
    check(Debug::slice(vector<std::list<int>>{{1, 2, 3}, {4}}, 0, 2, 1, 3), "{{2, 3},\n {}}", "lists inside a temporary");
    vector<int> a{0, 1, 2, 3, 4};
    auto part = Debug::slice(a, 1, 4);
    check(part, "{1, 2, 3}", "slice is half-open");
    a[2] = 20;
    check(part, "{1, 20, 3}", "slice keeps lvalue reference");
    check(Debug::slice(a, 2, 2), "{}", "slice empty");
    check(Debug::slice(a, 0, 1), "{0}", "slice singleton");
    check(Debug::slice(a, 9, 12), "{}", "slice beyond source");
#ifdef NDEBUG
    check(Debug::slice(std::views::iota(0, 5), 2, 0), "{}", "an inverted slice ends without assertions");
#endif
    check(Debug::slice(a, 3, std::numeric_limits<int>::max()), "{3, 4}", "slice end past the source");
    check(Debug::slice(vector<int>{}, 0, 0), "{}", "slice empty owned source");
    check(Debug::slice(vector<int>{5, 6, 7}, 1, 3), "{6, 7}", "slice temporary range");
    const vector<int> ca{0, 1, 2, 3};
    check(Debug::slice(ca, 1, 3), "{1, 2}", "slice const range");
    set<int> ordered{5, 3, 9};
    check(Debug::slice(ordered, 1, 3), "{5, 9}", "slice of a set");
    check(Debug::slice(string("abcd"), 1, 3), "{'b', 'c'}", "slice of a string is a range of characters");

    vector<vector<int>> mat{{1, 2, 3}, {4, 5, 6}, {7, 8, 9}};
    check(Debug::slice(mat, 0, 2, 1, 3), "{{2, 3},\n {5, 6}}", "slice 2D");
    check(Debug::slice(vector<vector<int>>{{1, 2}, {3, 4}}, 0, 2, 0, 1), "{{1},\n {3}}", "slice owns nested rvalue");
    vector<vector<vector<int>>> cube{{{1, 2}, {3, 4}}, {{5, 6}, {7, 8}}};
    check(Debug::slice(cube, 0, 2, 0, 1, 1, 2), "{{{2}},\n\n {{6}}}", "slice 3D");
    auto rows = std::views::iota(1, 4) | std::views::transform([](int x) { return vector<int>{x, x + 1}; });
    check(Debug::slice(rows, 0, 3, 1, 2), "{{2},\n {3},\n {4}}", "nested slice owns prvalue subranges");
    vector<bool> packed{true, false, true};
    check(Debug::slice(packed, 0, 2), "{true, false}", "packed bool slice proxies");
    vector<vector<bool>> grid{{true, false}};
    check(Debug::slice(grid, 0, 1, 0, 2), "{{true, false}}", "nested packed bool slice");
    check(Debug::indexed(Debug::slice(a, 3, 5)), "{0: 3, 1: 4}", "indexed slice counts from 0");}

void testTree() {
    const string WHOLE = "1: 5\n├─ 2: 3\n│  ├─ 4: 1\n│  └─ 5: 2\n└─ 3: 7";
    Forest<> f{{{0, "1", 5}, {1, "2", 3}, {2, "4", 1}, {2, "5", 2}, {1, "3", 7}}, 9};
    check(Debug::tree(f), WHOLE, "tree, the field left out");
    check(Debug::tree(f, 3), WHOLE, "exactly the levels it has");
    check(Debug::tree(f, 2), "1: 5\n├─ 2: 3 ... 2 more ...\n└─ 3: 7", "hidden descendants counted on their ancestor");
    check(Debug::tree(f, 1), "1: 5 ... 4 more ...", "one level");
    check(Debug::tree(f, 8, 2), "2: 3\n├─ 4: 1\n└─ 5: 2", "zoom on a vertex");
    check(Debug::tree(f, 1, 2), "2: 3 ... 2 more ...", "zoom on a vertex with levels");
    check(Debug::tree(f, 8, 3), "3: 7", "zoom on a leaf");
    check(Debug::tree(f, 8, 9), "<no nodes>", "zoom on a missing vertex");
    check(Debug::tree(Forest<>{}), "<no nodes>", "no nodes");
    check(Debug::tree(Forest<>{{{0, "a", 1}, {0, "b", 2}, {1, "c", 3}}}), "a: 1\nb: 2\n└─ c: 3", "forest roots without branches");
    check(Debug::tree(Forest<>{{{0, "a", 1}, {1, "b", 2}, {2, "c", 3}, {1, "d", 4}}}), "a: 1\n├─ b: 2\n│  └─ c: 3\n└─ d: 4", "back to an upper level");

    vector<tuple<int, string, int>> chain;
    for (int i = 0; i < 10; ++i) { chain.push_back({i, std::to_string(i), i}); }
    string deep = "0: 0";
    for (int i = 1; i < 8; ++i) { deep += "\n" + string(3 * (i - 1), ' ') + "└─ " + std::to_string(i) + ": " + std::to_string(i); }
    check(Debug::tree(Forest<>{chain}), deep + " ... 2 more ...", "8 levels by default");

    check(Debug::tree(Forest<vector<vector<int>>>{{{0, "a", {{1, 20}, {3}}}}}), "a: {{1, 20}, {3}}", "a line's value stays flat without padding");
    check(Debug::tree(Forest<Raw>{{{0, "a", {"x\ny"}}, {0, "b", {""}}}}), "a: x y\nb", "flat text, empty value left out");
    check(Debug::tree(Forest<Fields<string>>{{{0, "a", {{{"s", string(200, 'x')}}}}}}), "a: [s: \"" + string(200, 'x') + "\"]", "a long record stays flat");
    check(Debug::tree(Forest<>{{{0, "a", INF32}}}), "a: INF", "INF in a line");

    // a root with n children: 1000 nodes print in full, 1001 are cut
    auto star = [](int n) {
        Forest<> res{{{0, "r", 0}}};
        for (int i = 1; i <= n; ++i) { res.nodes.push_back({1, std::to_string(i), i}); }
        return res;};
    string full = "r: 0";
    for (int i = 1; i < 1000; ++i) { full += (i < 999 ? "\n├─ " : "\n└─ ") + std::to_string(i) + ": " + std::to_string(i); }
    check(Debug::tree(star(999)), full, "1000 nodes in full");
    check(Debug::tree(star(1000)), "r: 0\n├─ 1: 1\n├─ 2: 2\n├─ 3: 3\n├─ ... 994 more ...\n├─ 998: 998\n├─ 999: 999\n└─ 1000: 1000", "1001 nodes");
    // the short run stands before the cut one and holds 6 nodes, then 7
    auto twoRuns = [&](int k) {
        Forest<> res{{{0, "a", 0}}};
        for (int i = 1; i <= k; ++i) { res.nodes.push_back({1, "x", i}); }
        for (auto [d, label, x] : star(1000).nodes) { res.nodes.push_back({d, label, x}); }
        return Debug::to_string(Debug::tree(res));};
    require(twoRuns(6).starts_with("a: 0\n├─ x: 1\n├─ x: 2\n├─ x: 3\n├─ x: 4\n├─ x: 5\n└─ x: 6\nr: 0\n├─ 1: 1\n"), "a run of 6 nodes stays whole");
    require(twoRuns(7).starts_with("a: 0\n├─ x: 1\n├─ x: 2\n├─ x: 3\n├─ ... 1 more ...\n├─ x: 5\n├─ x: 6\n└─ x: 7\nr: 0\n"), "a run of 7 nodes is cut");}

void testZoom() {
    Forest<> tagged{{{0, "version", 1}, {1, "[0, 8)", 1}, {2, "[0, 4)", 1}, {3, "tag", 2}, {2, "tag", 2}, {2, "[4, 8)", 3}}};
    check(Debug::tree(tagged, 8, 5, 6), "version: 1\n└─ [4, 8): 3", "a line below a range is no head");
    Forest<> fields{{{0, "version", 1}, {1, "size", 5}, {1, "[0, 8)", 1}, {2, "[0, 4)", 2}}};
    check(Debug::tree(fields, 8, 0, 2), "version: 1\n└─ [0, 4): 2", "a line beside the ranges leaves the head above");
    Forest<> twice{{{0, "version", 1}, {1, "[0, 8)", 1}, {1, "part", 5}, {2, "[0, 8)", 2}, {1, "[0, 8)", 3}}};
    check(Debug::tree(twice, 8, 0, 2), "version: 1\n└─ [0, 8): 1\npart: 5\n└─ [0, 8): 2\nversion: 1\n└─ [0, 8): 3",
          "each range under the innermost line above it");
    Forest<> back{{{0, "A", 1}, {1, "[0, 4)", 2}, {1, "B", 3}, {2, "C", 4}, {3, "[0, 4)", 5}, {1, "[0, 4)", 6}}};
    check(Debug::tree(back, 8, 0, 2), "A: 1\n└─ [0, 4): 2\nC: 4\n└─ [0, 4): 5\nA: 1\n└─ [0, 4): 6", "an outer line is drawn again after an inner one");
    Forest<> wide{{{0, "[0, 2000)", 0}, {1, "[0, 1601)", 0}}};
    for (int i = 0; i < 1001; i++) { wide.nodes.push_back({2, "[" + std::to_string(i) + ", " + std::to_string(i + 1) + ")", i}); }
    wide.nodes.push_back({2, "[1500, 1600)", 7});
    string expected = "[1500, 1600): 7";
    for (int i = 0; i < 10; i++) {
        wide.nodes.push_back({3, "x", i});
        expected += (i < 9 ? "\n├─ x: " : "\n└─ x: ") + std::to_string(i);}
    check(Debug::tree(wide, 8, 1500, 1600), expected, "nodes outside the zoom do not count");
    // version 1 has a line "tag" beside its ranges and a label that only starts like a range
    Forest<> f{{{0, "version", 0}, {1, "[0, 8)", 10}, {2, "[0, 4)", 11}, {3, "[0, 2)", 12}, {3, "[2, 4)", 13}, {2, "[4, 8)", 14},
                {0, "version", 1}, {1, "[0, 8)", 20}, {2, "tag", 5}, {2, "[0, 4)", 21}, {3, "[2, 4)", 22}, {2, "[4, 8) x", 23},
                {0, "version", 2}, {1, "[4, 8)", 30}, {0, "version", 3}, {1, "[-4, 8)", 40}}};
    check(Debug::tree(f, 8, 2, 4), "version: 0\n└─ [2, 4): 13\nversion: 1\n└─ [2, 4): 22\nversion: 3\n└─ [-4, 8): 40",
          "smallest range of each version under its version");
    check(Debug::tree(f, 8, 1, 3), "version: 0\n└─ [0, 4): 11\n   ├─ [0, 2): 12\n   └─ [2, 4): 13\nversion: 1\n└─ [0, 4): 21\n   └─ [2, 4): 22\n"
          "version: 3\n└─ [-4, 8): 40", "zoom across a border keeps the subtree");
    check(Debug::tree(f, 1, 1, 3), "version: 0\n└─ [0, 4): 11 ... 2 more ...\nversion: 1\n└─ [0, 4): 21 ... 1 more ...\nversion: 3\n└─ [-4, 8): 40",
          "levels count from the zoomed node");
    check(Debug::tree(f, 8, 5, 6), "version: 0\n└─ [4, 8): 14\nversion: 1\n└─ [0, 8): 20\n   ├─ tag: 5\n   ├─ [0, 4): 21\n   │  └─ [2, 4): 22\n"
          "   └─ [4, 8) x: 23\nversion: 2\n└─ [4, 8): 30\nversion: 3\n└─ [-4, 8): 40", "lines that are no range stay below a zoomed node");
    check(Debug::tree(f, 8, -3, -1), "version: 3\n└─ [-4, 8): 40", "negative ranges");
    check(Debug::tree(f, 8, 0, 9), "<no nodes>", "no range holds the zoom");
    check(Debug::tree(Forest<>{{{0, "[0, 4)", 1}, {1, "[0, 2)", 2}, {1, "[2, 4)", 3}}}, 8, 2, 4), "[2, 4): 3", "zoom without a head line");}

void testHeapAndRooted() {
    int n = 1000000;
    vector<vector<int>> path(n);
    for (int i = 0; i + 1 < n; i++) { path[i].push_back(i + 1); path[i + 1].push_back(i); }
    check(Debug::tree(Debug::rooted(path), 2), "0\n└─ 1 ... 999998 more ...", "a long path needs no recursion");
    check(Debug::rooted(vector<vector<int>>{{1}, {0}}), "[0, 1]", "nodes without a value print their label alone");
    vector<int> one{0, 5, 3, 7, 1, 2}, zero{5, 3, 7, 1, 2};
    check(Debug::tree(Debug::heap(one)), "1: 5\n├─ 2: 3\n│  ├─ 4: 1\n│  └─ 5: 2\n└─ 3: 7", "heap from 1");
    check(Debug::tree(Debug::heap(zero, 0)), "0: 5\n├─ 1: 3\n│  ├─ 3: 1\n│  └─ 4: 2\n└─ 2: 7", "heap from 0");
    check(Debug::heap(one), "[1: 5, 2: 3, 4: 1, 5: 2, 3: 7]", "heap as fields in preorder");
    check(Debug::tree(Debug::heap(vector<int>{4})), "<no nodes>", "heap from 1 without a root");
    check(Debug::tree(Debug::heap(vector<int>{}, 0)), "<no nodes>", "empty heap");
    int raw[] = {0, 1, 2};
    check(Debug::tree(Debug::heap(raw)), "1: 1\n└─ 2: 2", "heap over a C array");

    vector<vector<int>> g{{1, 2}, {0, 3}, {0}, {1}, {}};
    check(Debug::tree(Debug::rooted(g)), "0\n├─ 1\n│  └─ 3\n└─ 2", "rooted tree");
    check(Debug::tree(Debug::rooted(g, 1)), "1\n├─ 0\n│  └─ 2\n└─ 3", "rooted elsewhere");
    check(Debug::tree(Debug::rooted(g, 4)), "4", "isolated root");
    check(Debug::tree(Debug::rooted(g), 8, 1), "1\n└─ 3", "zoom on a rooted vertex");
    check(Debug::tree(Debug::rooted(vector<vector<int>>{{0, 1, 1, 2}, {2, 0}, {0, 1}})), "0\n└─ 1\n   └─ 2", "loops, repeated and back edges skipped");
    vector<vector<pair<int, lng>>> w{{{1, 5}, {2, INF64}}, {{0, 5}}, {{0, INF64}}};
    check(Debug::tree(Debug::rooted(w)), "0\n├─ 1: 5\n└─ 2: INF", "labels of a weighted tree");
    struct Edge { int to; lng w; };
    check(Debug::tree(Debug::rooted(vector<vector<Edge>>{{{1, 5}, {2, 7}}, {}, {}})), "0\n├─ 1: 5\n└─ 2: 7", "edges as structs");}

string dotOf(const auto &g, bool directed = true) {
    string file = (std::filesystem::temp_directory_path() / ("02-debug-" + std::to_string(getpid()) + ".dot")).string();
    expectEq(Debug::to_string(Debug::dot(g, file, directed)), "wrote " + file, "dot names its file");
    std::ifstream in(file);
    string res{std::istreambuf_iterator<char>(in), {}};
    in.close();
    std::filesystem::remove(file);
    return res;}

void testDot() {
    const string TWO = "  \"0\";\n  \"1\";\n", THREE = TWO + "  \"2\";\n";
    expectEq(dotOf(vector<vector<int>>{{1}, {0, 2}, {1}}, false), "graph {\n" + THREE + "  \"0\" -- \"1\";\n  \"1\" -- \"2\";\n}\n", "undirected edges once");
    expectEq(dotOf(vector<vector<int>>{{1}, {0}}), "digraph {\n" + TWO + "  \"0\" -> \"1\";\n  \"1\" -> \"0\";\n}\n", "a symmetric directed graph keeps both arrows");
    expectEq(dotOf(vector<vector<int>>{{1}, {2}, {}}, false), "graph {\n" + THREE + "  \"0\" -- \"1\";\n  \"1\" -- \"2\";\n}\n", "undirected edges listed from one end");
    expectEq(dotOf(vector<vector<int>>{{}, {0, 1, 1}, {2}}, false), "graph {\n" + THREE + "  \"1\" -- \"0\";\n  \"1\" -- \"1\";\n  \"2\" -- \"2\";\n}\n",
             "an undirected loop listed twice or once");
    expectEq(dotOf(vector<vector<int>>{{1}, {2}, {1}}), "digraph {\n" + THREE + "  \"0\" -> \"1\";\n  \"1\" -> \"2\";\n  \"2\" -> \"1\";\n}\n",
             "directed edges");
    expectEq(dotOf(vector<vector<int>>{{1, 1}, {0, 0}}, false), "graph {\n" + TWO + "  \"0\" -- \"1\";\n  \"0\" -- \"1\";\n}\n", "parallel edges");
    expectEq(dotOf(vector<vector<int>>{{1, 1}, {0}}, false), "graph {\n" + TWO + "  \"0\" -- \"1\";\n  \"0\" -- \"1\";\n}\n",
             "parallel edges, one listed from one end");
    expectEq(dotOf(vector<vector<int>>{}), "digraph {\n}\n", "empty graph");
    expectEq(dotOf(vector<vector<int>>{{}, {}}, false), "graph {\n" + TWO + "}\n", "vertices without edges");
    using Weighted = vector<vector<pair<int, int>>>;
    expectEq(dotOf(Weighted{{{1, 5}}, {{0, 5}}}, false), "graph {\n" + TWO + "  \"0\" -- \"1\" [label=\"5\"];\n}\n", "undirected weights");
    expectEq(dotOf(Weighted{{{1, 5}}, {{0, 6}}}, false), "graph {\n" + TWO + "  \"0\" -- \"1\" [label=\"5\"];\n  \"1\" -- \"0\" [label=\"6\"];\n}\n",
             "different labels are different edges");
    expectEq(dotOf(vector<vector<tuple<int, int, int>>>{{{1, INF32, 7}}, {}}), "digraph {\n" + TWO + "  \"0\" -> \"1\" [label=\"1061109567, 7\"];\n}\n",
             "several labels, exact");
    expectEq(dotOf(vector<map<char, int>>{{{'a', 1}, {'b', -1}}, {{'b', 0}}}),
             "digraph {\n" + TWO + "  \"0\" -> \"1\" [label=\"'a'\"];\n  \"1\" -> \"0\" [label=\"'b'\"];\n}\n", "automaton without its absent transitions");
    expectEq(dotOf(vector<int>{1, 2, -1}), "digraph {\n" + THREE + "  \"0\" -> \"1\";\n  \"1\" -> \"2\";\n}\n", "one target per vertex");
    expectEq(dotOf(map<int, int>{{3, 4}, {4, -1}}), "digraph {\n  \"3\";\n  \"4\";\n  \"3\" -> \"4\";\n}\n", "one target per named vertex, no label");
    expectEq(dotOf(map<string, vector<string>>{{"a\\", {"b"}}, {"b", {}}}), "digraph {\n  \"\\\"a\\\\\\\"\";\n  \"\\\"b\\\"\";\n  \"\\\"a\\\\\\\"\" -> \"\\\"b\\\"\";\n}\n",
             "names with quotes and backslashes");
    expectEq(dotOf(Forest<vector<int>>{{{0, "0", {1}}, {0, "1", {}}}, 2}), "digraph {\n" + TWO + "  \"0\" -> \"1\";\n}\n", "library nodes, fields left out");
    expectEq(dotOf(Fields<vector<int>>{{{"0", {1}}, {"1", {}}}}), "digraph {\n" + TWO + "  \"0\" -> \"1\";\n}\n", "library fields as vertices");
    vector<vector<int>> star(1002);
    for (int i = 1; i < 1002; ++i) { star[0].push_back(i); }
    string text = dotOf(star);
    require(std::count(text.begin(), text.end(), '\n') == 1002 + 1001 + 2 && text.find("more") == string::npos, "dot has no limit");}

void testLibraryHooks() {
    check(SegmentTree<Sum<int>>{4, 5, 6}, "[4, 5, 6]", "segment tree");
    check(SegmentTree<Sum<int>>(0), "[]", "empty segment tree");
    check(Debug::tree(SegmentTree<Sum<int>>{4, 5}), "<no nodes>", "a hook without nodes has no tree");
    check(vector<SegmentTree<Sum<int>>>{{4, 5}, {60}}, "{[ 4,  5],\n [60]}", "vector of segment trees");

    PersistentSegmentTree<Sum<lng>> per(vector<lng>{1, 2, 3});
    per.set(0, 1, 50);
    check(per, "[0: {1, 2, 3}, 1: {1, 50, 3}]", "persistent segment tree by version");
    check(Debug::tree(per), "0: {1, 2, 3}\n1: {1, 50, 3}", "persistent segment tree versions as roots");
    check(Debug::tree(per, 8, 1), "1: {1, 50, 3}", "zoom on a version");

    // -x + 10 wins at 4 and takes the root, 2 * x + 3 moves to [0, 4); the zero segment over [5, 7) splits into two leaves
    using Line = LiChaoTree<>::Line;
    LiChaoTree<> lc(0, 8);
    lc.addLine({2, 3}); lc.addLine({-1, 10});
    check(lc, "[functions: {[m: 2, b: 3], [m: -1, b: 10]}, [0, 8): 1, [0, 4): 0]", "Li Chao tree");
    check(Debug::tree(lc), "[0, 8): 1\n└─ [0, 4): 0", "Li Chao tree drawn");
    lc.addSegment(5, 7, {0, 0});
    check(lc, "[\n  functions: {[m: 2, b: 3], [m: -1, b: 10], [m: 0, b: 0]},\n  [0, 8): 1,\n  [0, 4): 0,\n  [4, 8): -1,\n  [4, 6): -1,\n"
          "  [5, 6): 2,\n  [6, 8): -1,\n  [6, 7): 2]", "Li Chao tree over 120 columns");
    check(Debug::tree(lc), "[0, 8): 1\n├─ [0, 4): 0\n└─ [4, 8): -1\n   ├─ [4, 6): -1\n   │  └─ [5, 6): 2\n   └─ [6, 8): -1\n      └─ [6, 7): 2", "Li Chao tree with a segment");
    check(Debug::tree(lc, 2, 5, 7), "[4, 8): -1\n├─ [4, 6): -1 ... 1 more ...\n└─ [6, 8): -1 ... 1 more ...", "Li Chao tree zoomed");
    check(Line{INF64, -1}, "[m: INF, b: -1]", "line of a Li Chao tree");

    PerLiChaoTree<> pl(0, 8);
    pl.addLine(pl.addLine(0, {2, 3}), {-1, 10});
    check(pl, "[functions: {[m: 2, b: 3], [m: -1, b: 10]}, version: 0, version: 1, [0, 8): 0, version: 2, [0, 8): 1, [0, 4): 0]", "persistent Li Chao tree");
    check(Debug::tree(pl), "version: 0\nversion: 1\n└─ [0, 8): 0\nversion: 2\n└─ [0, 8): 1\n   └─ [0, 4): 0", "persistent Li Chao tree drawn");
    check(Debug::tree(pl, 8, 1, 3), "version: 1\n└─ [0, 8): 0\nversion: 2\n└─ [0, 4): 0", "persistent Li Chao tree zoomed");

    check(Bitset("10110"), "10110", "Bitset through debugString");
    check(Bitset(), "", "empty Bitset");
    check(Bitset(1001), string(30, '0') + "... 941 more ..." + string(30, '0'), "Bitset of 1001 bits");}

// D: fn returns the line of its debug calls, which stands as @ in expected
void checkPrint(const std::function<int()> &fn, const string &expected, const string &label) {
    int line = 0;
    string actual = captureCerr([&]() { line = fn(); }), want;
    for (char c : expected) { want += c == '@' ? "[L" + std::to_string(line) + "]" : string(1, c); }
    expectEq(actual, want, label);}

void testPrint() {
    Debug::color = false;
    Debug::dep = 0;
    int x = 7;
    checkPrint([&]() { debug(x, string("bee"), vector<int>{1, 2}); return __LINE__; },
               "@ [x, string(\"bee\"), vector<int>{1, 2}]: 7 \"bee\" {1, 2}\n", "debug on one line");
    checkPrint([&]() { debug(); return __LINE__; }, "@ []:\n", "debug without arguments");
    vector<vector<int>> a{{1, 2}, {3, 4}};
    checkPrint([&]() { debug(a); return __LINE__; }, "@ [a]:\n{{1, 2},\n {3, 4}}\n", "a tall value starts on the next line");
    checkPrint([&]() { debug(x, a, "s"); return __LINE__; }, "@ [x, a, \"s\"]:\n7\n{{1, 2},\n {3, 4}}\n\"s\"\n",
               "beside a tall value each argument takes a line");
    checkPrint([&]() { debug(Debug::tree(Debug::heap(vector<int>{0, 1, 2}))); return __LINE__; },
               "@ [Debug::tree(Debug::heap(vector<int>{0, 1, 2}))]:\n1: 1\n└─ 2: 2\n", "a drawn tree");
    checkPrint([&]() {
        trace("t");
        debug(x); debug(a, x); return __LINE__;},
               ">> t\n  @ [x]: 7\n  @ [a, x]:\n  {{1, 2},\n   {3, 4}}\n  7\n<< t\n", "every line takes the trace indentation");
    Debug::color = true;
    checkPrint([&]() { debug(x); return __LINE__; }, "\033[1;31m@ [x]:\033[0m 7\n", "coloured prefix");
    checkPrint([&]() { debug(a); return __LINE__; }, "\033[1;31m@ [a]:\033[0m\n{{1, 2},\n {3, 4}}\n", "coloured prefix of a tall value");
    Debug::color = false;

    int evaluations = 0, line = 0;
    string expected;
    for (int i = 1; i <= 1000; ++i) { expected += "@ [++evaluations]: " + std::to_string(i) + "\n"; }
    checkPrint([&]() {
        for (int i = 0; i < 1003; ++i) { debug(++evaluations); line = __LINE__; }
        return line;}, expected + "@ [++evaluations]: printed 1000 times, the rest is suppressed\n", "one line prints 1000 times");
    require(evaluations == 1003, "suppressed calls still evaluate their arguments");
    require(Debug::calls.count.at(line) == 1003, "calls counted per line");
    Debug::calls.count.clear();
    expectEq(captureCerr([]() { Debug::Calls calls{{{3, 1000}, {12, 1001}, {15, 1234}}}; }),
             "[L12]: 1 prints suppressed\n[L15]: 234 prints suppressed\n", "suppressed prints reported at the end");

    evaluations = 0;
    captureCerr([&]() {
        int answer = true ? (debug(++evaluations), 7) : 0;
        require(answer == 7 && evaluations == 1, "debug expression once");
        bool skipped = false && (debug(++evaluations), true);
        require(!skipped && evaluations == 1, "debug short-circuit context");
        if (true) debug(++evaluations); else evaluations = 99;
        require(evaluations == 2, "debug dangling else context");});

    static_assert(std::is_same_v<decltype(debugv(x)), int&> && std::is_same_v<decltype(debugv(x + 1)), int>);
    static_assert(std::is_same_v<decltype(debugv(std::as_const(x))), const int&>);
    checkPrint([&]() { require(&debugv(x) == &x, "debugv returns the lvalue itself"); return __LINE__; }, "@ [x]: 7\n", "debugv prints");
    checkPrint([&]() { x = debugv(x * 2) + 1; return __LINE__; }, "@ [x * 2]: 14\n", "debugv in an expression");
    require(x == 15, "debugv returns its value");
    checkPrint([&]() { require(debugv(Custom::MoveOnly(4)).x == 4, "debugv moves an rvalue"); return __LINE__; },
               "@ [Custom::MoveOnly(4)]: 4\n", "debugv of a move-only value");
    captureCerr([&]() { require((debugv(vector<int>{1, 2}).size() == 2), "debugv with commas in braces"); });}

void testTracer() {
    Debug::dep = 0;
    expectEq(string(Debug::indent()), "", "indent zero");
    Debug::dep = 3;
    expectEq(string(Debug::indent()), string(6, ' '), "indent normal");
    Debug::dep = 100;
    expectEq(string(Debug::indent()), string(128, ' '), "indent clamp");
    Debug::dep = std::numeric_limits<int>::max();
    expectEq(string(Debug::indent()), string(128, ' '), "indent large without overflow");
    Debug::dep = -1;
    expectEq(string(Debug::indent()), "", "indent negative clamp");
    Debug::dep = 0;

    expectEq(captureCerr([]() {
        {
            Debug::Tracer t("scope");
            require(Debug::dep == 1, "tracer increments depth");
        }
        require(Debug::dep == 0, "tracer decrements depth");}), ">> scope\n<< scope\n", "direct tracer output");
    expectEq(captureCerr([]() {
        Debug::Tracer outer("outer");
        {
            Debug::Tracer inner("inner");
        }}), ">> outer\n  >> inner\n  << inner\n<< outer\n", "nested tracer output");
    expectEq(captureCerr([]() { trace("a"); trace("b"); }), ">> a\n  >> b\n  << b\n<< a\n", "two trace macros on one line");

    require(!std::is_copy_constructible_v<Debug::Tracer>, "Tracer must not be copy constructible");
    require(!std::is_copy_assignable_v<Debug::Tracer>, "Tracer must not be copy assignable");
    require(!std::is_move_constructible_v<Debug::Tracer>, "Tracer must not be move constructible");
    require(!std::is_move_assignable_v<Debug::Tracer>, "Tracer must not be move assignable");}

int main(int argc, char **argv) {
    if (argc > 1) {
        string which = argv[1];
        vector<vector<int>> g(2);
        if (which == "slice-negative-start") { Debug::slice(vector<int>{}, -1, 0); }
        if (which == "slice-inverted-range") { Debug::slice(vector<int>{}, 2, 1); }
        if (which == "tracer-depth") { Debug::dep = std::numeric_limits<int>::max(); Debug::Tracer t("invalid"); }
        if (which == "tree-empty-zoom") { Debug::tree(Forest<>{}, 8, 3, 3); }
        if (which == "tree-no-levels") { Debug::tree(Forest<>{}, 0); }
        if (which == "heap-root") { Debug::heap(g, 2); }
        if (which == "tree-depth-jump") { Debug::tree(Forest<>{{{0, "a", 0}, {2, "b", 0}}}); }
        if (which == "dot-scalar") { Debug::dot(7, "/dev/null"); }
        if (which == "heap-root-low") { Debug::heap(g, -1); }
        if (which == "rooted-neighbor") { Debug::tree(Debug::rooted(vector<vector<int>>{{1}})); }
        if (which == "rooted-root-low") { Debug::rooted(g, -1); }
        if (which == "rooted-root-high") { Debug::rooted(g, 2); }
        if (which == "dot-unwritable") { Debug::dot(g, "/nonexistent/debug.dot"); }
        return 0;}
    testViews();
    testSlice();
    testTree();
    testZoom();
    testHeapAndRooted();
    testDot();
    testLibraryHooks();
    testPrint();
    testTracer();
    pass();}
