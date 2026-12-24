#pragma once
#include "01-template.hpp"

#ifdef LOCAL
#ifdef _WIN32
#include <io.h>
#else
#include <unistd.h>
#endif

namespace Debug {
    constexpr int LIMIT = 1000, EDGE = 3, ENDS = 30, WIDTH = 120;

    template<typename T> inline constexpr bool IS_BIT_PROXY =
        std::is_class_v<T> && std::is_convertible_v<const T &, bool> && requires(T r) { r.flip(); };
    template<typename T> inline constexpr bool IS_UNSCOPED_ENUM = false;
    template<typename T> requires std::is_enum_v<T>
    inline constexpr bool IS_UNSCOPED_ENUM<T> = std::is_convertible_v<T, std::underlying_type_t<T>>;
    template<typename T> inline constexpr bool IS_MAP = false;
    template<typename T> requires requires(const T &x) { typename T::mapped_type; x.begin()->first; x.begin()->second; }
    inline constexpr bool IS_MAP<T> = !std::is_same_v<typename T::mapped_type, null_type>;
    template<typename T> inline constexpr bool IS_HASHED = requires { typename T::hasher; } || requires { typename T::hash_fn; };

    template<typename T, typename C>
    const C &container(const queue<T, C> &x) {
        struct Accessor : queue<T, C> {
            static const C &get(const queue<T, C> &q) { return q.*&Accessor::c; }
        };
        return Accessor::get(x);}
    template<typename T, typename C>
    const C &container(const stack<T, C> &x) {
        struct Accessor : stack<T, C> {
            static const C &get(const stack<T, C> &q) { return q.*&Accessor::c; }
        };
        return Accessor::get(x);}
    template<typename T, typename C, typename Comp>
    const C &container(const std::priority_queue<T, C, Comp> &x) {
        struct Accessor : std::priority_queue<T, C, Comp> {
            static const C &get(const std::priority_queue<T, C, Comp> &q) { return q.*&Accessor::c; }
        };
        return Accessor::get(x);}

    struct Any { template<typename T> operator T() const; };
    template<typename T, size_t N>
    constexpr bool AGG_SIZE_GEQ = []<size_t ...I>(std::index_sequence<I...>) {
        return requires { T{(void(I), Any{})...}; };}(std::make_index_sequence<N>{});
    template<typename T>
    constexpr int anySize() {
        return []<size_t ...I>(std::index_sequence<I...>) {
            int res = 0;
            ((AGG_SIZE_GEQ<T, I> ? res = int(I) : 0), ...);
            return res;}(std::make_index_sequence<10>{});}
    // R: the member count of aggregate T, 9 above 8
    template<typename T>
    constexpr int aggregateSize() {
        if constexpr (!requires { T{}; }) { return anySize<T>(); }
        else if constexpr (requires { T{{}, {}, {}, {}, {}, {}, {}, {}, {}}; }) { return 9; }
        else if constexpr (requires { T{{}, {}, {}, {}, {}, {}, {}, {}}; }
                           && !requires { T{{}, {}, {}, {}, {}, {}, {}, {}, Any{}}; }) { return 8; }
        else if constexpr (requires { T{{}, {}, {}, {}, {}, {}, {}}; } && !requires { T{{}, {}, {}, {}, {}, {}, {}, Any{}}; }) { return 7; }
        else if constexpr (requires { T{{}, {}, {}, {}, {}, {}}; } && !requires { T{{}, {}, {}, {}, {}, {}, Any{}}; }) { return 6; }
        else if constexpr (requires { T{{}, {}, {}, {}, {}}; } && !requires { T{{}, {}, {}, {}, {}, Any{}}; }) { return 5; }
        else if constexpr (requires { T{{}, {}, {}, {}}; } && !requires { T{{}, {}, {}, {}, Any{}}; }) { return 4; }
        else if constexpr (requires { T{{}, {}, {}}; } && !requires { T{{}, {}, {}, Any{}}; }) { return 3; }
        else if constexpr (requires { T{{}, {}}; } && !requires { T{{}, {}, Any{}}; }) { return 2; }
        else if constexpr (requires { T{{}}; } && !requires { T{{}, Any{}}; }) { return 1; }
        else { return anySize<T>(); }}

    template<size_t I, typename T>
    decltype(auto) element(const T &x) { using std::get; return get<I>(x); }

    struct Text { string s; };
    template<typename T> struct All { const T &x; };
    template<typename T> struct Indexed { const T &x; bool mask = false; };
    template<typename T> struct Bits { const T &x; int base, width; };
    template<typename T> struct Edges { const T &x; };

    // D: x outlives the result; R: x printed in full, each number exact in place of INF
    template<typename T> All<T> all(const T &x) { return {x}; }
    // D: x outlives the result; R: x with the index of each element as its key
    template<typename T> Indexed<T> indexed(const T &x) { return {x}; }
    // D: x outlives the result; R: x with the index of each element in base 2 as its key, all of one width
    template<typename T> Indexed<T> masks(const T &x) { return {x, true}; }
    // D: x outlives the result; R: x with each integer in base 2, two's complement below 0, at least width digits
    template<typename T> Bits<T> bin(const T &x, int width = 0) { return {x, 2, width}; }
    template<typename T> Bits<T> hex(const T &x, int width = 0) { return {x, 16, width}; }
    // D: x outlives the result, each element = (u, v) or (u, v, labels...); R: x as the edges dot draws
    template<typename T> Edges<T> edges(const T &x) { return {x}; }

    struct Node {
        enum Kind : uint8_t { TEXT, NUMBER, REAL, STRING, SEQUENCE, TUPLE, RECORD, MORE };

        Kind kind = TEXT;
        // s = the text, or what opens a group; sci = a REAL in exponent form
        string s = {}, sci = {};
        // key = the map key, index or field name, at most one node
        vector<Node> kids = {}, key = {};
        // skipped = the elements a MORE node replaces, or the descendants a tree line hides
        lng skipped = 0;
        // node = a hook's node, which clip may drop
        bool node = false, exact = false;
    };

