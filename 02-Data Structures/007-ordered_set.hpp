#pragma once

#include "../01-Core/01-template.hpp"
#include "002-fenwick.hpp"

// S: O(n * log(n + 1)); U: O(n * log(n + 1)); Q: O(log(n + 1)); M: O(n)
template<typename T, typename C = std::less<T>>
struct SortedVector {
    using Iterator = typename vector<T>::const_iterator;
    vector<T> v;
    C cmp;

    // --- CONSTRUCTION ---

    explicit SortedVector(vector<T> a = {}, C cmp = C()) : cmp(std::move(cmp)) { rebuild(std::move(a)); }

    void rebuild(vector<T> a) {
        assert(a.size() <= INT_MAX);
        sort(a.begin(), a.end(), cmp); v = std::move(a);}

    // --- ACCESS ---

    int size() const { return int(v.size()); }
    bool empty() const { return v.empty(); }
    Iterator begin() const { return v.begin(); }
    Iterator end() const { return v.end(); }

    // --- QUERIES ---

    int rank(const T &x) const { return int(lower_bound(v.begin(), v.end(), x, cmp) - v.begin()); }
    int upperRank(const T &x) const { return int(upper_bound(v.begin(), v.end(), x, cmp) - v.begin()); }
    int count(const T &x) const { return upperRank(x) - rank(x); }
    // N: -1 when no key is equivalent to x
    int index(const T &x) const { int i = rank(x); return i < size() && !cmp(x, v[i]) ? i : -1; }
    // N: end() for k outside [0, size())
    Iterator findByOrder(int k) const { return 0 <= k && k < size() ? v.begin() + k : v.end(); }
    bool minGeq(const T &x, T &res) const { return pick(rank(x), res); }
    bool minGt(const T &x, T &res) const { return pick(upperRank(x), res); }
    bool maxLeq(const T &x, T &res) const { return pick(upperRank(x) - 1, res); }
    bool maxLt(const T &x, T &res) const { return pick(rank(x) - 1, res); }

    // --- OPERATORS ---

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const SortedVector &a) {
        for (int i = 0; i < a.size(); ++i) { os << (i ? " " : "") << a.v[i]; }
        return os;}
    template<typename Out> friend void debugView(const SortedVector &a, Out &out) { out(a.v); }

protected:
    bool pick(int k, T &res) const {
        if (k < 0 || k >= size()) { return false; }
        res = v[k]; return true;}
};

// S: O(n * log(n + 1)); U: O(n * log(n + 1)); Q: O(log(n + 1)) per key; M: O(n)
template<typename T, typename C = std::less<T>>
struct CoordinateCompression : SortedVector<T, C> {
    explicit CoordinateCompression(vector<T> a = {}, C cmp = C()) : SortedVector<T, C>({}, std::move(cmp)) { rebuild(std::move(a)); }

    void rebuild(vector<T> a) {
        SortedVector<T, C>::rebuild(std::move(a));
        auto &v = this->v;
        auto same = [this](const T &x, const T &y) { return !this->cmp(x, y) && !this->cmp(y, x); };
        v.erase(unique(v.begin(), v.end(), same), v.end());}

    typename vector<T>::const_reference decode(int i) const { assert(0 <= i && i < this->size()); return this->v[i]; }
    // R: the rank of each key of a; N: -1 for a key not stored
    vector<int> encode(const vector<T> &a) const {
        vector<int> res; res.reserve(a.size());
        for (const T &x : a) { res.push_back(this->index(x)); }
        return res;}
    // R: the insertion rank of each key of a
    vector<int> ranks(const vector<T> &a) const {
        vector<int> res; res.reserve(a.size());
        for (const T &x : a) { res.push_back(this->rank(x)); }
        return res;}
    // D: !cmp(r, l); R: the ranks [a, b) of the stored keys between l and r, each end closed or open as asked
    pair<int, int> pointRange(const T &l, const T &r, bool left_closed = true, bool right_closed = false) const {
        assert(!this->cmp(r, l));
        int a = left_closed ? this->rank(l) : this->upperRank(l);
        int b = right_closed ? this->upperRank(r) : this->rank(r);
        return {a, max(a, b)};}
};

// S: O(1); U: O(log(n + 1)); Q: O(log(n + 1)); M: O(n)
// D: C a strict order, never less_equal
template<typename T, typename C = std::less<T>>
using OrderedSet = __gnu_pbds::tree<T, __gnu_pbds::null_type, C, __gnu_pbds::rb_tree_tag,
                                    __gnu_pbds::tree_order_statistics_node_update>;

