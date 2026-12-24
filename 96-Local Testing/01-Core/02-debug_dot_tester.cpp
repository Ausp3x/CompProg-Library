#include "02-debug_dot_test_support.hpp"
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wshadow"
#include "../../02-Data Structures/000-monoids.hpp"
#include "../../02-Data Structures/003-segmenttree.hpp"
#pragma GCC diagnostic pop

void unwritten(const string &said, const string &why, const char *what) {
    expectEq(said, "no graph: " + why, what);
    require(!std::filesystem::exists(dotFile()), what);}

// hooks that take the recorder of debug alone, one with an entry per vertex, one with nodes
struct PlainGraph { vector<vector<int>> g; };
void debugView(const PlainGraph &x, Debug::Builder::View &out) { for (int v = 0; v < int(x.g.size()); ++v) { out(std::to_string(v), x.g[v]); } }
struct PlainNodes {};
void debugView(const PlainNodes&, Debug::Builder::View &out) { out.node(0, "0", 1); out.node(1, "1", 0); }
// a hook that passes on a value with nodes
struct Holder {
    vector<vector<int>> g;

    template<typename Out> friend void debugView(const Holder &x, Out &out) { out(Debug::rooted(x.g)); }
};
// a hook that is no template and reports nodes beside a value; an edge that prints as text
struct PlainSums {};
void debugView(const PlainSums&, Debug::Builder::View &out) { out(vector<int>{1, 0}); out.node(0, "[0, 2)", 1); }
struct TextEdge { int to, w; };
ostream &operator<<(ostream &os, const TextEdge &e) { return os << e.to << '(' << e.w << ')'; }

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
    expectEq(dotOf(Forest<>{{{0, "a", 5}, {1, "b", 6}, {2, "a", 7}, {1, "\"", 8}, {0, "c", INF32}}, 2}),
             "digraph {\n  \"0\" [label=\"a: 5\"];\n  \"1\" [label=\"b: 6\"];\n  \"2\" [label=\"a: 7\"];\n  \"3\" [label=\"\\\": 8\"];\n"
             "  \"4\" [label=\"c: INF\"];\n  \"0\" -> \"1\";\n  \"1\" -> \"2\";\n  \"0\" -> \"3\";\n}\n", "nodes as trees, equal labels apart, fields left out");
    expectEq(dotOf(Forest<>{{{0, "a", 5}, {1, "b", 6}}}, false), "graph {\n  \"0\" [label=\"a: 5\"];\n  \"1\" [label=\"b: 6\"];\n  \"0\" -- \"1\";\n}\n",
             "nodes without arrows");
    Weighted w{{{1, 5}, {2, 6}}, {{0, 5}}, {{0, 6}}};
    expectEq(dotOf(Debug::rooted(w, 0, vector<int>{7, 8, 9}), false), "graph {\n  \"0\" [label=\"0: 7\"];\n  \"1\" [label=\"1: (5, 8)\"];\n"
             "  \"2\" [label=\"2: (6, 9)\"];\n  \"0\" -- \"1\";\n  \"0\" -- \"2\";\n}\n", "a rooted tree with values");
    expectEq(dotOf(Fields<vector<int>>{{{"0", {1}}, {"1", {}}}}), "digraph {\n" + TWO + "  \"0\" -> \"1\";\n}\n", "library fields as vertices");
    expectEq(dotOf(Fields<vector<Debug::Text>>{{{"a", {}}, {"b", {{"a"}, {"b"}}}}}),
             "digraph {\n  \"a\";\n  \"b\";\n  \"b\" -> \"a\";\n  \"b\" -> \"b\";\n}\n", "fields with names as vertices");
    expectEq(dotOf(map<int, vector<int>>{{3, {5}}}), "digraph {\n  \"3\";\n  \"3\" -> \"5\";\n}\n", "a map may leave out a vertex");

    using Triples = vector<tuple<int, int, int>>;
    expectEq(dotOf(Debug::edges(Triples{{0, 1, 7}, {4, 2, INF32}}), false), "graph {\n  \"0\" -- \"1\" [label=\"7\"];\n  \"4\" -- \"2\" [label=\"1061109567\"];\n}\n",
             "a list of weighted edges");
    expectEq(dotOf(Debug::edges(vector<pair<int, int>>{{0, 1}, {1, 0}, {1, 1}}), false), "graph {\n  \"0\" -- \"1\";\n  \"1\" -- \"0\";\n  \"1\" -- \"1\";\n}\n",
             "each edge of a list is one edge");
    expectEq(dotOf(Debug::edges(vector<array<int, 3>>{{1, 2, 3}})), "digraph {\n  \"1\" -> \"2\" [label=\"3\"];\n}\n", "edges as arrays");
    expectEq(dotOf(Debug::edges(vector<Agg4>{{1, 2, 3, 4}})), "digraph {\n  \"1\" -> \"2\" [label=\"3, 4\"];\n}\n", "edges as structs, two labels");
    expectEq(dotOf(Debug::edges(Triples{})), "digraph {\n}\n", "no edges");
    check(Debug::edges(Triples{{0, 1, 7}}), "{(0, 1, 7)}", "a list of edges prints as itself");

    // wrappers for printing change nothing
    vector<vector<int>> path(11);
    for (int i = 0; i + 1 < 11; ++i) { path[i] = {i + 1}; }
    string plain = dotOf(path), list = dotOf(Debug::edges(Triples{{0, 1, 7}, {4, 2, INF32}})), heap = dotOf(Debug::heap(vector<int>{0, 3, 1, 2}));
    expectEq(dotOf(Debug::all(path)), plain, "all around a graph");
    expectEq(dotOf(Debug::indexed(path)), plain, "indexed around a graph");
    expectEq(dotOf(Debug::masks(Debug::all(path))), plain, "masks around all around a graph");
    expectEq(dotOf(Debug::bin(path)), plain, "bin around a graph");
    expectEq(dotOf(Debug::hex(path, 4)), plain, "hex around a graph");
    expectEq(dotOf(Debug::all(Debug::edges(Triples{{0, 1, 7}, {4, 2, INF32}}))), list, "all around edges");
    expectEq(dotOf(Debug::indexed(Debug::edges(Triples{{0, 1, 7}, {4, 2, INF32}}))), list, "indexed around edges");
    expectEq(dotOf(Debug::all(Debug::heap(vector<int>{0, 3, 1, 2}))), heap, "all around nodes");

    // vertices with parts: an entry of a key's shape is a target, one whose first part has it a target and its label
    using P2 = pair<int, int>;
    const string CELLS = "digraph {\n  \"(0, 0)\";\n  \"(0, 1)\";\n";
    expectEq(dotOf(map<P2, vector<P2>>{{{0, 0}, {{0, 1}, {1, 0}}}, {{0, 1}, {}}}),
             CELLS + "  \"(0, 0)\" -> \"(0, 1)\";\n  \"(0, 0)\" -> \"(1, 0)\";\n}\n", "cells of a grid");
    expectEq(dotOf(map<P2, vector<pair<P2, int>>>{{{0, 0}, {{{0, 1}, 5}}}, {{0, 1}, {}}}),
             CELLS + "  \"(0, 0)\" -> \"(0, 1)\" [label=\"5\"];\n}\n", "weighted cells");
    expectEq(dotOf(map<P2, P2>{{{0, 0}, {0, 0}}, {{0, 1}, {0, 0}}}),
             CELLS + "  \"(0, 0)\" -> \"(0, 0)\";\n  \"(0, 1)\" -> \"(0, 0)\";\n}\n", "the parent of each cell");
    expectEq(dotOf(map<pair<P2, int>, vector<pair<P2, int>>>{{{{0, 0}, 1}, {{{0, 0}, 1}}}}),
             "digraph {\n  \"((0, 0), 1)\";\n  \"((0, 0), 1)\" -> \"((0, 0), 1)\";\n}\n", "a listed vertex that holds a pair");
    expectEq(dotOf(map<pair<P2, int>, vector<pair<P2, int>>>{{{{0, 0}, 1}, {{{0, 1}, 0}}}}),
             "digraph {\n  \"((0, 0), 1)\";\n  \"((0, 0), 1)\" -> \"((0, 1), 0)\";\n}\n", "an unlisted vertex that holds a pair");
    using A2 = array<int, 2>;
    const string ROWS = "digraph {\n  \"{0, 0}\";\n  \"{0, 1}\";\n";
    expectEq(dotOf(map<A2, A2>{{{0, 0}, {0, 0}}, {{0, 1}, {0, 0}}}), ROWS + "  \"{0, 0}\" -> \"{0, 0}\";\n  \"{0, 1}\" -> \"{0, 0}\";\n}\n",
             "the parent of each array");
    expectEq(dotOf(map<vector<int>, vector<int>>{{{}, {-1}}, {{0, 1}, {}}}), "digraph {\n  \"{}\";\n  \"{0, 1}\";\n  \"{}\" -> \"{-1}\";\n"
             "  \"{0, 1}\" -> \"{}\";\n}\n", "the parent of each vector, one empty");
    expectEq(dotOf(map<vector<int>, pair<vector<int>, char>>{{{0, 0}, {{0, 1}, 'R'}}, {{0, 1}, {{0, 0}, 'L'}}}),
             ROWS + "  \"{0, 0}\" -> \"{0, 1}\" [label=\"'R'\"];\n  \"{0, 1}\" -> \"{0, 0}\" [label=\"'L'\"];\n}\n", "the parent and the move of each vector");
    expectEq(dotOf(map<A2, vector<A2>>{{{0, 0}, {{0, 1}, {1, 0}}}, {{0, 1}, {}}}),
             ROWS + "  \"{0, 0}\" -> \"{0, 1}\";\n  \"{0, 0}\" -> \"{1, 0}\";\n}\n", "arrays as cells of a grid");
    expectEq(dotOf(PlainGraph{{{1}, {0}}}), "digraph {\n" + TWO + "  \"0\" -> \"1\";\n  \"1\" -> \"0\";\n}\n", "a hook that is no template");
    expectEq(dotOf(PlainGraph{}), "digraph {\n}\n", "a hook that is no template and reports nothing");
    // the types of a map tell where its targets are, whatever the first key looks like
    using Opt = std::optional<int>;
    using Var = std::variant<int, P2>;
    expectEq(dotOf(map<Opt, Opt>{{std::nullopt, 1}, {2, std::nullopt}}),
             "digraph {\n  \"nullopt\";\n  \"optional(2)\";\n  \"nullopt\" -> \"optional(1)\";\n  \"optional(2)\" -> \"nullopt\";\n}\n", "the parent of each optional");
    expectEq(dotOf(map<Opt, vector<Opt>>{{std::nullopt, {1, 3}}, {1, {}}}),
             "digraph {\n  \"nullopt\";\n  \"optional(1)\";\n  \"nullopt\" -> \"optional(1)\";\n  \"nullopt\" -> \"optional(3)\";\n}\n", "optional targets");
    expectEq(dotOf(map<Var, Var>{{1, P2(3, 4)}, {P2(3, 5), 1}}), "digraph {\n  \"variant[0](1)\";\n  \"variant[1]((3, 5))\";\n"
             "  \"variant[0](1)\" -> \"variant[1]((3, 4))\";\n  \"variant[1]((3, 5))\" -> \"variant[0](1)\";\n}\n", "the parent of each variant");
    expectEq(dotOf(map<vector<int>, vector<array<vector<int>, 2>>>{{{}, {{{{0, 1}, {0, 0}}}}}, {{0, 1}, {}}}),
             "digraph {\n  \"{}\";\n  \"{0, 1}\";\n  \"{}\" -> \"{0, 1}\" [label=\"{0, 0}\"];\n}\n", "an empty first vertex and labels like vertices");
    const string SPOT = "digraph {\n  \"[x: 0, y: 0]\";\n  \"[x: 0, y: 0]\" -> \"[x: 1, y: 0]\"";
    expectEq(dotOf(map<Spot, Spot>{{{0, 0}, {1, 0}}}), SPOT + ";\n}\n", "the parent of each struct with a hook");
    expectEq(dotOf(map<Spot, vector<Spot>>{{{0, 0}, {{1, 0}}}}), SPOT + ";\n}\n", "structs with a hook as targets");
    expectEq(dotOf(map<Spot, pair<Spot, char>>{{{0, 0}, {{1, 0}, 'R'}}}), SPOT + " [label=\"'R'\"];\n}\n", "a struct with a hook and a label");
    expectEq(dotOf(map<Spot, vector<Move<Spot>>>{{{0, 0}, {{{1, 0}, 5}}}}), SPOT + " [label=\"5\"];\n}\n", "structs that hold a struct with a hook");
    expectEq(dotOf(map<Opt, vector<Move<Opt>>>{{std::nullopt, {{1, 5}}}, {1, {}}}),
             "digraph {\n  \"nullopt\";\n  \"optional(1)\";\n  \"nullopt\" -> \"optional(1)\" [label=\"5\"];\n}\n", "a listed vertex unlike the first");
    expectEq(dotOf(map<P2, vector<std::tuple<int, int>>>{{{0, 0}, {{0, 1}, {5, 5}}}, {{0, 1}, {}}}),
             "digraph {\n  \"(0, 0)\";\n  \"(0, 1)\";\n  \"(0, 0)\" -> \"(0, 1)\";\n  \"(0, 0)\" -> \"(5, 5)\";\n}\n",
             "targets of another type with the parts of a vertex");

    // several targets for one label
    using States = std::set<int>;
    expectEq(dotOf(vector<map<char, States>>{{{'a', {0, 1}}, {'b', {}}}, {{'b', {1}}}}),
             "digraph {\n" + TWO + "  \"0\" -> \"0\" [label=\"'a'\"];\n  \"0\" -> \"1\" [label=\"'a'\"];\n  \"1\" -> \"1\" [label=\"'b'\"];\n}\n",
             "an automaton with several targets for a letter");
    expectEq(dotOf(map<int, map<char, vector<pair<int, int>>>>{{0, {{'a', {{1, 5}, {0, 6}}}}}, {1, {}}}),
             "digraph {\n" + TWO + "  \"0\" -> \"1\" [label=\"'a', 5\"];\n  \"0\" -> \"0\" [label=\"'a', 6\"];\n}\n", "a letter with weighted targets");
    expectEq(dotOf(map<States, map<char, States>>{{{}, {{'a', {0, 1}}}}, {{0, 1}, {{'a', {0, 1}}, {'b', {}}}}}),
             "digraph {\n  \"{}\";\n  \"{0, 1}\";\n  \"{}\" -> \"{0, 1}\" [label=\"'a'\"];\n  \"{0, 1}\" -> \"{0, 1}\" [label=\"'a'\"];\n"
             "  \"{0, 1}\" -> \"{}\" [label=\"'b'\"];\n}\n", "an automaton whose states are sets");
