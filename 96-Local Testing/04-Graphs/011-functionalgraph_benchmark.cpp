#include "../../04-Graphs/011-functionalgraph.hpp"

// Lines: "shape n op ms checksum"; the driver compares the checksums of the two headers.
namespace {
    double now() { return std::chrono::duration<double, std::milli>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
    struct Sum { using S = lng; static S op(S a, S b) { return a + b; } static S e() { return 0; } };

    // The successor map of a shape under a random relabelling, so that no walk is sequential in memory.
    vector<int> shaped(const string &shape, int n, std::mt19937_64 &rng) {
        vector<int> next(n), name(n), res(n);
        for (int i = 0; i < n; ++i) {
            next[i] = shape == "random" ? int(rng() % n) : shape == "tree" ? (i ? int(rng() % i) : -1)
                      : shape == "deep" ? (i ? max(0, i - 1 - int(rng() % 8)) : n / 2) : shape == "chain" ? i - 1 : (i + 1) % n;}
        iota(name.begin(), name.end(), 0); std::shuffle(name.begin(), name.end(), rng);
        for (int i = 0; i < n; ++i) { res[name[i]] = next[i] == -1 ? -1 : name[next[i]]; }
        return res;}
} // namespace

int main(int argc, char **argv) {
    std::mt19937_64 rng(argc > 1 ? std::stoull(argv[1]) : 1);
    vector<int> sizes;
    for (int i = 2; i < argc; ++i) { sizes.push_back(std::stoi(argv[i])); }
    for (int n : sizes) {
        for (string shape : {"random", "tree", "deep", "chain", "cycle"}) {
            auto next = shaped(shape, n, rng); int rounds = max(1, 200000 / n), q = 200000;
            auto report = [&](const char *op, double start, ulng sum, int repeats) {
                printf("%s %d %s %.4f %llu\n", shape.c_str(), n, op, (now() - start) / repeats, static_cast<unsigned long long>(sum));};
            vector<lng> label(n); for (lng &x : label) { x = lng(rng() % 1000); }
            ulng sum = 0; double start = now();
            for (int r = 0; r < rounds; ++r) { FunctionalGraph g(next); sum += ulng(g.depth[r] + g.tout[r] - g.tin[r]); }
            report("build", start, sum, rounds);
            FunctionalGraph g(next);
            sum = 0; start = now();
            for (int r = 0; r < rounds; ++r) { FunctionalGraphFold<Sum> f(g, label); sum += ulng(f.fold(r, 3).value); }
            report("fold-build", start, sum, rounds);
            FunctionalGraphFold<Sum> f(g, label);
            vector<pair<int, ulng>> near(q), far(q); vector<pair<int, int>> pairs(q); vector<vector<int>> at(n);
            for (int u = 0; u < n; ++u) { at[g.depth[u]].push_back(u); }
            for (int i = 0; i < q; ++i) {
                int u = int(rng() % n); const auto &same = at[g.depth[u]];
                near[i] = {u, rng() % (ulng(g.depth[u]) + 1)}; far[i] = {u, rng()}; pairs[i] = {u, same[rng() % same.size()]};}
            sum = 0; start = now(); for (auto [u, k] : near) { sum += ulng(g.jump(u, k)); } report("jump-tail", start, sum, 1);
            sum = 0; start = now(); for (auto [u, k] : far) { sum += ulng(g.jump(u, k)); } report("jump-far", start, sum, 1);
            sum = 0; start = now(); for (auto [u, v] : pairs) { sum += ulng(g.firstMeeting(u, v)); } report("meeting", start, sum, 1);
            sum = 0; start = now(); for (auto [u, k] : near) { sum += ulng(f.fold(u, k).value); } report("fold-tail", start, sum, 1);
            sum = 0; start = now(); for (auto [u, k] : far) { sum += ulng(f.fold(u, k % n).value); } report("fold-walk", start, sum, 1);
            sum = 0; start = now(); for (auto [u, k] : far) { sum += ulng(f.fold(u, k).value); } report("fold-far", start, sum, 1);
            sum = 0; start = now();
            for (auto [u, k] : far) { lng goal = lng(k % (500 * ulng(n))); sum += f.maxStep(u, [&](lng x) { return x <= goal; }, ulng(2 * n)); }
            report("max-step", start, sum, 1);}}}
