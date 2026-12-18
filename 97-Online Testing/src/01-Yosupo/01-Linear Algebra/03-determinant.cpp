// PROBLEM: https://judge.yosupo.jp/problem/matrix_det
// Status: accepted online (#424052, cpp, 2026-12-14 UTC, 23 ms; the expanded bundle of commit 06881d6, SHA-256 585dfe8afe7dcfc4); migrated source.
#include "../../../../01-Core/07-modint.hpp"
#include "../../../../01-Core/13-matrix.hpp"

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
    cout << det(A) << '\n';
    
    return 0;
}