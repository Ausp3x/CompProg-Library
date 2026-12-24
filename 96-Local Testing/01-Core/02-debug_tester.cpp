// The literal tests of both headers: 02-debug_lite_tester.cpp includes this file; DEBUG_LITE guards what Debug Lite leaves out.
#include "02-debug_test_support.hpp"

void testScalars() {
    check(true, "true", "bool true");
    check(false, "false", "bool false");
    check(0, "0", "int zero");
    check(-7, "-7", "negative int");
    check(int8_t(-128), "-128", "signed byte numeric");
    check(uint8_t(255), "255", "unsigned byte numeric");
    check(int16_t(-32768), "-32768", "16-bit minimum");
    check(uint16_t(65535), "65535", "unsigned 16-bit maximum");

    // INF32 = 1061109567, INF64 = 4557430888798830399
    check(1061109566, "1061109566", "INF32 - 1");
    check(1061109567, "INF", "INF32");
    check(2147483647, "INF", "32-bit maximum");
    check(-1061109566, "-1061109566", "-INF32 + 1");
    check(-1061109567, "-INF", "-INF32");
    check(std::numeric_limits<int>::min(), "-INF", "32-bit minimum");
    check(lng(1061109567), "1061109567", "INF32 in 64 bits is a number");
    check(lng(4557430888798830398), "4557430888798830398", "INF64 - 1");
    check(lng(4557430888798830399), "INF", "INF64");
    check((long long)(4557430888798830399), "INF", "INF64 as long long");
    check(std::numeric_limits<lng>::max(), "INF", "64-bit maximum");
    check(lng(-4557430888798830398), "-4557430888798830398", "-INF64 + 1");
    check(lng(-4557430888798830399), "-INF", "-INF64");
    check(std::numeric_limits<lng>::min(), "-INF", "64-bit minimum");
    check(uint(1061109567), "1061109567", "unsigned 32-bit INF32 prints its value");
    check(std::numeric_limits<uint>::max(), "4294967295", "unsigned 32-bit maximum");
    check(ulng(4557430888798830399), "4557430888798830399", "unsigned 64-bit INF64 prints its value");
    check(std::numeric_limits<ulng>::max(), "18446744073709551615", "unsigned 64-bit maximum");

    check(lll(0), "0", "lll zero");
    check(lll(4557430888798830399), "4557430888798830399", "128-bit INF64 prints its value");
    check(lll(1) << 100, "1267650600228229401496703205376", "lll positive large");
    check(-(lll(1) << 100), "-1267650600228229401496703205376", "lll negative large");
    check(std::numeric_limits<lll>::min(), "-170141183460469231731687303715884105728", "signed 128 min");
    check(std::numeric_limits<lll>::max(), "170141183460469231731687303715884105727", "signed 128 max");
    check(ulll(0), "0", "ulll zero");
    check(std::numeric_limits<ulll>::max(), "340282366920938463463374607431768211455", "unsigned 128 max");
    for (int i = -128; i <= 255; i++) {
        check(i, std::to_string(i), "bounded exhaustive int");
        check(lll(i), std::to_string(i), "bounded exhaustive signed 128");
        if (i >= 0) { check(ulll(i), std::to_string(i), "bounded exhaustive unsigned 128"); }}

    check(nullptr, "nullptr", "nullptr");
    check(Raw{"S(7)"}, "S(7)", "ostreamable object");
    check(Residue{12}, "12", "class with val() prints its value");
    check(Color::Red, "2", "scoped enum with uint8 underlying type");
    check(Wide::Low, "-5", "scoped enum with lng underlying type");
    check(Three, "3", "unscoped enum through stream promotion");
    check(Huge, "INF", "unscoped enum at INF32");
    check(SixtyFive, "65", "unscoped uint8 enum prints the number, not the raw byte");
    check(LowerA, "97", "unscoped char enum prints the number, not the character");
    check(Cell::Wall, "#", "scoped char enum with user operator<< streams");
    check(Zero, "zero", "unscoped byte enum with user operator<< streams");
    check(Streamed::X, "streamed", "streamable enum keeps its operator<<");
    check(vector<Color>{Color::Red, Color::Red}, "{2, 2}", "enum range");}

void testFloats() {
    constexpr double INFINITE = std::numeric_limits<double>::infinity();
    check(1.25, "1.25", "double");
    check(1e-9, "1e-09", "double tiny magnitude keeps its digits");
    check(0.1, "0.1", "double shortest round trip");
    check(0.1f, "0.1", "float shortest round trip");
    check(-0.0, "-0", "negative zero");
    check(100.0, "100", "integral double");
    check(123456789.0, "123456789", "nine digit double");
    check(2e9, "2e+09", "double over INF32 is a number");
    check(1e16, "1e+16", "large double switches to exponent");
    check(INFINITE, "INF", "infinity");
    check(-INFINITE, "-INF", "negative infinity");
    check(std::numeric_limits<float>::infinity(), "INF", "float infinity");
    check(-std::numeric_limits<long double>::infinity(), "-INF", "long double negative infinity");
    check(std::numeric_limits<double>::quiet_NaN(), "nan", "nan");
    check(-std::numeric_limits<double>::quiet_NaN(), "nan", "nan with its sign bit set");
    check(std::complex<double>(1.5, -2), "(1.5, -2)", "complex");
    check(std::numeric_limits<double>::max(), "1.7976931348623157e+308", "double max");
    check(std::numeric_limits<double>::denorm_min(), "5e-324", "double denormal min");
    // Shortest round-trip decimal of the long double nearest 1/3 per format (x87, binary128, binary64), from Python fractions.
    constexpr int LD_DIGITS = std::numeric_limits<long double>::digits;
    static_assert(LD_DIGITS == 64 || LD_DIGITS == 113 || LD_DIGITS == 53, "add the 1/3 expectation for this long double format");
    check(1.0L / 3,
          LD_DIGITS == 64 ? "0.33333333333333333334" : LD_DIGITS == 113 ? "0.3333333333333333333333333333333333" : "0.3333333333333333",
          "long double shortest round trip");

    uint seed = testSeed();
    std::mt19937_64 rng(seed);
    for (int rep = 0; rep < testRounds(); rep++) {
        double x = std::bit_cast<double>(rng());
        if (!std::isfinite(x)) { continue; }
        string s = Debug::to_string(x);
        char *end = nullptr;
        double back = std::strtod(s.c_str(), &end);
        string label = " seed=" + std::to_string(seed) + " case=" + std::to_string(rep) + " text=" + s;
        require(end == s.c_str() + s.size() && back == x && std::signbit(back) == std::signbit(x), "double text round trips exactly" + label);
        int digits = 0;
        for (char c : s) {
            if (c == 'e') { break; }
            if (std::isdigit(static_cast<unsigned char>(c)) && (digits || c != '0')) { digits++; }}
        bool exact_integer = s.find('.') == string::npos && s.find('e') == string::npos && x == std::trunc(x);
        require(digits <= 17 || exact_integer, "double text uses at most 17 significant digits unless it is an exact integer" + label);
        float f = std::bit_cast<float>(uint(rng()));
        if (!std::isfinite(f)) { continue; }
        string t = Debug::to_string(f);
        float fback = std::strtof(t.c_str(), &end);
        require(end == t.c_str() + t.size() && fback == f && std::signbit(fback) == std::signbit(f), "float text round trips exactly" + label);}}

