// PROBLEM: https://judge.yosupo.jp/problem/sqrt_mod
// Status: locally compiled/run.
// Exercises: batchSqrt (07-modint.hpp) on the whole input, each query under its own prime; FastInput<0>, FastOutput.
#include "../../../../01-Core/07-modint.hpp"
#include "../../../../01-Core/23-fastio.hpp"

int main() {
    FastInput<0> in; FastOutput<> out;
    int t; in.read(t);
    vector<uint> y(t), p(t);
    for (int i = 0; i < t; i++) { in.read(y[i], p[i]); }
    for (uint r : batchSqrt(y, p)) { out.writeInt(int(r), '\n'); }
    return 0;}
