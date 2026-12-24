#include "02-debug_dot_test_support.hpp"

// dot of random maps from keys of one type, whose types tell the targets apart, against lines built from the typed values;
// ALL = every kind of entry, else those whose targets are a value or first parts; SHAPED = the values of K print alike
template<typename K, bool ALL = false, bool SHAPED = true>
void testRandomDot(std::mt19937 &rng, auto key, const string &what) {
    auto name = [](const auto &x) {
        string res = "\"";
        for (char c : Debug::to_string(Debug::all(x))) {
            if (c != '\n') { res += (c == '"' || c == '\\' ? "\\" : "") + string(1, c); }} // a name stays on one line
        return res + '"';};
    auto file = [&](const auto &g, auto draw) {
        string vertices, edges;
        for (const auto &[u, x] : g) {
            vertices += "  " + name(u) + ";\n";
            draw([&, from = name(u)](const K &to, const string &label) {
                edges += "  " + from + " -> " + name(to) + (label.empty() ? "" : " [label=" + label + "]") + ";\n";}, x);}
        expectEq(dotOf(g), "digraph {\n" + vertices + edges + "}\n", "random vertices: " + what);};
    for (int round = 0; round < max(1, testRounds() / 10); ++round) {
        map<K, vector<K>> targets;
        map<K, vector<pair<K, K>>> labelled;
        map<K, K> parent;
        map<K, tuple<K, int, string>> move;
        map<K, map<char, K>> next;
        map<K, map<char, vector<pair<K, int>>>> lists;
        map<K, vector<Move<K>>> moves;
        for (int n = int(rng() % 5); n > 0; --n) {
            K u = key();
            parent[u] = key();
            move[u] = {key(), 5, string(rng() % 2, 'x')};
            targets[u] = {}; labelled[u] = {}; next[u] = {}; lists[u] = {}; moves[u] = {};
            for (int k = int(rng() % 4); k > 0; --k) {
                char c = "ab"[rng() % 2];
                targets[u].push_back(key()); labelled[u].push_back({key(), key()}); moves[u].push_back({key(), k});
                next[u][c] = key(); lists[u][c].push_back({key(), k});}}
        file(labelled, [&](auto edge, const auto &x) { for (const auto &[v, w] : x) { edge(v, name(w)); } });
        file(parent, [](auto edge, const K &v) { edge(v, ""); });
        file(lists, [](auto edge, const auto &x) {
            for (const auto &[c, l] : x) { for (const auto &[v, w] : l) { edge(v, "\"'" + string(1, c) + "', " + std::to_string(w) + "\""); } };});
        if constexpr (ALL) {
            file(targets, [](auto edge, const auto &x) { for (const K &v : x) { edge(v, ""); } });
            file(move, [&](auto edge, const auto &x) { edge(std::get<0>(x), "\"5, " + name(std::get<2>(x)).substr(1)); });
            file(next, [&](auto edge, const auto &x) { for (const auto &[c, v] : x) { edge(v, name(c)); } });}
        if constexpr (ALL && SHAPED) {
            file(moves, [](auto edge, const auto &x) { for (const auto &[v, w] : x) { edge(v, "\"" + std::to_string(w) + "\""); } });}}}

void testRandomDots() {
    std::mt19937 rng(testSeed());
    auto digit = [&] { return int(rng() % 3); };
    auto cell = [&] {
        int x = digit();
        return pair(x, digit());};
    auto row = [&] {
        vector<int> res(rng() % 3);
        for (int &x : res) { x = digit(); }
        return res;};
    using Var = std::variant<int, pair<int, int>>;
    testRandomDot<int, true>(rng, digit, "numbers");
    testRandomDot<vector<int>, true>(rng, row, "vectors");
#ifndef __SANITIZE_ADDRESS__ // more types for the same code: the sanitized build stays below the memory 02-integration.py gives it
    testRandomDot<Spot, true>(rng, [&] { int x = digit(); return Spot{x, digit()}; }, "structs with a hook");
    testRandomDot<string>(rng, [&] { return string(rng() % 3, "a\"\\"[rng() % 3]); }, "strings");
    testRandomDot<pair<int, int>>(rng, cell, "pairs");
    testRandomDot<pair<vector<int>, char>>(rng, [&] { auto x = row(); return pair(x, "LR"[rng() % 2]); }, "a vector and a character");
#endif
    // optionals, variants and Growing print with parts that vary, so only the types tell a target
    testRandomDot<std::optional<int>, true, false>(rng, [&] { return rng() % 3 ? std::optional(digit()) : std::nullopt; }, "optionals");
    testRandomDot<Var>(rng, [&] { return rng() % 2 ? Var(digit()) : Var(cell()); }, "variants");
    testRandomDot<Growing>(rng, [&] { return Growing{digit()}; }, "structs whose fields vary");
    testRandomDot<pair<pair<int, int>, int>>(rng, [&] { auto x = cell(); return pair(x, digit()); }, "a cell and a number");
    testRandomDot<tuple<int, pair<int, int>>>(rng, [&] { int x = digit(); return tuple(x, cell()); }, "a number and a cell");}

int main() {
    testRandomDots();
    pass();}