#ifdef NDEBUG
    expectEq(dotOf(Forest<>{{{0, "a", 0}, {INT_MAX, "b", 0}, {-1, "c", 0}}}),
             "digraph {\n  \"0\" [label=\"a: 0\"];\n  \"1\" [label=\"b: 0\"];\n  \"2\" [label=\"c: 0\"];\n  \"0\" -> \"1\";\n}\n", "depths out of range");
#endif

    // what is no graph is named, and no file is written
    auto refused = [](const auto &x, const string &why, const char *what) { unwritten(Debug::dot(x, dotFile()).s, why, what); };
    refused(Fields<vector<int>>{{{"nodes", {0}}, {"last", {}}}}, "the target 0 of nodes is no vertex", "a record of fields");
    refused(vector<vector<int>>{{1}, {2}}, "the target 2 of 1 is no vertex", "a target past the last vertex");
    refused(vector<int>{4, 5}, "the target 4 of 0 is no vertex", "plain values");
    expectEq(dotOf(SegmentTree<Sum<int>>{4, 5}), "digraph {\n  \"0\" [label=\"[0, 2): 9\"];\n  \"1\" [label=\"[0, 1): 4\"];\n"
             "  \"2\" [label=\"[1, 2): 5\"];\n  \"0\" -> \"1\";\n  \"0\" -> \"2\";\n}\n", "the nodes of a segment tree");
    refused(vector<Fields<int>>{{{{"len", 0}, {"link", 0}}}}, "0 holds a struct, not targets", "vertices as records");
    refused(vector<pair<int, map<char, int>>>{{0, {{'a', 0}}}}, "0 holds a struct, not targets", "vertices as structs with containers");
    refused(Fields<vector<int>>{{{"component", {}}, {"groups", {}}}}, "component is a field, no vertex", "an empty record of fields");
    refused(PlainNodes{}, "the nodes are inside a value or of a hook that is no template", "nodes of a hook that is no template");
    refused(Holder{{{1}, {}}}, "the nodes are inside a value or of a hook that is no template", "nodes of a value inside a hook");
    refused(PlainSums{}, "the nodes are inside a value or of a hook that is no template", "nodes beside a value of a hook that is no template");
    refused(Fields<ValueNodes>{{{"", {{1, 0}, 2}}}}, "the nodes are inside a value or of a hook that is no template", "nodes beside a value inside a hook");
    expectEq(dotOf(Fields<Sums>{{{"", {{1, 0}}}}}), "digraph {\n" + TWO + "  \"0\" -> \"1\";\n  \"1\" -> \"0\";\n}\n", "a value inside a hook is read as it prints");
    refused(vector<vector<ValueNodes>>{{{{1, 0}, 2}}, {}}, "the nodes are inside a value or of a hook that is no template", "nodes beside a value of an entry");
    refused(map<string, int>{{"a", 5}}, "the target 5 of \"a\" is no vertex", "numbers by name");
    refused(map<char, vector<string>>{{'a', {"ab"}}}, "the target \"ab\" of 'a' is no vertex", "words by letter");
    refused(map<char, string>{{'a', "ab"}}, "the target \"ab\" of 'a' is no vertex", "a word by letter");
    refused(map<char, map<char, string>>{{'a', {{'x', "ab"}}}}, "the target \"ab\" of 'a' is no vertex", "a word by letter and label");
    refused(map<int, vector<pair<char, int>>>{{0, {{'a', 1}}}, {1, {}}}, "the target 'a' of 0 is no vertex", "labels before their targets");
    refused(map<int, Opt>{{0, {}}}, "the target nullopt of 0 is no vertex", "no target");
    refused(map<P2, pair<int, char>>{{{0, 1}, {1, 'R'}}}, "the target 1 of (0, 1) is no vertex", "a distance and a move for each cell");
    refused(map<int, vector<TextEdge>>{{0, {{1, 5}}}, {1, {}}}, "the target 1(5) of 0 is no vertex", "edges that print as text");
    refused(vector<map<int, map<int, int>>>{{{0, {{0, 1}}}}}, "0 holds maps, not targets", "maps by label");
    refused(vector<vector<map<int, int>>>{{{{0, 0}}}}, "0 holds maps, not targets", "maps as targets");
    refused(map<P2, vector<tuple<int, int, int>>>{{{0, 0}, {{0, 1, 7}}}, {{0, 1}, {}}}, "the target 0 of (0, 0) is no vertex", "cells with flat weights");
    refused(map<A2, vector<int>>{{{0, 0}, {0, 1}}}, "the target 0 of {0, 0} is no vertex", "numbers among arrays");
    refused(map<P2, vector<int>>{{{0, 0}, {3}}}, "the target 3 of (0, 0) is no vertex", "a number as target among cells");
    refused(map<int, vector<pair<P2, int>>>{{0, {{{1, 2}, 3}}}}, "the target (1, 2) of 0 is no vertex", "a cell as target among numbers");
    refused(Debug::edges(vector<int>{4, 5}), "4 is no edge", "a list of vertices as edges");

    vector<vector<int>> star(1002);
    for (int i = 1; i < 1002; ++i) { star[0].push_back(i); }
    string text = dotOf(star);
    require(std::count(text.begin(), text.end(), '\n') == 1002 + 1001 + 2 && text.find("more") == string::npos, "dot has no limit");}

