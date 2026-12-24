// PROBLEM: https://judge.yosupo.jp/problem/sqrt_mod
// Status: locally compiled/run.
// Exercises: DynModInt on its own: setMod with the prime hint and trySqrt, a new modulus per query; FastInput<0>, FastOutput.
#include "../../../../01-Core/07-modint.hpp"
#include "../../../../01-Core/23-fastio.hpp"

int main() {
    FastInput<0> in; FastOutput<> out;
    using M = DynModInt<>;
    int t; in.read(t);
    while (t--) {
        uint y, p; in.read(y, p);
        M::setMod(p, 1);
        M r;
        out.writeInt(trySqrt(M::raw(y), r) ? int(r.val()) : -1, '\n');}
    return 0;}