void testStrings() {
    check(string(""), "\"\"", "empty string");
    check(string("abc"), "\"abc\"", "string");
    check(std::string_view("sv"), "\"sv\"", "string_view");
    check("lit", "\"lit\"", "string literal");
    char text[] = "mut";
    check(text, "\"mut\"", "char array");
    char *pointer = text;
    check(pointer, "\"mut\"", "char pointer");
    const char *constant = "con", *nil = nullptr;
    check(constant, "\"con\"", "const char pointer");
    check(nil, "nullptr", "null const char pointer");
    char *mut_nil = nullptr;
    check(mut_nil, "nullptr", "null char pointer");

    check(string("a\0b\a\b\t\n\v\f\r\x1b\x7f\x01", 13), R"("a\0b\a\b\t\n\v\f\r\x1b\x7f\x01")", "control characters in a string");
    check(string("say \"hi\" \\ it's"), "\"say \"hi\" \\ it's\"", "quotes and backslashes stay raw");
    check(string("\xc3\xa9"), "\"\xc3\xa9\"", "UTF-8 stays raw");
    const map<int, string> NAMED = {{0, "\\0"}, {7, "\\a"}, {8, "\\b"}, {9, "\\t"}, {10, "\\n"}, {11, "\\v"}, {12, "\\f"}, {13, "\\r"}};
    for (int i = 0; i < 256; i++) {
        char hex[8];
        std::snprintf(hex, sizeof(hex), "\\x%02x", uint(i));
        string body = NAMED.count(i) ? NAMED.at(i) : i < 32 || i == 127 ? string(hex) : string(1, char(i));
        check(char(i), "'" + body + "'", "every character byte " + std::to_string(i));}

    check(string(1000, 'x'), '"' + string(1000, 'x') + '"', "string of 1000 characters in full");
    check(string(30, 'a') + string(941, 'b') + string(30, 'c'),
          '"' + string(30, 'a') + "... 941 more ..." + string(30, 'c') + '"', "string of 1001 characters");
    check(Raw{string(1000, 'x')}, string(1000, 'x'), "stream text of 1000 characters in full");
    check(Raw{string(30, '1') + string(941, '2') + string(30, '3')},
          string(30, '1') + "... 941 more ..." + string(30, '3'), "stream text of 1001 characters");
    check(Raw{string(1000, 'x') + "\n\n"}, string(1000, 'x'), "dropped line breaks do not count");
#ifndef DEBUG_LITE
    check(Debug::all(string(1001, 'x')), '"' + string(1001, 'x') + '"', "all prints a long string in full");
    check(Debug::all(Raw{string(1001, 'x')}), string(1001, 'x'), "all prints a long stream text in full");
#endif

    check(Raw{"ab\ncd\n\n"}, "ab\ncd", "trailing line breaks dropped, inner kept");
    check(Raw{""}, "", "empty stream text");
    check(vector<Raw>{{"ab\ncd\n"}, {"ab\ncd"}}, "{ab\n cd, ab\n     cd}", "text lines hang under their first column");

    check(bitset<0>(), "", "empty bitset");
    check(bitset<5>(string("10101")), "10101", "bitset");
    check(bitset<1000>(), string(1000, '0'), "bitset of 1000 bits in full");
    check(bitset<1001>(), string(30, '0') + "... 941 more ..." + string(30, '0'), "bitset of 1001 bits");}

void testTuplesAndAggregates() {
    check(pair<int, string>{2, "x"}, "(2, \"x\")", "pair");
    check(tuple<>{}, "()", "empty tuple");
    check(tuple<int, string, bool>{1, "a", true}, "(1, \"a\", true)", "tuple");
    check(Custom::TupleLike{2, "x"}, "(2, \"x\")", "custom tuple protocol");

#ifndef DEBUG_LITE
    static_assert(Debug::aggregateSize<Agg0>() == 0 && Debug::aggregateSize<Agg1>() == 1 && Debug::aggregateSize<Agg2>() == 2);
    static_assert(Debug::aggregateSize<Agg7>() == 7 && Debug::aggregateSize<Agg8>() == 8 && Debug::aggregateSize<Agg9>() == 9);
    static_assert(Debug::aggregateSize<Arrays>() == 3 && Debug::aggregateSize<NoDefault>() == 2);
    static_assert(Debug::aggregateSize<WideFirst>() == 2 && Debug::aggregateSize<WideLast>() == 2);
    static_assert(Debug::aggregateSize<InitFirst>() == 2 && Debug::aggregateSize<InitMiddle>() == 3 && Debug::aggregateSize<InitLast>() == 3);
    check(InitFirst{}, "(3, 4)", "aggregate whose first member has only a default initializer");
    check(InitMiddle{}, "(1, 3, 4)", "aggregate whose middle member has only a default initializer");
    check(InitLast{}, "(1, 2, 3)", "aggregate whose last member has an explicit default constructor");
#endif
    check(WideFirst{7, 3}, "(7, 3)", "aggregate whose first member converts from anything");
    check(WideLast{3, 7}, "(3, 7)", "aggregate whose last member converts from anything");
    check(Arrays{{1, 2}, 3, {4, 5}}, "({1, 2}, 3, {4, 5})", "aggregate with array members");
#ifndef DEBUG_LITE
    check(NoDefault{3, 4}, "(3, 4)", "aggregate whose first member has no default");
#endif
    check(Agg0{}, "{}", "empty aggregate");
    check(Agg1{4}, "(4)", "aggregate size 1");
    check(Agg2{4, "q"}, "(4, \"q\")", "aggregate size 2");
    check(Agg3{1, false, 'z'}, "(1, false, 'z')", "aggregate size 3");
    check(Agg4{1, 2, 3, 4}, "(1, 2, 3, 4)", "aggregate size 4");
    check(Agg5{1, 2, 3, 4, 5}, "(1, 2, 3, 4, 5)", "aggregate size 5");
    check(Agg6{1, 2, 3, 4, 5, 6}, "(1, 2, 3, 4, 5, 6)", "aggregate size 6");
    check(Agg7{1, 2, 3, 4, 5, 6, 7}, "(1, 2, 3, 4, 5, 6, 7)", "aggregate size 7");
    check(Agg8{1, 2, "c", {3, 4}, {5, 6}, {7, "d", true}, {8, 9}, false}, "(1, 2, \"c\", {3, 4}, (5, 6), (7, \"d\", true), {8, 9}, false)",
          "aggregate size 8");
#ifndef DEBUG_LITE
    check(Agg9{1, 2, 3, 4, 5, 6, 7, 8, 9}, "<aggregate: provide operator<< or debugView>", "aggregate over supported size");
#endif

    check(std::optional<int>{}, "nullopt", "optional absent");
#ifndef DEBUG_LITE
    check(std::nullopt, "nullopt", "nullopt tag");
#endif
    check(std::optional<vector<int>>{{1, 2}}, "optional({1, 2})", "optional vector");
    check(std::optional<std::optional<int>>{std::in_place}, "optional(nullopt)", "nested optional absence");
    check(std::variant<int, string>{3}, "variant[0](3)", "variant first");
    check(std::variant<int, string>{"x"}, "variant[1](\"x\")", "variant string");
    check(std::variant<int, int>{std::in_place_index<1>, 5}, "variant[1](5)", "variant repeated type");
    check(std::variant<std::monostate, int>{}, "variant[0](monostate)", "variant monostate");
    std::variant<int, Custom::ThrowMove> bad, throwing(std::in_place_index<1>);
    try { bad = std::move(throwing); } catch (int) {}
    require(bad.valueless_by_exception(), "test produces valueless variant");
    check(bad, "variant(valueless)", "valueless variant formatting");}