    inline string more(lng k) { return "... " + std::to_string(k) + " more ..."; }

    // E: a sequence and a record's last run of nodes (every run for all) keep EDGE at each end, one MORE node between
    inline void clip(Node &a, bool all = false) {
        vector<Node> &v = a.kids;
        auto part = [&](int i) { return a.kind == Node::SEQUENCE || v[i].node; };
        for (int r = int(v.size()); r > 0; --r) {
            int l = r;
            while (l > 0 && part(l - 1)) { --l; }
            int k = l + EDGE, extra = r - k - EDGE;
            r = l;
            if (!all) { r = 0; }
            if (extra <= 0) { continue; }
            if (v[k].kind != Node::MORE) { v[k] = Node{.kind = Node::MORE, .skipped = 1, .node = true}; }
            v[k].skipped += extra - 1;
            v.erase(v.begin() + k + 1, v.begin() + k + extra);}}
    inline void clipAll(Node &a) {
        if (a.exact) { return; }
        if (a.kind == Node::SEQUENCE || a.kind == Node::RECORD) { clip(a, true); }
        for (Node &b : a.key) { clipAll(b); }
        for (Node &b : a.kids) { clipAll(b); }}

    // Rival = the argument of deleted hooks that win or tie where x reaches a hook only by a conversion to another type
    struct Rival { template<typename T> Rival(const T&); };
    void debugString(Rival) = delete;
    template<typename T, typename ...O> requires std::is_enum_v<std::remove_cvref_t<T>> void debugString(T&&, O&&...) = delete;

    struct Builder {
        bool exact = false;
        int base = 10, width = 0;
        lng count = 0;

        template<typename T>
        Node make(const T &x) {
            Node res = build(x);
            if (over()) { clipAll(res); }
            return res;}
        bool over() const { return !exact && count > LIMIT; }
        void tally(const Node &a) { count += !exact && (a.kind != Node::SEQUENCE || a.kids.empty()); }

        template<typename F>
        void ends(string_view s, F add) const {
            int n = int(s.size());
            if (exact || n <= LIMIT) { add(s); return; }
            auto start = [&](int i) {
                for (int k = 0; k < 3 && (s[i] & 0xC0) == 0x80; ++k) { ++i; }
                return i;};
            int l = start(ENDS), r = start(n - ENDS);
            add(s.substr(0, l)); add(more(r - l)); add(s.substr(r));}
        Node quoted(string_view s, char q, Node::Kind kind) const {
            Node res{.kind = kind, .s = string(1, q)};
            ends(s, [&](string_view t) {
                for (char c : t) {
                    if (uint8_t(c) >= 32 && c != 127) { res.s += c; }
                    else if (c == 0) { res.s += "\\0"; }
                    else if (c >= 7 && c <= 13) { res.s += '\\'; res.s += "abtnvfr"[c - 7]; }
                    else { res.s += "\\x"; res.s += char('0' + c / 16); res.s += "0123456789abcdef"[c % 16]; }}});
            res.s += q;
            return res;}
        // R: the text as a leaf without trailing line breaks, a number where it reads as one
        Node leaf(string_view s, Node::Kind kind = Node::TEXT) const {
            while (s.ends_with('\n')) { s.remove_suffix(1); }
            Node res{.kind = kind};
            ends(s, [&](string_view t) { res.s += t; });
            string_view t = s.substr(s.starts_with('-') || s.starts_with('+'));
            long double v = 0;
            const char *end = t.data() + t.size();
            bool number = !t.empty() && std::isdigit(uint8_t(t[0])) && std::from_chars(t.data(), end, v).ptr == end;
            if (kind == Node::TEXT && (number || t == "INF")) {
                res.kind = s.find_first_of(".e") == s.npos ? Node::NUMBER : Node::REAL;
                res.sci = res.s;}
            return res;}

        template<typename T>
        Node integer(T x) const {
            bool neg = false;
            string s;
            if (base != 10) {
                for (auto v = std::make_unsigned_t<T>(x); v || s.empty(); v = decltype(v)(v / base)) { s += "0123456789abcdef"[int(v % base)]; }
                if (int(s.size()) < width) { s.resize(size_t(width), '0'); }
                if (base == 16) { s += "x0"; }
                reverse(s.begin(), s.end());
                return {.kind = Node::NUMBER, .s = s};}
            if constexpr (std::is_signed_v<T>) {
                neg = x < 0;
                if constexpr (sizeof(T) == 4 || sizeof(T) == 8) {
                    constexpr T INF = T(sizeof(T) == 4 ? INF32 : INF64);
                    if (!exact && (x >= INF || x <= -INF)) { return {.kind = Node::NUMBER, .s = neg ? "-INF" : "INF"}; }}}
            ulll v = neg ? -ulll(x) : ulll(x);
            do { s += char('0' + int(v % 10)); v /= 10; } while (v);
            if (neg) { s += '-'; }
            reverse(s.begin(), s.end());
            return {.kind = Node::NUMBER, .s = s};}
        template<typename T>
        Node enumerator(T x) const {
            using U = std::underlying_type_t<T>;
            return integer(std::conditional_t<std::is_same_v<U, bool>, uint8_t, U>(x));}
        template<typename T>
        Node real(T x) const {
            if (std::isnan(x)) { return {.kind = Node::REAL, .s = "nan", .sci = "nan"}; }
            if (std::isinf(x)) { return {.kind = Node::REAL, .s = x < 0 ? "-INF" : "INF", .sci = x < 0 ? "-INF" : "INF"}; }
            char buf[64];
            Node res{.kind = Node::REAL};
            res.s.assign(buf, std::to_chars(buf, buf + sizeof(buf), x).ptr);
            res.sci.assign(buf, std::to_chars(buf, buf + sizeof(buf), x, std::chars_format::scientific).ptr);
            return res;}

