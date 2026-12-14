// PROBLEM: https://judge.yosupo.jp/problem/matrix_rank
// Status: accepted online (#424054, cpp, 2026-12-14 UTC, 21 ms; the expanded bundle of commit 06881d6, SHA-256 eed3f9bc07eaece0); migrated source.
#include "../../../../01-Core/05-modint.hpp"
#include "../../../../01-Core/10-matrix.hpp"

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL); 

    int n, m;
    cin >> n >> m;
    vector a(n, vector<mint>(m));
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < m; j++) 
            cin >> a[i][j];
    }

    Matrix<mint> A(a);
    cout << rnk(A) << '\n';
    
    return 0;
}