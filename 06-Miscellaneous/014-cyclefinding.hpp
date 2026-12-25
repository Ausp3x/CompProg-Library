#pragma once
#include "../01-Core/01-template.hpp"

// T: NA; M: O(1)
// N: found = false when the budget ran out: entry = start, tail = length = 0
template<typename T>
struct CycleResult {
    bool found;
    T entry;
    // tail = the steps from start to entry; length = the least period; evaluations = the calls of next
    ulng tail, length, evaluations;

    friend ostream &operator<<(ostream &os, const CycleResult &r) {
        return os << r.found << ' ' << r.entry << ' ' << r.tail << ' ' << r.length << ' ' << r.evaluations;}
    template<typename Out> friend void debugView(const CycleResult &r, Out &out) {
        out("found", r.found); out("entry", r.entry); out("tail", r.tail); out("length", r.length);
        out("evaluations", r.evaluations);}
};

// T: O(min(mu + lambda, budget + 1)); M: O(1)
// D: equal an equivalence kept by next, mu = tail, lambda = length; R: entry = the first state on the cycle from start
template<typename T, typename F, typename Equal = std::equal_to<T>>
CycleResult<T> floydCycle(T start, F &&next, ulng budget, Equal equal = {}) {
    T slow = start, fast = start;
    ulng used = 0, tail = 0, length = 1;
    auto step = [&](T &x) -> bool {
        if (used == budget) { return false; }
        x = std::invoke(next, std::as_const(x)); ++used; return true;};
    auto failed = [&]() -> CycleResult<T> { return {false, start, 0, 0, used}; };
    do { if (!step(slow) || !step(fast) || !step(fast)) { return failed(); } }
    while (!std::invoke(equal, std::as_const(slow), std::as_const(fast)));
    slow = start;
    while (!std::invoke(equal, std::as_const(slow), std::as_const(fast))) {
        if (!step(slow) || !step(fast)) { return failed(); }
        ++tail;}
    if (!step(fast)) { return failed(); }
    while (!std::invoke(equal, std::as_const(slow), std::as_const(fast))) {
        if (!step(fast)) { return failed(); }
        ++length;}
    return {true, std::move(slow), tail, length, used};}

// T: as floydCycle; M: O(1)
// D: equal an equivalence kept by next; R: entry = the first state on the cycle from start
template<typename T, typename F, typename Equal = std::equal_to<T>>
CycleResult<T> brentCycle(T start, F &&next, ulng budget, Equal equal = {}) {
    T slow = start, fast = start;
    ulng used = 0, power = 1, length = 1, tail = 0;
    auto step = [&](T &x) -> bool {
        if (used == budget) { return false; }
        x = std::invoke(next, std::as_const(x)); ++used; return true;};
    auto failed = [&]() -> CycleResult<T> { return {false, start, 0, 0, used}; };
    if (!step(fast)) { return failed(); }
    while (!std::invoke(equal, std::as_const(slow), std::as_const(fast))) {
        if (power == length) {
            slow = fast; length = 0;
            power *= 2;}
        if (!step(fast)) { return failed(); }
        ++length;}
    slow = fast = start;
    for (ulng i = 0; i < length; ++i) { if (!step(fast)) { return failed(); } }
    while (!std::invoke(equal, std::as_const(slow), std::as_const(fast))) {
        if (!step(slow) || !step(fast)) { return failed(); }
        ++tail;}
    return {true, std::move(slow), tail, length, used};}

// T: O(min(k, mu + lambda)); M: O(1)
// D: equal an equivalence kept by next, mu = tail, lambda = length; R: next^k(start) up to equal
template<typename T, typename F, typename Equal = std::equal_to<T>>
T orbitTerm(T start, F &&next, ulng k, Equal equal = {}) {
    auto res = brentCycle(start, next, k, std::move(equal));
    if (res.found) { k = res.tail + (k - res.tail) % res.length; }
    for (; k; --k) { start = std::invoke(next, std::as_const(start)); }
    return start;}
