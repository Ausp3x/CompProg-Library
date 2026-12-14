// PROBLEM: https://judge.yosupo.jp/problem/pow_of_matrix
// Status: accepted online (#424051, cpp, 2026-12-14 UTC, 229 ms; the expanded bundle of commit 06881d6, SHA-256 116b5c9f32d2875d); migrated source.
#include "../../../../01-Core/05-modint.hpp"
#include "../../../../01-Core/10-matrix.hpp"

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    int n; lng k;
    cin >> n >> k;
    vector a(n, vector<mint>(n));
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) 
            cin >> a[i][j];
    }

    Matrix<mint> A(a);
    Matrix<mint> C = pow(A, k);
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++)
            cout << C[i][j] << ' ';
        cout << '\n';
    }
    
    return 0;
}