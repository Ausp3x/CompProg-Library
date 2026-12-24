// Debug Lite against 02-debug.hpp in one unit: the same text for shared values, random ones and library types.
#define LOCAL
#include "../../01-Core/02-debug.hpp"
#undef debug
#undef debugv
#undef trace
#undef TRACE_CNCAT
#undef TRACE_GUARD
#define Debug DebugLite
#include "../../01-Core/02-debug_lite.hpp"
#undef Debug
#include "../../01-Core/21-bitset.hpp"
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wshadow"
#include "../../02-Data Structures/000-monoids.hpp"
#include "../../02-Data Structures/003-segmenttree.hpp"
#include "../../02-Data Structures/003-segmenttree_lite.hpp"
#include "../../02-Data Structures/018-persistentsegmenttree_lite.hpp"
#include "../../02-Data Structures/021-lichao_lite.hpp"
#include "../../03-Geometry/001-point_lite.hpp"
#include "../../04-Graphs/001-graph_lite.hpp"
#pragma GCC diagnostic pop

template<typename T>
void same(const T &x, const string &label) {
    string full = Debug::to_string(x), lite = DebugLite::to_string(x);
    if (full != lite) {
        std::clog << "FAIL: " << label << "\n02-debug.hpp:      [" << full.substr(0, 2000) << "]\n02-debug_lite.hpp: [" << lite.substr(0, 2000) << "]\n";
        std::abort();}}
#define SAME(...) same(__VA_ARGS__, #__VA_ARGS__)

template<typename T>
struct Fields {
    vector<pair<string, T>> fields;

    template<typename Out>
    friend void debugView(const Fields &a, Out &out) {
        for (const auto &[name, x] : a.fields) {
            if (name.empty()) { out(x); }
            else { out(name, x); }}}
};
// n nodes, then the field gap and n more when it is not negative; one value is wide where n is cut
struct Nodes {
    int n, gap = -1;

    template<typename Out>
    friend void debugView(const Nodes &a, Out &out) {
        for (int i = 0; i < a.n; ++i) { out.node(i % 3, std::to_string(i), i == a.n / 2 ? 123456789 : i % 5); }
        if (a.gap >= 0) {
            out("gap", a.gap + 0.5);
            for (int i = 0; i < a.n; ++i) { out.node(0, "x", i == a.n / 2 ? 1e-9 : i % 5); }}}
};
// an unnamed value, then n nodes, one of them wide
struct ValueNodes {
    vector<int> a;
    int n;

    template<typename Out>
    friend void debugView(const ValueNodes &x, Out &out) {
        out(x.a);
        for (int i = 0; i < x.n; ++i) { out.node(0, std::to_string(i), i == x.n / 2 ? 123456789 : i % 5); }}
};
// n nodes without labels, then a value
struct Unlabelled {
    int n;

    template<typename Out>
    friend void debugView(const Unlabelled &x, Out &out) {
        for (int i = 0; i < x.n; ++i) { out.node(0, "", i); }
        if (x.n > 1) { out("n", x.n); }}
};
struct Deep {
    int d;
    vector<vector<int>> m;

    template<typename Out>
    friend void debugView(const Deep &a, Out &out) {
        out("d", a.d);
        if (a.d) {
            out("in", Deep{a.d - 1, a.m});
            out("tuple", tuple(1, Deep{a.d - 1, {}}, a.m));}
        out("m", a.m);}
};
struct Raw {
    string s;

    friend ostream &operator<<(ostream &os, const Raw &x) { return os << x.s; }
};

struct ViewText {
    int a;

    friend string_view debugString(const ViewText&) { return "view"; }
};
struct Switch {
    int a;

    void flip() { a ^= 1; }
    explicit operator bool() const { return a; }
};
struct Chain {
    int x;
    vector<Chain> next;
};
struct Link {
    int x;
    vector<Link> next;

    template<typename Out>
    friend void debugView(const Link &a, Out &out) { out("x", a.x); out("next", a.next); }
};

