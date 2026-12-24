// Types, hooks and helpers the debug testers share; with DEBUG_LITE the header under test is Debug Lite.
#pragma once
#define LOCAL
#ifdef DEBUG_LITE
#include "../../01-Core/02-debug_lite.hpp"
using HookView = Debug::Printer::View;
#else
#include "../../01-Core/02-debug.hpp"
using HookView = Debug::Builder::View;
#endif

constexpr const char *GREEN = "\033[1;32m";
constexpr const char *RED = "\033[1;31m";
constexpr const char *RESET = "\033[0m";

struct Agg0 {};
struct Agg1 { int a; };
struct Agg2 { int a; string b; };
struct Agg3 { int a; bool b; char c; };
struct Agg4 { int a; int b; int c; int d; };
struct Agg5 { int a; int b; int c; int d; int e; };
struct Agg6 { int a; int b; int c; int d; int e; int f; };
struct Agg7 { int a; int b; int c; int d; int e; int f; int g; };
struct Agg8 { int a; lng b; string c; vector<int> d; pair<int, int> e; tuple<int, string, bool> f; array<int, 2> g; bool h; };
struct Agg9 { int a; int b; int c; int d; int e; int f; int g; int h; int i; };
struct AnyInt {
    int v = 0;

    AnyInt() = default;
    template<typename T> AnyInt(const T &x) : v(int(x)) {}

    int val() const { return v; }
};
struct WideFirst { AnyInt w; int to; };
struct WideLast { int to; AnyInt w; };
struct Arrays { int a[2]; int b; array<int, 2> c; };
struct Flag { bool v; operator bool() const { return v; } void flip() { v = !v; } };
struct Started { int v; Started(int x) : v(x) {} int val() const { return v; } };
struct NoDefault { Started x; int y; };
struct Loud { int v = 5; Loud() = default; explicit Loud(int x) : v(x) {} int val() const { return v; } };
struct Quiet { int v; explicit Quiet(int x = 6) : v(x) {} int val() const { return v; } };
struct InitFirst { Started x = Started(3); int y = 4; };
struct InitMiddle { int a = 1; Started x = Started(3); int y = 4; };
struct InitLast { int a = 1; Loud b = Loud(2); Quiet c = Quiet(3); };
struct Residue { int v; int val() const { return v; } };
enum class Color : uint8_t { Red = 2 };
enum class Wide : lng { Low = -5 };
enum class Tiny : int8_t { Low = -3 };
enum class Bool : bool { Yes = true };
enum OldTiny : int8_t { Below = -3 };
enum Old { Three = 3 };
enum Big { Huge = INF32 };
enum ByteOld : uint8_t { SixtyFive = 65 };
enum CharOld : char { LowerA = 'a' };
enum class Streamed { X };
enum class Cell : char { Wall = '#' };
enum ByteNamed : uint8_t { Zero = 0 };

ostream &operator<<(ostream &os, Streamed) { return os << "streamed"; }
ostream &operator<<(ostream &os, Cell c) { return os << char(c); }
ostream &operator<<(ostream &os, ByteNamed) { return os << "zero"; }

// A type known to debug through its stream text alone.
struct Raw {
    string s;

    friend ostream &operator<<(ostream &os, const Raw &x) { return os << x.s; }
};

// A hook with the named values of fields; an empty name makes an unnamed value.
template<typename T>
struct Fields {
    vector<pair<string, T>> fields;

    template<typename Out>
    friend void debugView(const Fields &a, Out &out) {
        for (const auto &[name, x] : a.fields) {
            if (name.empty()) { out(x); }
            else { out(name, x); }}}
};

// A hook replaying nodes given in preorder as (depth, label, value), after the field n when it is not negative.
template<typename T = int>
struct Forest {
    vector<tuple<int, string, T>> nodes;
    int n = -1;

    template<typename Out>
    friend void debugView(const Forest &a, Out &out) {
        if (a.n >= 0) { out("n", a.n); }
        for (const auto &[d, label, x] : a.nodes) { out.node(d, label, x); }}
};

// A hook with an unnamed value, then n nodes.
struct ValueNodes {
    vector<int> a;
    int n;

    template<typename Out>
    friend void debugView(const ValueNodes &x, Out &out) {
        out(x.a);
        for (int i = 0; i < x.n; ++i) { out.node(0, std::to_string(i), i); }}
};

