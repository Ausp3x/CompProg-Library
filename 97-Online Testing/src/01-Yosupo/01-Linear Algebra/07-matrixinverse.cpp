// PROBLEM: https://judge.yosupo.jp/problem/inverse_matrix
// Status: accepted online (#424056, cpp, 2026-12-14 UTC, 57 ms; the expanded bundle of commit 06881d6, SHA-256 31a01f3963b60547); migrated source.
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
    Matrix<mint> B = inv(A);

    if (B.n == 0) {
        cout << -1 << '\n';
        return 0;
    }

    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++)
            cout << B[i][j] << ' ';
        cout << '\n';
    }

    return 0;
}