void testRanges() {
    check(array<int, 0>{}, "{}", "empty array");
    check(array<int, 3>{1, 2, 3}, "{1, 2, 3}", "array");
    check(vector<int>{}, "{}", "empty vector");
    check(vector<int>{1, 2, 3}, "{1, 2, 3}", "vector");
    check(deque<int>{4, 5}, "{4, 5}", "deque");
    check(std::list<int>{4, 5}, "{4, 5}", "list");
    check(std::forward_list<int>{4, 5}, "{4, 5}", "forward_list");
    check(vector<char>{'a', '\n'}, "{'a', '\\n'}", "vector of characters");
    int a[] = {8, 9};
    check(a, "{8, 9}", "C array");
    check(std::valarray<int>{8, 9}, "{8, 9}", "valarray");
    check(std::span<int>(a), "{8, 9}", "span");
    check(set<int>{3, 1, 2}, "{1, 2, 3}", "set");
    check(multiset<int>{3, 1, 3}, "{1, 3, 3}", "multiset");
    check(set<pair<int, int>>{{1, 2}}, "{(1, 2)}", "set of pairs");
    check(map<string, int>{{"b", 2}, {"a", 1}}, "{\"a\": 1, \"b\": 2}", "map");
    check(multimap<int, char>{{2, 'x'}, {2, 'y'}}, "{2: 'x', 2: 'y'}", "multimap");
    check(map<int, int>{}, "{}", "empty map");
    check(map<vector<int>, pair<int, int>>{{{1, 2}, {3, 4}}}, "{{1, 2}: (3, 4)}", "map with a sequence key");

    check(std::unordered_set<int>{}, "{}", "empty unordered range");
    check(std::unordered_set<int>{30, 1, 200, 17}, "{1, 17, 30, 200}", "unordered set sorted");
    check(std::unordered_multiset<int>{5, 1, 5}, "{1, 5, 5}", "unordered multiset sorted");
    check(std::unordered_map<string, int>{{"b", 2}, {"c", 3}, {"a", 1}}, "{\"a\": 1, \"b\": 2, \"c\": 3}", "unordered map sorted by key");
    check(std::unordered_multimap<int, char>{{7, 'x'}, {3, 'y'}}, "{3: 'y', 7: 'x'}", "unordered multimap sorted by key");
#ifndef DEBUG_LITE
    std::unordered_set<NoLess> plain{{3}, {1}, {2}};
    vector<int> order;
    for (const NoLess &x : plain) { order.push_back(x.x); }
    check(plain, listed(0, 3, "{", "}", [&](int i) { return "(" + std::to_string(order[i]) + ")"; }), "unordered key without < in iteration order");
#endif

    indexed_set<int> os;
    check(os, "{}", "empty indexed_set");
    for (int x : {5, 1, 3}) { os.insert(x); }
    check(os, "{1, 3, 5}", "indexed_set");
    indexed_map<string, int> om;
    om["b"] = 2; om["a"] = 1;
    check(om, "{\"a\": 1, \"b\": 2}", "indexed_map");
    indexed_set<pair<int, int>> op;
    op.insert({2, 1}); op.insert({1, 5});
    check(op, "{(1, 5), (2, 1)}", "indexed_set of pairs is no map");
    __gnu_pbds::gp_hash_table<int, char> gp;
    check(gp, "{}", "empty gp_hash_table");
    for (int x : {40, 7, 100}) { gp[x] = char('a' + x % 10); }
    check(gp, "{7: 'h', 40: 'a', 100: 'a'}", "gp_hash_table sorted by key");
    __gnu_pbds::gp_hash_table<int, __gnu_pbds::null_type> gs;
    for (int x : {40, 7, 100}) { gs.insert(x); }
    check(gs, "{7, 40, 100}", "gp_hash_table as a set sorted");

    vector<int> v{1, 2, 3, 4};
    check(v | std::views::filter([](int x) { return x % 2; }), "{1, 3}", "non-const iterable view copy");
    check(std::views::iota(2, 5), "{2, 3, 4}", "iota view");
    check(vector<bool>{true, false, true}, "{true, false, true}", "packed bool range");
    vector<bool> packed{true, false};
    check(std::views::all(packed), "{true, false}", "packed bool view proxies");
    check(packed[0], "true", "vector<bool> reference");
    check(packed[1], "false", "vector<bool> reference false");
    bitset<4> bs(5);
    expectEq(Debug::to_string(bs[0]) + Debug::to_string(bs[1]), "truefalse", "bitset reference proxies");
#ifndef DEBUG_LITE
    static_assert(Debug::IS_BIT_PROXY<vector<bool>::reference> && Debug::IS_BIT_PROXY<bitset<4>::reference> && Debug::IS_BIT_PROXY<Flag>);
    static_assert(!Debug::IS_BIT_PROXY<bool> && !Debug::IS_BIT_PROXY<bitset<4>> && !Debug::IS_BIT_PROXY<vector<bool>> && !Debug::IS_BIT_PROXY<Raw>);
    std::istringstream in("4 5 6 x");
    check(std::views::istream<int>(in), "{4, 5, 6}", "input-only range");
#endif
    check(Flag{true}, "true", "bool-convertible class with flip is a bit proxy");}

void testAdaptors() {
    queue<int> q;
    check(q, "{}", "empty queue");
    q.push(1); q.push(2);
    check(q, "{1, 2}", "queue");
    require(q.size() == 2 && q.front() == 1 && q.back() == 2, "queue unchanged");

    stack<int> st;
    check(st, "{}", "empty stack");
    st.push(1); st.push(2);
    check(st, "{1, 2}", "stack underlying order");
    require(st.size() == 2 && st.top() == 2, "stack unchanged");

    priority_queue<int> pq;
    check(pq, "{}", "empty priority_queue");
    for (int x : {5, 1, 4, 3}) { pq.push(x); }
    check(pq, "{5, 3, 4, 1}", "priority_queue in heap order");
    require(pq.size() == 4 && pq.top() == 5, "priority_queue unchanged");
    priority_queue<int, vector<int>, std::greater<int>> minpq;
    for (int x : {5, 1, 4}) { minpq.push(x); }
    check(minpq, "{1, 5, 4}", "min priority_queue in heap order");

    queue<Custom::MoveOnly> moves;
    moves.emplace(3); moves.emplace(5);
    check(moves, "{3, 5}", "adaptor move-only elements without copying");
    require(moves.size() == 2 && moves.front().x == 3, "move-only queue unchanged");}

