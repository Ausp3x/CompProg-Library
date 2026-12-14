// PROBLEM: https://judge.yosupo.jp/problem/matrix_det_arbitrary_mod
// Status: accepted online (#424053, cpp, 2026-12-14 UTC, 129 ms; the expanded bundle of commit 06881d6, SHA-256 ffccd4c7e5acae30); migrated source.
#include "../../../../01-Core/05-modint.hpp"
#include "../../../../01-Core/10-matrix.hpp"

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL); 

    int n, m;
    cin >> n >> m;
    DynModInt<0>::setMod(m);
    vector a(n, vector<DynModInt<0>>(n));
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) 
            cin >> a[i][j];
    }

    Matrix<DynModInt<0>> A(a);
    cout << det(A) << '\n';
    
    return 0;
}