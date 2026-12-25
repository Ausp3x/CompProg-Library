#pragma once

#include "../01-Core/01-template.hpp"

namespace aggregation_queue_detail {
    // E: writes the entries of a to os, apart by single spaces
    template<typename S>
    ostream &print(ostream &os, const vector<S> &a) {
        for (int i = 0; i < int(a.size()); ++i) { os << (i ? " " : "") << a[i]; }
        return os;}
} // namespace aggregation_queue_detail

// S: O(1); U: O(1) amortized; Q: O(1); M: O(n)
template<typename M>
struct SWAGQueue {
    using S = typename M::S;
    [[no_unique_address]] M m;
    // fr = the front stack, (x, the product of x and every newer front element); bk = the back values; acc = their product
    vector<pair<S, S>> fr;
    vector<S> bk;
    S acc;

    SWAGQueue(M mon = {}) : m(std::move(mon)), acc(m.e()) {}

    int size() const { return int(fr.size() + bk.size()); }
    bool empty() const { return fr.empty() && bk.empty(); }
    const S &front() const { assert(!empty()); return fr.empty() ? bk.front() : fr.back().first; }
    const S &back() const { assert(!empty()); return bk.empty() ? fr.front().first : bk.back(); }

    void push(const S &x) { acc = m.op(acc, x); bk.push_back(x); }
    void pop() {
        assert(!empty());
        if (fr.empty()) {
            for (int k = int(bk.size()) - 1; k >= 0; --k) { fr.emplace_back(bk[k], fr.empty() ? bk[k] : m.op(bk[k], fr.back().second)); }
            bk.clear(); acc = m.e();}
        if (!fr.empty()) { fr.pop_back(); }} // guard
    void clear() { fr.clear(); bk.clear(); acc = m.e(); }

    // R: the product from the oldest to the newest element, e() when empty
    S allProd() const { return fr.empty() ? acc : m.op(fr.back().second, acc); }

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const SWAGQueue &a) { return aggregation_queue_detail::print(os, a.elements()); }
    template<typename Out> friend void debugView(const SWAGQueue &a, Out &out) { out(a.elements()); }

protected:
    vector<S> elements() const {
        vector<S> res;
        for (int k = int(fr.size()) - 1; k >= 0; --k) { res.push_back(fr[k].first); }
        res.insert(res.end(), bk.begin(), bk.end());
        return res;}
};

// S: O(1); U: O(1) amortized; Q: O(1); M: O(n)
template<typename M>
struct SWAGDeque {
    using S = typename M::S;
    [[no_unique_address]] M m;
    // fr, bk = the front and back sides, the middle first, each (x, the product of x through the middle in queue order)
    vector<pair<S, S>> fr, bk;

    SWAGDeque(M mon = {}) : m(std::move(mon)) {}

    int size() const { return int(fr.size() + bk.size()); }
    bool empty() const { return fr.empty() && bk.empty(); }
    const S &front() const { assert(!empty()); return fr.empty() ? bk.front().first : fr.back().first; }
    const S &back() const { assert(!empty()); return bk.empty() ? fr.front().first : bk.back().first; }

    void pushFront(const S &x) { fr.emplace_back(x, m.op(x, frProd())); }
    void pushBack(const S &x) { bk.emplace_back(x, m.op(bkProd(), x)); }
    void popFront() {
        assert(!empty());
        if (fr.empty()) { rebalance(); }
        if (!fr.empty()) { fr.pop_back(); }} // guard
    void popBack() {
        assert(!empty());
        if (bk.empty()) { rebalance(); }
        if (!bk.empty()) { bk.pop_back(); }} // guard
    void clear() { fr.clear(); bk.clear(); }

    // R: the product from the front to the back, e() when empty
    S allProd() const { return m.op(frProd(), bkProd()); }

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const SWAGDeque &a) { return aggregation_queue_detail::print(os, a.elements()); }
    template<typename Out> friend void debugView(const SWAGDeque &a, Out &out) { out(a.elements()); }

protected:
    S frProd() const { return fr.empty() ? m.e() : fr.back().second; }
    S bkProd() const { return bk.empty() ? m.e() : bk.back().second; }
    vector<S> elements() const {
        vector<S> res;
        for (int k = int(fr.size()) - 1; k >= 0; --k) { res.push_back(fr[k].first); }
        for (auto &p : bk) { res.push_back(p.first); }
        return res;}
    void rebalance() {
        vector<S> a = elements();
        int h = (int(a.size()) + fr.empty()) / 2;
        fr.clear(); bk.clear();
        for (int k = h - 1; k >= 0; --k) { pushFront(a[k]); }
        for (int k = h; k < int(a.size()); ++k) { pushBack(a[k]); }}
};

// S: O(1); U: O(1); Q: O(1); M: O(n)
template<typename M>
struct SWAGStack {
    using S = typename M::S;
    [[no_unique_address]] M m;
    // st = (x, the product from the bottom to x), the bottom first
    vector<pair<S, S>> st;

    SWAGStack(M mon = {}) : m(std::move(mon)) {}

    int size() const { return int(st.size()); }
    bool empty() const { return st.empty(); }
    const S &top() const { assert(!empty()); return st.back().first; }

    void push(const S &x) { st.emplace_back(x, m.op(allProd(), x)); }
    void pop() { assert(!empty()); if (!st.empty()) { st.pop_back(); }} // guard
    void clear() { st.clear(); }

    // R: the product from the bottom to the top, e() when empty
    S allProd() const { return st.empty() ? m.e() : st.back().second; }

    // T: O(n); M: O(n)
    friend ostream &operator<<(ostream &os, const SWAGStack &a) { return aggregation_queue_detail::print(os, a.elements()); }
    template<typename Out> friend void debugView(const SWAGStack &a, Out &out) { out(a.elements()); }

protected:
    vector<S> elements() const {
        vector<S> res;
        for (auto &p : st) { res.push_back(p.first); }
        return res;}
};