template<typename K, typename V, typename C = std::less<K>>
using OrderedMap = __gnu_pbds::tree<K, V, C, __gnu_pbds::rb_tree_tag, __gnu_pbds::tree_order_statistics_node_update>;

// S: O(1); U: O(log(n + 1)); Q: O(log(n + 1)); M: O(n)
// D: n <= INT_MAX, at most LLONG_MAX - 1 insertions over the lifetime
template<typename T, typename C = std::less<T>>
struct OrderedMultiSet {
    using Key = pair<T, lng>;
    struct Compare {
        C cmp;
        bool operator()(const Key &a, const Key &b) const {
            if (cmp(a.first, b.first)) { return true; }
            if (cmp(b.first, a.first)) { return false; }
            return a.second < b.second;}
    };
    using Tree = OrderedSet<Key, Compare>;
    using Iterator = typename Tree::const_iterator;
    Tree tree;
    lng next_id = 1;

    // --- CONSTRUCTION ---

    explicit OrderedMultiSet(C cmp = C()) : tree(Compare{std::move(cmp)}) {}
    explicit OrderedMultiSet(const vector<T> &a, C cmp = C()) : OrderedMultiSet(std::move(cmp)) { rebuild(a); }

    // T: O(n + k * log(k + 1)); M: O(k)
    // D: k = a.size()
    void rebuild(const vector<T> &a) {
        assert(a.size() <= INT_MAX && a.size() <= size_t(LLONG_MAX - next_id));
        clear(); for (const T &x : a) { insert(x); }}

    // --- ACCESS ---

    int size() const { return int(tree.size()); }
    bool empty() const { return tree.empty(); }
    Iterator begin() const { return tree.begin(); }
    Iterator end() const { return tree.end(); }

    // --- MUTATION ---

    // R: the token whose erase removes exactly this element
    Key insert(T x) {
        assert(tree.size() < INT_MAX && next_id < LLONG_MAX);
        Key key(std::move(x), next_id++); tree.insert(key); return key;}
    bool erase(const Key &key) { return tree.erase(key); }
    bool eraseOne(const T &x) {
        auto it = lowerBound(x);
        if (it == end() || tree.get_cmp_fn().cmp(x, it->first)) { return false; }
        tree.erase(it); return true;}
    // T: O(n * log(n + 1)); M: O(1)
    // E: other = the elements of keys > x, moved out of this set
    void split(const T &x, OrderedMultiSet &other) {
        assert(&other != this);
        tree.split(Key(x, LLONG_MAX), other.tree);
        other.next_id = max(other.next_id, next_id);}
    void join(OrderedMultiSet &other) {
        assert(&other != this);
        [[maybe_unused]] const C &cmp = tree.get_cmp_fn().cmp;
        assert(empty() || other.empty() || cmp(std::prev(end())->first, other.begin()->first)
               || cmp(std::prev(other.end())->first, begin()->first));
        tree.join(other.tree);
        next_id = max(next_id, other.next_id);}
    // T: O(n); M: O(1)
    void clear() { tree.clear(); }

    // --- QUERIES ---

    int rank(const T &x) const { return int(tree.order_of_key(Key(x, 0))); }
    int upperRank(const T &x) const { return int(tree.order_of_key(Key(x, LLONG_MAX))); }
    int count(const T &x) const { return upperRank(x) - rank(x); }
    // N: end() for k outside [0, size())
    Iterator findByOrder(int k) const { return k < 0 ? end() : tree.find_by_order(k); }
    Iterator lowerBound(const T &x) const { return tree.lower_bound(Key(x, 0)); }
    Iterator upperBound(const T &x) const { return tree.lower_bound(Key(x, LLONG_MAX)); }
    // N: end() when no element is <= x
    Iterator prev(const T &x) const { auto it = upperBound(x); return it == begin() ? end() : std::prev(it); }

    // --- OPERATORS ---

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const OrderedMultiSet &a) {
        int i = 0;
        for (const Key &k : a.tree) { os << (i++ ? " " : "") << k.first; }
        return os;}
    template<typename Out> friend void debugView(const OrderedMultiSet &a, Out &out) {
        vector<T> res;
        for (const Key &k : a.tree) { res.push_back(k.first); }
        out(res);}
};

// S: O(u * log(u + 1)); U: O(log(m + 1)); Q: O(log(m + 1)); M: O(u)
// D: u = universe.size(), m = the number of distinct keys in it
template<typename T, typename C = std::less<T>>
struct OrderedMultiSetOffline {
    CoordinateCompression<T, C> keys;
    Fenwick<int> cnt;
    int n = 0;