// A hook that reports nodes where they are drawn, and its values elsewhere.
struct Sums {
    vector<int> a;

    template<typename Out>
    friend void debugView(const Sums &s, Out &out) {
        if constexpr (requires { out.edge(0, 0); }) {
            out.node(0, "[0, 2)", s.a[0] + s.a[1]); out.node(1, "[0, 1)", s.a[0]); out.node(1, "[1, 2)", s.a[1]);}
        else { out(s.a); }}
};

struct NoLess {
    int x;

    bool operator==(const NoLess&) const = default;
};
template<> struct std::hash<NoLess> { size_t operator()(const NoLess &a) const { return size_t(a.x); } };

namespace Custom {
    struct Hook { int x; };
    string debugString(const Hook &x) { return "Hook(" + std::to_string(x.x) + ")"; }
    ostream &operator<<(ostream &out, const Hook&) { return out << "wrong precedence"; }

    struct Both { int x; };
    string debugString(const Both&) { return "wrong precedence"; }
    template<typename Out> void debugView(const Both &a, Out &out) { out("x", a.x); }

    struct ComplexAggregate { int a[2]; int &ref; };
    string debugString(const ComplexAggregate &x) { return Debug::to_string(std::tie(x.a, x.ref)); }

    struct TupleLike { int x; string y; };
    template<size_t I> decltype(auto) get(const TupleLike &x) {
        if constexpr (I == 0) { return (x.x); } else { return (x.y); }}

    struct RangeHook {
        vector<int> data;

        auto begin() const { return data.begin(); }
        auto end() const { return data.end(); }
    };
    string debugString(const RangeHook&) { return "range hook"; }

    struct ThrowMove {
        ThrowMove() = default;
        ThrowMove(ThrowMove&&) { throw 7; }

        ThrowMove &operator=(ThrowMove&&) = default;
    };
    string debugString(const ThrowMove&) { return "throwing alternative"; }

    struct MoveOnly {
        int x;

        explicit MoveOnly(int y) : x(y) {}
        MoveOnly(MoveOnly&&) = default;
        MoveOnly(const MoveOnly&) = delete;
    };
    string debugString(const MoveOnly &x) { return std::to_string(x.x); }
} // namespace Custom

namespace std {
    template<> struct tuple_size<Custom::TupleLike> : std::integral_constant<size_t, 2> {};
    template<size_t I> struct tuple_element<I, Custom::TupleLike> { using type = std::conditional_t<I == 0, int, string>; };
} // namespace std

void fail(const string &label, const string &actual = "", const string &expected = "") {
    std::clog << RED << "FAIL: " << label << RESET << '\n';
    if (!expected.empty() || !actual.empty()) {
        std::clog << "expected: [" << expected << "]\n";
        std::clog << "actual:   [" << actual << "]\n";}
    std::abort();}

void pass() {
    std::clog << GREEN << "PASS: 1-Core_02-debug_tester" << RESET << '\n';}

void require(bool ok, const string &label) {
    if (!ok) {
        fail(label);}}

void expectEq(const string &actual, const string &expected, const string &label) {
    if (actual != expected) {
        fail(label, actual, expected);}}

template<typename T>
void check(const T &x, const string &expected, const string &label) { expectEq(Debug::to_string(x), expected, label); }

string captureCerr(const std::function<void()> &fn) {
    std::ostringstream oss;
    auto *old = cerr.rdbuf(oss.rdbuf());
    fn();
    cerr.rdbuf(old);
    return oss.str();}

uint testSeed() { return std::getenv("CP_TEST_SEED") ? uint(std::stoul(std::getenv("CP_TEST_SEED"))) : 335597; }
int testRounds() { return std::getenv("CP_TEST_ITERATIONS") ? std::stoi(std::getenv("CP_TEST_ITERATIONS")) : 5000; }

// R: open + the numbers [l, r) as items + close, ", " between them
string listed(int l, int r, const string &open, const string &close, const std::function<string(int)> &item) {
    string res = open;
    for (int i = l; i < r; ++i) { res += (i == l ? "" : ", ") + item(i); }
    return res + close;}
string upTo(int l, int r) { return listed(l, r, "{", "}", [](int i) { return std::to_string(i); }); }
vector<int> iotaVector(int n) {
    vector<int> v(n);
    iota(v.begin(), v.end(), 0);
    return v;}