// types that only look like a container, a map, an adaptor or an enum with a plain number
struct Key {
    int a;

    bool operator==(const Key&) const = default;
    bool operator<(const Key &o) const { return a < o.a; }
};
template<> struct std::less<Key> {
    bool operator()(const Key &x, const Key &y) const { return x.a > y.a; }
};
struct KeyHash {
    size_t operator()(const Key &x) const { return size_t(x.a); }
};
enum class Dir : char { UP = 'U', DOWN = 'D' };
constexpr int operator+(Dir d) { return int(d); }
ostream &operator<<(ostream &os, Dir d) { return os << char(d); }
enum class Level { LOW = 3, HIGH = 2000000000 };
constexpr int operator+(Level d) { return int(d); }
ostream &operator<<(ostream &os, Level d) { return os << int(d); }
struct Packed {
    [[no_unique_address]] std::monostate m;
};
struct MutableMap {
    using mapped_type = int;
    map<int, int> m{{1, 2}, {3, 4}};

    auto begin() { return m.begin(); }
    auto end() { return m.end(); }
};
struct Ring {
    using container_type = vector<int>;
    vector<int> c;
    int head;
};
struct Hashing {
    using hasher = KeyHash;
    int a;
};
struct MutableBit {
    int a;

    void flip() { a ^= 1; }
    operator bool() { return a; }
    friend ostream &operator<<(ostream &os, const MutableBit&) { return os << "bit"; }
};
struct Heap : priority_queue<int> {};
struct OpenHeap : priority_queue<int> {
    using priority_queue<int>::c;
};
struct Buffer {
    using container_type = vector<int>;
    vector<int> c;
    int head;

    void pop() { c.pop_back(); }
};
class Hidden {
protected:
    vector<int> c{1, 2};

public:
    using container_type = vector<int>;

    void pop() { c.pop_back(); }
    friend ostream &operator<<(ostream &os, const Hidden&) { return os << "hidden"; }
};
// text that prints its parts itself, so that each build of a level builds the levels below again
struct Outline {
    int x;
    vector<Outline> next;

    friend string debugString(const Outline &a) { return DebugLite::to_string(std::tie(a.x, a.next)); }
};
struct Nested {
    int x;
    vector<vector<Nested>> next;
};

struct Filler {
    std::mt19937 rng;

    template<typename T>
    void fill(T &x) {
        if constexpr (std::is_same_v<T, int>) { x = rng() % 6 == 0 ? rng() % 2 ? INF32 : -INF32 : (int(rng() % 20001) - 10000) / (rng() % 3 ? 100 : 1); }
        else if constexpr (std::is_same_v<T, double>) { x = rng() % 40 == 0 ? 1e-17 : (int(rng() % 16001) - 8000) / 8.0; }
        else if constexpr (std::is_same_v<T, string>) { x.assign(rng() % 12 * (rng() % 9 == 0 ? 9 : 1), "q\n"[rng() % 8 == 0]); }
        else if constexpr (std::is_same_v<T, Raw>) {
            static const char *TEXTS[] = {"1", "-20", "+5", "1.5", "2e5", "e4", ".5", "1-2", "INF", "-INF", "", "-", "3\n", "ab\ncd", "x\n\ny", "1."};
            x.s = TEXTS[rng() % 16];}
        else if constexpr (requires { x.fields; }) {
            x.fields.resize(rng() % 4);
            for (auto &[name, y] : x.fields) { name = rng() % 5 ? string(1 + rng() % 3, 'k') : ""; fill(y); }}
        else if constexpr (requires { typename T::mapped_type; }) {
            for (int k = int(rng() % 4); k > 0; --k) {
                typename T::key_type a;
                typename T::mapped_type b;
                fill(a); fill(b);
                x.insert({a, b});}}
        else if constexpr (requires { x.resize(1); }) {
            x.resize(std::is_arithmetic_v<typename T::value_type> && rng() % 100 == 0 ? 330 + rng() % 700 : rng() % 5);
            for (auto &y : x) { fill(y); }}
        else { std::apply([&](auto &...y) { (fill(y), ...); }, x); }}
};
uint seed = 335597;
int rounds = 500;
template<typename T>
void randomSame(const string &label) {
    Filler f{std::mt19937(seed)};
    for (int rep = 0; rep < rounds; ++rep) {
        T x{};
        f.fill(x);
        same(x, label + " seed=" + std::to_string(seed) + " case=" + std::to_string(rep));}}

