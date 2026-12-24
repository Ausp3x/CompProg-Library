// 知彼知己，百战不殆
#include <bits/stdc++.h>
#include <ext/pb_ds/assoc_container.hpp>
#include <ext/pb_ds/tree_policy.hpp>
using namespace std;
using namespace __gnu_pbds;

#define fi    first
#define se    second
#define pb    push_back
using uint = uint32_t;
using lng = int64_t;    using ulng = uint64_t;
using lll = __int128_t; using ulll = __uint128_t;
template<typename T>
using indexed_set = tree<T, null_type, std::less<T>, rb_tree_tag, tree_order_statistics_node_update>;
template<typename K, typename V>
using indexed_map = tree<K, V, std::less<K>, rb_tree_tag, tree_order_statistics_node_update>;

constexpr int INF32 = 0x3f3f3f3f;
constexpr lng INF64 = 0x3f3f3f3f3f3f3f3f;

template<typename T>
constexpr inline bool chmax(T &a, const T &b) { return a < b ? a = b, 1 : 0; }
template<typename T>
constexpr inline bool chmin(T &a, const T &b) { return a > b ? a = b, 1 : 0; }

template<typename T> requires (std::is_same_v<T, lll> || std::is_same_v<T, ulll>)
ostream &operator<<(ostream &os, T x) {
    string s; ulll u = x < 0 ? -ulll(x) : ulll(x);
    do { s += char('0' + int(u % 10)); u /= 10; } while (u);
    if (x < 0) { s += '-'; }
    return os << string(s.rbegin(), s.rend());}