void testLayout() {
    check(vector<vector<int>>{{1, 2, 3}, {4, 5, 6}}, "{{1, 2, 3},\n {4, 5, 6}}", "matrix by rows");
    check(vector<vector<int>>{{1, -20}, {}, {300}}, "{{  1, -20},\n {},\n {300}}", "numbers padded to the widest");
    check(vector<vector<int>>{{1, 20}}, "{{1, 20}}", "one row stays inline without padding");
    check(vector<vector<int>>{{}, {}}, "{{},\n {}}", "empty rows still take lines");
    check(vector<vector<vector<int>>>{{{1, 2}, {3, 4}}, {{5, 6}, {7, 80}}},
          "{{{ 1,  2},\n  { 3,  4}},\n\n {{ 5,  6},\n  { 7, 80}}}", "blocks of depth 3 split by a blank line");
    check(vector<vector<vector<int>>>{{{1, 2}, {3, 40}}}, "{{{ 1,  2},\n  { 3, 40}}}", "one block pads from its first broken level");
    check(vector<vector<vector<int>>>{{{1}}, {{2}}}, "{{{1}},\n\n {{2}}}", "depth 3 with single rows");
    check(vector<vector<vector<vector<int>>>>{{{{1}, {2}}}, {{{3}}}}, "{{{{1},\n   {2}}},\n\n {{{3}}}}", "depth 4");

    check(vector<string>{"a", ""}, "{\"a\",\n \"\"}", "strings one per line");
    check(vector<string>{"a"}, "{\"a\"}", "one string inline");
    check(vector<string>{}, "{}", "no strings");
    check(vector<vector<string>>{{"a", "b"}, {"c"}}, "{{\"a\",\n  \"b\"},\n\n {\"c\"}}", "a string counts as a level");
    check(vector<bitset<3>>{5, 3}, "{101,\n 011}", "a bitset counts as a string");
    check(vector<vector<char>>{{'a', 'b'}, {'c'}}, "{{'a', 'b'},\n {'c'}}", "a character is no level");
    check(map<int, string>{{1, "a"}, {10, "b"}}, "{ 1: \"a\",\n 10: \"b\"}", "map entries break by their values, keys padded");
    check(map<int, vector<int>>{{1, {5}}, {20, {100}}}, "{  1: {  5},\n  20: {100}}", "keys and values share one width");
    check(map<string, vector<int>>{{"ab", {1, 2}}, {"c", {30}}}, "{\"ab\": { 1,  2},\n \"c\": {30}}", "string keys are not padded");
    check(map<int, vector<vector<int>>>{{1, {{1}, {2}}}, {2, {{3}}}}, "{1: {{1},\n     {2}},\n\n 2: {{3}}}", "a value hangs under its own bracket");
    check(map<int, vector<vector<int>>>{{-1000, {{1, 2}, {3, 40}}}}, "{-1000: {{ 1,  2},\n         { 3, 40}}}", "a key outside the broken sequence does not widen it");
    check(map<int, vector<vector<int>>>{{-1000, {{1, 2}, {3, 40}}}, {5, {}}}, "{-1000: {{    1,     2},\n         {    3,    40}},\n\n     5: {}}", "a key inside it does");
    check(map<vector<int>, int>{{{1}, 10}, {{2}, 3}}, "{{1}: 10, {2}: 3}", "sequence keys do not break lines");

    check(vector<pair<int, int>>{{1, 2}, {30, 4}}, "{(1, 2), (30, 4)}", "pairs stay inline");
    check(vector<pair<int, vector<int>>>{{1, {2, 3}}, {40, {5}}}, "{(1, {2, 3}), (40, {5})}", "tuples stay inline whatever they hold");
    check(vector<vector<pair<int, int>>>{{{1, 2}}, {{30, 4}}}, "{{( 1,  2)},\n {(30,  4)}}", "numbers in tuples padded");
    check(pair<int, vector<vector<int>>>{100, {{1}, {2}}}, "(100, {{1},\n       {2}})", "sequence inside a tuple, padding of its own");
    check(vector<pair<int, vector<vector<int>>>>{{1, {{1}, {2}}}, {2, {{3}, {4}}}},
          "{(1, {{1},\n      {2}}), (2, {{3},\n                  {4}})}", "each broken sequence hangs from its column");
    check(tuple<vector<vector<int>>, vector<vector<int>>>{{{1}, {2}}, {{3}, {10}}}, "({{1},\n  {2}}, {{ 3},\n         {10}})", "each outermost sequence has its own width");
    check(std::optional<vector<vector<int>>>{{{1}, {2}}}, "optional({{1},\n          {2}})", "broken sequence in an optional");

    constexpr double INFINITE = std::numeric_limits<double>::infinity();
    check(vector<vector<bool>>{{true, false}, {false}}, "{{ true, false},\n {false}}", "bools padded");
    check(vector<vector<int>>{{1, INF32}, {-INF32, 20}}, "{{   1,  INF},\n {-INF,   20}}", "INF padded");
    check(vector<vector<double>>{{1.5, 10}, {0.25, INFINITE}}, "{{  1.5 ,  10   },\n {  0.25, INF   }}", "decimal points aligned");
    check(vector<vector<double>>{{1, 2}, {-3, 40}}, "{{ 1,  2},\n {-3, 40}}", "integral floats");
    check(vector<vector<double>>{{1e20, 1}, {0.5, -2.5}}, "{{ 1e+20  ,  1e+00  },\n { 5e-01  , -2.5e+00}}", "all floats in exponent form");
    check(vector<double>{1e20, 0.5}, "{1e+20, 0.5}", "one line keeps each float's own form");
    check(vector<vector<double>>{{1e20}, {-INFINITE}, {std::numeric_limits<double>::quiet_NaN()}},
          "{{   1e+20},\n {-INF    },\n { nan    }}", "infinity and nan beside exponents");
    check(map<int, vector<double>>{{1, {1e20}}, {10, {2}}}, "{    1: {1e+20},\n    10: {2e+00}}", "integers beside exponents");
    check(map<int, vector<double>>{{1, {0.5}}, {10, {2}}}, "{  1: {0.5},\n  10: {2  }}", "integers beside floats");
    check(vector<vector<Raw>>{{{"7"}, {"-12345"}}, {{"INF"}, {"x"}}}, "{{     7, -12345},\n {   INF, x}}", "stream text reading as a number is padded");
    check(vector<vector<Raw>>{{{"e4"}, {"1-2"}}, {{"1.2.3"}, {"100"}}}, "{{e4, 1-2},\n {1.2.3, 100}}", "text that only starts or ends like a number");
    check(vector<vector<Raw>>{{{"+5"}, {"+x"}}, {{"100"}}}, "{{ +5, +x},\n {100}}", "text with a plus sign");
    check(vector<vector<Raw>>{{{"1.5"}, {"-2"}}, {{"0.25"}}}, "{{1.5 ,   -2},\n {0.25}}", "stream text reading as a float is aligned");}