        template<bool MAP, typename R>
        void items(Node &res, R &&x) {
            auto it = std::ranges::begin(x);
            auto last = std::ranges::end(x);
            for (; it != last; ++it) {
                auto &&y = *it;
                if constexpr (MAP) {
                    Node key = build(y.first);
                    res.kids.push_back(build(y.second));
                    res.kids.back().key.push_back(std::move(key));}
                else { res.kids.push_back(build(y)); }
                tally(res.kids.back());
                if (!over()) { continue; }
                clip(res);
                if constexpr (std::random_access_iterator<decltype(it)> && std::sized_sentinel_for<decltype(last), decltype(it)>) {
                    auto skip = last - it - 1 - EDGE;
                    if (skip > 0 && int(res.kids.size()) > EDGE && res.kids[EDGE].kind == Node::MORE) {
                        res.kids[EDGE].skipped += lng(skip);
                        it += skip;}}}}
        template<typename T>
        Node sequence(const T &x) {
            Node res{.kind = Node::SEQUENCE, .s = "{"};
            constexpr bool MAP = IS_MAP<T>;
            if constexpr (IS_HASHED<T>) {
                if constexpr (requires(const typename T::key_type &a) { { a < a } -> std::convertible_to<bool>; }) {
                    auto key = [](auto p) -> const typename T::key_type & {
                        if constexpr (MAP) { return p->first; } else { return *p; }};
                    vector<decltype(&*x.begin())> p;
                    for (const auto &y : x) { p.push_back(&y); }
                    std::stable_sort(p.begin(), p.end(), [&](auto a, auto b) { return key(a) < key(b); });
                    items<MAP>(res, p | std::views::transform([](auto a) -> decltype(auto) { return *a; }));
                    return res;}}
            if constexpr (std::ranges::range<const T>) { items<MAP>(res, x); }
            else {
                auto copy = x;
                items<MAP>(res, copy);}
            return res;}
        template<typename T, size_t ...I>
        Node tupled(const T &x, std::index_sequence<I...>) {
            Node res{.kind = Node::TUPLE, .s = "("};
            (res.kids.push_back(build(Debug::element<I>(x))), ...);
            return res;}
        template<typename ...T>
        Node members(const T &...x) { return tupled(std::tie(x...), std::index_sequence_for<T...>{}); }

        struct View {
            Builder &b;
            Node res{.kind = Node::RECORD, .s = "["};

            friend void debugView(Rival, View&) = delete;
            template<typename T, typename ...O> requires std::is_enum_v<std::remove_cvref_t<T>> friend void debugView(T&&, O&&...) = delete;
            template<typename T> void operator()(const T &x) { add(b.build(x)); }
            template<typename T> void operator()(const string &name, const T &x) { add(b.build(x), name); }
            template<typename T>
            void node(int, const string &label, const T &x) {
                add(b.build(x), label);
                res.kids.back().node = true;
                b.tally(res.kids.back());
                if (b.over()) { clip(res); }}
            void add(Node a, const string &name = "") {
                if (!name.empty()) { a.key.push_back(Node{.s = name}); }
                res.kids.push_back(std::move(a));}
        };

        template<typename T> static constexpr bool OWN_VIEW = !std::is_array_v<T> && requires(const T &x, View &out) { debugView(x, out); };
        template<typename T> static constexpr bool OWN_STRING =
            !std::is_array_v<T> && requires(const T &x) { { debugString(x) } -> std::convertible_to<string>; };

