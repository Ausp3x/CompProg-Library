#include "../../01-Core/01-template.hpp"

constexpr const char *GREEN = "\033[1;32m";
constexpr const char *RED = "\033[1;31m";
constexpr const char *RESET = "\033[0m";

void fail(const string &expr, int line) {
    std::clog << RED << "FAIL: 01-template_tester.cpp:" << line << ": " << expr << RESET << '\n';
    std::abort();}

void require(bool ok, const string &expr, int line) {
    if (!ok) {
        fail(expr, line);}}

void pass() {
    std::clog << GREEN << "PASS: 1-Core_01-template_tester" << RESET << '\n';}

#define REQUIRE(expr) require((expr), #expr, __LINE__)

void testAliases() {
    static_assert(std::is_same_v<uint, std::uint32_t>);
    static_assert(std::is_same_v<lng, std::int64_t>);
    static_assert(std::is_same_v<ulng, std::uint64_t>);
    static_assert(std::is_same_v<lll, __int128_t>);
    static_assert(std::is_same_v<ulll, __uint128_t>);
    static_assert(sizeof(lll) == 16);
    static_assert(sizeof(ulll) == 16);

    lll big = (lll(1) << 100) + 123;
    ulll ubig = (ulll(1) << 127) + 456;
    REQUIRE(big > (lll(1) << 100));
    REQUIRE(ubig > (ulll(1) << 127));}

void testMacrosAndConstants() {
    static_assert(INF32 == 1061109567);
    static_assert(INF64 == 4557430888798830399LL);
    static_assert(2 * INF32 < std::numeric_limits<int>::max());
    static_assert(2 * INF64 < std::numeric_limits<lng>::max());

    pair<int, string> p = {3, "a"};
    REQUIRE(p.fi == 3);
    p.se = "b";
    REQUIRE(p.second == "b");

    vector<int> v;
    v.pb(4);
    v.pb(7);
    REQUIRE((v == vector<int>{4, 7}));}

void testIndexedSet() {
    indexed_set<int> s;
    for (int x : vector<int>{5, 1, 3, 3, -2, 10}) {
        s.insert(x);}
    REQUIRE(s.size() == 5);
    REQUIRE(*s.find_by_order(0) == -2);
    REQUIRE(*s.find_by_order(1) == 1);
    REQUIRE(*s.find_by_order(2) == 3);
    REQUIRE(*s.find_by_order(3) == 5);
    REQUIRE(*s.find_by_order(4) == 10);
    REQUIRE(s.find_by_order(5) == s.end());
    REQUIRE(s.order_of_key(-3) == 0);
    REQUIRE(s.order_of_key(-2) == 0);
    REQUIRE(s.order_of_key(0) == 1);
    REQUIRE(s.order_of_key(4) == 3);
    REQUIRE(s.order_of_key(11) == 5);

    s.erase(3);
    REQUIRE(s.size() == 4);
    REQUIRE(*s.find_by_order(2) == 5);
    REQUIRE(s.order_of_key(10) == 3);

    indexed_set<pair<int, int>> ms;
    ms.insert({4, 0});
    ms.insert({4, 1});
    ms.insert({2, 0});
    REQUIRE(ms.order_of_key({4, 0}) == 1);
    REQUIRE(ms.order_of_key({4, 2}) == 3);
    REQUIRE((*ms.find_by_order(1) == pair<int, int>{4, 0}));

    indexed_map<int, string> im;
    im[5] = "five"; im[1] = "one"; im[3] = "three";
    REQUIRE(im.size() == 3);
    REQUIRE(im.find_by_order(0)->first == 1 && im.find_by_order(0)->second == "one");
    REQUIRE(im.find_by_order(2)->first == 5 && im.find_by_order(2)->second == "five");
    REQUIRE(im.find_by_order(3) == im.end());
    REQUIRE(im.order_of_key(0) == 0 && im.order_of_key(3) == 1 && im.order_of_key(4) == 2 && im.order_of_key(100) == 3);
    im.erase(3);
    REQUIRE(im.size() == 2 && im.order_of_key(5) == 1 && im.find_by_order(1)->second == "five");
    im[1] = "uno";
    REQUIRE(im.size() == 2 && im.find_by_order(0)->second == "uno");

    std::mt19937 rng(std::getenv("CP_TEST_SEED") ? uint(std::stoul(std::getenv("CP_TEST_SEED"))) : 0x51cedu);
    int rounds = std::getenv("CP_TEST_ITERATIONS") ? std::stoi(std::getenv("CP_TEST_ITERATIONS")) : 5000;
    indexed_set<int> got;
    set<int> want;
    indexed_map<int, int> gotMap;
    map<int, int> wantMap;
    for (int step = 0; step < rounds; step++) {
        int x = int(rng() % 401) - 200;
        if (rng() & 1) { got.insert(x); want.insert(x); gotMap[x] = step; wantMap[x] = step; }
        else { got.erase(x); want.erase(x); gotMap.erase(x); wantMap.erase(x); }
        REQUIRE(got.size() == want.size() && gotMap.size() == wantMap.size());
        int k = 0;
        for (int y : want) { REQUIRE(*got.find_by_order(k++) == y); }
        REQUIRE(got.find_by_order(k) == got.end());
        k = 0;
        for (auto [key, value] : wantMap) {
            auto it = gotMap.find_by_order(k++);
            REQUIRE(it->first == key && it->second == value);}
        REQUIRE(gotMap.find_by_order(k) == gotMap.end());
        int q = int(rng() % 501) - 250;
        REQUIRE(got.order_of_key(q) == size_t(std::distance(want.begin(), want.lower_bound(q))));
        REQUIRE(gotMap.order_of_key(q) == size_t(std::distance(wantMap.begin(), wantMap.lower_bound(q))));}}