void testRecords() {
    using One = Fields<int>;
    using Row = Fields<vector<int>>;
    using Grid = Fields<vector<vector<int>>>;
    using Str = Fields<string>;
    check(One{}, "[]", "hook without values");
    check(One{{{"x", 1}}}, "[x: 1]", "one named value");
    check(One{{{"x", 1}, {"y", INF32}}}, "[x: 1, y: INF]", "record");
    check(One{{{"", 1}, {"", 2}}}, "[1, 2]", "unnamed values");
    check(One{{{"", 7}}}, "7", "one unnamed scalar is the value");
    check(Str{{{"", "x"}}}, "\"x\"", "one unnamed string is the value");
    check(Row{{{"", {1, 2}}}}, "[1, 2]", "one unnamed sequence takes library brackets");
    check(Row{{{"", {}}}}, "[]", "one unnamed empty sequence");
    check(Row{{{"v", {1, 2}}}}, "[v: {1, 2}]", "named sequence keeps its brackets");
    check(Fields<map<int, int>>{{{"", {{1, 2}}}}}, "[1: 2]", "one unnamed map takes library brackets");
    check(Fields<pair<int, int>>{{{"", {1, 2}}}}, "(1, 2)", "one unnamed tuple is the value");
    check(Grid{{{"", {{1, 2}, {3, 4}}}}}, "[{1, 2},\n {3, 4}]", "one unnamed matrix");
    check(vector<Row>{{{{"", {1, 2}}}}, {{{"", {30}}}}}, "{[ 1,  2],\n [30]}", "a library sequence is a level");
    check(vector<One>{{{{"x", 1}}}, {{{"x", 20}}}}, "{[x: 1], [x: 20]}", "records stay inline");
    check(vector<vector<One>>{{{{{"x", 1}}}}, {{{{"x", 20}}}}}, "{{[x:  1]},\n {[x: 20]}}", "numbers in records padded");

    // [a: "..."] takes 7 columns beside its string
    check(Str{{{"a", string(113, 'x')}}}, "[a: \"" + string(113, 'x') + "\"]", "record of 120 columns on one line");
    check(Str{{{"a", string(114, 'x')}}}, "[\n  a: \"" + string(114, 'x') + "\"]", "record of 121 columns broken");
    string accents;
    for (int i = 0; i < 113; ++i) { accents += "\xc3\xa9"; }
    check(Str{{{"a", accents}}}, "[a: \"" + accents + "\"]", "columns count characters, not bytes");
    check(Str{{{"a", string(60, 'x')}, {"b", string(60, 'y')}}}, "[\n  a: \"" + string(60, 'x') + "\",\n  b: \"" + string(60, 'y') + "\"]", "broken record");
    check(Grid{{{"g", {{1, 2}, {3, 4}}}, {"h", {{5}}}}}, "[\n  g: {{1, 2},\n      {3, 4}},\n  h: {{5}}]", "a line break inside breaks the record");
    check(Fields<Raw>{{{"t", {"ab\ncd"}}}}, "[\n  t: ab\n     cd]", "a broken text breaks the record");
    check(Fields<Grid>{{{"p", {{{"g", {{1}, {2}}}}}}, {"q", {{{"g", {{3}}}}}}}},
          "[\n  p: [\n    g: {{1},\n        {2}}],\n  q: [g: {{3}}]]", "nested record indented two more");

    check(Forest<>{{{0, "0", 5}, {1, "1", 6}}}, "[0: 5, 1: 6]", "nodes print as fields");
    check(Forest<vector<int>>{{{0, "0", {1, 2}}, {0, "1", {}}}}, "[0: {1, 2}, 1: {}]", "nodes with sequences");
    check(Forest<>{{{0, "0", 5}}, 1}, "[n: 1, 0: 5]", "field and node");
    check(Forest<>{{{0, "0", 5}}}, "[0: 5]", "one node keeps its label");
    check(ValueNodes{{4, 5}, 2}, "[{4, 5}, 0: 0, 1: 1]", "nodes after an unnamed value");
    check(ValueNodes{{4, 5}, 0}, "[4, 5]", "an unnamed value alone");
    check(Sums{{4, 5}}, "[4, 5]", "nodes for drawing are no part of the text");
    check(vector<Sums>{{{1, 2}}, {{30, 4}}}, "{[ 1,  2],\n [30,  4]}", "values of types with nodes for drawing");

    check(Custom::Hook{3}, "Hook(3)", "debugString before stream and aggregate");
    check(Custom::Both{3}, "[x: 3]", "debugView before debugString");
    check(Custom::RangeHook{{1, 2}}, "range hook", "debugString before range");
    check(vector<std::optional<Custom::Hook>>{Custom::Hook{4}, std::nullopt}, "{optional(Hook(4)), nullopt}", "nested hooks");
    int ref = 4;
    check(Custom::ComplexAggregate{{1, 2}, ref}, "({1, 2}, 4)", "hook for aggregates outside automatic domain");}

// Nested records whose innermost text is too long for one line.
struct Onion {
    int d;

    template<typename Out>
    friend void debugView(const Onion &x, Out &out) {
        if (x.d) { out("x", Onion{x.d - 1}); }
        else { out("s", string(130, 'x')); }}
};

// A hook that vector<FromVector> reaches only through the implicit conversion.
struct FromVector {
    int v = 0;

    FromVector() = default;
    FromVector(int x) : v(x) {}
    FromVector(const vector<FromVector> &a) : v(int(a.size())) {}

    template<typename Out> friend void debugView(const FromVector &x, Out &out) { out("v", x.v); }
};
template<typename T> struct FreeHook { T x; };
template<typename T, typename Out> void debugView(const FreeHook<T> &a, Out &out) { out("free", a.x); }

// The same for debugString, once as a free function that prints the vector and once as a hidden friend.
struct Outline {
    vector<int> p;

    Outline(const vector<int> &a) : p(a) {}
    Outline(const vector<Outline>&) {}
};
string debugString(const Outline &x) { return "Outline" + Debug::to_string(x.p); }
struct Sketch { Sketch(const vector<Outline>&) {} Sketch(const FreeHook<int>&) {} };
template<typename Out> void debugView(const Sketch&, Out &out) { out("sketch", 0); }
struct Slate { Slate(const vector<Outline>&) {} Slate(const FreeHook<int>&) {} };
void debugView(const Slate&, HookView &out) { out("slate", 0); }
template<typename T> struct FreeText { T x; };
template<typename T> string debugString(const FreeText<T> &a) { return "F" + std::to_string(a.x); }
struct Pair { int a, b; };
template<typename Out> void debugView(const Pair *p, Out &out) { out("pointer", p->a); }
string debugString(const Pair *p) { return "P" + std::to_string(p->a); }
enum Plain { One = 1 };
enum LongPlain : lng { Tri = 3 };
enum BytePlain : uint8_t { Four = 4 };
template<typename Out> void debugView(lng x, Out &out) { out("lng", x); }
string debugString(lng x) { return "L" + std::to_string(x); }
template<typename Out> void debugView(uint8_t x, Out &out) { out("byte", x); }
string debugString(uint8_t x) { return "B" + std::to_string(x); }
enum Marked { Two = 2 };
template<typename Out> void debugView(Marked x, Out &out) { out("marked", int(x)); }
enum class Named : uint8_t { Five = 5 };
string debugString(const Named &x) { return "N" + std::to_string(int(x)); }
namespace Catch {
    enum class Value { X = 6 };
    template<typename T> string debugString(T x) { return "V" + std::to_string(int(x)); }
} // namespace Catch
namespace CatchView {
    enum Value { X = 7 };
    template<typename T, typename Out> void debugView(T &&x, Out &&out) { out("any", int(x)); }
} // namespace CatchView
struct Text {
    int v = 0;

    Text(int x) : v(x) {}
    Text(const vector<Text> &a) : v(int(a.size()) + 100) {}

    friend string debugString(const Text &x) { return "T" + std::to_string(x.v); }
};
struct LongText : Text { using Text::Text; };
struct OwnHook : vector<int> {
    using vector<int>::vector;

    template<typename Out> friend void debugView(const OwnHook &x, Out &out) { out("size", int(x.size())); }
};
struct Derived : OwnHook { using OwnHook::OwnHook; };