        Node build(const Text &x) { return {.s = x.s}; }
        template<typename T>
        Node build(const All<T> &a) {
            bool old = std::exchange(exact, true);
            Node res = build(a.x);
            exact = old; res.exact = true;
            return res;}
        template<typename T>
        Node build(const Bits<T> &a) {
            auto old = pair(std::exchange(base, a.base), std::exchange(width, a.width));
            Node res = build(a.x);
            std::tie(base, width) = old;
            return res;}
        template<typename T>
        Node build(const Indexed<All<T>> &a) {
            Indexed<T> x{a.x.x, a.mask};
            return build(All<Indexed<T>>{x});}
        template<typename T>
        Node build(const Indexed<Bits<T>> &a) {
            Indexed<T> x{a.x.x, a.mask};
            return build(Bits<Indexed<T>>{x, a.x.base, a.x.width});}
        template<typename T>
        Node build(const Indexed<T> &a) {
            if constexpr (std::is_pointer_v<T>) { if (!a.x) { return build(a.x); } }
            Node res;
            if constexpr (std::is_convertible_v<const T &, string_view> && !std::is_null_pointer_v<T>) { res = sequence(string_view(a.x)); }
            else { res = build(a.x); }
            if (res.kind != Node::SEQUENCE) { return res; }
            lng i = 0, n = 0;
            for (const Node &b : res.kids) { n += b.kind == Node::MORE ? b.skipped : 1; }
            Builder bits{.base = 2, .width = int(std::bit_width(ulng(n - 1)))};
            for (Node &b : res.kids) {
                if (b.kind == Node::MORE) { i += b.skipped; }
                else if (b.key.empty()) {
                    b.key.push_back(a.mask ? Node{.s = bits.integer(i).s} : Node{.kind = Node::NUMBER, .s = std::to_string(i)});
                    ++i;}}
            return res;}
        template<typename T> Node build(const Edges<T> &a) { return build(a.x); }
        template<typename T> Node build(const std::complex<T> &x) { return members(x.real(), x.imag()); }
        template<size_t N>
        Node build(const bitset<N> &x) { return leaf(x.to_string(), Node::STRING); }
        template<typename T>
        Node build(const std::optional<T> &x) {
            if (!x) { return {.s = "nullopt"}; }
            Node res = members(*x);
            res.s = "optional(";
            return res;}
        template<typename ...T>
        Node build(const std::variant<T...> &x) {
            if (x.valueless_by_exception()) { return {.s = "variant(valueless)"}; }
            Node res = std::visit([&](const auto &y) { return members(y); }, x);
            res.s = "variant[" + std::to_string(x.index()) + "](";
            return res;}
        template<typename T>
        Node build(const T &x) {
            if constexpr (OWN_VIEW<T>) {
                View out{*this};
                debugView(x, out);
                if (out.res.kids.size() != 1 || !out.res.kids[0].key.empty()) { return std::move(out.res); }
                Node res = std::move(out.res.kids[0]);
                res.node = false;
                if (res.kind == Node::SEQUENCE) { res.s = "["; }
                return res;}
            else if constexpr (OWN_STRING<T>) { return leaf(string(debugString(x))); }
            else if constexpr (std::is_same_v<T, bool> || IS_BIT_PROXY<T>) { return {.kind = Node::NUMBER, .s = bool(x) ? "true" : "false"}; }
            else if constexpr (std::is_same_v<T, char>) { return quoted(string_view(&x, 1), '\'', Node::TEXT); }
            else if constexpr (std::is_integral_v<T>) { return integer(x); }
            else if constexpr (std::is_floating_point_v<T>) { return real(x); }
            else if constexpr (std::is_same_v<T, std::nullptr_t>) { return {.s = "nullptr"}; }
            else if constexpr (std::is_same_v<T, char*> || std::is_same_v<T, const char*>) {
                return x ? quoted(x, '"', Node::STRING) : Node{.s = "nullptr"};}
            else if constexpr (std::is_convertible_v<const T &, string_view>) { return quoted(x, '"', Node::STRING); }
            else if constexpr (std::is_same_v<T, std::nullopt_t>) { return {.s = "nullopt"}; }
            else if constexpr (std::is_same_v<T, std::monostate>) { return {.s = "monostate"}; }
            else if constexpr (requires { Debug::container(x); }) { return build(Debug::container(x)); }
            else if constexpr (std::ranges::range<const T> || (std::ranges::range<T> && std::copy_constructible<T>)) { return sequence(x); }
            else if constexpr (requires { std::tuple_size<T>::value; }) {
                return tupled(x, std::make_index_sequence<std::tuple_size_v<T>>{});}
            else if constexpr (requires (ostream &os) { os << x; }) {
                std::ostringstream os;
                os << x;
                if constexpr (IS_UNSCOPED_ENUM<T>) {
                    auto v = +x;
                    if (os.str() == string(1, char(x)) || os.str() == std::to_string(v)) {
                        if constexpr (sizeof(v) == sizeof(x)) { return build(v); } else { return enumerator(x); }}}
                return leaf(os.str());}
            else if constexpr (requires { x.val(); }) { return build(x.val()); }
            else if constexpr (std::is_enum_v<T>) { return enumerator(x); }
            else if constexpr (std::is_aggregate_v<T>) {
                constexpr int N = aggregateSize<T>();
                if constexpr (N == 8) { auto &[a, b, c, d, e, f, g, h] = x; return members(a, b, c, d, e, f, g, h); }
                else if constexpr (N == 7) { auto &[a, b, c, d, e, f, g] = x; return members(a, b, c, d, e, f, g); }
                else if constexpr (N == 6) { auto &[a, b, c, d, e, f] = x; return members(a, b, c, d, e, f); }
                else if constexpr (N == 5) { auto &[a, b, c, d, e] = x; return members(a, b, c, d, e); }
                else if constexpr (N == 4) { auto &[a, b, c, d] = x; return members(a, b, c, d); }
                else if constexpr (N == 3) { auto &[a, b, c] = x; return members(a, b, c); }
                else if constexpr (N == 2) { auto &[a, b] = x; return members(a, b); }
                else if constexpr (N == 1) { auto &[a] = x; return members(a); }
                else if constexpr (std::is_empty_v<T>) { return {.s = "{}"}; }
                else { return {.s = "<aggregate: provide operator<< or debugView>"}; }}
            else { static_assert(sizeof(T) == 0, "Debug: provide operator<< or debugView(x, out)"); }}
    };

    struct Width { bool on = false, sci = false; int frac = 0, all = 0; };
    struct Layout {
        string res = {};
        // trial = a record above is being tried on one line
        bool flat = false, trial = false;
        // start = the length of res before that record
        size_t start = 0;

        static bool level(const Node &a) { return a.kind == Node::SEQUENCE || a.kind == Node::STRING; }
        static int depth(const Node &a) {
            int res = 0;
            if (a.kind == Node::SEQUENCE) { for (const Node &b : a.kids) { chmax(res, depth(b)); } }
            return res + level(a);}
        template<typename F>
        static void leaves(const Node &a, F f) {
            if (a.kind == Node::NUMBER || a.kind == Node::REAL) { f(a); }
            for (const Node &b : a.kids) {
                for (const Node &k : b.key) { leaves(k, f); }
                leaves(b, f);}}
        static int frac(const string &s) { return int(s.size() - min(s.find_first_of(".e"), s.size())); }
        static string number(const Node &a, const Width &w) {
            string s = w.sci && a.kind == Node::REAL ? a.sci : a.s;
            if (w.on && a.kind == Node::REAL) { s.append(size_t(max(w.frac - frac(s), 0)), ' '); }
            s.insert(0, size_t(max(w.all - int(s.size()), 0)), ' ');
            return s;}
        static Width measure(const Node &a) {
            Width w{.on = true};
            leaves(a, [&](const Node &b) { w.sci |= b.kind == Node::REAL && b.s.find('e') != string::npos; });
            leaves(a, [&](const Node &b) { if (b.kind == Node::REAL) { chmax(w.frac, frac(w.sci ? b.sci : b.s)); } });
            leaves(a, [&](const Node &b) { chmax(w.all, int(number(b, {true, w.sci, w.frac, 0}).size())); });
            return w;}
        static int columns(string_view s) { return int(std::count_if(s.begin(), s.end(), [](char c) { return (c & 0xC0) != 0x80; })); }
        int column() const { return columns(string_view(res).substr(res.rfind('\n') + 1)); }

        // R: the record on trial cannot stay on one line
        bool broken() const { return res.size() - start > 4 * size_t(WIDTH) || res.find('\n', start) != string::npos; }