// A namespace with a << of its own hides the global one: a using-declaration brings it back, while a friend defined in a struct
// outside the namespace and a value printed from global scope need none.
struct Wide {
    lll x = 0; ulll y = 0;
    friend ostream &operator<<(ostream &os, const Wide &w) { return os << w.x << ' ' << w.y; }
};
template<typename T> concept WritableOutside = requires(ostream &os, const T &x) { os << x; };
namespace hiding {
    struct Own {};
    ostream &operator<<(ostream &os, Own) { return os << "own"; }
    template<typename T> concept Writable = requires(ostream &os, const T &x) { os << x; };
    static_assert(Writable<Own> && Writable<lng> && !Writable<lll> && !Writable<ulll>);
    void wide(ostream &os, const Wide &w) { os << Own{} << ' ' << w; }
} // namespace hiding
namespace shown {
    struct Own {};
    ostream &operator<<(ostream &os, Own) { return os << "own"; }
    using ::operator<<;
    template<typename T> concept Writable = requires(ostream &os, const T &x) { os << x; };
    static_assert(Writable<Own> && Writable<lll> && Writable<ulll>);
    void wide(ostream &os, lll x) { os << Own{} << ' ' << x; }
} // namespace shown
namespace owned {  // a program's own << for __int128 beside the library's: the non-template wins
    ostream &operator<<(ostream &os, const __int128 &) { return os << "mine"; }
    ostream &operator<<(ostream &os, unsigned __int128) { return os << "yours"; }
    using ::operator<<;
    void wide(ostream &os, lll x, ulll y) { os << x << ' ' << y; }
} // namespace owned

struct Named {
    operator int() const { return 7; }
};