void testHooks() {
    check(FromVector(3), "[v: 3]", "a hook on its own type");
    check(vector<FromVector>{1, 2}, "{[v: 1], [v: 2]}", "a hook reached only by conversion is ignored");
    check(OwnHook{4, 5}, "[size: 2]", "a hook before the range it derives from");
    check(Derived{4, 5}, "[size: 2]", "a base's hook");
    check(FreeHook<int>{6}, "[free: 6]", "a free template hook");
    check(vector<Outline>{vector<int>{1, 2}}, "{Outline{1, 2}}", "a free debugString reached only by conversion is ignored");
    check(vector<Text>{1, 2}, "{T1, T2}", "a friend debugString reached only by conversion is ignored");
    check(LongText(7), "T7", "a base's debugString");
    check(FreeText<int>{8}, "F8", "a free template debugString");
    Pair both[2] = {{1, 9}, {2, 9}};
    check(both, "{(1, 9), (2, 9)}", "a hook of a pointer does not take an array");
    check(tuple(One, Two, Tri, Four, Named::Five), "(1, [marked: 2], 3, 4, N5)", "a hook of an integer does not take an enum, the enum's own does");
    check(Catch::Value::X, "V6", "an enum's debugString for every type of its namespace");
    check(CatchView::X, "[any: 7]", "an enum's debugView for every type of its namespace");
#ifndef DEBUG_LITE
    // Debug::tree asserts the same
    static_assert(!Debug::Builder::OWN_VIEW<vector<FromVector>> && Debug::Builder::OWN_VIEW<Forest<>>);
#endif

    // laying out every field on the line being tried would take time quadratic in their number
    Fields<vector<vector<int>>> blocks;
    string all = "[";
    for (int i = 0; i < 20000; ++i) {
        blocks.fields.push_back({"a", {{1, 2}, {3, 4}}});
        all += string(i ? "," : "") + "\n  a: {{1, 2},\n      {3, 4}}";}
    check(blocks, all + "]", "a record of 20000 matrices");

    // with an exponential layout the 60 levels would not end
    string want;
    for (int i = 1; i <= 60; ++i) { want += "[\n" + string(size_t(2 * i), ' ') + "x: "; }
    want += "[\n" + string(122, ' ') + "s: \"" + string(130, 'x') + '"' + string(61, ']');
    check(Onion{60}, want, "60 nested broken records");}

struct Halves {
    int fields, nodes;

    template<typename Out>
    friend void debugView(const Halves &x, Out &out) {
        for (int i = 0; i < x.fields; i++) { out("f", i); }
        for (int i = 0; i < x.nodes; i++) { out.node(0, "n", i); }}
};

struct Split {
    int a, b;

    template<typename Out> friend void debugView(const Split &x, Out &out) {
        for (int i = 0; i < x.a; i++) { out.node(0, "a", i); }
        out("f", 1);
        for (int i = 0; i < x.b; i++) { out.node(0, "b", i); }}
};

void testLimits() {
    check(Split{7, 1001}, "[a: 0, a: 1, a: 2, ... 1 more ..., a: 4, a: 5, a: 6, f: 1, b: 0, b: 1, b: 2, ... 995 more ..., b: 998, b: 999, b: 1000]",
          "each run of nodes is cut on its own");
    string many = "[\n";
    for (int i = 0; i < 20000; ++i) { many += "  f: " + std::to_string(i) + ",\n"; }
    check(Halves{20000, 20000}, many + "  n: 0,\n  n: 1,\n  n: 2,\n  ... 19994 more ...,\n  n: 19997,\n  n: 19998,\n  n: 19999]", "many fields before many nodes");
#ifndef DEBUG_LITE
    check(Split{6, 994}, Debug::to_string(Debug::all(Split{6, 994})), "1000 nodes in two runs print in full");
#endif
    check(string(29, 'x') + "é" + string(1000, 'y') + "é" + string(29, 'z'),
          '"' + string(29, 'x') + "é... 1002 more ..." + string(29, 'z') + '"', "a cut keeps UTF-8 characters whole");
    check(string(29, 'x') + "😀" + string(1000, 'y'), '"' + string(29, 'x') + "😀... 970 more ..." + string(30, 'y') + '"', "a cut after the first of four bytes");
    check(iotaVector(1000), upTo(0, 1000), "1000 elements in full");
    const string CUT = "{0, 1, 2, ... 995 more ..., 998, 999, 1000}";
    check(iotaVector(1001), CUT, "1001 elements");
    Fields<Forest<>> single;
    for (int i = 0; i < 8; ++i) { single.fields.push_back({"a", {{{0, "", i}}}}); }
    check(tuple(iotaVector(1001), single), "(" + CUT + ", " + listed(0, 8, "[", "]", [](int i) { return "a: " + std::to_string(i); }) + ")",
          "fields holding one node without a label are not cut");
    check(deque<int>(1001, 4), "{4, 4, 4, ... 995 more ..., 4, 4, 4}", "deque over the limit");
    vector<int> v = iotaVector(1001);
    check(std::list<int>(v.begin(), v.end()), CUT, "list over the limit");
    check(set<int>(v.begin(), v.end()), CUT, "set over the limit");
    check(std::unordered_set<int>(v.begin(), v.end()), CUT, "unordered set over the limit is sorted first");
#ifndef DEBUG_LITE
    check(std::views::iota(0, 1000000000), "{0, 1, 2, ... 999999994 more ..., 999999997, 999999998, 999999999}", "a random-access range is skipped, not walked");
#endif
    map<int, int> m;
    for (int x : v) { m[x] = 2 * x; }
    check(m, "{0: 0, 1: 2, 2: 4, ... 995 more ..., 998: 1996, 999: 1998, 1000: 2000}", "map over the limit");
    check(map<vector<int>, int>{{v, 5}}, "{" + CUT + ": 5}", "sequence key over the limit");
#ifndef DEBUG_LITE
    std::stringstream in;
    for (int i = 0; i < 2000; ++i) { in << i << ' '; }
    check(std::views::istream<int>(in), "{0, 1, 2, ... 1994 more ..., 1997, 1998, 1999}", "input-only range over the limit read once");
    require(in.eof(), "input-only range consumed to its end");
#endif

    // 1000 = 994 + 6, 1001 = 995 + 6 = 994 + 7
    auto rows = [](int a, int b) { return vector<vector<int>>{iotaVector(a), iotaVector(b)}; };
    auto padded = [](int n) {
        return listed(0, n, "{", "}", [](int i) { return string(i < 10 ? 2 : i < 100 ? 1 : 0, ' ') + std::to_string(i); });};
    check(rows(994, 6), "{" + padded(994) + ",\n " + padded(6) + "}", "1000 elements over two rows in full");
    check(rows(995, 6), "{{  0,   1,   2, ... 989 more ..., 992, 993, 994},\n " + padded(6) + "}", "a range of 6 stays whole over the limit");
    check(rows(994, 7), "{{  0,   1,   2, ... 988 more ..., 991, 992, 993},\n {  0,   1,   2, ... 1 more ...,   4,   5,   6}}", "a range of 7 is cut");
    check(vector<vector<int>>(10, vector<int>(101, 7)),
          [] {
              string row = "{7, 7, 7, ... 95 more ..., 7, 7, 7}", sep = ",\n ";
              return "{" + row + sep + row + sep + row + sep + "... 4 more ..." + sep + row + sep + row + sep + row + "}";}(), "rows cut like elements");
    check(vector<vector<int>>{iotaVector(1001), iotaVector(8)}, "{{   0,    1,    2, ... 995 more ...,  998,  999, 1000},\n {   0,    1,    2, ... 2 more ...,    5,    6,    7}}",
          "a range begun over the limit");
    vector<vector<int>> empties(1000);
    string whole = "{{}";
    for (int i = 1; i < 1000; ++i) { whole += ",\n {}"; }
    check(empties, whole + "}", "1000 empty rows in full");
    empties.emplace_back();
    check(empties, "{{},\n {},\n {},\n ... 995 more ...,\n {},\n {},\n {}}", "an empty row counts");
    whole = "{{1, 2}";
    for (int i = 1; i < 500; ++i) { whole += ",\n {1, 2}"; }
    check(vector<vector<int>>(500, {1, 2}), whole + "}", "a filled row does not count itself");
    check(vector<string>(1001, "x"), "{\"x\",\n \"x\",\n \"x\",\n ... 995 more ...,\n \"x\",\n \"x\",\n \"x\"}", "strings count one each");
    check(vector<pair<int, int>>(1001, {1, 2}), "{(1, 2), (1, 2), (1, 2), ... 995 more ..., (1, 2), (1, 2), (1, 2)}", "tuples count one each");
    check(pair(vector<int>(600, 1), vector<int>(401, 2)), "({1, 1, 1, ... 594 more ..., 1, 1, 1}, {2, 2, 2, ... 395 more ..., 2, 2, 2})",
          "one count over the whole value");

#ifndef DEBUG_LITE
    check(Debug::all(iotaVector(1001)), upTo(0, 1001), "all in full");
    check(Debug::all(vector<vector<int>>{iotaVector(1001)}), "{" + upTo(0, 1001) + "}", "all in full, nested");
    check(pair(Debug::all(v), 1), "(" + upTo(0, 1001) + ", 1)", "all inside a value");
    check(pair(Debug::all(v), v), "(" + upTo(0, 1001) + ", " + CUT + ")", "all beside a cut range");
    vector<int> thousand = iotaVector(1000);
    check(pair(Debug::all(v), thousand), "(" + upTo(0, 1001) + ", " + upTo(0, 1000) + ")", "all is not counted");
#endif

    vector<tuple<int, string, int>> nodes;
    for (int i = 0; i < 1001; ++i) { nodes.push_back({0, std::to_string(i), i}); }
    check(Forest<>{nodes, 7}, "[n: 7, 0: 0, 1: 1, 2: 2, ... 995 more ..., 998: 998, 999: 999, 1000: 1000]", "1001 nodes, the field before them kept");
    nodes.pop_back();
    string text = Debug::to_string(Forest<>{nodes});
    require(text.find("more") == string::npos && std::count(text.begin(), text.end(), '\n') == 1000, "1000 nodes in full, one per line");
    Fields<int> fields;
    for (int i = 0; i < 1001; ++i) { fields.fields.push_back({"f", i}); }
    require(Debug::to_string(fields).find("more") == string::npos, "fields are never cut");}