        void group(const Node &a, const string &open, const string &sep, int ind, const Width &w) {
            res += open;
            for (bool first = true; const Node &b : a.kids) {
                if (trial && !flat && broken()) { return; }
                if (!std::exchange(first, false)) { res += sep; }
                for (const Node &k : b.key) {
                    emit(k, ind, w);
                    if (a.kind != Node::RECORD || b.kind != Node::TEXT || !b.s.empty()) { res += ": "; }}
                emit(b, ind, w);}
            res += a.s.back() == '{' ? '}' : a.s.back() == '[' ? ']' : ')';}
        // E: appends a to res, a record broken inside a indented from column ind
        void emit(const Node &a, int ind = 0, const Width &w = {}) {
            if (a.kind == Node::MORE) { res += more(a.skipped); }
            else if (a.kind == Node::NUMBER || a.kind == Node::REAL) { res += number(a, w); }
            else if (a.kind == Node::TUPLE) { group(a, a.s, ", ", ind, w); }
            else if (a.kind == Node::RECORD) {
                size_t at = res.size();
                bool old = std::exchange(trial, true);
                if (!old) { start = at; }
                group(a, a.s, ", ", ind, w);
                trial = old;
                if (flat || trial || a.kids.empty() || (!broken() && columns(string_view(res).substr(at)) <= WIDTH)) { return; }
                res.resize(at);
                string next = '\n' + string(size_t(ind + 2), ' ');
                group(a, a.s + next, ',' + next, ind + 2, w);}
            else if (a.kind == Node::SEQUENCE) {
                if (flat || a.kids.size() < 2 || std::none_of(a.kids.begin(), a.kids.end(), level)) { group(a, a.s, ", ", ind, w); return; }
                int in = column() + 1;
                string sep = (depth(a) >= 3 ? ",\n\n" : ",\n") + string(size_t(in), ' ');
                group(a, a.s, sep, in, w.on ? w : measure(a));}
            else if (a.s.find('\n') == string::npos) { res += a.s; }
            else {
                string next = flat ? " " : '\n' + string(size_t(column()), ' ');
                for (char c : a.s) { if (c == '\n') { res += next; } else { res += c; } }}}
    };

    inline string text(const Node &a, bool flat = false) {
        Layout res{.flat = flat};
        res.emit(a);
        return res.res;}
    template<typename T>
    string to_string(const T &x) { return Debug::text(Builder{}.make(x)); }

    // D: 0 <= l <= r for each pair, one pair per dimension; R: elements [l, r), ends past the range cut off
    template<std::ranges::viewable_range R, typename ...Args>
    auto slice(R &&ran, int l, int r, Args ...args) {
        static_assert(sizeof...(args) % 2 == 0, "slice needs (l, r) pairs");
        assert(0 <= l && l <= r);
        if constexpr (!std::is_lvalue_reference_v<R> && !std::ranges::view<std::remove_cvref_t<R>> && !std::ranges::random_access_range<R>) {
            return slice(vector<std::ranges::range_value_t<R>>(ran.begin(), ran.end()), l, r, args...);}
        else {
            auto v = std::forward<R>(ran) | std::views::drop(ptrdiff_t(l)) | std::views::take(ptrdiff_t(max(r - l, 0)));
            if constexpr (sizeof...(args) == 0) { return v; }
            else { return std::move(v) | std::views::transform([=](auto &&cur) { return slice(std::forward<decltype(cur)>(cur), args...); }); }}}

    // R: the line of a node
    template<typename T>
    string line(const string &label, const T &x) {
        string s = Debug::text(Builder{}.make(x), true);
        return label + (label.empty() || s.empty() ? "" : ": ") + s;}

    struct Tree {
        static constexpr int NIL = -1;
        enum Zoom : uint8_t { NONE, VERTEX, RANGE };

        int levels;
        Zoom zoom = NONE;
        lng l = 0, r = 0;
        Builder b = {};
        Node top{.kind = Node::SEQUENCE};
        // heads = the depths and texts of the open lines above all ranges, outermost first
        vector<pair<int, Node>> heads = {};
        // shown = the index in heads of the last line drawn from it
        int shown = NIL;
        // root = the depth of the zoomed node; cut = the depth of the first range
        int root = NIL, cut = NIL;
        // old = b.count before the zoomed node
        lng old = 0;

        template<typename T> void operator()(const T &) {}
        template<typename T> void operator()(const string &, const T &) {}
        // E: none, its presence tells a hook that out draws nodes
        template<typename ...T> requires (sizeof...(T) <= 1) void edge(int, int, const T &...) {}
        // D: d <= the depth of the previous call + 1, nodes in preorder
        template<typename T>
        void node(int d, const string &label, const T &x) {
            auto line = [&]() { return Node{.kind = Node::SEQUENCE, .s = Debug::line(label, x)}; };
            if (zoom != NONE) {
                if (d <= root) { root = NIL; }
                while (!heads.empty() && d <= heads.back().first) { heads.pop_back(); }
                int head = int(heads.size()) - 1;
                if (shown > head) { shown = NIL; }
                if (d <= cut) { cut = NIL; }
                long long a = 0, c = 0;
                int end = 0;
                bool range = std::sscanf(label.c_str(), "[%lld, %lld)%n", &a, &c, &end) == 2 && end == int(label.size());
                if (range && cut == NIL) { cut = d; }
                if (zoom == RANGE ? range && a <= l && r <= c : label == std::to_string(l)) {
                    if (std::exchange(shown, head) != head) { top.kids.push_back(heads[head].second); }
                    if (root == NIL) { old = b.count; }
                    else {
                        (heads.empty() ? top : top.kids.back()).kids.pop_back();
                        b.count = old;}
                    root = d;}
                else if (root < 0) {
                    if (zoom == RANGE && cut == NIL) { heads.push_back({d, line()}); }
                    return;}}
            int deep = d - max(root, 0), shift = !heads.empty();
            Node *p = &top;
            for (int i = 0; i < min(deep, levels) + shift; ++i) {
                assert(!p->kids.empty());
                p = &p->kids.back();}
            if (deep >= levels) { ++p->skipped; return; }
            p->kids.push_back(line());
            ++b.count;
            if (b.over()) { clip(*p); }}

