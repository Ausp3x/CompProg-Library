// What the two testers of Debug::dot share: the text of a written file and types of vertices.
#pragma once
#include "02-debug_test_support.hpp"

string dotFile() { return (std::filesystem::temp_directory_path() / ("02-debug-" + std::to_string(getpid()) + ".dot")).string(); }
string written(const string &said) {
    string file = dotFile();
    expectEq(said, "wrote " + file, "dot names its file");
    std::ifstream in(file);
    string res{std::istreambuf_iterator<char>(in), {}};
    in.close();
    std::filesystem::remove(file);
    return res;}
string dotOf(const auto &g, bool directed = true) { return written(Debug::dot(g, dotFile(), directed).s); }

// A vertex with a hook; one whose fields vary with its value
struct Spot {
    int x, y;

    auto operator<=>(const Spot&) const = default;
    template<typename Out> friend void debugView(const Spot &s, Out &out) { out("x", s.x); out("y", s.y); }
};
struct Growing {
    int n;

    auto operator<=>(const Growing&) const = default;
    template<typename Out> friend void debugView(const Growing &g, Out &out) { for (int i = 0; i <= g.n; ++i) { out(string(1, char('a' + i)), i); } }
};
// A target and its label, whose types tell a map nothing
template<typename K>
struct Move {
    K to;
    int w;
};