// states of an automaton: nodes and edges where they are drawn, and its fields elsewhere
struct States {
    vector<map<char, int>> next;
    vector<int> link;

    template<typename Out>
    friend void debugView(const States &a, Out &out) {
        if constexpr (requires { out.edge(0, 0); }) {
            for (int v = 0; v < int(a.link.size()); ++v) { out.node(0, std::to_string(v), a.link[v]); }
            for (int v = 0; v < int(a.link.size()); ++v) {
                for (auto [c, u] : a.next[v]) { out.edge(v, u, c); }
                if (a.link[v] >= 0) { out.edge(v, a.link[v]); }}}
        else { out("next", a.next); out("link", a.link); }}
};
// a cycle whose edges carry the given values
template<typename T>
struct Ring {
    T x;

    template<typename Out>
    friend void debugView(const Ring &a, Out &out) {
        out.node(0, "u", 1); out.node(1, "v", 2);
        if constexpr (requires { out.edge(0, 0); }) { out.edge(1, 0, a.x); out.edge(1, 1); }}
};

void testHookEdges() {
    States a{{{{'a', 1}, {'"', 2}}, {{'\n', 2}}, {}}, {-1, 0, 0}};
    check(a, "[\n  next: {{'\"': 2, 'a': 1},\n         {'\\n': 2},\n         {}},\n  link: {-1, 0, 0}]", "a hook with edges keeps its text");
    expectEq(dotOf(a), "digraph {\n  \"0\" [label=\"0: -1\"];\n  \"1\" [label=\"1: 0\"];\n  \"2\" [label=\"2: 0\"];\n"
             "  \"0\" -> \"2\" [label=\"'\\\"'\"];\n  \"0\" -> \"1\" [label=\"'a'\"];\n  \"1\" -> \"2\" [label=\"'\\\\n'\"];\n"
             "  \"1\" -> \"0\" [style=dashed];\n  \"2\" -> \"0\" [style=dashed];\n}\n", "labelled and dashed edges of a hook");
    expectEq(dotOf(Ring<vector<int>>{{3, INF32}}, false), "graph {\n  \"0\" [label=\"u: 1\"];\n  \"1\" [label=\"v: 2\"];\n  \"0\" -- \"1\";\n"
             "  \"1\" -- \"0\" [label=\"{3, INF}\"];\n  \"1\" -- \"1\" [style=dashed];\n}\n", "a tree with further edges, a loop");
    check(Debug::tree(Ring<int>{3}), "u: 1\n└─ v: 2", "a tree leaves the edges out");
    check(Debug::tree(a), "0: -1\n1: 0\n2: 0", "states without their edges");
    expectEq(dotOf(States{}), "digraph {\n}\n", "a hook without nodes to report");
    Forest<> bare{{{0, "", 7}, {1, "", 8}}};
    check(Debug::tree(bare), "7\n└─ 8", "nodes without labels");
    expectEq(dotOf(bare), "digraph {\n  \"0\" [label=\"7\"];\n  \"1\" [label=\"8\"];\n  \"0\" -> \"1\";\n}\n", "dot of nodes without labels");}