        static void draw(string &res, const Node &a, const string &pad, bool nested) {
            for (int i = 0; i < int(a.kids.size()); ++i) {
                const Node &c = a.kids[i];
                bool last = i + 1 == int(a.kids.size());
                res += (res.empty() ? "" : "\n") + pad + (!nested ? "" : last ? "└─ " : "├─ ");
                if (c.kind == Node::MORE) { res += more(c.skipped); continue; }
                res += c.s + (c.skipped ? ' ' + more(c.skipped) : "");
                draw(res, c, pad + (!nested ? "" : last ? "   " : "│  "), true);}}
        template<typename T>
        Text show(const T &x) {
            static_assert(Builder::OWN_VIEW<T>, "Debug::tree needs a debugView hook");
            assert(levels > 0);
            debugView(x, *this);
            if (b.over()) { clipAll(top); }
            string res;
            draw(res, top, "", false);
            return {res.empty() ? "<no nodes>" : res};}
    };

    template<typename T>
    struct Heap {
        const T &a;
        int root;

        template<typename O> friend void debugView(const Heap &h, O &out) { h.view(out, h.root, 0); }
        template<typename O>
        void view(O &out, int i, int d) const {
            if (i >= int(std::size(a))) { return; }
            out.node(d, std::to_string(i), a[i]);
            for (int j : {2 * i + 1 - root, 2 * i + 2 - root}) { view(out, j, d + 1); }}
    };
    template<typename G, typename ...D>
    struct Rooted {
        const G &g;
        int root;
        tuple<const D &...> data;

        template<typename T>
        static decltype(auto) at(const T &a, int v) {
            if constexpr (std::is_invocable_v<const T &, int>) { return a(v); }
            else {
                assert(v < int(std::size(a)));
                return a[v];}}
        template<typename O>
        friend void debugView(const Rooted &t, O &out) {
            vector<bool> seen(std::size(t.g));
            vector<pair<int, decltype(std::begin(t.g[0]))>> path;
            auto draw = [&](int v, const auto &...x) {
                if constexpr (sizeof...(x) == 0) { out.node(int(path.size()), std::to_string(v), Text{}); }
                else if constexpr (sizeof...(x) == 1) { (out.node(int(path.size()), std::to_string(v), x), ...); }
                else { out.node(int(path.size()), std::to_string(v), std::tie(x...)); }};
            auto open = [&](int v, const auto &...w) {
                assert(0 <= v && v < int(seen.size()));
                if (seen[v]) { return; }
                seen[v] = true;
                std::apply([&](const D &...a) { draw(v, w..., at(a, v)...); }, t.data);
                path.push_back({v, std::begin(t.g[v])});};
            open(t.root);
            while (!path.empty()) {
                auto &[v, it] = path.back();
                if (it == std::end(t.g[v])) { path.pop_back(); continue; }
                const auto &e = *it++;
                using E = std::remove_cvref_t<decltype(e)>;
                if constexpr (std::is_integral_v<E>) { open(int(e)); }
                else if constexpr (requires { std::tuple_size<E>::value; }) { open(int(Debug::element<0>(e)), Debug::element<1>(e)); }
                else {
                    const auto &[to, w] = e;
                    open(int(to), w);}}}
    };
    // D: root in [0, 2), a outlives the result; R: the tree of root a[root] and children 2 * i + 1 - root, 2 * i + 2 - root
    template<typename T> Heap<T> heap(const T &a, int root = 1) { assert(root == 0 || root == 1); return {a, root}; }
    // D: g[v] = u or (u, label), u < size(g) <= size(a), g and a outlive R; R: the DFS tree, v with label and a[v] or a(v)
    template<typename G, typename ...D>
    Rooted<G, D...> rooted(const G &g, int root = 0, const D &...data) {
        assert(0 <= root && root < int(std::size(g)));
        return {g, root, {data...}};}

    // D: levels > 0, l < r; R: the hook's nodes as lines from vertex v or the smallest range containing [l, r)
    template<typename T> Text tree(const T &x, int levels = 8) { return Tree{.levels = levels}.show(x); }
    template<typename T> Text tree(const T &x, int levels, lng v) { return Tree{.levels = levels, .zoom = Tree::VERTEX, .l = v}.show(x); }
    template<typename T>
    Text tree(const T &x, int levels, lng l, lng r) {
        assert(l < r);
        return Tree{.levels = levels, .zoom = Tree::RANGE, .l = l, .r = r}.show(x);}

    struct Drawing {
        bool directed;
        // values = whether a hook reported a value or field, or there is none: without nodes the text of the graph is read
        bool values = false;
        string vertices = {}, edges = {};
        // path = the nodes above the next one, n = the nodes so far
        vector<int> path = {};
        int n = 0;

        static string quote(const string &s) {
            string res = "\"";
            for (char c : s) { if (c == '"' || c == '\\') { res += '\\'; } res += c; }
            return res + '"';}
        void edge(const string &u, const string &v, const string &label, bool dashed = false) {
            edges += "  " + quote(u) + (directed ? " -> " : " -- ") + quote(v);
            edges += (dashed ? " [style=dashed]" : label.empty() ? "" : " [label=" + quote(label) + "]") + ";\n";}

        template<typename T> void operator()(const T &) { values = true; }
        template<typename T> void operator()(const string &, const T &) { values = true; }
        template<typename T>
        void node(int d, const string &label, const T &x) {
            assert(0 <= d && d <= int(path.size()));
            path.resize(size_t(std::clamp(d, 0, int(path.size()))));
            vertices += "  " + quote(std::to_string(n)) + " [label=" + quote(line(label, x)) + "];\n";
            if (!path.empty()) { edge(std::to_string(path.back()), std::to_string(n), ""); }
            path.push_back(n++);}
        // D: u, v = two of the nodes so far, by their order; E: draws an edge, dashed without a label
        template<typename ...T> requires (sizeof...(T) <= 1)
        void edge(int u, int v, const T &...label) {
            assert(0 <= min(u, v) && max(u, v) < n);
            edge(std::to_string(u), std::to_string(v), (text(Builder{}.make(label)) + ... + ""), sizeof...(T) == 0);}

