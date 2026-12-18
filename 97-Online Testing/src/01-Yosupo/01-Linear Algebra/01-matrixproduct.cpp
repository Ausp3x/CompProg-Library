// PROBLEM: https://judge.yosupo.jp/problem/matrix_product
// Status: accepted online (#424050, cpp, 2026-12-14 UTC, 171 ms; the expanded bundle of commit 06881d6, SHA-256 9622682fe77b62cf); migrated source.
#include "../../../../01-Core/07-modint.hpp"
#include "../../../../01-Core/13-matrix.hpp"

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    int n, m, k;
    cin >> n >> m >> k;
    vector a(n, vector<mint>(m));
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < m; j++) 
            cin >> a[i][j];
    }
    vector b(m, vector<mint>(k));
    for (int i = 0; i < m; i++) {
        for (int j = 0; j < k; j++) 
            cin >> b[i][j];
    }

    Matrix<mint> A(a), B(b);
    Matrix<mint> C = A * B;
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < k; j++)
            cout << C[i][j] << ' ';
        cout << '\n';
    }
    
    return 0;
}