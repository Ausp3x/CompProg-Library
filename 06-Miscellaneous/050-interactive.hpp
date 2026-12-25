#pragma once
#include "../01-Core/01-template.hpp"

// T: O(L) per call; M: O(1)
// D: L = the characters written and read, in and out outlive the object
struct Interactive {
    istream &in;
    ostream &out;
    lng budget, used = 0;
    // error = the signed integer reply that ends the program, any reply is valid without one
    std::optional<lng> error = -1;

    explicit Interactive(lng budget = LLONG_MAX, istream &in = cin, ostream &out = cout)
        : in(in), out(out), budget(budget) {}
    void reset(lng b) { budget = b; used = 0; }

    lng remaining() const { return budget - used; }

    // E: the tokens of a on one line, ranges expanded, not flushed
    template<typename... A>
    void writeLine(const A &...a) {
        [[maybe_unused]] bool first = true;
        (put(a, first), ...);
        out << '\n';}
    // D: used < budget; R: the reply to the line of a, counted in used
    template<typename R = lng, typename... A>
    R ask(const A &...a) {
        assert(used < budget);
        ++used; writeLine(a...);
        return readReply<R>();}
    // E: the line of a, flushed, not counted
    template<typename... A>
    void answer(const A &...a) {
        writeLine(a...);
        out.flush();}

    // D: error unset for an unsigned T above one byte; R: the next token, out flushed first; N: judgeErrorExit()
    template<typename T = lng>
    T readReply() {
        if constexpr (std::is_integral_v<T> && sizeof(T) > 1 && std::is_unsigned_v<T>) { assert(!error); }
        out.flush();
        T x{};
        if (!(in >> x)) { judgeErrorExit(); }
        if constexpr (std::is_integral_v<T> && sizeof(T) > 1 && std::is_signed_v<T>) {
            if (error && x == *error) { judgeErrorExit(); }}
        return x;}
    // R: the next line that is not blank, without its leading spaces, out flushed first; N: judgeErrorExit()
    string readLine() {
        out.flush();
        string s;
        if (!std::getline(in >> std::ws, s)) { judgeErrorExit(); }
        if (s.back() == '\r') { s.pop_back(); }
        return s;}
    // E: out flushed, the program ends with status 0
    [[noreturn]] void judgeErrorExit() {
        out.flush();
        std::exit(0);}

    friend ostream &operator<<(ostream &os, const Interactive &io) {
        os << io.budget << ' ' << io.used;
        if (io.error) { os << ' ' << *io.error; }
        return os;}
    template<typename Out> friend void debugView(const Interactive &io, Out &out) {
        out("budget", io.budget); out("used", io.used);
        if (io.error) { out("error", *io.error); }}

protected:
    // E: the tokens of x to out, apart by one space
    template<typename T>
    void put(const T &x, bool &first) {
        if constexpr (std::ranges::range<T> && !std::is_convertible_v<const T &, string_view>) {
            for (const auto &e : x) { put(e, first); }}
        else {
            if (!first) { out << ' '; }
            out << x; first = false;}}
};