        static string text(const Node &a) { return Debug::text(a, true); }
        // R: res, then the parts of a from k on
        static string labels(string res, const Node &a, size_t k) {
            for (; k < a.kids.size(); ++k) { res += (res.empty() ? "" : ", ") + text(a.kids[k]); }
            return res;}
        // R: which element of a is no edge, empty if none; E: draws the elements before it
        string list(const Node &a) {
            for (const Node &e : a.kids) {
                if (e.kids.size() < 2) { return text(e) + " is no edge"; }
                edge(text(e.kids[0]), text(e.kids[1]), labels("", e, 2));}
            return "";}
        // R: whether a or a part of it is a hook's node, which the text shows without its depth
        static bool trees(const Node &a) { return a.node || std::any_of(a.kids.begin(), a.kids.end(), trees); }

        // VALUE = a map's value is a target, ELEMENT = its elements are, PART = their first parts are, UNTOLD = the text tells
        enum Held { UNTOLD, VALUE, ELEMENT, PART };
        // R: whether E starts with a K
        template<typename K, typename E>
        static constexpr bool LEADS = requires { requires std::is_same_v<K, std::ranges::range_value_t<E>>; } ||
                                      requires { requires (std::tuple_size<E>::value > 0) && std::is_same_v<K, std::tuple_element_t<0, E>>; };
        // R: whether M, a value of a map from K, is {label: several targets}
        template<typename K, typename M> static constexpr bool LISTS = false;
        template<typename K, typename M> requires (IS_MAP<M> && std::ranges::range<typename M::mapped_type>)
        static constexpr bool LISTS<K, M> =
            !std::is_same_v<K, typename M::mapped_type> && !std::is_convertible_v<typename M::mapped_type, string_view>;
        // R: where a map from K to M holds its targets, by their types
        template<typename K, typename M>
        static constexpr Held held() {
            auto in = []<typename E>(std::type_identity<E>) { return std::is_same_v<K, E> ? ELEMENT : LEADS<K, E> ? PART : UNTOLD; };
            if constexpr (std::is_same_v<K, M>) { return VALUE; }
            else if constexpr (LISTS<K, M>) { return in(std::type_identity<std::ranges::range_value_t<typename M::mapped_type>>{}); }
            else if constexpr (IS_MAP<M>) { return in(std::type_identity<typename M::mapped_type>{}); }
            else if constexpr (std::ranges::range<M>) { return in(std::type_identity<std::ranges::range_value_t<M>>{}); }
            else { return LEADS<K, M> ? PART : UNTOLD; }}
        // R: whether a and b have the parts of one type, sequences of any length
        static bool alike(const Node &a, const Node &b) {
            size_t n = a.kids.size(), m = b.kids.size();
            return a.kind == b.kind && (a.kind == Node::SEQUENCE || n == m) &&
                   std::equal(a.kids.begin(), a.kids.begin() + lng(min(n, m)), b.kids.begin(), alike);}
        // D: types, lists = held, LISTS of the map a, else UNTOLD, true; R: why a is no graph, else empty; E: draws the edges
        string adjacency(const Node &a, Held types, bool lists) {
            vector<string> names;
            for (const Node &v : a.kids) { names.push_back(v.key.empty() ? std::to_string(names.size()) : text(v.key[0])); }
            set<string> known(names.begin(), names.end());
            bool keyed = a.kind == Node::SEQUENCE && !a.kids.empty() && !a.kids[0].key.empty();
            Node vertex = keyed ? a.kids[0].key[0] : Node{};
            auto listed = [&](const Node &x) { return known.contains(text(x)) || (keyed && alike(x, vertex)); };
            map<array<string, 3>, int> unpaired;
            for (int i = 0; i < int(a.kids.size()); ++i) {
                const Node &v = a.kids[i];
                const string &from = names[i];
                bool one = types == VALUE || v.kind != Node::SEQUENCE;
                Held by = types == VALUE || v.kind == Node::SEQUENCE || v.kind == Node::TUPLE ? types : UNTOLD;
                vertices += "  " + quote(from) + ";\n";
                vector<Node> ends;
                if (one) { ends = {v}; ends[0].key.clear(); }
                else {
                    for (const Node &e : v.kids) {
                        bool list = lists && !e.key.empty() && e.kind == Node::SEQUENCE && (e.kids.empty() || e.kids[0].key.empty());
                        if (!list) { ends.push_back(e); continue; }
                        for (const Node &t : e.kids) { ends.push_back(t); ends.back().key = e.key; }}}
                for (const Node &e : ends) {
                    bool told = by && (by != PART || !e.kids.empty()), whole = told ? by != PART : e.kids.empty() || listed(e);
                    size_t k = whole ? e.kids.size() : 1;
                    if (!whole && e.kind == Node::SEQUENCE && !e.kids[0].key.empty()) { return from + " holds maps, not targets"; }
                    bool nested = std::any_of(e.kids.begin() + lng(k), e.kids.end(), [](const Node &b) { return b.kind == Node::SEQUENCE; });
                    if (one && (nested || (!whole && e.kind == Node::RECORD))) { return from + " holds a struct, not targets"; }
                    const Node &target = whole ? e : e.kids[0];
                    string to = text(target), label = labels(e.key.empty() ? "" : text(e.key[0]), e, k);
                    if (to.starts_with('-')) { continue; }
                    if (!told && !listed(target)) { return "the target " + to + " of " + from + " is no vertex"; }
                    if (int &open = unpaired[{to, from, label}]; !directed && open > 0) { --open; continue; }
                    ++unpaired[{from, to, label}];
                    edge(from, to, label);}}
            bool fields = a.kind == Node::RECORD && !names.empty() && !std::isdigit(uint8_t(names[0][0]));
            return fields && edges.empty() ? names[0] + " is a field, no vertex" : "";}
        Text write(const string &file) const {
            std::ofstream os(file);
            os << (directed ? "digraph {\n" : "graph {\n") << vertices << edges << "}\n";
            os.close();
            assert(os);
            return {(os ? "wrote " : "could not write ") + file};}
    };
    // D: g = targets by vertex, edges(list) or a hook's nodes; R: the file or why g is no graph; E: writes Graphviz
    template<typename T>
    Text dot(const T &g, const string &file, bool directed = true) {
        Drawing res{.directed = directed};
        if constexpr (Builder::OWN_VIEW<T> && requires { debugView(g, res); }) { debugView(g, res); }
        else { res.values = true; }
        if (res.n == 0 && res.values) {
            Drawing::Held types = Drawing::UNTOLD;
            bool lists = true;
            if constexpr (IS_MAP<T>) {
                using K = typename T::key_type;
                using M = typename T::mapped_type;
                types = Drawing::held<K, M>();
                lists = Drawing::LISTS<K, M>;}
            Node a = Builder{.exact = true}.make(g);
            assert(a.kind == Node::SEQUENCE || a.kind == Node::RECORD);
            string why = Drawing::trees(a) ? "the nodes are inside a value or of a hook that is no template" :
                         requires { []<typename E>(const Edges<E> &) {}(g); } ? res.list(a) : res.adjacency(a, types, lists);
            if (!why.empty()) { return {"no graph: " + why}; }}
        return res.write(file);}
    // R: dot of the graph inside all, indexed, masks, bin or hex
    template<template<typename> typename W, typename T>
    requires (std::is_same_v<W<T>, All<T>> || std::is_same_v<W<T>, Indexed<T>> || std::is_same_v<W<T>, Bits<T>>)
    Text dot(const W<T> &g, const string &file, bool directed = true) { return dot(g.x, file, directed); }