using Row = vector<int>;
using Grid = vector<Row>;
void testRandom() {
    randomSame<vector<Grid>>("depth 3");
    randomSame<vector<vector<vector<vector<double>>>>>("depth 4 of floats");
    randomSame<vector<vector<Raw>>>("stream texts");
    randomSame<map<int, Grid>>("map of matrices");
    randomSame<unordered_multimap<int, string>>("unordered multimap");
    randomSame<vector<tuple<int, Grid, double>>>("tuples of matrices");
    randomSame<vector<Fields<Grid>>>("records in a sequence");
    randomSame<map<int, Fields<Fields<Grid>>>>("nested records in a map");
    randomSame<Fields<tuple<int, Fields<Grid>, Grid>>>("records in tuples in records");
    randomSame<vector<vector<Fields<string>>>>("records of strings");
    randomSame<Fields<map<string, tuple<string, Fields<Grid>>>>>("records in maps in records");
    randomSame<vector<vector<pair<double, vector<Fields<double>>>>>>("padded floats in records");}

void testNodes() {
    for (int n = 0; n < 5; ++n) { SAME(Unlabelled{n}); }
    SAME(Unlabelled{3000});
    for (int n : {0, 1, 6, 7, 8, 499, 500, 501, 999, 1000, 1001, 3000}) {
        for (int gap : {-1, 5}) {
            SAME(Nodes{n, gap});
            SAME(vector<Nodes>{{n, gap}, {3}});
            SAME(vector<Nodes>(2, Nodes{n, gap}));}
        SAME(ValueNodes{{1, 20}, n});
        SAME(vector<ValueNodes>{{{1, 20}, n}, {{}, n}, {{3}, 2}});
        SAME(Fields<ValueNodes>{{{"a", {{1, 20}, n}}, {"b", {{}, 1}}}});}
    for (int d = 0; d < 6; ++d) {
        SAME(Deep{d, {{1, 2}, {30}}});
        SAME(vector<Deep>{{d, {{1}, {2}}}, {1, {}}});
        SAME(map<int, Deep>{{100, {d, {{1}, {2}}}}, {2, {1, {}}}});}}

// both headers cut the text of a call's arguments into the same names
void testNames() {
    std::mt19937 rng(20261224);
    const string alphabet = "ab18,,,  .''\"\\()[]{}<>";
    for (int i = 0; i < 20000; ++i) {
        string names;
        for (int n = int(rng() % 24); n > 0; --n) { names += alphabet[rng() % alphabet.size()]; }
        if (Debug::split(names) != DebugLite::split(names)) {
            std::clog << "FAIL: names of [" << names << "]\n";
            std::abort();}}}

// chains of one-element sequences, whose builds must not multiply with the depth, and types only near a protocol
void testChains() {
    Chain c{0, {}};
    Link l{0, {}};
    for (int i = 1; i <= 100; ++i) {
        Chain d{i, {}};
        d.next.push_back(std::move(c));
        c = std::move(d);
        Link m{i, {}};
        m.next.push_back(std::move(l));
        l = std::move(m);}
    SAME(c); SAME(l);
    SAME(vector<Link>(2, l));
    SAME(vector<vector<vector<Row>>>{{{{1, 20}, {3}}}});
    // two sequences measured one after the other: the exponent form and widths of the first must not reach the second
    SAME(tuple(vector<vector<double>>{{1e20}, {1}}, vector<vector<double>>{{0.5}, {2}}, vector<vector<int>>{{1}, {2}}));
    SAME(ViewText{1}); SAME(Switch{2});
    SAME(Fields<Raw>{{{"a", {""}}, {"b", {"1"}}, {"c", {""}}}});
    SAME(std::views::iota(int64_t(0), int64_t(1500)));
    // a range that iterates only when not const, with none, one or several elements
    vector<int> row{1, 20, 3};
    vector<vector<int>> rows{{1}, {20, 3}, {4, 500}};
    for (size_t n = 0; n <= 3; ++n) {
        SAME(rows | std::views::filter([n](const vector<int> &x) { return x.size() < n; }));
        SAME(row | std::views::filter([n](int x) { return x <= int(n); }));}}

