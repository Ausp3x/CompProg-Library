#include "../../02-Data Structures/005-prefix_sum.hpp"

// Emits one JSON line per (grid, radius): the rhombus sum by RhombusSum (rotated grid), TrianglePrefixSum (slanted tables) and
// TrianglePrefixSumSimple (row prefixes) over the same random centers inside the grid; the rotated grid is skipped where it holds over 2^27 cells.
namespace {
    using Clock = std::chrono::steady_clock;

    template<typename F> double timed(const vector<array<int, 2>> &centers, lng &sum, F f) {
        auto t0 = Clock::now();
        for (auto [x, y] : centers) { sum += f(x, y); }
        return std::chrono::duration<double, std::nano>(Clock::now() - t0).count() / double(centers.size());}

    void measure(int n, int m, ulng seed) {
        std::mt19937_64 rng(seed);
        vector<vector<lng>> a(n, vector<lng>(m));
        for (auto &row : a) { for (auto &x : row) { x = lng(rng() % 1000); }}
        bool rotated = (lng(n) + m) * (lng(n) + m) <= (lng(1) << 27);
        RhombusSum<lng> rs(rotated ? a : vector<vector<lng>>{});
        TrianglePrefixSum<lng> tables(a);
        TrianglePrefixSumSimple<lng> rows(a);
        vector<array<int, 2>> centers(1000000);
        for (auto &c : centers) { c = {int(rng() % ulng(n)), int(rng() % ulng(m))}; }
        for (int r : {0, 1, 2, 3, 4, 8, 16, 64}) {
            lng s0 = 0, s1 = 0, s2 = 0;
            double t0 = rotated ? timed(centers, s0, [&](int x, int y) { return rs.sum(x, y, r); }) : -1;
            double t1 = timed(centers, s1, [&](int x, int y) { return tables.rhombusSum(x, y, r); });
            double t2 = timed(centers, s2, [&](int x, int y) { return rows.rhombusSum(x, y, r); });
            if ((rotated && s0 != s1) || s1 != s2) { throw std::runtime_error("rhombus sums differ"); }
            std::cout << "{\"n\":" << n << ",\"m\":" << m << ",\"r\":" << r << ",\"rotated_ns\":" << t0
                      << ",\"tables_ns\":" << t1 << ",\"simple_ns\":" << t2 << "}\n";}}
} // namespace

int main(int argc, char **argv) {
    ulng seed = argc > 1 ? std::stoull(argv[1]) : 20261128;
    for (auto [n, m] : vector<pair<int, int>>{{100, 100}, {1000, 1000}, {2000, 2000}, {20, 50000}}) { measure(n, m, seed + ulng(n)); }
    return 0;}