    inline int dep = 0;
    inline bool color = string_view(std::getenv("NO_COLOR") ?: "").empty() && string_view(std::getenv("TERM") ?: "") != "dumb" &&
#ifdef _WIN32
                        _isatty(2);
#else
                        isatty(2);
#endif
    inline string_view indent() {
        static constexpr auto SPACES = []() { array<char, 128> v{}; v.fill(' '); return v; }();
        return string_view(SPACES.data(), size_t(2 * std::clamp(dep, 0, 64)));}
    inline string title(int line, string_view names) {
        return string(color ? "\033[1;31m" : "") + "[L" + std::to_string(line) + "] [" + string(names) + "]:" + (color ? "\033[0m" : "");}

    // R: the arguments in names, cut at the commas outside brackets and literals
    inline vector<string> split(string_view names) {
        vector<string> res(1);
        int depth = 0;
        char quote = 0, first = 0, last = 0;
        for (char c : names) {
            if (!quote && !std::isalnum(uint8_t(last)) && last != '\'') { first = c; }
            if (quote ? c == quote && last != '\\' : c == '"' || (c == '\'' && !std::isdigit(uint8_t(first)))) { quote = quote ? 0 : c; }
            if (!quote) { depth += (c == '(' || c == '[' || c == '{') - (c == ')' || c == ']' || c == '}'); }
            if (c == ',' && !quote && !depth) { res.emplace_back(); }
            else { res.back() += c; }
            last = last == '\\' ? 0 : c;}
        for (string &s : res) {
            s.erase(0, s.starts_with(' '));
            if (s.ends_with(' ')) { s.pop_back(); }}
        return res;}

    struct Calls {
        map<int, lng> count = {};

        ~Calls() {
            for (auto [line, k] : count) {
                if (k > LIMIT) { cerr << "[L" << line << "]: " << k - LIMIT << " prints suppressed\n"; }}}
    };
    inline Calls calls;

    template<typename ...Args>
    void print(int line, string_view names, const Args &...args) {
        lng k = ++calls.count[line];
        if (k > LIMIT + 1) { return; }
        cout.flush();
        string res = title(line, names);
        if (k > LIMIT) { res += " printed " + std::to_string(LIMIT) + " times, the rest is suppressed"; }
        else {
            vector<string> a{Debug::to_string(args)...}, name = split(names);
            bool tall = std::any_of(a.begin(), a.end(), [](const string &s) { return s.find('\n') != string::npos; });
            bool pack = std::any_of(name.begin(), name.end(), [](const string &s) { return s.ends_with("..."); });
            bool named = tall && !pack && a.size() > 1 && a.size() == name.size();
            for (int i = 0; i < int(a.size()); ++i) {
                res += tall ? '\n' : ' ';
                if (named && name[i] != a[i]) { res += name[i] + (a[i].find('\n') == string::npos ? ": " : ":\n"); }
                res += a[i];}}
        string out(indent());
        for (char c : res) { out += c; if (c == '\n') { out += indent(); } }
        cerr << out + '\n';}
    // R: x, an lvalue as a reference; E: prints x
    template<typename T>
    T value(int line, string_view names, T &&x) { Debug::print(line, names, x); return std::forward<T>(x); }

    struct Tracer {
        Tracer(const Tracer&) = delete;
        Tracer(Tracer&&) = delete;

        Tracer &operator=(const Tracer&) = delete;
        Tracer &operator=(Tracer&&) = delete;

        string v;

        Tracer(string x) : v(std::move(x)) {
            assert(dep >= 0 && dep < std::numeric_limits<int>::max());
            cout.flush();
            cerr << indent() << ">> " << v << '\n';
            dep++;}
        ~Tracer() {
            dep--;
            cout.flush();
            cerr << indent() << "<< " << v << '\n';}
    };
} // namespace Debug

#define debug(...) Debug::print(__LINE__, #__VA_ARGS__ __VA_OPT__(,) __VA_ARGS__)
#define debugv(...) Debug::value(__LINE__, #__VA_ARGS__, __VA_ARGS__)
#define TRACE_CNCAT(a, b) a##b
#define TRACE_GUARD(a, b) TRACE_CNCAT(a, b)
#define trace(x) Debug::Tracer TRACE_GUARD(_traceGuard, __COUNTER__){x}
#else
#define debug(...) void(0)
#define debugv(...) (__VA_ARGS__)
#define trace(x) void(0)
#endif