#ifdef LOCAL
#include <unistd.h>
namespace Debug {
    struct Text { string s; int d = 0; lng n = -1; };
    template<typename T> struct Open : T { static const typename T::container_type &get(const T &x) { return x.*&Open::c; } };
    template<typename T> concept Map = requires(const T &x) { x.begin()->second; } && !std::is_same_v<typename T::mapped_type, null_type>;
    struct Rival { template<typename T> Rival(const T&); };
    void debugString(Rival) = delete;
    template<typename T, typename ...O> requires std::is_enum_v<std::remove_cvref_t<T>> void debugString(T&&, O&&...) = delete;
    inline string more(lng k) { return "... " + std::to_string(k) + " more ..."; }
    inline size_t columns(string_view s) { return size_t(std::count_if(s.begin(), s.end(), [](char c) { return (c & 0xC0) != 0x80; })); }
    inline string cut(const string &s) {
        auto start = [&](size_t i) { for (int k = 0; k < 3 && (s[i] & 0xC0) == 0x80; ++k) { ++i; } return i; };
        if (s.size() <= 1000) { return s; }
        size_t l = start(30), r = start(s.size() - 30);
        return s.substr(0, l) + more(lng(r - l)) + s.substr(r);}
    inline string quoted(const string &s, char q) {
        string res(1, q), esc = "0      abtnvfr";
        for (char c : cut(s)) {
            size_t k = uint8_t(c);
            res += k < 14 && esc[k] != ' ' ? string{'\\', esc[k]} : k < 32 || k == 127 ? std::format("\\x{:02x}", k) : string(1, c);}
        return res + q;}
    inline string join(string res, const vector<string> &v, const string &sep, const string &close) {
        string in = sep.substr(min(sep.find_last_of("\n\v"), sep.size()));
        for (size_t i = 0; i < v.size(); ++i) {
            res += i ? sep : "";
            if (v[i].find_first_of("\n\v") == string::npos) { res += v[i]; continue; }
            size_t at = res.find_last_of("\n\v") + 1;
            string pad = string(1, at ? res[at - 1] : '\n') + string(columns(string_view(res).substr(at)), ' ');
            for (char c : v[i]) { res += c == '\n' ? pad : c != '\v' ? string(1, c) : in.empty() ? "\v" : in; }}
        return res + close;}
    inline bool tall(const vector<string> &v) { return std::ranges::any_of(v, [](auto &s) { return s.find_first_of("\n\v") != s.npos; }); }
    struct Printer {
        lng left = 1000; bool on = true, dry = true;
        bool sci = false; size_t frac = 0, all = 0;
        struct View {
            Printer &p;
            bool counting = false, named = false; vector<string> f = {}; Text last = {};
            vector<int> runs = {0}; size_t r = 0; int k = 0;
            friend void debugView(Rival, View&) = delete;
            template<typename T, typename ...O> requires std::is_enum_v<std::remove_cvref_t<T>> friend void debugView(T&&, O&&...) = delete;
            template<typename T> void add(const string &name, const T &x) {
                last = p.build(x); named = !name.empty();
                f.push_back(join(name + (named && !last.s.empty() ? ": " : ""), {last.s}, "", ""));}
            template<typename T> void operator()(const T &x) { (*this)("", x); }
            template<typename T> void operator()(const string &name, const T &x) {
                if (counting) { runs.push_back(0); } else { add(name, x); ++r; k = 0; }}
            template<typename T> void node(int, const string &label, const T &x) {
                if (counting) { ++runs.back(); }
                else if (p.left >= 0 || ++k <= 3 || k > runs[r] - 3) { add(label, x); p.left -= last.n <= 0; }
                else if (k == 4) { f.push_back(more(runs[r] - 6)); }}
        };
        string number(const string &s, const string &e = "") {
            if (!on) { return s; }
            if (!sci && !e.empty() && s.find('e') != s.npos) { sci = true; frac = all = 0; }
            string t = sci && !e.empty() ? e : s;
            size_t k = t.size() - min(t.find_first_of(".e"), t.size());
            if (!e.empty()) { chmax(frac, k); t.append(frac - k, ' '); }
            chmax(all, t.size()); return string(all - t.size(), ' ') + t;}
        string leaf(string s) {
            while (s.ends_with('\n')) { s.pop_back(); }
            string t = s.substr(s[0] == '-' || s[0] == '+');
            long double v = 0;
            bool ok = t == "INF" || (std::isdigit(uint8_t(t[0])) && std::from_chars(&t[0], &t[0] + t.size(), v).ptr == &t[0] + t.size());
            return ok ? number(cut(s), t.find_first_of(".e") == t.npos ? "" : cut(s)) : cut(s);}
        template<typename T> Text items(T &x) {
            vector<string> v; Text res{"", 0, lng(std::ranges::distance(x))};
            for (lng i = 0; auto &&y : x) {
                if (left < 0 && ++i > 3 && i <= res.n - 3) { if (i == 4) { v.push_back(more(res.n - 6)); } continue; }
                Text t;
                if constexpr (Map<T>) { string key = build(y.first).s + ": "; t = build(y.second); t.s = join(key, {t.s}, "", ""); }
                else { t = build(y); }
                left -= t.n <= 0; chmax(res.d, t.d); if (!dry) { v.push_back(t.s); }}
            return {join("{", v, res.d < 1 || res.n < 2 ? ", " : res.d > 1 ? ",\f\n " : ",\n ", "}"), res.d + 1, res.n};}
        template<std::ranges::forward_range T> Text sequence(T &x) {
            on = dry = true; sci = false; frac = all = 0;
            Text t = items(x);
            dry = false; on = t.d > 1;
            for (int k = 0; on && k < 3; ++k) { t = items(x); }
            return std::exchange(on, false) ? t : items(x);}
        template<typename ...T> Text members(const string &open, const T &...x) { return {join(open, {build(x).s...}, ", ", ")")}; }
        template<size_t ...I> Text tied(const auto &x, std::index_sequence<I...>) { using std::get; return members("(", get<I>(x)...); }
        template<size_t N> Text build(const bitset<N> &x) { return {cut(x.to_string()), 1}; }
        template<typename T> Text build(const std::complex<T> &x) { return members("(", x.real(), x.imag()); }
        template<typename T> Text build(const std::optional<T> &x) { return x ? members("optional(", *x) : Text{"nullopt"}; }
        template<typename ...T> Text build(const std::variant<T...> &x) {
            if (x.valueless_by_exception()) { return {"variant(valueless)"}; }
            return std::visit([&](const auto &y) { return members("variant[" + std::to_string(x.index()) + "](", y); }, x);}
        template<typename T> Text build(const T &x) {
            if constexpr (!std::is_array_v<T> && requires(View &out) { debugView(x, out); }) {
                View out{*this, true};
                debugView(x, out); out.counting = false; debugView(x, out);
                if (out.last.n >= 0) { out.last.s.front() = '['; out.last.s.back() = ']'; }
                if (out.f.size() == 1 && !out.named) { return out.last; }
                string s = tall(out.f) ? "" : join("[", out.f, ", ", "]");
                return {!s.empty() && columns(s) <= 120 ? s : join("[\v  ", out.f, ",\v  ", "]")};}
            else if constexpr (!std::is_array_v<T> && requires(void f(string)) { f(debugString(x)); }) { return {leaf(debugString(x))}; }
            else if constexpr (std::is_same_v<T, bool> || requires(T y, bool z) { y.flip(); z = x; }) { return {number(x ? "true" : "false")}; }
            else if constexpr (std::is_same_v<T, char>) { return {quoted(string(1, x), '\'')}; }
            else if constexpr (std::is_arithmetic_v<T>) {
                constexpr bool F = std::is_floating_point_v<T>, INT = std::is_signed_v<T> && (sizeof(T) == 4 || sizeof(T) == 8);
                constexpr T INF = F ? std::numeric_limits<T>::infinity() : sizeof(T) == 4 ? T(INF32) : T(INF64);
                char buf[64]; string s(buf, std::to_chars(buf, buf + 64, +x).ptr), e;
                if constexpr (F) { e.assign(buf, std::to_chars(buf, buf + 64, x, std::chars_format::scientific).ptr); }
                if (x != x) { s = e = "nan"; }
                if ((F || INT) && (x >= INF || x <= -INF)) { s = x < 0 ? "-INF" : "INF"; e = F ? s : ""; }
                return {number(s, e)};}
            else if constexpr (std::is_null_pointer_v<T>) { return {"nullptr"}; }
            else if constexpr (std::is_convertible_v<const T &, string_view>) {
                if constexpr (std::is_pointer_v<T>) { if (!x) { return {"nullptr"}; } }
                return {quoted(string(string_view(x)), '"'), 1};}
            else if constexpr (requires(T y) { y.pop(); y.swap(y); typename T::container_type; }) { return build(Open<T>::get(x)); }
            else if constexpr (requires { x.begin(); typename T::hasher; } || requires { x.begin(); typename T::hash_fn; }) {
                if constexpr (Map<T>) { return build(multimap<typename T::key_type, typename T::mapped_type, std::less<>>(x.begin(), x.end())); }
                else { return build(multiset<typename T::key_type, std::less<>>(x.begin(), x.end())); }}
            else if constexpr (std::ranges::range<const T>) { return on || std::ranges::distance(x) < 2 ? items(x) : sequence(x); }
            else if constexpr (std::ranges::range<T>) { T y = x; return on || std::ranges::distance(y) < 2 ? items(y) : sequence(y); }
            else if constexpr (requires { std::tuple_size<T>::value; }) { return tied(x, std::make_index_sequence<std::tuple_size_v<T>>{}); }
            else if constexpr (requires (ostream &os) { os << x; }) {
                std::ostringstream os; os << x; string s = os.str();
                if constexpr (std::is_enum_v<T> && std::is_convertible_v<T, int>) {
                    if (s == string{char(x)} || s == std::to_string(+x)) { return build(+x); }}
                return {leaf(s)};}
            else if constexpr (requires { x.val(); }) { return build(x.val()); }
            else if constexpr (std::is_enum_v<T>) { return build(+std::underlying_type_t<T>(x)); }
            else if constexpr (!std::is_aggregate_v<T>) { static_assert(sizeof(T) == 0, "Debug: provide operator<< or debugView(x, out)"); }
            else if constexpr (std::is_empty_v<T> && !requires { T{{}}; }) { return {std::is_same_v<T, std::monostate> ? "monostate" : "{}"}; }
            else if constexpr (requires { T{{}, {}, {}, {}, {}, {}, {}, {}}; }) {
                auto &[a, b, c, d, e, f, g, h] = x; return members("(", a, b, c, d, e, f, g, h);}
            else if constexpr (requires { T{{}, {}, {}, {}, {}, {}, {}}; }) {
                auto &[a, b, c, d, e, f, g] = x; return members("(", a, b, c, d, e, f, g);}
            else if constexpr (requires { T{{}, {}, {}, {}, {}, {}}; }) { auto &[a, b, c, d, e, f] = x; return members("(", a, b, c, d, e, f); }
            else if constexpr (requires { T{{}, {}, {}, {}, {}}; }) { auto &[a, b, c, d, e] = x; return members("(", a, b, c, d, e); }
            else if constexpr (requires { T{{}, {}, {}, {}}; }) { auto &[a, b, c, d] = x; return members("(", a, b, c, d); }
            else if constexpr (requires { T{{}, {}, {}}; }) { auto &[a, b, c] = x; return members("(", a, b, c); }
            else if constexpr (requires { T{{}, {}}; }) { auto &[a, b] = x; return members("(", a, b); }
            else { auto &[a] = x; return members("(", a); }}
    };
    template<typename T> string to_string(const T &x) {
        Printer dry; dry.build(x);
        string s = Printer{.left = dry.left < 0 ? -1 : INF64, .on = false, .dry = false}.build(x).s;
        for (char &c : s) { if (c == '\v' || c == '\f') { c = '\n'; } }
        return s;}
    inline vector<string> split(const string &names) {
        vector<string> v(1); int d = 0; char q = 0, first = 0, last = 0;
        for (char c : names) {
            if (!q && !std::isalnum(uint8_t(last)) && last != '\'') { first = c; }
            if (q ? c == q && last != '\\' : c == '"' || (c == '\'' && !std::isdigit(uint8_t(first)))) { q = q ? 0 : c; }
            if (!q) { d += (c == '(' || c == '[' || c == '{') - (c == ')' || c == ']' || c == '}'); }
            if (c == ',' && !q && !d) { v.push_back(""); } else { v.back() += c; }
            last = last == '\\' ? 0 : c;}
        for (string &s : v) { s.erase(0, s.starts_with(' ')); if (s.ends_with(' ')) { s.pop_back(); } }
        return v;}
    inline int dep = 0;
    inline string indent() { return string(size_t(2 * std::clamp(dep, 0, 64)), ' '); }
    struct Calls : map<int, lng> {
        ~Calls() { for (auto [line, k] : *this) { if (k > 1000) { cerr << "[L" << line << "]: " << k - 1000 << " prints suppressed\n"; } } }
    };
    inline Calls calls;
    template<typename ...Args> void print(int line, const string &names, const Args &...args) {
        static const bool COLOR = isatty(2) && string(std::getenv("NO_COLOR") ?: "").empty() && string(std::getenv("TERM") ?: "") != "dumb";
        if (++calls[line] > 1001) { return; }
        cout.flush();
        string title = indent() + (COLOR ? "\033[1;31m[L" : "[L") + std::to_string(line) + "] [" + names + (COLOR ? "]:\033[0m" : "]:");
        if (calls[line] > 1000) { cerr << title + " printed 1000 times, the rest is suppressed\n"; return; }
        vector<string> v{Debug::to_string(args)...}, w = split(names);
        string sep = v.empty() ? "" : tall(v) ? '\n' + indent() : " ";
        bool named = tall(v) && v.size() > 1 && v.size() == w.size() && std::ranges::none_of(w, [](auto &s) { return s.ends_with("..."); });
        for (size_t i = 0; named && i < v.size(); ++i) { if (w[i] != v[i]) { v[i] = w[i] + (tall({v[i]}) ? ":\n" : ": ") + v[i]; } }
        cerr << join(title + sep, v, sep, "\n");}
    template<typename T> T value(int line, const string &names, T &&x) { Debug::print(line, names, x); return std::forward<T>(x); }
    struct Tracer {
        string v;
        Tracer(const string &x) : v(x) { cout.flush(); cerr << indent() + ">> " + v + '\n'; ++dep; }
        ~Tracer() { --dep; cout.flush(); cerr << indent() + "<< " + v + '\n'; }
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

void solve(int t) {
    // trace(to_string(t));

    return;
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int t = 1;
    cin >> t;
    for (int i = 1; i <= t; i++) {
        solve(i);
    }

    return 0;
}
