// PROBLEM: https://judge.yosupo.jp/problem/hafnian_of_matrix
// Status: accepted online (#424059, cpp, 2026-12-14 UTC, 1051 ms; the expanded bundle of commit 06881d6, SHA-256 0fd70a634de58e65); migrated source.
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

    cout << hafnian(A) << '\n';

    return 0;
}