// PROBLEM: https://judge.yosupo.jp/problem/binomial_coefficient_prime_mod
// Status: locally compiled/run.
// Exercises: DynModInt on its own: setMod with the prime hint, factorial tables by *=, one inv, two products per query; FastInput<0>, FastOutput.
#include "../../../../01-Core/07-modint.hpp"
#include "../../../../01-Core/23-fastio.hpp"

int main() {
    FastInput<0> in; FastOutput<> out;
    using M = DynModInt<>;
    int t; uint m; in.read(t, m);
    M::setMod(m, 1);
    vector<int> n(t), k(t);
    int top = 0;
    for (int i = 0; i < t; i++) { in.read(n[i], k[i]); top = max(top, n[i]); }
    vector<M> fact(top + 1), ifact(top + 1);
    fact[0] = 1;
    for (int i = 1; i <= top; i++) { fact[i] = fact[i - 1] * M::raw(i); }
    ifact[top] = inv(fact[top]);
    for (int i = top; i > 0; i--) { ifact[i - 1] = ifact[i] * M::raw(i); }
    for (int i = 0; i < t; i++) { out.writeInt(k[i] > n[i] ? 0U : (fact[n[i]] * ifact[k[i]] * ifact[n[i] - k[i]]).val(), '\n'); }
    return 0;}