void testDrawnNodes() {
    Sums s{{4, 5}};
    check(Debug::tree(s), "[0, 2): 9\n├─ [0, 1): 4\n└─ [1, 2): 5", "a tree of a type that prints its values");
    check(Debug::tree(s, 8, 1, 2), "[1, 2): 5", "zoom in a type that prints its values");
    expectEq(dotOf(s), "digraph {\n  \"0\" [label=\"[0, 2): 9\"];\n  \"1\" [label=\"[0, 1): 4\"];\n  \"2\" [label=\"[1, 2): 5\"];\n"
             "  \"0\" -> \"1\";\n  \"0\" -> \"2\";\n}\n", "dot of a type that prints its values");}

int main(int argc, char **argv) {
    if (argc == 2) {
        string which = argv[1];
        if (which == "dot-scalar") { Debug::dot(7, "/dev/null"); }
        if (which == "dot-depth-jump") { Debug::dot(Forest<>{{{0, "a", 0}, {2, "b", 0}}}, "/dev/null"); }
        if (which == "dot-edge-high") { Debug::dot(States{{{{'a', 1}}}, {-1}}, "/dev/null"); }
        if (which == "dot-edge-low") { Debug::dot(States{{{{'a', -1}}}, {-1}}, "/dev/null"); }
        if (which == "dot-unwritable") { Debug::dot(vector<vector<int>>(2), "/nonexistent/debug.dot"); }
        return 0;}
    testDot();
    testDrawnNodes();
    testHookEdges();
    pass();}
