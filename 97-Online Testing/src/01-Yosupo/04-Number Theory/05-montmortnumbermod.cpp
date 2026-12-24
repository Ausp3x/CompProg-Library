// PROBLEM: https://judge.yosupo.jp/problem/montmort_number_mod
// Status: locally compiled/run.
// Exercises: DynModInt on its own: setMod, then ++, *= and -- in one dependent chain a(i) = i * a(i - 1) + (-1)^i; FastInput<0>, FastOutput.
#include "../../../../01-Core/07-modint.hpp"
#include "../../../../01-Core/23-fastio.hpp"

int main() {
    FastInput<0> in; FastOutput<> out;
    using M = DynModInt<>;
    int n; uint m; in.read(n, m);
    M::setMod(m);
    M a = 1, k = 0;
    for (int i = 1; i <= n; i++) {
        a *= ++k;
        if (i & 1) { --a; } else { ++a; }
        out.writeInt(a.val(), i < n ? ' ' : '\n');}
    return 0;}
