// Printing tests (05-testing.md, Coverage): `<<` text and a recording `out` for the debugView hooks of 03-cpp.md (Printing),
// one line per call: a tester checks what its hook reports, 02-debug_tools_tester.cpp how debug prints a report.
#pragma once
#include <ostream>
#include <sstream>
#include <string>
#include <tuple>
#include <utility>

struct ViewRecorder {
    std::ostringstream text;

    template<typename T> static void show(std::ostream &os, const T &v) {
        if constexpr (requires { os << v; }) {
            os << v;
        } else if constexpr (requires { v.begin(); }) {
            os << '{';
            int i = 0;
            for (const auto &x : v) { os << (i++ ? ", " : ""); show(os, x); }
            os << '}';
        } else if constexpr (requires (ViewRecorder &r) { debugView(v, r); }) {  // a value with a hook and no `<<`, in a Lite form's hook
            ViewRecorder r;
            debugView(v, r);
            std::string lines = r.text.str();
            os << '{';
            for (size_t i = 0; i + 1 < lines.size(); ++i) { if (lines[i] == '\n') { os << ", "; } else { os << lines[i]; } }
            os << '}';
        } else {
            os << '(';
            std::apply([&](const auto &...x) { int i = 0; ((os << (i++ ? ", " : ""), show(os, x)), ...); }, v);
            os << ')';
        }
    }
    template<typename T> void operator()(const T &v) { show(text, v); text << '\n'; }
    template<typename T> void operator()(const char *name, const T &v) { text << name << ": "; show(text, v); text << '\n'; }
    template<typename T> void node(int depth, const std::string &label, const T &v) {
        text << std::string(2 * depth, ' ') << label << ": "; show(text, v); text << '\n';
    }
};

// What a hook sees where nodes are drawn: Debug::tree and Debug::dot take edges, which dot alone draws.
struct GraphRecorder : ViewRecorder {
    template<typename ...T> requires (sizeof...(T) <= 1) void edge(int u, int v, const T &...label) {
        text << u << " -> " << v; ((text << ' ', show(text, label)), ...); text << '\n';
    }
};

// What `os << x` writes, and the lines x's debugView hook records.
template<typename T> std::string printOf(const T &x) { std::ostringstream os; os << x; return os.str(); }
template<typename R = ViewRecorder, typename T> std::string viewOf(const T &x) { R r; debugView(x, r); return r.text.str(); }