    explicit OrderedMultiSetOffline(vector<T> universe = {}, C cmp = C()) : keys(std::move(universe), std::move(cmp)), cnt(keys.size()) {}

    int size() const { return n; }
    bool empty() const { return n == 0; }

    // D: x equivalent to a key of the universe
    void insert(const T &x) {
        int i = keys.index(x);
        assert(i >= 0 && n < INT_MAX);
        cnt.add(i, 1); ++n;}
    bool eraseOne(const T &x) {
        int i = keys.index(x);
        if (i < 0 || cnt.get(i) == 0) { return false; }
        cnt.add(i, -1); --n; return true;}
    // T: O(m); M: O(m)
    void clear() { cnt = Fenwick<int>(keys.size()); n = 0; }

    int rank(const T &x) const { return cnt.prefixSum(keys.rank(x)); }
    int upperRank(const T &x) const { return cnt.prefixSum(keys.upperRank(x)); }
    int count(const T &x) const { int i = keys.index(x); return i < 0 ? 0 : cnt.get(i); }
    // D: 0 <= k < size()
    typename vector<T>::const_reference findByOrder(int k) const { assert(0 <= k && k < n); return keys.decode(cnt.upperBound(k)); }
    // R: res = the least element >= x; N: false when there is none, res unchanged
    bool lowerBound(const T &x, T &res) const { return pick(rank(x), res); }
    // R: res = the least element > x; N: false when there is none, res unchanged
    bool upperBound(const T &x, T &res) const { return pick(upperRank(x), res); }
    // R: res = the greatest element <= x; N: false when there is none, res unchanged
    bool prev(const T &x, T &res) const { return pick(upperRank(x) - 1, res); }

    // T: O(n * log(m + 1)); M: O(1)
    friend ostream &operator<<(ostream &os, const OrderedMultiSetOffline &a) {
        for (int k = 0; k < a.n; ++k) { os << (k ? " " : "") << a.findByOrder(k); }
        return os;}
    template<typename Out> friend void debugView(const OrderedMultiSetOffline &a, Out &out) {
        vector<T> res;
        for (int k = 0; k < a.n; ++k) { res.push_back(a.findByOrder(k)); }
        out(res);}

protected:
    bool pick(int k, T &res) const {
        if (k < 0 || k >= n) { return false; }
        res = findByOrder(k); return true;}
};

// S: O(1); U: O(log(n + 1)); Q: O(1); M: O(n)
// D: T totally ordered with -, every difference of two keys fitting T
template<typename T>
struct ConsecutivePairs {
    set<T> keys;
    multiset<T> gaps;

    bool insert(T x) {
        auto [it, fresh] = keys.insert(x);
        if (!fresh) { return false; }
        auto nx = next(it);
        bool left = it != keys.begin(), right = nx != keys.end();
        if (left && right) { gaps.erase(gaps.find(*nx - *prev(it))); }
        if (left) { gaps.insert(x - *prev(it)); }
        if (right) { gaps.insert(*nx - x); }
        return true;}
    bool erase(T x) {
        auto it = keys.find(x);
        if (it == keys.end()) { return false; }
        auto nx = next(it);
        bool left = it != keys.begin(), right = nx != keys.end();
        if (left) { gaps.erase(gaps.find(x - *prev(it))); }
        if (right) { gaps.erase(gaps.find(*nx - x)); }
        if (left && right) { gaps.insert(*nx - *prev(it)); }
        keys.erase(it); return true;}
    bool toggle(T x) {
        if (insert(x)) { return true; }
        erase(x); return false;}

    // R: res = the least difference of adjacent keys; N: false below two keys, res unchanged
    bool minGap(T &res) const {
        if (gaps.empty()) { return false; }
        res = *gaps.begin(); return true;}
    // R: res = the greatest difference of adjacent keys; N: false below two keys, res unchanged
    bool maxGap(T &res) const {
        if (gaps.empty()) { return false; }
        res = *gaps.rbegin(); return true;}

    // T: O(n); M: O(1)
    friend ostream &operator<<(ostream &os, const ConsecutivePairs &a) {
        int i = 0;
        for (const T &x : a.keys) { os << (i++ ? " " : "") << x; }
        return os;}
    template<typename Out> friend void debugView(const ConsecutivePairs &a, Out &out) { out("keys", a.keys); out("gaps", a.gaps); }
};