void testWideOutput() {
    static_assert(WritableOutside<lll> && WritableOutside<ulll> && WritableOutside<Named>);
    static_assert(std::is_same_v<decltype(std::declval<ostream &>() << lll(0)), ostream &>);
    auto text = [](auto x) { std::ostringstream os; os << x; return os.str(); };
    const lll low = std::numeric_limits<lll>::min(), high = std::numeric_limits<lll>::max();
    REQUIRE(text(lll(0)) == "0" && text(ulll(0)) == "0" && text(lll(-1)) == "-1" && text(lll(10)) == "10" && text(lll(-90)) == "-90");
    REQUIRE(text(low) == "-170141183460469231731687303715884105728" && text(high) == "170141183460469231731687303715884105727");
    REQUIRE(text(ulll(-1)) == "340282366920938463463374607431768211455" && text(ulll(1) << 64) == "18446744073709551616");
    REQUIRE(text(Named{}) == "7" && text('a') == "a" && text(true) == "1" && text(1.5) == "1.5");
    std::ostringstream os;
    os << std::setw(5) << std::setfill('*') << lll(-12) << '|' << std::left << std::setw(4) << ulll(3) << '|' << lll(4);
    REQUIRE(os.str() == "**-12|3***|4");
    os.str(""); os << std::hex << std::showbase << std::showpos << lll(255) << ' ' << std::oct << ulll(8);  // no base, no plus sign
    os << std::internal << std::setfill('.') << std::setw(6) << lll(-12);  // the fill stands before the sign
    REQUIRE(os.str() == "255 8...-12");
    os.flags(std::ios_base::dec);
    os.str(""); hiding::wide(os, {low, 5}); os << ' '; shown::wide(os, -6); os << ' '; owned::wide(os, -6, 6);
    REQUIRE(os.str() == "own -170141183460469231731687303715884105728 5 own -6 mine yours");
    std::mt19937_64 rng(std::getenv("CP_TEST_SEED") ? std::stoull(std::getenv("CP_TEST_SEED")) : 1);
    for (int i = 0; i < 20000; i++) {  // the digits read back, and against the 64-bit << on the values it holds
        ulll u = ((ulll(rng()) << 64) | rng()) >> (rng() % 128); lll x = lll(u);
        if (rng() & 1) { x = lll(-u); }
        string s = text(x), t = text(u); bool negative = s[0] == '-';
        ulll a = 0, b = 0;
        for (char c : s.substr(negative)) { REQUIRE('0' <= c && c <= '9'); a = 10 * a + ulll(c - '0'); }
        for (char c : t) { b = 10 * b + ulll(c - '0'); }
        REQUIRE(negative == (x < 0) && (negative ? -a : a) == ulll(x) && b == u && s[negative] != (x ? '0' : '1') && t[0] != (u ? '0' : '1'));
        lng y = lng(rng()) >> (rng() % 64);
        REQUIRE(text(lll(y)) == std::to_string(y) && text(ulll(ulng(y))) == std::to_string(ulng(y)));}}

struct Counted {
    int value;
    inline static int comparisons = 0, assignments = 0;

    bool operator<(const Counted &x) const { comparisons++; return value < x.value; }
    bool operator>(const Counted &x) const { comparisons++; return value > x.value; }
    Counted &operator=(const Counted &x) { assignments++; value = x.value; return *this; }
};

void testChminChmax() {
    static_assert([]() {
        int x = 5;
        bool a = chmax(x, 7);
        bool b = chmax(x, 7);
        bool c = chmin(x, 2);
        bool d = chmin(x, 2);
        return a && !b && c && !d && x == 2;}());
    static_assert(std::is_same_v<decltype(chmax(std::declval<int&>(), std::declval<const int&>())), bool>);
    static_assert(std::is_same_v<decltype(chmin(std::declval<int&>(), std::declval<const int&>())), bool>);

    int x = 0;
    REQUIRE(chmax(x, 1) && x == 1);
    REQUIRE(!chmax(x, 1) && x == 1);
    REQUIRE(!chmax(x, -5) && x == 1);
    REQUIRE(chmin(x, -5) && x == -5);
    REQUIRE(!chmin(x, -5) && x == -5);
    REQUIRE(!chmin(x, 100) && x == -5);

    int low = std::numeric_limits<int>::min(), high = std::numeric_limits<int>::max();
    REQUIRE(chmax(low, high) && low == high);
    lng a = std::numeric_limits<lng>::max(), b = std::numeric_limits<lng>::min();
    REQUIRE(chmin(a, b) && a == b);
    REQUIRE(!chmax(a, a) && !chmin(a, a));
    Counted c{3}, d{5};
    REQUIRE(chmax(c, d) && c.value == 5);
    REQUIRE(!chmax(c, d));
    REQUIRE(Counted::comparisons == 2 && Counted::assignments == 1);
    double nan = std::numeric_limits<double>::quiet_NaN(), value = 1;
    REQUIRE(!chmin(value, nan) && !chmax(value, nan) && value == 1);
    REQUIRE(!chmin(nan, value) && std::isnan(nan));

    string s = "abc";
    REQUIRE(chmax(s, string("abd")) && s == "abd");
    REQUIRE(!chmax(s, string("abb")) && s == "abd");
    REQUIRE(chmin(s, string("aaa")) && s == "aaa");}

int main() {
    testAliases();
    testMacrosAndConstants();
    testIndexedSet();
    testChminChmax();
    testWideOutput();
    pass();}