// Formatter of nested vectors by whole blocks of lines, sharing no step with the column-based layout under test.
using Lines = vector<string>;
template<typename T>
pair<Lines, int> renderBlocks(const vector<T> &v, const auto &leaf) {
    if constexpr (requires { v[0].size(); }) {
        vector<Lines> kids;
        int depth = 0;
        for (const auto &x : v) {
            auto [lines, d] = renderBlocks(x, leaf);
            kids.push_back(lines);
            depth = max(depth, d);}
        ++depth;
        if (kids.empty()) { return {{"{}"}, 1}; }
        Lines res;
        for (int i = 0; i < int(kids.size()); ++i) {
            if (i && depth >= 3) { res.push_back(""); }
            for (const string &line : kids[i]) { res.push_back(line.empty() ? "" : " " + line); }
            res.back() += i + 1 < int(kids.size()) ? "," : "}";}
        res[0][0] = '{';
        return {res, depth};}
    else {
        string res = "{";
        for (int i = 0; i < int(v.size()); ++i) { res += (i ? ", " : "") + leaf(v[i]); }
        return {{res + "}"}, 1};}}

template<typename T, typename F>
void eachLeaf(const vector<T> &v, F f) {
    for (const auto &x : v) {
        if constexpr (requires { x.size(); }) { eachLeaf(x, f); }
        else { f(x); }}}

// R: x split before its decimal point; doubles are multiples of 1/8 below 1000
pair<string, string> parts(int x) { return {abs(x) >= 1061109567 ? x < 0 ? "-INF" : "INF" : std::to_string(x), ""}; }
pair<string, string> parts(double x) {
    static const char *EIGHTHS[] = {"", ".125", ".25", ".375", ".5", ".625", ".75", ".875"};
    int k = int(std::abs(x) * 8);
    return {(x < 0 ? "-" : "") + std::to_string(k / 8), EIGHTHS[k % 8]};}

template<typename V>
string renderOracle(const V &v) {
    size_t left = 0, right = 0;
    eachLeaf(v, [&](auto x) {
        auto [a, b] = parts(x);
        left = max(left, a.size()); right = max(right, b.size());});
    Lines lines = renderBlocks(v, [](auto x) { return parts(x).first + parts(x).second; }).first;
    if (lines.size() > 1) {
        lines = renderBlocks(v, [&](auto x) {
            auto [a, b] = parts(x);
            return string(left - a.size(), ' ') + a + b + string(right - b.size(), ' ');}).first;}
    string res;
    for (const string &line : lines) { res += (res.empty() ? "" : "\n") + line; }
    return res;}

template<typename T, typename F>
void fillRandom(T &x, std::mt19937 &rng, F leaf) {
    if constexpr (requires { x.size(); }) {
        x.resize(rng() % 5);
        for (auto &y : x) { fillRandom(y, rng, leaf); }}
    else { x = leaf(); }}

void testRandomNesting() {
    expectEq(renderOracle(vector<vector<vector<int>>>{{{1, 2}, {3}}, {}}), "{{{1, 2},\n  {3}},\n\n {}}", "the oracle on a hand-written case");
    uint seed = testSeed();
    std::mt19937 rng(seed);
    auto integer = [&]() {
        int digits = int(rng() % 5), x = int(rng() % 20001) - 10000;
        return digits == 0 && x % 4 == 0 ? (x < 0 ? -INF32 : INF32) : digits == 1 ? x : x % 100;};
    auto real = [&]() {
        int x = int(rng() % 16001) - 8000;
        return double(rng() % 2 ? x : x / 8 * 8) / 8;};
    for (int rep = 0; rep < testRounds(); rep++) {
        string label = " seed=" + std::to_string(seed) + " case=" + std::to_string(rep);
        vector<vector<int>> a;
        fillRandom(a, rng, integer);
        check(a, renderOracle(a), "random matrix" + label);
        vector<vector<vector<int>>> b;
        fillRandom(b, rng, integer);
        check(b, renderOracle(b), "random depth 3" + label);
        vector<vector<double>> c;
        fillRandom(c, rng, real);
        check(c, renderOracle(c), "random float matrix" + label);
        vector<vector<vector<vector<double>>>> d;
        fillRandom(d, rng, real);
        check(d, renderOracle(d), "random float depth 4" + label);}}

// D: fn returns the line of its debug calls, which stands as @ in expected
void checkPrint(const std::function<int()> &fn, const string &expected, const string &label) {
    int line = 0;
    string actual = captureCerr([&]() { line = fn(); }), want;
    for (char c : expected) { want += c == '@' ? "[L" + std::to_string(line) + "]" : string(1, c); }
    expectEq(actual, want, label);}

