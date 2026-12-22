#ifdef DEBUG_LITE
#include "../../01-Core/02-debug_lite.hpp"
#else
#include "../../01-Core/02-debug.hpp"
#endif

constexpr const char *GREEN = "\033[1;32m";
constexpr const char *RED = "\033[1;31m";
constexpr const char *RESET = "\033[0m";

int sideEffects = 0;

int bump() {
    sideEffects++;
    return sideEffects;}

void fail(const string &expr, int line) {
    std::clog << RED << "FAIL: 02-debug_no-local_tester.cpp:" << line << ": " << expr << RESET << '\n';
    std::abort();}

void require(bool ok, const string &expr, int line) {
    if (!ok) {
        fail(expr, line);}}

void pass() {
    std::clog << GREEN << "PASS: 1-Core_02-debug_no-local_tester" << RESET << '\n';}

#define REQUIRE(expr) require((expr), #expr, __LINE__)

int main() {
    std::ostringstream oss;
    auto *old = cerr.rdbuf(oss.rdbuf());

    int x = 0;
    debug(doesNotExist(), UnknownType{});
    trace(doesNotExist());
    debug();
    debug(++x, bump());
    trace((++x, "scope"));
    REQUIRE(x == 0);
    REQUIRE(sideEffects == 0);

    if (true) {
        debug(++x);}
    else {
        x = 100;}
    REQUIRE(x == 0);

    for (int i = 0; i < 5; i++) {
        debug(++x, bump());
        trace((++x, "loop"));}
    REQUIRE(x == 0);
    REQUIRE(sideEffects == 0);

    int y = (debug(++x, bump()), 42);
    REQUIRE(y == 42);
    REQUIRE(x == 0);
    REQUIRE(sideEffects == 0);

    static_assert(std::is_same_v<decltype(debugv(x)), int&> && std::is_same_v<decltype(debugv(x + 1)), int>);
    REQUIRE(&debugv(x) == &x);
    REQUIRE(debugv(++x) == 1);
    REQUIRE(x == 1);
    REQUIRE(debugv(bump()) * 2 == 2);
    REQUIRE(sideEffects == 1);
    REQUIRE((debugv(vector<int>{1, 2}).size() == 2));

    cerr.rdbuf(old);
    REQUIRE(oss.str().empty());
    pass();}
