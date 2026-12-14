// PROBLEM: https://judge.yosupo.jp/problem/characteristic_polynomial
// Status: accepted online (#424058, cpp, 2026-12-14 UTC, 156 ms; the expanded bundle of commit 06881d6, SHA-256 ca079ca7639b212e); migrated source.
#include "../../../../01-Core/05-modint.hpp"
#include "../../../../01-Core/10-matrix.hpp"

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL); 

    int n;
    cin >> n;
    vector a(n, vector<mint>(n));
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) 
            cin >> a[i][j];
    }

    Matrix<mint> A(a);
    vector<mint> res = charPoly(A);

    for (auto x : res)
        cout << x << ' ';
    cout << '\n';

    return 0;
}