void testPrint() {
#ifndef DEBUG_LITE
    Debug::color = false;
#endif
    Debug::dep = 0;
    int x = 7;
    checkPrint([&]() { debug(x, string("bee"), vector<int>{1, 2}); return __LINE__; },
               "@ [x, string(\"bee\"), vector<int>{1, 2}]: 7 \"bee\" {1, 2}\n", "debug on one line");
    checkPrint([&]() { debug(); return __LINE__; }, "@ []:\n", "debug without arguments");
    vector<vector<int>> a{{1, 2}, {3, 4}};
    checkPrint([&]() { debug(a); return __LINE__; }, "@ [a]:\n{{1, 2},\n {3, 4}}\n", "a tall value starts on the next line");
    checkPrint([&]() { debug(x, a, "s"); return __LINE__; }, "@ [x, a, \"s\"]:\nx: 7\na:\n{{1, 2},\n {3, 4}}\n\"s\"\n",
               "beside a tall value each argument takes a line with its name, a literal none");
    checkPrint([&]() { debug(a, a); return __LINE__; }, "@ [a, a]:\na:\n{{1, 2},\n {3, 4}}\na:\n{{1, 2},\n {3, 4}}\n", "two tall values");
    checkPrint([&]() { debug(a, max(x, 9), ',', vector<int>{1, 2}[0], string("),\\\"(")); return __LINE__; },
               "@ [a, max(x, 9), ',', vector<int>{1, 2}[0], string(\"),\\\\\\\"(\")]:\na:\n{{1, 2},\n {3, 4}}\nmax(x, 9): 9\n','\n"
               "vector<int>{1, 2}[0]: 1\nstring(\"),\\\\\\\"(\"): \"),\\\"(\"\n", "commas and brackets inside brackets and literals");
    checkPrint([&]() { debug(1'000, a, '\'', 2'0'0); return __LINE__; }, "@ [1'000, a, '\\'', 2'0'0]:\n1'000: 1000\na:\n{{1, 2},\n {3, 4}}\n'\\'': '''\n2'0'0: 200\n",
               "digit separators and a quoted quote");
    auto cut = [](const string &names, const vector<string> &expected) {
        expectEq(Debug::to_string(Debug::split(names)), Debug::to_string(expected), "the expressions of an argument list");};
    cut("a, u8',', L'(', x", {"a", "u8','", "L'('", "x"});
    cut("0x1'AB'C, 1'0, x1, '\\'', '\\\\', f(',', 2'0)", {"0x1'AB'C", "1'0", "x1", "'\\''", "'\\\\'", "f(',', 2'0)"});
    cut("a , \"b , \\\", c\" , \"(\", d", {"a", "\"b , \\\", c\"", "\"(\"", "d"});
    checkPrint([&]() { debug(a , "x" + string("y"), 5, "wait..."); return __LINE__; },
               "@ [a , \"x\" + string(\"y\"), 5, \"wait...\"]:\na:\n{{1, 2},\n {3, 4}}\n\"x\" + string(\"y\"): \"xy\"\n5\n\"wait...\"\n",
               "a value that prints as its expression has no name, dots in a literal are no pack");
    checkPrint([&]() { debug(a, pair<int, int>(1, 2)); return __LINE__; }, "@ [a, pair<int, int>(1, 2)]:\n{{1, 2},\n {3, 4}}\n(1, 2)\n",
               "no names beside a comma of template arguments");
    checkPrint([&]() { [&](const auto &...v) { debug(v...); debug(x, v...); }(a, 5); return __LINE__; },
               "@ [v...]:\n{{1, 2},\n {3, 4}}\n5\n@ [x, v...]:\n7\n{{1, 2},\n {3, 4}}\n5\n", "no names for a pack");
    checkPrint([&]() { [&](const auto &...v) { debug(x, v...); }(a); return __LINE__; }, "@ [x, v...]:\n7\n{{1, 2},\n {3, 4}}\n",
               "no names for a pack of one value");
#ifndef DEBUG_LITE
    checkPrint([&]() { debug(Debug::tree(Debug::heap(vector<int>{0, 1, 2}))); return __LINE__; },
               "@ [Debug::tree(Debug::heap(vector<int>{0, 1, 2}))]:\n1: 1\n└─ 2: 2\n", "a drawn tree");
#endif
    checkPrint([&]() {
        trace("t");
        debug(x); debug(a, x); return __LINE__;},
               ">> t\n  @ [x]: 7\n  @ [a, x]:\n  a:\n  {{1, 2},\n   {3, 4}}\n  x: 7\n<< t\n", "every line takes the trace indentation");
#ifndef DEBUG_LITE
    Debug::color = true;
    checkPrint([&]() { debug(x); return __LINE__; }, "\033[1;31m@ [x]:\033[0m 7\n", "coloured prefix");
    checkPrint([&]() { debug(a); return __LINE__; }, "\033[1;31m@ [a]:\033[0m\n{{1, 2},\n {3, 4}}\n", "coloured prefix of a tall value");
    Debug::color = false;
#endif

    int evaluations = 0, line = 0;
    string expected;
    for (int i = 1; i <= 1000; ++i) { expected += "@ [++evaluations]: " + std::to_string(i) + "\n"; }
    checkPrint([&]() {
        for (int i = 0; i < 1003; ++i) { debug(++evaluations); line = __LINE__; }
        return line;}, expected + "@ [++evaluations]: printed 1000 times, the rest is suppressed\n", "one line prints 1000 times");
    require(evaluations == 1003, "suppressed calls still evaluate their arguments");
#ifdef DEBUG_LITE
    require(Debug::calls.at(line) == 1003, "calls counted per line");
    Debug::calls.clear();
#else
    require(Debug::calls.count.at(line) == 1003, "calls counted per line");
    Debug::calls.count.clear();
    expectEq(captureCerr([]() { Debug::Calls calls{{{3, 1000}, {12, 1001}, {15, 1234}}}; }),
             "[L12]: 1 prints suppressed\n[L15]: 234 prints suppressed\n", "suppressed prints reported at the end");
#endif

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
#ifndef DEBUG_LITE
    require(!std::is_copy_constructible_v<Debug::Tracer>, "Tracer must not be copy constructible");
    require(!std::is_copy_assignable_v<Debug::Tracer>, "Tracer must not be copy assignable");
    require(!std::is_move_constructible_v<Debug::Tracer>, "Tracer must not be move constructible");
    require(!std::is_move_assignable_v<Debug::Tracer>, "Tracer must not be move assignable");
#endif
    expectEq(captureCerr([]() { trace("a"); trace("b"); }), ">> a\n  >> b\n  << b\n<< a\n", "two trace macros on one line");
    const string_view view = "view";
    const char *text = "text";
    expectEq(captureCerr([&]() { trace(string(view)); trace(string(text)); debug(1); }),
             ">> view\n  >> text\n    [L" + std::to_string(__LINE__ - 1) + "] [1]: 1\n  << text\n<< view\n", "trace of a converted name is no declaration");}

int main() {
    testScalars();
    testFloats();
    testStrings();
    testTuplesAndAggregates();
    testRanges();
    testAdaptors();
    testLayout();
    testRecords();
    testHooks();
    testLimits();
    testRandomNesting();
    testPrint();
    testTracer();
    pass();}