// two children per level: work that multiplies with the depth runs into the time limit
void testBranches() {
    Chain c{0, {}};
    Link l{0, {}};
    for (int i = 1; i <= 1000; ++i) {
        Chain d{i, {}};
        d.next.push_back({-i, {}}); d.next.push_back(std::move(c));
        c = std::move(d);
        if (i > 200) { continue; }
        Link m{i, {}};
        m.next.push_back({-i, {}}); m.next.push_back(std::move(l));
        l = std::move(m);}
    SAME(c); SAME(l);
    Nested t{0, {}};
    for (int i = 1; i <= 100; ++i) {
        Nested u{i, {}};
        u.next.resize(2); u.next[0].push_back(std::move(t));
        t = std::move(u);}
    SAME(t);
    Outline o{0, {}};
    for (int i = 1; i <= 12; ++i) {
        Outline u{i, {}};
        u.next.push_back(std::move(o));
        o = std::move(u);}
    SAME(o);
    // cut to six texts: laying out all of them takes memory quadratic in their number
    string rows;
    for (int i = 0; i < 20; ++i) { rows += "1 2 3 4 5\n"; }
    SAME(vector<Raw>(5000, Raw{rows}));}

void testLookalikes() {
    SAME(unordered_set<Key, KeyHash>{{1}, {5}, {3}});
    SAME(unordered_map<Key, int, KeyHash>{{{1}, 2}, {{5}, 3}, {{3}, 4}});
    SAME(Dir::UP); SAME(vector<Dir>{Dir::UP, Dir::DOWN});
    SAME(Level::LOW); SAME(Level::HIGH);
    SAME(Packed{}); SAME(MutableMap{}); SAME(Ring{{1, 2}, 7}); SAME(Hashing{5});
    SAME(Buffer{{1, 2}, 7}); SAME(Hidden{}); SAME(MutableBit{1});
    Heap h;
    OpenHeap o;
    h.push(1); h.push(6); o.push(1); o.push(6);
    SAME(h); SAME(o);}

void testLibrary() {
    vector<int> v{5, -2, 30, INF32, 7};
    auto plus = [](int a, int b) { return a + b; };
    SAME(SegmentTreeLite<int, decltype(plus)>(vector<int>{5, -2, 30, 7}, plus, 0));
    SAME(SegmentTree<Min<int>>(v));
    PersistentSegmentTreeLite<int, decltype(plus)> p(v, plus, 0);
    p.set(p.set(0, 1, 40), 2, -8);
    SAME(p);
    Bitset b(70);
    b.set(3); b.set(69);
    SAME(b);
    SAME(vector<Bitset>{b, b});
    SAME(PLite<int>{3, INF32});
    SAME(vector<PLite<double>>{{1.5, 2}, {-3, 0.25}});
    SAME(GraphEdgeLite{1, 2, 3});}

int main() {
    if (const char *s = std::getenv("CP_TEST_SEED")) { seed = uint(std::stoul(s)); }
    if (const char *s = std::getenv("CP_TEST_ITERATIONS")) { rounds = min(std::stoi(s), 1000); }
    testNodes();
    testNames();
    testChains();
    testBranches();
    testLookalikes();
    testLibrary();
    testRandom();
    std::clog << "\033[1;32mPASS: 1-Core_02-debug_lite_shared_tester\033[0m\n";}
